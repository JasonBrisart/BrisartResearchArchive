"""
File: biometrics/tests/test_avi_mjpeg.py

Purpose
-------
Tests for biometrics/codecs/avi_mjpeg.py and the ``import-video`` command
built on it: Motion-JPEG AVI files written here byte by byte must give
the recorded reference pixels for every frame; frames without Huffman tables, empty
(repeated) frames and frames inside ``rec `` lists must be handled; other
codecs and damaged files must be refused; and ``import-video`` must turn an
AVI or a folder of numbered images into a BRVID002 clip at the requested rate.

Contains 7 test case(s) across 2 TestCase class(es).

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.avi_mjpeg, biometrics.codecs.video,
biometrics.codecs.png, biometrics.app, biometrics.tests.test_photo_formats
(a JPEG fixture and its recorded reference pixels).
Standard library: argparse, struct, tempfile, unittest, pathlib.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Clips are 24x16, 25 frames per second unless a test says otherwise.

Edge cases
----------
AviTests:
- Reads size, rate, count and codec; decodes every frame exactly.
- A frame without DHT gets the standard tables; an empty chunk repeats the
  frame before it; a leading empty chunk is refused.
- H.264 is refused by name; a non-AVI and a cut-short file are refused.
ImportVideoTests:
- An AVI sampled at a lower rate, and a folder of images in numeric order.

Known limitations
-----------------
- The files are made by this test, not by a camera.

Examples
--------
::

    python -m unittest biometrics.tests.test_avi_mjpeg -v
"""

import argparse
import struct
import tempfile
import unittest
from pathlib import Path

from biometrics import app
from biometrics.codecs import avi_mjpeg, png, video
from biometrics.tests.test_photo_formats import EXPECTED_GRAY, JPEG_GRAY


def _chunk(fourcc: bytes, data: bytes) -> bytes:
    return fourcc + struct.pack("<I", len(data)) + data + (b"\0" if len(data) & 1 else b"")


def _list(kind: bytes, body: bytes) -> bytes:
    return _chunk(b"LIST", kind + body)


def make_avi(frames, rate=25, codec=b"MJPG", rec=False) -> bytes:
    avih = struct.pack("<10I", 1_000_000 // rate, 0, 0, 0x10, len(frames), 0, 1, 0, 24, 16) + bytes(16)
    strh = b"vids" + codec + struct.pack("<IHHIIIIIIII", 0, 0, 0, 0, 1, rate, 0, len(frames), 0, 0, 0) + bytes(8)
    strf = struct.pack("<IiiHH", 40, 24, 16, 1, 24) + codec + bytes(20)
    hdrl = _list(b"hdrl", _chunk(b"avih", avih) + _list(b"strl", _chunk(b"strh", strh) + _chunk(b"strf", strf)))
    body = b"".join(_chunk(b"00dc", f) for f in frames)
    movi = _list(b"movi", _list(b"rec ", body) if rec else body)
    riff = b"AVI " + hdrl + _list(b"INFO", b"") + movi
    return b"RIFF" + struct.pack("<I", len(riff)) + riff


def _strip_dht(data: bytes) -> bytes:
    out, pos = bytearray(data[:2]), 2
    while data[pos + 1] != 0xDA:
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if data[pos + 1] != 0xC4:
            out += data[pos:pos + 2 + length]
        pos += 2 + length
    return bytes(out + data[pos:])


class AviTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, data):
        path = self.dir / name
        path.write_bytes(data)
        return path

    def test_info_and_exact_frames(self):
        path = self.write("a.avi", make_avi([JPEG_GRAY] * 3))
        self.assertEqual(avi_mjpeg.read_info(path),
                         {"width": 24, "height": 16, "frame_rate": 25.0, "frame_count": 3, "codec": "MJPG"})
        frames = avi_mjpeg.read_frames(path)
        self.assertEqual([f["pixels"] for f in frames], [EXPECTED_GRAY] * 3)

    def test_missing_tables_empty_frames_and_rec_lists(self):
        stripped = _strip_dht(JPEG_GRAY)
        self.assertNotIn(b"\xff\xc4", stripped)
        path = self.write("b.avi", make_avi([stripped, b"", JPEG_GRAY], rec=True))
        self.assertEqual([f["pixels"] for f in avi_mjpeg.read_frames(path, [1, 2])], [EXPECTED_GRAY] * 2)
        path = self.write("c.avi", make_avi([b"", JPEG_GRAY]))
        with self.assertRaisesRegex(avi_mjpeg.AviFormatError, "starts with an empty frame"):
            avi_mjpeg.read_frames(path, [0])
        with self.assertRaises(avi_mjpeg.AviFormatError):
            avi_mjpeg.read_frames(path, [5])

    def test_other_codecs_and_damaged_files_are_refused(self):
        with self.assertRaisesRegex(avi_mjpeg.AviFormatError, "H264"):
            avi_mjpeg.read_info(self.write("h.avi", make_avi([JPEG_GRAY], codec=b"H264")))
        with self.assertRaisesRegex(avi_mjpeg.AviFormatError, "not an AVI"):
            avi_mjpeg.read_info(self.write("x.avi", b"RIFF\0\0\0\0WAVEfmt "))
        whole = make_avi([JPEG_GRAY] * 2)
        with self.assertRaises(avi_mjpeg.AviFormatError):
            avi_mjpeg.read_info(self.write("cut.avi", whole[:200]))
        broken = make_avi([JPEG_GRAY[:40]])
        with self.assertRaisesRegex(avi_mjpeg.AviFormatError, "frame 0"):
            avi_mjpeg.read_frames(self.write("bad.avi", broken))

    def test_a_frame_without_tables_is_left_alone_when_it_has_them(self):
        self.assertEqual(avi_mjpeg.with_standard_tables(JPEG_GRAY), JPEG_GRAY)
        self.assertEqual(avi_mjpeg.with_standard_tables(b"not a jpeg"), b"not a jpeg")


