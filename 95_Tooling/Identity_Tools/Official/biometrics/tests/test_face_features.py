"""
File: biometrics/tests/test_face_features.py

Purpose
-------
Tests for biometrics/features/face_features.py: per-region scoring of eyebrows,
eyes, nose and mouth, matching one face across lighting and framing changes,
telling different faces apart, coping with a hidden region, and refusing
input that is not a usable face crop or template.

Verifies: biometrics/features/face_features.py,
biometrics/samples/sample_generator.py (synthetic faces).
Contains 11 test case(s) across 2 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.modalities (biometrics/engine/modalities.py)
- biometrics.features.face_features (biometrics/features/face_features.py)
- biometrics.samples.sample_generator (biometrics/samples/sample_generator.py)
Standard library: hashlib, json, random, unittest.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
Probes are degraded with a fixed random.Random seed so results repeat.

Edge cases
----------
FaceMatchingTests:
- A moved, unevenly lit, re-exposed and noisy capture of the same face
  matches at the default threshold.
- A different face does not match.
- Identical templates score 1.0 overall and in every region.
- Region scores name exactly the five regions, in order.
- A face with the mouth hidden still matches, and the mouth drops out of the
  region scores.
FaceInputTests:
- Bad dimensions and buffers are refused.
- A flat image is refused, and so is a crop with almost no facial detail.
- Templates of another length raise; non-finite values score 0 and give no
  region scores.
- A fixed crop still produces the exact template 1.11.0 produced, so face
  templates enrolled with 1.11.0 keep verifying (template version 1) after
  the descriptor code moved to gradient_histograms.py in 1.12.0.

Known limitations
-----------------
- Uses synthetic faces only; says nothing about real faces.

Examples
--------
::

    python -m unittest biometrics.tests.test_face_features -v
"""

import hashlib
import json
import random
import unittest

from biometrics.engine import modalities
from biometrics.features import face_features
from biometrics.samples import sample_generator


def _template(image: dict) -> list:
    return face_features.extract_from_pixels(image["width"], image["height"], image["pixels"])


def _degraded(seed: str, rng: random.Random) -> list:
    image = sample_generator.generate_face_pixels(
        seed, offset=(rng.randint(-3, 3), rng.randint(-3, 3)), light=rng.uniform(-0.3, 0.3))
    gain, shift = rng.uniform(0.75, 1.2), rng.uniform(-20, 20)
    noisy = bytes(max(0, min(255, int(v * gain + shift + rng.gauss(0, 8)))) for v in image["pixels"])
    return face_features.extract_from_pixels(image["width"], image["height"], noisy)


class FaceMatchingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enrolled = _template(sample_generator.generate_face_pixels("alice"))
        cls.threshold = modalities.default_threshold("face")

    def test_a_changed_capture_of_the_same_face_matches(self):
        for trial in range(3):
            with self.subTest(trial=trial):
                probe = _degraded("alice", random.Random(60 + trial))
                self.assertGreaterEqual(face_features.compare(self.enrolled, probe), self.threshold)

    def test_a_different_face_does_not_match(self):
        for seed in ("chen", "dara", "eli"):
            with self.subTest(seed=seed):
                probe = _degraded(seed, random.Random(8))
                self.assertLess(face_features.compare(self.enrolled, probe), self.threshold)

    def test_identical_templates_score_one_everywhere(self):
        self.assertAlmostEqual(face_features.compare(self.enrolled, list(self.enrolled)), 1.0, places=9)
        for name, score in face_features.region_scores(self.enrolled, self.enrolled).items():
            with self.subTest(region=name):
                self.assertAlmostEqual(score, 1.0, places=9)

    def test_region_scores_name_the_five_regions_in_order(self):
        probe = _degraded("alice", random.Random(1))
        self.assertEqual(list(face_features.region_scores(self.enrolled, probe)),
                         ["brows", "left_eye", "right_eye", "nose", "mouth"])
        self.assertEqual(len(self.enrolled), face_features.FEATURE_VECTOR_LENGTH)

    def test_a_hidden_mouth_drops_out_and_the_face_still_matches(self):
        image = sample_generator.generate_face_pixels("alice")
        size = image["width"]
        pixels = bytearray(image["pixels"])
        left, top, right, bottom = face_features.REGION_BOXES["mouth"]
        for r in range(int(top * size) - 4, int(bottom * size) + 4):
            for c in range(int(left * size) - 4, int(right * size) + 4):
                pixels[r * size + c] = 120
        probe = face_features.extract_from_pixels(size, size, bytes(pixels))
        regions = face_features.region_scores(self.enrolled, probe)
        self.assertNotIn("mouth", regions)
        self.assertIn("left_eye", regions)
        self.assertGreaterEqual(face_features.compare(self.enrolled, probe), self.threshold)


class FaceInputTests(unittest.TestCase):
    def test_bad_dimensions_and_buffers_are_refused(self):
        for width, height, pixels in ((0, 4, b""), (4, 4, b"\x00" * 3), (1, True, b"\x00")):
            with self.subTest(width=width, height=height):
                with self.assertRaises(face_features.FaceFeatureError):
                    face_features.extract_from_pixels(width, height, pixels)

    def test_a_flat_image_is_refused(self):
        with self.assertRaises(face_features.FaceFeatureError):
            face_features.extract_from_pixels(64, 64, bytes([90]) * (64 * 64))

    def test_a_crop_without_facial_detail_is_refused(self):
        # A smooth left-to-right ramp has contrast but no edges in any region.
        pixels = bytes(int(c * 255 / 95) for _r in range(96) for c in range(96))
        with self.assertRaises(face_features.FaceFeatureError):
            face_features.extract_from_pixels(96, 96, pixels)

    def test_templates_of_another_length_raise(self):
        with self.assertRaises(face_features.FaceFeatureError):
            face_features.compare([0.0] * 10, [0.0] * 12)
        with self.assertRaises(face_features.FaceFeatureError):
            face_features.region_scores([0.0] * 10, [0.0] * 12)

    def test_the_template_is_unchanged_since_1_11_0(self):
        image = sample_generator.generate_face_pixels("pinned", offset=(1, -1), light=0.2)
        vector = face_features.extract_from_pixels(image["width"], image["height"], image["pixels"])
        self.assertEqual(
            hashlib.sha256(json.dumps(vector).encode()).hexdigest(),
            "8acb5cc54b486ae3b35a5510f25154786fd89a85c1d13e89be36dcb312207f9c")

    def test_non_finite_values_score_zero(self):
        good = _template(sample_generator.generate_face_pixels("alice"))
        broken = list(good)
        broken[5] = float("nan")
        self.assertEqual(face_features.compare(good, broken), 0.0)
        self.assertEqual(face_features.region_scores(good, broken), {})


if __name__ == "__main__":
    unittest.main()
