"""
File: hardware/tests/test_brisart_stream.py

Purpose
-------
Checks the Brisart Stream, the one connection a lab needs: frame, line,
card and recording records round-trip; the brisart-stream connector reads
each kind from files and local TCP sockets in both directions; tags on
frames, cards and recordings survive the stream and are checked; a record
of the wrong type for a command is refused; and malformed or cut-off
records are refused with the module's own error.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.brisart_stream, contracts, loader.
Standard library: os, random, socket, struct, tempfile, threading, unittest.

Settings / parameters
---------------------
Loopback sockets on ports the operating system chooses.

Edge cases
----------
A clean end of stream, headers cut short, bad magic, reserved bytes, an
unknown format, an oversized payload, a non-loopback listen address, the
wrong record type, and 2,000 randomly damaged streams of each record type.

Known limitations
-----------------
Named pipes and standard input use the same reader as files and are not
exercised separately.

Examples
--------
python -m unittest hardware.tests.test_brisart_stream
"""
import os
import random
import socket
import struct
import tempfile
import threading
import unittest

from hardware.connectors import contracts as c
from hardware.connectors import brisart_stream as bs
from hardware.connectors import loader

KEY = bytes(range(32, 64))


def yuyv_frame(ts):
    luma = [(x * 13 + y * 7 + ts) % 200 + 20 for y in range(6) for x in range(8)]
    samples = bytes(v for i in range(0, len(luma), 2) for v in (luma[i], 128, luma[i + 1], 128))
    return {"pixel_format": "yuyv", "width": 8, "height": 6, "samples": samples,
            "spectrum": "near_infrared", "timestamp_us": ts, "illuminator_on": True}


def read_all(source, kind="frame"):
    connector = loader.load("brisart-stream", {"source": source}, kind=kind)
    guard = c.BoundaryGuard(kind)
    reader = getattr(connector, c.READERS[kind])
    frames = []
    connector.open()
    try:
        while True:
            try:
                frames.append(guard.accept(reader()))
            except bs.StreamError as exc:
                if "ended; no more records" in str(exc):
                    return frames
                raise
    finally:
        connector.close()


class RecordTests(unittest.TestCase):
    def test_header_round_trip(self):
        record = bs.encode_frame(yuyv_frame(9))
        header = bs.decode_frame_header(record[:bs.FRAME_HEADER.size])
        self.assertEqual((header["pixel_format"], header["width"], header["spectrum"], header["illuminator_on"],
                          header["length"]), ("yuyv", 8, "near_infrared", True, 96))

    def test_damaged_headers_are_refused(self):
        good = bs.encode_frame(yuyv_frame(1))[:bs.FRAME_HEADER.size]
        bad = [b"XXXX" + good[4:], good[:20] + bytes([9]) + good[21:], good[:21] + b"\x40" + good[22:],
               good[:22] + b"\x00\x01" + good[24:], b"BRF1" + b"rgb99".ljust(16, b"\0") + good[20:],
               good[:44] + struct.pack(">I", bs.MAX_PAYLOAD + 1), good[:44] + bytes(4), good[:40]]
        for header in bad:
            with self.subTest(header=header[:24]), self.assertRaises(bs.StreamError):
                bs.decode_frame_header(header)

    def test_random_frame_damage_never_escapes(self):
        rng = random.Random(122)
        base = bs.encode_frame(yuyv_frame(1)) + bs.encode_frame(yuyv_frame(2))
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
                    handle.write(bs.encode_frame(yuyv_frame(ts)))
            frames = read_all(path)
        self.assertEqual([f["timestamp_us"] for f in frames], [10, 20, 30])
        self.assertEqual((frames[0]["width"], frames[0]["bit_depth"], frames[0]["spectrum"]),
                         (8, 8, "near_infrared"))

    def test_cut_off_payload_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cut.brf")
            with open(path, "wb") as handle:
                handle.write(bs.encode_frame(yuyv_frame(1))[:-5])
            with self.assertRaisesRegex(bs.StreamError, "inside a frame payload"):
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
                conn.sendall(bs.encode_frame(frame, tag=c.tag_item("frame", frame, KEY)))
            conn.close()
            server.close()

        thread = threading.Thread(target=serve)
        thread.start()
        connector = bs.StreamFrameSource(f"tcp://127.0.0.1:{port}", timeout=5)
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
        connector = bs.StreamFrameSource(f"listen://127.0.0.1:{port}", timeout=5)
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
        writer.sendall(bs.encode_frame(yuyv_frame(7)))
        writer.close()
        thread.join()
        self.assertEqual(result["frame"]["timestamp_us"], 7)

    def test_bad_sources_are_refused(self):
        for source in ("listen://0.0.0.0:5600", "listen://10.0.0.5:5600", "tcp://host", "tcp://h:99999", ""):
            with self.subTest(source=source), self.assertRaises(bs.StreamError):
                bs.StreamFrameSource(source).open()
        with self.assertRaises(bs.StreamError):
            bs.StreamFrameSource("/no/such/stream.brf").open()


