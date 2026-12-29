"""
File: biometrics/tests/test_reader_accuracy_121.py

Purpose
-------
Tests for the 1.21.0 reader and accuracy work: the TIFF reader (files built
here byte by byte: uncompressed, PackBits, LZW, Deflate, the horizontal
predictor, big-endian 16-bit, palette, bilevel, and refusals), colour PPM
(P3 and P6), two-bin gradient histograms, the symmetric face score, and the
drift-resistant breath response.

Contains 10 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.tiff, image_loader, pgm
- biometrics.features.gradient_histograms, face_features, breath_features
- biometrics.samples.sample_generator, record_samples
Standard library: struct, zlib, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Images are 5 x 3 unless a test says otherwise.

Edge cases
----------
TiffTests: every compression gives the same pixels; predictor, 16-bit
big-endian, palette and bilevel decode exactly; tiles without a size,
JPEG-compressed, YCbCr and out-of-file strips are refused.
PpmTests: colour becomes BT.601 gray in both encodings.
AccuracyTests: soft binning splits weight; face scores are symmetric; breath
drift no longer moves the pattern; a drift-only recording is refused while
generated exhalations are all accepted.

Known limitations
-----------------
- The TIFF files are made by this test, not by a scanner.

Examples
--------
::

    python -m unittest biometrics.tests.test_reader_accuracy_121 -v
"""

import struct
import unittest
import zlib

from biometrics.codecs import image_loader, tiff
from biometrics.features import breath_features, face_features, gradient_histograms
from biometrics.samples import record_samples, sample_generator

GRAY = bytes([0, 10, 20, 30, 40, 250, 240, 230, 220, 210, 5, 105, 205, 55, 155])


def make_tiff(width, height, data, bps=8, spp=1, photometric=1, compression=1, predictor=1,
              order="<", extra=None, rows_per_strip=None):
    """A one-image TIFF with every strip in ``data`` (a list of byte strings)."""
    strips = data if isinstance(data, list) else [data]
    entries = {256: (4, [width]), 257: (4, [height]), 258: (3, [bps] * spp), 259: (3, [compression]),
               262: (3, [photometric]), 277: (3, [spp]), 278: (4, [rows_per_strip or height]),
               317: (3, [predictor])}
    entries.update(extra or {})
    header_end = 8
    body = bytearray()
    offsets = []
    for strip in strips:
        offsets.append(header_end + len(body))
        body += strip
    entries[273] = (4, offsets)
    entries[279] = (4, [len(s) for s in strips])
    blobs = bytearray()
    ifd_offset = header_end + len(body)
    count = len(entries)
    blob_base = ifd_offset + 2 + 12 * count + 4
    raw = bytearray(struct.pack(order + "H", count))
    for tag in sorted(entries):
        kind, values = entries[tag]
        code = {3: "H", 4: "I"}[kind]
        packed = struct.pack(order + code * len(values), *values)
        if len(packed) <= 4:
            raw += struct.pack(order + "HHI", tag, kind, len(values)) + packed.ljust(4, b"\0")
        else:
            raw += struct.pack(order + "HHII", tag, kind, len(values), blob_base + len(blobs))
            blobs += packed
    raw += b"\0\0\0\0"
    magic = b"II*\0" if order == "<" else b"MM\0*"
    return magic + struct.pack(order + "I", ifd_offset) + bytes(body) + bytes(raw) + bytes(blobs)


def packbits(data):
    out = bytearray()
    for i in range(0, len(data), 3):
        chunk = data[i:i + 3]
        out += bytes([len(chunk) - 1]) + chunk
    return bytes(out)


def lzw(data):
    """Minimal TIFF LZW encoder (clear, literal codes, end), enough to exercise the reader."""
    codes = [256] + list(data) + [257]
    bits = bitcount = 0
    out = bytearray()
    for code in codes:
        bits = (bits << 9) | code
        bitcount += 9
        while bitcount >= 8:
            bitcount -= 8
            out.append((bits >> bitcount) & 0xFF)
    if bitcount:
        out.append((bits << (8 - bitcount)) & 0xFF)
    return bytes(out)


