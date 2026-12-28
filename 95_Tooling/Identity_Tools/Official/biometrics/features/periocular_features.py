"""
File: biometrics/features/periocular_features.py

Purpose
-------
Turn a crop of one eye's surroundings -- the eyelids, lid crease, brow and
nearby skin -- into a descriptor, and score how closely two descriptors agree.
Periocular recognition is useful when the lower face is covered, or when an
iris image is too small or too off-angle to code.

Public interface:
- class PeriocularFeatureError(ValueError) -- Raised when an image or a
  template cannot be processed.
- extract_from_pixels(width, height, pixels) -- Template from decoded
  grayscale pixels.
- extract_from_image(path) -- Decode a PGM/PNG with ``image_loader`` and
  extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- FEATURE_VECTOR_LENGTH -- 1 + 25 x 768 values.

The crop is resized to WORK_WIDTH x WORK_HEIGHT and locally normalised, so
lighting matters less than shape. Gradient-direction histograms are taken on
a CELL_GRID of cells, the same descriptor as ear and face
(gradient_histograms.py). The template stores a quality value and the
descriptor at every shift of up to MAX_SHIFT pixels, so compare() can take the
best correlation of the enrolled descriptor with the probe's shifted ones.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
- biometrics.codecs.image_tools (nearest-neighbour resizing)
- biometrics.features.gradient_histograms (normalisation, histograms,
  correlation)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_image and compare)
Covered by tests: biometrics/tests/test_vein_and_periocular.py.

Settings / parameters
---------------------
- WORK_WIDTH = 64 / WORK_HEIGHT = 32 -- Working size; the crop should be about
  twice as wide as it is tall.
- CELL_GRID = (12, 8) / ORIENTATION_BINS = 8 -- Descriptor layout.
- NORMALISE_WINDOW = 9 / NORMALISE_FLOOR = 12.0 -- Local normalisation.
- MAX_SHIFT = 2 -- Shift search in working pixels.
- MIN_QUALITY = 0.2 -- Least share of strong edges to enrol or compare.
- The default threshold, 0.77, lives in biometrics/engine/modalities.py.

Edge cases
----------
- extract_from_pixels() raises PeriocularFeatureError for bad dimensions or
  buffers, too little contrast, or too little structure.
- compare() raises PeriocularFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length template, non-finite values, or a quality
  below MIN_QUALITY.

Known limitations
-----------------
- The crop must already be one eye's region, upright, with the brow at the
  top; there is no eye detection, and left and right eyes are different
  templates.
- Make-up, glasses and brow grooming change the descriptor.
- Tuned and measured on synthetic crops only (KI-013).

Examples
--------
::

    from biometrics.features import periocular_features
    enrolled = periocular_features.extract_from_image("alice_periocular.pgm")
    periocular_features.compare(enrolled, periocular_features.extract_from_image("probe.pgm"))
"""

import math

from biometrics.codecs import image_loader, image_tools
from biometrics.features import gradient_histograms

WORK_WIDTH = 64
WORK_HEIGHT = 32
NORMALISE_WINDOW = 9
NORMALISE_FLOOR = 12.0
CELL_GRID = (12, 8)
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


class PeriocularFeatureError(ValueError):
    """Raised when periocular feature extraction or comparison cannot proceed."""


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Template: quality, then the periocular descriptor at every searched shift."""
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise PeriocularFeatureError("width and height must be positive.")
    if len(pixels) != width * height:
        raise PeriocularFeatureError("pixel buffer does not match dimensions.")
    resized = image_tools.resize_nearest(width, height, pixels, WORK_WIDTH, WORK_HEIGHT)
    if max(resized) - min(resized) < MIN_CONTRAST:
        raise PeriocularFeatureError("periocular image has too little contrast.")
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
        raise PeriocularFeatureError(
            "the image shows too little eye-region structure; is this a periocular crop?")
    vector[0] = round(quality, 4)
    return vector


def extract_from_image(path) -> list:
    """Load an image file and extract its periocular template."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def compare(vector_a: list, vector_b: list) -> float:
    """Best correlation of a's centred descriptor with b's shifted ones, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise PeriocularFeatureError("feature vectors must be the same length.")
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
