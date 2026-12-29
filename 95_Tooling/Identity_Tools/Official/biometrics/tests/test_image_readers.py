"""
File: biometrics/tests/test_image_readers.py

Purpose
-------
Checks the image readers on the layouts scanners, cameras and editing
programs write that earlier releases refused or read loosely: interlaced
PNG, PNG transparency and 16-bit rounding, RLE8/RLE4 BMP, and tiled,
separate-plane, CMYK, alpha and rotated TIFF. Every file is built byte by
byte in the test, so the expected pixels are known exactly.

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.png, bmp, tiff, image_tools, image_loader;
biometrics.tests.test_reader_accuracy_121 (make_tiff).
Standard library: struct, zlib, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Small images (up to 37 x 21) so every pixel can be checked.

Edge cases
----------
Adam7 on sizes smaller than one 8 x 8 block; RLE delta moves and an early
end of bitmap; edge tiles cropped to the image; every orientation value.

Known limitations
-----------------
- The files are made by this test, not by scanners or cameras.

Examples
--------
::

    python -m unittest biometrics.tests.test_image_readers -v
"""

import struct
import unittest
import zlib

from biometrics.codecs import bmp, image_loader, image_tools, png, tiff
from biometrics.tests.test_reader_accuracy_121 import make_tiff

ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))


def luma(r, g, b):
    return (r * 299 + g * 587 + b * 114 + 500) // 1000


def chunk(kind, payload):
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))


def png_file(width, height, colour_type, depth, rows_by_pass, extra=b"", interlace=0):
    ihdr = struct.pack(">IIBBBBB", width, height, depth, colour_type, 0, 0, interlace)
    raw = b"".join(b"\0" + row for rows in rows_by_pass for row in rows)
    return png.PNG_SIGNATURE + chunk(b"IHDR", ihdr) + extra + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def picture(width, height):
    return bytes((x * 23 + y * 41 + x * y) % 256 for y in range(height) for x in range(width))


