"""
File: gui/widgets/live_view.py

Purpose
-------
The Live View window: what happens after a camera is connected. It shows
the camera picture with up to three boxes side by side. Each box that has a
face in it is identified on its own and drawn in that person's colour with
their profile name and match percentage; a person nobody recognises is red,
a too-close-to-call face amber, and an empty box a thin grey outline that
shows where to stand. Next to the picture, one row per person found.
Identification runs every few seconds while "Identify continuously" is on,
or once per Identify Now.

With automatic profiles on (the same switch as Biometrics > Automatic
Profiles; turning it on shows the storage notice first), a face that keeps
appearing in a box and matches nobody becomes a new numbered profile:
Live View asks first while "Ask before creating or saving profiles" is on,
and a No leaves that box alone for NOT_NOW_SECONDS. With "Strengthen
profiles" on, a clearly recognised profile takes one live face capture at
most every STRENGTHEN_SECONDS. Every profile made, strengthened or refused,
and what each box is waiting for, is written to the activity list, which
keeps its lines instead of being replaced by the next identification.
"Identify continuously" and "Look for up to three people" are remembered
between runs.

With "Also check eyes, iris and ears", each face box also gets smaller
boxes for the eye region (periocular), each iris and each ear, identified
with that modality against the profiles that have it enrolled and labelled
with name and percentage, or "no reading" / "none enrolled".
Every switch starts off on first launch.

Demo mode shows everything -- up to three people, the face-part boxes,
names and percentages, identified continuously -- and saves nothing.
Outside demo mode, automatic profiles are created or strengthened only
while a vault is unlocked on the Vault tab (vault_unlocked); with the vault
locked Live View identifies and says once in the activity list that
nothing is being saved.

Public interface:
- colour_ppm(frame, max_width) -> colour preview for RGB/BGR(A) frames, or
  None; region_caption(region) -> a region box's label.
- class LiveViewWindow(tk.Toplevel)(master, source, name, identity_source,
  main_store=None, vault_unlocked=None) -- main_store is where enrolled
  identities are saved back when strengthened; vault_unlocked() says
  whether a vault is open (no callable means never, so nothing is saved).
  - ``source`` is a frame device source the Brisart Auto Detector can read
    (``camera:N``, ``tcp://...``).
  - ``identity_source()`` returns ``(records, master_key, store)`` -- every
    profile to identify against and the store new automatic profiles go
    to -- or raises ValueError with the reason (the keyring is locked).
- preview_ppm(width, height, pixels, max_width) -> (w, h, PGM bytes) for a
  Tk photo, shrunk by whole-pixel steps.
- DECISION_TEXT -- decision -> display sentence; decision_line(result).
- box_style(result) -> (colour, caption) for one person's box.
- colour_for(identity_id) -> the colour that profile is always drawn in.
- SLOT_NAMES -- box position names for one, or three, boxes.
- class FrameReader(source) -- start(), stop(), .latest, .error: the
  background camera reader Live View and face unlock share.

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.connectors.loader, contracts (reading frames)
- biometrics.engine.live_identify (boxes, identification)
- biometrics.engine.auto_profiles (UnknownFaceCollector, apply)
- biometrics.engine.profile_storage (the automatic-profile switches)
- gui.widgets.auto_profiles_window (ask_to_enable, disable)
- biometrics.engine.enrollment (add_captures, live strengthening)
- gui.core.preferences (the two remembered switches)
Standard library: hashlib, threading, time, tkinter.
Imported by: gui/tabs/tab_hardware.py, gui/widgets/face_unlock.py
(FrameReader, preview_ppm).
Covered by tests: gui/tests/test_live_view.py (preview, decision lines,
box colours and captions without a display; the window needs a display).

Settings / parameters
---------------------
- PREVIEW_WIDTH = 480 -- default preview width; the window uses the
  remembered "Preview width" (320-1920, default 640).
- Camera picture: Resolution (Camera best, 640x480 ... 3840x2160), Frames
  per second (0 = camera best, up to 60) and Preview width are remembered
  (gui.core.preferences) and applied with Apply, which reopens the camera
  through hardware.cameras.system_cameras.set_mode().
- IDENTIFY_SECONDS = 2.0 -- pause between identifications when continuous.
- POLL_MS = 15 -- how often the window takes the newest frame.
- NOT_NOW_SECONDS = 60 -- how long a box is left alone after "No".
- STRENGTHEN_SECONDS = 30, STRENGTHEN_MARGIN = 0.02 -- live strengthening
  waits this long per profile and needs a score this far over threshold.
- LOG_LINES = 200 -- activity lines kept.
- PALETTE -- ten profile colours; UNKNOWN red, UNSURE amber, EMPTY grey.

Edge cases
----------
- Frames are read on one background thread and identification runs on
  another, so the window never waits for the camera or the matcher; only
  the newest frame is kept.
- A camera that stops sending frames shows the reason in the status line
  and the reader stops; Restart Camera tries again.
- A locked keyring or no enrolled faces is shown in the decision line
  instead of results; the preview keeps running.
- The same profile best-matching two boxes is shown only in the box that
  scores higher; the other is amber "same as ...".
- While a "create a profile?" question is open, no other is asked.
- Closing the window removes any unknown-face crops still being collected.
- Closing the window stops both threads. The camera itself stays
  connected; Disconnect in the Hardware tab closes it.

Known limitations
-----------------
- Face only, in fixed boxes: there is no face finder, so each face must
  be inside one box, front facing and filling most of it. Two people in one
  box, or one face across two boxes, are not handled.
- Each face present costs one identification against every profile, so
  three people take about three times as long as one.
- The preview rate depends on the computer: frames are converted in pure
  Python, a few per second at 1280x720.
- The percentage is the matcher's similarity, not a probability; see
  biometrics/engine/live_identify.py.

Examples
--------
::

    LiveViewWindow(root, "camera:0", "Surface Camera Front", biometrics_tab.identity_source)
"""

