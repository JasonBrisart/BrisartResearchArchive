"""
File: biometrics/tests/test_record_modalities.py

Purpose
-------
Tests for the sensor and behaviour modalities added in 1.12.0 -- signature,
keystroke, DNA, saliva and breath -- and for the CSV reader they share: one
person matches across re-captures, different people do not, the checks each
modality exists for hold (a traced signature, different typed text, a
mismatched DNA locus, a different sensor array), and malformed files are
refused with a message naming the problem.

Verifies: biometrics/codecs/text_tables.py,
biometrics/features/signature_features.py,
biometrics/features/keystroke_features.py,
biometrics/features/dna_features.py,
biometrics/features/saliva_features.py,
biometrics/features/breath_features.py,
biometrics/samples/record_samples.py.
Contains 30 test case(s) across 6 TestCase class(es), on a shared
temporary-folder base class.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.text_tables
- biometrics.engine.modalities (default thresholds)
- the five feature modules above
- biometrics.samples.record_samples (synthetic recordings)
Standard library: pathlib, tempfile, unittest.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
Recordings are written to a temporary folder and read back through each
module's extract_from_file(), so the file formats are exercised too.

Edge cases
----------
TextTableTests: size limit, non-UTF-8, byte-order mark, ragged rows,
non-numbers and NaN.
SignatureTests: re-capture matches; another signer and a traced forgery
(same shape, another pace) do not; a recording without pressure works; too
few points are refused.
KeystrokeTests: re-typing matches; another typist does not; different text
scores 0.0; a long pause is refused; key names are stable.
DnaTests: a re-test with untyped loci matches exactly; another person does
not; one differing locus in 20 is accepted, two are not; a sex-marker
mismatch caps the score; locus aliases; malformed profiles are refused.
SalivaTests: re-capture matches; another person does not; an added
background barely changes the score; a short range is refused.
BreathTests: re-capture matches; another person does not; a stronger breath
scores the same; a different sensor array scores 0.0; no response is
refused.

Known limitations
-----------------
- Synthetic recordings only; passing says the pipeline works as designed,
  not that saliva or breath can identify real people.

Examples
--------
::

    python -m unittest biometrics.tests.test_record_modalities -v
"""

import tempfile
import unittest
from pathlib import Path

from biometrics.codecs import text_tables
from biometrics.engine import modalities
from biometrics.features import (
    breath_features,
    dna_features,
    keystroke_features,
    saliva_features,
    signature_features,
)
from biometrics.samples import record_samples


class _Folder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    @classmethod
    def write(cls, name, text):
        path = cls.folder / name
        path.write_text(text, encoding="utf-8")
        return path


class TextTableTests(_Folder):
    def test_a_file_over_the_limit_is_refused(self):
        path = self.write("big.csv", "a,b\n" + "1,2\n" * 100)
        with self.assertRaises(text_tables.TextTableError):
            text_tables.read_table(path, 50, "test")

    def test_non_utf8_is_refused(self):
        path = self.folder / "latin.csv"
        path.write_bytes(b"a,b\n\xff,1\n")
        with self.assertRaises(text_tables.TextTableError):
            text_tables.read_table(path, 1000, "test")

    def test_byte_order_mark_comments_and_blank_lines_are_skipped(self):
        path = self.folder / "bom.csv"
        path.write_bytes("\ufeff# note\n\nX, Y\n1, 2\n".encode("utf-8"))
        header, rows = text_tables.read_table(path, 1000, "test")
        self.assertEqual(header, ["x", "y"])
        self.assertEqual(rows, [(4, ["1", "2"])])

    def test_a_ragged_row_names_its_line(self):
        with self.assertRaisesRegex(text_tables.TextTableError, "line 3"):
            text_tables.parse_table("a,b\n1,2\n3\n", "test")

    def test_non_numbers_and_nan_are_refused(self):
        for cell in ("abc", "nan", "inf"):
            with self.subTest(cell=cell), self.assertRaises(text_tables.TextTableError):
                text_tables.number(cell, 7, "test")


