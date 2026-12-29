"""
File: hardware/tests/test_scanners.py

Purpose
-------
Tests for hardware/barcode/barcode_scanner.py and
hardware/infrared/infrared_scanner.py with fake sources, and
hardware/barcode/serial_port.py with in-memory bytes and (on Linux) a real
pseudo-terminal standing in for a serial scanner: GS1 check digits,
AIM identifiers, refusal of control characters, oversized and damaged
scans; infrared frame checks (size, blank, saturated, illuminator), 16-bit
frames, and clips written as BRVID002 near-infrared files that read back.

Contains 11 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.barcode.barcode_scanner, hardware.barcode.serial_port,
  hardware.infrared.infrared_scanner,
  hardware.base.infrared_binding, hardware.exceptions
- biometrics.codecs.video
Standard library: io, os, random, sys, tempfile, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Fake line sources (io.StringIO) and a fake InfraredBinding.

Edge cases
----------
- A wrong EAN-13 check digit is refused unless reject_bad_check is off.

Known limitations
-----------------
- No physical scanner or camera is exercised.

Examples
--------
::

    python -m unittest hardware.tests.test_scanners -v
"""

import io
import os
import random
import sys
import tempfile
import unittest

from biometrics.codecs import video
from hardware.barcode import barcode_scanner as bs
from hardware.barcode import serial_port
from hardware.base.infrared_binding import InfraredBinding, InfraredBindingError
from hardware.exceptions import DeviceConnectionError
from hardware.infrared import infrared_scanner as ir


class BarcodeTests(unittest.TestCase):
    def _scan(self, text, **kw):
        scanner = bs.BarcodeScanner(io.StringIO(text), **kw)
        scanner.connect()
        return scanner.read_code()

    def test_gs1_check_digits(self):
        self.assertEqual(bs.gs1_check_digit("400638133393"), 1)    # EAN-13 4006381333931
        self.assertEqual(bs.gs1_check_digit("03600029145"), 2)     # UPC-A 036000291452
        self.assertTrue(self._scan("]E04006381333931\n")["gtin_valid"])
        self.assertEqual(self._scan("036000291452\r\n")["symbology"], "EAN/UPC")

    def test_identifiers_and_plain_text(self):
        qr = self._scan("]Q1https://example.org/x\n")
        self.assertEqual((qr["symbology"], qr["data"], qr["gtin_valid"]), ("QR Code", "https://example.org/x", None))
        gs1 = self._scan("]C1010953012345678910ABC\x1d21XYZ\n")
        self.assertEqual(gs1["symbology"], "Code 128")
        with self.assertRaises(bs.ScanError):
            self._scan("plain\n", require_identifier=True)

    def test_bad_scans_are_refused(self):
        for text in ("", "\n", "4006381333932\n", "abc\x07def\n", "]X0data\n", "]E0\n",
                     "9" * (bs.MAX_SCAN_LENGTH + 5)):
            with self.subTest(text=text[:20]), self.assertRaises(bs.ScanError):
                self._scan(text)
        self.assertFalse(self._scan("4006381333932\n", reject_bad_check=False)["gtin_valid"])

    def test_needs_connect_and_a_source(self):
        with self.assertRaises(TypeError):
            bs.BarcodeScanner(object())
        with self.assertRaises(DeviceConnectionError):
            bs.BarcodeScanner(io.StringIO("x\n")).read_code()


