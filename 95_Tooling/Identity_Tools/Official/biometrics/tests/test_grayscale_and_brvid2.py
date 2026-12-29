"""
File: biometrics/tests/test_grayscale_and_brvid2.py

Purpose
-------
Checks the Netpbm variants (plain and binary PBM, plain PGM, 16-bit PGM) and
BRVID002 clips decode to the same pixels the encoder wrote, and that damaged
or oversized inputs are refused with the codec's own error.

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.pgm, biometrics.codecs.video. Standard library: unittest, struct.

Settings / parameters
---------------------
None.

Edge cases
----------
16-bit samples are scaled to 0-255; black-and-white images map to 0 and 255.

Known limitations
-----------------
Uses small synthetic frames only.

Examples
--------
python -m unittest biometrics.tests.test_grayscale_and_brvid2
"""
import unittest

from biometrics.codecs import pgm, video


class NetpbmVariantTests(unittest.TestCase):
    def test_plain_pgm_and_pbm_decode(self):
        self.assertEqual(pgm.decode_any(b"P2\n2 1\n255\n0 255\n")["pixels"], bytes([0, 255]))
        self.assertEqual(pgm.decode_any(b"P1\n2 1\n1 0\n")["pixels"], bytes([0, 255]))

    def test_binary_pbm_round_trips_black_and_white(self):
        data = pgm.encode_pbm(3, 2, bytes([0, 200, 0, 255, 10, 255]))
        self.assertEqual(pgm.decode_any(data)["pixels"], bytes([0, 255, 0, 255, 0, 255]))

    def test_sixteen_bit_pgm_is_scaled(self):
        data = b"P5\n1 1\n65535\n\xff\xff"
        self.assertEqual(pgm.decode_any(data)["pixels"], bytes([255]))

    def test_bad_inputs_are_refused(self):
        for bad in (b"P1\n2 1\n1 2\n", b"P2\n2 1\n255\n0\n", b"P5\n99999 1\n255\n", b"P9\n1 1\n"):
            with self.assertRaises(pgm.PgmFormatError):
                pgm.decode_any(bad)


class Brvid2Tests(unittest.TestCase):
    FRAMES = [bytes([i] * 4) for i in range(3)]

    def test_round_trip_with_fractional_rate_and_timestamps(self):
        data = video.encode(2, 2, (30000, 1001), self.FRAMES, version=2,
                            spectrum="near_infrared", timestamps_us=[0, 33366, 66733])
        clip = video.decode(data)
        self.assertEqual(clip["frames"], self.FRAMES)
        self.assertAlmostEqual(clip["frame_rate"], 29.97, places=2)

    def test_uncompressed_and_v1_still_decode(self):
        for data in (video.encode(2, 2, 30, self.FRAMES, version=2, compress=False),
                     video.encode(2, 2, 30, self.FRAMES)):
            self.assertEqual(video.decode(data)["frames"], self.FRAMES)

    def test_damaged_clip_is_refused(self):
        data = bytearray(video.encode(2, 2, 30, self.FRAMES, version=2))
        for i in (10, len(data) - 2):
            bad = bytearray(data); bad[i] ^= 0xFF
            with self.assertRaises(video.VideoFormatError):
                video.decode(bytes(bad))
        with self.assertRaises(video.VideoFormatError):
            video.decode(bytes(data[:-3]))


if __name__ == "__main__":
    unittest.main()
