"""
File: hardware/tests/test_system_cameras.py

Purpose
-------
Checks the Brisart Auto Detector with cameras: a camera appears in
auto_detector.find() as ``camera:N``; connecting it opens it directly
(no port, no announcement) and its frames pass the boundary checks; a
camera shared with serve() is listed once and readable over its stream;
``--stream camera:N`` works through the loader; release() closes it. ``auto`` picks the webcam when it is the only frame device,
matches it by name, and asks for a name when a bridged camera is also
found. Also checks the Video4Linux2 request numbers and source parsing.

Communication / relationships
-----------------------------
Depends on: hardware.cameras.system_cameras, hardware.connectors
(auto_detector, stream_discovery, loader, contracts).
Standard library: os, sys, tempfile, time, unittest.

Settings / parameters
---------------------
The operating-system camera layer is replaced by a stand-in camera that
returns 64x48 bgra32 pictures; each test uses its own registry folder.

Edge cases
----------
A camera that fails to open, a camera:N source with a bad number, a
camera asked for a non-frame kind, and a still with no camera present;
capture_still frees only a camera it opened itself.

Known limitations
-----------------
- No physical camera is involved; Media Foundation (Windows) is not run.

Examples
--------
python -m unittest hardware.tests.test_system_cameras
"""
import os
import sys
import tempfile
import time
import unittest

from hardware.cameras import system_cameras as sc
from hardware.connectors import contracts, loader, stream_discovery, auto_detector
from hardware.exceptions import HardwareError


class FakeCamera:
    opened = []

    def __init__(self, index):
        if index != 0:
            raise sc.CameraError(f"there is no camera {index} (1 found).")
        self.name, self.closed, self.count = "Integrated Webcam", False, 0
        FakeCamera.opened.append(self)

    def read_frame(self):
        self.count += 1
        return {"pixel_format": "bgra32", "width": 64, "height": 48,
                "samples": bytes((x * 3 + self.count) % 256 for x in range(64 * 48 * 4)),
                "spectrum": "visible", "timestamp_us": self.count}

    def close(self):
        self.closed = True


class SystemCameraTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_env = os.environ.get("BRISART_STREAM_REGISTRY")
        os.environ["BRISART_STREAM_REGISTRY"] = self.tmp.name
        self.saved = sc._list, sc._Camera
        sc._list = lambda: [{"index": 0, "name": "Integrated Webcam", "device": "fake0", "backend": "Stand-in"}]
        sc._Camera = FakeCamera
        FakeCamera.opened = []

    def tearDown(self):
        sc.release_all()
        sc._list, sc._Camera = self.saved
        if self.old_env is None:
            os.environ.pop("BRISART_STREAM_REGISTRY", None)
        else:
            os.environ["BRISART_STREAM_REGISTRY"] = self.old_env
        self.tmp.cleanup()

    def test_webcam_is_listed_without_any_bridge(self):
        rows = [r for r in auto_detector.find() if r["via"] == "system"]
        self.assertEqual([(r["name"], r["kind"], r["source"]) for r in rows],
                         [("Integrated Webcam", "frame", "camera:0")])

    def test_connect_read_and_release(self):
        report = auto_detector.check("camera:0", "frame")
        self.assertTrue(report["passed"], report)
        self.assertEqual(sc.held(), [0])
        self.assertEqual(sc.served(), {})                    # nothing shared with other programs
        self.assertEqual(stream_discovery.discover(), [])    # and nothing announced
        frame = auto_detector.read_one("camera:0", "frame")
        self.assertEqual((frame["width"], frame["height"], frame["bit_depth"]), (64, 48, 8))
        self.assertEqual(len(FakeCamera.opened), 1)                 # one camera, reused
        auto_detector.release("camera:0")
        self.assertEqual(sc.held(), [])
        self.assertTrue(FakeCamera.opened[0].closed)

    def test_shared_camera_is_listed_once_and_released(self):
        bridge = sc.serve(0)
        deadline = time.monotonic() + 5
        while not stream_discovery.discover() and time.monotonic() < deadline:
            time.sleep(0.05)
        rows = auto_detector.find()
        self.assertEqual(sum(r["source"] == "camera:0" for r in rows), 1)
        self.assertFalse(any(r["source"].startswith("tcp://") for r in rows))
        connector = loader.load("brisart-stream", {"source": f"tcp://127.0.0.1:{bridge.port}"}, kind="frame")
        connector.open()
        try:
            self.assertEqual(contracts.BoundaryGuard("frame").accept(connector.read_frame())["width"], 64)
        finally:
            connector.close()
        sc.release(0)
        self.assertEqual((sc.served(), sc.held()), ({}, []))
        self.assertEqual(stream_discovery.discover(), [])

    def test_camera_shared_by_another_program_is_read_through_its_stream(self):
        from hardware.connectors.stream_bridge import StreamBridge
        other = StreamBridge("Integrated Webcam", "frame", FakeCamera(0).read_frame,
                             vendor="Built-in camera", serial="camera:0").start()   # as another process would
        try:
            deadline = time.monotonic() + 5
            while not stream_discovery.discover() and time.monotonic() < deadline:
                time.sleep(0.05)
            rows = auto_detector.find()
            self.assertEqual([r["source"] for r in rows], [f"tcp://127.0.0.1:{other.port}"])
            self.assertEqual(auto_detector.resolve("auto", "frame"), f"tcp://127.0.0.1:{other.port}")
        finally:
            other.stop()

    def test_loader_accepts_camera_source(self):
        connector = loader.load("brisart-stream", {"source": "camera:0"}, kind="frame")
        guard = contracts.BoundaryGuard("frame")
        connector.open()
        try:
            self.assertEqual(guard.accept(connector.read_frame())["width"], 64)
        finally:
            connector.close()
        with self.assertRaises(HardwareError):
            loader.load("brisart-stream", {"source": "camera:0"}, kind="line")

    def test_bad_sources_and_missing_camera(self):
        self.assertIsNone(sc.parse_source("tcp://127.0.0.1:1"))
        for text in ("camera:x", "camera:-1"):
            with self.assertRaises(sc.CameraError):
                sc.parse_source(text)
        with self.assertRaises(sc.CameraError):
            sc.serve(3)
        self.assertEqual((sc.served(), sc.held()), ({}, []))

    def test_camera_list_failure_is_reported(self):
        def broken():
            raise sc.CameraError("camera service unavailable")
        sc._list = broken
        rows = auto_detector.find()
        self.assertFalse(any(r["via"] == "system" for r in rows))
        self.assertEqual(auto_detector.last_notes, ["cameras: camera service unavailable"])

    def test_capture_still_uses_first_camera_and_frees_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "face.pgm")
            summary = auto_detector.capture_still(path)
            self.assertIn("64x48", summary)
            with open(path, "rb") as handle:
                self.assertTrue(handle.read(2) == b"P5")
        self.assertEqual(sc.held(), [])
        self.assertTrue(FakeCamera.opened[0].closed)
        auto_detector.check("camera:0", "frame")          # a connected camera stays connected
        with tempfile.TemporaryDirectory() as folder:
            auto_detector.capture_still(os.path.join(folder, "x.pgm"), "camera:0")
        self.assertEqual(sc.held(), [0])

    def test_auto_picks_the_webcam(self):
        self.assertEqual(auto_detector.resolve("auto", "frame"), "camera:0")
        self.assertEqual(auto_detector.resolve("auto:integrated webcam", "frame"), "camera:0")
        self.assertEqual(auto_detector.resolve("tcp://127.0.0.1:9", "frame"), "tcp://127.0.0.1:9")
        connector = loader.load("brisart-stream", {"source": "auto"}, kind="frame")
        connector.open()
        try:
            self.assertEqual(contracts.BoundaryGuard("frame").accept(connector.read_frame())["height"], 48)
        finally:
            connector.close()
        with self.assertRaises(contracts.ConnectorError):
            auto_detector.resolve("auto", "card")                    # a camera is not a card reader
        from hardware.connectors.stream_bridge import StreamBridge
        other = StreamBridge("Lab IR camera", "frame", FakeCamera(0).read_frame).start()
        try:
            deadline = time.monotonic() + 5
            while not any(e.port == other.port for e in stream_discovery.discover()) \
                    and time.monotonic() < deadline:
                time.sleep(0.05)
            with self.assertRaisesRegex(contracts.ConnectorError, "more than one"):
                auto_detector.resolve("auto", "frame")
            self.assertTrue(auto_detector.resolve("auto:Lab IR camera", "frame").startswith("tcp://"))
        finally:
            other.stop()

    def test_remembered_camera_falls_back_when_gone(self):
        self.assertEqual(auto_detector.camera_or_none("camera:0"), "camera:0")
        self.assertIsNone(auto_detector.camera_or_none("camera:4"))
        self.assertIsNone(auto_detector.camera_or_none(""))
        self.assertIsNone(auto_detector.camera_or_none("camera:x"))

    def test_face_still_is_the_guide_box(self):
        from biometrics.engine import live_identify
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "face.pgm")
            auto_detector.capture_still(path, face_box=True)
            left, top, right, bottom = live_identify.guide_box(64, 48)
            with open(path, "rb") as handle:
                self.assertTrue(handle.read().startswith(b"P5\n%d %d\n" % (right - left, bottom - top)))
        self.assertEqual(sc.held(), [])

    def test_flat_warmup_frames_are_skipped(self):
        class Warming(FakeCamera):
            def read_frame(self):
                frame = super().read_frame()
                if self.count <= 3:
                    frame["samples"] = bytes(len(frame["samples"]))     # dark while exposure settles
                return frame
        sc._Camera = Warming
        self.assertTrue(auto_detector.check("camera:0", "frame")["passed"])

    def test_capture_still_without_cameras(self):
        sc._list = lambda: []
        with self.assertRaises(HardwareError):
            auto_detector.capture_still("unused.pgm")

    @unittest.skipUnless(sys.platform.startswith("linux"), "Video4Linux2 is Linux-only")
    def test_v4l2_request_numbers(self):
        self.assertEqual(sc._QUERYCAP, 0x80685600)
        self.assertEqual(sc._S_FMT, 0xC0D05605)
        self.assertEqual(sc._REQBUFS, 0xC0145608)
        self.assertEqual(sc._STREAMON, 0x40045612)
        if sc._BUFFER_SIZE == 88:
            self.assertEqual((sc._QUERYBUF, sc._QBUF, sc._DQBUF), (0xC0585609, 0xC058560F, 0xC0585611))



