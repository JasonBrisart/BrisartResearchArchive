"""
File: gui/widgets/live_view.py

Purpose
-------
The Live View window: what happens after a camera is connected. It shows
the camera picture in colour and finds every face in it
(biometrics.engine.face_finder); each face gets a box that follows it as
it moves, drawn in that person's colour with their profile name and match
percentage. A person nobody recognises is red, a too-close-to-call face
amber, a face not yet checked a thin grey "checking..." outline. Each face
also gets smaller boxes for the eye region (periocular), each iris and each
ear, which move with the face and are identified with that modality
("no reading" / "none enrolled" when they cannot be). Every caption --
name and percentage -- sits on top of its rectangle. Next to the picture,
one row per person and part. Everything is automatic: identification
runs every IDENTIFY_SECONDS, at the camera's best picture, with no
settings to choose.

With automatic profiles on (the same switch as Biometrics > Automatic
Profiles; turning it on shows the storage notice first), a face that keeps
appearing and matches nobody becomes a new numbered profile; while nobody
has a face enrolled the first capture starts Profile 1 at once. Camera
captures skip the capture-quality check (a rough start is built up by later
captures); the photo/screen screen still applies. Live View asks first
while "Ask before creating or saving profiles" is on, and a No leaves that
person alone for NOT_NOW_SECONDS. With "Strengthen profiles" on, a clearly
recognised profile takes one live face capture at most every
STRENGTHEN_SECONDS. Everything made, strengthened or refused is written to
the activity list. The picture and controls column scrolls (scroll bar,
mouse wheel, or dragging an empty spot), and the dividers between the
picture, the results, the table and the activity list can be dragged.
Automatic profiles start off. All controls -- Restart Camera, Automatic
profiles and the Camera picture resolution and frame rate (remembered,
applied by reopening the camera) -- are on the right, above the results.

Everything is always shown -- every face, the face-part boxes, names and
percentages. Automatic profiles are created or strengthened only while a
vault is unlocked on the Vault tab (vault_unlocked); with the vault locked
Live View identifies and says once in the activity list that nothing is
being saved. With the biometrics keyring locked, faces are boxed and
labelled "face -- unlock the keyring".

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
- SlotNames -- names[n] is "person n", the face tracker's number.
- class FrameReader(source) -- start(), stop(), .latest, .error: the
  background camera reader Live View and face unlock share.

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.connectors.loader, contracts (reading frames)
- biometrics.engine.live_identify (boxes, identification)
- biometrics.engine.face_finder (find_faces, Tracker)
- biometrics.engine.auto_profiles (UnknownFaceCollector, apply)
- biometrics.engine.profile_storage (the automatic-profile switches)
- gui.widgets.auto_profiles_window (ask_to_enable, disable)
- biometrics.engine.enrollment (add_captures, live strengthening)
Standard library: hashlib, threading, time, tkinter.
Imported by: gui/tabs/tab_hardware.py, gui/widgets/face_unlock.py
(FrameReader, preview_ppm).
Covered by tests: gui/tests/test_live_view.py (preview, decision lines,
box colours and captions without a display; the window needs a display).

Settings / parameters
---------------------
- PREVIEW_WIDTH = 640 -- preview width in screen pixels (at most).
- IDENTIFY_SECONDS = 2.0 -- pause between identifications.
- POLL_MS = 15 -- how often the window looks for a new frame; each frame
  is drawn once. FIND_SECONDS = 0.1 -- faces are searched for (and the boxes
  moved) at most this often. GRAY_SLOT -- the one middle box tried on
  cameras that send no colour; nothing is drawn there until a face is
  identified in it.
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
- Faces are found by skin colour (face_finder, KI-053); gray and infrared
  cameras fall back to three fixed boxes.
- Each face and each part costs one identification against every
  profile, so several people with parts on take many times as long as one
  face alone.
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

PREVIEW_WIDTH = 640
IDENTIFY_SECONDS = 2.0
POLL_MS = 15
NOT_NOW_SECONDS = 60
STRENGTHEN_SECONDS = 30
STRENGTHEN_MARGIN = 0.02
LOG_LINES = 200
PALETTE = ("#2e7d32", "#1565c0", "#6a1b9a", "#00838f", "#ad1457", "#ef6c00", "#5d4037", "#558b2f",
           "#283593", "#00695c")
UNKNOWN, UNSURE, EMPTY = "#d32f2f", "#f9a825", "#9e9e9e"
FIND_SECONDS = 0.1
GRAY_SLOT = 0              # the one middle box tried on cameras without colour


class SlotNames:
    """names[n] -> "person n": the tracker's number for each face."""

    def __getitem__(self, slot):
        return f"person {slot}"