CARD = {"uid": bytes.fromhex("04a1b2c3d4"), "technology": "ISO14443A", "data": b"lab-7"}
RECORDING = {"modality": "signature", "columns": ["t_ms", "x", "y", "pressure"],
             "rows": [[i * 10, 100.5 + i, 50 - i * 0.25, 0.5] for i in range(40)]}
KEYS = {"modality": "keystroke", "columns": ["key", "down_ms", "up_ms"],
        "rows": [["a", 0, 90], ["b", 140, 220], ["c", 300, 371]]}


def write(tmp, name, data):
    path = os.path.join(tmp, name)
    with open(path, "wb") as handle:
        handle.write(data)
    return path


class OtherKindTests(unittest.TestCase):
    def test_lines_cards_and_recordings_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = read_all(write(tmp, "l", bs.encode_line(b"]C1LAB-0042") + bs.encode_line(b"0123")), "line")
            cards = read_all(write(tmp, "c", bs.encode_card(CARD)), "card")
            recs = read_all(write(tmp, "r", bs.encode_recording(RECORDING) + bs.encode_recording(KEYS)), "samples")
        self.assertEqual(lines, [b"]C1LAB-0042", b"0123"])
        self.assertEqual((cards[0]["uid"], cards[0]["technology"], cards[0]["data"]),
                         (CARD["uid"], "ISO14443A", b"lab-7"))
        self.assertEqual(recs[0]["rows"], RECORDING["rows"])
        self.assertEqual(recs[1]["rows"][1], ["b", 140, 220])

    def test_tags_on_cards_and_recordings(self):
        with tempfile.TemporaryDirectory() as tmp:
            card = bs.encode_card(CARD, tag=c.tag_item("card", CARD, KEY))
            rec = bs.encode_recording(RECORDING, tag=c.tag_item("samples", RECORDING, KEY))
            for kind, data in (("card", card), ("samples", rec)):
                with self.subTest(kind=kind):
                    connector = loader.load("brisart-stream", {"source": write(tmp, kind, data)}, kind=kind)
                    connector.open()
                    try:
                        item = c.BoundaryGuard(kind, KEY).accept(getattr(connector, c.READERS[kind])())
                    finally:
                        connector.close()
                    self.assertIsNotNone(item["tag"])
            bad = bs.encode_card(CARD, tag=c.tag_item("card", dict(CARD, data=b"other"), KEY))
            connector = loader.load("brisart-stream", {"source": write(tmp, "bad", bad)}, kind="card")
            connector.open()
            try:
                with self.assertRaises(c.ConnectorError):
                    c.BoundaryGuard("card", KEY).accept(connector.read_card())
            finally:
                connector.close()

    def test_wrong_record_type_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "f", bs.encode_frame(yuyv_frame(1)))
            with self.assertRaisesRegex(bs.StreamError, "reads line records, but the stream sent a frame"):
                read_all(path, "line")
        with self.assertRaises(c.ConnectorError):
            loader.load("brisart-stream", {"source": "-", "kind": "card"}, kind="line")

    def test_damaged_records_never_escape(self):
        rng = random.Random(1221)
        seeds = {"line": bs.encode_line(b"]Q1HELLO") * 2, "card": bs.encode_card(CARD) * 2,
                 "samples": bs.encode_recording(RECORDING) + bs.encode_recording(KEYS)}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "damaged")
            for kind, base in seeds.items():
                for _ in range(2000):
                    data = bytearray(base)
                    for _ in range(rng.randint(1, 6)):
                        data[rng.randrange(len(data))] = rng.randrange(256)
                    if rng.random() < 0.3:
                        data = data[:rng.randint(0, len(data))]
                    with open(path, "wb") as handle:
                        handle.write(bytes(data))
                    try:
                        read_all(path, kind)
                    except c.ConnectorError:
                        pass

    def test_short_record_refusals(self):
        line = bs.encode_line(b"abc")
        for data, kind in ((line[:4] + b"\x04" + line[5:], "line"),                 # a tag flag on a scan
                           (bs.encode_line(b"x" * 5000), "line"),
                           (bs.SHORT_HEADER.pack(bs.CARD, 0, 0, 3, 0, 0) + b"ISO", "card"),
                           (bs.SHORT_HEADER.pack(bs.SAMPLES, 0, 0, 0, 0, 5) + b"hello", "samples"),
                           (bs.encode_recording(dict(RECORDING, rows=[[1, "x", 2, 3]])), "samples"),
                           (b"ZZZZ" + bytes(8), "line")):
            with self.subTest(kind=kind, data=data[:12]), tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(c.ConnectorError):
                    read_all(write(tmp, "x", data), kind)


if __name__ == "__main__":
    unittest.main()