import hashlib
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

from biometrics.engine import live_identify

PREVIEW_WIDTH = 480
IDENTIFY_SECONDS = 2.0
POLL_MS = 80
NOT_NOW_SECONDS = 60
STRENGTHEN_SECONDS = 30
STRENGTHEN_MARGIN = 0.02
LOG_LINES = 200
PALETTE = ("#2e7d32", "#1565c0", "#6a1b9a", "#00838f", "#ad1457", "#ef6c00", "#5d4037", "#558b2f",
           "#283593", "#00695c")
UNKNOWN, UNSURE, EMPTY = "#d32f2f", "#f9a825", "#9e9e9e"
SLOT_NAMES = {1: ("middle",), 3: ("left", "middle", "right")}
DECISION_TEXT = {
    "match": "Identified: {label} ({percent}% match)",
    "ambiguous": "Too close to call between {label} and {second} -- not identified",
    "no_match": "No enrolled profile matches (closest: {label}, {percent}%)",
    "no_faces_enrolled": "No identity has a face enrolled yet",
    "duplicate": "Same profile as another box ({label}, {percent}%) -- not counted twice",
}


_COLOUR = {"bgra32": (4, (2, 1, 0)), "rgba32": (4, (0, 1, 2)), "rgb24": (3, (0, 1, 2)), "bgr24": (3, (2, 1, 0))}


