"""
File: hardware/tests/test_stream_discovery.py

Purpose
-------
Checks that devices are found and connected without typing an address:
a StreamBridge publishes itself in the registry and answers network
queries, discover() finds it, ``auto`` / ``auto:NAME`` resolve to it, and
the Hardware tab's steps (stream_session find, check, read_one, save) work
for frames, scans, cards and recordings. Also checks that stale and
damaged registry entries are skipped and that a network answer cannot
name a different host.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.stream_bridge, stream_discovery,
stream_session, loader, contracts; biometrics.samples.record_samples.
Standard library: json, os, socket, tempfile, time, unittest.

Settings / parameters
---------------------
Each test uses its own temporary registry folder through
BRISART_STREAM_REGISTRY; bridges serve on 127.0.0.1 ports chosen by the
operating system.

Edge cases
----------
Ambiguous and missing devices for auto, entries older than STALE_SECONDS,
malformed entries, and a stopped bridge disappearing.

Known limitations
-----------------
- The network test is skipped where multicast is blocked.
- No physical device is involved.

Examples
--------
python -m unittest hardware.tests.test_stream_discovery
"""
import json
import os
import socket
import tempfile
import time
import unittest

from biometrics.samples import record_samples
from hardware.connectors import contracts, loader, stream_discovery as sd, stream_session
from hardware.connectors.stream_bridge import StreamBridge


def frames():
    count = [0]

    def read():
        count[0] += 1
        n = count[0]
        return {"pixel_format": "gray8", "width": 16, "height": 12, "spectrum": "visible", "timestamp_us": n,
                "samples": bytes((x * 9 + y * 5 + n * 3) % 200 + 20 for y in range(12) for x in range(16))}
    return read


def breath():
    lines = record_samples.generate_breath_trace("bridge").strip().split("\n")
    rec = {"modality": "breath", "columns": lines[0].split(","),
           "rows": [[float(v) for v in line.split(",")] for line in lines[1:]]}
    return lambda: rec


