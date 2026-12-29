"""
File: hardware/tests/test_frame_stream.py

Purpose
-------
Checks the Brisart Frame Stream: records round-trip, the built-in
frame-stream connector reads them from a file and from a local TCP socket
in both directions, tags survive the stream and are checked, and malformed
or cut-off records are refused with the module's own error.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.frame_stream, contracts, loader.
Standard library: os, random, socket, struct, tempfile, threading, unittest.

Settings / parameters
---------------------
Loopback sockets on ports the operating system chooses.

Edge cases
----------
A clean end of stream, a header cut short, bad magic, reserved bytes, an
unknown format, an oversized payload, a non-loopback listen address, and
2,000 randomly damaged two-record streams.

Known limitations
-----------------
Named pipes and standard input use the same reader as files and are not
exercised separately.

Examples
--------
python -m unittest hardware.tests.test_frame_stream
"""
import os
import random
import socket
import struct
import tempfile
import threading
import unittest

from hardware.connectors import contracts as c
from hardware.connectors import frame_stream as fs
from hardware.connectors import loader

KEY = bytes(range(32, 64))


def yuyv_frame(ts):
    luma = [(x * 13 + y * 7 + ts) % 200 + 20 for y in range(6) for x in range(8)]
    samples = bytes(v for i in range(0, len(luma), 2) for v in (luma[i], 128, luma[i + 1], 128))
    return {"pixel_format": "yuyv", "width": 8, "height": 6, "samples": samples,
            "spectrum": "near_infrared", "timestamp_us": ts, "illuminator_on": True}


def read_all(source):
    connector = loader.load("frame-stream", {"source": source}, kind="frame")
    guard = c.BoundaryGuard("frame")
    frames = []
    connector.open()
    try:
        while True:
            try:
                frames.append(guard.accept(connector.read_frame()))
            except fs.FrameStreamError as exc:
                if "ended; no more frames" in str(exc):
                    return frames
                raise
    finally:
        connector.close()


class RecordTests(unittest.TestCase):
    def test_header_round_trip(self):
        record = fs.encode_frame(yuyv_frame(9))
        header = fs.decode_header(record[:fs.HEADER_SIZE])
        self.assertEqual((header["pixel_format"], header["width"], header["spectrum"], header["illuminator_on"],
                          header["length"]), ("yuyv", 8, "near_infrared", True, 96))

    def test_damaged_headers_are_refused(self):
        good = fs.encode_frame(yuyv_frame(1))[:fs.HEADER_SIZE]
        bad = [b"XXXX" + good[4:], good[:20] + bytes([9]) + good[21:], good[:21] + b"\x40" + good[22:],
               good[:22] + b"\x00\x01" + good[24:], b"BRF1" + b"rgb99".ljust(16, b"\0") + good[20:],
               good[:44] + struct.pack(">I", fs.MAX_PAYLOAD + 1), good[:44] + bytes(4), good[:40]]
        for header in bad:
            with self.subTest(header=header[:24]), self.assertRaises(fs.FrameStreamError):
                fs.decode_header(header)

    def test_random_damage_never_escapes(self):
        rng = random.Random(122)
        base = fs.encode_frame(yuyv_frame(1)) + fs.encode_frame(yuyv_frame(2))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "damaged.brf")
            for _ in range(2000):
                data = bytearray(base)
                for _ in range(rng.randint(1, 6)):
                    data[rng.randrange(len(data))] = rng.randrange(256)
                if rng.random() < 0.3:
                    data = data[:rng.randint(0, len(data))]
                with open(path, "wb") as handle:
                    handle.write(bytes(data))
                try:
                    read_all(path)
                except c.ConnectorError:
                    pass


class SourceTests(unittest.TestCase):
    def test_file_stream_converts_and_checks_every_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "frames.brf")
            with open(path, "wb") as handle:
                for ts in (10, 20, 30):
                    handle.write(fs.encode_frame(yuyv_frame(ts)))
            frames = read_all(path)
        self.assertEqual([f["timestamp_us"] for f in frames], [10, 20, 30])
        self.assertEqual((frames[0]["width"], frames[0]["bit_depth"], frames[0]["spectrum"]),
                         (8, 8, "near_infrared"))

    def test_cut_off_payload_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cut.brf")
            with open(path, "wb") as handle:
                handle.write(fs.encode_frame(yuyv_frame(1))[:-5])
            with self.assertRaisesRegex(fs.FrameStreamError, "inside a frame payload"):
                read_all(path)

    def test_tcp_connect_with_tags(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]

        def serve():
            conn, _ = server.accept()
            for ts in (1, 2):
                frame = yuyv_frame(ts)
                conn.sendall(fs.encode_frame(frame, tag=c.tag_item("frame", frame, KEY)))
            conn.close()
            server.close()

        thread = threading.Thread(target=serve)
        thread.start()
        connector = fs.FrameStreamSource(f"tcp://127.0.0.1:{port}", timeout=5)
        guard = c.BoundaryGuard("frame", KEY)
        connector.open()
        try:
            stamps = [guard.accept(connector.read_frame())["timestamp_us"] for _ in range(2)]
        finally:
            connector.close()
            thread.join()
        self.assertEqual(stamps, [1, 2])

    def test_listen_accepts_a_local_writer(self):
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        connector = fs.FrameStreamSource(f"listen://127.0.0.1:{port}", timeout=5)
        result = {}

        def read():
            connector.open()
            try:
                result["frame"] = connector.read_frame()
            finally:
                connector.close()

        thread = threading.Thread(target=read)
        thread.start()
        for _ in range(100):
            try:
                writer = socket.create_connection(("127.0.0.1", port), timeout=1)
                break
            except OSError:
                threading.Event().wait(0.02)
        writer.sendall(fs.encode_frame(yuyv_frame(7)))
        writer.close()
        thread.join()
        self.assertEqual(result["frame"]["timestamp_us"], 7)

    def test_bad_sources_are_refused(self):
        for source in ("listen://0.0.0.0:5600", "listen://10.0.0.5:5600", "tcp://host", "tcp://h:99999", ""):
            with self.subTest(source=source), self.assertRaises(fs.FrameStreamError):
                fs.FrameStreamSource(source).open()
        with self.assertRaises(fs.FrameStreamError):
            fs.FrameStreamSource("/no/such/stream.brf").open()


if __name__ == "__main__":
    unittest.main()