class PngTests(unittest.TestCase):
    def test_interlaced_gray_matches_the_source(self):
        for width, height in ((1, 1), (3, 2), (8, 8), (13, 9), (37, 21)):
            pixels = picture(width, height)
            passes = []
            for x0, y0, dx, dy in ADAM7:
                rows = [bytes(pixels[y * width + x] for x in range(x0, width, dx)) for y in range(y0, height, dy)]
                passes.append([r for r in rows if r])
            with self.subTest(size=(width, height)):
                image = png.decode(png_file(width, height, 0, 8, passes, interlace=1))
                self.assertEqual((image["pixels"], image["source_format"]), (pixels, "gray8_interlaced"))
                plain = png.decode(png_file(width, height, 0, 8, [[pixels[y * width:(y + 1) * width]
                                                                   for y in range(height)]]))
                self.assertEqual(plain["pixels"], pixels)

    def test_transparency_is_shown_over_white(self):
        rgba = bytes([255, 0, 0, 255, 255, 0, 0, 0, 0, 0, 0, 128])
        image = png.decode(png_file(3, 1, 6, 8, [[rgba]]))
        self.assertEqual(image["pixels"], bytes([luma(255, 0, 0), 255, (0 * 128 + 255 * 127 + 127) // 255]))
        palette = chunk(b"PLTE", bytes([0, 0, 0, 100, 100, 100])) + chunk(b"tRNS", bytes([0]))
        image = png.decode(png_file(2, 1, 3, 8, [[bytes([0, 1])]], extra=palette))
        self.assertEqual(image["pixels"], bytes([255, 100]))
        key = chunk(b"tRNS", struct.pack(">H", 7))
        self.assertEqual(png.decode(png_file(2, 1, 0, 8, [[bytes([7, 8])]], extra=key))["pixels"], bytes([255, 8]))

    def test_sixteen_bit_rounds(self):
        image = png.decode(png_file(3, 1, 0, 16, [[struct.pack(">3H", 0x00FF, 0x0080, 0xFFFF)]]))
        self.assertEqual(image["pixels"], bytes([1, 0, 255]))     # 0x00FF rounds up; the high byte alone gives 0


def bmp_file(width, height, bits, compression, palette, pixel_data):
    header = struct.pack("<IiiHHIIiiII", 40, width, height, 1, bits, compression, len(pixel_data), 0, 0,
                         len(palette), 0)
    table = b"".join(bytes([v, v, v, 0]) for v in palette)
    offset = 14 + 40 + len(table)
    return b"BM" + struct.pack("<IHHI", offset + len(pixel_data), 0, 0, offset) + header + table + pixel_data


class BmpTests(unittest.TestCase):
    PALETTE = [0, 40, 80, 120, 160, 200, 240, 255]

    def test_rle8_runs_absolute_delta_and_end(self):
        # bottom row: run of 3 x index 1, absolute 2,3,4 ; then delta to (1, 2) and index 5 ; end
        data = bytes([3, 1, 0, 3, 2, 3, 4, 0, 0, 0, 0, 2, 1, 1, 1, 5, 0, 1])
        image = bmp.decode(bmp_file(6, 3, 8, 1, self.PALETTE, data))
        p = self.PALETTE
        bottom = [p[1], p[1], p[1], p[2], p[3], p[4]]
        top = [p[0], p[5], p[0], p[0], p[0], p[0]]
        self.assertEqual(image["pixels"], bytes(top + [p[0]] * 6 + bottom))
        self.assertEqual(image["source_format"], "bmp8_rle")

    def test_rle4_alternates_nibbles(self):
        data = bytes([5, 0x12, 0, 0, 0, 3, 0x34, 0x50, 0, 1])
        image = bmp.decode(bmp_file(5, 2, 4, 2, self.PALETTE, data))
        p = self.PALETTE
        self.assertEqual(image["pixels"], bytes([p[3], p[4], p[5], p[0], p[0], p[1], p[2], p[1], p[2], p[1]]))

    def test_rle_refusals(self):
        for data in (bytes([0, 5, 1, 2]), bytes([0, 2, 1])):
            with self.subTest(data=data), self.assertRaises(bmp.BmpFormatError):
                bmp.decode(bmp_file(6, 3, 8, 1, self.PALETTE, data))
        with self.assertRaises(bmp.BmpFormatError):
            bmp.decode(bmp_file(6, 3, 8, 1, self.PALETTE, bytes([3, 9, 0, 1])))     # index past the palette


def tiled(width, height, tile, plane_count, sample_bytes, extra):
    """Split each plane into tile x tile blocks (edge tiles padded) and build the TIFF."""
    blocks = []
    for plane in sample_bytes:
        per = len(plane) // (width * height)
        for ty in range(0, height, tile):
            for tx in range(0, width, tile):
                block = bytearray()
                for y in range(ty, ty + tile):
                    for x in range(tx, tx + tile):
                        block += plane[(y * width + x) * per:(y * width + x + 1) * per] if x < width and y < height \
                            else bytes(per)
                blocks.append(bytes(block))
    offsets, position = [], 8
    for block in blocks:
        offsets.append(position)
        position += len(block)
    extra = dict(extra)
    extra.update({322: (3, [tile]), 323: (3, [tile]), 324: (4, offsets), 325: (4, [len(b) for b in blocks])})
    return blocks, extra


class TiffTests(unittest.TestCase):
    def test_tiles_with_cropped_edges(self):
        width, height = 37, 21
        pixels = picture(width, height)
        blocks, extra = tiled(width, height, 16, 1, [pixels], {})
        image = tiff.decode(make_tiff(width, height, blocks, extra=extra))
        self.assertEqual(image["pixels"], pixels)

    def test_separate_planes_and_tiled_planes(self):
        width, height = 18, 17
        planes = [picture(width, height), bytes(255 - v for v in picture(width, height)), bytes(width * height)]
        want = bytes(luma(r, g, b) for r, g, b in zip(*planes))
        image = tiff.decode(make_tiff(width, height, list(planes), spp=3, photometric=2, extra={284: (3, [2])}))
        self.assertEqual(image["pixels"], want)
        blocks, extra = tiled(width, height, 16, 3, planes, {284: (3, [2])})
        image = tiff.decode(make_tiff(width, height, blocks, spp=3, photometric=2, extra=extra))
        self.assertEqual(image["pixels"], want)

    def test_cmyk_and_alpha(self):
        cmyk = bytes([0, 0, 0, 0, 255, 0, 0, 0, 0, 0, 0, 255, 0, 128, 128, 0])
        image = tiff.decode(make_tiff(4, 1, cmyk, spp=4, photometric=5))
        self.assertEqual(image["pixels"], bytes([255, luma(0, 255, 255), 0, luma(255, 127, 127)]))
        rgba = bytes([255, 0, 0, 255, 0, 0, 0, 0])
        image = tiff.decode(make_tiff(2, 1, rgba, spp=4, photometric=2, extra={338: (3, [2])}))
        self.assertEqual(image["pixels"], bytes([luma(255, 0, 0), 255]))
        premultiplied = bytes([0, 0, 0, 0, 100, 100, 100, 128])
        image = tiff.decode(make_tiff(2, 1, premultiplied, spp=4, photometric=2, extra={338: (3, [1])}))
        self.assertEqual(image["pixels"], bytes([255, 100 + 127]))

    def test_every_orientation_matches_image_tools(self):
        width, height = 5, 3
        pixels = picture(width, height)
        for orientation in range(1, 9):
            with self.subTest(orientation=orientation):
                image = tiff.decode(make_tiff(width, height, pixels, extra={274: (3, [orientation])}))
                self.assertEqual((image["width"], image["height"], image["pixels"]),
                                 image_tools.orient(width, height, pixels, orientation))
        upright = tiff.decode(make_tiff(width, height, pixels, extra={274: (3, [6])}))
        self.assertEqual((upright["width"], upright["height"]), (3, 5))
        self.assertEqual(upright["pixels"][:3], bytes([pixels[10], pixels[5], pixels[0]]))

    def test_loader_routes_tiles(self):
        blocks, extra = tiled(20, 20, 16, 1, [picture(20, 20)], {})
        image = image_loader.decode_image(make_tiff(20, 20, blocks, extra=extra))
        self.assertEqual(image["pixels"], picture(20, 20))

    def test_bad_tiles_are_refused(self):
        for extra in ({322: (3, [10]), 323: (3, [16]), 324: (4, [8]), 325: (4, [1])},
                      {322: (3, [16]), 323: (3, [16]), 324: (4, [8]), 325: (4, [256])}):
            with self.subTest(extra=extra), self.assertRaises(tiff.TiffFormatError):
                tiff.decode(make_tiff(20, 20, [bytes(256)], extra=extra))


if __name__ == "__main__":
    unittest.main()