def wait_for(condition, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.05)
    return False


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("BRISART_STREAM_REGISTRY")
        os.environ["BRISART_STREAM_REGISTRY"] = self.tmp.name
        self.bridges = []

    def tearDown(self):
        for bridge in self.bridges:
            bridge.stop()
        if self.old is None:
            os.environ.pop("BRISART_STREAM_REGISTRY", None)
        else:
            os.environ["BRISART_STREAM_REGISTRY"] = self.old
        self.tmp.cleanup()

    def bridge(self, *args, **kw):
        bridge = StreamBridge(*args, **kw).start()
        self.bridges.append(bridge)
        self.assertTrue(wait_for(lambda: any(e.port == bridge.port for e in sd.discover())))
        return bridge

    def test_a_bridge_is_found_and_auto_connects(self):
        camera = self.bridge("Bench camera", "frame", frames(), vendor="Acme", model="IR-2")
        [endpoint] = sd.discover()
        self.assertEqual((endpoint.name, endpoint.kind, endpoint.port, endpoint.model, endpoint.via),
                         ("Bench camera", "frame", camera.port, "IR-2", "local"))
        self.assertEqual(sd.resolve("auto", "frame"), f"tcp://127.0.0.1:{camera.port}")
        connector = loader.load("brisart-stream", {"source": "auto"}, kind="frame")
        guard = contracts.BoundaryGuard("frame")
        connector.open()
        try:
            stamps = [guard.accept(connector.read_frame())["timestamp_us"] for _ in range(3)]
        finally:
            connector.close()
        self.assertEqual(stamps, sorted(stamps))

    def test_every_kind_through_the_hardware_tab_steps(self):
        self.bridge("Desk scanner", "line", lambda: b"]C1LAB-0042")
        self.bridge("Door reader", "card", lambda: {"uid": bytes.fromhex("04a1b2c3"), "technology": "ISO14443A",
                                                    "data": b""})
        self.bridge("E-nose", "samples", breath())
        self.bridge("Bench camera", "frame", frames())
        rows = {r["name"]: r for r in stream_session.find()}
        with tempfile.TemporaryDirectory() as out:
            for name, kind, filename in (("Desk scanner", "line", "scan.json"), ("Door reader", "card", "card.json"),
                                         ("E-nose", "samples", "breath.csv"), ("Bench camera", "frame", "f.pgm")):
                with self.subTest(kind=kind):
                    row = rows[name]
                    self.assertTrue(stream_session.check(row["source"], kind)["passed"])
                    item = stream_session.read_one(row["source"], kind)
                    summary = stream_session.save(kind, item, os.path.join(out, filename))
                    self.assertTrue(os.path.getsize(os.path.join(out, filename)) > 0, summary)
            with open(os.path.join(out, "scan.json"), encoding="utf-8") as handle:
                self.assertEqual(json.load(handle)["data"], "LAB-0042")

    def test_auto_needs_exactly_one_device_or_a_name(self):
        with self.assertRaisesRegex(sd.DiscoveryError, "no frame device"):
            sd.resolve("auto", "frame")
        self.bridge("Left camera", "frame", frames())
        right = self.bridge("Right camera", "frame", frames())
        with self.assertRaisesRegex(sd.DiscoveryError, "more than one"):
            sd.resolve("auto", "frame")
        self.assertEqual(sd.resolve("auto:right camera", "frame"), f"tcp://127.0.0.1:{right.port}")
        self.assertEqual(sd.resolve("tcp://10.0.0.5:1", "frame"), "tcp://10.0.0.5:1")

    def test_stopped_stale_and_damaged_entries_are_skipped(self):
        bridge = self.bridge("Temporary", "card", lambda: None)
        bridge.stop()
        self.bridges.remove(bridge)
        self.assertEqual(sd.discover(), [])
        folder = self.tmp.name
        good = sd.entry_bytes("Old", "frame", 4000)
        with open(os.path.join(folder, "old.json"), "wb") as handle:
            handle.write(good)
        past = time.time() - sd.STALE_SECONDS - 5
        os.utime(os.path.join(folder, "old.json"), (past, past))
        for name, data in (("junk.json", b"\xff\x00"), ("kind.json", good.replace(b'"frame"', b'"x-ray"')),
                           ("port.json", good.replace(b"4000", b"70000")),
                           ("big.json", b"{" + b" " * 5000 + b"}")):
            with open(os.path.join(folder, name), "wb") as handle:
                handle.write(data)
        self.assertEqual(sd.discover(), [])

    def test_entries_are_validated_on_both_sides(self):
        with self.assertRaises(sd.DiscoveryError):
            sd.entry_bytes("", "frame", 1)
        with self.assertRaises(ValueError):
            StreamBridge("Scanner", "line", lambda: b"x", tag_key=bytes(32))
        with self.assertRaises(ValueError):
            StreamBridge("Camera", "frame", frames(), network=True)
        endpoint = sd.parse_entry(sd.entry_bytes("Cam", "frame", 5000), "192.168.1.20", "network")
        self.assertEqual(endpoint.source, "tcp://192.168.1.20:5000")

    def test_network_discovery_answers_with_the_senders_address(self):
        try:
            listener = sd.multicast_listener()
            listener.close()
        except OSError:
            self.skipTest("multicast is not available here")
        camera = self.bridge("Network camera", "frame", frames(), network=True, host="0.0.0.0")
        found = [e for e in sd._network(1.0) if e.port == camera.port]
        if not found:
            self.skipTest("multicast answers do not arrive here")
        self.assertEqual(found[0].via, "network")
        self.assertNotEqual(found[0].host, "")
        self.assertEqual(len([e for e in sd.discover(1.0, network=True) if e.port == camera.port]), 1)
        reply = sd.query_reply(sd.QUERY + bytes(16), sd.entry_bytes("X", "card", 1))
        self.assertTrue(reply.startswith(sd.ANSWER + bytes(16)))
        self.assertIsNone(sd.query_reply(b"hello", b"{}"))


if __name__ == "__main__":
    unittest.main()
