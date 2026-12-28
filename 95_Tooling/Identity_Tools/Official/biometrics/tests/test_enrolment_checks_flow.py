"""
File: biometrics/tests/test_enrolment_checks_flow.py

Purpose
-------
End-to-end tests for the 1.13.0 enrolment and verification behaviour:
enrolling the three new modalities, enrolling several captures per modality,
the quality and presentation-attack checks, the combined (fusion) decision,
and the ``quality`` command.

Contains 10 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.enrollment, biometrics.engine.verification
- biometrics.app (command_quality)
- biometrics.samples.body_samples, attack_samples, record_samples
- biometrics.codecs.pgm, crypto.context, crypto.envelope (to read a sealed
  template back)
Standard library: argparse, contextlib, io, pathlib, secrets, tempfile,
unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Each class builds its own temporary folder and master key.

Edge cases
----------
NewModalityAndCaptureTests:
- Periocular, finger vein and palm vein enrol and verify; another person
  matches none of them.
- Three palm-vein captures are sealed as one vector plus two extra vectors;
  verification reports captures=3 and the best capture.
- A capture of someone else among the captures is refused, as are six
  captures.
- A template sealed without extra vectors (as 1.12.0 seals them) still
  verifies with captures=1.
CheckTests:
- A blurred capture is refused, and accepted with allow_low_quality.
- A screen replay is refused at enrolment, and accepted with
  skip_attack_check; a replayed probe scores 0 and carries the screen result.
DecisionTests:
- With a weak breath capture of someone else, "all" rejects and "fusion"
  still accepts on the strong modalities; "any" accepts an impostor whose
  only match is breath's, and "fusion" rejects them.
- The ``quality`` command exits 1 and names the problem for a blurred
  capture, and 0 for good ones.

Known limitations
-----------------
- Synthetic captures only.

Examples
--------
::

    python -m unittest biometrics.tests.test_enrolment_checks_flow -v
"""

import argparse
import contextlib
import io
import secrets
import tempfile
import unittest
from pathlib import Path

from biometrics import app
from biometrics.codecs import pgm
from biometrics.engine import enrollment, verification
from biometrics.samples import attack_samples, body_samples, record_samples
from crypto.context import template_context
from crypto.envelope import open_json, seal_json
from crypto.rng import new_generator


def _write(path, image):
    path.write_bytes(pgm.encode(image["width"], image["height"], image["pixels"]))
    return path


def _blur(image, radius=2):
    w, h, p = image["width"], image["height"], image["pixels"]
    out = bytearray(len(p))
    for y in range(h):
        for x in range(w):
            total = count = 0
            for yy in range(max(0, y - radius), min(h, y + radius + 1)):
                for xx in range(max(0, x - radius), min(w, x + radius + 1)):
                    total += p[yy * w + xx]
                    count += 1
            out[y * w + x] = total // count
    return {"width": w, "height": h, "pixels": bytes(out)}


class NewModalityAndCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls._tmp.name)
        cls.key = secrets.token_bytes(32)
        writers = {"periocular": body_samples.write_periocular_sample,
                   "finger_vein": body_samples.write_finger_vein_sample,
                   "palm_vein": body_samples.write_palm_vein_sample}
        cls.files = {}
        for modality, write in writers.items():
            for person in ("ann", "bea"):
                for capture in (0, 1, 2):
                    path = cls.folder / f"{person}_{modality}_{capture}.pgm"
                    write(path, f"flow-{person}", capture=capture)
                    cls.files[person, modality, capture] = path
        cls.record = enrollment.enroll_identity(
            "ann", "Ann", cls.key,
            {"periocular": cls.files["ann", "periocular", 0],
             "finger_vein": cls.files["ann", "finger_vein", 0],
             "palm_vein": [cls.files["ann", "palm_vein", c] for c in (0, 1, 2)]})

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _probes(self, person):
        return {m: self.files[person, m, 2] for m in ("periocular", "finger_vein", "palm_vein")}

    def test_new_modalities_enrol_and_verify(self):
        result = verification.verify_identity(self.record, self._probes("ann"), self.key)
        self.assertTrue(result["matched"], result["results"])
        other = verification.verify_identity(self.record, self._probes("bea"), self.key)
        self.assertEqual([r["modality"] for r in other["results"] if r["matched"]], [])

    def test_several_captures_are_sealed_and_searched(self):
        payload = open_json(self.key, self.record["templates"]["palm_vein"],
                            template_context("ann", "palm_vein"))
        self.assertEqual(len(payload["extra_vectors"]), 2)
        result = verification.verify_modality(self.record, "palm_vein",
                                              self.files["ann", "palm_vein", 2], self.key)
        self.assertEqual(result["captures"], 3)
        self.assertIn(result["best_capture"], (1, 2, 3))
        self.assertTrue(result["matched"])

    def test_someone_elses_capture_among_them_is_refused(self):
        record = enrollment.create_identity("mix", "Mix", self.key)
        with self.assertRaises(enrollment.EnrollmentError) as caught:
            enrollment.enroll_modality(record, "palm_vein", [
                self.files["ann", "palm_vein", 0], self.files["ann", "palm_vein", 1],
                self.files["bea", "palm_vein", 0]], self.key)
        self.assertIn("does not match any other capture", str(caught.exception))

    def test_too_many_captures_are_refused(self):
        record = enrollment.create_identity("many", "Many", self.key)
        with self.assertRaises(enrollment.EnrollmentError):
            enrollment.enroll_modality(record, "palm_vein",
                                       [self.files["ann", "palm_vein", 0]] * 6, self.key)

    def test_single_vector_template_still_verifies(self):
        payload = open_json(self.key, self.record["templates"]["palm_vein"],
                            template_context("ann", "palm_vein"))
        payload.pop("extra_vectors")
        record = dict(self.record)
        record["templates"] = dict(self.record["templates"])
        record["templates"]["palm_vein"] = seal_json(
            self.key, payload, template_context("ann", "palm_vein"), new_generator("test"))
        result = verification.verify_modality(record, "palm_vein",
                                              self.files["ann", "palm_vein", 2], self.key)
        self.assertEqual((result["captures"], result["matched"]), (1, True))


class CheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls._tmp.name)
        cls.key = secrets.token_bytes(32)
        ear = body_samples.generate_ear_pixels("checks")
        cls.good = _write(cls.folder / "ear.pgm", ear)
        cls.blurred = _write(cls.folder / "ear_blurred.pgm", _blur(ear))
        cls.replay = _write(cls.folder / "ear_replay.pgm", attack_samples.screen_replay(ear))

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_blurred_capture_is_refused_unless_allowed(self):
        with self.assertRaises(enrollment.EnrollmentError) as caught:
            enrollment.enroll_identity("b", "B", self.key, {"ear": self.blurred})
        self.assertIn("blurred", str(caught.exception))
        record = enrollment.enroll_identity("b", "B", self.key, {"ear": self.blurred},
                                            allow_low_quality=True)
        self.assertIn("ear", record["templates"])

    def test_screen_replay_is_refused_at_enrolment_and_fails_verification(self):
        with self.assertRaises(enrollment.EnrollmentError) as caught:
            enrollment.enroll_identity("r", "R", self.key, {"ear": self.replay})
        self.assertIn("screen or print pattern", str(caught.exception))
        enrollment.enroll_identity("r", "R", self.key, {"ear": self.replay},
                                   allow_low_quality=True, skip_attack_check=True)
        record = enrollment.enroll_identity("g", "G", self.key, {"ear": self.good})
        result = verification.verify_modality(record, "ear", self.replay, self.key)
        self.assertEqual((result["score"], result["matched"]), (0.0, False))
        self.assertTrue(result["presentation_attack"]["is_attack"])
        unchecked = verification.verify_modality(record, "ear", self.good, self.key)
        self.assertFalse(unchecked["presentation_attack"]["is_attack"])


class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls._tmp.name)
        cls.key = secrets.token_bytes(32)
        f = cls.folder
        body_samples.write_palm_vein_sample(f / "ann_pv.pgm", "dec-ann")
        body_samples.write_palm_vein_sample(f / "ann_pv2.pgm", "dec-ann", capture=2)
        body_samples.write_palm_vein_sample(f / "cy_pv.pgm", "dec-cy", capture=2)
        record_samples.write_dna_sample(f / "ann_dna.csv", "dec-ann")
        record_samples.write_dna_sample(f / "ann_dna2.csv", "dec-ann", capture=2)
        record_samples.write_dna_sample(f / "cy_dna.csv", "dec-cy", capture=2)
        record_samples.write_breath_sample(f / "ann_breath.csv", "dec-ann")
        record_samples.write_breath_sample(f / "ann_breath2.csv", "dec-ann", capture=2)
        record_samples.write_breath_sample(f / "cy_breath.csv", "dec-cy", capture=2)
        cls.record = enrollment.enroll_identity(
            "ann", "Ann", cls.key,
            {"palm_vein": f / "ann_pv.pgm", "dna": f / "ann_dna.csv", "breath": f / "ann_breath.csv"})

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_fusion_carries_one_failed_weak_modality(self):
        f = self.folder
        probes = {"palm_vein": f / "ann_pv2.pgm", "dna": f / "ann_dna2.csv", "breath": f / "cy_breath.csv"}
        strict = verification.verify_identity(self.record, probes, self.key)
        fused = verification.verify_identity(self.record, probes, self.key, use_fusion=True)
        self.assertEqual((strict["decision"], strict["matched"]), ("all", False))
        self.assertEqual((fused["decision"], fused["matched"]), ("fusion", True))

    def test_fusion_stops_an_impostor_that_any_match_lets_in(self):
        f = self.folder
        probes = {"palm_vein": f / "cy_pv.pgm", "dna": f / "cy_dna.csv", "breath": f / "ann_breath2.csv"}
        loose = verification.verify_identity(self.record, probes, self.key, require_all=False)
        fused = verification.verify_identity(self.record, probes, self.key, use_fusion=True)
        self.assertEqual((loose["decision"], loose["matched"]), ("any", True))
        self.assertEqual((fused["decision"], fused["matched"]), ("fusion", False))
        self.assertLess(fused["fusion"]["score"], 0)

    def test_quality_command(self):
        ear = body_samples.generate_ear_pixels("cmd")
        good = _write(self.folder / "cmd_ear.pgm", ear)
        blurred = _write(self.folder / "cmd_ear_blurred.pgm", _blur(ear))
        empty = {name: None for name, _help in app.MODALITY_OPTIONS}
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(app.command_quality(argparse.Namespace(**{**empty, "ear": [str(good)]})), 0)
            self.assertEqual(app.command_quality(argparse.Namespace(
                **{**empty, "ear": [str(good), str(blurred)]})), 1)
        self.assertIn("blurred", printed.getvalue())


if __name__ == "__main__":
    unittest.main()
