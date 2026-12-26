"""
Brisart Audio Analyzer — tests for listening/* (features, profiles, voices, to-dos).

Purpose:
    Verifies what RecordingSorter "hears": the pure-Python FFT, speech/silence
    measurements, dead-air detection with full and sampled listening,
    clipping, voice recognition from reference clips, and the to-do items
    produced from all of it.

Communication / relationships:
    Exercises listening/features.py, listening/listen.py, listening/voices.py
    and listening/checks.py, using WAV files written by tests/helpers.py.

Settings / parameters:
    Synthetic voices differ in pitch and vocal-tract scale the way two real
    speakers do, and say random vowel sequences so content never repeats.

Edge cases:
    Covers dead air spanning sampled-listening gaps (merged and marked
    approximate), a voice with no reference clip (must not be credited to
    anyone), too-short reference clips, and unreadable files.

Known limitations:
    Recognition accuracy on real recordings is not something unit tests can
    establish; these tests pin the behaviour of the method.

Examples:
    python -m unittest discover -s tests
"""

import cmath
import contextlib
import io
import math
import os
import tempfile
import unittest

from helpers import synth_voice, write_wav

import cli
from listening.problems import format_clock, problems
from listening.features import FeatureExtractor
from listening.listen import listen
from listening.voices import build_models, match, reference_files


