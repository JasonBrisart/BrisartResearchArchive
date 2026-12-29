"""
File: hardware/tests/test_pixel_formats.py

Purpose
-------
Checks that every camera pixel format a connector may name becomes the
grayscale the matchers expect: packed RGB/BGR orders, 16-bit byte orders,
row padding, YUV luma and its video-range expansion, Bayer luma for all four
phases, encoded pictures, and the refusals. Also checks that a converted
frame's tag covers the buffer as the camera delivered it.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.pixel_formats, contracts; biometrics.codecs.png.
Standard library: struct, unittest.

Settings / parameters
---------------------
A 4 x 2 image whose colours are known, so every expected value is worked
out in the test.

Edge cases
----------
Odd sizes for 4:2:0, short buffers, bad strides and a mismatched encoded size.

Known limitations
-----------------
Buffers are built by the tests, not taken from real cameras.

Examples
--------
python -m unittest hardware.tests.test_pixel_formats
"""
import struct
import unittest

from biometrics.codecs import png
from hardware.connectors import contracts as c
from hardware.connectors import pixel_formats as pf

RGB = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255),
       (10, 20, 30), (200, 100, 50), (0, 0, 0), (128, 128, 128)]
LUMA = [(r * 299 + g * 587 + b * 114 + 500) // 1000 for r, g, b in RGB]
KEY = bytes(range(32))


def item(fmt, samples, width=4, height=2, **kw):
    out = {"pixel_format": fmt, "samples": samples, "width": width, "height": height,
           "spectrum": "visible", "timestamp_us": 1}
    out.update(kw)
    return out


class PackedTests(unittest.TestCase):
    def test_every_channel_order_gives_bt601_luma(self):
        layouts = {"rgb24": lambda r, g, b: (r, g, b), "bgr24": lambda r, g, b: (b, g, r),
                   "rgba32": lambda r, g, b: (r, g, b, 9), "bgra32": lambda r, g, b: (b, g, r, 9),
                   "argb32": lambda r, g, b: (9, r, g, b), "abgr32": lambda r, g, b: (9, b, g, r)}
        for fmt, lay in layouts.items():
            with self.subTest(fmt=fmt):
                buf = bytes(v for px in RGB for v in lay(*px))
                self.assertEqual(pf.to_gray(item(fmt, buf)), (4, 2, 8, bytes(LUMA)))

    def test_sixteen_bit_orders_and_padding(self):
        values = [0, 1000, 4095, 65535, 300, 7, 60000, 12345]
        be = struct.pack(">8H", *values)
        le = struct.pack("<8H", *values)
        self.assertEqual(pf.to_gray(item("gray16be", be))[3], be)
        self.assertEqual(pf.to_gray(item("gray16le", le))[2:], (16, be))
        padded = le[:8] + b"\xEE" * 4 + le[8:] + b"\xEE" * 4
        self.assertEqual(pf.to_gray(item("gray16le", padded, stride=12))[3], be)
        rgb48 = struct.pack("<24H", *[v * 257 for px in RGB for v in px])
        self.assertEqual(pf.to_gray(item("rgb48le", rgb48))[3], struct.pack(">8H", *[(r * 299 + g * 587 + b * 114 + 500) // 1000
                                                   for r, g, b in ((x * 257, y * 257, z * 257) for x, y, z in RGB)]))

    def test_gray8_with_stride(self):
        self.assertEqual(pf.to_gray(item("gray8", bytes([1, 2, 3, 4, 0, 0, 5, 6, 7, 8]), stride=6))[3],
                         bytes([1, 2, 3, 4, 5, 6, 7, 8]))


class YuvTests(unittest.TestCase):
    Y = [16, 60, 125, 235, 0, 255, 100, 200]
    EXPANDED = [0, 51, 127, 255, 0, 255, 98, 214]

    def test_packed_422_takes_luma(self):
        yuyv = bytes(v for i in range(0, 8, 2) for v in (self.Y[i], 128, self.Y[i + 1], 128))
        uyvy = bytes(v for i in range(0, 8, 2) for v in (128, self.Y[i], 128, self.Y[i + 1]))
        for fmt, buf in (("yuyv", yuyv), ("yuy2", yuyv), ("uyvy", uyvy)):
            with self.subTest(fmt=fmt):
                self.assertEqual(pf.to_gray(item(fmt, buf))[3], bytes(self.EXPANDED))
        self.assertEqual(pf.to_gray(item("yuyv", yuyv, yuv_range="full"))[3], bytes(self.Y))

    def test_planar_420(self):
        buf = bytes(self.Y) + bytes([128] * 4)
        for fmt in ("nv12", "nv21", "i420", "yv12"):
            with self.subTest(fmt=fmt):
                self.assertEqual(pf.to_gray(item(fmt, buf, yuv_range="full"))[3], bytes(self.Y))

    def test_refusals(self):
        for bad in (item("nv12", bytes(9), width=3), item("nv12", bytes(10)), item("i420", bytes(12), height=3),
                    item("yuyv", bytes(16), yuv_range="tv")):
            with self.subTest(bad=bad["pixel_format"]), self.assertRaises(c.ConnectorError):
                pf.to_gray(bad)


class BayerTests(unittest.TestCase):
    def mosaic(self, pattern, colour):
        """A flat-colour Bayer frame: each site holds its own channel of ``colour``."""
        r, g, b = colour
        value = {"r": r, "g": g, "b": b}
        return bytes(value[pattern[(y % 2) * 2 + x % 2]] for y in range(4) for x in range(6))

    def test_every_phase_recovers_flat_colour(self):
        for pattern in ("rggb", "bggr", "grbg", "gbrg"):
            for colour in ((200, 40, 90), (10, 250, 30), (90, 90, 90)):
                with self.subTest(pattern=pattern, colour=colour):
                    want = (colour[0] * 299 + colour[1] * 587 + colour[2] * 114 + 500) // 1000
                    got = pf.to_gray(item(f"bayer_{pattern}8", self.mosaic(pattern, colour), 6, 4))
                    self.assertEqual(got[:3], (6, 4, 8))
                    self.assertTrue(all(abs(v - want) <= 1 for v in got[3]), (want, set(got[3])))

    def test_sixteen_bit_bayer(self):
        raw = self.mosaic("rggb", (200, 40, 90))
        words = struct.pack("<24H", *[v * 257 for v in raw])
        got = pf.to_gray(item("bayer_rggb16le", words, 6, 4))
        self.assertEqual(got[2], 16)
        self.assertEqual(len(got[3]), 48)


class EncodedAndBoundaryTests(unittest.TestCase):
    def test_encoded_picture_and_size_check(self):
        picture = png.encode(4, 2, bytes(LUMA))
        frame = {"pixel_format": "png", "samples": picture, "spectrum": "visible", "timestamp_us": 1}
        self.assertEqual(pf.to_gray(frame), (4, 2, 8, bytes(LUMA)))
        with self.assertRaises(c.ConnectorError):
            pf.to_gray(dict(frame, width=5))
        with self.assertRaises(c.ConnectorError):
            pf.to_gray(dict(frame, samples=b"not a picture"))

    def test_refusals(self):
        buf = bytes(24)
        for bad in (item("rgb30", buf), item("rgb24", buf[:23]), item("rgb24", buf, stride=11),
                    item("rgb24", buf, width=0), item("rgb24", b""), item("gray8", "text")):
            with self.subTest(bad=str(bad)[:50]), self.assertRaises(c.ConnectorError):
                pf.to_gray(bad)

    def test_contract_converts_and_tags_the_delivered_buffer(self):
        buf = bytes(v for px in RGB for v in (px[2], px[1], px[0]))
        frame = item("bgr24", buf, timestamp_us=5)
        frame["tag"] = c.tag_item("frame", frame, KEY)
        guard = c.BoundaryGuard("frame", KEY)
        checked = guard.accept(frame)
        self.assertEqual((checked["bit_depth"], checked["samples"]), (8, bytes(LUMA)))
        self.assertEqual(checked["raw_samples"], buf)
        changed = dict(frame, samples=buf[:-1] + b"\x01", timestamp_us=6)
        with self.assertRaises(c.ConnectorError):
            c.BoundaryGuard("frame", KEY).accept(changed)

    def test_plain_frames_are_unchanged(self):
        plain = {"width": 4, "height": 2, "bit_depth": 8, "samples": bytes(LUMA), "spectrum": "visible",
                 "timestamp_us": 1}
        checked = c.check_frame(plain)
        self.assertNotIn("raw_samples", checked)
        self.assertEqual(c.canonical_bytes("frame", checked), c.canonical_bytes("frame", plain))


if __name__ == "__main__":
    unittest.main()