def colour_ppm(frame: dict, max_width: int = PREVIEW_WIDTH):
    """(w, h, PPM bytes) in colour for 8-bit RGB/BGR(A) frames, shrunk by
    whole-pixel steps; None for any other picture (use preview_ppm)."""
    layout = _COLOUR.get(frame.get("pixel_format"))
    width, height, raw = frame.get("width", 0), frame.get("height", 0), frame.get("samples", b"")
    if layout is None or not width or len(raw) < width * height * layout[0]:
        return None
    size, order = layout
    step = max(1, -(-width // max_width))
    out_w = len(range(0, width, step))
    rows = []
    for y in range(0, height, step):
        row = raw[y * width * size:(y + 1) * width * size]
        out = bytearray(out_w * 3)
        for channel, source in enumerate(order):
            out[channel::3] = row[source::size * step]
        rows.append(bytes(out))
    return out_w, len(rows), b"P6\n%d %d\n255\n" % (out_w, len(rows)) + b"".join(rows)


def region_caption(region: dict) -> str:
    best = region.get("best") or {}
    if region["decision"] == "not_enrolled":
        return f"{region['region']}: none enrolled"
    if region["decision"] == "no_reading":
        return f"{region['region']}: no reading"
    if region["decision"] == "match":
        return f"{region['region']}: {best['label']} {best['percent']}%"
    return f"{region['region']}: unknown {best.get('percent', 0)}%"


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


def colour_for(identity_id: str) -> str:
    return PALETTE[hashlib.sha256(identity_id.encode("utf-8")).digest()[0] % len(PALETTE)]


def box_style(result: dict) -> tuple:
    best = result.get("best") or {}
    decision = result["decision"]
    if decision == "match":
        return colour_for(best["identity_id"]), f"{best['label']} {best['percent']}%"
    if decision == "ambiguous":
        return UNSURE, "not sure"
    if decision == "duplicate":
        return UNSURE, f"same as {best.get('label', '')}"
    if any("presentation_attack" in r for r in result.get("results", [])):
        return UNKNOWN, "photo/screen?"
    return UNKNOWN, f"unknown - closest {best['label']} {best['percent']}%" if best else "unknown"


class FrameReader:
    """Reads checked frames from a camera source on a background thread and
    keeps only the newest: .latest is (frame, time) or None, .error the
    reason the camera stopped or None. start() again after an error
    restarts it; stop() ends it. Shared by Live View and face unlock."""

    def __init__(self, source, max_fps: int = 0):
        self.source, self.max_fps = source, max_fps
        self.latest, self.error = None, None
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return
        self.error = None
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        from hardware.connectors import contracts, loader
        try:
            connector = loader.load("brisart-stream", {"source": self.source}, kind="frame")
            guard = contracts.BoundaryGuard("frame")
            connector.open()
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            self.error = str(exc)
            return
        try:
            while not self._stop.is_set():
                try:
                    started = time.monotonic()
                    self.latest = (guard.accept(connector.read_frame()), time.monotonic())
                    if self.max_fps:
                        self._stop.wait(max(0.0, 1.0 / self.max_fps - (time.monotonic() - started)))
                except contracts.ConnectorError as exc:
                    if "blank or nearly uniform" in str(exc):
                        continue                            # a dark moment, not a failure
                    raise
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            self.error = str(exc)
        finally:
            try:
                connector.close()
            except Exception:                               # noqa: BLE001 - closing must not hide the error
                pass


class LiveViewWindow(tk.Toplevel):
    def __init__(self, master, source, name, identity_source, main_store=None, vault_unlocked=None):
        super().__init__(master)
        self.title(f"Live View -- {name}")
        self.source, self.identity_source, self.main_store = source, identity_source, main_store
        self.vault_unlocked = vault_unlocked or (lambda: False)
        self._said_locked = False
        self._strengthened = {}               # identity id -> time.monotonic() of the last live capture added
        self._said = {}                       # box number -> the last collector status logged
        self._stop = threading.Event()
        self._identifying = False
        self._asking = False
        self._last_identify = 0.0
        self._photo = None
        self._scale = 1
        from gui.core import preferences
        self._reader = FrameReader(source, max_fps=preferences.load()["camera_fps"])
        self._collectors = {}                 # box number -> UnknownFaceCollector
        self._not_now = {}                    # box number -> time.monotonic() until which it is left alone
        self._shown = {"people": [], "empty": []}
        self._build()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._start_reader()
        self.after(POLL_MS, self._tick)

    # ------------------------------------------------------------ layout
    def _build(self):
        from biometrics.engine import profile_storage
        body = ttk.Frame(self, padding=10)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", fill="y")
        self.canvas = tk.Canvas(left, width=PREVIEW_WIDTH, height=270, background="black", highlightthickness=0)
        self.canvas.pack()
        ttk.Label(left, text="Each person faces the camera inside one box.").pack(anchor="w", pady=(4, 0))
        self.status = ttk.Label(left, text="Starting the camera...")
        self.status.pack(anchor="w")
        controls = ttk.Frame(left)
        controls.pack(fill="x", pady=(6, 0))
        from gui.core import preferences
        remembered = preferences.load()
        self.continuous = tk.BooleanVar(value=remembered["live_continuous"])
        ttk.Checkbutton(controls, text="Identify continuously", variable=self.continuous,
                        command=lambda: preferences.update(live_continuous=self.continuous.get())).pack(side="left")
        ttk.Button(controls, text="Identify Now", command=self.identify_now).pack(side="left", padx=6)
        ttk.Button(controls, text="Restart Camera", command=self._start_reader).pack(side="left")
        self.several = tk.BooleanVar(value=remembered["live_several"])
        ttk.Checkbutton(left, text="Look for up to three people", variable=self.several,
                        command=lambda: preferences.update(live_several=self.several.get())).pack(anchor="w",
                                                                                                    pady=(6, 0))
        self.demo = tk.BooleanVar(value=False)              # never remembered: each window starts out of demo
        ttk.Checkbutton(left, text="Demo mode (show everything, save nothing)", variable=self.demo,
                        command=self._switch_demo).pack(anchor="w", pady=(6, 0))
        self.regions = tk.BooleanVar(value=remembered["live_regions"])
        ttk.Checkbutton(left, text="Also check eyes, iris and ears (each with its own box)", variable=self.regions,
                        command=lambda: preferences.update(live_regions=self.regions.get())).pack(anchor="w")
        self._build_camera_settings(left, remembered)
        self.auto_profiles = tk.BooleanVar(value=profile_storage.load()["enabled"])
        ttk.Checkbutton(left, text="Automatic profiles (make a profile for anyone not recognised)",
                        variable=self.auto_profiles, command=self._switch_auto).pack(anchor="w")

        right = ttk.Frame(body, padding=(12, 0, 0, 0))
        right.pack(side="left", fill="both", expand=True)
        self.decision = ttk.Label(right, text="Waiting for the first identification...",
                                  font=("TkDefaultFont", 11, "bold"), wraplength=380)
        self.decision.pack(anchor="w", pady=(0, 6))
        columns = ("box", "identity", "match", "result")
        self.table = ttk.Treeview(right, columns=columns, show="headings", height=12)
        for col, width, title in zip(columns, (60, 170, 60, 130), ("Box", "Profile", "Match", "Result")):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w" if col in ("box", "identity") else "center")
        self.table.pack(fill="both", expand=True)
        ttk.Label(right, text="Automatic profiles -- activity").pack(anchor="w", pady=(8, 0))
        self.activity = tk.Listbox(right, height=7, activestyle="none")
        self.activity.pack(fill="both", expand=True)

    def _build_camera_settings(self, parent, remembered):
        from hardware.cameras import system_cameras
        box = ttk.LabelFrame(parent, text="Camera picture", padding=6)
        box.pack(fill="x", pady=(8, 0))
        sizes = ["Camera best"] + [f"{w}x{h}" for w, h in system_cameras.STANDARD_SIZES]
        current = (f"{remembered['camera_width']}x{remembered['camera_height']}"
                   if remembered["camera_width"] else "Camera best")
        if current not in sizes:
            sizes.append(current)
        self.size_choice = tk.StringVar(value=current)
        row = ttk.Frame(box)
        row.pack(fill="x")
        ttk.Label(row, text="Resolution").pack(side="left")
        self.size_box = ttk.Combobox(row, textvariable=self.size_choice, values=sizes, state="readonly", width=14)
        self.size_box.pack(side="left", padx=6)
        self.fps = tk.IntVar(value=remembered["camera_fps"])
        self.preview_width = tk.IntVar(value=remembered["preview_width"])
        for label, var, low, high in (("Frames per second (0 = camera best)", self.fps, 0, 60),
                                      ("Preview width in pixels", self.preview_width, 320, 1920)):
            line = ttk.Frame(box)
            line.pack(fill="x", pady=(4, 0))
            ttk.Label(line, text=label).pack(side="left")
            shown = ttk.Label(line, text=str(var.get()), width=5)
            shown.pack(side="right")
            ttk.Scale(line, from_=low, to=high, orient="horizontal", length=150,
                      command=lambda value, v=var, s=shown: (v.set(int(float(value))), s.configure(text=str(v.get())))
                      ).pack(side="right", padx=4)
            line.winfo_children()[-1].set(var.get())
        ttk.Button(box, text="Apply", command=self.apply_camera_settings).pack(anchor="e", pady=(4, 0))
        self.mode_label = ttk.Label(box, text="")
        self.mode_label.pack(anchor="w")

    def apply_camera_settings(self):
        """Save the chosen resolution, rate and preview size, then reopen the
        camera so it starts in that mode."""
        from gui.core import preferences
        from hardware.cameras import system_cameras
        choice = self.size_choice.get()
        width, height = (0, 0) if choice == "Camera best" else (int(v) for v in choice.split("x"))
        fps = max(0, min(60, self.fps.get()))
        preferences.update(camera_width=width, camera_height=height, camera_fps=fps,
                           preview_width=max(320, min(1920, self.preview_width.get())))
        system_cameras.set_mode(width, height, fps)
        self._reader.stop()
        try:
            system_cameras.release(system_cameras.parse_source(self.source))
        except Exception:                                   # noqa: BLE001 - not a built-in camera; restart only
            pass
        self._reader = FrameReader(self.source, max_fps=fps)
        self._reader.start()
        self._log(f"camera set to {choice}, {fps or 'best'} fps; reopening")

    def _switch_demo(self):
        self._clear_collectors()
        self._log("demo mode on: every box, every face part, identified continuously; nothing is saved"
                  if self.demo.get() else "demo mode off")

    def save_allowed(self) -> bool:
        """Profiles are created or strengthened only outside demo mode and
        while a vault is unlocked on the Vault tab."""
        return not self.demo.get() and bool(self.vault_unlocked())

    def _switch_auto(self):
        from gui.widgets import auto_profiles_window
        if self.auto_profiles.get():
            self.auto_profiles.set(auto_profiles_window.ask_to_enable(self))
        else:
            auto_profiles_window.disable(self)
            self._clear_collectors()

    # ------------------------------------------------------------ threads
    def _start_reader(self):
        self._reader.start()

    def _identify(self, frame, people, settings, regions=False, can_save=False):
        from biometrics.engine import auto_profiles
        from biometrics.engine.auto_profiles import UnknownFaceCollector
        try:
            records, key, store = self.identity_source()
            result = live_identify.identify_people(frame, records, key, people, regions=regions)
            result["made"], result["ask"], result["status"] = [], None, {}
            if not can_save:
                settings = None                             # demo mode or no open vault: look, never save
            if settings and settings["enabled"] and settings["strengthen"]:
                result["made"] += self._strengthen(frame, result["people"], records, key, store, settings)
            if settings and settings["enabled"] and not self._asking:
                ids = [r["identity_id"] for r in records]
                present = {p["slot"] for p in result["people"]}
                for slot in list(self._collectors):
                    if slot not in present:
                        self._collectors.pop(slot).clear()
                for person in result["people"]:
                    slot = person["slot"]
                    if self._not_now.get(slot, 0) > time.monotonic():
                        continue
                    collector = self._collectors.setdefault(slot, UnknownFaceCollector())
                    planned = collector.offer(frame, person, ids, person["box"])
                    result["status"][slot] = collector.status
                    if planned is None:
                        continue
                    if settings["ask_each"]:
                        result["ask"] = (slot, planned, store, key, records)
                        self._asking = True
                        break
                    result["made"] += auto_profiles.apply(planned, store, key, records, main_store=self.main_store)
                    self._collectors.pop(slot).clear()
                    ids += [p["identity_id"] for p in planned["people"]]
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            result = {"error": str(exc)}
        self.after(0, lambda: self._show_result(result))

    def _strengthen(self, frame, people, records, key, store, settings) -> list:
        """Add one live crop to each clearly recognised, unpaused profile, at
        most once per STRENGTHEN_SECONDS. enrollment.add_captures checks the
        crop (quality, photo/screen, match to the first capture); the record
        is saved back to the store it came from."""
        import os
        import shutil
        import tempfile
        from biometrics.codecs import pgm
        from biometrics.engine import enrollment, profile_storage
        from hardware.connectors import contracts
        lines = []
        by_id = {r["identity_id"]: r for r in records}
        main_ids = set(self.main_store.list_identity_ids()) if self.main_store is not None else set()
        for person in people:
            best = person.get("best") or {}
            who = best.get("identity_id")
            if (person["decision"] != "match" or who not in by_id
                    or best["score"] < best["threshold"] + STRENGTHEN_MARGIN
                    or profile_storage.is_paused(settings, who)
                    or time.monotonic() - self._strengthened.get(who, -1e9) < STRENGTHEN_SECONDS):
                continue
            self._strengthened[who] = time.monotonic()
            folder = tempfile.mkdtemp(prefix="brisart-strengthen-")
            try:
                os.chmod(folder, 0o700)
                w, h, pixels = live_identify.crop(frame["width"], frame["height"], contracts.eight_bit(frame),
                                                  person["box"])
                path = os.path.join(folder, "face.pgm")
                pgm.write_pgm(path, w, h, pixels)
                record, added, refused = enrollment.add_captures(by_id[who], "face", [path], key)
                if added:
                    (self.main_store if who in main_ids and self.main_store is not None else store).save(record)
                    lines.append(f"{best['label']}: profile strengthened with a live face capture")
                elif refused:
                    lines.append(f"{best['label']}: live capture not added -- {refused[0][1]}")
            except (enrollment.EnrollmentError, ValueError, OSError) as exc:
                lines.append(f"{best['label']}: live capture not added -- {exc}")
            finally:
                shutil.rmtree(folder, ignore_errors=True)
        return lines

    def _log(self, text):
        line = time.strftime("%H:%M:%S ") + text
        self.activity.insert("end", line)
        while self.activity.size() > LOG_LINES:
            self.activity.delete(0)
        self.activity.see("end")

    # ------------------------------------------------------------ UI updates
    def _tick(self):
        if self._stop.is_set():
            return
        latest = self._reader.latest
        if self._reader.error:
            self.status.configure(text=f"Camera stopped: {self._reader.error}")
        elif latest is not None and latest[1] != getattr(self, "_drawn_at", None):
            self._drawn_at = latest[1]                      # draw each new frame once
            self._draw(latest[0])
            now = time.monotonic()
            self._shown_times = [t for t in getattr(self, "_shown_times", []) if now - t < 2.0] + [now]
            rate = (len(self._shown_times) - 1) / max(0.001, now - self._shown_times[0])
            self.status.configure(text=f"{latest[0]['width']}x{latest[0]['height']} -- live, about {rate:.0f} fps shown")
            if ((self.continuous.get() or self.demo.get()) and not self._identifying
                    and time.monotonic() - self._last_identify >= IDENTIFY_SECONDS):
                self.identify_now()
        self.after(POLL_MS, self._tick)

    def _draw(self, frame):
        from hardware.connectors import contracts
        limit = self.preview_width.get()
        picture = colour_ppm(frame, limit) or preview_ppm(frame["width"], frame["height"],
                                                         contracts.eight_bit(frame), limit)
        w, h, data = picture
        self._scale = frame["width"] / w
        self._photo = tk.PhotoImage(data=data, format="PPM")
        self.canvas.configure(width=w, height=h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self._photo, anchor="nw")
        people = 3 if self.several.get() else 1
        found = {tuple(p["box"]): p for p in self._shown["people"]}
        for box in live_identify.slots(frame["width"], frame["height"], people):
            left, top, right, bottom = (v / self._scale for v in box)
            person = found.get(tuple(box))
            if person is None:
                self.canvas.create_rectangle(left, top, right, bottom, outline=EMPTY, width=1, dash=(4, 4))
                continue
            colour, caption = box_style(person)
            self.canvas.create_rectangle(left, top, right, bottom, outline=colour, width=3)
            self.canvas.create_rectangle(left, top - 18, left + 8 + 7 * len(caption), top, fill=colour, outline=colour)
            self.canvas.create_text(left + 4, top - 2, text=caption, fill="white", anchor="sw",
                                    font=("TkDefaultFont", 9, "bold"))
            for region in person.get("regions", []):
                r_left, r_top, r_right, r_bottom = (v / self._scale for v in region["box"])
                r_colour = (colour_for(region["best"]["identity_id"]) if region["decision"] == "match"
                            else EMPTY if region["decision"] in ("not_enrolled", "no_reading") else UNKNOWN)
                self.canvas.create_rectangle(r_left, r_top, r_right, r_bottom, outline=r_colour, width=2)
                self.canvas.create_text(r_left + 2, r_bottom + 1, text=region_caption(region), fill=r_colour,
                                        anchor="nw", font=("TkDefaultFont", 8, "bold"))

    def identify_now(self):
        from biometrics.engine import profile_storage
        latest = self._reader.latest
        if latest is None or self._identifying:
            return
        self._identifying = True
        self._last_identify = time.monotonic()
        settings = profile_storage.load()                  # the switch may have changed in the other window
        if self.auto_profiles.get() != settings["enabled"]:
            self.auto_profiles.set(settings["enabled"])
        demo, can_save = self.demo.get(), self.save_allowed()
        if settings["enabled"] and not demo and not can_save and not self._said_locked:
            self._said_locked = True
            self._log("automatic profiles are on but nothing is saved until a vault is unlocked on the Vault tab")
        elif can_save:
            self._said_locked = False
        threading.Thread(target=self._identify, args=(latest[0], 3 if (demo or self.several.get()) else 1, settings,
                                                      demo or self.regions.get(), can_save),
                         daemon=True).start()

    def _show_result(self, result):
        self._identifying = False
        self._last_identify = time.monotonic()
        if self._stop.is_set():
            return
        self.table.delete(*self.table.get_children())
        if "error" in result:
            self.decision.configure(text=result["error"])
            self._log(result["error"])
            self._shown = {"people": [], "empty": []}
            return
        self._shown = result
        names = SLOT_NAMES[3 if len(result["people"]) + len(result["empty"]) == 3 else 1]
        for person in result["people"]:
            colour, _ = box_style(person)
            tag = f"c{colour}"
            self.table.tag_configure(tag, foreground=colour)
            best = person["best"] or {}
            self.table.insert("", "end", values=(names[person["slot"]], best.get("label", "-"),
                                                 f"{best.get('percent', 0)}%", person["decision"].replace("_", " ")),
                              tags=(tag,))
            for region in person.get("regions", []):
                best = region.get("best") or {}
                self.table.insert("", "end", values=(f"  {region['region']}", best.get("label", "-"),
                                                     f"{best.get('percent', 0)}%" if best else "-",
                                                     region["decision"].replace("_", " ")))
        if not result["people"]:
            text = "No face in any box."
        elif len(result["people"]) == 1:
            text = decision_line(result["people"][0])
        else:
            known = sum(1 for p in result["people"] if p["decision"] == "match")
            text = f"{len(result['people'])} people in view: {known} identified."
        if result.get("made"):
            text += "\nSaved: " + "; ".join(result["made"])
        self.decision.configure(text=text)
        for line in result.get("made", []):
            self._log(line)
        for slot, status in result.get("status", {}).items():
            if self._said.get(slot) != status:
                self._said[slot] = status
                self._log(f"{names[slot] if slot < len(names) else slot} box: {status}")
        if result.get("ask"):
            self._ask_to_save(names, *result["ask"])

    def _ask_to_save(self, names, slot, planned, store, key, records):
        from biometrics.engine import auto_profiles, profile_storage
        label = planned["people"][0]["label"]
        where = profile_storage.location(profile_storage.load())
        yes = messagebox.askyesno(
            "Automatic Profiles", f"The person in the {names[slot]} box is not recognised.\n\n"
                                  f"Create {label} for them? Their face template is stored, sealed, in {where}.",
            parent=self)
        collector = self._collectors.pop(slot, None)
        if not yes:
            self._not_now[slot] = time.monotonic() + NOT_NOW_SECONDS
            self._log(f"{names[slot]} box: not saved; asking again in {NOT_NOW_SECONDS} seconds")
            if collector:
                collector.clear()
            self._asking = False
            return

        if not self.save_allowed():                        # the vault was locked while the question was open
            if collector:
                collector.clear()
            self._log(f"{label} not saved: unlock a vault on the Vault tab first")
            self._asking = False
            return

        def save():
            try:
                lines = auto_profiles.apply(planned, store, key, records, main_store=self.main_store)
            except Exception as exc:                        # noqa: BLE001 - shown in the window
                lines = [f"{label} not saved: {exc}"]
            finally:
                if collector:
                    collector.clear()
            self.after(0, lambda: (self.decision.configure(text="Saved: " + "; ".join(lines)),
                                   [self._log(line) for line in lines], setattr(self, "_asking", False)))
        threading.Thread(target=save, daemon=True).start()

    def _clear_collectors(self):
        for collector in self._collectors.values():
            collector.clear()
        self._collectors = {}

    def close(self):
        self._stop.set()
        self._reader.stop()
        self._clear_collectors()
        self.destroy()
