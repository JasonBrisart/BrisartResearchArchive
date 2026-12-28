"""
File: biometrics/tests/test_dataset.py

Purpose
-------
Tests for biometrics/samples/dataset.py and the repeat-capture generators it
relies on: the data set has the layout ``evaluate`` reads, attacks only for
camera modalities and in their own tree, a manifest that matches the files,
the same bytes for the same seed, and a checker that catches missing, changed
and escaping files; bad parameters and a non-empty folder are refused; the
fingerprint, voice and video capture generators keep one person's captures
closer together than two people's; and the ``make-dataset`` and
``check-dataset`` commands work end to end.

Contains 8 test case(s) across 3 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app
- biometrics.engine.evaluation, modalities
- biometrics.samples.dataset, sample_generator
Standard library: contextlib, io, json, os, tempfile, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
Small data sets (2 to 3 people, 2 captures) of DNA and keystroke, which
generate in milliseconds, plus ear for one camera modality with attacks.

Edge cases
----------
- A manifest path such as ``../outside`` is reported, not followed.
- people = 1, captures = 1, an unknown modality and an empty seed raise.

Known limitations
-----------------
- The separation test uses three people per generator; it guards against a
  generator that makes everyone alike, not against small accuracy changes,
  which ``benchmark`` measures.

Examples
--------
::

    python -m unittest biometrics.tests.test_dataset -v
"""

import contextlib
import io
import json
import os
import tempfile
import unittest

from biometrics import app
from biometrics.engine import evaluation, modalities
from biometrics.samples import dataset, sample_generator


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = self._tmp.name

    def test_layout_manifest_and_attacks(self):
        out = os.path.join(self.tmp, "set")
        manifest = dataset.write_dataset(out, ["dna", "ear"], people=2, captures=2, seed="t")
        self.assertTrue(os.path.isfile(os.path.join(out, "dna", "person-001", "capture-1.csv")))
        self.assertTrue(os.path.isfile(os.path.join(out, "ear", "person-002", "capture-2.pgm")))
        attack_dirs = os.listdir(os.path.join(out, "attacks"))
        self.assertEqual(attack_dirs, ["ear"])   # DNA is not a camera modality
        kinds = [f["kind"] for f in manifest["files"]]
        self.assertEqual(kinds.count("capture"), 2 * 2 * 2)
        self.assertEqual(kinds.count("screen_replay"), 2)   # one per later ear capture
        with open(os.path.join(out, dataset.MANIFEST_NAME), encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)["files"], manifest["files"])
        self.assertEqual(dataset.verify_dataset(out), [])
        report = evaluation.evaluate("dna", os.path.join(out, "dna"))
        self.assertEqual((report["subjects"], report["genuine_pairs"]), (2, 2))

    def test_same_seed_same_bytes(self):
        a = dataset.write_dataset(os.path.join(self.tmp, "a"), ["dna", "keystroke"], 2, 2, "same")
        b = dataset.write_dataset(os.path.join(self.tmp, "b"), ["dna", "keystroke"], 2, 2, "same")
        c = dataset.write_dataset(os.path.join(self.tmp, "c"), ["dna", "keystroke"], 2, 2, "other")
        hashes = lambda m: [f["sha256"] for f in m["files"]]
        self.assertEqual(hashes(a), hashes(b))
        self.assertNotEqual(hashes(a), hashes(c))

    def test_checker_reports_missing_changed_and_escaping_files(self):
        out = os.path.join(self.tmp, "set")
        dataset.write_dataset(out, ["dna"], people=2, captures=2)
        os.remove(os.path.join(out, "dna", "person-001", "capture-1.csv"))
        with open(os.path.join(out, "dna", "person-002", "capture-2.csv"), "a") as handle:
            handle.write("x")
        manifest_path = os.path.join(out, dataset.MANIFEST_NAME)
        with open(manifest_path, encoding="utf-8") as handle:
            manifest = json.load(handle)
        manifest["files"].append({"path": "../outside.csv", "sha256": "0"})
        with open(manifest_path, "w", encoding="utf-8") as handle:
            json.dump(manifest, handle)
        problems = "\n".join(dataset.verify_dataset(out))
        self.assertIn("capture-1.csv: missing", problems)
        self.assertIn("capture-2.csv: changed", problems)
        self.assertIn("leaves the data set folder", problems)
        self.assertTrue(dataset.verify_dataset(self.tmp))   # no manifest

    def test_refuses_bad_parameters_and_a_used_folder(self):
        for kwargs in ({"people": 1}, {"captures": 1}, {"modalities": ["tail"]}, {"seed": " "}):
            with self.subTest(kwargs=kwargs), self.assertRaises(dataset.DatasetError):
                dataset.write_dataset(os.path.join(self.tmp, "x"), **{"modalities": ["dna"], **kwargs})
        with open(os.path.join(self.tmp, "keep.txt"), "w") as handle:
            handle.write("lab notes")
        with self.assertRaises(dataset.DatasetError):
            dataset.write_dataset(self.tmp, ["dna"])


class CaptureGeneratorTests(unittest.TestCase):
    """Every modality has a repeat-capture generator that keeps people apart."""

    def test_every_modality_has_a_capture_writer(self):
        self.assertEqual(sorted(sample_generator.CAPTURE_FILES), modalities.supported_modalities())

    def _separation(self, modality):
        suffix, writer = sample_generator.CAPTURE_FILES[modality]
        with tempfile.TemporaryDirectory() as tmp:
            vectors = {}
            for person in range(3):
                for capture in (0, 1):
                    path = os.path.join(tmp, f"{person}-{capture}{suffix}")
                    writer(path, dataset.person_seed("sep", person), capture)
                    vectors[person, capture] = modalities.extract_from_path(modality, path)
        genuine = [modalities.compare(modality, vectors[p, 0], vectors[p, 1]) for p in range(3)]
        impostor = [modalities.compare(modality, vectors[p, 0], vectors[q, 1])
                    for p in range(3) for q in range(3) if p != q]
        return genuine, impostor

    def test_new_generators_keep_people_apart(self):
        for modality in ("fingerprint", "voice", "video"):
            with self.subTest(modality=modality):
                genuine, impostor = self._separation(modality)
                self.assertGreater(min(genuine), max(impostor))
                self.assertLess(max(impostor), modalities.default_threshold(modality))

    def test_capture_zero_differs_from_later_captures(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.wav")
            sample_generator.write_voice_capture(first, "p", 0)
            sample_generator.write_voice_capture(second, "p", 1)
            with open(first, "rb") as a, open(second, "rb") as b:
                self.assertNotEqual(a.read(), b.read())


class CommandLineTests(unittest.TestCase):
    def test_make_and_check_dataset(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "set")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                self.assertEqual(app.main(["make-dataset", out, "--modalities", "dna", "keystroke",
                                           "--people", "3", "--captures", "2"]), 0)
                self.assertEqual(app.main(["check-dataset", out]), 0)
            self.assertIn("wrote 12 captures and 0 attack images", printed.getvalue())
            self.assertIn("data set intact", printed.getvalue())
            os.remove(os.path.join(out, "dna", "person-003", "capture-2.csv"))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(app.main(["check-dataset", out]), 1)


if __name__ == "__main__":
    unittest.main()
