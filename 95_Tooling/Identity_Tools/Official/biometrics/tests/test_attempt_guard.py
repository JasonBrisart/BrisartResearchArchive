"""
File: biometrics/tests/test_attempt_guard.py

Purpose
-------
Tests for biometrics/engine/attempt_guard.py and the replay, clearance and
guarded-verification logic in biometrics/engine/verification.py: an attempt
is charged before it is judged, so attempts started together cannot exceed
MAX_FAILURES and a killed process still costs one; lockouts double, success
clears the count, a damaged state file, a non-numeric time or a lock that
cannot be taken refuses rather than resets, unlock clears a lockout, probe
fingerprints are keyed and spot a repeated file. A probe whose features equal a
stored capture's, or score REPLAY_SCORE or more against it, is refused as a
replay (except DNA) and blocks fusion; a score that is not a number from 0 to
1 is refused; above standard clearance the liveness gate, the attack screen and
default thresholds cannot be loosened; verify_guarded counts every outcome.

Contains 38 test case(s) across 4 TestCase class(es) (a few run several
sub-cases).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.attempt_guard, fusion, verification
Standard library: json, os, tempfile, threading, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
A fake clock, so lockout timing is tested without waiting.

Edge cases
----------
- A clock moved back does not shorten a recorded lockout.
- The state file holds HMAC fingerprints, never the probe bytes.
- Sixty threads start an attempt at once against a fresh state: exactly
  MAX_FAILURES are let through.
- A lock file older than STALE_LOCK_SECONDS, left by a killed process, is
  removed; a fresh one makes the attempt wait and then be refused.

Known limitations
-----------------
- The verification checks are exercised with the sealed-store steps patched
  out (they need 97_Encryption); the CLI wiring needs a machine with the
  encryption folder.
- The concurrency test uses threads in one process; the lock is a file, so
  separate processes take the same path.

Examples
--------
::

    python -m unittest biometrics.tests.test_attempt_guard -v
"""

