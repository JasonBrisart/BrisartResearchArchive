"""
File: biometrics/tests/test_fusion.py

Purpose
-------
Unit tests for biometrics/engine/fusion.py: margins are scaled per side of
each threshold, the combined decision lets a strong modality carry a near
miss and stops a lucky weak score, and a failed liveness or attack check
blocks acceptance.

Contains 7 test case(s) across 1 TestCase class(es).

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

Known limitations
-----------------
- Checks the arithmetic, not whether the weights suit real data.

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


if __name__ == "__main__":
    unittest.main()