class CaptureModeTests(unittest.TestCase):
    def tearDown(self):
        sc.set_mode(0, 0, 0)

    def test_best_is_the_largest_size_near_30_fps(self):
        offered = [(640, 480, 30), (1920, 1080, 30), (1920, 1080, 60), (1920, 1080, 5), (1280, 720, 30)]
        self.assertEqual(sc.pick_mode(offered, {"width": 0, "height": 0, "fps": 0}), (1920, 1080, 30))
        self.assertEqual(sc.pick_mode(offered, {"width": 0, "height": 0, "fps": 60}), (1920, 1080, 60))
        self.assertEqual(sc.pick_mode(offered, {"width": 1280, "height": 720, "fps": 0}), (1280, 720, 30))
        self.assertEqual(sc.pick_mode(offered, {"width": 3840, "height": 2160, "fps": 0}), (1920, 1080, 30))
        self.assertIsNone(sc.pick_mode([], {"width": 0, "height": 0, "fps": 0}))

    def test_mode_is_checked(self):
        self.assertEqual(sc.set_mode(1920, 1080, 60), {"width": 1920, "height": 1080, "fps": 60})
        self.assertEqual(sc.get_mode()["fps"], 60)
        for bad in ((1920, 0, 0), (-1, -1, 0), (0, 0, 500), (True, 1, 0), (20000, 20000, 0)):
            with self.assertRaises(sc.CameraError):
                sc.set_mode(*bad)


if __name__ == "__main__":
    unittest.main()
