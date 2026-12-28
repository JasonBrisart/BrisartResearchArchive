"""
File: biometrics/tests/test_vein_and_periocular.py

Purpose
-------
Unit tests for the finger-vein, palm-vein and periocular extractors and their
synthetic samples: same-person re-captures score above the default threshold,
other people below, and malformed input is refused rather than scored.

Contains 12 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.features.vein_features, biometrics.features.periocular_features
- biometrics.samples.body_samples (synthetic captures)
- biometrics.engine.modalities (default thresholds)
Standard library: unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Three synthetic people per modality, enrolment capture 0 against re-capture 2.

Edge cases
----------
VeinTests:
- Finger and palm re-captures match; other people do not.
- A flat image and a wrong-sized buffer are refused; a map with no veins
  scores 0; vectors of different lengths raise; non-binary values score 0.
PeriocularTests:
- Re-captures match; other people do not; a flat crop is refused; a
  low-quality template scores 0.
SampleTests:
- Generators are deterministic and refuse a bad seed or capture.

Known limitations
-----------------
- Synthetic samples only; the margins say nothing about real captures.

Examples
--------
::

    python -m unittest biometrics.tests.test_vein_and_periocular -v
"""

import unittest

from biometrics.engine import modalities
from biometrics.features import periocular_features, vein_features
from biometrics.samples import body_samples

PEOPLE = ("vp-ann", "vp-ben", "vp-cal")


def _templates(generate, extract):
    out = {}
    for person in PEOPLE:
        for capture in (0, 2):
            image = generate(person, capture)
            out[person, capture] = extract(image["width"], image["height"], image["pixels"])
    return out


class VeinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.finger = _templates(body_samples.generate_finger_vein_pixels,
                                vein_features.extract_finger_vein_from_pixels)
        cls.palm = _templates(body_samples.generate_palm_vein_pixels,
                              vein_features.extract_palm_vein_from_pixels)

    def _check_separation(self, templates, compare, modality):
        threshold = modalities.default_threshold(modality)
        for person in PEOPLE:
            self.assertGreaterEqual(compare(templates[person, 0], templates[person, 2]), threshold)
            for other in PEOPLE:
                if other != person:
                    self.assertLess(compare(templates[person, 0], templates[other, 2]), threshold)

    def test_finger_vein_recaptures_match_and_other_people_do_not(self):
        self.assertEqual(len(self.finger[PEOPLE[0], 0]), vein_features.FINGER_VECTOR_LENGTH)
        self._check_separation(self.finger, vein_features.compare_finger_vein, "finger_vein")

    def test_palm_vein_recaptures_match_and_other_people_do_not(self):
        self.assertEqual(len(self.palm[PEOPLE[0], 0]), vein_features.PALM_VECTOR_LENGTH)
        self._check_separation(self.palm, vein_features.compare_palm_vein, "palm_vein")

    def test_flat_and_malformed_images_are_refused(self):
        with self.assertRaises(vein_features.VeinFeatureError):
            vein_features.extract_finger_vein_from_pixels(96, 40, bytes([128]) * (96 * 40))
        with self.assertRaises(vein_features.VeinFeatureError):
            vein_features.extract_palm_vein_from_pixels(64, 64, b"\x00" * 10)
        with self.assertRaises(vein_features.VeinFeatureError):
            vein_features.extract_palm_vein_from_pixels(0, 64, b"")

    def test_a_map_without_veins_scores_zero(self):
        empty = [0.0] * vein_features.PALM_VECTOR_LENGTH
        self.assertEqual(vein_features.compare_palm_vein(empty, self.palm[PEOPLE[0], 0]), 0.0)

    def test_malformed_templates_are_refused_or_score_zero(self):
        template = self.finger[PEOPLE[0], 0]
        with self.assertRaises(vein_features.VeinFeatureError):
            vein_features.compare_finger_vein(template, template[:-1])
        bad = list(template)
        bad[0] = 0.5
        self.assertEqual(vein_features.compare_finger_vein(bad, template), 0.0)
        self.assertEqual(vein_features.compare_finger_vein([1.0] * 10, [1.0] * 10), 0.0)


class PeriocularTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.templates = _templates(body_samples.generate_periocular_pixels,
                                   periocular_features.extract_from_pixels)

    def test_recaptures_match_and_other_people_do_not(self):
        threshold = modalities.default_threshold("periocular")
        for person in PEOPLE:
            self.assertGreaterEqual(
                periocular_features.compare(self.templates[person, 0], self.templates[person, 2]),
                threshold)
            for other in PEOPLE:
                if other != person:
                    self.assertLess(
                        periocular_features.compare(self.templates[person, 0],
                                                    self.templates[other, 2]), threshold)

    def test_template_length(self):
        self.assertEqual(len(self.templates[PEOPLE[0], 0]), periocular_features.FEATURE_VECTOR_LENGTH)

    def test_flat_crop_is_refused(self):
        with self.assertRaises(periocular_features.PeriocularFeatureError):
            periocular_features.extract_from_pixels(128, 64, bytes([150]) * (128 * 64))

    def test_low_quality_or_malformed_templates_score_zero(self):
        template = list(self.templates[PEOPLE[0], 0])
        weak = list(template)
        weak[0] = 0.0
        self.assertEqual(periocular_features.compare(weak, template), 0.0)
        self.assertEqual(periocular_features.compare([0.5] * 5, [0.5] * 5), 0.0)
        with self.assertRaises(periocular_features.PeriocularFeatureError):
            periocular_features.compare(template, template[:-1])


class SampleTests(unittest.TestCase):
    def test_generators_are_deterministic(self):
        for generate in (body_samples.generate_finger_vein_pixels,
                         body_samples.generate_palm_vein_pixels,
                         body_samples.generate_periocular_pixels):
            with self.subTest(generate=generate.__name__):
                self.assertEqual(generate("same", 1), generate("same", 1))
                self.assertNotEqual(generate("same", 1), generate("same", 2))

    def test_bad_seed_or_capture_is_refused(self):
        with self.assertRaises(body_samples.BodySampleError):
            body_samples.generate_finger_vein_pixels("", 0)
        with self.assertRaises(body_samples.BodySampleError):
            body_samples.generate_periocular_pixels("x", -1)

    def test_sizes(self):
        finger = body_samples.generate_finger_vein_pixels("size")
        palm = body_samples.generate_palm_vein_pixels("size")
        eye = body_samples.generate_periocular_pixels("size")
        self.assertEqual((finger["width"], finger["height"]), (192, 80))
        self.assertEqual((palm["width"], palm["height"]), (128, 128))
        self.assertEqual((eye["width"], eye["height"]), (128, 64))


if __name__ == "__main__":
    unittest.main()
