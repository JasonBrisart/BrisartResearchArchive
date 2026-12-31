"""
Brisart Research Archive -- Identity Tools: tests for biometrics/capture/behaviour_recorder.py.

Purpose
-------
Feeds pointer and key events, as the Capture Biometric window passes them,
into the recorders and checks the saved files are accepted by the mouse
movement, signature and typing-rhythm readers, and that too little input,
out-of-order times, auto-repeat and stray key releases are handled.

Communication / relationships
-----------------------------
Depends on: biometrics.capture.behaviour_recorder, biometrics.engine.modalities.
Standard library: math, random, tempfile, unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Covered above.

Known limitations
-----------------
Events are generated, not taken from a real window.

Examples
--------
::

    python -m unittest biometrics.tests.test_behaviour_recorder -v
"""

import math
import random
import tempfile
import unittest
from pathlib import Path

from biometrics.capture import behaviour_recorder as behaviour
from biometrics.engine import modalities


class BehaviourRecorderTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.folder = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def _mouse(self, seed):
        rng, rec, t = random.Random(seed), behaviour.PointerRecorder("mouse_dynamics"), 0
        for n in range(400):
            t += rng.randint(6, 25)
            rec.move(t, 260 + 200 * math.cos(n / 25), 150 + 120 * math.sin(n / 17))
            if n % 40 == 39:
                rec.press(t + 1, 0, 0)
                rec.release(t + 2, 0, 0)
        return rec

    def test_mouse_movement_is_read_and_two_sessions_compare(self):
        first = self._mouse(1).save(self.folder / "a.csv")
        second = self._mouse(2).save(self.folder / "b.csv")
        score = modalities.compare("mouse_dynamics", modalities.extract_from_path("mouse_dynamics", first),
                                   modalities.extract_from_path("mouse_dynamics", second))
        self.assertGreater(score, 0.5)
        self.assertEqual(first.read_text().splitlines()[0], "t_ms,x,y,buttons")

    def test_signature_keeps_strokes_and_lifts_only(self):
        rec, t = behaviour.PointerRecorder("signature"), 0
        rec.move(0, 1, 1)                                   # hovering before the pen goes down is not kept
        for stroke in range(3):
            rec.press(t, 20 + 60 * stroke, 40)
            for n in range(30):
                t += 10
                rec.move(t, 20 + 60 * stroke + 2 * n, 40 + 15 * math.sin(n / 3))
            t += 10
            rec.release(t, 0, 0)
            t += 150
            rec.move(t, 5, 5)
        rows = rec.rows()
        self.assertEqual(sum(1 for r in rows if r[3] == 0), 3)
        modalities.extract_from_path("signature", rec.save(self.folder / "sig.csv"))

    def test_merging_and_time_order(self):
        rec = behaviour.PointerRecorder("mouse_dynamics")
        rec.move(100, 1, 1)
        rec.move(102, 2, 2)                                 # within MIN_STEP_MS: replaces the last point
        rec.move(90, 9, 9)                                  # earlier than the last: ignored
        self.assertEqual(rec.rows(), [[102, 2.0, 2.0, 0]])
        with self.assertRaises(behaviour.RecordingError):
            rec.save(self.folder / "short.csv")
        self.assertFalse((self.folder / "short.csv").exists())

    def test_typing(self):
        rec, t = behaviour.KeystrokeRecorder(), 1000
        rec.up(990, "x")                                    # released before the window saw it pressed
        for char in behaviour.PHRASE:
            name = behaviour.key_name("space" if char == " " else char, "" if char == " " else char)
            rec.down(t, name)
            rec.down(t + 30, name)                          # auto-repeat
            rec.up(t + 80, name)
            t += 170
        self.assertEqual(rec.text(), behaviour.PHRASE)
        self.assertEqual(rec.rows()[0], ["b", 0, 80])
        path = rec.save(self.folder / "keys.csv")
        self.assertEqual(len(modalities.extract_from_path("keystroke", path)), modalities.vector_length("keystroke"))
        self.assertEqual(behaviour.key_name("comma", ","), "comma")
        self.assertEqual(behaviour.key_name("Shift_L", ""), "shift_l")


if __name__ == "__main__":
    unittest.main()