class SerialSourceTests(unittest.TestCase):
    def test_lines_end_at_cr_or_lf_and_blank_lines_are_skipped(self):
        source = serial_port.SerialLineSource(io.BytesIO(b"\r\n]E05901234123457\r\nABC\n"))
        scanner = bs.BarcodeScanner(source)
        scanner.connect()
        self.assertEqual(scanner.read_code()["data"], "5901234123457")
        self.assertEqual(scanner.read_code()["data"], "ABC")
        with self.assertRaises(bs.ScanError):
            scanner.read_code()

    def test_port_names_are_checked(self):
        for bad in ("../../etc/passwd", "/tmp/x", "COM3; del", "-x"):
            with self.subTest(bad), self.assertRaises(serial_port.SerialPortError):
                serial_port.open_line_source(bad)
        with self.assertRaises(serial_port.SerialPortError):
            serial_port.open_line_source("/dev/ttyACM0", baud=12345)

    @unittest.skipUnless(hasattr(os, "openpty") and sys.platform.startswith("linux"), "needs a Linux pty")
    def test_reads_from_a_real_terminal_device(self):
        master, slave = os.openpty()
        try:
            source = serial_port.open_line_source(os.ttyname(slave), baud=9600)
            os.write(master, b"]Q1https://example.org/badge/42\r")
            scanner = bs.BarcodeScanner(source)
            scanner.connect()
            result = scanner.read_code()
            source.close()
        finally:
            os.close(master)
            try:
                os.close(slave)
            except OSError:
                pass
        self.assertEqual((result["symbology"], result["data"]), ("QR Code", "https://example.org/badge/42"))


class FakeBinding(InfraredBinding):
    def __init__(self, frames):
        self.frames = list(frames)

    def open(self):
        pass

    def close(self):
        pass

    def read_frame(self):
        if not self.frames:
            raise InfraredBindingError("no frame")
        return self.frames.pop(0)


def _frame(w=16, h=16, depth=8, lit=True, fill=None, seed=0):
    rng = random.Random(seed)
    if fill is not None:
        samples = bytes([fill]) * (w * h * depth // 8)
    else:
        samples = bytes(rng.randrange(20, 230) for _ in range(w * h * depth // 8))
    return {"width": w, "height": h, "bit_depth": depth, "samples": samples, "illuminator_on": lit}


class InfraredTests(unittest.TestCase):
    def _scanner(self, frames, **kw):
        scanner = ir.InfraredScanner(FakeBinding(frames), **kw)
        scanner.connect()
        return scanner

    def test_capture_and_checks(self):
        image = self._scanner([_frame()]).capture_image()
        self.assertEqual((image["width"], image["spectrum"]), (16, "near_infrared"))
        for bad in (_frame(fill=100), _frame(fill=255), dict(_frame(), samples=b"x"),
                    dict(_frame(), bit_depth=12)):
            with self.subTest(), self.assertRaises(ir.InfraredCaptureError):
                self._scanner([bad]).capture_image()
        with self.assertRaises(ir.InfraredCaptureError):
            self._scanner([_frame(lit=False)], require_illuminator=True).capture_image()
        with self.assertRaises(ir.InfraredCaptureError):
            self._scanner([]).capture_image()

    def test_sixteen_bit_clip_round_trips_as_brvid002(self):
        frames = [_frame(depth=16, seed=i) for i in range(3)]
        scanner = self._scanner(frames, spectrum="thermal_infrared")
        clip = scanner.capture_clip(3, frame_rate=(30000, 1001))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.brvid")
            scanner.save_clip(path, clip)
            back = video.read_video(path)
        self.assertEqual((back["version"], back["spectrum"], back["bit_depth"]), (2, "thermal_infrared", 16))
        self.assertEqual(back["frames16"], [f["samples"] for f in frames])

    def test_needs_a_binding_and_connect(self):
        with self.assertRaises(TypeError):
            ir.InfraredScanner(object())
        with self.assertRaises(DeviceConnectionError):
            ir.InfraredScanner(FakeBinding([_frame()])).capture_image()

    def test_image_saves_as_pgm(self):
        scanner = self._scanner([_frame()])
        image = scanner.capture_image()
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "v.pgm")
            scanner.save_image(path, image)
            from biometrics.codecs import image_loader
            self.assertEqual(image_loader.load_image(path)["pixels"], image["pixels"])


if __name__ == "__main__":
    unittest.main()
