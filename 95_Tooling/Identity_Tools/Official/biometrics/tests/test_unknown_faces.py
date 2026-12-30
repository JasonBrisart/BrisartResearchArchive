"""
File: biometrics/tests/test_unknown_faces.py

Purpose
-------
Runs the camera path of automatic profiles with several people, using the
real face extractor and matcher: two unknown people stand in front of a
stand-in camera in turn; each becomes a new numbered profile after three
agreeing crops, is recognised afterwards, and a third person who never
stood there is not matched to either.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.auto_profiles (UnknownFaceCollector),
live_identify, modalities, verification; biometrics.samples.sample_generator.
Standard library: glob, os, random, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
Faces from sample_generator are drawn into the guide box of 400x300
frames. Sealing is replaced by an in-memory store that keeps plain
vectors, so no keyring or encryption library is needed; extraction,
grouping and scoring are the real ones.

Edge cases
----------
A recognised face clears the collected crops; a photo/screen flag is never
collected; crops are removed after a profile is made.

Known limitations
-----------------
- Synthetic faces only.

Examples
--------
python -m unittest biometrics.tests.test_unknown_faces
"""
import glob
import os
import random
import tempfile
import unittest
from unittest import mock

from biometrics.engine import auto_profiles as ap
from biometrics.engine import live_identify as li
from biometrics.engine import modalities, verification
from biometrics.samples import sample_generator as g


def face_frame(seed, capture):
    rng = random.Random(f"{seed}|{capture}")
    face = g.generate_face_pixels(seed, offset=(rng.randint(-2, 2), rng.randint(-2, 2)),
                                  light=rng.uniform(-0.2, 0.2)) if capture else g.generate_face_pixels(seed)
    width, height = 400, 300
    left, top, right, bottom = li.guide_box(width, height)
    bw, bh, size = right - left, bottom - top, face["width"]
    pixels = bytearray(((x * 3 + y) % 200) + 20 for y in range(height) for x in range(width))
    for y in range(bh):
        for x in range(bw):
            pixels[(top + y) * width + left + x] = face["pixels"][(y * size // bh) * size + x * size // bw]
    return {"width": width, "height": height, "bit_depth": 8, "samples": bytes(pixels), "spectrum": "visible",
            "timestamp_us": 1, "illuminator_on": None, "tag": None}


class Store:
    def __init__(self):
        self.records = {}

    def list_identity_ids(self):
        return sorted(self.records)

    def list_records(self):
        return list(self.records.values())

    def save(self, record):
        self.records[record["identity_id"]] = record


def enroll_identity(identity_id, label, key, sources):
    return {"identity_id": identity_id, "label": label,
            "templates": {m: [modalities.extract_from_path(m, p) for p in paths] for m, paths in sources.items()}}


def verify(record, modality, probe, key, reject_replays=False):
    vector = modalities.extract_from_path(modality, probe)
    score = max(modalities.compare(modality, v, vector) for v in record["templates"][modality])
    threshold = modalities.default_threshold(modality)
    return {"score": score, "threshold": threshold, "matched": score >= threshold}


class UnknownFaceTests(unittest.TestCase):
    def setUp(self):
        patches = [mock.patch.object(verification, "verify_modality", verify),
                   mock.patch.object(ap.enrollment, "enroll_identity", enroll_identity),
                   mock.patch.object(li, "has_modality", lambda r, m: m in r["templates"])]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.store = Store()
        self.collector = ap.UnknownFaceCollector()
        self.addCleanup(self.collector.clear)

    def show(self, seed, capture):
        frame = face_frame(seed, capture)
        records = self.store.list_records()
        result = li.identify(frame, records, b"k" * 32)
        return result, self.collector.offer(frame, result, records, b"k" * 32, self.store)

    def test_two_strangers_become_two_profiles_and_are_recognised(self):
        made = []
        for seed in ("alice", "bob"):
            for capture in range(3):
                result, report = self.show(seed, capture)
                self.assertNotEqual(result["decision"], "match")
                if report:
                    made.append(report)
            result, report = self.show(seed, 3)
            self.assertEqual(result["decision"], "match")
        self.assertEqual(len(made), 2)
        self.assertEqual(sorted(r["label"] for r in self.store.list_records()), ["Profile 1", "Profile 2"])
        labels = {}
        for seed in ("alice", "bob"):
            result = li.identify(face_frame(seed, 9), self.store.list_records(), b"k" * 32)
            self.assertEqual(result["decision"], "match")
            labels[seed] = result["best"]["label"]
        self.assertNotEqual(labels["alice"], labels["bob"])
        stranger = li.identify(face_frame("carol", 0), self.store.list_records(), b"k" * 32)
        self.assertEqual(stranger["decision"], "no_match")
        self.assertEqual(glob.glob(os.path.join(tempfile.gettempdir(), "brisart-unknown-*")), [])

    def test_known_face_clears_and_attacks_are_never_kept(self):
        self.show("dana", 0)
        self.assertEqual(len(self.collector.pending), 1)
        self.collector.offer(face_frame("dana", 1), {"decision": "match", "results": []}, [], b"k", self.store)
        self.assertEqual(self.collector.pending, [])
        flagged = {"decision": "no_match", "results": [{"presentation_attack": {"is_attack": True}}]}
        self.assertIsNone(self.collector.offer(face_frame("dana", 2), flagged, [], b"k", self.store))
        self.assertEqual(self.collector.pending, [])


if __name__ == "__main__":
    unittest.main()