class SignatureTests(_Folder):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        read = lambda name, text: signature_features.extract_from_file(cls.write(name, text))  # noqa: E731
        cls.alice = read("a0.csv", record_samples.generate_signature_rows("alice", 0))
        cls.alice_again = read("a1.csv", record_samples.generate_signature_rows("alice", 1))
        cls.bob = read("b1.csv", record_samples.generate_signature_rows("bob", 1))
        cls.traced = read("f1.csv", record_samples.generate_signature_rows("alice", 1, timing_seed="mallory"))
        cls.threshold = modalities.default_threshold("signature")

    def test_a_recapture_matches(self):
        self.assertGreaterEqual(signature_features.compare(self.alice, self.alice_again), self.threshold)

    def test_another_signer_does_not_match(self):
        self.assertLess(signature_features.compare(self.alice, self.bob), self.threshold)

    def test_a_traced_signature_at_another_pace_does_not_match(self):
        self.assertLess(signature_features.compare(self.alice, self.traced), self.threshold)

    def test_a_recording_without_pressure_is_accepted(self):
        lines = record_samples.generate_signature_rows("alice", 0).splitlines()
        stripped = ["t_ms,x,y"] + [",".join(line.split(",")[:3]) for line in lines[1:]
                                   if not line.endswith(",0")]
        vector = signature_features.extract_from_file(self.write("np.csv", "\n".join(stripped)))
        self.assertEqual(len(vector), signature_features.FEATURE_VECTOR_LENGTH)

    def test_too_few_points_are_refused(self):
        with self.assertRaises(signature_features.SignatureFeatureError):
            signature_features.extract_from_points([(i * 10, i, i, 0.5) for i in range(5)])


class KeystrokeTests(_Folder):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        read = lambda name, text: keystroke_features.extract_from_file(cls.write(name, text))  # noqa: E731
        cls.alice = read("a0.csv", record_samples.generate_keystroke_rows("alice", 0))
        cls.alice_again = read("a1.csv", record_samples.generate_keystroke_rows("alice", 1))
        cls.bob = read("b1.csv", record_samples.generate_keystroke_rows("bob", 1))
        cls.other_text = read("t1.csv", record_samples.generate_keystroke_rows("alice", 1, phrase="brisart identity tooLs"))
        cls.threshold = modalities.default_threshold("keystroke")

    def test_retyping_matches(self):
        self.assertGreaterEqual(keystroke_features.compare(self.alice, self.alice_again), self.threshold)

    def test_another_typist_does_not_match(self):
        self.assertLess(keystroke_features.compare(self.alice, self.bob), self.threshold)

    def test_different_text_scores_zero(self):
        self.assertEqual(keystroke_features.compare(self.alice, self.other_text), 0.0)

    def test_a_long_pause_is_refused(self):
        events = [(c, i * 200.0, i * 200.0 + 90) for i, c in enumerate("abcdefgh")]
        events[-1] = ("h", 9000.0, 9090.0)
        with self.assertRaises(keystroke_features.KeystrokeFeatureError):
            keystroke_features.extract_from_events(events)

    def test_key_names_have_stable_codes(self):
        self.assertEqual(keystroke_features.key_code("a"), 97.0)
        self.assertEqual(keystroke_features.key_code("Space"), keystroke_features.key_code("space"))
        self.assertGreater(keystroke_features.key_code("space"), 0x10FFFF)


_PROFILE = "\n".join(["locus,allele_1,allele_2"] + [
    f"{locus},{10 + i % 7},{12 + i % 5}" for i, locus in enumerate(dna_features.AUTOSOMAL[:20])
] + ["Amelogenin,X,Y"]) + "\n"


class DnaTests(_Folder):
    def _template(self, text):
        return dna_features.extract_from_text(text)

    def test_a_retest_with_untyped_loci_matches_exactly(self):
        a = dna_features.extract_from_file(self.write("a0.csv", record_samples.generate_dna_profile("alice", 0)))
        b = dna_features.extract_from_file(self.write("a1.csv", record_samples.generate_dna_profile("alice", 1)))
        self.assertEqual(dna_features.compare(a, b), 1.0)
        self.assertLess(dna_features.locus_comparison(a, b)["compared"], len(dna_features.AUTOSOMAL))

    def test_another_person_does_not_match(self):
        a = self._template(record_samples.generate_dna_profile("alice", 0))
        b = self._template(record_samples.generate_dna_profile("bob", 0))
        self.assertLess(dna_features.compare(a, b), modalities.default_threshold("dna"))

    def test_one_differing_locus_in_twenty_is_tolerated_and_two_are_not(self):
        base = self._template(_PROFILE)
        one = self._template(_PROFILE.replace("CSF1PO,10,12", "CSF1PO,10,13"))
        two = self._template(_PROFILE.replace("CSF1PO,10,12", "CSF1PO,10,13")
                             .replace("D3S1358,11,13", "D3S1358,11,14"))
        threshold = modalities.default_threshold("dna")
        self.assertGreaterEqual(dna_features.compare(base, one), threshold)
        self.assertLess(dna_features.compare(base, two), threshold)

    def test_a_sex_marker_mismatch_caps_the_score(self):
        a = self._template(_PROFILE)
        b = self._template(_PROFILE.replace("Amelogenin,X,Y", "Amelogenin,X,X"))
        self.assertEqual(dna_features.compare(a, b), dna_features.SEX_MISMATCH_CAP)

    def test_locus_aliases_and_homozygous_lines(self):
        text = _PROFILE.replace("Amelogenin,X,Y", "AMEL,X,Y") + "Penta D,9.3,\n"
        genotypes = dna_features.parse_profile(text)
        self.assertEqual(genotypes["PENTAD"], (9.3, 9.3))
        self.assertEqual(genotypes["AMELOGENIN"], (1.0, 2.0))

    def test_malformed_profiles_are_refused(self):
        cases = {
            "wrong header": _PROFILE.replace("locus,allele_1,allele_2", "name,a,b"),
            "unknown locus": _PROFILE + "D99S999,1,2\n",
            "repeated locus": _PROFILE + "CSF1PO,10,12\n",
            "bad allele": _PROFILE.replace("CSF1PO,10,12", "CSF1PO,10,X"),
            "too few loci": "locus,allele_1,allele_2\nCSF1PO,10,12\nTPOX,8,9\n",
        }
        for label, text in cases.items():
            with self.subTest(label), self.assertRaises(ValueError):
                dna_features.extract_from_text(text)


