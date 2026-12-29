"""
File: biometrics/tests/test_presentation_attack.py

Purpose
-------
Unit tests for biometrics/features/presentation_attack.py and the synthetic
attacks in biometrics/samples/attack_samples.py: genuine captures of every
screened modality pass, and screen replays and halftone prints are flagged.

Contains 6 test case(s) across 1 TestCase class(es).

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
