"""
File: biometrics/tests/test_benchmark.py

Purpose
-------
Tests for biometrics/engine/benchmark.py: parameters are checked, rates carry
counts and a 95% upper bound, a run on the fast record modalities produces
every section of the report, and the calibration it fits is usable by fusion
and the CLI's calibration file; the ``benchmark`` command writes its report
and calibration; ``verify`` takes ``--clearance`` and ``--calibration``; and
verify_identity lets the clearance level decide.

Contains 10 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app
- biometrics.engine.benchmark, fusion, verification
Standard library: contextlib, io, json, os, tempfile, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Six synthetic people x 3 captures of keystroke, signature and breath -- the
fastest generators -- so the run takes a few seconds.

Edge cases
----------
- Unknown and non-benchmarkable modalities, too few people and a capture
  count out of range raise.
- verify_identity is exercised with verify_modality patched out, because
  real verification needs the sealed store; the end-to-end path is covered
  by the flow tests.
- upper_bound(0, n) is about 3.84/n for large n (Wilson), and 1.0 for no
  trials.

Known limitations
-----------------
- Checks that the report is complete and consistent, not that synthetic rates
  mean anything for real captures. The image modalities are left to the CLI
  smoke run because they take about a second per capture.

Examples
--------
::

    python -m unittest biometrics.tests.test_benchmark -v
"""

import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

from biometrics import app
from biometrics.engine import benchmark, fusion, verification

FAST = ["keystroke", "signature", "breath"]


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = benchmark.run(FAST, people=6, captures=3, seed="test-benchmark")

    def test_bad_parameters_raise(self):
        for kwargs in ({"modality_names": ["voice"]}, {"modality_names": ["nope"]},
                       {"modality_names": []}, {"modality_names": FAST, "people": 3},
                       {"modality_names": FAST, "captures": 1},
                       {"modality_names": FAST, "target_far": 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(benchmark.BenchmarkError):
                benchmark.run(**kwargs)

    def test_upper_bound(self):
        self.assertEqual(benchmark.upper_bound(0, 0), 1.0)
        self.assertAlmostEqual(benchmark.upper_bound(0, 3000), 3.84 / 3000, delta=0.0001)
        self.assertGreater(benchmark.upper_bound(5, 100), 0.05)

    def test_trial_counts_follow_the_split(self):
        r = self.report
        self.assertEqual((r["calibration_people"], r["test_people"]), (3, 3))
        self.assertEqual(r["genuine_trials"], 3 * 2)        # 3 people x 2 probes
        self.assertEqual(r["impostor_trials"], 3 * 2 * 2)   # x 2 other people

    def test_every_section_is_reported(self):
        r = self.report
        self.assertEqual(sorted(r["per_modality"]), sorted(FAST))
        rules = [row["rule"] for row in r["decisions"]]
        self.assertIn("every modality must match", rules)
        for level in fusion.CLEARANCE_LEVELS:
            self.assertIn(f"calibrated, {level} clearance", rules)
        self.assertEqual(r["attacks"], {})   # none of these is a camera modality
        for row in r["decisions"]:
            self.assertEqual(row["far"]["trials"], r["impostor_trials"])
            self.assertLessEqual(row["far"]["rate"], row["far"]["upper_95"])

    def test_calibration_is_usable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cal.json")
            fusion.save_calibration(path, self.report["calibration"])
            cal = fusion.load_calibration(path)
        results = [{"modality": m, "score": 0.95, "threshold": 0.5, "matched": True} for m in FAST]
        self.assertEqual(fusion.fuse(results, cal)["method"], "likelihood_ratio")

    def test_summary_mentions_the_synthetic_limit(self):
        text = "\n".join(benchmark.summary_lines(self.report))
        self.assertIn("synthetic people only", text)
        self.assertIn("note:", text)   # 12 impostor attempts cannot show 0.1%



class CommandLineTests(unittest.TestCase):
    def test_benchmark_command_writes_report_and_calibration(self):
        with tempfile.TemporaryDirectory() as tmp:
            report, cal = os.path.join(tmp, "r.json"), os.path.join(tmp, "c.json")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                status = app.main(["benchmark", "--modalities", "keystroke", "breath",
                                   "--people", "4", "--report-json", report,
                                   "--calibration-out", cal])
            self.assertEqual(status, 0)
            self.assertIn("calibrated, high clearance", printed.getvalue())
            with open(report, encoding="utf-8") as handle:
                self.assertEqual(json.load(handle)["people"], 4)
            self.assertEqual(sorted(fusion.load_calibration(cal)), ["breath", "keystroke"])

    def test_verify_accepts_clearance_and_calibration(self):
        args = app.build_parser().parse_args(
            ["verify", "someone", "--iris", "eye.pgm", "--clearance", "high",
             "--calibration", "cal.json"])
        self.assertEqual((args.clearance, args.calibration), ("high", "cal.json"))
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            app.build_parser().parse_args(["verify", "someone", "--clearance", "secret"])


class VerificationWiringTests(unittest.TestCase):
    """verify_identity hands the clearance to fusion and lets it decide."""

    def _verify(self, scores, **kwargs):
        def fake(record, modality, probe, key, threshold=None, **_kw):
            return {"modality": modality, "score": scores[modality], "threshold": 0.7,
                    "matched": scores[modality] >= 0.7}
        with mock.patch.object(verification, "verify_modality", side_effect=fake):
            return verification.verify_identity({"identity_id": "x"}, dict.fromkeys(scores, "p"),
                                                b"k", **kwargs)

    def test_clearance_decides(self):
        lone = self._verify({"iris": 0.99}, clearance="elevated")
        self.assertEqual(lone["decision"], "fusion")
        self.assertFalse(lone["matched"])
        pair = self._verify({"iris": 0.99, "voice": 0.95}, clearance="elevated")
        self.assertTrue(pair["matched"])

    def test_bad_calibration_is_a_verification_error(self):
        with self.assertRaises(verification.VerificationError):
            self._verify({"ear": 0.9}, calibration={"iris": {}})


if __name__ == "__main__":
    unittest.main()
