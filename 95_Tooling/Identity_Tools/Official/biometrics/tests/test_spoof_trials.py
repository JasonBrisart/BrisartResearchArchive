"""
File: biometrics/tests/test_spoof_trials.py

Purpose
-------
Tests for biometrics/engine/spoof_trials.py and the ``spoof-trials`` command:
a small run over readers of every file type finds no defects; the trials
really do catch the weaknesses they exist for (a replay check that only
compares exactly, a reader that accepts an empty or foreign file, an attack
screen that misses a pattern, a genuine capture turned away as a replay); the
report is repeatable from its seed; bad parameters are refused before
anything is generated; the alteration and probe builders cover every file type
and every modality, and the first alteration of a table moves only the measurement numbers, by
an amount a person could make without meaning to.

Contains 28 test case(s) across 3 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app (command_spoof_trials, build_parser)
- biometrics.engine.spoof_trials, verification, modalities
- biometrics.features.presentation_attack
- biometrics.samples.sample_generator
Standard library: argparse, contextlib, io, json, pathlib, tempfile, unittest,
unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Three people and two captures per modality, as small as run() allows, with a
reader of each file type: keystroke and saliva (tables), heart_sound (audio),
face and palm_vein (pictures, with the attack screen), gait (video) and
dna (replay-exempt).

Edge cases
----------
- A run whose replay line is set above any possible score (the 1.53.1
  behaviour: exact equality only) must report a replay defect for every file
  type it tries.
- A comparison patched to always return 1.0, with a reader that no longer
  refuses an empty file, must make the empty-probe and foreign-probe trials
  report defects.
- The attack screen's threshold raised to 1.0 must make the screen trials
  report missed attacks.
- The process pool (workers above 1) is not started here; the parameter
  check is.

Known limitations
-----------------
- The full run over all fifty modalities is too slow for the suite; it is the
  command's job (``python cli.py biometrics spoof-trials``).
- The sealed template store is not involved: the trials use the extractors
  and comparisons directly, and verify_modality's replay logic is tested in
  test_attempt_guard.py with the store patched out.

Examples
--------
::

    python -m unittest biometrics.tests.test_spoof_trials -v
"""

import argparse
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics import app
from biometrics.engine import modalities, spoof_trials, verification
from biometrics.features import presentation_attack
from biometrics.samples import sample_generator

FAST = ["keystroke", "saliva", "heart_sound", "dna"]


def _run(names, **kwargs):
    return spoof_trials.run(names, people=3, captures=2, seed=kwargs.pop("seed", "unit"), **kwargs)


class SpoofTrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = _run(FAST)

    def test_a_small_run_over_tables_and_audio_finds_no_defects(self):
        self.assertEqual(self.report["defects"], [])
        self.assertEqual(self.report["modalities"], FAST)
        self.assertGreater(self.report["trials"], 0)

    def test_the_report_has_every_section_for_every_modality(self):
        for name in FAST:
            with self.subTest(modality=name):
                result = self.report["per_modality"][name]
                for section in ("genuine", "impostor", "replay", "morph", "empty", "cross_modality",
                                "comparison"):
                    self.assertIn(section, result)
                self.assertEqual(result["genuine"]["trials"], 3)
                self.assertEqual(result["impostor"]["trials"], 6)

    def test_dna_is_exempt_from_the_replay_trials(self):
        self.assertEqual(self.report["per_modality"]["dna"]["replay"], {"exempt": True})
        self.assertNotIn("exempt", self.report["per_modality"]["saliva"]["replay"])

    def test_tables_have_no_morph_and_audio_does(self):
        self.assertFalse(self.report["per_modality"]["keystroke"]["morph"]["tried"])
        self.assertTrue(self.report["per_modality"]["heart_sound"]["morph"]["tried"])

    def test_the_enrolled_file_and_the_smallest_alteration_are_refused(self):
        for name in ("keystroke", "saliva", "heart_sound"):
            with self.subTest(modality=name):
                replay = self.report["per_modality"][name]["replay"]
                self.assertTrue(replay["exact_refused"])
                first = replay["steps"][0]
                self.assertTrue(first["flagged"] or first["score"] < modalities.default_threshold(name))

    def test_genuine_recaptures_stay_below_the_replay_line(self):
        for name in FAST:
            with self.subTest(modality=name):
                genuine = self.report["per_modality"][name]["genuine"]
                self.assertEqual(genuine["refused_as_replay"]["errors"], 0)
                if name not in verification.REPLAY_EXEMPT:
                    self.assertGreater(genuine["replay_margin"], 0)

    def test_the_same_seed_gives_the_same_report(self):
        again = _run(["keystroke", "heart_sound"])
        for name in ("keystroke", "heart_sound"):
            self.assertEqual(again["per_modality"][name], self.report["per_modality"][name])

    def test_a_different_seed_gives_different_people(self):
        other = _run(["keystroke"], seed="another")
        self.assertNotEqual(other["per_modality"]["keystroke"]["genuine"],
                            self.report["per_modality"]["keystroke"]["genuine"])

    def test_an_exact_only_replay_check_is_caught(self):
        with mock.patch.object(verification, "REPLAY_SCORE", 2.0):
            report = _run(["saliva", "heart_sound"])
        found = {d["modality"] for d in report["defects"] if d["trial"] == "replay"}
        self.assertEqual(found, {"saliva", "heart_sound"})

    def test_a_replay_line_that_turns_real_people_away_is_caught(self):
        with mock.patch.object(verification, "REPLAY_SCORE", 0.0):
            report = _run(["keystroke"])
        self.assertIn("genuine", {d["trial"] for d in report["defects"]})

    def test_a_reader_that_accepts_an_empty_or_foreign_file_is_caught(self):
        real = modalities.extract_from_path

        def extract(modality, path):
            if Path(path).name.startswith("empty"):
                return [0.0]
            return real(modality, path)

        with mock.patch.object(modalities, "compare", return_value=1.0), \
                mock.patch.object(modalities, "extract_from_path", side_effect=extract):
            report = _run(["breath"])
        trials = {d["trial"] for d in report["defects"]}
        self.assertIn("empty probe", trials)
        self.assertIn("foreign probe", trials)

    def test_readers_that_refuse_empty_and_foreign_files_pass(self):
        for name in ("keystroke", "heart_sound"):
            with self.subTest(modality=name):
                result = self.report["per_modality"][name]
                self.assertTrue(result["empty"]["refused_by_reader"])
                self.assertEqual(result["empty"]["accepted"], 0)

    def test_a_score_outside_the_range_is_caught(self):
        with mock.patch.object(modalities, "compare", return_value=1.5):
            report = _run(["keystroke"])
        self.assertIn("score range", {d["trial"] for d in report["defects"]})

    def test_a_capture_that_does_not_match_itself_is_caught(self):
        real = modalities.compare

        def compare(modality, a, b):
            return 0.5 if a == b else real(modality, a, b)

        with mock.patch.object(modalities, "compare", side_effect=compare):
            report = _run(["keystroke"])
        self.assertIn("comparison", {d["trial"] for d in report["defects"]})

    def test_the_attack_screen_is_tried_on_a_camera_modality_and_passes(self):
        report = _run(["palm_vein"])
        self.assertEqual(report["defects"], [])
        screen = report["per_modality"]["palm_vein"]["screen"]
        self.assertEqual(screen["genuine_flagged"]["errors"], 0)
        self.assertEqual(len(screen["attacks"]), 5)
        for name, tally in screen["attacks"].items():
            with self.subTest(attack=name):
                self.assertEqual(tally["caught"], tally["trials"])
                self.assertGreaterEqual(tally["lowest_score"], presentation_attack.PATTERN_THRESHOLD)

    def test_an_attack_screen_that_misses_is_caught(self):
        with mock.patch.object(presentation_attack, "PATTERN_THRESHOLD", 1.0):
            report = _run(["palm_vein"])
        self.assertIn("attack screen", {d["trial"] for d in report["defects"]})

    def test_a_video_reader_is_tried(self):
        report = _run(["gait"])
        self.assertEqual(report["defects"], [])
        self.assertTrue(report["per_modality"]["gait"]["morph"]["tried"])

    def test_bad_parameters_are_refused_before_anything_is_made(self):
        bad = [
            dict(modality_names=[]),
            dict(modality_names=["nothing"]),
            dict(modality_names=["keystroke"], people=2),
            dict(modality_names=["keystroke"], people=spoof_trials.MAX_PEOPLE + 1),
            dict(modality_names=["keystroke"], people=True),
            dict(modality_names=["keystroke"], captures=1),
            dict(modality_names=["keystroke"], captures=spoof_trials.MAX_CAPTURES + 1),
            dict(modality_names=["keystroke"], seed=""),
            dict(modality_names=["keystroke"], workers=0),
            dict(modality_names=["keystroke"], workers=65),
            dict(modality_names=["keystroke"], workers=True),
        ]
        for kwargs in bad:
            with self.subTest(kwargs=kwargs):
                with mock.patch.object(spoof_trials, "_try_modality") as tried, \
                        self.assertRaises(spoof_trials.SpoofTrialError):
                    spoof_trials.run(**{"people": 3, "captures": 2, **kwargs})
                tried.assert_not_called()

    def test_summary_lines_name_the_result_and_any_defects(self):
        lines = spoof_trials.summary_lines(self.report)
        self.assertIn("0 defect(s)", lines[0])
        self.assertTrue(any(line.lstrip().startswith("saliva:") for line in lines))
        self.assertIn("not a test of real hardware", lines[-1])
        with mock.patch.object(verification, "REPLAY_SCORE", 2.0):
            broken = _run(["saliva"])
        lines = spoof_trials.summary_lines(broken, limit=1)
        self.assertTrue(any("DEFECT saliva (replay)" in line for line in lines))


