"""
File: biometrics/features/hand_geometry_features.py

Purpose
-------
Measure a flat hand from its silhouette -- each finger's length and its
width at four heights, all relative to the palm's width -- and score how
closely two sets of measurements agree.

Public interface:
- class HandGeometryError(ValueError) -- Raised when an image or a template
  cannot be processed.
- measure(width, height, pixels) -- Palm width, palm-top row, and each
  finger's length and widths in pixels (useful for checking a capture).
- extract_from_pixels(width, height, pixels) / extract_from_image(path) --
  Template.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- FINGERS / WIDTH_POINTS / FEATURE_VECTOR_LENGTH -- The template layout.

The image is split into hand and background at the midpoint between its
5th and 95th percentile brightness (the hand must be the brighter part). The
palm width is the median widest run of hand pixels across the lowest
PALM_SAMPLE share of the hand; the palm top is the highest row whose widest
run reaches PALM_TOP_FRACTION of that, which is where all four fingers have
joined. Above it, every connected piece of hand that reaches down to the palm
top and is at least MIN_FINGER_FRACTION of the palm width tall is a finger
candidate; the four tallest are kept and ordered left to right. A finger's
length runs from its tip to the palm top, and its width is averaged over
2 x WIDTH_BAND + 1 rows at each of WIDTH_POINTS of its length.

compare() scales every length difference by LENGTH_TOLERANCE and every width
difference by WIDTH_TOLERANCE, averages them, and scores
exp(-SCORE_SCALE x mean). Measurements are relative to palm width, so the
same hand photographed a little closer still matches.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_image and compare)
Covered by tests: biometrics/tests/test_body_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- FINGERS = ("index", "middle", "ring", "little"); WIDTH_POINTS = (0.2, 0.4,
  0.6, 0.8) of finger length; WIDTH_BAND = 2 rows either side.
- MIN_CONTRAST = 40 -- Least brightness difference between hand and
  background.
- PALM_SAMPLE = 0.2 / PALM_TOP_FRACTION = 0.8 / MIN_FINGER_FRACTION = 0.25.
- GAP_TOLERANCE = 0.03 -- Share of the palm width above the palm top at which
  the fingers must still be separate (at least one row). Before 1.56.0 they had
  to be separate on the row directly above the palm top, so a silhouette whose
  finger gaps close on rows a little apart, as one cut from a camera picture
  does, read as one to three fingers (three of four drawn hands tried failed
  this way). A silhouette whose gaps end on the palm top
  exactly, as the synthetic samples do, gives the same template as before.
- LENGTH_TOLERANCE = 0.006 / WIDTH_TOLERANCE = 0.003 -- Typical
  capture-to-capture spread of each measurement (as a share of palm width)
  on the synthetic benchmark; SCORE_SCALE = 0.5.
- MAX_PIXELS = 1024 x 1024 -- Largest image accepted (the flood fill is pure
  Python).
- FEATURE_VECTOR_LENGTH = 21 -- Palm width in pixels (kept for inspection;
  not compared), then per finger its length and four widths.
- The default match threshold, 0.32, lives in biometrics/engine/modalities.py.

Edge cases
----------
- measure() raises HandGeometryError for bad dimensions or buffers, an image
  over MAX_PIXELS, too little contrast, no hand, a palm under 8 pixels wide,
  no fingers above the palm, or fewer than four separated fingers.
- compare() raises HandGeometryError when the vectors differ in length; it
  returns 0.0 for a wrong-length template or non-finite or negative values.

Known limitations
-----------------
- Expects a right hand, palm flat, fingers up and slightly apart, thumb to the
  left and below the finger bases, on a darker background. Touching fingers
  merge into one piece and the capture is refused.
- Hand shape alone separates people far less well than fingerprints or iris
  even on dedicated scanners; treat it as a weak factor to combine with
  others.
- Tuned and measured on synthetic silhouettes only.
- No presentation-attack detection: a cut-out of the right shape is measured
  like a hand (KI-021).

Examples
--------
::

    from biometrics.features import hand_geometry_features as hg
    hg.measure(width, height, pixels)  # {"palm_width": 85, "fingers": [...]}
    hg.compare(hg.extract_from_image("a.pgm"), hg.extract_from_image("b.pgm"))
"""

import math

from biometrics.codecs import image_loader

FINGERS = ("index", "middle", "ring", "little")
WIDTH_POINTS = (0.2, 0.4, 0.6, 0.8)
WIDTH_BAND = 2
MIN_CONTRAST = 40
PALM_SAMPLE = 0.2
PALM_TOP_FRACTION = 0.8
MIN_FINGER_FRACTION = 0.25
GAP_TOLERANCE = 0.03
LENGTH_TOLERANCE = 0.006
WIDTH_TOLERANCE = 0.003
SCORE_SCALE = 0.5
MAX_PIXELS = 1024 * 1024
FEATURE_VECTOR_LENGTH = 1 + len(FINGERS) * (1 + len(WIDTH_POINTS))


