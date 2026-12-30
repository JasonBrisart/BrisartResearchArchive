"""
File: biometrics/tests/test_auto_profiles.py

Purpose
-------
Tests automatic profiles with several people: unlabelled, shuffled photos,
voice recordings and video clips of synthetic people are sorted into one
profile per person; files of enrolled people are filed under their
profiles; unknown people get new numbered profiles only when automatic
profile making is on; folders, including modality sub-folders, link a
person's photo, voice, video, iris and fingerprint captures; the modality
of a file comes from its suffix and name; and apply() enrols new profiles,
adds missing modalities, strengthens existing templates only when asked
and never touches a profile whose storing is off.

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
Unreadable and unknown files, a CSV without a modality word, modality words
that name another kind of file, automatic profiles off, a folder matching two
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
        unnamed = os.path.join(self.tmp.name, "readings.csv")
        open(unnamed, "w").close()
        self.assertIn("modality in its file or folder name", ap.plan([unnamed])["rows"][0]["reason"])

    def _apply(self, **options):
        plan_result = {"people": [
            {"identity_id": "auto-0001", "label": "Profile 1", "new": True,
             "files": {"face": [f"f{i}.pgm" for i in range(7)]}},
            {"identity_id": "id-a", "label": "A", "new": False, "files": {"face": ["x.pgm"], "voice": ["y.wav"]}},
        ], "rows": []}
        records = [{"identity_id": "id-a", "label": "A", "templates": {"face": {"sealed": 1}}}]
        saved, calls = [], []
        store = mock.Mock(save=lambda r: saved.append(r))

        def fake_identity(identity_id, label, key, sources, **checks):
            calls.append((identity_id, {m: len(p) for m, p in sources.items()}))
            return {"identity_id": identity_id, "label": label, "templates": dict.fromkeys(sources, {})}

        def fake_modality(record, modality, paths, key, **checks):
            calls.append((record["identity_id"], modality))
            return dict(record, templates=dict(record["templates"], **{modality: {"new": 1}}))

        def fake_add(record, modality, paths, key, **checks):
            calls.append((record["identity_id"], "strengthen", modality))
            return dict(record, templates=dict(record["templates"], **{modality: {"stronger": 1}})), 1, []
        with mock.patch.object(ap.enrollment, "enroll_identity", fake_identity), \
                mock.patch.object(ap.enrollment, "enroll_modality", fake_modality), \
                mock.patch.object(ap.enrollment, "add_captures", fake_add):
            lines = ap.apply(plan_result, store, b"k" * 32, records, **options)
        return calls, saved, lines

    def test_apply_enrols_new_and_adds_missing_without_strengthening(self):
        calls, saved, lines = self._apply()
        self.assertIn(("auto-0001", {"face": 5}), calls)                    # at most MAX_CAPTURES
        self.assertIn(("id-a", "voice"), calls)
        self.assertNotIn(("id-a", "strengthen", "face"), calls)             # existing template untouched
        self.assertEqual(saved[-1]["templates"]["face"], {"sealed": 1})
        self.assertTrue(any("added voice" in line for line in lines))

    def test_apply_strengthens_when_asked(self):
        calls, saved, lines = self._apply(strengthen=True)
        self.assertIn(("id-a", "strengthen", "face"), calls)
        self.assertEqual(saved[-1]["templates"]["face"], {"stronger": 1})
        self.assertTrue(any("strengthened with 1 face" in line for line in lines))

    def test_a_paused_profile_gets_nothing(self):
        calls, saved, lines = self._apply(strengthen=True, paused=["id-a"])
        self.assertFalse([c for c in calls if c[0] == "id-a"])
        self.assertEqual([r["identity_id"] for r in saved], ["auto-0001"])
        self.assertTrue(any("storing is off" in line for line in lines))

    def test_modality_from_suffix_and_names(self):
        cases = {"x/p/a.png": "face", "x/Ana/iris/1.png": "iris", "x/Ana/eyes/1.bmp": "iris",
                 "x/Ana/fingerprints/r1.pgm": "fingerprint", "x/Ana/Palm Vein/1.png": "palm_vein",
                 "x/finger_vein_3.png": "finger_vein", "x/Ana/hands/1.pgm": "hand_geometry",
                 "x/Ana/voice/1.wav": "voice", "x/eyes/1.wav": "voice", "x/Ana/walking.brvid": "gait",
                 "x/Ana/clip.brvid": "video", "x/Ana/keystroke.csv": "keystroke", "x/Ana/ecg/1.csv": "ecg",
                 "x/Ana/notes.csv": None, "x/Ana/notes.txt": None, "x/eyeball/1.png": "face"}
        for path, modality in cases.items():
            self.assertEqual(ap.modality_for(path), modality, path)
        self.assertEqual(ap.modality_for("x/p/a.png", "ear"), "ear")

    def test_person_folder_skips_modality_folders(self):
        root = os.path.abspath("lab")
        for path in ("lab/Ana/iris/1.png", "lab/Ana/Palm Vein/1.png", "lab/Ana/1.png"):
            self.assertEqual(ap.person_folder(path), os.path.join(root, "Ana"))

    def test_face_iris_and_fingerprint_link_through_person_folders(self):
        writers = {"face": g.write_face_capture, "iris": g.write_iris_capture,
                   "fingerprints": g.write_fingerprint_capture}
        with tempfile.TemporaryDirectory() as tmp:
            truth = {}
            for person in range(3):
                for folder, writer in writers.items():
                    os.makedirs(os.path.join(tmp, f"person{person}", folder))
                    for capture in range(3):
                        path = os.path.join(tmp, f"person{person}", folder, f"{capture}.pgm")
                        writer(path, f"link-{person}", capture)
                        truth[path] = person
            result = ap.plan(sorted(truth), create=True, group_by_folder=True)
        self.assertEqual(len(result["people"]), 3)
        for person in result["people"]:
            self.assertEqual(set(person["files"]), {"face", "iris", "fingerprint"})
            self.assertEqual(len({truth[p] for ps in person["files"].values() for p in ps}), 1)

    def test_auto_ids(self):
        self.assertTrue(ap.is_auto("auto-0003"))
        self.assertFalse(ap.is_auto("jason"))


if __name__ == "__main__":
    unittest.main()
