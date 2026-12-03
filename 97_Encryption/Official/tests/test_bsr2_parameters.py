"""
File: tests/test_bsr2_parameters.py

Purpose
-------
Prove that the fixed parameters embedded in brisart_security/primitives.py are
exactly what tools/generate_bsr2_parameters.py derives from the public seed,
and that their shapes (counts, uniqueness, rotation bounds, permutation) hold.

Communication / relationships
-----------------------------
Imports the parameter tables from brisart_security/primitives.py and
``PARAMETER_SEED``/``generate_parameters`` from tools/generate_bsr2_parameters.py
(loaded by its path, so no other installed module called ``tools`` can stand in
for it).

Settings / parameters
---------------------
None; every expectation comes from the generator or the embedded tables.

Edge cases
----------
Checks the seed text itself, not only the derived values, so a seed edit that
happens to keep a constant cannot slip through.

Known limitations
-----------------
Consistency only. Nothing here measures cryptographic quality.

Examples
--------
    python -m unittest discover -s tests -p test_bsr2_parameters.py -v
"""
import importlib.util
import unittest
from pathlib import Path

from brisart_security.primitives import (
    BSR2_PARAMETER_SEED,
    INITIAL_STATE_CONSTANT,
    LANE_INDEX_CONSTANT,
    ROTATIONS,
    ROUND_CONSTANTS,
    ROUND_INDEX_CONSTANT,
    WORD_PERMUTATION,
)

_GENERATOR_PATH = Path(__file__).resolve().parents[1] / "tools" / "generate_bsr2_parameters.py"
_SPEC = importlib.util.spec_from_file_location("generate_bsr2_parameters", _GENERATOR_PATH)
_GENERATOR = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_GENERATOR)
PARAMETER_SEED = _GENERATOR.PARAMETER_SEED
generate_parameters = _GENERATOR.generate_parameters


class BSR2ParameterTests(unittest.TestCase):
    def test_public_seed_matches(self) -> None:
        self.assertEqual(BSR2_PARAMETER_SEED, PARAMETER_SEED.decode("ascii"))

    def test_generated_parameters_match_embedded_values(self) -> None:
        parameters = generate_parameters()
        structural = parameters["structural_constants"]
        self.assertEqual(tuple(parameters["round_constants"]), ROUND_CONSTANTS)
        self.assertEqual(tuple(parameters["rotations"]), ROTATIONS)
        self.assertEqual(tuple(parameters["word_permutation"]), WORD_PERMUTATION)
        self.assertEqual(structural[0], ROUND_INDEX_CONSTANT)
        self.assertEqual(structural[1], LANE_INDEX_CONSTANT)
        self.assertEqual(structural[2], INITIAL_STATE_CONSTANT)

    def test_parameter_shapes(self) -> None:
        self.assertEqual(len(ROUND_CONSTANTS), 24)
        self.assertEqual(len(set(ROUND_CONSTANTS)), 24)
        self.assertTrue(all(value != 0 for value in ROUND_CONSTANTS))
        self.assertEqual(len(ROTATIONS), 8)
        self.assertEqual(len(set(ROTATIONS)), 8)
        self.assertTrue(all(1 <= value <= 63 for value in ROTATIONS))
        self.assertEqual(sorted(WORD_PERMUTATION), list(range(16)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
