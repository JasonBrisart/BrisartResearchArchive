"""
File: hardware/tests/test_scanners.py

Purpose
-------
Tests for hardware/barcode/barcode_scanner.py (scan decoding), the optional
serial connector (hardware/connectors/serial_port.py, with a real
Linux pseudo-terminal standing in for a scanner) and
hardware/infrared/infrared_scanner.py over a fake FrameSource: GS1 check
digits, AIM identifiers, refusal of control characters, oversized and
damaged scans; infrared spectrum, saturation and illuminator checks, 16-bit
frames, and clips written as BRVID002 files that read back.

Communication / relationships
-----------------------------
Depends on: hardware.barcode.barcode_scanner,
hardware.connectors.serial_port, hardware.connectors.contracts,
hardware.infrared.infrared_scanner, hardware.exceptions, biometrics.codecs.video.
Standard library: io, os, random, sys, tempfile, unittest.
Discovered and run by tests/run_tests.py.

Settings / parameters
---------------------
In-memory scans, a pseudo-terminal, and a fake FrameSource.

Edge cases
----------
A wrong EAN-13 check digit is refused unless reject_bad_check is off.

Known limitations
-----------------
No physical scanner or camera is exercised.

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
from hardware.connectors.contracts import FrameSource
from hardware.connectors import serial_port
from hardware.exceptions import DeviceConnectionError
from hardware.infrared import infrared_scanner as ir


class BarcodeTests(unittest.TestCase):
    def test_gs1_check_digits(self):
        self.assertEqual(bs.gs1_check_digit("400638133393"), 1)    # EAN-13 4006381333931
        self.assertEqual(bs.gs1_check_digit("03600029145"), 2)     # UPC-A 036000291452
        self.assertTrue(bs.decode_scan(b"]E04006381333931")["gtin_valid"])
        self.assertEqual(bs.decode_scan(b"036000291452")["symbology"], "EAN/UPC")

    def test_identifiers_and_plain_text(self):
        qr = bs.decode_scan(b"]Q1https://example.org/x")
        self.assertEqual((qr["symbology"], qr["data"], qr["gtin_valid"]), ("QR Code", "https://example.org/x", None))
        self.assertEqual(bs.decode_scan(b"]C1010953012345678910ABC\x1d21XYZ")["symbology"], "Code 128")
        with self.assertRaises(bs.ScanError):
            bs.decode_scan(b"plain", require_identifier=True)

    def test_bad_scans_are_refused(self):
        for raw in (b"", b"4006381333932", b"abc\x07def", b"]X0data", b"]E0", b"\xff\xfe",
                    b"9" * (bs.MAX_SCAN_LENGTH + 5)):
            with self.subTest(raw=raw[:20]), self.assertRaises(bs.ScanError):
                bs.decode_scan(raw)
        self.assertFalse(bs.decode_scan(b"4006381333932", reject_bad_check=False)["gtin_valid"])


class SerialConnectorTests(unittest.TestCase):
    def test_lines_end_at_cr_or_lf_and_blank_lines_are_skipped(self):
        source = serial_port.SerialLineSource(io.BytesIO(b"\r\n]E05901234123457\r\nABC\n"))
        self.assertEqual(source.readline(), b"]E05901234123457\n")
        self.assertEqual(source.readline(), b"ABC\n")
        self.assertEqual(source.readline(), b"")

    def test_port_names_are_checked(self):
        for bad in ("../../etc/passwd", "/tmp/x", "COM3; del", "-x"):
            with self.subTest(bad), self.assertRaises(serial_port.SerialPortError):
                serial_port.open_line_source(bad)
        with self.assertRaises(serial_port.SerialPortError):
            serial_port.open_line_source("/dev/ttyACM0", baud=12345)
        with self.assertRaises(serial_port.SerialPortError):
            serial_port.SerialPortLineSource(port="stdin").open()

    def test_windows_settings_match_the_windows_layouts(self):
        import ctypes
        self.assertEqual((ctypes.sizeof(serial_port.DCB), ctypes.sizeof(serial_port.COMMTIMEOUTS)), (28, 20))
        self.assertEqual((serial_port.DCB.ByteSize.offset, serial_port.DCB.wReserved1.offset), (18, 26))
        dcb, timeouts = serial_port.windows_settings(115200)
        self.assertEqual((dcb.DCBlength, dcb.BaudRate, dcb.fBinary, dcb.fParity, dcb.fOutxCtsFlow,
                          dcb.fDtrControl, dcb.fRtsControl, dcb.fOutX, dcb.fInX,
                          dcb.ByteSize, dcb.Parity, dcb.StopBits),
                         (28, 115200, 1, 0, 0, 1, 1, 0, 0, 8, 0, 0))
        self.assertEqual((timeouts.ReadIntervalTimeout, timeouts.ReadTotalTimeoutMultiplier,
                          timeouts.ReadTotalTimeoutConstant), (0xFFFFFFFF, 0xFFFFFFFF, 1000))

    @unittest.skipUnless(hasattr(os, "openpty") and sys.platform.startswith("linux"), "needs a Linux pty")
    def test_connector_reads_from_a_real_terminal_device(self):
        master, slave = os.openpty()
        try:
            connector = serial_port.SerialPortLineSource(port=os.ttyname(slave), baud=9600)
            connector.open()
            os.write(master, b"]Q1https://example.org/badge/42\r")
            line = connector.read_line()
            connector.close()
        finally:
            os.close(master)
            try:
                os.close(slave)
            except OSError:
                pass
        result = bs.decode_scan(line)
        self.assertEqual((result["symbology"], result["data"]), ("QR Code", "https://example.org/badge/42"))


class FakeCamera(FrameSource):
    def __init__(self, frames):
        self.frames = list(frames)

    def open(self):
        pass

    def close(self):
        pass

    def read_frame(self):
        if not self.frames:
            raise RuntimeError("no frame")
        return self.frames.pop(0)


def _frame(w=16, h=16, depth=8, lit=True, fill=None, seed=0, spectrum="near_infrared"):
    rng = random.Random(seed)
    if fill is not None:
        samples = bytes([fill]) * (w * h * depth // 8)
    else:
        samples = bytes(rng.randrange(20, 230) for _ in range(w * h * depth // 8))
    return {"width": w, "height": h, "bit_depth": depth, "samples": samples, "illuminator_on": lit,
            "spectrum": spectrum, "timestamp_us": 1000 + seed}


class InfraredTests(unittest.TestCase):
    def _scanner(self, frames, **kw):
        scanner = ir.InfraredScanner(FakeCamera(frames), **kw)
        scanner.connect()
        return scanner

    def test_capture_and_checks(self):
        image = self._scanner([_frame()]).capture_image()
        self.assertEqual((image["width"], image["spectrum"]), (16, "near_infrared"))
        saturated = _frame()
        saturated["samples"] = bytes([255] * 200 + [10] * 56)
        for bad in (_frame(fill=100), saturated, dict(_frame(), samples=b"x"),
                    dict(_frame(), bit_depth=12), _frame(spectrum="visible")):
            with self.subTest(), self.assertRaises(ir.InfraredCaptureError):
                self._scanner([bad]).capture_image()
        with self.assertRaises(ir.InfraredCaptureError):
            self._scanner([_frame(lit=False)], require_illuminator=True).capture_image()
        with self.assertRaises(ir.InfraredCaptureError):
            self._scanner([]).capture_image()

    def test_repeated_frames_and_old_timestamps_are_refused(self):
        scanner = self._scanner([_frame(seed=1), _frame(seed=1)])
        scanner.capture_image()
        with self.assertRaises(ir.InfraredCaptureError):
            scanner.capture_image()

    def test_sixteen_bit_clip_round_trips_as_brvid002(self):
        frames = [_frame(depth=16, seed=i, spectrum="thermal_infrared") for i in range(3)]
        scanner = self._scanner(frames)
        clip = scanner.capture_clip(3, frame_rate=(30000, 1001))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.brvid")
            scanner.save_clip(path, clip)
            back = video.read_video(path)
        self.assertEqual((back["version"], back["spectrum"], back["bit_depth"]), (2, "thermal_infrared", 16))
        self.assertEqual(back["frames16"], [f["samples"] for f in frames])

    def test_sixteen_bit_saturation_counts_the_sensor_maximum(self):
        ok = _frame(depth=16)
        self.assertEqual(self._scanner([ok]).capture_image()["bit_depth"], 16)
        burnt = dict(_frame(depth=16), samples=b"\xff\xff" * 200 + bytes(range(56, 168)))
        with self.assertRaises(ir.InfraredCaptureError):
            self._scanner([burnt]).capture_image()

    def test_needs_a_frame_source_and_connect(self):
        with self.assertRaises(TypeError):
            ir.InfraredScanner(object())
        with self.assertRaises(DeviceConnectionError):
            ir.InfraredScanner(FakeCamera([_frame()])).capture_image()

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
