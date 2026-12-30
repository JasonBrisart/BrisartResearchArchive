"""
File: biometrics/tests/test_add_captures.py

Purpose
-------
Checks enrollment.add_captures, which strengthens an enrolled template with
further captures: captures of the same person are added, someone else's
are refused, the first (enrolment) capture always stays first, the
template never holds more than MAX_CAPTURES, and a template from an older
feature version is left alone.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.enrollment, modalities,
biometrics.samples.sample_generator. Sealing is replaced by a stand-in that
passes the payload through, so these tests run without the encryption
tree. Standard library: os, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
None.

Edge cases
----------
More captures than fit; a capture of another person; an old template.

Known limitations
-----------------
- Synthetic faces only; sealing and opening are not exercised here (they
  are covered by the enrolment and verification tests).

Examples
--------
python -m unittest biometrics.tests.test_add_captures
"""
import os
import tempfile
import unittest
from unittest import mock

from biometrics.engine import enrollment, modalities
from biometrics.samples import sample_generator as g


class AddCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.paths = {}
        for person in ("ana", "ben"):
            for capture in range(7):
                path = os.path.join(cls.tmp.name, f"{person}_{capture}.pgm")
                g.write_face_capture(path, f"add-{person}", capture)
                cls.paths[(person, capture)] = path

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        patches = [mock.patch.object(enrollment, "open_json", lambda key, envelope, context: envelope),
                   mock.patch.object(enrollment, "seal_json", lambda key, payload, context, rng: payload),
                   mock.patch.object(enrollment, "new_generator", lambda label: None),
                   mock.patch.object(enrollment, "set_template",
                                     lambda record, m, env: dict(record, templates=dict(record["templates"], **{m: env})))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.anchor = modalities.extract_from_path("face", self.paths[("ana", 0)])
        self.record = {"identity_id": "ana", "label": "Ana", "templates": {"face": {
            "modality": "face", "vector": self.anchor, "template_version": modalities.template_version("face")}}}

    def test_same_person_is_added_and_the_first_capture_stays(self):
        new = [self.paths[("ana", c)] for c in range(1, 7)]
        record, added, refused = enrollment.add_captures(self.record, "face", new, b"k" * 32)
        self.assertEqual((added, refused), (6, []))
        payload = record["templates"]["face"]
        self.assertEqual(payload["vector"], self.anchor)
        self.assertEqual(len(payload["extra_vectors"]), enrollment.MAX_CAPTURES - 1)
        newest = modalities.extract_from_path("face", self.paths[("ana", 6)])
        self.assertEqual(payload["extra_vectors"][-1], newest)
        self.assertNotIn("extra_vectors", self.record["templates"]["face"])      # input not changed

    def test_someone_else_is_refused(self):
        record, added, refused = enrollment.add_captures(
            self.record, "face", [self.paths[("ben", 1)], self.paths[("ana", 1)]], b"k" * 32)
        self.assertEqual(added, 1)
        self.assertEqual(refused[0][0], self.paths[("ben", 1)])
        self.assertIn("does not match", refused[0][1])
        self.assertEqual(len(record["templates"]["face"]["extra_vectors"]), 1)

    def test_continuity_margin_admits_a_near_miss_but_not_beyond_it(self):
        threshold = modalities.default_threshold("face")
        path = self.paths[("ana", 1)]
        for score, plain, relaxed in ((threshold - 0.05, 0, 1), (threshold - 0.2, 0, 0)):
            with mock.patch.object(modalities, "compare", lambda m, a, b, s=score: s):
                self.assertEqual(enrollment.add_captures(self.record, "face", [path], b"k" * 32)[1], plain)
                self.assertEqual(enrollment.add_captures(self.record, "face", [path], b"k" * 32,
                                                         margin=enrollment.CONTINUITY_MARGIN)[1], relaxed)
        with self.assertRaises(enrollment.EnrollmentError):
            enrollment.add_captures(self.record, "face", [path], b"k" * 32, margin=0.5)

    def test_someone_else_is_still_refused_with_the_continuity_margin(self):
        _, added, refused = enrollment.add_captures(self.record, "face", [self.paths[("ben", 1)]], b"k" * 32,
                                                    margin=enrollment.CONTINUITY_MARGIN)
        self.assertEqual((added, len(refused)), (0, 1))

    def test_nothing_added_leaves_the_record_alone(self):
        record, added, _ = enrollment.add_captures(self.record, "face", [self.paths[("ben", 2)]], b"k" * 32)
        self.assertEqual(added, 0)
        self.assertIs(record, self.record)

    def test_old_template_and_missing_modality_are_refused(self):
        old = {"identity_id": "ana", "templates": {"face": dict(self.record["templates"]["face"], template_version=0)}}
        with self.assertRaises(enrollment.EnrollmentError):
            enrollment.add_captures(old, "face", [self.paths[("ana", 1)]], b"k" * 32)
        with self.assertRaises(enrollment.EnrollmentError):
            enrollment.add_captures(self.record, "voice", [self.paths[("ana", 1)]], b"k" * 32)


class MergeIdentitiesTests(unittest.TestCase):
    """One person found under two profiles: the second folds into the first."""

    def setUp(self):
        patches = [mock.patch.object(enrollment, "open_json", lambda key, envelope, context: envelope),
                   mock.patch.object(enrollment, "seal_json", lambda key, payload, context, rng: payload),
                   mock.patch.object(enrollment, "new_generator", lambda label: None),
                   mock.patch.object(enrollment, "set_template",
                                     lambda record, m, env: dict(record, templates=dict(record["templates"], **{m: env})))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    @staticmethod
    def template(modality, vector, extras=()):
        payload = {"modality": modality, "vector": vector, "template_version": modalities.template_version(modality)}
        if extras:
            payload["extra_vectors"] = list(extras)
        return payload

    def test_missing_modalities_move_and_shared_ones_keep_the_anchor(self):
        target = {"identity_id": "jason", "templates": {"face": self.template("face", [1.0], [[1.1]])}}
        source = {"identity_id": "auto-0002", "templates": {"face": self.template("face", [2.0], [[2.1], [2.2]]),
                                                           "ear": self.template("ear", [3.0])}}
        merged, moved = enrollment.merge_identities(target, source, b"k" * 32)
        self.assertEqual(sorted(moved), ["ear", "face"])
        self.assertEqual(merged["templates"]["face"]["vector"], [1.0])          # the target's anchor stays
        self.assertEqual(len(merged["templates"]["face"]["extra_vectors"]), enrollment.MAX_CAPTURES - 1)
        self.assertEqual(merged["templates"]["ear"]["vector"], [3.0])

    def test_a_template_from_another_feature_version_is_left_out(self):
        old = dict(self.template("face", [9.0]), template_version="old")
        merged, moved = enrollment.merge_identities({"identity_id": "a", "templates": {}},
                                                    {"identity_id": "b", "templates": {"face": old}}, b"k" * 32)
        self.assertEqual((moved, merged["templates"]), ([], {}))


class CaptureCountTests(unittest.TestCase):
    def test_counts_the_first_capture_and_the_extras(self):
        with mock.patch.object(enrollment, "open_json", lambda key, envelope, context: envelope):
            record = {"identity_id": "a", "templates": {"face": {"vector": [1], "extra_vectors": [[2], [3]]}}}
            self.assertEqual(enrollment.capture_count(record, "face", b"k"), 3)
            self.assertEqual(enrollment.capture_count(record, "iris", b"k"), 0)


if __name__ == "__main__":
    unittest.main()
