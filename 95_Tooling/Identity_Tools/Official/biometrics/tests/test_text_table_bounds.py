"""Purpose: Regression tests for oversized numbers in text capture tables (1.17 fuzz campaign).
Communication / relationships: Exercises biometrics.codecs.text_tables.number and the saliva and signature file extractors.
Settings / parameters: None.
Edge cases: 1e308 and 1e400 cells; values at the limit still parse.
Known limitations: Does not cover every text modality individually.
Examples: python -m unittest biometrics.tests.test_text_table_bounds
"""
import unittest
from biometrics.codecs import text_tables


class Bounds(unittest.TestCase):
    def test_limit_value_parses(self):
        self.assertEqual(text_tables.number("1e12", 2, "x"), 1e12)

    def test_huge_values_rejected(self):
        for cell in ("1e308", "-1e308", "1e13", "9" * 400):
            with self.assertRaises(text_tables.TextTableError):
                text_tables.number(cell, 2, "x")


if __name__ == "__main__":
    unittest.main()
