"""
File: biometrics/tests/test_new_modalities_119.py

Purpose
-------
Unit tests for the two modalities added in 1.19.0 -- knuckle print and
single-lead ECG -- and for the area-average resize that ear and periocular
templates use from 1.19.0: same-person re-captures score above the default
threshold, other people below, and malformed input is refused rather than
scored.

Contains 17 test case(s) across 4 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.features.ecg_features, biometrics.features.knuckle_features
- biometrics.codecs.image_tools (resize_area)
- biometrics.samples.body_samples, biometrics.samples.record_samples
- biometrics.engine.modalities, biometrics.samples.sample_generator,
  biometrics.identity.identity_record, biometrics.engine.fusion (registration)
Standard library: math, tempfile, unittest, pathlib.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Three synthetic people per modality, enrolment capture 0 against re-capture 2.

Edge cases
----------
EcgTests:
- Re-captures match; other people do not; uneven time steps, a too-short
  recording, a flat line, a wrong column count and a too-fast rate are
  refused; a wrong-length or non-finite template scores 0.
KnuckleTests:
- Re-captures match; other people do not; a tall crop and a flat crop are
  refused.
ResizeAreaTests:
- Averages exactly on an even shrink; a uniform image stays uniform;
  enlarging repeats pixels; bad sizes are refused.
RegistrationTests:
- Every list of modalities names the same nineteen; ear and periocular
  templates are version 2.

Known limitations
-----------------
- Synthetic samples only; the margins say nothing about real captures.

Examples
--------
::

    python -m unittest biometrics.tests.test_new_modalities_119 -v
"""

import math
import tempfile
import unittest
from pathlib import Path

from biometrics.codecs import image_tools
from biometrics.engine import fusion, modalities
from biometrics.features import ecg_features, knuckle_features
from biometrics.identity import identity_record
from biometrics.samples import body_samples, record_samples, sample_generator

PEOPLE = ("nm-ann", "nm-ben", "nm-cal")


class _Files(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path


class EcgTests(_Files):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.t = {}
        for person in PEOPLE:
            for capture in (0, 2):
                path = cls.dir / f"{person}_{capture}.csv"
                record_samples.write_ecg_sample(path, person, capture)
                cls.t[person, capture] = ecg_features.extract_from_file(path)

    def test_recapture_matches(self):
        for person in PEOPLE:
            score = ecg_features.compare(self.t[person, 0], self.t[person, 2])
            self.assertGreaterEqual(score, modalities.default_threshold("ecg"), person)

    def test_other_people_do_not_match(self):
        for a in PEOPLE:
            for b in PEOPLE:
                if a != b:
                    score = ecg_features.compare(self.t[a, 0], self.t[b, 2])
                    self.assertLess(score, modalities.default_threshold("ecg"), (a, b))

    def test_uneven_time_steps_refused(self):
        rows = ["time_s,ecg_mv"] + [f"{i * 0.004 + (0.002 if i == 500 else 0):.4f},0.1" for i in range(2500)]
        with self.assertRaisesRegex(ecg_features.EcgFeatureError, "even steps"):
            ecg_features.extract_from_file(self.write("gap.csv", "\n".join(rows)))

    def test_short_recording_refused(self):
        with self.assertRaisesRegex(ecg_features.EcgFeatureError, "must last"):
            ecg_features.extract_from_samples([0.0] * 500, 250)

    def test_flat_line_refused(self):
        with self.assertRaisesRegex(ecg_features.EcgFeatureError, "flat"):
            ecg_features.extract_from_samples([0.2] * 2500, 250)

    def test_wrong_columns_and_rate_refused(self):
        rows = ["time_s,a,b"] + [f"{i * 0.004:.3f},0,0" for i in range(2000)]
        with self.assertRaises(ValueError):
            ecg_features.extract_from_file(self.write("cols.csv", "\n".join(rows)))
        with self.assertRaisesRegex(ecg_features.EcgFeatureError, "sample rate"):
            ecg_features.extract_from_samples([0.0] * 30000, 5000)

    def test_bad_template_scores_zero(self):
        good = self.t[PEOPLE[0], 0]
        self.assertEqual(ecg_features.compare(good[:-1] + [math.nan], good), 0.0)
        with self.assertRaises(ecg_features.EcgFeatureError):
            ecg_features.compare(good[:-1], good)


class KnuckleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = {}
        for person in PEOPLE:
            for capture in (0, 2):
                img = body_samples.generate_knuckle_pixels(person, capture)
                cls.t[person, capture] = knuckle_features.extract_from_pixels(
                    img["width"], img["height"], img["pixels"])

    def test_recapture_matches(self):
        for person in PEOPLE:
            score = knuckle_features.compare(self.t[person, 0], self.t[person, 2])
            self.assertGreaterEqual(score, modalities.default_threshold("knuckle"), person)

    def test_other_people_do_not_match(self):
        for a in PEOPLE:
            for b in PEOPLE:
                if a != b:
                    score = knuckle_features.compare(self.t[a, 0], self.t[b, 2])
                    self.assertLess(score, modalities.default_threshold("knuckle"), (a, b))

    def test_tall_crop_refused(self):
        with self.assertRaisesRegex(knuckle_features.KnuckleFeatureError, "wider than tall"):
            knuckle_features.extract_from_pixels(64, 128, bytes(64 * 128))

    def test_flat_crop_refused(self):
        with self.assertRaises(knuckle_features.KnuckleFeatureError):
            knuckle_features.extract_from_pixels(160, 96, bytes([128]) * (160 * 96))


class ResizeAreaTests(unittest.TestCase):
    def test_even_shrink_averages(self):
        pixels = bytes([0, 100, 10, 20,
                        200, 100, 30, 40])
        self.assertEqual(image_tools.resize_area(4, 2, pixels, 2, 1), bytes([100, 25]))

    def test_uniform_stays_uniform(self):
        self.assertEqual(image_tools.resize_area(37, 23, bytes([77]) * (37 * 23), 10, 7), bytes([77]) * 70)

    def test_enlarging_repeats_pixels(self):
        self.assertEqual(image_tools.resize_area(2, 1, bytes([5, 9]), 4, 1), bytes([5, 5, 9, 9]))

    def test_bad_sizes_refused(self):
        with self.assertRaises(image_tools.ImageToolsError):
            image_tools.resize_area(4, 2, bytes(7), 2, 1)
        with self.assertRaises(image_tools.ImageToolsError):
            image_tools.resize_area(4, 2, bytes(8), 0, 1)


class RegistrationTests(unittest.TestCase):
    def test_every_list_names_the_same_modalities(self):
        names = set(modalities.supported_modalities())
        self.assertEqual(len(names), 19)
        self.assertEqual(names, set(sample_generator.SAMPLE_FILES))
        self.assertEqual(names, set(sample_generator.CAPTURE_FILES))
        self.assertEqual(names, set(identity_record.SUPPORTED_MODALITIES))
        self.assertEqual(names, set(modalities.DEFAULT_THRESHOLDS))
        self.assertEqual(names, set(modalities.TEMPLATE_VERSIONS))
        self.assertEqual(names, set(fusion.MODALITY_WEIGHTS))

    def test_area_resized_templates_are_version_2(self):
        self.assertEqual(modalities.TEMPLATE_VERSIONS["ear"], 2)
        self.assertEqual(modalities.TEMPLATE_VERSIONS["periocular"], 2)


if __name__ == "__main__":
    unittest.main()
