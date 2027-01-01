"""
File: biometrics/tests/test_unknown_faces.py

Purpose
-------
Runs the camera path of automatic profiles with several people, using the
real face extractor and matcher: two unknown people stand in front of a
stand-in camera in turn; each becomes a new numbered profile after three
agreeing crops, is recognised afterwards, and a third person who never
stood there is not matched to either. Then three people stand side by side
in one frame: each box is identified on its own, empty boxes are left out,
the same profile is not counted in two boxes, and two strangers in two
boxes become two profiles at once.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.auto_profiles (UnknownFaceCollector),
live_identify, modalities, verification; biometrics.samples.sample_generator.
Standard library: glob, os, random, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
Faces from sample_generator are drawn into the guide box of 400x300
frames, or into chosen boxes of 640x300 frames (three boxes across) on a
flat background. Sealing is replaced by an in-memory store that keeps plain
vectors, so no keyring or encryption library is needed; extraction,
grouping and scoring are the real ones.

Edge cases
----------
A recognised face clears the collected crops; a photo/screen flag is never
collected; crops are removed after a profile is made; an empty box is not
identified; one person shown in two boxes.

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


def _face(seed, capture):
    rng = random.Random(f"{seed}|{capture}")
    return g.generate_face_pixels(seed, offset=(rng.randint(-2, 2), rng.randint(-2, 2)),
                                  light=rng.uniform(-0.2, 0.2)) if capture else g.generate_face_pixels(seed)


def _paint(pixels, width, box, face):
    left, top, right, bottom = box
    bw, bh, size = right - left, bottom - top, face["width"]
    for y in range(bh):
        for x in range(bw):
            pixels[(top + y) * width + left + x] = face["pixels"][(y * size // bh) * size + x * size // bw]


def _frame(width, height, pixels):
    return {"width": width, "height": height, "bit_depth": 8, "samples": bytes(pixels), "spectrum": "visible",
            "timestamp_us": 1, "illuminator_on": None, "tag": None}


def face_frame(seed, capture):
    width, height = 400, 300
    pixels = bytearray(((x * 3 + y) % 200) + 20 for y in range(height) for x in range(width))
    _paint(pixels, width, li.guide_box(width, height), _face(seed, capture))
    return _frame(width, height, pixels)


def group_frame(people, capture=0):
    """people: one seed or None per box, left to right."""
    width, height = 640, 300
    pixels = bytearray([120]) * (width * height)
    for seed, box in zip(people, li.slots(width, height)):
        if seed:
            _paint(pixels, width, box, _face(seed, capture))
    return _frame(width, height, pixels)


class Store:
    def __init__(self):
        self.records = {}

    def list_identity_ids(self):
        return sorted(self.records)

    def list_records(self):
        return list(self.records.values())

    def save(self, record):
        self.records[record["identity_id"]] = record


def enroll_identity(identity_id, label, key, sources, **checks):
    return {"identity_id": identity_id, "label": label,
            "templates": {m: [modalities.extract_from_path(m, p) for p in paths] for m, paths in sources.items()}}


def verify(record, modality, probe, key, reject_replays=False, near_copies=True):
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
        self.seed_someone_else()                  # someone has a face enrolled, so strangers need 3 crops
        self.collector = ap.UnknownFaceCollector()
        self.addCleanup(self.collector.clear)

    def seed_someone_else(self):
        from biometrics.codecs import pgm
        face = _face("enrolled-other", 0)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "other.pgm")
            pgm.write_pgm(path, face["width"], face["height"], face["pixels"])
            vector = modalities.extract_from_path("face", path)
        self.store.save({"identity_id": "other", "label": "Other", "templates": {"face": [vector]}})

    def autos(self):
        return sorted(r["label"] for r in self.store.list_records() if r["identity_id"] != "other")

    def save(self, planned, collector):
        records = self.store.list_records()
        lines = ap.apply(planned, self.store, b"k" * 32, records)
        collector.clear()
        return lines

    def show(self, seed, capture):
        frame = face_frame(seed, capture)
        records = self.store.list_records()
        result = li.identify(frame, records, b"k" * 32)
        planned = self.collector.offer(frame, result, self.store.list_identity_ids())
        return result, self.save(planned, self.collector) if planned else None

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
        self.assertEqual(self.autos(), ["Profile 1", "Profile 2"])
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
        self.collector.offer(face_frame("dana", 1), {"decision": "match", "results": []}, [])
        self.assertEqual(self.collector.pending, [])
        flagged = {"decision": "no_match", "results": [{"presentation_attack": {"is_attack": True}}]}
        self.assertIsNone(self.collector.offer(face_frame("dana", 2), flagged, []))
        self.assertEqual(self.collector.pending, [])
        self.assertEqual(self.autos(), [])                                  # offer() never saves

    def test_one_bad_crop_does_not_restart_the_count_and_status_says_why(self):
        self.show("kira", 0)
        self.assertIn("1 of 3", self.collector.status)
        self.show("kira", 1)
        frame = face_frame("zed", 0)                       # someone else steps in for one crop
        result = li.identify(frame, self.store.list_records(), b"k" * 32)
        self.assertIsNone(self.collector.offer(frame, result, []))
        self.assertIn("do not agree", self.collector.status)
        _, report = self.show("kira", 2)                   # three of the last four agree
        self.assertIsNotNone(report)
        self.assertEqual(self.autos(), ["Profile 1"])

    def test_with_no_face_enrolled_the_first_capture_starts_a_profile(self):
        self.store = Store()
        frame = face_frame("nova", 0)
        result = li.identify(frame, [], b"k" * 32)
        self.assertEqual(result["decision"], "no_faces_enrolled")
        planned = self.collector.offer(frame, result, [])
        self.assertIsNotNone(planned)                                   # no waiting for three
        seen = {}

        def enroll(identity_id, label, key, sources, allow_low_quality=False):
            seen["relaxed"] = allow_low_quality
            return enroll_identity(identity_id, label, key, sources)
        with mock.patch.object(ap.enrollment, "enroll_identity", enroll):
            lines = ap.apply(planned, self.store, b"k" * 32, [], relaxed=True)
        self.collector.clear()
        self.assertTrue(seen["relaxed"])                                # quality check skipped
        self.assertIn("Profile 1", lines[0])

    def test_strengthening_an_enrolled_identity_saves_it_in_its_own_store(self):
        main = Store()
        main.save({"identity_id": "jason", "label": "Jason", "templates": {"face": []}})
        planned = {"people": [{"identity_id": "jason", "label": "Jason", "new": False,
                               "files": {"face": ["x.pgm"]}}], "rows": []}
        added = dict(main.records["jason"], strengthened=True)
        with mock.patch.object(ap.enrollment, "add_captures", lambda r, m, p, k, **checks: (added, 1, [])):
            lines = ap.apply(planned, self.store, b"k" * 32, main.list_records(), strengthen=True, main_store=main)
        self.assertEqual(self.autos(), [])                # no second copy in the automatic store
        self.assertTrue(main.records["jason"]["strengthened"])
        self.assertIn("strengthened", lines[-1])

    def test_several_people_in_one_frame(self):
        for seed in ("erin", "finn"):
            for capture in range(3):
                self.show(seed, capture)
        names = {r["identity_id"]: r["label"] for r in self.store.list_records()}
        result = li.identify_people(group_frame(["erin", None, "finn"], 5), self.store.list_records(), b"k" * 32)
        self.assertEqual(len(result["empty"]), 1)
        found = {p["slot"]: p for p in result["people"]}
        self.assertEqual(sorted(found), [0, 2])
        self.assertEqual({p["decision"] for p in found.values()}, {"match"})
        self.assertNotEqual(found[0]["best"]["identity_id"], found[2]["best"]["identity_id"])
        self.assertEqual({names[p["best"]["identity_id"]] for p in found.values()}, {"Profile 1", "Profile 2"})

        twice = li.identify_people(group_frame(["erin", "gwen", "erin"], 6), self.store.list_records(), b"k" * 32)
        decisions = sorted(p["decision"] for p in twice["people"])
        self.assertEqual(decisions, ["duplicate", "match", "no_match"])

    def test_two_strangers_side_by_side_become_two_profiles(self):
        collectors = {}
        made = []
        for capture in range(3):
            frame = group_frame(["hana", None, "ivan"], capture)
            result = li.identify_people(frame, self.store.list_records(), b"k" * 32)
            for person in result["people"]:
                collector = collectors.setdefault(person["slot"], ap.UnknownFaceCollector())
                self.addCleanup(collector.clear)
                planned = collector.offer(frame, person, self.store.list_identity_ids(), person["box"])
                if planned:
                    made += self.save(planned, collector)
        self.assertEqual(len(made), 2)
        result = li.identify_people(group_frame(["hana", None, "ivan"], 7), self.store.list_records(), b"k" * 32)
        self.assertEqual([p["decision"] for p in result["people"]], ["match", "match"])


if __name__ == "__main__":
    unittest.main()
