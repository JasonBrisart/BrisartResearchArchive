"""
File: hardware/tests/test_cameras.py

Purpose
-------
Checks the camera and folder capture paths: FFmpeg source handling and
option-injection refusal, splitting FFmpeg's PGM frame stream, real capture
from FFmpeg's built-in test pattern and from a generated video file (skipped
when FFmpeg is not installed), infrared capture through the FFmpeg connector, and waiting for a new
image in a watched folder.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.optional.ffmpeg_camera, hardware.cameras.folder_watch,
hardware.infrared.infrared_scanner, biometrics.codecs.pgm.
Standard library: os, shutil, subprocess, tempfile, unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Folder waiting uses a fake clock, so no test sleeps.

Known limitations
-----------------
No physical webcam, IP camera or infrared camera is exercised.

Examples
--------
python -m unittest hardware.tests.test_cameras
"""
import os
import subprocess
import tempfile
import unittest

from biometrics.codecs import pgm, video
from hardware.connectors.optional import ffmpeg_camera as cam
from hardware.cameras import folder_watch
from hardware.infrared.infrared_scanner import InfraredScanner

HAVE_FFMPEG = cam.find_ffmpeg() is not None


class SourceTests(unittest.TestCase):
    def test_source_forms(self):
        self.assertIn("lavfi", cam.input_args("test"))
        self.assertEqual(cam.input_args("rtsp://10.0.0.5/s1")[:2], ["-rtsp_transport", "tcp"])
        self.assertEqual(cam.input_args("http://cam/mjpg"), ["-i", "http://cam/mjpg"])
        self.assertEqual(cam.input_args("/dev/video0"), ["-f", "v4l2", "-i", "/dev/video0"])
        for bad in ("-f", "", "   "):
            with self.assertRaises(cam.CameraCaptureError):
                cam.input_args(bad)

    def test_split_stream(self):
        data = pgm.encode(2, 1, bytes([1, 2])) + pgm.encode(2, 1, bytes([3, 4]))
        frames = cam.split_pgm_stream(data)
        self.assertEqual([f["pixels"] for f in frames], [bytes([1, 2]), bytes([3, 4])])
        for bad in (data[:-1], b"P6\n2 1\n255\n" + bytes(6), b"P5\n2 1\n65535\n" + bytes(4)):
            with self.assertRaises(cam.CameraCaptureError):
                cam.split_pgm_stream(bad)
        with self.assertRaises(cam.CameraCaptureError):
            cam.split_pgm_stream(data, limit=1)

    def test_fractional_rates(self):
        self.assertEqual(video.rate_from_fps(10), 10)
        self.assertEqual(video.rate_from_fps(7.5), (15, 2))
        self.assertEqual(video.rate_from_fps(29.97), (2997, 100))
        for bad in (0, -1, True, "10"):
            with self.assertRaises(video.VideoFormatError):
                video.rate_from_fps(bad)


@unittest.skipUnless(HAVE_FFMPEG, "FFmpeg is not installed")
class FfmpegCaptureTests(unittest.TestCase):
    def test_still_and_clip_from_test_pattern(self):
        still = cam.capture_still("test", skip=2, max_side=160)
        self.assertEqual((still["width"], still["height"]), (160, 120))
        clip = cam.capture_clip("test", 1, fps=5, max_side=80)
        self.assertEqual(len(clip["frames"]), 5)
        self.assertTrue(all(len(f) == 80 * 60 for f in clip["frames"]))

    def test_video_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "walk.mp4")
            subprocess.run([cam.find_ffmpeg(), "-loglevel", "error", "-f", "lavfi", "-i",
                            "testsrc2=size=200x100:rate=20", "-t", "1", path], check=True)
            clip = cam.capture_clip(path, 1, fps=10, max_side=100)
        self.assertEqual((clip["width"], clip["height"], clip["frame_rate"]), (100, 50, 10))
        self.assertGreaterEqual(len(clip["frames"]), 9)

    def test_infrared_scanner_over_ffmpeg(self):
        scanner = InfraredScanner(cam.FfmpegFrameSource("test", max_side=64, spectrum="near_infrared"))
        scanner.connect()
        try:
            image = scanner.capture_image()
        finally:
            scanner.disconnect()
        self.assertEqual((image["width"], image["spectrum"]), (64, "near_infrared"))


class FolderWatchTests(unittest.TestCase):
    def test_new_image_is_returned_after_it_settles(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgm.write_pgm(os.path.join(tmp, "old.pgm"), 2, 2, bytes(4))
            before = folder_watch.snapshot(tmp)
            now = [0.0]

            def sleep(seconds):
                now[0] += seconds
                if now[0] >= 1.0 and not os.path.exists(os.path.join(tmp, "new.pgm")):
                    pgm.write_pgm(os.path.join(tmp, "new.pgm"), 2, 2, bytes([9] * 4))

            path = folder_watch.wait_for_new_image(tmp, timeout=10, settle=0.5, before=before,
                                                   clock=lambda: now[0], sleep=sleep)
            self.assertEqual(os.path.basename(path), "new.pgm")

    def test_timeout_and_unreadable(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = [0.0]

            def tick(seconds):
                now[0] += seconds

            with self.assertRaises(folder_watch.FolderWatchError):
                folder_watch.wait_for_new_image(tmp, timeout=2, clock=lambda: now[0], sleep=tick)
            with open(os.path.join(tmp, "half.jpg"), "wb") as handle:
                handle.write(b"\xff\xd8broken")
            with self.assertRaisesRegex(folder_watch.FolderWatchError, "half.jpg"):
                folder_watch.wait_for_new_image(tmp, timeout=10, before={}, clock=lambda: now[0],
                                                sleep=tick)


if __name__ == "__main__":
    unittest.main()
