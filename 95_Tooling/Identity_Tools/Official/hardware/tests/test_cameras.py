"""
File: hardware/tests/test_cameras.py

Purpose
-------
Checks the camera and folder capture paths: the http-camera connector
against a local test server (snapshot URLs, Motion-JPEG streams, chunked
bodies, Basic sign-in, and refusal of HTTPS, credentials in the URL,
redirects, Digest-only cameras, oversized pictures and broken streams),
infrared capture over it, BRVID frame-rate forms, and waiting for a new image
in a watched folder.

Contains 11 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.http_camera, hardware.cameras.folder_watch,
hardware.infrared.infrared_scanner, biometrics.codecs.pgm, png, video;
biometrics.tests.test_photo_formats (a JPEG fixture and its recorded reference pixels).
Standard library: base64, os, socket, socketserver, tempfile, threading, unittest.

Settings / parameters
---------------------
The server listens on 127.0.0.1 at a free port and answers from a table of
canned replies.

Edge cases
----------
Folder waiting uses a fake clock, so no test sleeps.

Known limitations
-----------------
No physical network, infrared or document camera is exercised.

Examples
--------
python -m unittest hardware.tests.test_cameras
"""
import base64
import os
import socketserver
import tempfile
import threading
import unittest

from biometrics.codecs import pgm, png, video
from biometrics.tests.test_photo_formats import EXPECTED_GRAY, JPEG_GRAY
from hardware.cameras import folder_watch
from hardware.connectors import http_camera as hc
from hardware.infrared.infrared_scanner import InfraredScanner

PNG_8x8 = png.encode(8, 8, bytes(range(0, 256, 4)))
GOOD_AUTH = "Basic " + base64.b64encode(b"lab:1e5").decode()


def _reply(status, headers, body=b""):
    head = f"HTTP/1.1 {status}\r\n" + "".join(f"{k}: {v}\r\n" for k, v in headers) + "\r\n"
    return head.encode() + body


def _part(data, length=True):
    head = b"--frame\r\nContent-Type: image/jpeg\r\n"
    if length:
        head += b"Content-Length: %d\r\n" % len(data)
    return head + b"\r\n" + data + b"\r\n"


ROUTES = {
    "/snap.jpg": _reply("200 OK", [("Content-Type", "image/jpeg"), ("Content-Length", len(JPEG_GRAY))], JPEG_GRAY),
    "/chunked.png": _reply("200 OK", [("Content-Type", "image/png"), ("Transfer-Encoding", "chunked")],
                           b"%x\r\n" % 10 + PNG_8x8[:10] + b"\r\n" + b"%x\r\n" % (len(PNG_8x8) - 10)
                           + PNG_8x8[10:] + b"\r\n0\r\n\r\n"),
    "/stream.mjpg": _reply("200 OK", [("Content-Type", "multipart/x-mixed-replace; boundary=frame")],
                           b"\r\n" + _part(JPEG_GRAY) + _part(JPEG_GRAY, length=False) + b"--frame--\r\n"),
    "/moved": _reply("302 Found", [("Location", "http://elsewhere/x"), ("Content-Length", "0")]),
    "/digest": _reply("401 Unauthorized", [("WWW-Authenticate", 'Digest realm="cam"'), ("Content-Length", "0")]),
    "/huge": _reply("200 OK", [("Content-Type", "image/jpeg"), ("Content-Length", str(hc.MAX_IMAGE_BYTES + 1))]),
    "/notimage": _reply("200 OK", [("Content-Type", "text/html"), ("Content-Length", "5")], b"hello"),
    "/odd-length": _reply("200 OK", [("Content-Type", "image/jpeg"), ("Content-Length", "1\u00b2")]),
    "/cut.mjpg": _reply("200 OK", [("Content-Type", "multipart/x-mixed-replace; boundary=frame")],
                        b"--frame\r\nContent-Length: 999\r\n\r\n" + JPEG_GRAY[:50]),
}


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        request = self.rfile.readline().decode("latin-1").split()
        headers = {}
        while True:
            line = self.rfile.readline().decode("latin-1").strip()
            if not line:
                break
            key, _, value = line.partition(":")
            headers[key.lower()] = value.strip()
        path = request[1] if len(request) > 1 else "/"
        if path == "/private.jpg":
            if headers.get("authorization") == GOOD_AUTH:
                path = "/snap.jpg"
            else:
                self.wfile.write(_reply("401 Unauthorized", [("WWW-Authenticate", 'Basic realm="cam"'),
                                                             ("Content-Length", "0")]))
                return
        self.wfile.write(ROUTES.get(path, _reply("404 Not Found", [("Content-Length", "0")])))


class HttpCameraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), _Handler)
        cls.server.daemon_threads = True
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _frames(self, path, count, **kw):
        source = hc.HttpCameraFrameSource(self.base + path, timeout=5, **kw)
        source.open()
        try:
            return [source.read_frame() for _ in range(count)], source.describe()
        finally:
            source.close()

    def test_snapshot_url_is_requested_for_every_frame(self):
        frames, info = self._frames("/snap.jpg", 2)
        self.assertEqual(info["mode"], "snapshot")
        for frame in frames:
            self.assertEqual((frame["width"], frame["height"], frame["bit_depth"]), (24, 16, 8))
            self.assertEqual(frame["samples"], EXPECTED_GRAY)

    def test_mjpeg_stream_with_and_without_part_lengths(self):
        frames, info = self._frames("/stream.mjpg", 2)
        self.assertEqual(info["mode"], "stream")
        self.assertEqual([f["samples"] for f in frames], [EXPECTED_GRAY, EXPECTED_GRAY])
        source = hc.HttpCameraFrameSource(self.base + "/stream.mjpg", timeout=5)
        source.open()
        source.read_frame(), source.read_frame()
        with self.assertRaisesRegex(hc.HttpCameraError, "ended the stream"):
            source.read_frame()
        source.close()

    def test_chunked_png_and_max_side(self):
        frames, _ = self._frames("/chunked.png", 1, max_side=16)
        self.assertEqual((frames[0]["width"], frames[0]["height"]), (8, 8))
        self.assertEqual(frames[0]["samples"], bytes(range(0, 256, 4)))

    def test_basic_sign_in_keeps_a_numeric_looking_password(self):
        from hardware.connectors import loader
        args = loader.parse_args([f"url={self.base}/private.jpg", "user=lab", "password=1e5"])
        frames, info = self._frames("/private.jpg", 1, user=args["user"], password=args["password"])
        self.assertEqual(frames[0]["samples"], EXPECTED_GRAY)
        self.assertEqual(info["signed_in"], "yes")
        with self.assertRaisesRegex(hc.HttpCameraError, "401"):
            self._frames("/private.jpg", 1, user="lab", password="wrong")

    def test_refused_responses(self):
        for path, message in (("/moved", "302"), ("/digest", "Digest"), ("/huge", "over"),
                              ("/notimage", "cannot be read"), ("/cut.mjpg", "closed"),
                              ("/odd-length", "invalid Content-Length"),
                              ("/missing", "404")):
            with self.subTest(path=path):
                with self.assertRaisesRegex(hc.HttpCameraError, message):
                    self._frames(path, 1)

    def test_refused_urls_and_arguments(self):
        for url in ("https://cam/x.jpg", "rtsp://cam/s1", "http://user:pw@cam/x", "http://cam:99999/",
                    "http:///x", "http://cam/a b", "ftp://cam"):
            with self.subTest(url=url):
                with self.assertRaises(hc.HttpCameraError):
                    hc.HttpCameraFrameSource(url)
        with self.assertRaises(hc.HttpCameraError):
            hc.HttpCameraFrameSource("http://cam/", user="lab")
        with self.assertRaises(hc.HttpCameraError):
            hc.HttpCameraFrameSource("http://cam/", spectrum="depth")
        self.assertEqual(hc.parse_url("http://[fe80::1]:8080/s"), ("fe80::1", 8080, "/s"))

    def test_unreachable_camera(self):
        source = hc.HttpCameraFrameSource("http://127.0.0.1:1/x.jpg", timeout=2)
        with self.assertRaisesRegex(hc.HttpCameraError, "cannot reach"):
            source.open()

    def test_infrared_scanner_over_http(self):
        scanner = InfraredScanner(hc.HttpCameraFrameSource(self.base + "/snap.jpg", spectrum="near_infrared"))
        scanner.connect()
        try:
            image = scanner.capture_image()
        finally:
            scanner.disconnect()
        self.assertEqual((image["width"], image["spectrum"]), (24, "near_infrared"))


class FrameRateTests(unittest.TestCase):
    def test_fractional_rates(self):
        self.assertEqual(video.rate_from_fps(10), 10)
        self.assertEqual(video.rate_from_fps(7.5), (15, 2))
        self.assertEqual(video.rate_from_fps(29.97), (2997, 100))
        for bad in (0, -1, True, "10"):
            with self.assertRaises(video.VideoFormatError):
                video.rate_from_fps(bad)


class FolderWatchTests(unittest.TestCase):
    def test_new_image_is_returned_after_it_settles(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgm.write_pgm(os.path.join(tmp, "old.pgm"), 2, 2, bytes(4))
            before = folder_watch.snapshot(tmp)
            now = [0.0]

            def sleep(seconds):
                now[0] += seconds
                if now[0] >= 1.0 and not os.path.exists(os.path.join(tmp, "new.pgm")):
                    pgm.write_pgm(os.path.join(tmp, "new.pgm"), 2, 2, bytes([9] * 4))

            path = folder_watch.wait_for_new_image(tmp, timeout=10, settle=0.5, before=before,
                                                   clock=lambda: now[0], sleep=sleep)
            self.assertEqual(os.path.basename(path), "new.pgm")

    def test_timeout_and_unreadable(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = [0.0]

            def tick(seconds):
                now[0] += seconds

            with self.assertRaises(folder_watch.FolderWatchError):
                folder_watch.wait_for_new_image(tmp, timeout=2, clock=lambda: now[0], sleep=tick)
            with open(os.path.join(tmp, "half.jpg"), "wb") as handle:
                handle.write(b"\xff\xd8broken")
            with self.assertRaisesRegex(folder_watch.FolderWatchError, "half.jpg"):
                folder_watch.wait_for_new_image(tmp, timeout=10, before={}, clock=lambda: now[0],
                                                sleep=tick)


if __name__ == "__main__":
    unittest.main()