class HandGeometryError(ValueError):
    """Raised when hand-geometry extraction or comparison cannot proceed."""


def _runs(line: list) -> list:
    runs, start = [], None
    for x, on in enumerate(line + [False]):
        if on and start is None:
            start = x
        elif not on and start is not None:
            runs.append((start, x))
            start = None
    return runs


def _components(mask: list, width: int, bottom: int) -> list:
    """4-connected foreground components above row ``bottom``, as pixel sets."""
    seen = set()
    found = []
    for y in range(bottom):
        for x in range(width):
            if not mask[y][x] or (x, y) in seen:
                continue
            stack, pixels = [(x, y)], set()
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                pixels.add((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < width and 0 <= ny < bottom and mask[ny][nx] and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            found.append(pixels)
    return found


def measure(width: int, height: int, pixels: bytes) -> dict:
    """Palm width, palm-top row, and each finger's length and widths, in pixels."""
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise HandGeometryError("width and height must be positive.")
    if len(pixels) != width * height:
        raise HandGeometryError("pixel buffer does not match dimensions.")
    if width * height > MAX_PIXELS:
        raise HandGeometryError(f"hand image is larger than {MAX_PIXELS} pixels.")
    ordered = sorted(pixels)
    low, high = ordered[len(ordered) // 20], ordered[-len(ordered) // 20 - 1]
    if high - low < MIN_CONTRAST:
        raise HandGeometryError("hand image has too little contrast between hand and background.")
    cut = (low + high) / 2
    mask = [[pixels[y * width + x] > cut for x in range(width)] for y in range(height)]
    rows = [y for y in range(height) if any(mask[y])]
    if not rows:
        raise HandGeometryError("no hand found in the image.")
    first, last = rows[0], rows[-1]
    lower = [max((b - a for a, b in _runs(mask[y])), default=0)
             for y in range(last - max(1, int((last - first) * PALM_SAMPLE)), last + 1)]
    palm_width = sorted(lower)[len(lower) // 2]
    if palm_width < 8:
        raise HandGeometryError("the palm is too small to measure.")
    palm_top = None
    for y in range(first, last + 1):
        if max((b - a for a, b in _runs(mask[y])), default=0) >= PALM_TOP_FRACTION * palm_width:
            palm_top = y
            break
    if palm_top is None or palm_top - first < MIN_FINGER_FRACTION * palm_width:
        raise HandGeometryError("no fingers found above the palm; fingers must point up and be spread.")
    fingers = []
    base = palm_top - max(1, int(round(GAP_TOLERANCE * palm_width)))
    for pixels_set in _components(mask, width, base):
        if not any(py == base - 1 for _px, py in pixels_set):
            continue
        top = min(py for _px, py in pixels_set)
        if palm_top - top < MIN_FINGER_FRACTION * palm_width:
            continue
        fingers.append((top, pixels_set))
    if len(fingers) < 4:
        raise HandGeometryError(
            f"found {len(fingers)} separated fingers above the palm; four are needed "
            "(right hand, palm flat, fingers up and slightly apart, thumb to the left).")
    fingers = sorted(fingers, key=lambda item: item[0])[:4]
    fingers.sort(key=lambda item: sum(px for px, _py in item[1]) / len(item[1]))
    measured = []
    for top, pixels_set in fingers:
        length = palm_top - top
        widths = []
        for fraction in WIDTH_POINTS:
            centre = palm_top - int(round(fraction * length))
            band = range(centre - WIDTH_BAND, centre + WIDTH_BAND + 1)
            widths.append(sum(1 for _px, py in pixels_set if py in band) / len(band))
        measured.append({"length": length, "widths": widths})
    return {"palm_width": palm_width, "palm_top": palm_top, "fingers": measured}


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Template: palm width in pixels, then each finger's length and widths over palm width."""
    m = measure(width, height, pixels)
    palm = float(m["palm_width"])
    vector = [palm]
    for finger in m["fingers"]:
        vector.append(round(finger["length"] / palm, 5))
        vector.extend(round(w / palm, 5) for w in finger["widths"])
    return vector


def extract_from_image(path) -> list:
    """Load an image file and extract its hand-geometry template."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def compare(vector_a: list, vector_b: list) -> float:
    """exp(-mean tolerance-scaled difference) of the palm-relative measurements, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise HandGeometryError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) and v >= 0 for v in a + b):
        return 0.0
    total = 0.0
    count = 0
    step = 1 + len(WIDTH_POINTS)
    for f in range(len(FINGERS)):
        base = 1 + f * step
        total += abs(a[base] - b[base]) / LENGTH_TOLERANCE
        count += 1
        for k in range(1, step):
            total += abs(a[base + k] - b[base + k]) / WIDTH_TOLERANCE
            count += 1
    return math.exp(-SCORE_SCALE * total / count)