class FeatureTests(unittest.TestCase):
    def test_power_spectrum_matches_direct_dft(self):
        fx = FeatureExtractor(8000)
        frame = [math.sin(2 * math.pi * 440 * i / 8000) + 0.25 * math.cos(2 * math.pi * 1900 * i / 8000)
                 for i in range(fx.n)]
        power = fx.power_spectrum(frame)
        for k in (0, 7, 14, 60, fx.n // 2):
            direct = sum(frame[i] * cmath.exp(-2j * math.pi * k * i / fx.n) for i in range(fx.n))
            self.assertAlmostEqual(power[k], abs(direct) ** 2, delta=1e-6 * max(1.0, abs(direct) ** 2))

    def test_frame_sizes_follow_sample_rate(self):
        self.assertEqual((FeatureExtractor(8000).n, FeatureExtractor(22050).n, FeatureExtractor(48000).n),
                         (256, 512, 1024))


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def wav(self, name, samples, rate=8000):
        path = os.path.join(self.dir, name)
        write_wav(path, samples, rate=rate)
        return path

    def test_speech_silence_and_dead_air(self):
        speech = synth_voice(120, 1.0, 10, seed=1)
        path = self.wav("ep.wav", speech + [0.0] * 8000 * 70 + speech)
        full = listen(path, 100)
        self.assertEqual(full["format"], "WAV")
        self.assertAlmostEqual(full["duration"], 90.0)
        self.assertEqual(len(full["dead_air"]), 1)
        start, end, approximate = full["dead_air"][0]
        self.assertAlmostEqual(start, 10.0, delta=0.5)
        self.assertAlmostEqual(end, 80.0, delta=0.5)
        self.assertFalse(approximate)
        self.assertGreater(full["voice_frame_count"], 200)
        self.assertAlmostEqual(full["speech_level_db"], -24, delta=4)

    def test_sampled_listening_merges_dead_air_across_gaps(self):
        speech = synth_voice(120, 1.0, 10, seed=2)
        path = self.wav("ep.wav", speech + [0.0] * 8000 * 170 + speech)
        sampled = listen(path, 25)
        self.assertEqual(sampled["coverage"], 25)
        self.assertAlmostEqual(sampled["heard_seconds"], 15 + 15 + 15 + 10, delta=0.1)
        (start, end, approximate), = sampled["dead_air"]
        self.assertAlmostEqual(start, 10.0, delta=0.5)
        self.assertEqual(end, 135.0)
        self.assertTrue(approximate)

    def test_clipping_is_counted(self):
        tone = [max(-1.0, min(1.0, 1.6 * math.sin(2 * math.pi * 200 * i / 8000))) for i in range(8000 * 3)]
        profile = listen(self.wav("hot.wav", tone), 100)
        self.assertGreater(profile["clipped_ratio"], 0.1)
        self.assertEqual(profile["peak_db"], 0.0)


class VoiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        folder = os.path.join(cls.tmp.name, "voices")
        os.makedirs(os.path.join(folder, "Sarah Chen"))
        voices = {"jason": (110, 1.0), "sarah": (205, 1.17), "stranger": (150, 0.86)}

        def clip(path, who, seconds, seed):
            f0, tract = voices[who]
            write_wav(path, synth_voice(f0, tract, seconds, seed=seed), rate=8000)
            return path

        clip(os.path.join(folder, "Jason Brisart.wav"), "jason", 20, 10)
        clip(os.path.join(folder, "Sarah Chen", "a.wav"), "sarah", 12, 11)
        clip(os.path.join(folder, "Sarah Chen", "b.wav"), "sarah", 10, 12)
        clip(os.path.join(folder, "Mumbler.wav"), "stranger", 4, 13)
        cls.references = {name: [listen(p, 100) for p in paths] for name, paths in reference_files(folder).items()}

        def recording(parts, seed):
            samples = []
            for index, (who, seconds) in enumerate(parts):
                f0, tract = voices[who]
                samples += synth_voice(f0, tract, seconds, seed=seed * 10 + index)
            path = os.path.join(cls.tmp.name, f"ep{seed}.wav")
            write_wav(path, samples, rate=8000)
            return listen(path, 100)

        cls.duo = recording([("jason", 12), ("sarah", 12), ("jason", 9)], 1)
        cls.stranger = recording([("stranger", 15), ("jason", 15)], 2)
        cls.models, cls.problems = build_models(cls.references, [cls.duo, cls.stranger])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_reference_folders_and_short_clips(self):
        self.assertEqual(sorted(self.references), ["Jason Brisart", "Mumbler", "Sarah Chen"])
        self.assertEqual(len(self.references["Sarah Chen"]), 2)
        self.assertEqual(sorted(self.models.people), ["Jason Brisart", "Sarah Chen"])
        self.assertTrue(any("Mumbler" in p and "10 s" in p for p in self.problems))

    def test_both_known_voices_found_in_order(self):
        found, unmatched = match(self.duo, self.models)
        names = {name: (share, first) for name, share, first in found}
        self.assertEqual(set(names), {"Jason Brisart", "Sarah Chen"})
        self.assertGreater(names["Jason Brisart"][0], names["Sarah Chen"][0])
        self.assertLess(names["Jason Brisart"][1], names["Sarah Chen"][1])
        self.assertLess(unmatched, 0.5)

    def test_unknown_voice_is_not_credited(self):
        found, unmatched = match(self.stranger, self.models)
        self.assertEqual([name for name, _, _ in found], ["Jason Brisart"])
        self.assertGreater(unmatched, 0.3)

    def test_no_models_means_no_matches(self):
        self.assertEqual(build_models({}, [self.duo]), (None, []))


class ProblemTests(unittest.TestCase):
    CLEAN = {"format": "MP3", "speech_ratio": 0.8, "speech_level_db": -20,
             "clipped_ratio": 0.0, "dead_air": [], "damaged_frames": 0}

    def test_clean_recording_has_no_problems(self):
        self.assertEqual(problems(self.CLEAN, "ep.mp3", unmatched=0.0, have_references=True), [])

    def test_problems_become_plain_items(self):
        profile = {"format": "FLAC", "speech_ratio": 0.8, "speech_level_db": -34, "clipped_ratio": 0.002,
                   "dead_air": [[60.0, 211.0, True]], "damaged_frames": 3}
        text = "\n".join(problems(profile, "ep.m4a", unmatched=0.5, have_references=True))
        for expected in ("really FLAC but named .m4a", "3 damaged", "quiet (-34 dBFS)", "Clipping: 0.20%",
                         "2:31 of silence from 1:00 (approximate", "50% of the speech"):
            self.assertIn(expected, text)

    def test_voice_note_needs_clips_and_name_check_needs_name(self):
        self.assertEqual(problems(self.CLEAN, "ep.mp3", unmatched=0.9, have_references=False), [])
        self.assertEqual(problems(dict(self.CLEAN, format="FLAC"), ""), [])

    def test_clock_format(self):
        self.assertEqual([format_clock(s) for s in (None, 5, 75, 3725)], ["—", "0:05", "1:15", "1:02:05"])


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(list(argv))
        return code, out.getvalue()

    def test_info_reports_speech_and_problems(self):
        path = os.path.join(self.tmp.name, "talk.flac")
        write_wav(path, synth_voice(120, 1.0, 8, seed=3) + [0.0] * (16000 * 7))
        code, text = self.run_cli("info", path)
        self.assertEqual(code, 0)
        self.assertIn("talk.flac: WAV", text)
        self.assertIn("really WAV but named .flac", text)
        self.assertIn("Dead air", text)

    def test_unreadable_file(self):
        path = os.path.join(self.tmp.name, "junk.mp3")
        with open(path, "wb") as handle:
            handle.write(b"not audio" * 100)
        code, text = self.run_cli("info", path)
        self.assertEqual(code, 1)
        self.assertIn("Can't be read", text)

    def test_voices_recognises_reference_speaker(self):
        clips = os.path.join(self.tmp.name, "clips")
        os.mkdir(clips)
        write_wav(os.path.join(clips, "Ana.wav"), synth_voice(205, 1.17, 20, seed=31), rate=8000)
        write_wav(os.path.join(clips, "Bo.wav"), synth_voice(110, 1.0, 20, seed=32), rate=8000)
        write_wav(os.path.join(clips, "Cy.wav"), synth_voice(150, 0.86, 20, seed=33), rate=8000)
        path = os.path.join(self.tmp.name, "show.wav")
        write_wav(path, synth_voice(110, 1.0, 12, seed=21) + synth_voice(205, 1.17, 12, seed=22), rate=8000)
        code, text = self.run_cli("voices", path, "--clips", clips)
        self.assertEqual(code, 0)
        self.assertIn("Ana:", text)
        self.assertIn("Bo:", text)
        self.assertNotIn("Cy:", text)

    def test_bad_arguments(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            cli.main(["info", os.path.join(self.tmp.name, "missing.mp3")])
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
