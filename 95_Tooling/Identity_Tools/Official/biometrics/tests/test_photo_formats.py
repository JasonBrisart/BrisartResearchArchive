"""
File: biometrics/tests/test_photo_formats.py

Purpose
-------
Checks the photo readers added in 1.18.0 and 1.19.0 against reference
output: baseline JPEG (grayscale, 4:2:0 with restart markers, 4:4:4, EXIF
rotation) and progressive JPEG must match
the recorded float-IDCT reference pixels exactly; colour and palette PNG and BMP
must give BT.601 luma; damaged files must raise the codec's own error; and
image_loader must pick the codec from the content, not the extension.

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.jpeg, png, bmp, image_loader, image_tools.
Standard library: base64, hashlib, os, struct, tempfile, unittest, zlib.

Settings / parameters
---------------------
The JPEG fixtures are 24x16 images; the EXPECTED_* pixels are reference
output recorded once, with a float IDCT. Nothing outside Python runs.

Edge cases
----------
A progressive JPEG cut in half must be refused, like a baseline one.

Known limitations
-----------------
Fixtures are tiny; decoding speed on real photos is not measured here.

Examples
--------
python -m unittest biometrics.tests.test_photo_formats
"""
import base64
import hashlib
import os
import struct
import tempfile
import unittest
import zlib

from biometrics.codecs import bmp, image_loader, image_tools, jpeg, png


def _b(text):
    return base64.b64decode("".join(text.split()))


JPEG_GRAY = _b("""
/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcU
FhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/wAALCAAQABgBAREA/8QAHwAAAQUBAQEB
AQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1Fh
ByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZ
WmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXG
x8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/9oACAEBAAA/ADxWNPlEupad5S39zNPC
kTqs8pQDYAOpYsDgENkq7kDa3EMWoWsunKumX9pPYPdecfMdbZGlUSMVKtIFV8KORhQSxwdyI20u
nQfZNMNzaQGzmjfPmou8sZGCeYI1AZgGIUlASw3hWYEPh2epILWKCGWKHULtpLSzV7cOkDTFpUkM
itlNrNIgKZOGfgcGtWKO4trNLm+itoIA/kCWcCEPGfMJR4zhQS7/ACy7XcB95YjimFm1ZNPttXVy
11K0yyPeKskMgcA8RANyxIIQ8IchUDMtf//Z
""")

JPEG_C420R = _b("""
/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcU
FhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgo
KCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAAQABgDASIA
AhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQA
AAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3
ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWm
p6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEA
AwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSEx
BhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElK
U1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3
uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/90ABAAB/9oADAMBAAIRAxEA
PwA8VjT5RLqWneUt/czTwpE6rPKUA2ADqWLA4BDZKu5A2txDFqFrLpyrpl/aT2D3XnHzHW2RpVEj
FSrSBVfCjkYUEscHciM2z1JBaxQQyxQ6hdtJaWavbh0gaYtKkhkVsptZpEBTJwz8Dg1qxR3FtZpc
30VtBAH8gSzgQh4z5hKPGcKCXf5ZdruA+8sRxQB//9DUXToPsmmG5tIDZzRvnzUXeWMjBPMEagMw
DEKSgJYbwrMCHKqlm1ZNPttXVy11K0yyPeKskMgcA8RANyxIIQ8IchUDMtFAH//Z
""")

JPEG_C444 = _b("""
/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcU
FhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgo
KCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAAQABgDAREA
AhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQA
AAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3
ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWm
p6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEA
AwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSEx
BhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElK
U1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3
uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwA8VjT5
RLqWneUt/czTwpE6rPKUA2ADqWLA4BDZKu5A2twAQxahay6cq6Zf2k9g915x8x1tkaVRIxUq0gVX
wo5GFBLHB3IjAG0unQfZNMNzaQGzmjfPmou8sZGCeYI1AZgGIUlASw3hWYEOAYdnqSC1ighlih1C
7aS0s1e3DpA0xaVJDIrZTazSICmThn4HBoA1Yo7i2s0ub6K2ggD+QJZwIQ8Z8wlHjOFBLv8ALLtd
wH3liOKAGFm1ZNPttXVy11K0yyPeKskMgcA8RANyxIIQ8IchUDMtAH//2Q==
""")

