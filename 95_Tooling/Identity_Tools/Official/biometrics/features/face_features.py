"""
File: biometrics/features/face_features.py

Purpose
-------
Turn a cropped, front-facing grayscale face image into a template made of one
descriptor per facial region -- eyebrows, left eye, right eye, nose, mouth --
and score two templates region by region, so a region that is hidden or
unclear (glasses glare, a hand, a mask) counts for less instead of spoiling
the whole match.

Public interface:
- class FaceFeatureError(ValueError) -- Raised when an image or a template
  cannot be processed.
- REGIONS -- Region names in template order.
- extract_from_pixels(width, height, pixels) -- Template from decoded
  grayscale pixels (``width * height`` bytes).
- extract_from_image(path) -- Decode an image file with ``image_loader`` and
  extract.
- region_scores(vector_a, vector_b) -- Similarity in [0.0, 1.0] for each
  region both templates can use; regions either cannot use are left out.
- compare(vector_a, vector_b) -- Overall similarity in [0.0, 1.0]: the
  quality- and importance-weighted mean of the region scores.
- FEATURE_VECTOR_LENGTH -- Template length.

The image is shrunk to WORK_SIZE x WORK_SIZE by area averaging and locally normalised (each
pixel relative to the mean and spread of its own neighbourhood), so lighting
level and contrast matter little. Each region is a fixed box in the crop (see
REGION_BOXES), divided into a grid of cells; each cell holds a histogram of
gradient directions (ORIENTATION_BINS bins over 0-180 degrees, each direction
shared between its two nearest bins) weighted by gradient strength, and the region's histograms are scaled to unit length. A
region's quality is how much clear edge structure it contains, from 0 to 1.

region_scores() searches small shifts of each template's region against the
other's centre (+/- MAX_SHIFT pixels, both ways, so compare(a, b) equals
compare(b, a)) and keeps the best Pearson correlation between descriptors, clamped to [0, 1] (a negative
correlation scores 0) and raised to SCORE_POWER. compare() weights each region by REGION_WEIGHTS
times the lower of the two qualities and ignores regions below MIN_QUALITY;
it needs at least MIN_REGIONS usable regions.

1.21.0 changed three steps -- area-averaged shrinking, two-bin direction
histograms and the two-way shift search -- which together cut the synthetic
equal-error rate from 0.92% to 0% on 30 calibration people; templates from
1.20.x and earlier are template version 1 and must be enrolled again.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
- biometrics.codecs.image_tools (area-average resizing)
- biometrics.features.gradient_histograms (normalisation, gradient field,
  cell histograms, correlation; shared with ear_features)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_image, compare and
  region_scores)
Covered by tests: biometrics/tests/test_face_features.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- WORK_SIZE = 96 -- Side of the square the crop is resized to.
- NORMALISE_WINDOW = 15 / NORMALISE_FLOOR = 12.0 -- Local-normalisation window
  and minimum spread in gray levels.
- REGIONS / REGION_BOXES -- (left, top, right, bottom) as fractions of the
  crop: brows (0.10, 0.14, 0.90, 0.32), left_eye (0.12, 0.28, 0.48, 0.50),
  right_eye (0.52, 0.28, 0.88, 0.50), nose (0.32, 0.42, 0.68, 0.70),
  mouth (0.24, 0.66, 0.76, 0.88).
- CELL_GRID = (6, 4) -- Cells across and down each region.
- ORIENTATION_BINS = 8 -- Gradient-direction bins per cell.
- MAX_SHIFT = 2 -- Shift search in working pixels (each shift is stored in the
  template, so templates carry (2 * 2 + 1) ** 2 = 25 copies per region).
- REGION_WEIGHTS -- brows 0.15, each eye 0.25, nose 0.15, mouth 0.20.
- MIN_QUALITY = 0.15 / MIN_REGIONS = 2 -- Least quality a region needs to be
  scored, and least number of scored regions for a comparison.
- SCORE_POWER = 1.0 -- Exponent applied to the mapped correlation.

Edge cases
----------
- extract_from_pixels() raises FaceFeatureError for bad dimensions or
  buffers, a flat image, or an image in which fewer than MIN_REGIONS regions
  have usable structure.
- compare() and region_scores() raise FaceFeatureError when the two vectors
  differ in length (a template from another extractor); they return 0.0 / {}
  for malformed or non-finite values and when too few regions are usable.

Known limitations
-----------------
- The image must already be a face crop: roughly front-facing, eyes level,
  the face filling the frame. There is no face detection or landmark
  alignment, so an off-centre, tilted or turned face scores poorly.
- Tuned and measured on synthetic faces only; real faces vary with
  expression, age, pose and lighting in ways the benchmark does not model.
- Presentation attacks are screened only for screen and print patterns
  (presentation_attack.py, run by enrolment and verification, not here); a
  good photographic print of the face can pass (KI-021).

Examples
--------
::

    from biometrics.features import face_features
    enrolled = face_features.extract_from_image("alice_face.pgm")
    probe = face_features.extract_from_image("probe.pgm")
    face_features.region_scores(enrolled, probe)  # {"brows": 0.91, ...}
    face_features.compare(enrolled, probe)        # >= threshold is a match
"""

import math

from biometrics.codecs import image_loader, image_tools
from biometrics.features import gradient_histograms