class BuilderTests(unittest.TestCase):
    def test_every_modality_can_be_tried_and_every_file_type_has_alterations(self):
        self.assertEqual(set(spoof_trials.SPOOF_MODALITIES), set(sample_generator.CAPTURE_FILES))
        suffixes = {suffix for suffix, _w in sample_generator.CAPTURE_FILES.values()}
        self.assertEqual(suffixes, set(spoof_trials.ALTERATIONS))
        self.assertEqual(suffixes, set(spoof_trials._ALTER))
        for suffix, steps in spoof_trials.ALTERATIONS.items():
            with self.subTest(suffix=suffix):
                self.assertGreaterEqual(len(steps), spoof_trials.MUST_REFUSE)
                self.assertEqual(len({name for name, _s in steps}), len(steps))

    def test_foreign_probes_exist_for_every_file_type_but_never_the_modality_itself(self):
        for name in spoof_trials.SPOOF_MODALITIES:
            suffix = sample_generator.CAPTURE_FILES[name][0]
            donor = spoof_trials._donor(name, suffix)
            with self.subTest(modality=name):
                self.assertIsNotNone(donor)
                self.assertNotEqual(donor, name)
                self.assertEqual(sample_generator.CAPTURE_FILES[donor][0], suffix)

    def test_a_table_with_decimals_has_only_its_decimals_nudged(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            src.write_text("wavelength_nm,reflectance,buttons\n400,0.5,0\n405,-1.25,1\n", encoding="utf-8")
            name, strength = spoof_trials.ALTERATIONS[".csv"][0]
            spoof_trials._alter_csv(src, dst, name, strength, None)
            lines = dst.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[0], "wavelength_nm,reflectance,buttons")
            first, second = lines[1].split(","), lines[2].split(",")
            self.assertEqual((first[0], first[2], second[0], second[2]), ("400", "0", "405", "1"))
            self.assertAlmostEqual(float(first[1]), 0.5, places=5)
            self.assertNotEqual(float(first[1]), 0.5)
            self.assertAlmostEqual(float(second[1]), -1.25, places=5)

    def test_a_table_of_whole_numbers_has_each_nudged_by_at_least_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            src.write_text("key,down_ms,up_ms\nx,100,180\ny,250,-3\n", encoding="utf-8")
            name, strength = spoof_trials.ALTERATIONS[".csv"][0]
            spoof_trials._alter_csv(src, dst, name, strength, None)
            lines = dst.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[0], "key,down_ms,up_ms")
            self.assertEqual(lines[1].split(","), ["x", "101", "181"])
            self.assertEqual(lines[2].split(","), ["y", "251", "-2"])

    def test_an_empty_table_keeps_the_header_and_words_and_zeroes_the_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            src.write_text("key,down_ms,up_ms\nb,0,100\nspace,1031,1138\nch1,2,3.5\n", encoding="utf-8")
            spoof_trials._write_empty(src, dst, ".csv")
            self.assertEqual(dst.read_text(encoding="utf-8").splitlines(),
                             ["key,down_ms,up_ms", "b,0,0", "space,0,0", "ch1,0,0"])


class CommandTests(unittest.TestCase):
    def _args(self, **overrides):
        values = dict(modalities=["keystroke"], people=3, captures=2, seed="cmd", workers=1,
                      report_json=None)
        values.update(overrides)
        return argparse.Namespace(**values)

    def test_the_command_prints_the_summary_and_exits_zero_without_defects(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = app.command_spoof_trials(self._args())
        self.assertEqual(code, 0)
        self.assertIn("spoof trials: 1 modalities", out.getvalue())
        self.assertIn("0 defect(s)", out.getvalue())

    def test_the_command_exits_one_on_a_defect_and_writes_the_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "report.json"
            out = io.StringIO()
            with contextlib.redirect_stdout(out), mock.patch.object(verification, "REPLAY_SCORE", 2.0):
                code = app.command_spoof_trials(self._args(modalities=["saliva"], report_json=str(target)))
            self.assertEqual(code, 1)
            written = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(written["defects"][0]["trial"], "replay")
            self.assertIn("DEFECT saliva (replay)", out.getvalue())

    def test_the_command_turns_a_bad_parameter_into_an_app_error(self):
        with self.assertRaises(app.AppError):
            app.command_spoof_trials(self._args(people=1))

    def test_the_command_is_registered(self):
        args = app.build_parser().parse_args(["spoof-trials", "--people", "4"])
        self.assertIs(args.handler, app.command_spoof_trials)
        self.assertEqual(args.people, 4)


if __name__ == "__main__":
    unittest.main()
