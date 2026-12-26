"""
Brisart Audio Decoder — tests for audio/* (decoders, format detection, tags).

Purpose:
    Verifies that every pure-Python decoder produces the right audio: MP3
    against measurements from an independent decoder, FLAC bit-exactly, and
    WAV/AIFF in every supported sample format; that sampled listening returns
    correctly timed spans; that unsupported or broken files fail with a clear
    reason; and that embedded tags are read.

Communication / relationships:
    Exercises audio/source.py, audio/mp3.py, audio/flac.py, audio/pcm.py,
    audio/tags.py, audio/export.py and cli.py. Encoded fixtures come from
    tests/fixtures.py.

Settings / parameters:
    MP3 output must match the reference RMS of every 10 ms block to within
    1e-4 absolute — a wrong table, window or stereo step misses by orders of
    magnitude.

Edge cases:
    Covers MPEG-1 joint stereo and MPEG-2 mono, ID3v2.3 and v2.4 (UTF-8)
    tags, RIFF INFO and AIFF NAME tags, 8/16/24/32-bit, float and µ-law WAV,
    mislabelled files, Layer II, Ogg and empty files.

Known limitations:
    Intensity-stereo MP3 is not covered (no available encoder produces it).

Examples:
    python -m unittest discover -s tests
"""

import base64
import hashlib
import io
import math
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from helpers import write_aiff, write_wav

from audio.export import write_wav as write_exported
from audio.flac import FlacSource
from audio.mp3 import Mp3Source
from audio.pcm import G711
from audio.source import AudioError, open_audio
from audio.tags import read_id3
from cli import main
from fixtures import FLAC_FIXTURE, MP3_FIXTURES


def decode_all(path, bandwidth=None):
    source = open_audio(path)
    try:
        samples = []
        for _, part in source.spans(float("inf"), float("inf"), bandwidth):
            samples.extend(part)
        return source, samples
    finally:
        source.close()


class AudioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def fixture(self, name, data):
        path = os.path.join(self.dir, name)
        with open(path, "wb") as handle:
            handle.write(base64.b64decode(data))
        return path

    def test_mp3_matches_reference_decoder(self):
        for name, fixture in MP3_FIXTURES.items():
            with self.subTest(name):
                source, samples = decode_all(self.fixture(name, fixture["b64"]))
                self.assertIsInstance(source, Mp3Source)
                self.assertEqual((source.rate, len(samples), source.damaged_frames),
                                 (fixture["rate"], fixture["samples"], 0))
                block, lag = fixture["block"], fixture["lag"]
                for i, expected in enumerate(fixture["rms"]):
                    part = samples[lag + i * block: lag + (i + 1) * block]
                    rms = math.sqrt(sum(v * v for v in part) / block)
                    self.assertAlmostEqual(rms, expected, delta=1e-4, msg=f"block {i}")

    def test_mp3_tags(self):
        source = open_audio(self.fixture("m1.mp3", MP3_FIXTURES["m1.mp3"]["b64"]))
        self.assertEqual(source.tags.get("title"), "Fixture One")
        self.assertEqual(source.tags.get("track"), "7")
        source.close()
        source = open_audio(self.fixture("m2.mp3", MP3_FIXTURES["m2.mp3"]["b64"]))
        self.assertEqual(source.tags.get("artist"), "Jäsön")
        source.close()

    def test_mp3_sampled_spans_keep_exact_time(self):
        source = open_audio(self.fixture("m1.mp3", MP3_FIXTURES["m1.mp3"]["b64"]))
        spans = [(round(start, 3), len(part)) for start, part in source.spans(0.3, 0.6)]
        source.close()
        frame = 1152 / 44100
        self.assertEqual([s for s, _ in spans], [0.0, round(23 * frame, 3), round(46 * frame, 3)])
        self.assertTrue(all(n == 12 * 1152 for _, n in spans[:2]))
        self.assertAlmostEqual(source.duration, 48 * 1152 / 44100, places=6)

    def test_mp3_bandwidth_limit_halves_rate(self):
        path = self.fixture("m1.mp3", MP3_FIXTURES["m1.mp3"]["b64"])
        source, half = decode_all(path, bandwidth=8000)
        self.assertEqual(source.output_rate(8000), 22050)
        self.assertEqual(len(half), MP3_FIXTURES["m1.mp3"]["samples"] // 2)

    def test_flac_is_bit_exact(self):
        source, samples = decode_all(self.fixture("f1.flac", FLAC_FIXTURE["b64"]))
        self.assertIsInstance(source, FlacSource)
        sums = [round(v * 65536) for v in samples]
        self.assertEqual(len(sums), FLAC_FIXTURE["samples"])
        self.assertEqual(hashlib.sha256(",".join(map(str, sums)).encode()).hexdigest(), FLAC_FIXTURE["sha256"])
        self.assertEqual(source.tags.get("title"), "Flac Fixture")
        self.assertEqual(source.damaged_frames, 0)

    def test_flac_sampled_listening_skips_ahead(self):
        source = open_audio(self.fixture("f1.flac", FLAC_FIXTURE["b64"]))
        spans = list(source.spans(0.2, 0.5))
        source.close()
        self.assertEqual(len(spans), 2)
        self.assertGreaterEqual(spans[1][0], 0.5)
        self.assertLess(sum(len(p) for _, p in spans), FLAC_FIXTURE["samples"])

    def test_wav_sample_formats(self):
        stereo = [0.5, -0.25, -0.5, 0.25, 0.125, 0.125]
        for width, kind, tolerance in ((1, "pcm", 1 / 64), (2, "pcm", 1e-4), (3, "pcm", 1e-6),
                                       (4, "pcm", 1e-6), (4, "float", 1e-7)):
            with self.subTest(width=width, kind=kind):
                path = os.path.join(self.dir, f"w{width}{kind}.wav")
                write_wav(path, stereo, channels=2, rate=8000, width=width, kind=kind)
                _, mono = decode_all(path)
                for got, want in zip(mono, (0.125, -0.125, 0.125)):
                    self.assertAlmostEqual(got, want, delta=tolerance)

    def test_ulaw_wav_and_table(self):
        self.assertEqual(G711["ulaw"][0xFF], 0.0)
        self.assertAlmostEqual(G711["ulaw"][0x00], -32124 / 32768)
        path = os.path.join(self.dir, "u.wav")
        write_wav(path, [0xFF, 0x80], rate=8000, kind="ulaw")
        _, mono = decode_all(path)
        self.assertAlmostEqual(mono[1], 32124 / 32768)

    def test_aiff_and_riff_info_tags(self):
        aiff = os.path.join(self.dir, "a.aiff")
        write_aiff(aiff, [0.5, -0.5, 0.25], rate=11025, width=3, name="Aiff Title")
        source, mono = decode_all(aiff)
        self.assertEqual((source.format, source.rate, source.tags.get("title")), ("AIFF", 11025, "Aiff Title"))
        self.assertAlmostEqual(mono[2], 0.25, delta=1e-6)
        wav = os.path.join(self.dir, "t.wav")
        write_wav(wav, [0.0] * 10, info={"INAM": "Wav Title", "IART": "Jason"})
        source = open_audio(wav)
        self.assertEqual(source.tags, {"title": "Wav Title", "artist": "Jason"})

    def test_pcm_spans_seek_to_each_period(self):
        path = os.path.join(self.dir, "long.wav")
        write_wav(path, [0.1] * 8000 * 10, rate=8000)
        source = open_audio(path)
        spans = [(start, len(part)) for start, part in source.spans(1, 4)]
        self.assertEqual(spans, [(0, 8000), (4, 8000), (8, 8000)])

    def test_content_wins_over_extension(self):
        path = os.path.join(self.dir, "really_wav.mp3")
        write_wav(path, [0.0] * 100)
        self.assertEqual(open_audio(path).format, "WAV")

    def test_unsupported_and_broken_files_explain_themselves(self):
        cases = {
            "x.ogg": (b"OggS" + b"\x00" * 60, "convert it"),
            "x.m4a": (b"\x00\x00\x00\x20ftypM4A " + b"\x00" * 60, "convert it"),
            "x.mp2": (b"\xff\xfd\x94\x00" * 200, "Layer II"),
            "x.mp3": (b"not audio at all" * 10, "no MP3 frames"),
            "empty.wav": (b"", "empty"),
        }
        for name, (data, reason) in cases.items():
            with self.subTest(name):
                path = os.path.join(self.dir, name)
                with open(path, "wb") as handle:
                    handle.write(data)
                with self.assertRaisesRegex(AudioError, reason):
                    open_audio(path)

    def test_id3_frames_and_v1_fallback(self):
        def frame(name, text):
            body = b"\x03" + text.encode()
            return name.encode() + len(body).to_bytes(4, "big") + b"\x00\x00" + body
        frames = frame("TIT2", "Item Title") + frame("TPE1", "Jason")
        tag = b"ID3\x03\x00\x00" + bytes([0, 0, len(frames) >> 7, len(frames) & 0x7F]) + frames
        v1 = b"TAG" + b"Old Title".ljust(30, b"\x00") + b"".ljust(30, b"\x00") + b"Album".ljust(30, b"\x00") \
            + b"2024" + b"".ljust(28, b"\x00") + b"\x00\x05" + b"\x00"
        tags = read_id3(tag + b"\x00" * 50 + v1)
        self.assertEqual(tags, {"title": "Item Title", "artist": "Jason", "album": "Album",
                                "date": "2024", "track": "5"})


class ExportAndCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_export_round_trips_audio_and_tags(self):
        path = os.path.join(self.dir, "out.wav")
        write_exported(path, [0.5, -0.25, 0.0, 2.0], 8000, {"title": "Odd", "track": "3"})
        source, samples = decode_all(path)
        self.assertEqual(source.tags, {"title": "Odd", "track": "3"})
        for got, want in zip(samples, (0.5, -0.25, 0.0, 32767 / 32768)):
            self.assertAlmostEqual(got, want, delta=1e-4)

    def test_cli_info_and_decode_window(self):
        mp3 = os.path.join(self.dir, "m1.mp3")
        with open(mp3, "wb") as handle:
            handle.write(base64.b64decode(MP3_FIXTURES["m1.mp3"]["b64"]))
        out = io.StringIO()
        target = os.path.join(self.dir, "cut.wav")
        with redirect_stdout(out):
            self.assertEqual(main(["info", mp3]), 0)
            self.assertEqual(main(["decode", mp3, target, "--start", "0.5", "--seconds", "0.25"]), 0)
            broken = os.path.join(self.dir, "x.mp3")
            with open(broken, "wb") as handle:
                handle.write(b"junk" * 40)
            self.assertEqual(main(["info", broken]), 1)
        self.assertIn("MP3, 0:01, 44100 Hz, 2 channel(s)", out.getvalue())
        self.assertIn("title: Fixture One", out.getvalue())
        source, samples = decode_all(target)
        self.assertEqual((len(samples), source.tags.get("title")), (11025, "Fixture One"))


if __name__ == "__main__":
    unittest.main()
