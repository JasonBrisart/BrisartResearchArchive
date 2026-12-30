"""
File: gui/tests/test_face_unlock.py

Purpose
-------
Checks the face-unlock window's checking step without a display: with a
stand-in matcher, three agreeing checks of the right person call on_pass
with the biometrics key once; someone else never does; a locked keyring
is shown and unlocks nothing.

Communication / relationships
-----------------------------
Depends on: gui.widgets.face_unlock, biometrics.engine.biometric_unlock.
Standard library: unittest, unittest.mock.

Settings / parameters
---------------------
None.

Edge cases
----------
A locked keyring; the wrong person.

Known limitations
-----------------
- Skips where tkinter cannot be imported; the window is not opened, its
  methods are driven directly.

Examples
--------
python -m unittest gui.tests.test_face_unlock
"""
import unittest
from unittest import mock

try:
    from gui.widgets import face_unlock
except ImportError:                                         # no tkinter in this Python
    face_unlock = None


class _Label:
    text = ""

    def configure(self, text=""):
        self.text = text


def _frame(n):
    return {"width": 64, "height": 48, "bit_depth": 8, "samples": bytes([n * 20 % 256]) * (64 * 48),
            "spectrum": "visible", "timestamp_us": n, "illuminator_on": None, "tag": None}


@unittest.skipIf(face_unlock is None, "requires tkinter")
class FaceUnlockWindowTests(unittest.TestCase):
    def window(self, who, source):
        w = face_unlock.FaceUnlockWindow.__new__(face_unlock.FaceUnlockWindow)
        w.identity_source, w.label = source, "Jason"
        w.check = face_unlock.biometric_unlock.FaceCheck("jason")
        w.passed = []
        w.on_pass = w.passed.append
        w._busy, w._done, w._last = False, False, 0.0
        w.status = _Label()
        w._reader = mock.Mock()
        w.after = lambda ms, fn=None: fn() if fn else None
        w.destroy = lambda: None
        best = {"identity_id": who, "label": who.title(), "score": 0.98, "threshold": 0.93}
        self.patch = mock.patch.object(face_unlock.live_identify, "identify",
                                       return_value={"decision": "match", "best": best, "results": [best]})
        self.patch.start()
        self.addCleanup(self.patch.stop)
        return w

    def test_three_checks_of_the_right_person_unlock_once(self):
        w = self.window("jason", lambda: ([], b"K" * 32, None))
        for n in range(1, 6):
            w._check(_frame(n))
        self.assertEqual(w.passed, [b"K" * 32])

    def test_someone_else_never_unlocks(self):
        w = self.window("ben", lambda: ([], b"K" * 32, None))
        for n in range(1, 6):
            w._check(_frame(n))
        self.assertEqual(w.passed, [])
        self.assertIn("Ben", w.status.text)

    def test_a_locked_keyring_unlocks_nothing(self):
        def locked():
            raise ValueError("Unlock the biometrics keyring")
        w = self.window("jason", locked)
        w._check(_frame(1))
        self.assertEqual(w.passed, [])
        self.assertIn("Unlock the biometrics keyring", w.status.text)


if __name__ == "__main__":
    unittest.main()
