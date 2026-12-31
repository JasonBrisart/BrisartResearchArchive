"""
File: gui/tests/test_capture_dialog.py

Purpose
-------
Checks the Capture Biometric window with a real Tk root: every biometric is
listed, choosing one shows its plan and connector, a capture from the
synthetic recorder is saved, a wrong connector box is refused, and typing
the phrase saves a typing-rhythm recording.

Requires a real Tk root and skips cleanly on a headless runner with no
display.

Communication / relationships
-----------------------------
Depends on: gui.widgets.capture_dialog, biometrics.capture.behaviour_recorder,
biometrics.engine.catalogue. Standard library: os, tempfile, unittest,
unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
None.

Edge cases
----------
The busy dialog is replaced by a direct call so captures finish inside the
test.

Known limitations
-----------------
Skipped where Tk has no display.

Examples
--------
::

    python -m unittest gui.tests.test_capture_dialog -v
"""

import os
import tempfile
import unittest
from unittest import mock


def _tk_display_available():
    try:
        import tkinter as tk
    except ImportError:
        return False
    try:
        root = tk.Tk()
    except Exception:
        return False
    root.destroy()
    return True


_HAS_DISPLAY = _tk_display_available()


def _direct(parent, work, on_success, on_error=None, message=""):
    try:
        value = work()
    except Exception as exc:
        on_error(exc)
        return
    on_success(value)


class _Event:
    def __init__(self, time, keysym, char):
        self.time, self.keysym, self.char = time, keysym, char


@unittest.skipUnless(_HAS_DISPLAY, "requires a Tk-capable display")
class CaptureDialogTests(unittest.TestCase):
    def setUp(self):
        import tkinter as tk
        from gui.widgets import capture_dialog
        self.module = capture_dialog
        self.root = tk.Tk()
        self.root.withdraw()
        self._dir = tempfile.TemporaryDirectory()
        self.saved = []
        patches = (mock.patch.object(capture_dialog, "run_in_background", _direct),
                   mock.patch.object(capture_dialog.messagebox, "showerror"))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.dialog = capture_dialog.CaptureDialog(self.root, folder=self._dir.name,
                                                   on_saved=lambda path, m: self.saved.append((m, path)))

    def tearDown(self):
        self.root.destroy()
        self._dir.cleanup()

    def _choose(self, modality):
        self.dialog._list.selection_clear(0, "end")
        self.dialog._list.selection_set(self.dialog._shown.index(modality))
        self.dialog._choose()

    def test_lists_everything_and_shows_the_plan(self):
        from biometrics.engine import catalogue
        self.assertEqual(self.dialog._list.size(), len(catalogue.ENTRIES))
        self._choose("brainwave")
        self.assertTrue(self.dialog._connector.get().startswith("openbci-cyton"))
        self.assertIn("EEG", self.dialog._how.get("1.0", "end"))

    def test_device_capture_and_refusal(self):
        self._choose("pulse_wave")
        self.dialog._connector.set("synthetic-recorder modality=pulse_wave")
        self.dialog._capture()
        self.assertEqual(self.saved[0][0], "pulse_wave")
        self.assertTrue(os.path.exists(self.saved[0][1]))
        self.dialog._connector.set("synthetic-recorder modality")
        self.dialog._capture()
        self.assertEqual(len(self.saved), 1)

    def test_typing_the_phrase(self):
        from biometrics.capture import behaviour_recorder
        self._choose("keystroke")
        self.dialog._capture()
        t = 0
        for char in behaviour_recorder.PHRASE:
            event = _Event(t, "space" if char == " " else char, char)
            self.dialog._key_down(event)
            event.time = t + 90
            self.dialog._key_up(event)
            t += 170
        self.dialog._finish()
        self.assertEqual(self.saved[-1][0], "keystroke")


if __name__ == "__main__":
    unittest.main()
