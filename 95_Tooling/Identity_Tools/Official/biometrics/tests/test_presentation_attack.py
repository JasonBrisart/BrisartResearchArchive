"""
File: biometrics/tests/test_presentation_attack.py

Purpose
-------
Unit tests for biometrics/features/presentation_attack.py and the synthetic
attacks in biometrics/samples/attack_samples.py: genuine captures of every
screened modality pass, and screen replays and halftone prints are flagged.

Contains 10 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.features.presentation_attack
- biometrics.samples.attack_samples, body_samples, sample_generator
Standard library: unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
One synthetic person per screened modality, enrolment and re-capture.

Edge cases
----------
- Genuine iris, face, ear, palmprint, periocular, finger-vein, palm-vein and knuckle
  captures score below the threshold.
- Screen replays at pitches 2-5 and halftone prints at cells 3-6 are flagged.
- Grids at spacings 9, 10 and 12 (beyond the 2-8 the screen searched before
  1.54.0) and dark enough to take 60% off a pixel are flagged.
- A grid over only a quarter of an enlarged picture, outside its central
  192-pixel square, is flagged (before 1.54.0 it scored the same as no grid);
  a clean enlarged picture is not.
- A grid covering half of a large picture is flagged whichever half.
- A flat image scores 0; an image under 24 pixels a side raises.
- applies_to() covers exactly CHECKED_MODALITIES.
- attack_samples refuses out-of-range parameters.

Known limitations
-----------------
- Synthetic attacks only; see presentation_attack.py.

Examples
--------
::

    python -m unittest biometrics.tests.test_presentation_attack -v
"""

import unittest

from biometrics.features import presentation_attack
from biometrics.samples import attack_samples, body_samples, sample_generator

GENERATORS = {
    "iris": lambda seed, capture: sample_generator.generate_iris_pixels(seed, rotation_degrees=3.0 * capture),
    "face": lambda seed, capture: sample_generator.generate_face_pixels(seed, light=0.1 * capture),
    "ear": body_samples.generate_ear_pixels,
    "palmprint": body_samples.generate_palm_pixels,
    "periocular": body_samples.generate_periocular_pixels,
    "finger_vein": body_samples.generate_finger_vein_pixels,
    "palm_vein": body_samples.generate_palm_vein_pixels,
    "knuckle": body_samples.generate_knuckle_pixels,
}


def _score(image):
    return presentation_attack.assess_pixels(image["width"], image["height"], image["pixels"])


def _grid(image, pitch, region=None, strength=0.6):
    """The picture with dark lines every ``pitch`` pixels, inside ``region`` (x0, y0, x1, y1)."""
    width, height = image["width"], image["height"]
    x0, y0, x1, y1 = region or (0, 0, width, height)
    pixels = bytearray(image["pixels"])
    for y in range(y0, y1):
        for x in range(x0, x1):
            if x % pitch == 0 or y % pitch == 0:
                pixels[y * width + x] = int(pixels[y * width + x] * (1 - strength))
    return {"width": width, "height": height, "pixels": bytes(pixels)}


def _enlarged(image, factor):
    width, height = image["width"], image["height"]
    pixels = bytes(image["pixels"][(y // factor) * width + (x // factor)]
                   for y in range(height * factor) for x in range(width * factor))
    return {"width": width * factor, "height": height * factor, "pixels": pixels}


class PresentationAttackTests(unittest.TestCase):
    def test_genuine_captures_pass(self):
        for modality, generate in GENERATORS.items():
            for capture in (0, 2):
                with self.subTest(modality=modality, capture=capture):
                    result = _score(generate("pad-genuine", capture))
                    self.assertFalse(result["is_attack"], result)

    def test_screen_replays_are_flagged(self):
        for index, (modality, generate) in enumerate(GENERATORS.items()):
            pitch = 2 + index % 4
            with self.subTest(modality=modality, pitch=pitch):
                replay = attack_samples.screen_replay(generate("pad-attack", 0), pitch=pitch)
                self.assertTrue(_score(replay)["is_attack"])

    def test_halftone_prints_are_flagged(self):
        for index, (modality, generate) in enumerate(GENERATORS.items()):
            cell = 3 + index % 4
            with self.subTest(modality=modality, cell=cell):
                printed = attack_samples.halftone_print(generate("pad-attack", 0), cell=cell)
                self.assertTrue(_score(printed)["is_attack"])

    def test_wide_spacing_grids_are_flagged(self):
        for index, (modality, generate) in enumerate(GENERATORS.items()):
            pitch = (9, 10, 12)[index % 3]
            with self.subTest(modality=modality, pitch=pitch):
                self.assertTrue(_score(_grid(generate("pad-wide", 0), pitch))["is_attack"])

    def test_a_pattern_over_part_of_an_enlarged_picture_is_flagged(self):
        big = _enlarged(GENERATORS["face"]("pad-part", 0), 2)
        self.assertGreater(big["width"], presentation_attack.MAX_SIDE)
        clean = _score(big)
        self.assertFalse(clean["is_attack"], clean)
        quarter = _grid(big, 4, (0, 0, big["width"] // 4, big["height"]))
        self.assertTrue(_score(quarter)["is_attack"], _score(quarter))

    def test_a_grid_is_flagged_in_any_half_of_a_large_picture(self):
        big = _enlarged(GENERATORS["iris"]("pad-corner", 0), 2)
        width, height = big["width"], big["height"]
        for name, region in {"left": (0, 0, width // 2, height), "right": (width // 2, 0, width, height),
                             "top": (0, 0, width, height // 2), "bottom": (0, height // 2, width, height)}.items():
            with self.subTest(side=name):
                self.assertTrue(_score(_grid(big, 5, region))["is_attack"])

    def test_the_score_is_the_highest_over_the_squares_looked_at(self):
        big = _enlarged(GENERATORS["palmprint"]("pad-max", 0), 2)
        whole = _score(_grid(big, 4))["pattern_score"]
        quarter = _score(_grid(big, 4, (0, 0, big["width"] // 4, big["height"])))["pattern_score"]
        self.assertGreaterEqual(whole, presentation_attack.PATTERN_THRESHOLD)
        self.assertGreater(quarter, _score(big)["pattern_score"])

    def test_flat_image_scores_zero_and_tiny_image_raises(self):
        self.assertEqual(presentation_attack.assess_pixels(32, 32, bytes([90]) * 1024)["pattern_score"], 0.0)
        with self.assertRaises(presentation_attack.PresentationAttackError):
            presentation_attack.assess_pixels(16, 16, bytes(256))
        with self.assertRaises(presentation_attack.PresentationAttackError):
            presentation_attack.assess_pixels(32, 32, bytes(10))

    def test_applies_to_the_camera_modalities_only(self):
        self.assertEqual(sorted(GENERATORS), sorted(presentation_attack.CHECKED_MODALITIES))
        for modality in ("fingerprint", "hand_geometry", "voice", "video", "gait", "dna"):
            self.assertFalse(presentation_attack.applies_to(modality))

    def test_attack_generators_refuse_bad_parameters(self):
        image = body_samples.generate_ear_pixels("params")
        for call in (lambda: attack_samples.screen_replay(image, pitch=1),
                     lambda: attack_samples.screen_replay(image, strength=2.0),
                     lambda: attack_samples.halftone_print(image, cell=9),
                     lambda: attack_samples.halftone_print({"width": 2})):
            with self.assertRaises(attack_samples.AttackSampleError):
                call()


if __name__ == "__main__":
    unittest.main()
