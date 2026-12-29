"""
File: biometrics/tests/test_capture_quality.py

Purpose
-------
Unit tests for biometrics/features/capture_quality.py: every synthetic sample
passes, and blurred, washed-out, clipped, tiny, quiet, short and frame-starved
captures are reported with a reason.

Contains 9 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.features.capture_quality
- biometrics.samples.sample_generator, biometrics.samples.body_samples
- biometrics.codecs.wave_tools, biometrics.codecs.video, biometrics.codecs.pgm
Standard library: pathlib, tempfile, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Each test writes into its own temporary folder.

Edge cases
----------
- Every make-samples output is acceptable (or, for file-based modalities,
  not checked).
- A face blurred with a 5 x 5 box fails sharpness; an image with grey-level
  spread under 8 fails contrast; a half-white image fails clipping; a 20 x 20
  image fails size.
- A WAV at 0.1% of full scale fails loudness; a 0.2 s WAV fails duration; a
  2-frame clip fails frame count; an unreadable file raises
  CaptureQualityError.

Known limitations
-----------------
- Thresholds are checked on synthetic captures only.

Examples
--------
::

    python -m unittest biometrics.tests.test_capture_quality -v
"""

import tempfile
import unittest
from pathlib import Path

from biometrics.codecs import pgm, video, wave_tools
from biometrics.features import capture_quality
from biometrics.samples import sample_generator


def _box_blur(width, height, pixels, radius=2):
    out = bytearray(len(pixels))
    for y in range(height):
        for x in range(width):
            total = count = 0
            for yy in range(max(0, y - radius), min(height, y + radius + 1)):
                for xx in range(max(0, x - radius), min(width, x + radius + 1)):
                    total += pixels[yy * width + xx]
                    count += 1
            out[y * width + x] = total // count
    return bytes(out)


class CaptureQualityTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_every_synthetic_sample_is_acceptable(self):
        for path in sample_generator.write_samples(self.folder, "quality"):
            modality = path.stem[len("quality_"):]
            with self.subTest(modality=modality):
                report = capture_quality.assess(modality, path)
                self.assertTrue(report["acceptable"], report["problems"])
                self.assertEqual(report["checked"], modality not in (
                    "signature", "keystroke", "dna", "saliva", "breath", "ecg"))

    def test_a_blurred_face_fails_sharpness(self):
        face = sample_generator.generate_face_pixels("blurry")
        blurred = _box_blur(face["width"], face["height"], face["pixels"])
        report = capture_quality.assess_image_pixels("face", face["width"], face["height"], blurred)
        self.assertFalse(report["acceptable"])
        self.assertIn("blurred", " ".join(report["problems"]))
        sharp = capture_quality.assess_image_pixels("face", face["width"], face["height"], face["pixels"])
        self.assertGreater(sharp["measures"]["sharpness"], report["measures"]["sharpness"])

    def test_low_contrast_fails(self):
        pixels = bytes(120 + (i % 7) for i in range(64 * 64))
        report = capture_quality.assess_image_pixels("palmprint", 64, 64, pixels)
        self.assertIn("contrast", " ".join(report["problems"]))

    def test_clipped_exposure_fails(self):
        pixels = bytes(255 if i % 2 else (i * 7) % 200 for i in range(64 * 64))
        report = capture_quality.assess_image_pixels("fingerprint", 64, 64, pixels)
        self.assertIn("pure black or white", " ".join(report["problems"]))

    def test_tiny_image_fails(self):
        pixels = bytes((i * 37) % 256 for i in range(20 * 20))
        report = capture_quality.assess_image_pixels("iris", 20, 20, pixels)
        self.assertIn("20 x 20", " ".join(report["problems"]))
        self.assertNotIn("sharpness", report["measures"])

    def test_quiet_and_short_audio_fail(self):
        quiet = self.folder / "quiet.wav"
        wave_tools.write_wave(quiet, 8000, [30 if i % 2 else -30 for i in range(16000)])
        self.assertIn("too quiet", " ".join(capture_quality.assess("voice", quiet)["problems"]))
        short = self.folder / "short.wav"
        wave_tools.write_wave(short, 8000, [8000 if i % 2 else -8000 for i in range(1600)])
        self.assertIn("0.20 s", " ".join(capture_quality.assess("voice", short)["problems"]))

    def test_clip_with_too_few_frames_fails(self):
        path = self.folder / "short.brvid"
        frame = bytes((i * 13) % 256 for i in range(32 * 32))
        video.write_video(path, 32, 32, 5, [frame, frame])
        self.assertIn("2 frames", " ".join(capture_quality.assess("video", path)["problems"]))

    def test_unreadable_file_raises(self):
        path = self.folder / "broken.pgm"
        path.write_bytes(b"not an image")
        with self.assertRaises(capture_quality.CaptureQualityError):
            capture_quality.assess("face", path)

    def test_unknown_modality_is_not_checked(self):
        report = capture_quality.assess("retina", self.folder / "missing.pgm")
        self.assertEqual((report["checked"], report["acceptable"]), (False, True))


if __name__ == "__main__":
    unittest.main()
