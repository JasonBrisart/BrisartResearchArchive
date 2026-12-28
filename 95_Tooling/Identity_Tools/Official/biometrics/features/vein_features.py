"""
File: biometrics/features/vein_features.py

Purpose
-------
Turn a near-infrared image of a finger or a palm into a binary map of where
the veins are, and score how well two maps overlap. Veins absorb
near-infrared light, so they show as dark lines on brighter tissue.

Public interface:
- class VeinFeatureError(ValueError) -- Raised when an image or a template
  cannot be processed.
- extract_finger_vein_from_pixels(width, height, pixels) /
  extract_finger_vein_from_image(path) -- Finger-vein template.
- extract_palm_vein_from_pixels(width, height, pixels) /
  extract_palm_vein_from_image(path) -- Palm-vein template.
- compare_finger_vein(vector_a, vector_b) / compare_palm_vein(vector_a,
  vector_b) -- Similarity in [0.0, 1.0].
- FINGER_VECTOR_LENGTH / PALM_VECTOR_LENGTH -- Template lengths.

Both kinds share one method and differ only in their working size and shift
search (FINGER / PALM below). The image is resized to the working size,
smoothed twice with a 3 x 3 box, and locally normalised (each pixel minus its
neighbourhood mean, over the neighbourhood spread). A pixel is vein when it is
more than VEIN_LEVEL spreads darker than its surroundings. The template is
that map, one 0.0 / 1.0 value per working pixel, row by row.

compare() slides one map over the other within the shift search. At each shift
it counts, over the overlapping area, the vein pixels of each map that land on
or next to (3 x 3) a vein pixel of the other, and scores the average of the
two shares. Allowing one pixel of slack absorbs the small position changes
between captures, and scoring both directions stops a map that is all vein
from matching everything. The best shift wins.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
- biometrics.codecs.image_tools (nearest-neighbour resizing)
- biometrics.features.gradient_histograms (to_rows, local_normalise)
Standard library: none.
Imported by:
- biometrics/engine/modalities.py (registers finger_vein and palm_vein)
Covered by tests: biometrics/tests/test_vein_and_periocular.py.

Settings / parameters
---------------------
- FINGER -- 96 x 40 working image of a finger lying left to right; shifts of
  up to 5 pixels along and 3 across.
- PALM -- 64 x 64 working image of the palm's centre; shifts of up to 3
  pixels each way.
- NORMALISE_WINDOW = 9 / NORMALISE_FLOOR = 4.0 -- Local normalisation.
- VEIN_LEVEL = 0.5 -- Spreads below the local mean that count as vein.
- MIN_VEIN_FRACTION = 0.02 / MAX_VEIN_FRACTION = 0.45 -- Plausible share of
  vein pixels; outside it the image is rejected as not a vein image.
- MIN_CONTRAST = 20 -- Least grey-level range after resizing.
- The default thresholds, 0.83 (finger) and 0.70 (palm), live in
  biometrics/engine/modalities.py.

Edge cases
----------
- Extraction raises VeinFeatureError for bad dimensions or buffers, too little
  contrast, or a vein share outside the plausible range.
- compare raises VeinFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length template, values other than 0 and 1, or a
  map with no vein pixels in the overlap at every shift.

Known limitations
-----------------
- The image must already be the region of interest: a finger cropped inside
  its outline and lying left to right, or the palm's central square. There is
  no finger or hand detection, and rotation is not searched.
- Real vein scanners use near-infrared light and a fixed placement guide.
  Tuned and measured on synthetic vein images only (KI-013).
- The presentation-attack screen in presentation_attack.py checks these
  images, but it is a heuristic, not a hardware liveness test (KI-021).

Examples
--------
::

    from biometrics.features import vein_features
    enrolled = vein_features.extract_finger_vein_from_image("alice_finger_vein.pgm")
    probe = vein_features.extract_finger_vein_from_image("probe.pgm")
    vein_features.compare_finger_vein(enrolled, probe)
"""

from biometrics.codecs import image_loader, image_tools
from biometrics.features import gradient_histograms

NORMALISE_WINDOW = 9
NORMALISE_FLOOR = 4.0
VEIN_LEVEL = 0.5
MIN_VEIN_FRACTION = 0.02
MAX_VEIN_FRACTION = 0.45
MIN_CONTRAST = 20

FINGER = {"name": "finger vein", "width": 96, "height": 40, "shift_x": 5, "shift_y": 3}
PALM = {"name": "palm vein", "width": 64, "height": 64, "shift_x": 3, "shift_y": 3}
FINGER_VECTOR_LENGTH = FINGER["width"] * FINGER["height"]
PALM_VECTOR_LENGTH = PALM["width"] * PALM["height"]


