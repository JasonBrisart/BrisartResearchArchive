"""
Brisart Research Archive -- Identity Tools: tests for biometrics/capture/acquire.py and plans.py.

Purpose
-------
Runs capture plans end to end with stand-in devices: a camera that sends
synthetic pictures and clips, sample sources that send synthetic sensor
recordings, sweeps and sounds, and the Cyton EEG driver fed packets. Each
capture must be saved in its reader's format and accepted by the reader
and the quality checks, and every refusal must leave no file. Also checks
that every biometric has a plan whose method matches the catalogue.

Communication / relationships
-----------------------------
Depends on: biometrics.capture (acquire, plans), biometrics.engine
(catalogue), biometrics.samples.sample_generator,
biometrics.codecs (pgm, video, wave_tools), hardware.connectors (loader,
serial_port), hardware.tests.test_sensors (Cyton packets). Standard library:
pathlib, random, tempfile, unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Wrong spectrum, wrong modality, too slow a sensor, a reader refusal.

Known limitations
-----------------
Stand-ins only; no real camera, sensor or microphone.

Examples
--------
::

    python -m unittest biometrics.tests.test_acquire -v
"""

import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics.capture import acquire, plans
from biometrics.codecs import pgm, video, wave_tools
from biometrics.engine import catalogue
from biometrics.samples import sample_generator
from hardware.connectors import loader, serial_port
from hardware.connectors.contracts import FrameSource, SampleSource
from hardware.tests.test_sensors import FakePort, eeg_stream

METHOD_KIND = {"picture": "image", "clip": "video", "sound": "sound"}


class FramesFrom(FrameSource):
    """Sends the given 8-bit frames (with a little noise so none repeats), 10 frames a second."""

    def __init__(self, width, height, frames, spectrum="visible"):
        self.width, self.height, self.frames, self.spectrum = width, height, frames, spectrum
        self.n = 0
        self.rng = random.Random(4)

    def open(self):
        self.n = 0

    def close(self):
        pass

    def describe(self):
        return {"connector": "test frames"}

    def read_frame(self):
        base = self.frames[self.n % len(self.frames)]
        noisy = bytes(min(255, v + self.rng.randint(0, 1)) for v in base)
        self.n += 1
        return {"width": self.width, "height": self.height, "bit_depth": 8, "samples": noisy,
                "spectrum": self.spectrum, "timestamp_us": self.n * 100000}


class RecordingOf(SampleSource):
    def __init__(self, recording):
        self.recording = recording

    def open(self):
        pass

    def close(self):
        pass

    def describe(self):
        return {"connector": "test recording"}

    def read_recording(self):
        return self.recording


def _sample(folder, modality, seed="acq", capture=0):
    suffix, writer = sample_generator.CAPTURE_FILES[modality]
    path = Path(folder) / f"{seed}-{modality}{suffix}"
    writer(path, seed, capture)
    return path


class PlanTests(unittest.TestCase):
    def test_every_biometric_has_a_plan_that_matches_its_kind(self):
        self.assertEqual(set(plans.PLANS), set(catalogue.ENTRIES))
        for modality, plan in plans.PLANS.items():
            with self.subTest(modality=modality):
                self.assertEqual(METHOD_KIND.get(plan.method, "recording"), catalogue.ENTRIES[modality].kind)
                self.assertTrue(plan.steps)
                if plan.connector:
                    self.assertIn(plan.connector[0], loader.BUILT_IN)
                self.assertTrue(plans.how(modality)[0].startswith(catalogue.label(modality)))

    def test_plan_columns_match_the_readers_files(self):
        with tempfile.TemporaryDirectory() as folder:
            for modality, plan in plans.PLANS.items():
                if plan.columns and sample_generator.CAPTURE_FILES[modality][0] == ".csv":
                    with self.subTest(modality=modality):
                        lines = [l for l in _sample(folder, modality).read_text().splitlines()
                                 if l and not l.startswith("#")]
                        self.assertEqual(len(lines[0].split(",")), len(plan.columns))

    def test_every_suggested_connector_builds(self):
        for modality, plan in plans.PLANS.items():
            if plan.connector is None:
                continue
            with self.subTest(modality=modality):
                if plan.connector[1].get("source") == "auto":
                    # the camera / stream plans search this computer; none is attached here
                    with self.assertRaisesRegex(acquire.CaptureError, "found no"):
                        acquire.connector_for(modality)
                else:
                    acquire.connector_for(modality)
        with self.assertRaises(acquire.CaptureError):
            acquire.connector_for("signature")


class AcquireTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.folder = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def test_pictures(self):
        for modality, spectrum in (("face", "visible"), ("toe_print", "visible"), ("palm_vein", "near_infrared"),
                                   ("face_thermal", "thermal_infrared")):
            with self.subTest(modality=modality):
                image = pgm.read_pgm(_sample(self.folder, modality))
                camera = FramesFrom(image["width"], image["height"], [image["pixels"]], spectrum)
                summary = acquire.acquire(modality, camera, self.folder / f"out-{modality}.pgm")
                self.assertTrue(Path(summary["path"]).exists())
                self.assertIn("sharpest", summary["detail"])

    def test_clips_including_chewing(self):
        for modality in ("chewing", "blink_pattern", "lip_motion"):
            with self.subTest(modality=modality):
                clip = video.read_video(_sample(self.folder, modality))
                camera = FramesFrom(clip["width"], clip["height"], clip["frames"])
                summary = acquire.acquire(modality, camera, self.folder / f"out-{modality}.brvid")
                self.assertEqual(len(video.read_video(summary["path"])["frames"]),
                                 int(plans.plan(modality).seconds * plans.plan(modality).fps))

    def test_recordings_and_sweeps(self):
        for modality in ("pulse_wave", "bioimpedance", "skin_spectrum", "grip_pressure", "body_odor", "ecg"):
            with self.subTest(modality=modality):
                source = loader.load("synthetic-recorder", {"modality": modality, "seed": "acq"}, kind="samples")
                summary = acquire.acquire(modality, source, self.folder / f"out-{modality}.csv")
                header = Path(summary["path"]).read_text().splitlines()[0]
                if plans.plan(modality).columns:
                    self.assertEqual(header, ",".join(plans.plan(modality).columns))

    def test_eeg_through_the_cyton_driver(self):
        port = FakePort(eeg_stream(5), gate=b"b")
        with mock.patch.object(serial_port, "open_port", return_value=port), mock.patch("time.sleep"):
            board = acquire.connector_for("brainwave", {"seconds": 5, "channels": "1-4"})
            summary = acquire.acquire("brainwave", board, self.folder / "eeg.csv")
        self.assertIn("250.0 samples a second", summary["detail"])

    def test_sounds(self):
        for modality in ("voice", "heart_sound", "ear_echo"):
            with self.subTest(modality=modality):
                wave = wave_tools.read_wave(_sample(self.folder, modality))
                rows = [[n / wave["sample_rate"], s] for n, s in enumerate(wave["samples"])]
                source = RecordingOf({"modality": modality, "columns": ["time_s", "amplitude"], "rows": rows})
                summary = acquire.acquire(modality, source, self.folder / f"out-{modality}.wav")
                self.assertEqual(wave_tools.read_wave(summary["path"])["sample_rate"], wave["sample_rate"])

    def test_refusals_leave_no_file(self):
        image = pgm.read_pgm(_sample(self.folder, "palm_vein"))
        cases = (
            ("palm_vein", FramesFrom(image["width"], image["height"], [image["pixels"]], "visible"), "near-infrared"),
            ("pulse_wave", loader.load("synthetic-recorder", {"modality": "ecg"}, kind="samples"), "not 'pulse_wave'"),
            ("ecg", RecordingOf({"modality": "ecg", "columns": ["time_s", "v"],
                                 "rows": [[n / 50, n % 7] for n in range(1500)]}), "needs at least 250"),
            ("face", FramesFrom(16, 16, [bytes(range(256))]), "refused"),
        )
        for modality, source, words in cases:
            with self.subTest(modality=modality):
                output = self.folder / f"refused-{modality}"
                with self.assertRaises(acquire.CaptureError) as caught:
                    acquire.acquire(modality, source, output)
                self.assertIn(words, str(caught.exception))
                self.assertFalse(output.exists())

    def test_on_screen_and_import_plans_are_not_device_captures(self):
        for modality in ("keystroke", "dna"):
            with self.assertRaises(acquire.CaptureError):
                acquire.acquire(modality, None, self.folder / "x.csv")


if __name__ == "__main__":
    unittest.main()