class ImportVideoTests(unittest.TestCase):
    def _run(self, source, output, seconds=10.0, fps=10.0):
        args = argparse.Namespace(input=str(source), output=str(output), seconds=seconds, fps=fps,
                                  max_side=640, spectrum="near_infrared")
        self.assertEqual(app.command_import_video(args), 0)
        return video.read_video(output)

    def test_avi_is_sampled_at_the_requested_rate(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "walk.avi"
            source.write_bytes(make_avi([JPEG_GRAY] * 10, rate=20))
            clip = self._run(source, Path(tmp) / "walk.brvid", seconds=1, fps=5)
        self.assertEqual((clip["width"], clip["height"], clip["frame_rate"], clip["spectrum"]),
                         (24, 16, 5, "near_infrared"))
        self.assertEqual(clip["frames"], [EXPECTED_GRAY] * 3)   # frames 0, 4 and 8 of 10

    def test_folder_of_images_in_numeric_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "frames"
            folder.mkdir()
            for number in (1, 2, 10):
                (folder / f"f{number}.png").write_bytes(png.encode(4, 4, bytes([number]) * 16))
            (folder / "notes.txt").write_text("ignored")
            clip = self._run(folder, Path(tmp) / "f.brvid")
        self.assertEqual(clip["frames"], [bytes([1]) * 16, bytes([2]) * 16, bytes([10]) * 16])

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "one"
            folder.mkdir()
            (folder / "only.png").write_bytes(png.encode(4, 4, bytes(16)))
            for source in (folder, Path(tmp) / "missing.avi"):
                with self.subTest(source=source.name):
                    with self.assertRaises(app.AppError):
                        self._run(source, Path(tmp) / "x.brvid")
            mixed = Path(tmp) / "mixed"
            mixed.mkdir()
            (mixed / "1.png").write_bytes(png.encode(4, 4, bytes(16)))
            (mixed / "2.png").write_bytes(png.encode(8, 4, bytes(32)))
            with self.assertRaisesRegex(app.AppError, "same size"):
                self._run(mixed, Path(tmp) / "m.brvid")


if __name__ == "__main__":
    unittest.main()