DECISION_TEXT = {
    "match": "Identified: {label} ({percent}% match)",
    "ambiguous": "Too close to call between {label} and {second} -- not identified",
    "no_match": "No enrolled profile matches (closest: {label}, {percent}%)",
    "no_faces_enrolled": "No identity has a face enrolled yet",
    "duplicate": "Same profile as another box ({label}, {percent}%) -- not counted twice",
}


def colour_ppm(frame: dict, max_width: int = PREVIEW_WIDTH):
    """(w, h, PPM bytes) in colour, shrunk by whole-pixel steps, from the
    camera's own samples (pixel_formats.sample_rgb: RGB/BGR(A), YUV 4:2:2,
    NV12/NV21); None for frames without colour (use preview_ppm)."""
    from hardware.connectors import pixel_formats
    step = max(1, -(-frame.get("width", 1) // max_width))
    sampled = pixel_formats.sample_rgb(frame, step)
    if sampled is None:
        return None
    w, h, rgb = sampled
    return w, h, b"P6\n%d %d\n255\n" % (w, h) + rgb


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
        from biometrics.engine.face_finder import Tracker
        self._tracker, self._tracked, self._tracked_size, self._found_at = Tracker(), [], None, -1e9
        self._waiting_caption = "checking..."
        self._build()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._start_reader()
        self.after(POLL_MS, self._tick)

    # ------------------------------------------------------------ layout
    def _build(self):
        from biometrics.engine import profile_storage
        # picture and controls | results, with a divider that can be dragged
        panes = ttk.Panedwindow(self, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=10, pady=10)
        left = self._scrolling_column(panes)
        right = ttk.Panedwindow(panes, orient="vertical")      # results / table / activity, each resizable
        panes.add(left.outer, weight=3)
        panes.add(right, weight=2)

        self.canvas = tk.Canvas(left, width=PREVIEW_WIDTH, height=270, background="black", highlightthickness=0)
        self.canvas.pack(anchor="w")
        ttk.Label(left, text="Every face in the picture is found and followed.").pack(anchor="w", pady=(4, 0))
        self.status = ttk.Label(left, text="Starting the camera...")
        self.status.pack(anchor="w")

        controls = ttk.Frame(right, padding=(8, 0, 0, 0))     # every control sits on the right
        ttk.Button(controls, text="Restart Camera", command=self._start_reader).pack(anchor="w")
        self.auto_profiles = tk.BooleanVar(value=profile_storage.load()["enabled"])
        self._check(controls, "Automatic profiles (make a profile for anyone not recognised; saved only "
                              "while a vault is unlocked)", self.auto_profiles, self._switch_auto)
        from gui.core import preferences
        self._build_camera_settings(controls, preferences.load())
        top = ttk.Frame(right, padding=(8, 0, 0, 0))
        self.decision = ttk.Label(top, text="Waiting for the first identification...",
                                  font=("TkDefaultFont", 11, "bold"), wraplength=380, justify="left")
        self.decision.pack(anchor="w", fill="x")
        top.bind("<Configure>", lambda e: self.decision.configure(wraplength=max(200, e.width - 12)))
        middle = ttk.Frame(right, padding=(8, 0, 0, 0))
        columns = ("box", "identity", "match", "result")
        self.table = ttk.Treeview(middle, columns=columns, show="headings", height=12)
        for col, width, title in zip(columns, (90, 170, 60, 130), ("Who / part", "Profile", "Match", "Result")):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w" if col in ("box", "identity") else "center")
        table_scroll = ttk.Scrollbar(middle, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=table_scroll.set)
        table_scroll.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        bottom = ttk.Frame(right, padding=(8, 0, 0, 0))
        ttk.Label(bottom, text="Automatic profiles -- activity").pack(anchor="w", pady=(4, 0))
        self.activity = tk.Listbox(bottom, height=7, activestyle="none")
        activity_scroll = ttk.Scrollbar(bottom, orient="vertical", command=self.activity.yview)
        self.activity.configure(yscrollcommand=activity_scroll.set)
        activity_scroll.pack(side="right", fill="y")
        self.activity.pack(fill="both", expand=True)
        for pane, weight in ((controls, 0), (top, 0), (middle, 3), (bottom, 2)):
            right.add(pane, weight=weight)

    @staticmethod
    def _check(parent, text, variable, command):
        """A check box whose text wraps instead of being cut off."""
        box = tk.Checkbutton(parent, text=text, variable=variable, command=command, wraplength=420,
                             justify="left", anchor="w")
        box.pack(anchor="w", fill="x", pady=(4, 0))
        return box

    def _scrolling_column(self, parent):
        """A frame inside a canvas: the scroll bar, the mouse wheel, or
        dragging an empty spot with the mouse moves it up and down."""
        outer = ttk.Frame(parent)
        holder = tk.Canvas(outer, highlightthickness=0)
        bar = ttk.Scrollbar(outer, orient="vertical", command=holder.yview)
        holder.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        holder.pack(side="left", fill="both", expand=True)
        inner = ttk.Frame(holder)
        holder.create_window(0, 0, window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: holder.configure(scrollregion=holder.bbox("all")))
        holder.bind("<Enter>", lambda e: holder.bind_all(
            "<MouseWheel>", lambda w: holder.yview_scroll(-1 if w.delta > 0 else 1, "units")))
        holder.bind("<Leave>", lambda e: holder.unbind_all("<MouseWheel>"))
        for widget in (holder, inner):
            widget.bind("<ButtonPress-1>", lambda e: holder.scan_mark(0, e.y))
            widget.bind("<B1-Motion>", lambda e: holder.scan_dragto(0, e.y, gain=1))
        inner.outer = outer
        return inner

    def _build_camera_settings(self, parent, remembered):
        from hardware.cameras import system_cameras
        box = ttk.LabelFrame(parent, text="Camera picture", padding=6)
        box.pack(fill="x", pady=(6, 0))
        sizes = ["Camera best"] + [f"{w}x{h}" for w, h in system_cameras.STANDARD_SIZES]
        current = (f"{remembered['camera_width']}x{remembered['camera_height']}"
                   if remembered["camera_width"] else "Camera best")
        if current not in sizes:
            sizes.append(current)
        self.size_choice = tk.StringVar(value=current)
        rates = ["Camera best", "5", "10", "15", "24", "30", "60"]
        self.rate_choice = tk.StringVar(value=str(remembered["camera_fps"]) if remembered["camera_fps"]
                                        else "Camera best")
        row = ttk.Frame(box)
        row.pack(fill="x")
        ttk.Label(row, text="Resolution").pack(side="left")
        ttk.Combobox(row, textvariable=self.size_choice, values=sizes, state="readonly", width=12).pack(
            side="left", padx=4)
        ttk.Label(row, text="Frames/s").pack(side="left", padx=(6, 0))
        ttk.Combobox(row, textvariable=self.rate_choice, values=rates, state="readonly", width=11).pack(
            side="left", padx=4)
        ttk.Button(row, text="Apply", command=self.apply_camera_settings).pack(side="left", padx=4)

    def apply_camera_settings(self):
        """Remember the chosen resolution and frame rate and reopen the camera in that mode."""
        from gui.core import preferences
        from hardware.cameras import system_cameras
        choice, rate = self.size_choice.get(), self.rate_choice.get()
        width, height = (0, 0) if choice == "Camera best" else (int(v) for v in choice.split("x"))
        fps = 0 if rate == "Camera best" else int(rate)
        preferences.update(camera_width=width, camera_height=height, camera_fps=fps)
        system_cameras.set_mode(width, height, fps)
        self._reader.stop()
        try:
            system_cameras.release(system_cameras.parse_source(self.source))
        except Exception:                                   # noqa: BLE001 - not a built-in camera; restart only
            pass
        self._reader = FrameReader(self.source, max_fps=fps)
        self._reader.start()
        self._tracker, self._tracked, self._tracked_size = type(self._tracker)(), [], None
        self._log(f"camera set to {choice}, {rate} frames per second; reopening")

    def save_allowed(self) -> bool:
        """Everything is always shown; profiles are created or strengthened
        only while a vault is unlocked on the Vault tab."""
        return bool(self.vault_unlocked())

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

    def _identify(self, frame, boxes, settings, regions=False, can_save=False):
        from biometrics.engine import auto_profiles
        from biometrics.engine.auto_profiles import UnknownFaceCollector
        try:
            records, key, store = self.identity_source()
            result = live_identify.identify_people(frame, records, key, regions=regions, boxes=boxes)
            result["made"], result["ask"], result["status"] = [], None, {}
            if not can_save:
                settings = None                             # no open vault: show everything, save nothing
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
                    result["made"] += auto_profiles.apply(planned, store, key, records, main_store=self.main_store,
                                                          relaxed=True)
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
                record, added, refused = enrollment.add_captures(by_id[who], "face", [path], key,
                                                                  allow_low_quality=True)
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
            if (not self._identifying
                    and time.monotonic() - self._last_identify >= IDENTIFY_SECONDS):
                self.identify_now()
        self.after(POLL_MS, self._tick)

    def _draw(self, frame):
        from hardware.connectors import contracts
        limit = PREVIEW_WIDTH
        picture = colour_ppm(frame, limit) or preview_ppm(frame["width"], frame["height"],
                                                         contracts.eight_bit(frame), limit)
        w, h, data = picture
        self._scale = frame["width"] / w
        self._photo = tk.PhotoImage(data=data, format="PPM")
        self.canvas.configure(width=w, height=h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self._photo, anchor="nw")
        tracked = self._follow(frame)
        found = {p["slot"]: p for p in self._shown["people"]}
        for track_id, box in tracked:
            left, top, right, bottom = (v / self._scale for v in box)
            person = found.get(track_id)
            if person is None:
                if track_id == GRAY_SLOT:
                    continue                                # nothing shown until a face is identified there
                self.canvas.create_rectangle(left, top, right, bottom, outline=EMPTY, width=1, dash=(4, 4))
                self.canvas.create_text(left + 2, top - 2, text=self._waiting_caption, fill=EMPTY, anchor="sw",
                                        font=("TkDefaultFont", 8))
                continue
            colour, caption = box_style(person)
            self.canvas.create_rectangle(left, top, right, bottom, outline=colour, width=3)
            self.canvas.create_rectangle(left, top - 18, left + 8 + 7 * len(caption), top, fill=colour, outline=colour)
            self.canvas.create_text(left + 4, top - 2, text=caption, fill="white", anchor="sw",
                                    font=("TkDefaultFont", 9, "bold"))
            parts = {r["region"]: r for r in person.get("regions", [])}
            for name, _modality, part_box in live_identify.region_boxes(box, frame["width"], frame["height"]):
                region = parts.get(name)
                if region is None:
                    continue
                r_left, r_top, r_right, r_bottom = (v / self._scale for v in part_box)   # follows the face
                r_colour = (colour_for(region["best"]["identity_id"]) if region["decision"] == "match"
                            else EMPTY if region["decision"] in ("not_enrolled", "no_reading") else UNKNOWN)
                self.canvas.create_rectangle(r_left, r_top, r_right, r_bottom, outline=r_colour, width=2)
                self.canvas.create_text(r_left + 2, r_top - 1, text=region_caption(region), fill=r_colour,
                                        anchor="sw", font=("TkDefaultFont", 8, "bold"))

    def _follow(self, frame) -> list:
        """[(person number, box)] for this frame: every face face_finder
        finds, numbered by the tracker so a box keeps its person as they
        move. Frames it cannot search (gray, infrared) use three fixed boxes.
        Searched at most every FIND_SECONDS; boxes in between are the last."""
        from biometrics.engine import face_finder
        now = time.monotonic()
        if now - self._found_at >= FIND_SECONDS or not self._tracked_size == (frame["width"], frame["height"]):
            self._found_at, self._tracked_size = now, (frame["width"], frame["height"])
            faces = face_finder.find_faces(frame)
            if faces is None:                               # no colour: try the middle of the picture only
                self._tracked = [(GRAY_SLOT, live_identify.guide_box(frame["width"], frame["height"]))]
            else:
                self._tracked = self._tracker.update(faces)
        return self._tracked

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
        can_save = self.save_allowed()
        if settings["enabled"] and not can_save and not self._said_locked:
            self._said_locked = True
            self._log("automatic profiles are on but nothing is saved until a vault is unlocked on the Vault tab")
        elif can_save:
            self._said_locked = False
        boxes = list(self._follow(latest[0]))
        threading.Thread(target=self._identify, args=(latest[0], boxes, settings,
                                                      True, can_save),
                         daemon=True).start()

    def _show_result(self, result):
        self._identifying = False
        self._last_identify = time.monotonic()
        if self._stop.is_set():
            return
        self.table.delete(*self.table.get_children())
        self._waiting_caption = "face -- unlock the keyring" if "error" in result else "checking..."
        if "error" in result:
            self.decision.configure(text=result["error"])
            self._log(result["error"])
            self._shown = {"people": [], "empty": []}
            return
        self._shown = result
        names = SlotNames()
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
                self._log(f"{names[slot]}: {status}")
        if result.get("ask"):
            self._ask_to_save(names, *result["ask"])

    def _ask_to_save(self, names, slot, planned, store, key, records):
        from biometrics.engine import auto_profiles, profile_storage
        label = planned["people"][0]["label"]
        where = profile_storage.location(profile_storage.load())
        yes = messagebox.askyesno(
            "Automatic Profiles", f"{names[slot].capitalize()} is not recognised.\n\n"
                                  f"Create {label} for them? Their face template is stored, sealed, in {where}.",
            parent=self)
        collector = self._collectors.pop(slot, None)
        if not yes:
            self._not_now[slot] = time.monotonic() + NOT_NOW_SECONDS
            self._log(f"{names[slot]}: not saved; asking again in {NOT_NOW_SECONDS} seconds")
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
                lines = auto_profiles.apply(planned, store, key, records, main_store=self.main_store, relaxed=True)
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
