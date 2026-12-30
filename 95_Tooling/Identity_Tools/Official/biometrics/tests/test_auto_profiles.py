"""
File: biometrics/tests/test_auto_profiles.py

Purpose
-------
Tests automatic profiles with several people: unlabelled, shuffled photos,
voice recordings and video clips of synthetic people are sorted into one
profile per person; files of enrolled people are filed under their
profiles; unknown people get new numbered profiles only when automatic
profile making is on; folders link a person's photo, voice and video; and
apply() enrols new profiles, adds missing modalities and never changes
existing templates.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.auto_profiles, modalities, enrollment;
biometrics.samples.sample_generator.
Standard library: os, random, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
Four synthetic people for face and voice, three captures each; three
people for video. Enrolled profiles are given as plain vectors, so the
grouping is tested without a keyring; apply() uses stand-in enrolment.

Edge cases
----------
Unreadable and unknown files, automatic profiles off, a folder matching two
profiles (conflict), numbering after existing auto profiles.

Known limitations
-----------------
- Synthetic people only; grouping accuracy on real faces and voices is not
  measured here.

Examples
--------
python -m unittest biometrics.tests.test_auto_profiles
"""
import os
import random
import tempfile
import unittest
from unittest import mock

from biometrics.engine import auto_profiles as ap
from biometrics.engine import modalities
from biometrics.samples import sample_generator as g

WRITERS = {"face": (g.write_face_capture, ".pgm"), "voice": (g.write_voice_capture, ".wav"),
           "video": (g.write_video_capture, ".brvid")}


class AutoProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.files = {}                                       # path -> (person, modality)
        for modality, people in (("face", 4), ("voice", 4), ("video", 3)):
            writer, suffix = WRITERS[modality]
            for person in range(people):
                folder = os.path.join(cls.tmp.name, f"person{person}")
                os.makedirs(folder, exist_ok=True)
                for capture in range(3):
                    path = os.path.join(folder, f"{modality}_{capture}{suffix}")
                    writer(path, f"auto-test-{person}", capture)
                    cls.files[path] = (person, modality)
        cls.paths = sorted(cls.files)
        random.Random(7).shuffle(cls.paths)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def people_of(self, result):
        """For each planned person: {modality: set of true people in it}."""
        return [{m: {self.files[p][0] for p in ps} for m, ps in person["files"].items()}
                for person in result["people"]]

    def test_unlabelled_files_become_one_profile_per_person_per_modality(self):
        result = ap.plan(self.paths, create=True)
        groups = self.people_of(result)
        for modality, people in (("face", 4), ("voice", 4), ("video", 3)):
            mine = [g[modality] for g in groups if modality in g]
            self.assertEqual(len(mine), people, modality)                   # none split
            self.assertTrue(all(len(s) == 1 for s in mine), modality)      # none mixed
        self.assertTrue(all(len(g) == 1 for g in groups))                  # modalities not linked without folders
        self.assertEqual({r["decision"] for r in result["rows"]}, {"new"})
        labels = sorted(p["label"] for p in result["people"])
        self.assertEqual(len(set(labels)), len(labels))

    def test_folders_link_photo_voice_and_video_of_one_person(self):
        result = ap.plan(self.paths, create=True, group_by_folder=True)
        groups = self.people_of(result)
        self.assertEqual(len(groups), 4)
        for g_ in groups:
            self.assertEqual(len(set().union(*g_.values())), 1)            # one true person per profile
        full = [g_ for g_ in groups if set(g_) == {"face", "voice", "video"}]
        self.assertEqual(len(full), 3)

    def test_enrolled_people_are_recognised_and_strangers_get_new_numbers(self):
        known_vectors = {}
        for path, (person, modality) in self.files.items():
            if modality == "face" and person in (0, 1) and path.endswith("_0.pgm"):
                known_vectors[person] = modalities.extract_from_path("face", path)
        known = [{"identity_id": f"id-{p}", "label": f"Person {p}", "vectors": {"face": [v]}}
                 for p, v in known_vectors.items()]
        faces = [p for p in self.paths if self.files[p][1] == "face" and not p.endswith("_0.pgm")]
        result = ap.plan(faces, known, create=True, existing_ids=["auto-0007"])
        for row in result["rows"]:
            person = self.files[row["path"]][0]
            if person in (0, 1):
                self.assertEqual((row["decision"], row["label"]), ("matched", f"Person {person}"))
                self.assertGreaterEqual(row["percent"], 85)
            else:
                self.assertEqual(row["decision"], "new")
        new = sorted(p["identity_id"] for p in result["people"] if p["new"])
        self.assertEqual(new, ["auto-0008", "auto-0009"])

        off = ap.plan(faces, known, create=False)
        self.assertEqual({r["decision"] for r in off["rows"] if self.files[r["path"]][0] > 1}, {"unmatched"})
        self.assertFalse(any(p["new"] for p in off["people"]))

    def test_a_folder_matching_two_profiles_is_a_conflict(self):
        a = [p for p in self.paths if self.files[p] == (0, "voice")]
        b = [p for p in self.paths if self.files[p] == (1, "voice")]
        known = [{"identity_id": "id-a", "label": "A", "vectors": {"voice": [modalities.extract_from_path("voice", a[0])]}},
                 {"identity_id": "id-b", "label": "B", "vectors": {"voice": [modalities.extract_from_path("voice", b[0])]}}]
        mixed = tempfile.mkdtemp(dir=self.tmp.name)
        links = []
        for i, src in enumerate([a[1], b[1]]):
            dst = os.path.join(mixed, f"v{i}.wav")
            with open(src, "rb") as s, open(dst, "wb") as d:
                d.write(s.read())
            links.append(dst)
        result = ap.plan(links, known, group_by_folder=True)
        self.assertEqual({r["decision"] for r in result["rows"]}, {"conflict"})
        self.assertEqual(result["people"], [])

    def test_unreadable_files_are_reported(self):
        bad = os.path.join(self.tmp.name, "broken.pgm")
        with open(bad, "wb") as handle:
            handle.write(b"P5\n2 2\n255\n")
        note = os.path.join(self.tmp.name, "notes.txt")
        open(note, "w").close()
        rows = {r["path"]: r for r in ap.plan([bad, note])["rows"]}
        self.assertEqual(rows[bad]["decision"], "unreadable")
        self.assertIn("not a photo", rows[note]["reason"])

    def test_apply_enrols_new_and_adds_missing_but_never_rewrites(self):
        plan_result = {"people": [
            {"identity_id": "auto-0001", "label": "Profile 1", "new": True,
             "files": {"face": [f"f{i}.pgm" for i in range(7)]}},
            {"identity_id": "id-a", "label": "A", "new": False, "files": {"face": ["x.pgm"], "voice": ["y.wav"]}},
        ], "rows": []}
        records = [{"identity_id": "id-a", "label": "A", "templates": {"face": {"sealed": 1}}}]
        saved, enrolled = [], []
        store = mock.Mock(save=lambda r: saved.append(r))

        def fake_identity(identity_id, label, key, sources):
            enrolled.append((identity_id, {m: len(p) for m, p in sources.items()}))
            return {"identity_id": identity_id, "label": label, "templates": dict.fromkeys(sources, {})}

        def fake_modality(record, modality, paths, key):
            enrolled.append((record["identity_id"], modality))
            return dict(record, templates=dict(record["templates"], **{modality: {"new": 1}}))
        with mock.patch.object(ap.enrollment, "enroll_identity", fake_identity), \
                mock.patch.object(ap.enrollment, "enroll_modality", fake_modality):
            lines = ap.apply(plan_result, store, b"k" * 32, records)
        self.assertIn(("auto-0001", {"face": 5}), enrolled)                 # at most MAX_CAPTURES
        self.assertIn(("id-a", "voice"), enrolled)
        self.assertNotIn(("id-a", "face"), enrolled)                        # existing template untouched
        self.assertEqual(saved[-1]["templates"]["face"], {"sealed": 1})
        self.assertTrue(any("added voice" in line for line in lines))

    def test_auto_ids(self):
        self.assertTrue(ap.is_auto("auto-0003"))
        self.assertFalse(ap.is_auto("jason"))


if __name__ == "__main__":
    unittest.main()