import json
import os
import tempfile
import threading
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

    def _attempt(self, matched=False, digests=None, identity="ann"):
        self.guard.begin(identity)
        return self.guard.finish(identity, matched, digests)

    def _fail(self, times):
        state = None
        for _ in range(times):
            state = self._attempt()
            self.clock.now += 1
        return state

    def test_max_failures_are_allowed_and_the_next_is_refused(self):
        self._fail(attempt_guard.MAX_FAILURES)
        with self.assertRaises(attempt_guard.LockedOut) as caught:
            self.guard.begin("ann")
        self.assertGreater(caught.exception.seconds_left, 0)
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.check("ann")
        self.guard.begin("bea")
        self.clock.now += attempt_guard.LOCKOUT_SECONDS + 1
        self.guard.check("ann")
        self.guard.begin("ann")

    def test_the_last_allowed_failure_locks_at_once(self):
        state = self._fail(attempt_guard.MAX_FAILURES)
        self.assertEqual(state["lockouts"], 1)
        self.assertEqual(state["failures"], 0)

    def test_old_failures_fall_out_of_the_window(self):
        self._fail(attempt_guard.MAX_FAILURES - 1)
        self.clock.now += attempt_guard.WINDOW_SECONDS + 1
        self._fail(attempt_guard.MAX_FAILURES - 1)
        self.guard.check("ann")

    def test_a_match_clears_the_count_and_the_doubling(self):
        self._fail(attempt_guard.MAX_FAILURES - 1)
        state = self._attempt(matched=True)
        self.assertEqual((state["failures"], state["lockouts"]), (0, 0))
        self._fail(attempt_guard.MAX_FAILURES - 1)
        self.guard.begin("ann")

    def test_lockouts_double_and_success_clears(self):
        first = self._fail(attempt_guard.MAX_FAILURES)
        self.assertEqual(first["lockouts"], 1)
        self.clock.now += attempt_guard.LOCKOUT_SECONDS + 1
        second = self._fail(attempt_guard.MAX_FAILURES)
        self.assertEqual(second["lockouts"], 2)
        self.assertGreaterEqual(second["locked_until"] - self.clock.now,
                                2 * attempt_guard.LOCKOUT_SECONDS - 10)
        self.clock.now = second["locked_until"] + 1
        self.assertEqual(self._attempt(matched=True)["lockouts"], 0)
        self.guard.check("ann")

    def test_an_attempt_that_never_finishes_stays_counted(self):
        for _ in range(attempt_guard.MAX_FAILURES):
            self.guard.begin("ann")
            self.clock.now += 1
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.begin("ann")

    def test_attempts_started_together_cannot_exceed_the_limit(self):
        allowed, refused = [], []
        barrier = threading.Barrier(60)

        def attempt():
            barrier.wait()
            try:
                self.guard.begin("ann")
                allowed.append(1)
            except attempt_guard.LockedOut:
                refused.append(1)

        threads = [threading.Thread(target=attempt) for _ in range(60)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(len(allowed), attempt_guard.MAX_FAILURES)
        self.assertEqual(len(refused), 60 - attempt_guard.MAX_FAILURES)

    def test_clock_moved_back_keeps_the_lockout(self):
        self._fail(attempt_guard.MAX_FAILURES)
        self.clock.now -= 5000
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.check("ann")
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.begin("ann")

    def test_damaged_state_locks_and_unlock_repairs(self):
        with open(self.path, "w") as handle:
            handle.write("{not json")
        with self.assertRaises(attempt_guard.LockedOut) as caught:
            self.guard.check("ann")
        self.assertIsNone(caught.exception.seconds_left)
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.begin("ann")
        with self.assertRaises(attempt_guard.LockedOut):
            self.guard.finish("ann", True)
        self.guard.reset("ann")
        self.guard.begin("ann")

    def test_a_tampered_entry_locks_instead_of_crashing_or_unlocking(self):
        bad_entries = [
            {"locked_until": "soon", "failures": [], "lockouts": 0, "probes": []},
            {"locked_until": None, "failures": [], "lockouts": 0, "probes": []},
            {"locked_until": float("nan"), "failures": [], "lockouts": 0, "probes": []},
            {"locked_until": 0.0, "failures": ["x"], "lockouts": 0, "probes": []},
            {"locked_until": 0.0, "failures": [], "lockouts": 10 ** 9, "probes": []},
            {"locked_until": 0.0, "failures": [], "lockouts": True, "probes": []},
            {"locked_until": 0.0, "failures": {}, "lockouts": 0, "probes": []},
            ["not", "an", "entry"],
        ]
        for entry in bad_entries:
            with self.subTest(entry=entry):
                with open(self.path, "w") as handle:
                    handle.write(json.dumps({"format": attempt_guard.FORMAT,
                                             "identities": {"ann": entry}}))
                with self.assertRaises(attempt_guard.LockedOut):
                    self.guard.begin("ann")
                with self.assertRaises(attempt_guard.LockedOut):
                    self.guard.check("ann")
                self.guard.begin("bea")  # one damaged entry does not lock others
                self.guard.reset("ann")
                self.guard.begin("ann")

    def test_a_lock_that_cannot_be_taken_refuses_the_attempt(self):
        lock = self.path + ".lock"
        with open(lock, "w") as handle:
            handle.write("held")
        with mock.patch.object(attempt_guard, "LOCK_WAIT_SECONDS", 0.05):
            with self.assertRaises(attempt_guard.LockedOut) as caught:
                self.guard.begin("ann")
        self.assertIsNone(caught.exception.seconds_left)
        self.assertFalse(os.path.exists(self.path))

    def test_a_stale_lock_from_a_killed_process_is_removed(self):
        lock = self.path + ".lock"
        with open(lock, "w") as handle:
            handle.write("held")
        old = os.path.getmtime(lock) - attempt_guard.STALE_LOCK_SECONDS - 5
        os.utime(lock, (old, old))
        self.guard.begin("ann")
        self.assertFalse(os.path.exists(lock))

    def test_the_lock_is_released_after_every_call(self):
        self._attempt()
        self.assertFalse(os.path.exists(self.path + ".lock"))
        self.guard.reset("ann")
        self.assertFalse(os.path.exists(self.path + ".lock"))
        self.guard.check("ann")
        self.assertFalse(os.path.exists(self.path + ".lock"))

    def test_reset_keeps_the_probe_history(self):
        self._attempt(digests={"face": "abc"})
        self.guard.reset("ann")
        self.assertEqual(self.guard.repeated("ann", {"face": "abc"}), ["face"])

    def test_a_state_file_written_before_1_54_0_is_still_read(self):
        with open(self.path, "w") as handle:
            json.dump({"format": attempt_guard.FORMAT, "identities": {"ann": {
                "failures": [self.clock.now - 10], "locked_until": 0.0, "lockouts": 1,
                "probes": ["abc"]}}}, handle)
        self.assertEqual(self.guard.begin("ann")["failures"], 2)
        self.assertEqual(self.guard.repeated("ann", {"face": "abc"}), ["face"])

    def test_probe_fingerprints_are_keyed_and_spot_repeats(self):
        probe = os.path.join(self._tmp.name, "p.pgm")
        with open(probe, "wb") as handle:
            handle.write(b"P5 2 2 255\n\x01\x02\x03\x04")
        one = self.guard.probe_digests(b"k" * 32, {"face": probe})
        other_key = self.guard.probe_digests(b"j" * 32, {"face": probe})
        self.assertNotEqual(one, other_key)
        self.assertEqual(self.guard.repeated("ann", one), [])
        self._attempt(True, one)
        self.assertEqual(self.guard.repeated("ann", one), ["face"])
        self.assertEqual(self.guard.repeated("bea", one), [])
        with open(self.path, "rb") as handle:
            self.assertNotIn(b"\x01\x02\x03\x04", handle.read())


def _vector_similarity(a, b):
    """A stand-in comparison: 1.0 for equal vectors, less as they differ."""
    return max(0.0, 1.0 - sum(abs(x - y) for x, y in zip(a, b)) / max(1, len(a)))


def _similarity(modality, a, b):
    return _vector_similarity(a, b)


class _SealedStorePatches:
    """Patches that stand in for the sealed template store and the extractor."""

    def run_with(self, stored, probe, call, modality="keystroke", compare=_similarity):
        payload = {"modality": modality, "vector": stored, "template_version": 1}
        with mock.patch.object(verification, "open_json", return_value=payload), \
                mock.patch.object(verification, "template_context", return_value=b""), \
                mock.patch.object(verification.modalities, "template_version", return_value=1), \
                mock.patch.object(verification.modalities, "extract_from_path", return_value=probe), \
                mock.patch.object(verification.modalities, "compare", side_effect=compare), \
                mock.patch.object(verification.modalities, "region_scores", return_value=None):
            return call()


class ReplayTests(unittest.TestCase, _SealedStorePatches):
    def _verify(self, modality, stored, probe, reject, compare=_similarity):
        record = {"identity_id": "x", "templates": {modality: {}}}
        return self.run_with(stored, probe, lambda: verification.verify_modality(
            record, modality, "p", b"k", 0.5, skip_attack_check=True, reject_replays=reject),
            modality=modality, compare=compare)

    def test_exact_copy_is_refused_only_when_asked(self):
        vector = [0.1, 0.2, 0.3]
        self.assertTrue(self._verify("keystroke", vector, list(vector), False)["matched"])
        refused = self._verify("keystroke", vector, list(vector), True)
        self.assertTrue(refused["replayed"])
        self.assertFalse(refused["matched"])
        self.assertEqual(refused["score"], 0.0)

    def test_a_copy_altered_a_little_is_refused_too(self):
        vector = [0.1, 0.2, 0.3]
        nudged = [0.1, 0.2, 0.30001]
        self.assertAlmostEqual(_vector_similarity(vector, nudged), 1.0, places=4)
        self.assertTrue(self._verify("keystroke", vector, nudged, False)["matched"])
        refused = self._verify("keystroke", vector, nudged, True)
        self.assertTrue(refused["replayed"])
        self.assertFalse(refused["matched"])

    def test_a_real_recapture_is_not_refused(self):
        vector = [0.1, 0.2, 0.3]
        recapture = [0.12, 0.19, 0.33]
        self.assertLess(_vector_similarity(vector, recapture), verification.REPLAY_SCORE)
        result = self._verify("keystroke", vector, recapture, True)
        self.assertNotIn("replayed", result)
        self.assertTrue(result["matched"])

    def test_the_line_sits_between_real_recaptures_and_altered_copies(self):
        self.assertGreater(verification.REPLAY_SCORE, 0.9949)
        self.assertLess(verification.REPLAY_SCORE, 0.9990)

    def test_the_replay_line_is_a_boundary(self):
        vector = [0.5]
        for score, replayed in ((verification.REPLAY_SCORE, True), (verification.REPLAY_SCORE - 1e-6, False)):
            with self.subTest(score=score):
                result = self._verify("keystroke", vector, [0.4], True, compare=lambda m, a, b, s=score: s)
                self.assertEqual(bool(result.get("replayed")), replayed)

    def test_dna_is_exempt(self):
        self.assertTrue(self._verify("dna", [1.0, 2.0], [1.0, 2.0], True)["matched"])

    def test_face_and_finger_vein_are_refused_for_an_exact_copy_only(self):
        for modality in verification.NEAR_COPY_EXEMPT:
            with self.subTest(modality=modality):
                vector = [0.1, 0.2, 0.3]
                exact = self._verify(modality, vector, list(vector), True)
                self.assertTrue(exact["replayed"])
                nudged = self._verify(modality, vector, [0.1, 0.2, 0.30001], True)
                self.assertNotIn("replayed", nudged)
                self.assertTrue(nudged["matched"])

    def test_the_near_copy_exemptions_are_exactly_the_readers_named(self):
        self.assertEqual(set(verification.NEAR_COPY_EXEMPT), {"face", "finger_vein"})
        self.assertEqual(set(verification.REPLAY_EXEMPT), {"dna"})
        self.assertFalse(set(verification.NEAR_COPY_EXEMPT) & set(verification.REPLAY_EXEMPT))

    def test_replay_blocks_fusion(self):
        combined = fusion.fuse([
            {"modality": "iris", "score": 0.99, "threshold": 0.72, "matched": True},
            {"modality": "face", "score": 0.0, "threshold": 0.78, "matched": False, "replayed": True},
        ])
        self.assertEqual(combined["blocked_by"], ["face"])
        self.assertFalse(combined["matched"])


class ScoreValidationTests(unittest.TestCase, _SealedStorePatches):
    def _verify(self, score):
        record = {"identity_id": "x", "templates": {"keystroke": {}}}
        return self.run_with([0.1], [0.2], lambda: verification.verify_modality(
            record, "keystroke", "p", b"k", 0.5, skip_attack_check=True),
            compare=lambda m, a, b: score)

    def test_a_score_that_is_not_a_number_from_0_to_1_is_refused(self):
        for bad in (float("nan"), float("inf"), float("-inf"), 1.5, -0.1, True, None, "0.9"):
            with self.subTest(score=bad):
                with self.assertRaises(verification.VerificationError):
                    self._verify(bad)

    def test_the_ends_of_the_range_are_scores(self):
        self.assertTrue(self._verify(1.0)["matched"])
        self.assertFalse(self._verify(0.0)["matched"])

    def test_fusion_refuses_a_score_it_cannot_trust(self):
        calibration = {"iris": {"genuine_mean": 1.0, "genuine_sd": 1.0,
                                "impostor_mean": -1.0, "impostor_sd": 1.0}}
        for bad in (float("nan"), float("inf"), -0.5, 1.5, True, None):
            with self.subTest(score=bad):
                with self.assertRaises(fusion.FusionError):
                    fusion.fuse([{"modality": "iris", "score": bad, "threshold": 0.72}])
                with self.assertRaises(fusion.FusionError):
                    fusion.fuse([{"modality": "iris", "score": bad, "threshold": 0.72}],
                                calibration=calibration)

    def test_fusion_refuses_a_threshold_that_lets_everything_through(self):
        for bad in (0.0, -0.1, float("nan"), 1.5, None):
            with self.subTest(threshold=bad):
                with self.assertRaises(fusion.FusionError):
                    fusion.fuse([{"modality": "iris", "score": 0.5, "threshold": bad}])

    def test_a_nan_score_no_longer_passes_as_perfect(self):
        with self.assertRaises(fusion.FusionError):
            fusion.fuse([{"modality": "iris", "score": float("nan"), "threshold": 0.72},
                         {"modality": "ear", "score": 0.0, "threshold": 0.79}])


class ClearanceAndGuardedVerifyTests(unittest.TestCase, _SealedStorePatches):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.guard = attempt_guard.AttemptGuard(os.path.join(self._tmp.name, "a.json"))
        self.record = {"identity_id": "x", "templates": {"keystroke": {}}}
        self.probe = os.path.join(self._tmp.name, "probe.csv")
        with open(self.probe, "wb") as handle:
            handle.write(b"key,down_ms,up_ms\na,0,100\n")

    def _guarded(self, stored, probe_vector, **options):
        return self.run_with(stored, probe_vector, lambda: verification.verify_guarded(
            self.guard, self.record, {"keystroke": self.probe}, b"k" * 32,
            skip_attack_check=True, **options))

    def test_above_standard_the_checks_cannot_be_loosened(self):
        cases = [{"allow_static": True}, {"skip_attack_check": True},
                 {"thresholds": {"keystroke": 0.01}}, {"thresholds": {"keystroke": float("nan")}}]
        for extra in cases:
            for level in ("elevated", "high"):
                with self.subTest(extra=extra, level=level):
                    options = {"skip_attack_check": False, **extra}
                    with self.assertRaises(verification.VerificationError):
                        verification.verify_identity(self.record, {"keystroke": self.probe}, b"k",
                                                     clearance=level, **options)

    def test_at_standard_they_can_be_and_a_higher_threshold_is_always_allowed(self):
        stored, probe = [0.1, 0.2], [0.12, 0.21]
        loose = self.run_with(stored, probe, lambda: verification.verify_identity(
            self.record, {"keystroke": self.probe}, b"k", thresholds={"keystroke": 0.01},
            skip_attack_check=True))
        self.assertTrue(loose["matched"])
        default = verification.modalities.default_threshold("keystroke")
        raised = self.run_with(stored, probe, lambda: verification.verify_identity(
            self.record, {"keystroke": self.probe}, b"k", thresholds={"keystroke": default + 0.1},
            clearance="elevated"))
        self.assertEqual(raised["results"][0]["threshold"], default + 0.1)

    def test_a_guarded_failure_is_counted_and_a_match_clears_it(self):
        stored = [0.1, 0.2]
        miss = self._guarded(stored, [0.9, 0.9])
        self.assertFalse(miss["matched"])
        self.assertEqual(miss["guard"]["failures"], 1)
        hit = self._guarded(stored, [0.12, 0.21])
        self.assertTrue(hit["matched"])
        self.assertEqual(hit["guard"]["failures"], 0)

    def test_repeated_failures_lock_the_identity_out(self):
        for _ in range(attempt_guard.MAX_FAILURES):
            self._guarded([0.1, 0.2], [0.9, 0.9])
        with self.assertRaises(attempt_guard.LockedOut):
            self._guarded([0.1, 0.2], [0.12, 0.21])

    def test_a_failed_verification_error_stays_counted(self):
        with self.assertRaises(verification.VerificationError):
            self._guarded([0.1, 0.2], [0.2], clearance="standard", thresholds={"keystroke": 2.0})
        self.assertEqual(self.guard.begin("x")["failures"], 2)

    def test_an_unreadable_probe_costs_nothing(self):
        with self.assertRaises(OSError):
            verification.verify_guarded(self.guard, self.record, {"keystroke": self.probe + ".missing"},
                                        b"k" * 32)
        self.assertEqual(self.guard.begin("x")["failures"], 1)

    def test_the_same_file_again_is_refused_when_asked(self):
        first = self._guarded([0.1, 0.2], [0.12, 0.21], clearance="standard", reject_replays=True)
        self.assertTrue(first["matched"])
        again = self._guarded([0.1, 0.2], [0.12, 0.21], reject_replays=True)
        self.assertEqual(again["replayed_files"], ["keystroke"])
        self.assertFalse(again["matched"])
        self.assertEqual(again["results"], [])
        self.assertIsNone(again["fusion"])

    def test_the_same_file_is_not_refused_unless_asked(self):
        self._guarded([0.1, 0.2], [0.12, 0.21])
        self.assertTrue(self._guarded([0.1, 0.2], [0.12, 0.21])["matched"])


if __name__ == "__main__":
    unittest.main()