class VeinFeatureError(ValueError):
    """Raised when vein extraction or comparison cannot proceed."""


def _smooth(rows: list) -> list:
    height, width = len(rows), len(rows[0])
    out = []
    for r in range(height):
        line = []
        for c in range(width):
            total = count = 0
            for y in range(max(0, r - 1), min(height, r + 2)):
                row = rows[y]
                for x in range(max(0, c - 1), min(width, c + 2)):
                    total += row[x]
                    count += 1
            line.append(total / count)
        out.append(line)
    return out


def _extract(shape: dict, width, height, pixels) -> list:
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise VeinFeatureError("width and height must be positive.")
    if len(pixels) != width * height:
        raise VeinFeatureError("pixel buffer does not match dimensions.")
    w, h = shape["width"], shape["height"]
    small = image_tools.resize_nearest(width, height, pixels, w, h)
    if max(small) - min(small) < MIN_CONTRAST:
        raise VeinFeatureError(f"{shape['name']} image has too little contrast.")
    rows = _smooth(_smooth(gradient_histograms.to_rows(w, h, small)))
    normal = gradient_histograms.local_normalise(rows, NORMALISE_WINDOW, NORMALISE_FLOOR)
    vector = [1.0 if normal[r][c] < -VEIN_LEVEL else 0.0 for r in range(h) for c in range(w)]
    share = sum(vector) / len(vector)
    if not MIN_VEIN_FRACTION <= share <= MAX_VEIN_FRACTION:
        raise VeinFeatureError(
            f"{share:.0%} of the image looks like vein; expected "
            f"{MIN_VEIN_FRACTION:.0%}-{MAX_VEIN_FRACTION:.0%}. Is this a "
            f"near-infrared {shape['name']} image?")
    return vector


def _bits(vector: list, length: int):
    if len(vector) != length:
        return None
    out = []
    for v in vector:
        if v in (0, 1):
            out.append(bool(v))
        else:
            return None
    return out


def _dilate(bits: list, w: int, h: int) -> list:
    out = [False] * (w * h)
    for r in range(h):
        for c in range(w):
            if bits[r * w + c]:
                for y in range(max(0, r - 1), min(h, r + 2)):
                    for x in range(max(0, c - 1), min(w, c + 2)):
                        out[y * w + x] = True
    return out


def _compare(shape: dict, vector_a: list, vector_b: list) -> float:
    if len(vector_a) != len(vector_b):
        raise VeinFeatureError("feature vectors must be the same length.")
    w, h = shape["width"], shape["height"]
    a, b = _bits(vector_a, w * h), _bits(vector_b, w * h)
    if a is None or b is None:
        return 0.0
    wide_a, wide_b = _dilate(a, w, h), _dilate(b, w, h)
    best = 0.0
    for sy in range(-shape["shift_y"], shape["shift_y"] + 1):
        for sx in range(-shape["shift_x"], shape["shift_x"] + 1):
            count_a = count_b = hit_a = hit_b = 0
            for r in range(max(0, -sy), min(h, h - sy)):
                base_a, base_b = r * w, (r + sy) * w
                for c in range(max(0, -sx), min(w, w - sx)):
                    i, j = base_a + c, base_b + c + sx
                    if a[i]:
                        count_a += 1
                        hit_a += wide_b[j]
                    if b[j]:
                        count_b += 1
                        hit_b += wide_a[i]
            if count_a and count_b:
                best = max(best, 0.5 * (hit_a / count_a + hit_b / count_b))
    return max(0.0, min(1.0, best))


def extract_finger_vein_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Binary vein map of a finger region (lying left to right)."""
    return _extract(FINGER, width, height, pixels)


def extract_finger_vein_from_image(path) -> list:
    """Load an image file and extract its finger-vein template."""
    loaded = image_loader.load_image(path)
    return extract_finger_vein_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def extract_palm_vein_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Binary vein map of the palm's central square."""
    return _extract(PALM, width, height, pixels)


def extract_palm_vein_from_image(path) -> list:
    """Load an image file and extract its palm-vein template."""
    loaded = image_loader.load_image(path)
    return extract_palm_vein_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def compare_finger_vein(vector_a: list, vector_b: list) -> float:
    """Two-way share of vein pixels that land near the other map's veins, in [0, 1]."""
    return _compare(FINGER, vector_a, vector_b)


def compare_palm_vein(vector_a: list, vector_b: list) -> float:
    """Two-way share of vein pixels that land near the other map's veins, in [0, 1]."""
    return _compare(PALM, vector_a, vector_b)
