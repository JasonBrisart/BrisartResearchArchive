"""
Brisart Research Archive -- Identity Tools: tests for the catalogue and the experimental readers.

Purpose
-------
Checks the thirty-one experimental modalities (thirty added in 1.51.0, chewing in
1.52.0) end to end:
every reader turns its synthetic capture into a template of the registered
length, a template matches itself, re-captures of one synthetic person score
above other people on average (and strictly, for the readers that separate
synthetic people cleanly), the fourteen clean readers enrol, verify and
reject through the real enrolment pipeline, the quality gates accept their
captures, bad files are refused with a clear error, folder names are sorted
to them, and the catalogue filters and sorts as Live View and the enroll
dialog show it.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.catalogue, modalities, enrollment,
verification, auto_profiles; biometrics.features.capture_quality and the
experimental readers; biometrics.samples.experimental_samples.

Settings / parameters
---------------------
- WEAK -- readers that do not yet separate synthetic people (eye_movement).
- APART_MOSTLY -- readers that separate them most of the time but not always
  (chewing); their error rate is bounded instead of required to be zero.
- CLEAN -- readers whose lowest genuine score is above their highest
  impostor score on the calibration people; held to that on the test people.

Edge cases
----------
Flat and tiny pictures, non-numeric and short CSV recordings, clips that are
too short, unknown filter choices.

Known limitations
-----------------
- Synthetic people only: passing says the readers keep drawn patterns apart,
  not that they keep real people apart.
- Takes about half a minute, mostly decoding the synthetic clips.
- The enrol-and-verify test seals templates, so it is skipped when the
  97_Encryption folder is not beside this one.

Examples
--------
python -m unittest biometrics.tests.test_experimental_modalities
"""

import secrets
import tempfile
import unittest
from pathlib import Path

from biometrics.codecs import pgm, video
from biometrics.engine import auto_profiles, catalogue, enrollment, modalities, verification
from biometrics.features import capture_quality, experimental_image_features, experimental_signal_features
from biometrics.samples import experimental_samples
from crypto import encryption
from crypto.errors import EncryptionNotFoundError

CLEAN = ("bioimpedance", "dental", "dorsal_hand_vein", "eyebrow_shape", "footprint", "grip_pressure",
         "posture", "pulse_wave", "retina", "sclera_vein", "toe_print", "tongue_print", "touch_dynamics",
         "wrist_vein")
# Does not yet tell synthetic people apart (equal error about 46% on the
# calibration people); registered so labs can record and improve it.
WEAK = ("eye_movement",)
# Reads people apart most of the time, not always: 16 synthetic people with 2
# captures each gave 0 false rejects of 16 and 28 false accepts of 480 (5.8%)
# at its threshold, and other draws of people gave 0% to 13%. Its error rate
# is checked against a bound (test_chewing_error_rates_stay_bounded) instead
# of the all-clear the CLEAN readers must give.
APART_MOSTLY = ("chewing",)
PEOPLE, CAPTURES = 3, 2


def _encryption_present() -> bool:
    try:
        encryption.require()
    except EncryptionNotFoundError:
        return False
    return True


