"""
File: biometrics/tests/test_new_modalities_flow.py

Purpose
-------
End-to-end tests for the modalities added since 1.11.0 -- iris and face, and
the nine added in 1.12.0 (ear, palmprint, hand geometry, gait, signature,
keystroke, DNA, saliva, breath): enrolment and verification through the
engine with sealed templates, the per-region face scores in a verification
result, the modality lists the identity layer and the engine keep, sample
writing for every modality, and the command line's flags.

Verifies: biometrics/engine/enrollment.py, biometrics/engine/verification.py,
biometrics/engine/modalities.py, biometrics/identity/identity_record.py,
biometrics/samples/sample_generator.py, biometrics/samples/body_samples.py,
biometrics/samples/record_samples.py, biometrics/app.py.
Contains 10 test case(s) across 4 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app (biometrics/app.py)
- biometrics.engine.enrollment / verification / modalities
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
- biometrics.samples.sample_generator (biometrics/samples/sample_generator.py)
- biometrics.samples.body_samples / record_samples (re-captures)
Standard library: argparse, pathlib, secrets, tempfile, unittest,
unittest.mock.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
Each test builds its own temporary folder and master key.

Edge cases
----------
IrisAndFaceFlowTests:
- Iris and face enrol and verify; impostor samples do not match.
- A face result carries per-region scores; an iris result carries none.
AddedModalitiesFlowTests:
- Each of the nine 1.12.0 modalities enrols from its sample file and verifies
  a re-capture of the same person; another person's files match none of them.
ModalityListTests:
- identity_record.SUPPORTED_MODALITIES equals the engine's registry.
- write_samples() writes one file per modality with the expected names, and
  refuses an unknown modality.
CommandLineTests:
- enroll and verify with no sample stop before the keyring is touched.
- Every modality has an enrol and verify flag; hand_geometry's is
  --hand-geometry, and an enrolment flag collects several captures (given
  after one flag or by repeating it).

Known limitations
-----------------
- Synthetic samples only.

Examples
--------
::

    python -m unittest biometrics.tests.test_new_modalities_flow -v
"""

import argparse
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics import app
from biometrics.engine import enrollment, modalities, verification
from biometrics.identity import identity_record
from biometrics.samples import body_samples, record_samples, sample_generator


class IrisAndFaceFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.TemporaryDirectory()
        cls.folder = Path(cls._tmp_dir.name)
        cls.master_key = secrets.token_bytes(32)
        sample_generator.write_samples(cls.folder, "alice", ["iris", "face"])
        sample_generator.write_samples(cls.folder, "bob", ["iris", "face"])
        cls.record = enrollment.enroll_identity(
            "alice", "Alice", cls.master_key,
            {"iris": cls.folder / "alice_iris.pgm", "face": cls.folder / "alice_face.pgm"},
        )

    @classmethod
    def tearDownClass(cls):
        cls._tmp_dir.cleanup()

    def _verify(self, seed):
        return verification.verify_identity(
            self.record,
            {"iris": self.folder / f"{seed}_iris.pgm", "face": self.folder / f"{seed}_face.pgm"},
            self.master_key,
        )

    def test_iris_and_face_enrol_and_verify(self):
        self.assertEqual(identity_record.enrolled_modalities(self.record), ["face", "iris"])
        self.assertTrue(self._verify("alice")["matched"])

    def test_another_persons_iris_and_face_do_not_match(self):
        result = self._verify("bob")
        self.assertFalse(result["matched"])
        self.assertTrue(all(not item["matched"] for item in result["results"]))

    def test_face_results_carry_region_scores_and_iris_results_do_not(self):
        results = {item["modality"]: item for item in self._verify("alice")["results"]}
        self.assertEqual(list(results["face"]["regions"]),
                         ["brows", "left_eye", "right_eye", "nose", "mouth"])
        self.assertNotIn("regions", results["iris"])


ADDED = ("ear", "palmprint", "hand_geometry", "gait", "signature", "keystroke",
         "dna", "saliva", "breath")
RECAPTURE_WRITERS = {
    "ear": body_samples.write_ear_sample, "palmprint": body_samples.write_palm_sample,
    "hand_geometry": body_samples.write_hand_sample, "gait": body_samples.write_gait_sample,
    "signature": record_samples.write_signature_sample,
    "keystroke": record_samples.write_keystroke_sample, "dna": record_samples.write_dna_sample,
    "saliva": record_samples.write_saliva_sample, "breath": record_samples.write_breath_sample,
}


class AddedModalitiesFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.TemporaryDirectory()
        folder = Path(cls._tmp_dir.name)
        cls.master_key = secrets.token_bytes(32)
        enrolled = dict(zip(ADDED, sample_generator.write_samples(folder, "alice", ADDED)))
        cls.bob = dict(zip(ADDED, sample_generator.write_samples(folder, "bob", ADDED)))
        cls.recapture = {}
        for modality in ADDED:
            path = folder / f"alice_again_{modality}{sample_generator.SAMPLE_FILES[modality][0]}"
            RECAPTURE_WRITERS[modality](path, "alice", capture=2)
            cls.recapture[modality] = path
        cls.record = enrollment.enroll_identity("alice", "Alice", cls.master_key, enrolled)

    @classmethod
    def tearDownClass(cls):
        cls._tmp_dir.cleanup()

    def test_every_added_modality_is_enrolled(self):
        self.assertEqual(identity_record.enrolled_modalities(self.record), sorted(ADDED))

    def test_a_recapture_of_the_same_person_matches_every_modality(self):
        result = verification.verify_identity(self.record, self.recapture, self.master_key)
        failed = [(r["modality"], round(r["score"], 3)) for r in result["results"] if not r["matched"]]
        self.assertEqual(failed, [])

    def test_another_person_matches_no_modality(self):
        result = verification.verify_identity(self.record, self.bob, self.master_key)
        accepted = [r["modality"] for r in result["results"] if r["matched"]]
        self.assertEqual(accepted, [])


class ModalityListTests(unittest.TestCase):
    def test_identity_layer_and_engine_list_the_same_modalities(self):
        self.assertEqual(sorted(identity_record.SUPPORTED_MODALITIES),
                         modalities.supported_modalities())

    def test_write_samples_writes_one_file_per_modality(self):
        with tempfile.TemporaryDirectory() as folder:
            written = sample_generator.write_samples(folder, "seed")
            self.assertEqual(
                sorted(path.name for path in written),
                ["seed_breath.csv", "seed_dna.csv", "seed_ear.pgm", "seed_ecg.csv", "seed_face.pgm",
                 "seed_finger_vein.pgm", "seed_fingerprint.pgm", "seed_gait.brvid",
                 "seed_hand_geometry.pgm", "seed_iris.pgm", "seed_keystroke.csv",
                 "seed_knuckle.pgm", "seed_palm_vein.pgm", "seed_palmprint.pgm", "seed_periocular.pgm",
                 "seed_saliva.csv", "seed_signature.csv", "seed_video.brvid", "seed_voice.wav"],
            )
            self.assertTrue(all(path.stat().st_size > 0 for path in written))
            with self.assertRaises(sample_generator.SampleGeneratorError):
                sample_generator.write_samples(folder, "seed", ["retina"])


class CommandLineTests(unittest.TestCase):
    def test_enroll_and_verify_without_a_sample_stop_before_the_keyring(self):
        empty = {name: None for name, _help in app.MODALITY_OPTIONS}
        with mock.patch.object(app, "_load_or_create_keyring",
                               side_effect=AssertionError("keyring was loaded")):
            for command, extra in ((app.command_enroll, {"label": "X"}), (app.command_verify, {})):
                with self.subTest(command=command.__name__):
                    args = argparse.Namespace(identity_id="x", allow_static=False,
                                              any_match=False, fusion=False,
                                              allow_low_quality=False, skip_attack_check=False,
                                              **extra, **empty)
                    with self.assertRaises(app.AppError) as caught:
                        command(args)
                    self.assertIn("--iris", str(caught.exception))
                    self.assertIn("--hand-geometry", str(caught.exception))

    def test_every_modality_has_enrol_and_verify_flags(self):
        parser = app.build_parser()
        self.assertEqual([name for name, _help in app.MODALITY_OPTIONS], [
            "voice", "fingerprint", "video", "iris", "face", "ear", "palmprint", "hand_geometry",
            "gait", "signature", "keystroke", "dna", "saliva", "breath",
            "periocular", "finger_vein", "palm_vein", "knuckle", "ecg"])
        self.assertEqual(sorted(name for name, _help in app.MODALITY_OPTIONS),
                         modalities.supported_modalities())
        args = parser.parse_args(["verify", "x", "--hand-geometry", "h.pgm", "--dna", "d.csv"])
        self.assertEqual((args.hand_geometry, args.dna, args.breath), ("h.pgm", "d.csv", None))
        args = parser.parse_args(["enroll", "x", "--label", "X", "--finger-vein", "a.pgm",
                                  "b.pgm", "--finger-vein", "c.pgm", "--periocular", "p.pgm"])
        self.assertEqual((args.finger_vein, args.periocular), (["a.pgm", "b.pgm", "c.pgm"], ["p.pgm"]))


if __name__ == "__main__":
    unittest.main()