class TiffTests(unittest.TestCase):
    def test_every_compression_gives_the_same_pixels(self):
        for name, compression, data in (("none", 1, GRAY), ("packbits", 32773, packbits(GRAY)),
                                        ("lzw", 5, lzw(GRAY)), ("deflate", 8, zlib.compress(GRAY))):
            with self.subTest(name):
                image = tiff.decode(make_tiff(5, 3, data, compression=compression))
                self.assertEqual((image["width"], image["height"], image["pixels"]), (5, 3, GRAY))

    def test_strips_predictor_and_big_endian_sixteen_bit(self):
        rows = [GRAY[i:i + 5] for i in (0, 5, 10)]
        image = tiff.decode(make_tiff(5, 3, rows, rows_per_strip=1))
        self.assertEqual(image["pixels"], GRAY)
        diffed = bytearray()
        for row in rows:
            diffed += bytes([row[0]] + [(row[i] - row[i - 1]) % 256 for i in range(1, 5)])
        self.assertEqual(tiff.decode(make_tiff(5, 3, bytes(diffed), predictor=2))["pixels"], GRAY)
        wide = b"".join(struct.pack(">H", v * 257) for v in GRAY)
        image = tiff.decode(make_tiff(5, 3, wide, bps=16, order=">"))
        self.assertEqual((image["pixels"], image["source_format"]), (GRAY, "tiff_gray_16"))

    def test_palette_bilevel_and_white_is_zero(self):
        cmap = [i * 257 for i in range(256)] * 3          # a gray ramp
        image = tiff.decode(make_tiff(5, 3, GRAY, photometric=3, extra={320: (3, cmap)}))
        self.assertEqual(image["pixels"], GRAY)
        bits = bytes([0b10100000, 0b01000000, 0b11111000])
        self.assertEqual(tiff.decode(make_tiff(5, 3, bits, bps=1))["pixels"],
                         bytes([255, 0, 255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255, 255]))
        self.assertEqual(tiff.decode(make_tiff(5, 3, GRAY, photometric=0))["pixels"],
                         bytes(255 - v for v in GRAY))

    def test_refusals(self):
        cases = (("tiled", make_tiff(5, 3, GRAY, extra={322: (3, [16])})),
                 ("JPEG", make_tiff(5, 3, GRAY, compression=7)),
                 ("photometric", make_tiff(5, 3, GRAY * 3, spp=3, photometric=6)),
                 ("outside", make_tiff(5, 3, GRAY)[:-60]),
                 ("not a TIFF", b"II+\0" + bytes(20)))
        for reason, data in cases:
            with self.subTest(reason):
                with self.assertRaises(tiff.TiffFormatError):
                    tiff.decode(data)
        self.assertEqual(image_loader.sniff(make_tiff(5, 3, GRAY)), "tiff")


class PpmTests(unittest.TestCase):
    def test_colour_ppm_becomes_bt601_gray(self):
        rgb = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (10, 20, 30)]
        expected = bytes((r * 299 + g * 587 + b * 114 + 500) // 1000 for r, g, b in rgb)
        p6 = b"P6\n2 2\n255\n" + bytes(v for px in rgb for v in px)
        p3 = b"P3\n# plain\n2 2\n255\n" + " ".join(str(v) for px in rgb for v in px).encode()
        for data in (p6, p3):
            self.assertEqual(image_loader.decode_image(data)["pixels"], expected)


class AccuracyTests(unittest.TestCase):
    def test_soft_binning_splits_weight_between_neighbouring_bins(self):
        rows = [[float(x) for x in range(8)] for _ in range(8)]    # gradient along x: 0 degrees
        hard = gradient_histograms.cell_histograms(gradient_histograms.gradient_field(rows, 8),
                                                   (0, 0, 8, 8), (1, 1), 8, 0.0, 1.0)[0]
        soft = gradient_histograms.cell_histograms(gradient_histograms.gradient_field(rows, 8, soft=True),
                                                   (0, 0, 8, 8), (1, 1), 8, 0.0, 1.0)[0]
        self.assertEqual(sum(1 for v in hard if v > 0), 1)
        self.assertAlmostEqual(soft[0], soft[7])      # 0 degrees lies between the first and last bin
        self.assertGreater(soft[0], 0.5)

    def test_face_score_is_symmetric_and_separates(self):
        def template(seed, capture):
            image = sample_generator.generate_face_pixels(seed, offset=(capture, -capture), light=0.1 * capture)
            return face_features.extract_from_pixels(image["width"], image["height"], image["pixels"])
        ann0, ann2, ben = template("sym-ann", 0), template("sym-ann", 2), template("sym-ben", 1)
        self.assertEqual(face_features.compare(ann0, ann2), face_features.compare(ann2, ann0))
        self.assertGreater(face_features.compare(ann0, ann2), face_features.compare(ann0, ben))

    def test_breath_drift_does_not_move_the_pattern(self):
        names, readings = self._readings("drift-ann")
        steady = breath_features.extract_from_readings(names, readings)
        drifted = [[v * (1 + 0.05 * k / len(readings) * (i + 1) / len(row)) for i, v in enumerate(row)]
                   for k, row in enumerate(readings)]
        moved = breath_features.extract_from_readings(names, drifted)
        self.assertGreater(breath_features.compare(steady, moved), 0.95)

    def test_drift_only_recording_is_refused(self):
        names = [f"S{i}" for i in range(4)]
        readings = [[100.0 * (1 + 0.1 * k / 30)] * 4 for k in range(30)]
        with self.assertRaises(breath_features.BreathFeatureError):
            breath_features.extract_from_readings(names, readings)

    def test_real_exhalations_are_not_mistaken_for_drift(self):
        for person in range(25):
            for capture in range(3):
                lines = record_samples.generate_breath_trace(f"exhale-{person}", capture).strip().split("\n")
                names = lines[0].split(",")[1:]
                readings = [[float(v) for v in line.split(",")[1:]] for line in lines[1:]]
                breath_features.extract_from_readings(names, readings)

    @staticmethod
    def _readings(seed):
        lines = record_samples.generate_breath_trace(seed).strip().split("\n")
        names = lines[0].split(",")[1:]
        return names, [[float(v) for v in line.split(",")[1:]] for line in lines[1:]]


if __name__ == "__main__":
    unittest.main()