class CatalogueTests(unittest.TestCase):
    def test_catalogue_and_registry_name_the_same_50(self):
        self.assertEqual(len(catalogue.ENTRIES), 50)
        self.assertEqual(sorted(catalogue.ENTRIES), modalities.supported_modalities())
        self.assertEqual(len(catalogue.experimental()), 31)
        self.assertTrue(all(modalities.is_experimental(m) for m in catalogue.experimental()))
        self.assertFalse(modalities.is_experimental("face"))

    def test_every_area_and_kind_is_used(self):
        self.assertEqual({e.category for e in catalogue.ENTRIES.values()}, set(catalogue.CATEGORIES))
        self.assertEqual({e.kind for e in catalogue.ENTRIES.values()}, set(catalogue.KINDS))

    def test_show_filters(self):
        self.assertEqual(sorted(catalogue.view(show="camera")),
                         ["ear", "face", "hand_geometry", "iris", "palmprint", "periocular"])
        self.assertEqual(len(catalogue.view(show="device")), 44)
        self.assertEqual(len(catalogue.view(show="experimental")), 31)
        self.assertEqual(len(catalogue.view(show="established")), 19)
        self.assertEqual(sorted(catalogue.view(show="sound")), ["ear_echo", "heart_sound", "voice"])
        self.assertEqual(catalogue.view(category="Feet", sort="name"), ["footprint", "toe_print"])
        self.assertEqual(catalogue.view(show="recording", text="PULSE"), ["pulse_wave"])
        self.assertEqual(catalogue.view(text="nothing like this"), [])

    def test_sorting_and_headings(self):
        by_name = catalogue.view(sort="name")
        labels = [catalogue.label(m).lower() for m in by_name]
        self.assertEqual(labels, sorted(labels))
        self.assertEqual(catalogue.grouped(by_name, "name"), [("", by_name)])
        by_area = catalogue.grouped(catalogue.view(), "category")
        self.assertEqual([h for h, _ in by_area], list(catalogue.CATEGORIES))
        established_first = catalogue.view(sort="status")
        self.assertTrue(all(not modalities.is_experimental(m) for m in established_first[:19]))
        self.assertEqual([h for h, _ in catalogue.grouped(catalogue.view(sort="kind"), "kind")],
                         list(catalogue.KINDS.values()))

    def test_unknown_choices_are_refused(self):
        for bad in ({"show": "x"}, {"sort": "x"}, {"category": "Wings"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                catalogue.view(**bad)


class ReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        folder = Path(cls._tmp.name)
        cls.paths, cls.vectors = {}, {}
        for modality, (suffix, write) in experimental_samples.WRITERS.items():
            for person in range(PEOPLE):
                for capture in range(CAPTURES):
                    path = folder / f"{modality}-{person}-{capture}{suffix}"
                    write(path, f"test-{person}", capture)
                    cls.paths[modality, person, capture] = path
                    cls.vectors[modality, person, capture] = modalities.extract_from_path(modality, path)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _scores(self, modality):
        v = self.vectors
        genuine = [modalities.compare(modality, v[modality, p, 0], v[modality, p, 1]) for p in range(PEOPLE)]
        impostor = [modalities.compare(modality, v[modality, p, a], v[modality, q, b])
                    for p in range(PEOPLE) for q in range(p + 1, PEOPLE) for a in range(CAPTURES)
                    for b in range(CAPTURES)]
        return genuine, impostor

    def test_templates_have_the_registered_length_and_match_themselves(self):
        for modality in catalogue.experimental():
            with self.subTest(modality=modality):
                vector = self.vectors[modality, 0, 0]
                self.assertEqual(len(vector), modalities.vector_length(modality))
                self.assertGreater(modalities.compare(modality, vector, vector), 0.99)
                if modality != "body_odor":       # the breath reader it shares raises instead
                    self.assertEqual(modalities.compare(modality, vector, vector[:-1]), 0.0)

    def test_the_same_person_scores_above_others_on_average(self):
        for modality in catalogue.experimental():
            if modality in WEAK:
                continue
            with self.subTest(modality=modality):
                genuine, impostor = self._scores(modality)
                self.assertGreater(sum(genuine) / len(genuine), sum(impostor) / len(impostor))

    def test_clean_readers_keep_people_apart(self):
        for modality in CLEAN:
            with self.subTest(modality=modality):
                genuine, impostor = self._scores(modality)
                self.assertGreater(min(genuine), max(impostor))
                self.assertGreaterEqual(min(genuine), modalities.default_threshold(modality))
                self.assertLess(max(impostor), modalities.default_threshold(modality))

    def test_chewing_error_rates_stay_bounded(self):
        # 1.52.0 listed chewing among the readers that never make an error, from a
        # small sample; with the full pipeline's test people two of them scored
        # 0.895 against each other, above its 0.86 threshold. Guard the real rate.
        modality, threshold = "chewing", modalities.default_threshold("chewing")
        suffix, write = experimental_samples.WRITERS[modality]
        people, vectors = 16, {}
        for person in range(people):
            for capture in range(2):
                path = Path(self._tmp.name) / f"study-{person}-{capture}{suffix}"
                write(path, f"study-{person}", capture)
                vectors[person, capture] = modalities.extract_from_path(modality, path)
        genuine = [modalities.compare(modality, vectors[p, 0], vectors[p, 1]) for p in range(people)]
        impostor = [modalities.compare(modality, vectors[p, a], vectors[q, b]) for p in range(people)
                    for q in range(p + 1, people) for a in range(2) for b in range(2)]
        self.assertLessEqual(sum(1 for s in genuine if s < threshold) / len(genuine), 0.15)
        self.assertLessEqual(sum(1 for s in impostor if s >= threshold) / len(impostor), 0.10)
        self.assertGreater(sum(genuine) / len(genuine), sum(impostor) / len(impostor) + 0.15)

    def test_quality_gates_accept_the_captures(self):
        for modality in catalogue.experimental():
            if catalogue.ENTRIES[modality].kind == "recording":
                continue
            with self.subTest(modality=modality):
                report = capture_quality.assess(modality, self.paths[modality, 0, 0])
                self.assertTrue(report["checked"])
                self.assertEqual(report["problems"], [])

    @unittest.skipUnless(_encryption_present(), "needs the 97_Encryption folder beside this one")
    def test_enrol_verify_and_reject_through_the_pipeline(self):
        key = secrets.token_bytes(32)
        record = enrollment.enroll_identity("p0", "Person 0", key,
                                            {m: self.paths[m, 0, 0] for m in CLEAN})
        again = verification.verify_identity(record, {m: self.paths[m, 0, 1] for m in CLEAN}, key)
        self.assertEqual([r["modality"] for r in again["results"] if not r["matched"]], [])
        other = verification.verify_identity(record, {m: self.paths[m, 1, 1] for m in CLEAN}, key)
        self.assertEqual([r["modality"] for r in other["results"] if r["matched"]], [])


class BadInputTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_flat_and_tiny_pictures(self):
        flat, tiny = self.folder / "flat.pgm", self.folder / "tiny.pgm"
        pgm.write_pgm(flat, 64, 64, bytes([90]) * 4096)
        pgm.write_pgm(tiny, 10, 10, bytes(range(100)))
        for path in (flat, tiny):
            with self.subTest(path=path.name), self.assertRaises(experimental_image_features.ExperimentalImageError):
                modalities.extract_from_path("toe_print", path)
        with self.assertRaises(experimental_image_features.ExperimentalImageError):
            modalities.extract_from_path("body_shape", flat)

    def test_bad_recordings(self):
        cases = {"text.csv": "time_s,value\n0,1\n0.01,abc\n", "short.csv": "time_s,value\n0,1\n0.01,2\n",
                 "backwards.csv": "time_s,value\n" + "".join(f"{1 - i / 100},{i % 7}\n" for i in range(64)),
                 "empty.csv": ""}
        for name, text in cases.items():
            path = self.folder / name
            path.write_text(text)
            with self.subTest(name=name), self.assertRaises(experimental_signal_features.ExperimentalSignalError):
                modalities.extract_from_path("pulse_wave", path)

    def test_short_clip(self):
        path = self.folder / "short.brvid"
        video.write_video(path, 32, 24, 10, [bytes([n * 10] * 768) for n in range(12)])
        with self.assertRaises(experimental_signal_features.ExperimentalSignalError):
            modalities.extract_from_path("blink_pattern", path)


class FolderSortingTests(unittest.TestCase):
    def test_names_choose_the_experimental_modality_of_the_right_kind(self):
        cases = {"lab/toe prints/a.png": "toe_print", "lab/heart.wav": "heart_sound", "lab/heart.csv": "ecg",
                 "lab/eeg.csv": "brainwave", "lab/lips.brvid": "lip_motion", "lab/pulse.csv": "pulse_wave",
                 "lab/pulse.brvid": "face_blood_flow", "lab/fingerprint.png": "fingerprint",
                 "lab/eye.png": "iris", "lab/mouse.csv": "mouse_dynamics"}
        for path, modality in cases.items():
            with self.subTest(path=path):
                self.assertEqual(auto_profiles.modality_for(path), modality)


if __name__ == "__main__":
    unittest.main()