WORK_SIZE = 96
NORMALISE_WINDOW = 15
NORMALISE_FLOOR = 12.0
REGIONS = ("brows", "left_eye", "right_eye", "nose", "mouth")
REGION_BOXES = {
    "brows": (0.10, 0.14, 0.90, 0.32),
    "left_eye": (0.12, 0.28, 0.48, 0.50),
    "right_eye": (0.52, 0.28, 0.88, 0.50),
    "nose": (0.32, 0.42, 0.68, 0.70),
    "mouth": (0.24, 0.66, 0.76, 0.88),
}
CELL_GRID = (6, 4)
ORIENTATION_BINS = 8
MAX_SHIFT = 2
REGION_WEIGHTS = {"brows": 0.15, "left_eye": 0.25, "right_eye": 0.25,
                  "nose": 0.15, "mouth": 0.20}
MIN_QUALITY = 0.15
MIN_REGIONS = 2
SCORE_POWER = 1.0
MIN_CONTRAST = 16
EDGE_FLOOR = 0.25
DESCRIPTOR_SCALE = 255

DESCRIPTOR_LENGTH = CELL_GRID[0] * CELL_GRID[1] * ORIENTATION_BINS
SHIFTS = [(dx, dy) for dy in range(-MAX_SHIFT, MAX_SHIFT + 1)
          for dx in range(-MAX_SHIFT, MAX_SHIFT + 1)]
REGION_LENGTH = 1 + len(SHIFTS) * DESCRIPTOR_LENGTH
FEATURE_VECTOR_LENGTH = len(REGIONS) * REGION_LENGTH
_CENTRE = SHIFTS.index((0, 0))
QUALITY_SCALE = 0.35


class FaceFeatureError(ValueError):
    """Raised when face feature extraction or comparison cannot proceed."""


def _descriptor(field: tuple, box: tuple, dx: int, dy: int) -> tuple:
    left, top, right, bottom = box
    pixel_box = (int(left * WORK_SIZE) + dx, int(top * WORK_SIZE) + dy,
                 int(right * WORK_SIZE) + dx, int(bottom * WORK_SIZE) + dy)
    return gradient_histograms.cell_histograms(
        field, pixel_box, CELL_GRID, ORIENTATION_BINS, EDGE_FLOOR, QUALITY_SCALE)


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Extract the region template: per region, quality then shifted descriptors."""
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise FaceFeatureError("width and height must be positive.")
    if len(pixels) != width * height:
        raise FaceFeatureError("pixel buffer does not match dimensions.")
    resized = image_tools.resize_area(width, height, pixels, WORK_SIZE, WORK_SIZE)
    if max(resized) - min(resized) < MIN_CONTRAST:
        raise FaceFeatureError("face image has too little contrast.")
    rows = gradient_histograms.to_rows(WORK_SIZE, WORK_SIZE, resized)
    field = gradient_histograms.gradient_field(
        gradient_histograms.local_normalise(rows, NORMALISE_WINDOW, NORMALISE_FLOOR),
        ORIENTATION_BINS, soft=True)
    vector = []
    usable = 0
    for name in REGIONS:
        box = REGION_BOXES[name]
        quality = _descriptor(field, box, 0, 0)[1]
        usable += quality >= MIN_QUALITY
        vector.append(round(quality, 4))
        for dx, dy in SHIFTS:
            # Descriptors are unit-length and compared by correlation, which
            # ignores scale, so whole numbers 0-255 keep the template small.
            vector.extend(int(round(v * DESCRIPTOR_SCALE)) for v in _descriptor(field, box, dx, dy)[0])
    if usable < MIN_REGIONS:
        raise FaceFeatureError("too few facial regions show usable detail; is this a face crop?")
    return vector


def extract_from_image(path) -> list:
    """Load an image file and extract its face-region template."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def _checked(vector_a: list, vector_b: list):
    if len(vector_a) != len(vector_b):
        raise FaceFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return None
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return None
    if not all(math.isfinite(v) for v in a + b):
        return None
    return a, b


def _region_table(a: list, b: list) -> dict:
    table = {}
    for index, name in enumerate(REGIONS):
        base = index * REGION_LENGTH
        quality = min(a[base], b[base])
        if quality < MIN_QUALITY:
            continue
        best = -1.0
        for fixed, moving in ((a, b), (b, a)):      # both ways, so the score is symmetric
            centre = fixed[base + 1 + _CENTRE * DESCRIPTOR_LENGTH:
                           base + 1 + (_CENTRE + 1) * DESCRIPTOR_LENGTH]
            for s in range(len(SHIFTS)):
                shifted = moving[base + 1 + s * DESCRIPTOR_LENGTH:base + 1 + (s + 1) * DESCRIPTOR_LENGTH]
                best = max(best, gradient_histograms.correlation(centre, shifted))
        score = max(0.0, min(1.0, best)) ** SCORE_POWER
        table[name] = (score, quality)
    return table


def region_scores(vector_a: list, vector_b: list) -> dict:
    """Similarity per region both templates can use, each in [0.0, 1.0]."""
    checked = _checked(vector_a, vector_b)
    if checked is None:
        return {}
    return {name: score for name, (score, _q) in _region_table(*checked).items()}


def compare(vector_a: list, vector_b: list) -> float:
    """Overall similarity in [0.0, 1.0] across the usable regions."""
    checked = _checked(vector_a, vector_b)
    if checked is None:
        return 0.0
    table = _region_table(*checked)
    if len(table) < MIN_REGIONS:
        return 0.0
    weighted = total = 0.0
    for name, (score, quality) in table.items():
        weight = REGION_WEIGHTS[name] * quality
        weighted += weight * score
        total += weight
    return weighted / total if total > 0 else 0.0