JPEG_ROT6 = _b("""
/9j/4AAQSkZJRgABAQAAAQABAAD/4QAiRXhpZgAATU0AKgAAAAgAAQESAAMAAAABAAYAAAAAAAD/
2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSop
GR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgo
KCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAAQABgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEA
AAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJx
FDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNk
ZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJ
ytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQF
BgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMz
UvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3
eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna
4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwA8VjT5RLqWneUt/czTwpE6rPKUA2ADqWLA
4BDZKu5A2txDFqFrLpyrpl/aT2D3XnHzHW2RpVEjFSrSBVfCjkYUEscHciM2z1JBaxQQyxQ6hdtJ
aWavbh0gaYtKkhkVsptZpEBTJwz8Dg1qxR3FtZpc30VtBAH8gSzgQh4z5hKPGcKCXf5ZdruA+8sR
xQBOunQfZNMNzaQGzmjfPmou8sZGCeYI1AZgGIUlASw3hWYEOVVLNqyafbaurlrqVplke8VZIZA4
B4iAbliQQh4Q5CoGZaKAP//Z
""")

JPEG_PROG = _b("""
/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0a
HBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIy
MjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wgARCAAQABgDASIA
AhEBAxEB/8QAFwABAQEBAAAAAAAAAAAAAAAAAAIDBP/EABQBAQAAAAAAAAAAAAAAAAAAAAD/2gAM
AwEAAhADEAAAAUOgpmP/xAAaEAADAQADAAAAAAAAAAAAAAABAhIAAyIz/9oACAEBAAEFAueDrUpA
lX6gEL6b/8QAFBEBAAAAAAAAAAAAAAAAAAAAEP/aAAgBAwEBPwE//8QAFBEBAAAAAAAAAAAAAAAA
AAAAEP/aAAgBAgEBPwE//8QAIhAAAQMDAwUAAAAAAAAAAAAAAQACERIhMQMiUTJCcZHw/9oACAEB
AAY/AjqMiokiMlbHtLap4umS0UnlAAgPdtbbE3VTgAMSbfeUxup3GerHpf/EAB4QAQACAQUBAQAA
AAAAAAAAAAERITEAQVFhcYGR/9oACAEBAAE/IdkGEEGPv7u7Oi5DkQtqhaa8z0JjaOBMyxMGeK7z
kZICLMsDI1CpXeg8qckXSetQW5nVmRYFup+s8bcWa//aAAwDAQACAAMAAAAQQ8//xAAUEQEAAAAA
AAAAAAAAAAAAAAAQ/9oACAEDAQE/ED//xAAUEQEAAAAAAAAAAAAAAAAAAAAQ/9oACAECAQE/ED//
xAAYEAEBAQEBAAAAAAAAAAAAAAABESEAMf/aAAgBAQABPxAhAnoQgPVIwSoweBAuxJg1QwGmFU3h
RKvaiKZCBiQqQNHBglYtejJE1jkx4MHmAX22BfEB4M5QCgGJw4D0iLFZXH//2Q==
""")

EXPECTED_GRAY = _b("""
xaFRHWIAwz5rNYS7/H5VjHI1g0WohCZPiId0lVTCm3DCa0WNmntaj3vpq755NdGA18xdm015UmZI
rZCxg3mjlDsH/pGTj+V//3CqpsRQUTCQGo9BsWISpv9zoItF103WwKKguYFnjljWsLZqsTLGUlmS
0np2XM9xgkiV9bNme0V3s5eEQp1YRXGFnKF5rH7o0i7MvFWqVTFIN5Nq8EL/zWSD++dkhK1jW4db
i2AxV7EzDC2QdytJM4ycyYvEmE+/azvgUJk1mr2KMbdTwImBbcmjuqKnJHuSqC/DiYfxyUN51/8q
JZb+hfJMi+1znAAmnz2pmhfzmmuOK2Xw3GSImiiNg0W8nHDAj0Zpjl5siQNae4plrWQ12LRqpc+n
uaGGaIhunPe8piqOnh9RwGPTQz3EOYNAXrSGLHA+2IEReNt/baaQgke9mj4iupZOT5Xydo9nXmgm
TLx8K7Swyclmv4eF54+B1WOoSWlzToUmS7Kj1Z3MrnVCRI5ojKY+U4G7
""")

