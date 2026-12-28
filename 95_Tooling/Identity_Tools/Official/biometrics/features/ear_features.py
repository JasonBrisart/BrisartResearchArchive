"""
File: biometrics/features/ear_features.py

Purpose
-------
Turn a cropped side-view grayscale ear image into a template that describes
the ear's folds -- rim, antihelix, concha, tragus and lobe -- by the direction
of their edges, and score how closely two templates match.

Public interface:
- class EarFeatureError(ValueError) -- Raised when an image or a template
  cannot be processed.
- extract_from_pixels(width, height, pixels) -- Template from decoded
  grayscale pixels (``width * height`` bytes).
- extract_from_image(path) -- Decode a PGM/PNG with ``image_loader`` and
  extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- FEATURE_VECTOR_LENGTH -- Template length.

The crop is resized to WORK_WIDTH x WORK_HEIGHT and locally normalised, so
lighting level and contrast matter little. The whole crop, less an INSET
border, is divided into CELL_GRID cells, each holding a histogram of
gradient directions weighted by edge strength (the steps are shared with
face recognition in gradient_histograms.py). The template stores that
descriptor at every shift of up to MAX_SHIFT working pixels in each
direction, so compare() can line a probe up with the enrolled ear: it takes
the best Pearson correlation between the enrolled ear's unshifted descriptor
and the probe's shifted ones, clamped to [0, 1].

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
- biometrics.codecs.image_tools (nearest-neighbour resizing)
- biometrics.features.gradient_histograms (normalisation, gradient field,
  cell histograms, correlation)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_image and compare)
Covered by tests: biometrics/tests/test_body_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- WORK_WIDTH = 48 / WORK_HEIGHT = 72 -- Working size; an ear is taller than
  wide.
- NORMALISE_WINDOW = 9 / NORMALISE_FLOOR = 12.0 -- Local-normalisation window
  and minimum spread in gray levels.
- CELL_GRID = (8, 12) / ORIENTATION_BINS = 8 -- 768 descriptor values.
- MAX_SHIFT = 2 -- Shift search; 25 stored copies, so the template holds
  1 + 25 x 768 = 19,201 values.
- MIN_QUALITY = 0.2 -- Least share of strong edges (relative to
  QUALITY_SCALE = 0.35) for a usable ear.
- MIN_CONTRAST = 24 -- Least gray-level range of the resized crop.
- The default match threshold, 0.70, lives in biometrics/engine/modalities.py.

Edge cases
----------
- extract_from_pixels() raises EarFeatureError for bad dimensions or buffers,
  a flat image, or too little edge structure.
- compare() raises EarFeatureError when the two vectors differ in length; it
  returns 0.0 for a template of the wrong length, non-numeric or non-finite
  values, or a stored quality below MIN_QUALITY.

Known limitations
-----------------
- The image must already be a side-view ear crop with the ear upright and
  filling the frame; there is no ear detection, and hair or an earring over
  the ear changes the descriptor.
- Rotation is not searched; a tilt of more than a few degrees lowers the
  score.
- Tuned and measured on synthetic ears only (see docs/CHANGELOG.md, 1.12.0).
- Only the screen-and-print pattern screen in presentation_attack.py guards
  against reproductions; a good photographic print can pass (KI-021).

Examples
--------
::

    from biometrics.features import ear_features
    enrolled = ear_features.extract_from_image("alice_ear.pgm")
    probe = ear_features.extract_from_image("probe_ear.pgm")
    ear_features.compare(enrolled, probe)  # >= 0.70 is a match by default
"""

import math

from biometrics.codecs import image_loader, image_tools
from biometrics.features import gradient_histograms

WORK_WIDTH = 48
WORK_HEIGHT = 72
NORMALISE_WINDOW = 9
NORMALISE_FLOOR = 12.0
CELL_GRID = (8, 12)
ORIENTATION_BINS = 8
MAX_SHIFT = 2
EDGE_FLOOR = 0.25
QUALITY_SCALE = 0.35
MIN_QUALITY = 0.2
MIN_CONTRAST = 24
DESCRIPTOR_SCALE = 255
INSET = 2

DESCRIPTOR_LENGTH = CELL_GRID[0] * CELL_GRID[1] * ORIENTATION_BINS
SHIFTS = [(dx, dy) for dy in range(-MAX_SHIFT, MAX_SHIFT + 1)
          for dx in range(-MAX_SHIFT, MAX_SHIFT + 1)]
_CENTRE = SHIFTS.index((0, 0))
FEATURE_VECTOR_LENGTH = 1 + len(SHIFTS) * DESCRIPTOR_LENGTH


class EarFeatureError(ValueError):
    """Raised when ear feature extraction or comparison cannot proceed."""


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Template: quality, then the ear descriptor at every searched shift."""
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise EarFeatureError("width and height must be positive.")
    if len(pixels) != width * height:
        raise EarFeatureError("pixel buffer does not match dimensions.")
    resized = image_tools.resize_nearest(width, height, pixels, WORK_WIDTH, WORK_HEIGHT)
    if max(resized) - min(resized) < MIN_CONTRAST:
        raise EarFeatureError("ear image has too little contrast.")
    rows = gradient_histograms.to_rows(WORK_WIDTH, WORK_HEIGHT, resized)
    field = gradient_histograms.gradient_field(
        gradient_histograms.local_normalise(rows, NORMALISE_WINDOW, NORMALISE_FLOOR),
        ORIENTATION_BINS)
    vector = [0.0]
    quality = 0.0
    for dx, dy in SHIFTS:
        box = (INSET + dx, INSET + dy, WORK_WIDTH - INSET + dx, WORK_HEIGHT - INSET + dy)
        descriptor, box_quality = gradient_histograms.cell_histograms(
            field, box, CELL_GRID, ORIENTATION_BINS, EDGE_FLOOR, QUALITY_SCALE)
        if (dx, dy) == (0, 0):
            quality = box_quality
        vector.extend(int(round(v * DESCRIPTOR_SCALE)) for v in descriptor)
    if quality < MIN_QUALITY:
        raise EarFeatureError("the image shows too little ear structure; is this a side-view ear crop?")
    vector[0] = round(quality, 4)
    return vector


def extract_from_image(path) -> list:
    """Load an image file and extract its ear template."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def compare(vector_a: list, vector_b: list) -> float:
    """Best correlation of a's centred descriptor with b's shifted ones, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise EarFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b):
        return 0.0
    if min(a[0], b[0]) < MIN_QUALITY:
        return 0.0
    enrolled = a[1 + _CENTRE * DESCRIPTOR_LENGTH:1 + (_CENTRE + 1) * DESCRIPTOR_LENGTH]
    best = -1.0
    for s in range(len(SHIFTS)):
        probe = b[1 + s * DESCRIPTOR_LENGTH:1 + (s + 1) * DESCRIPTOR_LENGTH]
        best = max(best, gradient_histograms.correlation(enrolled, probe))
    return max(0.0, min(1.0, best))
