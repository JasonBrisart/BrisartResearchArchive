"""
File: hardware/tests/test_connectors.py

Purpose
-------
Checks the connector boundary: what each contract accepts and refuses,
per-session replay and timestamp checks, HMAC tags, loading built-in and
file-based lab connectors, the conformance kit's verdicts on good and broken
connectors, and the reference connectors.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts, loader, conformance, reference.
Standard library: io, os, tempfile, textwrap, unittest.

Settings / parameters
---------------------
A fixed 32-byte tag key.

Edge cases
----------
A lab connector file is written to a temporary folder and loaded by path.

Known limitations
-----------------
No physical device is exercised.

Examples
--------
python -m unittest hardware.tests.test_connectors
"""
import io
import os
import tempfile
import textwrap
import unittest

from hardware.connectors import conformance, contracts as c, loader, reference

KEY = bytes(range(32))


def frame(ts=1, fill=None, **kw):
    samples = bytes((i * 37 + ts) % 251 for i in range(64)) if fill is None else bytes([fill]) * 64
    item = {"width": 8, "height": 8, "bit_depth": 8, "samples": samples, "spectrum": "visible",
            "timestamp_us": ts}
    item.update(kw)
    return item


class ContractTests(unittest.TestCase):
    def test_frames(self):
        self.assertEqual(c.check_frame(frame())["width"], 8)
        sixteen = frame(bit_depth=16, samples=bytes(range(128)))
        self.assertEqual(len(c.eight_bit(c.check_frame(sixteen))), 64)
        for bad in (frame(width=0), frame(samples=b"\x00" * 63), frame(spectrum="ultraviolet"),
                    frame(bit_depth=12), frame(timestamp_us=-1), frame(fill=7), frame(illuminator_on="yes"),
                    frame(tag="ABC"), "not a dict"):
            with self.subTest(bad=str(bad)[:40]), self.assertRaises(c.ConnectorError):
                c.check_frame(bad)

    def test_lines_cards_recordings(self):
        self.assertEqual(c.check_line(b"]E04006381333931"), b"]E04006381333931")
        for bad in (b"", "text", b"a\x07b", b"x" * 5000):
            with self.assertRaises(c.ConnectorError):
                c.check_line(bad)
        self.assertEqual(c.check_card({"uid": b"\x04\x01\x02\x03", "technology": "ISO14443A"})["data"], b"")
        for bad in ({"uid": b"\x01", "technology": "x"}, {"uid": b"\x01\x02\x03\x04", "technology": ""},
                    {"uid": "04010203", "technology": "x"}):
            with self.assertRaises(c.ConnectorError):
                c.check_card(bad)
        good = {"modality": "breath", "columns": ["time_s", "MOX_1"], "rows": [[0.0, 1.5], [0.5, 1.6]]}
        self.assertEqual(len(c.check_recording(good)["rows"]), 2)
        self.assertEqual(c.check_recording({"modality": "keystroke", "columns": ["key", "down_ms", "up_ms"],
                                            "rows": [["a", 0, 90]]})["rows"][0][0], "a")
        for bad in (dict(good, rows=[[0.0, float("nan")]]), dict(good, rows=[[0.0]]),
                    dict(good, columns=["bad name"]), dict(good, rows=[["a", 1.0]])):
            with self.assertRaises(c.ConnectorError):
                c.check_recording(bad)

    def test_guard_refuses_replays_and_old_frames(self):
        guard = c.BoundaryGuard("frame")
        guard.accept(frame(ts=1))
        with self.assertRaises(c.ConnectorError):
            guard.accept(frame(ts=1))           # not newer
        with self.assertRaises(c.ConnectorError):
            guard.accept(dict(frame(ts=1), timestamp_us=5))   # same pixels again

    def test_tags(self):
        guard = c.BoundaryGuard("frame", KEY)
        item = frame(ts=3)
        with self.assertRaises(c.ConnectorError):
            guard.accept(item)                   # missing tag
        item["tag"] = c.tag_item("frame", item, KEY)
        guard.accept(item)
        changed = frame(ts=4)
        changed["tag"] = c.tag_item("frame", changed, KEY)
        changed["samples"] = bytes(reversed(changed["samples"]))
        with self.assertRaises(c.ConnectorError):
            guard.accept(changed)
        card = {"uid": b"\x04\x01\x02\x03", "technology": "NFC"}
        card["tag"] = c.tag_item("card", card, KEY)
        c.BoundaryGuard("card", KEY).accept(card)
        with self.assertRaises(c.ConnectorError):
            c.BoundaryGuard("line", KEY).accept(b"abc")


LAB_CONNECTOR = textwrap.dedent('''
    from hardware.connectors.contracts import CardSource

    class LabReader(CardSource):
        def __init__(self, prefix="04"):
            self.prefix, self.n, self.is_open = prefix, 0, False
        def open(self): self.is_open = True
        def close(self): self.is_open = False
        def describe(self): return {"vendor": "Lab", "model": "R1"}
        def read_card(self):
            if not self.is_open: raise RuntimeError("closed")
            self.n += 1
            return {"uid": bytes.fromhex(self.prefix + "0102%02x" % self.n), "technology": "ISO14443A"}

    class Broken(CardSource):
        def open(self): pass
        def close(self): pass
        def read_card(self): return {"uid": "not bytes", "technology": "x"}
''')


class LoaderAndConformanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "lab_reader.py")
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write(LAB_CONNECTOR)

    def tearDown(self):
        self.tmp.cleanup()

    def test_lab_file_connector_loads_and_passes(self):
        connector = loader.load(f"{self.path}:LabReader", loader.parse_args(["prefix=04"]), kind="card")
        report = conformance.run(connector, reads=3)
        self.assertTrue(report["passed"], report)
        self.assertTrue(all(r["status"] == "pass" for r in report["results"]))

    def test_broken_connector_fails_the_kit(self):
        report = conformance.run(loader.load(f"{self.path}:Broken"), reads=2)
        self.assertFalse(report["passed"])

    def test_loader_refusals(self):
        for spec, kind in (("nonsense", None), (f"{self.path}:Missing", None),
                           ("missing_file.py:X", None), (f"{self.path}:LabReader", "frame"),
                           ("os:path", None)):
            with self.subTest(spec), self.assertRaises(c.ConnectorError):
                loader.load(spec, kind=kind)
        self.assertEqual(loader.parse_args(["a=1", "b=2.5", "c=true", "d=COM3"]),
                         {"a": 1, "b": 2.5, "c": True, "d": "COM3"})
        with self.assertRaises(c.ConnectorError):
            loader.parse_args(["novalue"])

    def test_reference_connectors_pass(self):
        for spec, args, reads in (("synthetic-camera", {}, 5), ("synthetic-scanner", {}, 5),
                                  ("synthetic-card", {}, 5), ("synthetic-recorder", {"modality": "breath"}, 1)):
            with self.subTest(spec):
                self.assertTrue(conformance.run(loader.load(spec, args), reads=reads)["passed"])
        keyboard = reference.KeyboardLineSource(io.StringIO("]E05901234123457\n"))
        keyboard.open()
        self.assertEqual(keyboard.read_line(), b"]E05901234123457")
        with self.assertRaises(c.ConnectorError):
            keyboard.read_line()


if __name__ == "__main__":
    unittest.main()
