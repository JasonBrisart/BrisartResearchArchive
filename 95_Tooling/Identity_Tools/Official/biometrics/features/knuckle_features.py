"""
File: biometrics/features/knuckle_features.py

Purpose
-------
Finger-knuckle-print recognition: the pattern of creases on the back of a
finger's middle joint. The creases form before birth, differ between people
(and between a person's own fingers), sit on the side of the hand nobody
touches surfaces with, so they do not wear like fingerprints, and can be
photographed without contact by an ordinary or near-infrared camera.

Knuckle creases are line patterns, the same kind of evidence as palm lines,
so the template is the competitive orientation code palmprint uses (the
strongest of six line orientations in each cell, with a mask of cells that
show a clear line), and compare() is its shift-tolerant angular distance;
that pairing is the standard approach for knuckle prints in the research
literature. This file owns the knuckle-specific parts: the expected crop,
contrast and crease checks, error messages and documentation.

Public interface:
- class KnuckleFeatureError(ValueError) -- An image or template cannot be processed.
- extract_from_pixels(width, height, pixels) -- Template from grayscale pixels.
- extract_from_image(path) -- Decode an image with image_loader and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- FEATURE_VECTOR_LENGTH -- The same layout as palmprint (codes, then mask).

Communication / relationships
-----------------------------
Depends on: biometrics.features.palmprint_features (competitive code),
biometrics.codecs.image_loader.
Standard library: none.
Imported by: biometrics/engine/modalities.py.
Covered by tests: biometrics/tests/test_new_modalities_119.py.

Settings / parameters
---------------------
- MIN_ASPECT = 1.0 / MAX_ASPECT = 2.2 -- Width over height of the crop: the
  finger lies across the image, joint in the middle.
- The default match threshold lives in biometrics/engine/modalities.py.

Edge cases
----------
- A crop taller than wide or more than 2.2 times wider is refused: it is
  probably the wrong way round or not a knuckle crop.
- Too little contrast or too few clear crease cells raise KnuckleFeatureError.

Known limitations
-----------------
- Expects one joint, finger horizontal, roughly centred; there is no joint
  finder.
- Synthetic knuckles only so far; thresholds need real captures (KI-027 style).

Examples
--------
::

    from biometrics.features import knuckle_features
    knuckle_features.compare(knuckle_features.extract_from_image("a.pgm"),
                             knuckle_features.extract_from_image("b.pgm"))
"""

from biometrics.codecs import image_loader
from biometrics.features import palmprint_features

MIN_ASPECT = 1.0
MAX_ASPECT = 2.2
FEATURE_VECTOR_LENGTH = palmprint_features.FEATURE_VECTOR_LENGTH


class KnuckleFeatureError(ValueError):
    """Raised when knuckle extraction or comparison cannot proceed."""


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Competitive orientation code of the knuckle creases, plus its validity mask."""
    if (isinstance(width, bool) or isinstance(height, bool) or not isinstance(width, int)
            or not isinstance(height, int) or width <= 0 or height <= 0):
        raise KnuckleFeatureError("width and height must be positive.")
    if not MIN_ASPECT <= width / height <= MAX_ASPECT:
        raise KnuckleFeatureError("a knuckle crop should be 1 to 2.2 times wider than tall, with the "
                                  "finger lying across the image.")
    try:
        return palmprint_features.extract_from_pixels(width, height, pixels)
    except palmprint_features.PalmprintFeatureError as exc:
        message = str(exc).replace("palm lines are visible; is this a palm image?",
                                   "creases are visible; is this a knuckle crop?").replace("palm image", "knuckle image")
        raise KnuckleFeatureError(message) from exc


def extract_from_image(path) -> list:
    """Load an image file and extract its knuckle template."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def compare(vector_a: list, vector_b: list) -> float:
    """Shift-tolerant similarity of two knuckle codes, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise KnuckleFeatureError("feature vectors must be the same length.")
    return palmprint_features.compare(vector_a, vector_b)