class SalivaTests(_Folder):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        read = lambda name, text: saliva_features.extract_from_file(cls.write(name, text))  # noqa: E731
        cls.alice_text = record_samples.generate_saliva_spectrum("alice", 0)
        cls.alice = read("a0.csv", cls.alice_text)
        cls.alice_again = read("a1.csv", record_samples.generate_saliva_spectrum("alice", 1))
        cls.bob = read("b1.csv", record_samples.generate_saliva_spectrum("bob", 1))
        cls.threshold = modalities.default_threshold("saliva")

    def test_a_recapture_matches(self):
        self.assertGreaterEqual(saliva_features.compare(self.alice, self.alice_again), self.threshold)

    def test_another_person_does_not_match(self):
        self.assertLess(saliva_features.compare(self.alice, self.bob), self.threshold)

    def test_an_added_background_barely_changes_the_score(self):
        points = [(float(x), float(y) + 800 + 0.5 * (float(x) - 400))
                  for x, y in (line.split(",") for line in self.alice_text.splitlines()[1:])]
        self.assertGreater(saliva_features.compare(self.alice, saliva_features.extract_from_spectrum(points)), 0.98)

    def test_a_short_range_is_refused(self):
        points = [(600.0 + i, 100.0 + (i % 7)) for i in range(400)]
        with self.assertRaises(saliva_features.SalivaFeatureError):
            saliva_features.extract_from_spectrum(points)


class BreathTests(_Folder):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        read = lambda name, text: breath_features.extract_from_file(cls.write(name, text))  # noqa: E731
        cls.alice_text = record_samples.generate_breath_trace("alice", 0)
        cls.alice = read("a0.csv", cls.alice_text)
        cls.alice_again = read("a1.csv", record_samples.generate_breath_trace("alice", 1))
        cls.bob = read("b1.csv", record_samples.generate_breath_trace("bob", 1))
        cls.threshold = modalities.default_threshold("breath")

    def _readings(self):
        header, rows = text_tables.parse_table(self.alice_text, "breath")
        return header[1:], [[float(v) for v in cells[1:]] for _line, cells in rows]

    def test_a_recapture_matches(self):
        self.assertGreaterEqual(breath_features.compare(self.alice, self.alice_again), self.threshold)

    def test_another_person_does_not_match(self):
        self.assertLess(breath_features.compare(self.alice, self.bob), self.threshold)

    def test_a_stronger_breath_scores_the_same(self):
        names, readings = self._readings()
        settle = max(3, int(len(readings) * breath_features.BASELINE_FRACTION))
        baseline = [sum(row[i] for row in readings[:settle]) / settle for i in range(len(names))]
        stronger = readings[:settle] + [[b + 1.5 * (v - b) for v, b in zip(row, baseline)]
                                        for row in readings[settle:]]
        vector = breath_features.extract_from_readings(names, stronger)
        self.assertGreater(breath_features.compare(self.alice, vector), 0.99)

    def test_a_different_sensor_array_scores_zero(self):
        names, readings = self._readings()
        renamed = breath_features.extract_from_readings([n + "_b" for n in names], readings)
        self.assertEqual(breath_features.compare(self.alice, renamed), 0.0)

    def test_no_response_is_refused(self):
        names, readings = self._readings()
        flat = [readings[0]] * len(readings)
        with self.assertRaises(breath_features.BreathFeatureError):
            breath_features.extract_from_readings(names, flat)


if __name__ == "__main__":
    unittest.main()
