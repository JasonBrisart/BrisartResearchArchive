"""Purpose: Regression test for oversized signature samples found by the 1.17 fuzz campaign.
Communication / relationships: Exercises biometrics.features.signature_features.extract_from_points.
Settings / parameters: None.
Edge cases: 1e308 coordinates used to overflow while computing the stroke radius.
Known limitations: Covers the extractor only, not the CSV reader.
Examples: python -m unittest biometrics.tests.test_signature_bounds
"""
import unittest
from biometrics.features import signature_features as sf


class OversizedSamples(unittest.TestCase):
    def _points(self, big):
        return [(t * 10, (big if t == 5 else t), t % 7, 1.0) for t in range(40)]

    def test_huge_coordinate_is_rejected_cleanly(self):
        with self.assertRaises(sf.SignatureFeatureError):
            sf.extract_from_points(self._points(1e308))

    def test_normal_signature_still_extracts(self):
        self.assertEqual(len(sf.extract_from_points(self._points(5))), sf.FEATURE_VECTOR_LENGTH)


if __name__ == "__main__":
    unittest.main()
