"""
File: gui/widgets/face_unlock.py

Purpose
-------
The camera window for vault face unlock (Vault tab > Unlock with Face, and
the confirmation step of Face Unlock Setup...). It shows the camera with
the face guide box, checks the face every IDENTIFY_SECONDS through
live_identify.identify(), counts agreeing checks with
biometric_unlock.FaceCheck, and calls on_pass() once the expected person
has been seen REQUIRED_MATCHES times in a row. It gives up after
TIMEOUT_SECONDS. Also the identity picker used by the setup.

Public interface:
- class FaceUnlockWindow(tk.Toplevel)(master, source, identity_source,
  identity_id, label, on_pass, title="Unlock with Face") -- on_pass(key)
  gets the biometrics master key on the main thread; the window closes
  itself first.
- choose_identity(parent, records) -> (identity_id, label) or None -- pick
  one identity that has a face enrolled.
- camera_source() -> the remembered camera when it is still there, else
  the first camera, else None.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.live_identify, biometric_unlock;
gui.widgets.live_view (FrameReader, preview_ppm); gui.core.preferences;
hardware.connectors.auto_detector, hardware.cameras.system_cameras.
Standard library: threading, time, tkinter.
Imported by: gui/tabs/tab_vault.py.
Covered by tests: gui/tests/test_face_unlock.py (the checking step with a
stand-in camera and matcher; skips without tkinter).

Settings / parameters
---------------------
- IDENTIFY_SECONDS = 0.8; TIMEOUT_SECONDS = 25; POLL_MS = 80.

Edge cases
----------
- A locked biometrics keyring, a camera error or the timeout is shown in
  the window; nothing is unlocked.
- Closing the window stops the camera reader; the camera stays connected
  if the Hardware tab connected it.

Known limitations
-----------------
- See biometrics/engine/biometric_unlock.py: a good photo or video of the
  person can pass.
- Not run on a real display in development (no Tk there).

Examples
--------
::

    FaceUnlockWindow(root, camera_source(), biometrics_tab.identity_source, "jason", "Jason", on_pass)
"""

import threading
import time
import tkinter as tk
from tkinter import ttk

from biometrics.engine import biometric_unlock, live_identify
from gui.widgets.live_view import FrameReader, preview_ppm

IDENTIFY_SECONDS = 0.8
TIMEOUT_SECONDS = 25
POLL_MS = 80


def camera_source():
    from gui.core import preferences
    from hardware.cameras import system_cameras
    from hardware.connectors import auto_detector
    remembered = auto_detector.camera_or_none(preferences.load()["camera_source"])
    if remembered:
        return remembered
    try:
        cameras = system_cameras.list_cameras()
    except system_cameras.CameraError:
        return None
    return system_cameras.source_for(cameras[0]["index"]) if cameras else None


def choose_identity(parent, records):
    from biometrics.identity.identity_record import has_modality
    faces = [(r["identity_id"], r.get("label", r["identity_id"])) for r in records if has_modality(r, "face")]
    if not faces:
        return None
    window = tk.Toplevel(parent)
    window.title("Who can unlock this vault?")
    window.transient(parent)
    ttk.Label(window, text="Pick the person whose face unlocks this vault:", padding=8).pack(anchor="w")
    box = tk.Listbox(window, height=min(12, len(faces)), width=48)
    for identity_id, label in faces:
        box.insert("end", f"{label}  ({identity_id})")
    box.pack(fill="both", expand=True, padx=8)
    picked = {}

    def ok():
        chosen = box.curselection()
        if chosen:
            picked["value"] = faces[chosen[0]]
        window.destroy()
    row = ttk.Frame(window, padding=8)
    row.pack(fill="x")
    ttk.Button(row, text="OK", command=ok).pack(side="right")
    ttk.Button(row, text="Cancel", command=window.destroy).pack(side="right", padx=4)
    window.grab_set()
    window.wait_window()
    return picked.get("value")


class FaceUnlockWindow(tk.Toplevel):
    def __init__(self, master, source, identity_source, identity_id, label, on_pass, title="Unlock with Face"):
        super().__init__(master)
        self.title(title)
        self.identity_source, self.on_pass = identity_source, on_pass
        self.check = biometric_unlock.FaceCheck(identity_id)
        self.label = label
        self._reader = FrameReader(source)
        self._busy, self._done = False, False
        self._last = 0.0
        self._started = time.monotonic()
        self._photo = None
        body = ttk.Frame(self, padding=10)
        body.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(body, width=360, height=270, background="black", highlightthickness=0)
        self.canvas.pack()
        ttk.Label(body, text=f"{label}: look straight at the camera and fill the box.").pack(anchor="w", pady=(6, 0))
        self.status = ttk.Label(body, text="Starting the camera...")
        self.status.pack(anchor="w")
        ttk.Button(body, text="Cancel", command=self.close).pack(anchor="e", pady=(6, 0))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._reader.start()
        self.after(POLL_MS, self._tick)

    def _tick(self):
        if self._done:
            return
        if time.monotonic() - self._started > TIMEOUT_SECONDS:
            self.status.configure(text="Not unlocked: time ran out. Try again or use the passphrase.")
            self._finish()
            return
        latest = self._reader.latest
        if self._reader.error:
            self.status.configure(text=f"Camera stopped: {self._reader.error}")
        elif latest is not None:
            self._draw(latest[0])
            if not self._busy and time.monotonic() - self._last >= IDENTIFY_SECONDS:
                self._busy = True
                threading.Thread(target=self._check, args=(latest[0],), daemon=True).start()
        self.after(POLL_MS, self._tick)

    def _draw(self, frame):
        from hardware.connectors import contracts
        w, h, data = preview_ppm(frame["width"], frame["height"], contracts.eight_bit(frame), 360)
        scale = frame["width"] / w
        self._photo = tk.PhotoImage(data=data, format="PPM")
        self.canvas.configure(width=w, height=h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self._photo, anchor="nw")
        left, top, right, bottom = (v / scale for v in live_identify.guide_box(frame["width"], frame["height"]))
        colour = "#1a7f37" if self.check.count else "#f2c037"
        self.canvas.create_rectangle(left, top, right, bottom, outline=colour, width=3)

    def _check(self, frame):
        try:
            records, key, _store = self.identity_source()
            result = live_identify.identify(frame, records, key)
            outcome = self.check.feed(result, live_identify.face_crop(frame)[2])
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            outcome, key = str(exc), None
        self.after(0, lambda: self._show(outcome, key))

    def _show(self, outcome, key):
        self._busy, self._last = False, time.monotonic()
        if self._done:
            return
        if outcome == "unlocked":
            self._finish()
            self.on_pass(key)
            return
        if outcome == "waiting":
            text = f"Recognised {self.label} ({self.check.count} of {self.check.required})..."
        else:
            text = f"Checking... ({outcome})"
        self.status.configure(text=text)

    def _finish(self):
        self._done = True
        self._reader.stop()
        self.after(1500 if self.check.count < self.check.required else 0, self.destroy)

    def close(self):
        self._done = True
        self._reader.stop()
        self.destroy()
