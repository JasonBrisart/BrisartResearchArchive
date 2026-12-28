"""
File: biometrics/features/palmprint_features.py

Purpose
-------
Turn a grayscale image of the centre of the palm into a "competitive code" --
the direction of the dominant palm line at each point of a grid -- and score
how closely two codes agree.

Public interface:
- class PalmprintFeatureError(ValueError) -- Raised when an image or a
  template cannot be processed.
- extract_from_pixels(width, height, pixels) -- Template from decoded
  grayscale pixels.
- extract_from_image(path) -- Decode a PGM/PNG with ``image_loader`` and
  extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- CODE_GRID / FEATURE_VECTOR_LENGTH -- The template layout.

The image is resized to WORK_SIZE x WORK_SIZE. At each of CODE_GRID x
CODE_GRID points, six zero-mean even Gabor filters (one per 30 degrees) are
applied; palm lines are dark, so the filter with the most negative response
names the local line direction (codes 0-5). The point is masked out when that
response is weaker than WEAK_RESPONSE times the image's median, which drops
flat skin where the direction is noise. This is the competitive-code method
of Kong and Zhang (2004), simplified.

compare() slides one code over the other by up to MAX_SHIFT grid points in
each direction. For points valid in both, it averages the angular distance
between codes (0 to 3 steps of 30 degrees) and scores
1 - mean / 1.5, where 1.5 is the mean distance between unrelated codes, so
unrelated palms score near 0 and the same palm scores well above it. The best
shift wins.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
- biometrics.codecs.image_tools (nearest-neighbour resizing)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_image and compare)
Covered by tests: biometrics/tests/test_body_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- WORK_SIZE = 64 / CODE_GRID = 32 -- Codes every second working pixel.
- ORIENTATIONS = 6, KERNEL_RADIUS = 5, WAVELENGTH = 8.0, SIGMA = 2.6 -- The
  filter bank.
- WEAK_RESPONSE = 0.6 -- Mask threshold as a share of the median response.
- MIN_VALID_FRACTION = 0.25 -- Least share of valid points to enrol; a shift
  needs half that many points valid in both codes to be scored.
- MAX_SHIFT = 2 -- Shift search in grid points (4 working pixels).
- FEATURE_VECTOR_LENGTH = 2 x 1024 -- Codes, then mask values (0.0 / 1.0).
- The default match threshold, 0.42, lives in biometrics/engine/modalities.py.

Edge cases
----------
- extract_from_pixels() raises PalmprintFeatureError for bad dimensions or
  buffers, a flat image, or too few visible lines.
- compare() raises PalmprintFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length template, codes outside 0-5, a mask value
  other than 0 or 1, or too few points valid in both at every shift.

Known limitations
-----------------
- The image must already be the palm's central square, upright; there is no
  hand detection or palm-region alignment, and rotation is not searched.
- Real palmprint systems capture under controlled light, often near-infrared
  or with a contact plate; tuned and measured on synthetic palms only.
- Extraction is pure Python: about a second per image.
- Only the screen-and-print pattern screen in presentation_attack.py guards
  against reproductions; a good photographic print can pass (KI-021).

Examples
--------
::

    from biometrics.features import palmprint_features
    enrolled = palmprint_features.extract_from_image("alice_palmprint.pgm")
    palmprint_features.compare(enrolled, palmprint_features.extract_from_image("probe.pgm"))
"""

import math

from biometrics.codecs import image_loader, image_tools

WORK_SIZE = 64
CODE_GRID = 32
ORIENTATIONS = 6
KERNEL_RADIUS = 5
WAVELENGTH = 8.0
SIGMA = 2.6
MAX_SHIFT = 2
MIN_CONTRAST = 24
WEAK_RESPONSE = 0.6
MIN_VALID_FRACTION = 0.25
CODE_CELLS = CODE_GRID * CODE_GRID
FEATURE_VECTOR_LENGTH = 2 * CODE_CELLS
_STEP = WORK_SIZE // CODE_GRID


class PalmprintFeatureError(ValueError):
    """Raised when palmprint extraction or comparison cannot proceed."""


