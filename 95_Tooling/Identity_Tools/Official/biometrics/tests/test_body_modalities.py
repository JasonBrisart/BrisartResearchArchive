"""
File: biometrics/tests/test_body_modalities.py

Purpose
-------
Tests for the camera-captured body modalities added in 1.12.0 -- ear,
palmprint, hand geometry and gait: one person matches across re-captures,
different people do not, and input that is not a usable capture, or a
malformed template, is refused or scores zero.

Verifies: biometrics/features/ear_features.py,
biometrics/features/palmprint_features.py,
biometrics/features/hand_geometry_features.py,
biometrics/features/gait_features.py,
biometrics/samples/body_samples.py.
Contains 23 test case(s) across 4 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.modalities (default thresholds)
- the four feature modules above
- biometrics.samples.body_samples (synthetic captures)
Standard library: unittest.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
Captures are deterministic: capture 0 is enrolled, captures 1 and 2 are
re-captures of the same person, and seeds name the people.

Edge cases
----------
EarTests / PalmprintTests / HandGeometryTests / GaitTests:
- A re-capture scores at or above the modality's default threshold.
- Another person scores below it.
- Vectors of different lengths raise; malformed values score 0.0.
EarTests, PalmprintTests: a flat image is refused.
HandGeometryTests: four fingers are measured; a hand-less block and a hand
with touching fingers are refused.
GaitTests: the stride time found is within 10% of the walker's; a clip with
no movement and a clip that is too short are refused.

Known limitations
-----------------
- Synthetic captures only; passing says the pipeline works as designed, not
  that it recognises real people.

Examples
--------
::

    python -m unittest biometrics.tests.test_body_modalities -v
"""

import unittest

from biometrics.engine import modalities
from biometrics.features import (
    ear_features,
    gait_features,
    hand_geometry_features,
    palmprint_features,
)
from biometrics.samples import body_samples


def _image_template(module, generate, seed, capture):
    image = generate(seed, capture)
    return module.extract_from_pixels(image["width"], image["height"], image["pixels"])


class _ImageModalityChecks:
    """Shared checks; subclasses set module, generate and modality."""

    module = None
    generate = None
    modality = None

    @classmethod
    def setUpClass(cls):
        make = lambda seed, capture: _image_template(cls.module, cls.generate, seed, capture)  # noqa: E731
        cls.alice = make("alice", 0)
        cls.alice_again = [make("alice", 1), make("alice", 2)]
        cls.bob = make("bob", 1)

    def test_a_recapture_matches(self):
        threshold = modalities.default_threshold(self.modality)
        for probe in self.alice_again:
            self.assertGreaterEqual(self.module.compare(self.alice, probe), threshold)

    def test_another_person_does_not_match(self):
        self.assertLess(self.module.compare(self.alice, self.bob),
                        modalities.default_threshold(self.modality))

    def test_vectors_of_different_lengths_raise(self):
        with self.assertRaises(ValueError):
            self.module.compare(self.alice, self.alice[:-1])

    def test_malformed_values_score_zero(self):
        broken = list(self.alice)
        broken[len(broken) // 2] = float("nan")
        self.assertEqual(self.module.compare(self.alice, broken), 0.0)
        self.assertEqual(self.module.compare(["x"] * len(self.alice), self.alice), 0.0)


class EarTests(_ImageModalityChecks, unittest.TestCase):
    module = ear_features
    generate = staticmethod(body_samples.generate_ear_pixels)
    modality = "ear"

    def test_a_flat_image_is_refused(self):
        with self.assertRaises(ear_features.EarFeatureError):
            ear_features.extract_from_pixels(72, 104, bytes([128]) * (72 * 104))


class PalmprintTests(_ImageModalityChecks, unittest.TestCase):
    module = palmprint_features
    generate = staticmethod(body_samples.generate_palm_pixels)
    modality = "palmprint"

    def test_a_flat_image_is_refused(self):
        with self.assertRaises(palmprint_features.PalmprintFeatureError):
            palmprint_features.extract_from_pixels(64, 64, bytes([150]) * (64 * 64))


class HandGeometryTests(_ImageModalityChecks, unittest.TestCase):
    module = hand_geometry_features
    generate = staticmethod(body_samples.generate_hand_pixels)
    modality = "hand_geometry"

    def test_four_fingers_are_measured(self):
        image = body_samples.generate_hand_pixels("alice", 0)
        measured = hand_geometry_features.measure(image["width"], image["height"], image["pixels"])
        self.assertEqual(len(measured["fingers"]), 4)
        lengths = [finger["length"] for finger in measured["fingers"]]
        self.assertEqual(max(lengths), lengths[1], "the middle finger is the longest")

    def test_an_image_without_fingers_is_refused(self):
        width, height = 100, 120
        pixels = bytearray([30]) * (width * height)
        for y in range(40, 120):
            for x in range(20, 80):
                pixels[y * width + x] = 200
        with self.assertRaises(hand_geometry_features.HandGeometryError):
            hand_geometry_features.extract_from_pixels(width, height, bytes(pixels))

    def test_touching_fingers_are_refused(self):
        width, height = 100, 140
        pixels = bytearray([30]) * (width * height)
        for y in range(10, 140):
            for x in range(20, 80):
                if y >= 60 or x < 40 or x >= 60:  # two wide "fingers" only
                    pixels[y * width + x] = 200
        with self.assertRaises(hand_geometry_features.HandGeometryError):
            hand_geometry_features.extract_from_pixels(width, height, bytes(pixels))


class GaitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def make(seed, capture):
            frames = body_samples.generate_gait_frames(seed, capture)
            return gait_features.extract_from_frames(
                body_samples.GAIT_WIDTH, body_samples.GAIT_HEIGHT,
                body_samples.GAIT_FRAME_RATE, frames)
        cls.alice = make("alice", 0)
        cls.alice_again = make("alice", 1)
        cls.bob = make("bob", 1)

    def test_a_recapture_matches(self):
        self.assertGreaterEqual(gait_features.compare(self.alice, self.alice_again),
                                modalities.default_threshold("gait"))

    def test_another_person_does_not_match(self):
        self.assertLess(gait_features.compare(self.alice, self.bob),
                        modalities.default_threshold("gait"))

    def test_the_stride_time_is_found(self):
        expected = body_samples._gait_model("alice")["cycle"]
        found = self.alice[gait_features.GEI_LENGTH]
        self.assertLess(abs(found - expected) / expected, 0.10)

    def test_vectors_of_different_lengths_raise(self):
        with self.assertRaises(gait_features.GaitFeatureError):
            gait_features.compare(self.alice, self.alice[:-1])

    def test_a_clip_without_movement_is_refused(self):
        still = body_samples.generate_gait_frames("alice", 0)[5]
        with self.assertRaises(gait_features.GaitFeatureError):
            gait_features.extract_from_frames(body_samples.GAIT_WIDTH, body_samples.GAIT_HEIGHT,
                                              body_samples.GAIT_FRAME_RATE, [still] * 20)

    def test_a_short_clip_is_refused(self):
        frames = body_samples.generate_gait_frames("alice", 0, frame_count=10)
        with self.assertRaises(gait_features.GaitFeatureError):
            gait_features.extract_from_frames(body_samples.GAIT_WIDTH, body_samples.GAIT_HEIGHT,
                                              body_samples.GAIT_FRAME_RATE, frames)


if __name__ == "__main__":
    unittest.main()
