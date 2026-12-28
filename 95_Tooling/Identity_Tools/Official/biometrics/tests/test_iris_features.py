"""
File: biometrics/tests/test_iris_features.py

Purpose
-------
Tests for biometrics/features/iris_features.py: locating the pupil and iris,
matching one eye across capture conditions, telling different eyes apart,
and refusing input that is not a usable eye image or template.

Verifies: biometrics/features/iris_features.py,
biometrics/samples/sample_generator.py (synthetic eyes).
Contains 13 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm (biometrics/codecs/pgm.py)
- biometrics.engine.modalities (biometrics/engine/modalities.py)
- biometrics.features.iris_features (biometrics/features/iris_features.py)
- biometrics.samples.sample_generator (biometrics/samples/sample_generator.py)
Standard library: pathlib, random, tempfile, unittest.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
Probes are degraded with a fixed random.Random seed so results repeat.

Edge cases
----------
IrisLocationTests:
- The pupil and iris are found where the generator drew them.
IrisMatchingTests:
- A rotated, moved, dilated, partly lidded and noisy capture of the same eye
  matches at the default threshold.
- A different eye does not match.
- Identical templates score 1.0; the template is binary with the documented
  length.
- A PGM file on disk extracts to the same template as its pixels.
IrisInputTests:
- Bad dimensions and buffers are refused.
- A flat image and a fingerprint image (no pupil) are refused.
- Templates of another length raise; non-binary and non-finite values score 0.
- Templates with no valid bits, and short templates, score 0.
- An eye almost entirely covered by the eyelid is refused.

Known limitations
-----------------
- Uses synthetic eyes only; says nothing about real near-infrared images.

Examples
--------
::

    python -m unittest biometrics.tests.test_iris_features -v
"""

import random
import tempfile
import unittest
from pathlib import Path

from biometrics.codecs import pgm
from biometrics.engine import modalities
from biometrics.features import iris_features
from biometrics.samples import sample_generator


def _pixels(image: dict) -> tuple:
    return image["width"], image["height"], image["pixels"]


def _degraded(seed: str, rng: random.Random) -> list:
    image = sample_generator.generate_iris_pixels(
        seed, rotation_degrees=rng.uniform(-15, 15),
        offset=(rng.randint(-8, 8), rng.randint(-6, 6)),
        pupil_scale=rng.uniform(0.75, 1.3), eyelid=rng.uniform(0.0, 0.35))
    gain, shift = rng.uniform(0.75, 1.2), rng.uniform(-20, 20)
    noisy = bytes(max(0, min(255, int(v * gain + shift + rng.gauss(0, 8)))) for v in image["pixels"])
    return iris_features.extract_from_pixels(image["width"], image["height"], noisy)


class IrisLocationTests(unittest.TestCase):
    def test_pupil_and_iris_are_found_where_they_were_drawn(self):
        image = sample_generator.generate_iris_pixels("alice", offset=(6, -4))
        found = iris_features.locate_iris(*_pixels(image))
        model = sample_generator._iris_model("alice")
        self.assertAlmostEqual(found["x"], image["width"] / 2 + 6, delta=2.0)
        self.assertAlmostEqual(found["y"], image["height"] / 2 - 4, delta=2.0)
        self.assertAlmostEqual(found["iris_radius"], model["iris_radius"], delta=3.0)
        self.assertAlmostEqual(found["pupil_radius"],
                               model["iris_radius"] * model["pupil_ratio"], delta=2.5)


class IrisMatchingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enrolled = iris_features.extract_from_pixels(
            *_pixels(sample_generator.generate_iris_pixels("alice")))
        cls.threshold = modalities.default_threshold("iris")

    def test_a_changed_capture_of_the_same_eye_matches(self):
        for trial in range(3):
            with self.subTest(trial=trial):
                probe = _degraded("alice", random.Random(40 + trial))
                self.assertGreaterEqual(iris_features.compare(self.enrolled, probe), self.threshold)

    def test_a_different_eye_does_not_match(self):
        for seed in ("bob", "chen", "dara"):
            with self.subTest(seed=seed):
                probe = _degraded(seed, random.Random(7))
                self.assertLess(iris_features.compare(self.enrolled, probe), self.threshold)

    def test_identical_templates_score_one_and_are_binary(self):
        self.assertEqual(len(self.enrolled), iris_features.FEATURE_VECTOR_LENGTH)
        self.assertEqual(iris_features.FEATURE_VECTOR_LENGTH, 4096)
        self.assertTrue(set(self.enrolled) <= {0.0, 1.0})
        self.assertEqual(iris_features.compare(self.enrolled, list(self.enrolled)), 1.0)

    def test_a_pgm_file_extracts_the_same_template(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "eye.pgm"
            sample_generator.write_iris_sample(path, "alice")
            self.assertEqual(iris_features.extract_from_image(path), self.enrolled)


class IrisInputTests(unittest.TestCase):
    def test_bad_dimensions_and_buffers_are_refused(self):
        for width, height, pixels in ((0, 4, b""), (4, 4, b"\x00" * 3), (True, 1, b"\x00")):
            with self.subTest(width=width, height=height):
                with self.assertRaises(iris_features.IrisFeatureError):
                    iris_features.extract_from_pixels(width, height, pixels)

    def test_a_flat_image_is_refused(self):
        with self.assertRaises(iris_features.IrisFeatureError):
            iris_features.extract_from_pixels(64, 48, bytes([128]) * (64 * 48))

    def test_an_image_without_a_pupil_is_refused(self):
        decoded = pgm.decode(sample_generator.generate_fingerprint_image("alice"))
        with self.assertRaises(iris_features.IrisFeatureError):
            iris_features.extract_from_pixels(decoded["width"], decoded["height"], decoded["pixels"])

    def test_an_eye_almost_covered_by_the_eyelid_is_refused(self):
        image = sample_generator.generate_iris_pixels("alice", eyelid=1.0)
        with self.assertRaises(iris_features.IrisFeatureError):
            iris_features.extract_from_pixels(*_pixels(image))

    def test_templates_of_another_length_raise(self):
        with self.assertRaises(iris_features.IrisFeatureError):
            iris_features.compare([0.0] * 10, [0.0] * 12)

    def test_non_binary_and_non_finite_values_score_zero(self):
        good = iris_features.extract_from_pixels(
            *_pixels(sample_generator.generate_iris_pixels("alice")))
        for bad in (0.5, float("nan"), float("inf"), "1"):
            with self.subTest(bad=bad):
                broken = list(good)
                broken[0] = bad
                self.assertEqual(iris_features.compare(good, broken), 0.0)

    def test_templates_with_no_valid_bits_score_zero(self):
        empty = [0.0] * iris_features.FEATURE_VECTOR_LENGTH
        self.assertEqual(iris_features.compare(empty, empty), 0.0)

    def test_short_templates_of_matching_length_score_zero(self):
        self.assertEqual(iris_features.compare([1.0] * 8, [1.0] * 8), 0.0)


if __name__ == "__main__":
    unittest.main()
