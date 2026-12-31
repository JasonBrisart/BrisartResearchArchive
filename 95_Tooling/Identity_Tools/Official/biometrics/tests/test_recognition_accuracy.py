"""
File: biometrics/tests/test_recognition_accuracy.py

Purpose
-------
Tests for the recognition changes in voice and fingerprint matching: a voice
recorded with gain change and broadband noise still matches its clean
enrolment, while a different voice does not; a fingerprint template carries a
ridge-spacing map, so two prints whose ridges run the same way but sit at
different spacings no longer match, while a noisy, shifted, re-exposed
impression of the same print still does.

Communication / relationships
-----------------------------
Verifies: biometrics/features/voice_features.py,
biometrics/features/fingerprint_features.py, biometrics/engine/modalities.py.
Uses biometrics/samples/sample_generator.py and biometrics/codecs/pgm.py.
Standard library: random, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Seeds "alice" (164 Hz voice, ridge frequency 0.22) and "chen" (94 Hz,
  0.37) are far apart in both pitch and ridge spacing.
- Degradations match the benchmark recorded in the changelog: voice gain 0.5
  to 1.5 with Gaussian noise of standard deviation 300 to 900; fingerprint
  gain 0.7 to 1.2, offset up to 25 grey levels, noise of standard deviation
  18, and a shift of up to 3 pixels.

Edge cases
----------
- Random degradations use fixed seeds, so the scores are reproducible.

Known limitations
-----------------
- These are synthetic samples (KI-013). The tests pin behaviour; they do not
  calibrate thresholds for real devices.

Examples
--------
::

    python -m unittest biometrics.tests.test_recognition_accuracy -v
"""

import random
import unittest

from biometrics.codecs import pgm
from biometrics.engine import modalities
from biometrics.features import fingerprint_features, voice_features
from biometrics.samples import sample_generator


def _noisy_voice(seed: str, rng: random.Random) -> list:
    samples = sample_generator.generate_voice_sample(seed)["samples"]
    gain, noise = rng.uniform(0.5, 1.5), rng.uniform(300, 900)
    return [int(value * gain + rng.gauss(0, noise)) for value in samples]


def _fingerprint_pixels(seed: str) -> tuple:
    decoded = pgm.decode(sample_generator.generate_fingerprint_image(seed))
    return decoded["width"], decoded["height"], decoded["pixels"]


def _degraded_print(seed: str, rng: random.Random) -> list:
    width, height, pixels = _fingerprint_pixels(seed)
    gain, offset = rng.uniform(0.7, 1.2), rng.uniform(-25, 25)
    dx, dy = rng.randint(-3, 3), rng.randint(-3, 3)
    out = bytearray(width * height)
    for r in range(height):
        for c in range(width):
            source = pixels[min(max(r + dy, 0), height - 1) * width + min(max(c + dx, 0), width - 1)]
            out[r * width + c] = max(0, min(255, int(source * gain + offset + rng.gauss(0, 18))))
    return fingerprint_features.extract_from_pixels(width, height, bytes(out))


class VoiceNoiseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        clean = sample_generator.generate_voice_sample("alice")["samples"]
        cls.enrolled = voice_features.extract_from_samples(clean, 8000)
        cls.threshold = modalities.default_threshold("voice")

    def test_a_noisy_recording_of_the_same_voice_matches(self):
        for trial in range(2):
            with self.subTest(trial=trial):
                probe = voice_features.extract_from_samples(
                    _noisy_voice("alice", random.Random(100 + trial)), 8000)
                self.assertGreaterEqual(voice_features.compare(self.enrolled, probe), self.threshold)

    def test_a_noisy_recording_of_a_different_voice_does_not_match(self):
        probe = voice_features.extract_from_samples(_noisy_voice("chen", random.Random(7)), 8000)
        self.assertLess(voice_features.compare(self.enrolled, probe), self.threshold)

    def test_a_low_sample_rate_is_reported_as_such(self):
        with self.assertRaises(voice_features.VoiceFeatureError) as caught:
            voice_features.extract_from_samples([0, 1000, -1000] * 2000, 3000)
        self.assertIn("at least 4000 Hz", str(caught.exception))


class FingerprintSpacingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enrolled = fingerprint_features.extract_from_pixels(*_fingerprint_pixels("alice"))
        cls.threshold = modalities.default_threshold("fingerprint")

    def test_template_holds_flow_field_and_spacing_map(self):
        self.assertEqual(len(self.enrolled), fingerprint_features.FEATURE_VECTOR_LENGTH)
        self.assertEqual(fingerprint_features.FEATURE_VECTOR_LENGTH, 768)
        spacing = self.enrolled[fingerprint_features.ORIENTATION_LENGTH:]
        self.assertTrue(all(value >= 0.0 for value in spacing))
        self.assertGreater(max(spacing), 0.0)

    def test_a_degraded_impression_of_the_same_print_matches(self):
        probe = _degraded_print("alice", random.Random(11))
        self.assertGreaterEqual(fingerprint_features.compare(self.enrolled, probe), self.threshold)

    def test_a_print_with_different_ridge_spacing_does_not_match(self):
        probe = _degraded_print("chen", random.Random(12))
        self.assertLess(fingerprint_features.compare(self.enrolled, probe), self.threshold)

    def test_an_earlier_512_value_template_is_refused(self):
        with self.assertRaises(fingerprint_features.FingerprintFeatureError):
            fingerprint_features.compare(self.enrolled[:512], self.enrolled)


class TemplateVersionTests(unittest.TestCase):
    def test_versions_of_the_changed_extractors_were_raised(self):
        self.assertEqual(modalities.template_version("voice"), 2)
        self.assertEqual(modalities.template_version("fingerprint"), 2)
        self.assertEqual(modalities.template_version("video"), 1)
        self.assertEqual(modalities.template_version("iris"), 1)
        self.assertEqual(modalities.template_version("face"), 2)
        self.assertEqual(modalities.template_version("breath"), 2)

    def test_an_unknown_modality_is_refused(self):
        with self.assertRaises(modalities.UnsupportedModalityError):
            modalities.template_version("wing_print")


if __name__ == "__main__":
    unittest.main()
