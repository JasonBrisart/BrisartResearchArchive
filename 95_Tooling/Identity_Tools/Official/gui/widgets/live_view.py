"""
File: gui/widgets/live_view.py

Purpose
-------
The Live View window: what happens after a camera is connected. It shows
the camera picture with a guide box for the face, and next to it every
enrolled identity with its face match as a percentage, best first, plus a
plain decision line -- who it is, that nobody matches, or that two people
match too closely to tell apart. Identification runs every few seconds
while "Identify continuously" is on, or once per Identify Now. With "Make
profiles for unknown faces" on (off each time the window opens), a face
that matches nobody is handed to auto_profiles.UnknownFaceCollector, which
makes a new numbered profile once enough crops of it agree.

Public interface:
- class LiveViewWindow(tk.Toplevel)(master, source, name, identity_source)
  - ``source`` is a frame device source the Brisart Auto Detector can read
    (``camera:N``, ``tcp://...``).
  - ``identity_source()`` returns ``(records, master_key, store)`` or raises
    ValueError with the reason (for example, the keyring is locked).
- preview_ppm(width, height, pixels, max_width) -> (w, h, PGM bytes) for a
  Tk photo, shrunk by whole-pixel steps.
- DECISION_TEXT -- decision -> display sentence.

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.connectors.loader, contracts (reading frames)
- biometrics.engine.live_identify (guide box, identification)
- biometrics.engine.auto_profiles (UnknownFaceCollector)
Standard library: threading, time, tkinter.
Imported by: gui/tabs/tab_hardware.py.
Covered by tests: gui/tests/test_live_view.py (preview_ppm and the
decision lines without a display; the window needs a display).

Settings / parameters
---------------------
- PREVIEW_WIDTH = 480 -- preview size in screen pixels (at most).
- IDENTIFY_SECONDS = 2.0 -- pause between identifications when continuous.
- POLL_MS = 80 -- how often the window takes the newest frame.

Edge cases
----------
- Frames are read on one background thread and identification runs on
  another, so the window never waits for the camera or the matcher; only
  the newest frame is kept.
- A camera that stops sending frames shows the reason in the status line
  and the reader stops; Restart Camera tries again.
- A locked keyring or no enrolled faces is shown in the decision line
  instead of results; the preview keeps running.
- Closing the window removes any unknown-face crops still being collected.
- Closing the window stops both threads. The camera itself stays
  connected; Disconnect in the Hardware tab closes it.

Known limitations
-----------------
- Face only. The face must fill the guide box, front facing; there is no
  face finder that moves the box.
- The preview rate depends on the computer: frames are converted in pure
  Python, a few per second at 1280x720.
- The percentage is the matcher's similarity, not a probability; see
  biometrics/engine/live_identify.py.

Examples
--------
::

    LiveViewWindow(root, "camera:0", "Surface Camera Front", biometrics_tab.identity_source)
"""

import threading
import time
import tkinter as tk
from tkinter import ttk

from biometrics.engine import live_identify

PREVIEW_WIDTH = 480
IDENTIFY_SECONDS = 2.0
POLL_MS = 80
DECISION_TEXT = {
    "match": "Identified: {label} ({percent}% match)",
    "ambiguous": "Too close to call between {label} and {second} -- not identified",
    "no_match": "No enrolled profile matches (closest: {label}, {percent}%)",
    "no_faces_enrolled": "No identity has a face enrolled yet",
}


