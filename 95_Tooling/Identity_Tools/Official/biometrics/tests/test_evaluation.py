"""
File: biometrics/tests/test_evaluation.py

Purpose
-------
Unit tests for biometrics/engine/evaluation.py and the ``evaluate`` command:
a folder of synthetic DNA profiles, one sub-folder per person, gives the
expected pair counts and clean separation, failed captures are listed, and
unusable data sets are refused with a reason.

Contains 6 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.evaluation, biometrics.app
- biometrics.samples.record_samples (synthetic DNA profiles)
Standard library: argparse, contextlib, io, json, pathlib, tempfile,
unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Four people with three captures each (DNA, which extracts in milliseconds),
plus one unreadable file.

Edge cases
----------
- 12 genuine and 54 impostor pairs; equal-error rate 0; the suggested
  threshold meets the target; the curve runs from 0.00 to 1.00.
- The unreadable file is listed in failed_captures and does not stop the run.
- Impostor pairs are sampled down to max_impostor_pairs, deterministically.
- A missing folder, one person only, no person with two captures, and a
  target outside (0, 1) raise EvaluationError.
- The command writes the curve CSV and the JSON report.

Known limitations
-----------------
- DNA separates synthetic people perfectly, so the error rates here are all
  zero; the arithmetic of non-zero rates is covered by rates_at().

Examples
--------
::

    python -m unittest biometrics.tests.test_evaluation -v
"""

import argparse
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from biometrics import app
from biometrics.engine import evaluation, fusion
from biometrics.samples import record_samples


def _data_set(root: Path, people=4, captures=3):
    for p in range(people):
        folder = root / f"person{p}"
        folder.mkdir(parents=True)
        for c in range(captures):
            record_samples.write_dna_sample(folder / f"c{c}.csv", f"eval-{p}", capture=c)


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "data"
        _data_set(self.root)
        (self.root / "person0" / "broken.csv").write_text("not,a,profile\n")
        (self.root / "person0" / ".hidden").write_text("ignored")

    def tearDown(self):
        self._tmp.cleanup()

    def test_report_on_a_separable_data_set(self):
        report = evaluation.evaluate("dna", self.root, target_far=0.001)
        self.assertEqual((report["subjects"], report["captures"]), (4, 12))
        self.assertEqual((report["genuine_pairs"], report["impostor_pairs"]), (12, 54))
        self.assertEqual((report["far"], report["frr"], report["eer"]), (0.0, 0.0, 0.0))
        self.assertIsNotNone(report["suggested_threshold"])
        self.assertEqual(report["frr_at_suggested"], 0.0)
        self.assertEqual([p["threshold"] for p in report["curve"]][::50], [0.0, 0.5, 1.0])
        self.assertEqual(len(report["failed_captures"]), 1)
        self.assertTrue(report["failed_captures"][0]["path"].endswith("broken.csv"))

    def test_rates_at(self):
        self.assertEqual(evaluation.rates_at([0.9, 0.4], [0.1, 0.6], 0.5), (0.5, 0.5))

    def test_impostor_sampling_is_deterministic(self):
        first = evaluation.evaluate("dna", self.root, max_impostor_pairs=10)
        second = evaluation.evaluate("dna", self.root, max_impostor_pairs=10)
        self.assertTrue(first["impostor_pairs_sampled"])
        self.assertEqual(first["impostor_pairs"], 10)
        self.assertEqual(first["impostor_scores"], second["impostor_scores"])

    def test_unusable_data_sets_are_refused(self):
        with self.assertRaises(evaluation.EvaluationError):
            evaluation.evaluate("dna", self.root / "missing")
        one = Path(self._tmp.name) / "one"
        _data_set(one, people=1)
        with self.assertRaises(evaluation.EvaluationError):
            evaluation.evaluate("dna", one)
        single = Path(self._tmp.name) / "single"
        _data_set(single, people=3, captures=1)
        with self.assertRaises(evaluation.EvaluationError):
            evaluation.evaluate("dna", single)
        for bad in (0, 1, 1.5, True):
            with self.assertRaises(evaluation.EvaluationError):
                evaluation.evaluate("dna", self.root, target_far=bad)

    def test_curve_csv(self):
        text = evaluation.curve_csv(evaluation.evaluate("dna", self.root))
        lines = text.splitlines()
        self.assertEqual(lines[0], "threshold,far,frr")
        self.assertEqual(len(lines), 102)

    def test_evaluate_command_writes_its_outputs(self):
        out = Path(self._tmp.name)
        args = argparse.Namespace(
            modality="dna", data_dir=str(self.root), threshold=None, target_far=0.01,
            max_impostor_pairs=20000, curve_csv=str(out / "curve.csv"),
            report_json=str(out / "report.json"), calibration_out=str(out / "cal.json"))
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(app.command_evaluate(args), 0)
        self.assertIn("4 people, 12 captures", printed.getvalue())
        self.assertTrue((out / "curve.csv").read_text().startswith("threshold,far,frr"))
        self.assertEqual(json.loads((out / "report.json").read_text())["genuine_pairs"], 12)
        self.assertEqual(list(fusion.load_calibration(out / "cal.json")), ["dna"])


if __name__ == "__main__":
    unittest.main()