EXPECTED_C420R = _b("""
xaFRHWIAwz5rNYS7/H5VjHI1g0WohCZPiId0lVTCm3DCa0WNmntaj3vpq755NdGA18xdm015UmZI
rZCxg3mjlDsH/pGTj+V//3CqpsRQUTCQGo9BsWISpv9zoItF103WwKKguYFnjljWsLZqsTLGUlmS
0np2XM9xgkiV9bNme0V3s5eEQp1YRXGFnKF5rH7o0i7MvFWqVTFIN5Nq8EL/zWSD++dkhK1jW4db
i2AxV7EzDC2QdytJM4ycyYvEmE+/azvgUJk1mr2KMbdTwImBbcmjuqKnJHuSqC/DiYfxyUN51/8q
JZb+hfJMi+1znAAmnz2pmhfzmmuOK2Xw3GSImiiNg0W8nHDAj0Zpjl5siQNae4plrWQ12LRqpc+n
uaGGaIhunPe8piqOnh9RwGPTQz3EOYNAXrSGLHA+2IEReNt/baaQgke9mj4iupZOT5Xydo9nXmgm
TLx8K7Swyclmv4eF54+B1WOoSWlzToUmS7Kj1Z3MrnVCRI5ojKY+U4G7
""")

EXPECTED_C444 = _b("""
xaFRHWIAwz5rNYS7/H5VjHI1g0WohCZPiId0lVTCm3DCa0WNmntaj3vpq755NdGA18xdm015UmZI
rZCxg3mjlDsH/pGTj+V//3CqpsRQUTCQGo9BsWISpv9zoItF103WwKKguYFnjljWsLZqsTLGUlmS
0np2XM9xgkiV9bNme0V3s5eEQp1YRXGFnKF5rH7o0i7MvFWqVTFIN5Nq8EL/zWSD++dkhK1jW4db
i2AxV7EzDC2QdytJM4ycyYvEmE+/azvgUJk1mr2KMbdTwImBbcmjuqKnJHuSqC/DiYfxyUN51/8q
JZb+hfJMi+1znAAmnz2pmhfzmmuOK2Xw3GSImiiNg0W8nHDAj0Zpjl5siQNae4plrWQ12LRqpc+n
uaGGaIhunPe8piqOnh9RwGPTQz3EOYNAXrSGLHA+2IEReNt/baaQgke9mj4iupZOT5Xydo9nXmgm
TLx8K7Swyclmv4eF54+B1WOoSWlzToUmS7Kj1Z3MrnVCRI5ojKY+U4G7
""")


def _png(width, height, color_type, depth, rows, palette=None):
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))
    raw = b"".join(b"\x00" + row for row in rows)
    data = png.PNG_SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, color_type, 0, 0, 0))
    if palette:
        data += chunk(b"PLTE", palette)
    return data + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def _luma(r, g, b):
    return (r * 299 + g * 587 + b * 114 + 500) // 1000