def _kernel(angle: float) -> list:
    """Even (cosine) Gabor filter across lines at ``angle``, with zero mean."""
    taps = []
    for dy in range(-KERNEL_RADIUS, KERNEL_RADIUS + 1):
        for dx in range(-KERNEL_RADIUS, KERNEL_RADIUS + 1):
            across = dx * math.cos(angle) + dy * math.sin(angle)
            along = -dx * math.sin(angle) + dy * math.cos(angle)
            envelope = math.exp(-(across * across + along * along) / (2 * SIGMA * SIGMA))
            taps.append((dx, dy, envelope * math.cos(2 * math.pi * across / WAVELENGTH)))
    mean = sum(t[2] for t in taps) / len(taps)
    return [(dx, dy, w - mean) for dx, dy, w in taps]


_KERNELS = [_kernel(math.pi * k / ORIENTATIONS) for k in range(ORIENTATIONS)]


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Competitive code: the strongest line orientation per cell, plus a validity mask."""
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise PalmprintFeatureError("width and height must be positive.")
    if len(pixels) != width * height:
        raise PalmprintFeatureError("pixel buffer does not match dimensions.")
    small = image_tools.resize_nearest(width, height, pixels, WORK_SIZE, WORK_SIZE)
    if max(small) - min(small) < MIN_CONTRAST:
        raise PalmprintFeatureError("palm image has too little contrast.")
    size = WORK_SIZE
    responses = []
    for row in range(CODE_GRID):
        for col in range(CODE_GRID):
            cy, cx = row * _STEP + _STEP // 2, col * _STEP + _STEP // 2
            best_index, best_value = 0, float("inf")
            for index, kernel in enumerate(_KERNELS):
                total = 0.0
                for dx, dy, weight in kernel:
                    y = min(size - 1, max(0, cy + dy))
                    x = min(size - 1, max(0, cx + dx))
                    total += weight * small[y * size + x]
                if total < best_value:
                    best_index, best_value = index, total
            responses.append((best_index, -best_value))
    strengths = sorted(max(0.0, s) for _i, s in responses)
    median = strengths[len(strengths) // 2]
    codes = [float(index) for index, _s in responses]
    mask = [1.0 if strength > WEAK_RESPONSE * median and strength > 0 else 0.0
            for _i, strength in responses]
    if sum(mask) < MIN_VALID_FRACTION * CODE_CELLS:
        raise PalmprintFeatureError("too few palm lines are visible; is this a palm image?")
    return codes + mask


def extract_from_image(path) -> list:
    """Load an image file and extract its palmprint template."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def _parts(vector: list):
    try:
        values = [float(v) for v in vector]
    except (TypeError, ValueError, OverflowError):
        return None
    codes, mask = values[:CODE_CELLS], values[CODE_CELLS:]
    if any(c not in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0) for c in codes):
        return None
    if any(m not in (0.0, 1.0) for m in mask):
        return None
    return [int(c) for c in codes], [m == 1.0 for m in mask]


def compare(vector_a: list, vector_b: list) -> float:
    """1 - (mean angular distance / its chance value), best over small shifts, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise PalmprintFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    a, b = _parts(vector_a), _parts(vector_b)
    if a is None or b is None:
        return 0.0
    codes_a, mask_a = a
    codes_b, mask_b = b
    chance = 1.5  # mean angular distance between unrelated orientations (6 bins)
    best = 0.0
    for sy in range(-MAX_SHIFT, MAX_SHIFT + 1):
        for sx in range(-MAX_SHIFT, MAX_SHIFT + 1):
            distance = valid = 0
            for row in range(max(0, -sy), min(CODE_GRID, CODE_GRID - sy)):
                base_a = row * CODE_GRID
                base_b = (row + sy) * CODE_GRID
                for col in range(max(0, -sx), min(CODE_GRID, CODE_GRID - sx)):
                    i, j = base_a + col, base_b + col + sx
                    if mask_a[i] and mask_b[j]:
                        d = abs(codes_a[i] - codes_b[j])
                        distance += min(d, ORIENTATIONS - d)
                        valid += 1
            if valid < MIN_VALID_FRACTION * CODE_CELLS * 0.5:
                continue
            best = max(best, 1.0 - (distance / valid) / chance)
    return max(0.0, min(1.0, best))
