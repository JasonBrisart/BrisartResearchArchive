"""
File: biometrics/tests/test_fusion.py

Purpose
-------
Unit tests for biometrics/engine/fusion.py: margins are scaled per side of
each threshold, the combined decision lets a strong modality carry a near
miss and stops a lucky weak score, a failed liveness or attack check blocks
acceptance, one face counts once, calibrated evidence adds up and stays
monotonic, calibration files round-trip and reject bad numbers, and each
clearance level enforces its source, strength and contradiction rules.

Contains 17 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.fusion
Standard library: unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Hand-written result dicts in the shape verification returns.

Edge cases
----------
- margin(): 0 at the threshold, +1 at a perfect score, -1 at zero, clamped
  outside [0, 1].
- One modality: the combined decision equals its own.
- A strong iris and a near-miss keystroke are accepted; a lucky keystroke
  with a clearly failed iris is rejected.
- A failed liveness or a flagged presentation attack blocks a high score.
- An empty result list raises.
- A calibration missing a modality, a zero spread in a file, and an unknown
  clearance level raise.

Known limitations
-----------------
- Checks the arithmetic and the policies, not whether the weights or
  calibrations suit real data.

Examples
--------
::

    python -m unittest biometrics.tests.test_fusion -v
"""

import unittest

from biometrics.engine import fusion


def _result(modality, score, threshold, **extra):
    return {"modality": modality, "score": score, "threshold": threshold,
            "matched": score >= threshold, **extra}


class FusionTests(unittest.TestCase):
    def test_margin_scaling(self):
        self.assertEqual(fusion.margin(0.72, 0.72), 0.0)
        self.assertAlmostEqual(fusion.margin(1.0, 0.72), 1.0)
        self.assertAlmostEqual(fusion.margin(0.0, 0.72), -1.0)
        self.assertAlmostEqual(fusion.margin(0.86, 0.72), 0.5)
        self.assertAlmostEqual(fusion.margin(1.7, 0.5), 1.0)
        self.assertAlmostEqual(fusion.margin(-3.0, 0.5), -1.0)
        self.assertEqual(fusion.margin(1.0, 1.0), 0.0)

    def test_one_modality_decides_as_it_would_alone(self):
        for score in (0.5, 0.71, 0.72, 0.9):
            result = _result("iris", score, 0.72)
            self.assertEqual(fusion.fuse([result])["matched"], result["matched"])

    def test_strong_modality_carries_a_near_miss(self):
        combined = fusion.fuse([_result("iris", 0.90, 0.72), _result("keystroke", 0.46, 0.50)])
        self.assertTrue(combined["matched"])
        self.assertGreater(combined["score"], 0)
        self.assertEqual(combined["weights"], {"iris": 3.0, "keystroke": 0.75})

    def test_lucky_weak_score_does_not_carry_a_failed_strong_one(self):
        combined = fusion.fuse([_result("iris", 0.40, 0.72), _result("keystroke", 0.60, 0.50)])
        self.assertFalse(combined["matched"])

    def test_failed_liveness_blocks_acceptance(self):
        combined = fusion.fuse([
            _result("iris", 0.99, 0.72),
            _result("video", 0.0, 0.75, liveness={"is_live": False}),
        ])
        self.assertFalse(combined["matched"])
        self.assertEqual(combined["blocked_by"], ["video"])

    def test_presentation_attack_blocks_acceptance(self):
        combined = fusion.fuse([
            _result("fingerprint", 0.99, 0.80),
            _result("face", 0.0, 0.78, presentation_attack={"is_attack": True}),
            _result("dna", 1.0, 0.95),
        ])
        self.assertFalse(combined["matched"])
        self.assertEqual(combined["blocked_by"], ["face"])

    def test_empty_results_raise(self):
        with self.assertRaises(ValueError):
            fusion.fuse([])

    def test_one_face_counts_once(self):
        # Three passing views of one face cannot outvote a clearly failed iris.
        face_views = [_result("face", 0.95, 0.78), _result("periocular", 0.95, 0.70),
                      _result("video", 0.95, 0.75)]
        combined = fusion.fuse(face_views + [_result("iris", 0.10, 0.72)])
        self.assertEqual(sorted(combined["sources"]), ["face", "iris"])
        self.assertFalse(combined["matched"])


def _calibration(*names):
    # Genuine scores near 0.9, impostor scores near 0.3, for every name.
    entry = fusion.fit_calibration([0.86, 0.9, 0.93, 0.88, 0.91], [0.25, 0.3, 0.35, 0.28, 0.32])
    return {name: dict(entry) for name in names}