class JpegTests(unittest.TestCase):
    def test_matches_reference_pixels(self):
        for data, expected in ((JPEG_GRAY, EXPECTED_GRAY), (JPEG_C420R, EXPECTED_C420R),
                               (JPEG_C444, EXPECTED_C444)):
            image = jpeg.decode(data)
            self.assertEqual((image["width"], image["height"]), (24, 16))
            self.assertEqual(image["pixels"], expected)

    def test_exif_rotation_is_applied(self):
        image = jpeg.decode(JPEG_ROT6)
        self.assertEqual((image["width"], image["height"], image["orientation"]), (16, 24, 6))
        upright = image["pixels"]
        # rotating the result back 90 degrees counter-clockwise gives the stored image
        back = bytes(upright[c * 16 + (15 - r)] for r in range(16) for c in range(24))
        self.assertEqual(back, EXPECTED_C420R)

    def test_reduced_size_decode(self):
        image = jpeg.decode(JPEG_C444, max_pixels=50)
        self.assertEqual((image["scale"], image["width"], image["height"]), (4, 6, 4))
        full = EXPECTED_C444
        mean_full = sum(full) / len(full)
        mean_small = sum(image["pixels"]) / len(image["pixels"])
        self.assertLess(abs(mean_full - mean_small), 4)

    def test_progressive_matches_reference_pixels(self):
        # Since 1.19.0. The digest is of the recorded float-IDCT reference
        # pixels for this file.
        image = jpeg.decode(JPEG_PROG)
        self.assertEqual((image["width"], image["height"]), (24, 16))
        self.assertTrue(image["source_format"].startswith("jpeg_progressive_"))
        self.assertEqual(hashlib.sha256(image["pixels"]).hexdigest(),
                         "13244f5dfc4a80e0c73e3705581044d1d09b3dcfcf17d5249351774120c04897")

    def test_refusals(self):
        for bad in (JPEG_C420R[:len(JPEG_C420R) // 2], JPEG_PROG[:len(JPEG_PROG) // 2],
                    b"\xff\xd8\xff\xd9", b"nope"):
            with self.assertRaises(jpeg.JpegFormatError):
                jpeg.decode(bad)


class PngAndBmpTests(unittest.TestCase):
    def test_rgb_rgba_palette_and_low_bit_png(self):
        rgb = _png(2, 1, 2, 8, [bytes([255, 0, 0, 0, 0, 255])])
        self.assertEqual(png.decode(rgb)["pixels"], bytes([_luma(255, 0, 0), _luma(0, 0, 255)]))
        rgba = _png(2, 1, 6, 8, [bytes([10, 200, 30, 255, 10, 200, 30, 0])])
        self.assertEqual(png.decode(rgba)["pixels"], bytes([_luma(10, 200, 30), 255]))   # transparent -> white
        pal = _png(2, 1, 3, 8, [bytes([1, 0])], palette=bytes([0, 0, 0, 0, 255, 0]))
        self.assertEqual(png.decode(pal)["pixels"], bytes([_luma(0, 255, 0), 0]))
        one_bit = _png(3, 1, 0, 1, [bytes([0b10100000])])
        self.assertEqual(png.decode(one_bit)["pixels"], bytes([255, 0, 255]))
        sixteen = _png(1, 1, 0, 16, [bytes([0xAB, 0xCD])])
        self.assertEqual(png.decode(sixteen)["pixels"], bytes([0xAB]))

    def test_png_refusals(self):
        with self.assertRaises(png.PngFormatError):
            png.decode(_png(2, 1, 3, 8, [bytes([0, 1])], palette=bytes([0, 0, 0])))
        with self.assertRaises(png.PngFormatError):
            png.decode(_png(1, 1, 2, 4, [bytes([0])]))

    def test_bmp_24_bit_bottom_up_and_8_bit(self):
        row = bytes([0, 0, 255, 255, 0, 0]) + b"\x00\x00"      # red, blue + padding
        pixel_data = row + bytes([0, 255, 0, 255, 255, 255]) + b"\x00\x00"
        header = struct.pack("<IiiHHIIiiII", 40, 2, 2, 1, 24, 0, len(pixel_data), 0, 0, 0, 0)
        data = b"BM" + struct.pack("<IHHI", 54 + len(pixel_data), 0, 0, 54) + header + pixel_data
        image = bmp.decode(data)
        # first stored row is the bottom row
        self.assertEqual(image["pixels"], bytes([_luma(0, 255, 0), 255, _luma(255, 0, 0), _luma(0, 0, 255)]))
        with self.assertRaises(bmp.BmpFormatError):
            bmp.decode(data[:-3])
        with self.assertRaises(bmp.BmpFormatError):
            bmp.decode(data[:30] + struct.pack("<I", 1) + data[34:])     # RLE8 on a 24-bit image
        with self.assertRaises(bmp.BmpFormatError):
            bmp.decode(data[:30] + struct.pack("<I", 4) + data[34:])     # JPEG inside BMP


class LoaderTests(unittest.TestCase):
    def test_content_decides_the_codec(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "camera_said_png.png")
            with open(path, "wb") as handle:
                handle.write(JPEG_GRAY)
            image = image_loader.load_image(path)
            self.assertEqual(image["pixels"], EXPECTED_GRAY)
            self.assertTrue(image["source_format"].startswith("jpeg"))
            other = os.path.join(tmp, "x.jpg")
            with open(other, "wb") as handle:
                handle.write(b"GIF89a....")
            with self.assertRaises(image_loader.UnsupportedImageFormatError):
                image_loader.load_image(other)

    def test_crop_and_shrink(self):
        pixels = bytes(range(16))
        self.assertEqual(image_tools.crop(4, 4, pixels, 1, 1, 2, 2), (2, 2, bytes([5, 6, 9, 10])))
        with self.assertRaises(image_tools.ImageToolsError):
            image_tools.crop(4, 4, pixels, 3, 3, 2, 2)
        self.assertEqual(image_tools.shrink_area(4, 4, pixels, 2), (2, 2, bytes([3, 5, 11, 13])))
        self.assertEqual(image_tools.shrink_area(4, 4, pixels, 8), (4, 4, pixels))


if __name__ == "__main__":
    unittest.main()