def preview_ppm(width: int, height: int, pixels: bytes, max_width: int = PREVIEW_WIDTH) -> tuple:
    step = max(1, -(-width // max_width))
    rows = [pixels[y * width:(y + 1) * width:step] for y in range(0, height, step)]
    out_w, out_h = len(rows[0]), len(rows)
    return out_w, out_h, b"P5\n%d %d\n255\n" % (out_w, out_h) + b"".join(rows)


def decision_line(result: dict) -> str:
    best = result.get("best") or {}
    second = result["results"][1]["label"] if len(result.get("results", [])) > 1 else ""
    return DECISION_TEXT[result["decision"]].format(label=best.get("label", ""), percent=best.get("percent", 0),
                                                    second=second)


class LiveViewWindow(tk.Toplevel):
    def __init__(self, master, source, name, identity_source):
        super().__init__(master)
        self.title(f"Live View -- {name}")
        self.source, self.identity_source = source, identity_source
        self._latest = None                   # (frame, time) from the reader thread
        self._error = None
        self._stop = threading.Event()
        self._identifying = False
        self._last_identify = 0.0
        self._photo = None
        self._scale = 1
        self._reader = None
        from biometrics.engine.auto_profiles import UnknownFaceCollector
        self._collector = UnknownFaceCollector()
        self._box_colour, self._box_text = "#f2c037", ""
        self._build()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._start_reader()
        self.after(POLL_MS, self._tick)

    # ------------------------------------------------------------ layout
    def _build(self):
        body = ttk.Frame(self, padding=10)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", fill="y")
        self.canvas = tk.Canvas(left, width=PREVIEW_WIDTH, height=270, background="black", highlightthickness=0)
        self.canvas.pack()
        ttk.Label(left, text="Face the camera and fill the box.").pack(anchor="w", pady=(4, 0))
        self.status = ttk.Label(left, text="Starting the camera...")
        self.status.pack(anchor="w")
        controls = ttk.Frame(left)
        controls.pack(fill="x", pady=(6, 0))
        self.continuous = tk.BooleanVar(value=True)
        ttk.Checkbutton(controls, text="Identify continuously", variable=self.continuous).pack(side="left")
        ttk.Button(controls, text="Identify Now", command=self.identify_now).pack(side="left", padx=6)
        ttk.Button(controls, text="Restart Camera", command=self._start_reader).pack(side="left")
        self.auto_profiles = tk.BooleanVar(value=False)
        ttk.Checkbutton(left, text="Make profiles for unknown faces (stores a face template of anyone "
                                   "who is not recognised)", variable=self.auto_profiles).pack(anchor="w", pady=(6, 0))

        right = ttk.Frame(body, padding=(12, 0, 0, 0))
        right.pack(side="left", fill="both", expand=True)
        self.decision = ttk.Label(right, text="Waiting for the first identification...",
                                  font=("TkDefaultFont", 11, "bold"), wraplength=360)
        self.decision.pack(anchor="w", pady=(0, 6))
        columns = ("identity", "match", "result")
        self.table = ttk.Treeview(right, columns=columns, show="headings", height=12)
        for col, width, title in zip(columns, (190, 70, 110), ("Identity", "Match", "Result")):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w" if col == "identity" else "center")
        self.table.pack(fill="both", expand=True)
        self.table.tag_configure("pass", foreground="#1a7f37")
        self.table.tag_configure("fail", foreground="#555555")
        self.table.tag_configure("attack", foreground="#b3261e")

    # ------------------------------------------------------------ threads
    def _start_reader(self):
        if self._reader is not None and self._reader.is_alive():
            return
        self._error = None
        self._reader = threading.Thread(target=self._read_frames, daemon=True)
        self._reader.start()

    def _read_frames(self):
        from hardware.connectors import contracts, loader
        try:
            connector = loader.load("brisart-stream", {"source": self.source}, kind="frame")
            guard = contracts.BoundaryGuard("frame")
            connector.open()
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            self._error = str(exc)
            return
        try:
            while not self._stop.is_set():
                try:
                    self._latest = (guard.accept(connector.read_frame()), time.monotonic())
                except contracts.ConnectorError as exc:
                    if "blank or nearly uniform" in str(exc):
                        continue                            # a dark moment, not a failure
                    raise
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            self._error = str(exc)
        finally:
            try:
                connector.close()
            except Exception:                               # noqa: BLE001 - closing must not hide the error
                pass

    def _identify(self, frame, make_profiles):
        try:
            records, key, store = self.identity_source()
            result = live_identify.identify(frame, records, key)
            if make_profiles:
                result["made"] = self._collector.offer(frame, result, records, key, store)
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            result = {"error": str(exc)}
        self.after(0, lambda: self._show_result(result))

    # ------------------------------------------------------------ UI updates
    def _tick(self):
        if self._stop.is_set():
            return
        latest = self._latest
        if self._error:
            self.status.configure(text=f"Camera stopped: {self._error}")
        elif latest is not None:
            self._draw(latest[0])
            self.status.configure(text=f"{latest[0]['width']}x{latest[0]['height']} -- live")
            if (self.continuous.get() and not self._identifying
                    and time.monotonic() - self._last_identify >= IDENTIFY_SECONDS):
                self.identify_now()
        self.after(POLL_MS, self._tick)

    def _draw(self, frame):
        from hardware.connectors import contracts
        w, h, data = preview_ppm(frame["width"], frame["height"], contracts.eight_bit(frame))
        self._scale = frame["width"] / w
        self._photo = tk.PhotoImage(data=data, format="PPM")
        self.canvas.configure(width=w, height=h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self._photo, anchor="nw")
        left, top, right, bottom = (v / self._scale for v in live_identify.guide_box(frame["width"], frame["height"]))
        colour = self._box_colour
        self.canvas.create_rectangle(left, top, right, bottom, outline=colour, width=3)
        if self._box_text:
            self.canvas.create_text(left + 4, top - 4, text=self._box_text, fill=colour, anchor="sw",
                                    font=("TkDefaultFont", 10, "bold"))

    def identify_now(self):
        latest = self._latest
        if latest is None or self._identifying:
            return
        self._identifying = True
        self._last_identify = time.monotonic()
        threading.Thread(target=self._identify, args=(latest[0], self.auto_profiles.get()), daemon=True).start()

    def _show_result(self, result):
        self._identifying = False
        self._last_identify = time.monotonic()
        if self._stop.is_set():
            return
        self.table.delete(*self.table.get_children())
        if "error" in result:
            self.decision.configure(text=result["error"])
            self._box_colour, self._box_text = "#f2c037", ""
            return
        self.decision.configure(text=decision_line(result) + (f"\nNew profile: {result['made']}"
                                                               if result.get("made") else ""))
        for row in result["results"]:
            attack = "presentation_attack" in row
            outcome = "photo/screen?" if attack else ("passes" if row["matched"] else "below threshold")
            self.table.insert("", "end", values=(row["label"], f"{row['percent']}%", outcome),
                              tags=("attack" if attack else "pass" if row["matched"] else "fail",))
        best = result["best"]
        if result["decision"] == "match":
            self._box_colour, self._box_text = "#1a7f37", f"{best['label']} {best['percent']}%"
        elif result["decision"] == "ambiguous":
            self._box_colour, self._box_text = "#f2c037", "not sure"
        else:
            self._box_colour, self._box_text = "#b3261e", "no match" if best else ""

    def close(self):
        self._stop.set()
        self._collector.clear()
        self.destroy()