class CalibratedFusionTests(unittest.TestCase):
    def test_ratio_has_the_right_sign_and_is_clipped(self):
        entry = _calibration("iris")["iris"]
        self.assertGreater(fusion.log_likelihood_ratio(entry, 0.9), 0)
        self.assertLess(fusion.log_likelihood_ratio(entry, 0.3), 0)
        self.assertEqual(fusion.log_likelihood_ratio(entry, 1.0), fusion.LLR_CLIP)
        self.assertEqual(fusion.log_likelihood_ratio(entry, 0.0), -fusion.LLR_CLIP)

    def test_ratio_never_falls_as_the_score_rises(self):
        entry = fusion.fit_calibration([0.9, 0.92, 0.94], [0.1, 0.5, 0.8])  # wide impostors
        values = [fusion.log_likelihood_ratio(entry, i / 100) for i in range(101)]
        self.assertEqual(values, sorted(values))

    def test_independent_evidence_adds_up(self):
        cal = _calibration("iris", "keystroke")
        one = fusion.fuse([_result("iris", 0.75, 0.72)], cal)
        two = fusion.fuse([_result("iris", 0.75, 0.72), _result("keystroke", 0.75, 0.5)], cal)
        self.assertEqual(two["method"], "likelihood_ratio")
        self.assertGreater(two["score"], one["score"])

    def test_missing_modality_in_calibration_raises(self):
        with self.assertRaises(fusion.FusionError):
            fusion.fuse([_result("ear", 0.9, 0.7)], _calibration("iris"))

    def test_calibration_file_round_trip_and_merge(self):
        import tempfile, os, json
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cal.json")
            fusion.save_calibration(path, _calibration("iris"))
            fusion.save_calibration(path, _calibration("ear"))
            self.assertEqual(sorted(fusion.load_calibration(path)), ["ear", "iris"])
            with open(path, "w") as handle:
                json.dump({"format": fusion.CALIBRATION_FORMAT,
                           "modalities": {"iris": {"genuine_mean": 1, "genuine_sd": 0,
                                                   "impostor_mean": 0, "impostor_sd": 1}}}, handle)
            with self.assertRaises(fusion.FusionError):
                fusion.load_calibration(path)


class ClearanceTests(unittest.TestCase):
    def test_unknown_level_raises(self):
        with self.assertRaises(fusion.FusionError):
            fusion.fuse([_result("iris", 0.9, 0.72)], clearance="top-secret")

    def test_elevated_needs_two_independent_sources(self):
        alone = fusion.fuse([_result("iris", 0.99, 0.72)], clearance="elevated")
        self.assertFalse(alone["matched"])
        same_face = fusion.fuse([_result("face", 0.99, 0.78), _result("periocular", 0.99, 0.70)],
                                clearance="elevated")
        self.assertFalse(same_face["matched"])
        pair = fusion.fuse([_result("iris", 0.95, 0.72), _result("voice", 0.95, 0.8)],
                           clearance="elevated")
        self.assertTrue(pair["matched"], pair["policy_failures"])

    def test_high_needs_a_strong_modality_and_no_contradiction(self):
        weak = [_result("keystroke", 0.95, 0.5), _result("signature", 0.95, 0.45),
                _result("gait", 0.95, 0.6)]
        self.assertFalse(fusion.fuse(weak, clearance="high")["matched"])
        strong = weak[:2] + [_result("iris", 0.99, 0.72)]
        self.assertTrue(fusion.fuse(strong, clearance="high")["matched"])
        contradicted = strong + [_result("ear", 0.2, 0.7)]
        result = fusion.fuse(contradicted, clearance="high")
        self.assertFalse(result["matched"])
        self.assertTrue(any("ear" in f for f in result["policy_failures"]))

    def test_calibrated_high_needs_strong_combined_evidence(self):
        cal = _calibration("iris", "keystroke", "signature")
        borderline = [_result(m, 0.6, 0.5) for m in ("iris", "keystroke", "signature")]
        clear = [_result(m, 0.92, 0.5) for m in ("iris", "keystroke", "signature")]
        self.assertTrue(fusion.fuse(clear, cal, "high")["matched"])
        self.assertLess(fusion.fuse(borderline, cal, "high")["score"],
                        fusion.fuse(clear, cal, "high")["score"])


if __name__ == "__main__":
    unittest.main()
