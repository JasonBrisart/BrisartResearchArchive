"""
File: biometrics/tests/test_fuzzing.py

Purpose
-------
Runs biometrics/engine/fuzzing.py as a regression test: damaged input to the
fast record modalities' readers and malformed templates to every modality's
compare() must fail the ordinary way, and a deliberately broken reader must
be reported. Also checks that each mutation is reproducible from the seed
and that bad parameters are refused.

Contains 5 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.fuzzing, modalities
Standard library: random, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
40 damaged inputs per record modality and every compare(); the image, audio
and video readers are fuzzed by the ``fuzz`` command, which takes minutes.

Edge cases
----------
- A reader raising an unexpected exception type, or returning a NaN, must be
  reported.

Known limitations
-----------------
- A small, fixed sample of mutations; the CLI run is the thorough one.

Examples
--------
::

    python -m unittest biometrics.tests.test_fuzzing -v
"""

import random
import unittest
from unittest import mock

from biometrics.engine import fuzzing, modalities

RECORDS = ["dna", "keystroke", "signature", "saliva", "breath"]


class FuzzingTests(unittest.TestCase):
    def test_record_readers_survive_damaged_input(self):
        cases, findings = fuzzing.fuzz_inputs(RECORDS, iterations=40, seed="regression")
        self.assertGreater(cases, 0)
        self.assertEqual(findings, [])

    def test_every_compare_survives_malformed_templates(self):
        cases, findings = fuzzing.fuzz_compare(None, iterations=20, seed="regression")
        self.assertGreater(cases, 17 * 9)
        self.assertEqual(findings, [])

    def test_a_broken_reader_is_reported(self):
        with mock.patch.object(fuzzing.modalities, "extract_from_path", side_effect=KeyError("boom")):
            _cases, findings = fuzzing.fuzz_inputs(["dna"], iterations=3)
        self.assertTrue(findings)
        self.assertIn("KeyError", findings[0]["problem"])
        with mock.patch.object(fuzzing.modalities, "extract_from_path",
                               return_value=[float("nan")] * modalities.vector_length("dna")):
            _cases, findings = fuzzing.fuzz_inputs(["dna"], iterations=2)
        self.assertIn("non-finite", findings[0]["problem"])

    def test_mutations_are_reproducible(self):
        data = bytes(range(256)) * 4
        for name, mutate in fuzzing.MUTATIONS.items():
            with self.subTest(mutation=name):
                self.assertEqual(mutate(data, random.Random("s")), mutate(data, random.Random("s")))

    def test_bad_parameters_raise(self):
        for kwargs in ({"modality_names": ["tail"]}, {"iterations": 0}, {"iterations": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(fuzzing.FuzzError):
                fuzzing.run(**kwargs)


if __name__ == "__main__":
    unittest.main()
