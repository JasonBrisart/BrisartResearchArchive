"""
File: biometrics/tests/test_brvid3.py

Purpose
-------
Checks BRVID003, the colour / high-bit-depth / HDR video format: round
trips of gray, RGB and RGBA at 8, 10, 12 and 16 bits; PQ and HLG headers
with HDR metadata; frame-by-frame writing and reading; 8K, 12K and 16K
frame sizes; tone-mapping to 8-bit gray for the biometric readers; and
refusal of damaged or out-of-range files.

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.video.
Standard library: os, struct, tempfile, unittest, zlib.

Settings / parameters
---------------------
The 16K test writes one blank gray frame (about 130 MB in memory, a small
compressed file); the 8K and 12K tests check sizes without writing.

Edge cases
----------
Truncated files, a flipped byte in a frame, a header never closed (frame
count 0), 12-bit samples above 4095, unknown transfer codes.

Known limitations
-----------------
- Tone mapping is checked at its fixed points (black, PQ 100 nits, peak),
  not judged visually.

Examples
--------
python -m unittest biometrics.tests.test_brvid3
"""
import os
import tempfile
import unittest

from biometrics.codecs import video as v


class Brvid3Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "clip.brvid")

    def roundtrip(self, channels, depth, **options):
        w, h = 6, 4
        per = 1 if depth == 8 else 2
        top = (1 << depth) - 1
        frames = []
        for n in range(3):
            values = [(i * 37 + n * 11) % (top + 1) for i in range(w * h * channels)]
            frames.append(bytes(values) if per == 1 else b"".join(x.to_bytes(2, "big") for x in values))
        v.write_video_v3(self.path, w, h, (30000, 1001), frames, channels=channels, bit_depth=depth, **options)
        with v.BrvidReader(self.path) as reader:
            got = [f for _, f in reader.frames()]
        self.assertEqual(got, frames)
        return v.read_video(self.path)

    def test_every_colour_layout_and_bit_depth_round_trips(self):
        for channels in (1, 3, 4):
            for depth in (8, 10, 12, 16):
                for compress in (True, False):
                    with self.subTest(channels=channels, depth=depth, compress=compress):
                        clip = self.roundtrip(channels, depth, compress=compress)
                        self.assertEqual(len(clip["frames"]), 3)
                        self.assertEqual(len(clip["frames"][0]), 24)          # 8-bit gray for the readers
                        self.assertEqual(clip["timestamps_us"], [0, 33366, 66733])

    def test_hdr_header_and_metadata(self):
        hdr = {"max_cll": 1000, "max_fall": 400, "mastering_max_nits": 1000, "mastering_min_nits": 0.005}
        self.roundtrip(3, 10, primaries="bt2020", transfer="pq", hdr=hdr)
        info = v.probe(self.path)
        self.assertEqual((info["version"], info["transfer"], info["primaries"], info["hdr"]), (3, "pq", "bt2020", True))
        self.assertEqual(info["hdr_metadata"], hdr)
        self.roundtrip(3, 10, primaries="bt2020", transfer="hlg")
        self.assertTrue(v.probe(self.path)["hdr"])

    def test_pq_tone_mapping_fixed_points(self):
        table = v.display_table(10, "pq")
        self.assertEqual(table[0], 0)
        self.assertEqual(table[1023], 255)                  # 10,000 nits clips to white
        self.assertTrue(200 < table[520] < 245)             # ~100 nits: bright but not clipped
        self.assertEqual(v.display_table(8, "sdr"), bytes(range(256)))

    def test_very_large_frames(self):
        for w, h in ((7680, 4320), (12288, 6480), (15360, 8640)):
            v._check_v3_fields(w, h, 24, "visible", 16, 3, "bt2020", "pq")
        with self.assertRaises(v.VideoFormatError):
            v._check_v3_fields(32768, 32768, 24, "visible", 16, 4, "bt2020", "pq")   # 8 GiB a frame
        w, h = 15360, 8640
        with v.BrvidWriter(self.path, w, h, 24, channels=1) as writer:
            writer.add_frame(bytes(w * h))
        with v.BrvidReader(self.path) as reader:
            (stamp, frame), = list(reader.frames())
        self.assertEqual((stamp, len(frame)), (0, w * h))

    def test_damaged_files_are_refused(self):
        self.roundtrip(3, 12)
        with open(self.path, "rb") as handle:
            data = bytearray(handle.read())
        for broken in (data[:-3], data[:40] + bytes([data[40] ^ 1]) + data[41:],
                       data[:20] + bytes([data[20] ^ 1]) + data[21:]):
            with open(self.path, "wb") as handle:
                handle.write(bytes(broken))
            with self.assertRaises(v.VideoFormatError):
                v.read_video(self.path)
        with self.assertRaises(v.VideoFormatError):
            v.write_video_v3(self.path, 2, 1, 30, [bytes([0x10, 0]) * 2], channels=1, bit_depth=12)
        self.assertFalse(os.path.exists(self.path))         # a refused write leaves no half file
        writer = v.BrvidWriter(self.path, 2, 1, 30, channels=1)
        writer._handle.close()                              # never closed properly: frame count 0
        with self.assertRaises(v.VideoFormatError):
            v.probe(self.path)
        with self.assertRaises(v.VideoFormatError):
            v.BrvidWriter(self.path, 2, 1, 30, transfer="dolby")

    def test_older_formats_still_read(self):
        v.write_video(self.path, 2, 2, 5, [b"\x01\x02\x03\x04"])
        self.assertEqual(v.read_video(self.path)["version"], 1)
        v.write_video(self.path, 2, 2, 5, [b"\x01\x02\x03\x04"], version=2)
        self.assertEqual(v.read_video(self.path)["version"], 2)


if __name__ == "__main__":
    unittest.main()
