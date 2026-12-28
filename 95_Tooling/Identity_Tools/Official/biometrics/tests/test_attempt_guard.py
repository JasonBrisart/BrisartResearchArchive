"""
File: biometrics/tests/test_attempt_guard.py

Purpose
-------
Tests for biometrics/engine/attempt_guard.py and the replay checks in
biometrics/engine/verification.py: failures lock an identity out after
MAX_FAILURES within the window, lockouts double, success clears the count, a
damaged state file locks rather than resets, unlock clears a lockout, probe
fingerprints are keyed and spot a repeated file, and a probe whose features
equal a stored capture exactly is refused as a replay (except DNA) and
blocks fusion.

Contains 9 test case(s) across 2 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.attempt_guard, fusion, verification
Standard library: os, tempfile, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
A fake clock, so lockout timing is tested without waiting.

Edge cases
----------
- A clock moved back does not shorten a recorded lockout.
- The state file holds HMAC fingerprints, never the probe bytes.

Known limitations
-----------------
- The replay check in verify_modality is exercised with the sealed-store
  steps patched out (they need 97_Encryption); the CLI wiring needs a
  machine with the encryption folder.

Examples
--------
::

    python -m unittest biometrics.tests.test_attempt_guard -v
"""

import os
import tempfile
import unittest
from unittest import mock

from biometrics.engine import attempt_guard, fusion, verification


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class AttemptGuardTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "attempts.json")
        self.clock = Clock()
        self.guard = attempt_guard.AttemptGuard(self.path, clock=self.clock)

    def _fail(self, times):
        state = None
        for _ in range(times):
            state = self.guard.record("ann", False)
            self.clock.now += 1
        return state

    def test_lockout_after_max_failures_and_expiry(self):
        self._fail(attempt_guard.MAX_FAILURES - 1)
        self.guard.check("ann")
        self._fail(1)
        with self.assertRaises(attempt_guard.LockedOut) as caught:
            self.guard.check("ann")
        self.assertGreater(caught.exception.seconds_left, 0)
        self.guard.check("bea")
        self.clock.now += attempt_guard.LOCKOUT_SECONDS + 1
        self.guard.check("ann")

    def test_old_failures_fall_out_of_the_window(self):
        self._fail(attempt_guard.MAX_FAILURES - 1)
        self.clock.now += attempt_guard.WINDOW_SECONDS + 1
        self._fail(1)
        self.guard.check("ann")

    def test_lockouts_double_and_success_clears(self):
        first = self._fail(attempt_guard.MAX_FAILURES)
        self.assertEqual(first["lockouts"], 1)
        self.clock.now += attempt_guard.LOCKOUT_SECONDS + 1
        second = self._fail(attempt_guard.MAX_FAILURES)
        self.assertEqual(second["lockouts"], 2)
        self.assertGreaterEqual(second["locked_until"] - self.clock.now,
                                2 * attempt_guard.LOCKOUT_SECONDS - 10)
        self.clock.now = second["locked_until"] + 1
        self.assertEqual(self.guard.record("ann", True)["lockouts"], 0)
        self.guard.check("ann")

    def test_clock_moved_back_keeps_the_lockout(self):
        self._fail(attempt_guard.MAX_FAILURES)
        self.clock.now -= 5000
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.check("ann")

    def test_damaged_state_locks_and_unlock_repairs(self):
        with open(self.path, "w") as handle:
            handle.write("{not json")
        with self.assertRaises(attempt_guard.LockedOut) as caught:
            self.guard.check("ann")
        self.assertIsNone(caught.exception.seconds_left)
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.record("ann", True)
        self.guard.reset("ann")
        self.guard.check("ann")

    def test_probe_fingerprints_are_keyed_and_spot_repeats(self):
        probe = os.path.join(self._tmp.name, "p.pgm")
        with open(probe, "wb") as handle:
            handle.write(b"P5 2 2 255\n\x01\x02\x03\x04")
        one = self.guard.probe_digests(b"k" * 32, {"face": probe})
        other_key = self.guard.probe_digests(b"j" * 32, {"face": probe})
        self.assertNotEqual(one, other_key)
        self.assertEqual(self.guard.repeated("ann", one), [])
        self.guard.record("ann", True, one)
        self.assertEqual(self.guard.repeated("ann", one), ["face"])
        self.assertEqual(self.guard.repeated("bea", one), [])
        with open(self.path, "rb") as handle:
            self.assertNotIn(b"\x01\x02\x03\x04", handle.read())


class ReplayTests(unittest.TestCase):
    def _verify(self, modality, stored, probe, reject):
        record = {"identity_id": "x", "templates": {modality: {}}}
        payload = {"modality": modality, "vector": stored, "template_version": 1}
        with mock.patch.object(verification, "open_json", return_value=payload), \
                mock.patch.object(verification, "template_context", return_value=b""), \
                mock.patch.object(verification.modalities, "template_version", return_value=1), \
                mock.patch.object(verification.modalities, "extract_from_path", return_value=probe), \
                mock.patch.object(verification.modalities, "compare", return_value=1.0), \
                mock.patch.object(verification.modalities, "region_scores", return_value=None):
            return verification.verify_modality(record, modality, "p", b"k", 0.5,
                                                skip_attack_check=True, reject_replays=reject)

    def test_exact_copy_is_refused_only_when_asked(self):
        vector = [0.1, 0.2, 0.3]
        self.assertTrue(self._verify("keystroke", vector, list(vector), False)["matched"])
        refused = self._verify("keystroke", vector, list(vector), True)
        self.assertTrue(refused["replayed"])
        self.assertFalse(refused["matched"])
        self.assertTrue(self._verify("keystroke", vector, [0.1, 0.2, 0.30001], True)["matched"])

    def test_dna_is_exempt(self):
        self.assertTrue(self._verify("dna", [1.0, 2.0], [1.0, 2.0], True)["matched"])

    def test_replay_blocks_fusion(self):
        combined = fusion.fuse([
            {"modality": "iris", "score": 0.99, "threshold": 0.72, "matched": True},
            {"modality": "face", "score": 0.0, "threshold": 0.78, "matched": False, "replayed": True},
        ])
        self.assertEqual(combined["blocked_by"], ["face"])
        self.assertFalse(combined["matched"])


if __name__ == "__main__":
    unittest.main()
