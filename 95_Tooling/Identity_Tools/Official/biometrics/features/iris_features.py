"""
File: biometrics/features/iris_features.py

Purpose
-------
Turn a grayscale eye image into a fixed-length binary iris code and score how
closely two codes match, tolerating head tilt, a different pupil size, and
partial eyelid cover.

Public interface:
- class IrisFeatureError(ValueError) -- Raised when an image or a template
  cannot be processed.
- locate_iris(width, height, pixels) -- Find the pupil and the outer iris
  boundary; returns a dict of centre and radii in original-image pixels.
- extract_from_pixels(width, height, pixels) -- Template from decoded
  grayscale pixels (``width * height`` bytes).
- extract_from_image(path) -- Decode an image file with ``image_loader`` and
  extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0]: one minus the best
  fractional Hamming distance over the rotation search.
- RADIAL_SAMPLES / ANGULAR_SAMPLES / CODE_BITS / FEATURE_VECTOR_LENGTH -- The
  template layout.

The method follows the classic iris-code approach. The image is scaled so its
longer side is WORK_SIZE pixels and lightly smoothed. The pupil is the largest
connected region of dark pixels, accepted only if it is roughly round. The
outer iris boundary is the circle around the pupil centre where the mean
brightness of the left and right sides rises most steeply (iris to sclera);
the top and bottom are left out because eyelids usually cover them. The ring
between the two circles is unwrapped into a RADIAL_SAMPLES x ANGULAR_SAMPLES
strip ("rubber sheet"), so a larger or smaller pupil maps the same texture to
the same place. Each strip row is filtered along the angle with complex Gabor
filters at two wavelengths, and the signs of the real and imaginary responses
give two bits per sample position. A bit is masked out when its sample falls
outside the image, on an eyelid, eyelash or reflection (far from the typical
iris brightness), or when the filter response is too weak to have a stable
sign.

compare() rotates one code against the other over +/- MAX_SHIFT positions
(each position is 360 / CODE_POSITIONS degrees), counts the differing bits
among those valid in both, and keeps the smallest fraction. Unrelated irises
differ in about half their bits; images of one iris typically differ in well
under a third.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_image and compare)
Covered by tests: biometrics/tests/test_iris_features.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- WORK_SIZE = 160 -- Longer image side, in pixels, after scaling.
- DARK_PERCENTILE = 0.005 / DARK_MARGIN = 25 -- Pixels at or below the
  brightness of the darkest 0.5% plus 25 gray levels are pupil candidates.
- MIN_PUPIL_RADIUS = 4 / MIN_ROUNDNESS = 0.55 -- Smallest pupil radius in
  working pixels, and the least fill of its bounding circle.
- MIN_RATIO = 1.4 / MAX_RATIO = 5.0 -- Iris radius search range as multiples
  of the pupil radius.
- MIN_EDGE = 6.0 -- Least brightness step (gray levels) for an iris boundary.
- RADIAL_SAMPLES = 8 / ANGULAR_SAMPLES = 128 -- Unwrapped strip size, inside
  the band from BAND_INNER = 0.1 to BAND_OUTER = 0.85 of the ring.
- WAVELENGTHS = (16, 32) -- Gabor wavelengths in angular samples.
- POSITION_STEP = 2 -- Code positions are every second angular sample, so
  CODE_POSITIONS = 64 and CODE_BITS = 8 x 64 x 2 x 2 = 2048.
- FEATURE_VECTOR_LENGTH = 2 * CODE_BITS = 4096 -- Code bits, then mask bits,
  stored as 0.0 / 1.0.
- MAX_SHIFT = 6 -- Rotation search of +/- 6 positions (+/- 33.75 degrees).
- MIN_VALID_FRACTION = 0.35 -- Share of bits that must be valid in both codes.
- WEAK_RESPONSE = 0.15 -- Bits whose response magnitude is below this share
  of the row's median are masked.

Edge cases
----------
- extract_from_pixels() raises IrisFeatureError for bad dimensions or buffers,
  a flat image, no round dark pupil, an iris boundary with too little
  contrast, an implausible pupil-to-iris ratio, or too few usable bits.
- compare() raises IrisFeatureError when the two vectors differ in length
  (a template from another extractor); it returns 0.0 for malformed,
  non-binary or non-finite values and when too few bits are valid in both.

Known limitations
-----------------
- Tuned and measured on synthetic eye images only. Real iris recognition uses
  near-infrared images, where the pupil is the darkest region and the iris
  texture is visible even in dark eyes; under visible light, dark irises show
  little texture and the pupil may not separate from the iris.
- The outer boundary is assumed concentric with the pupil, eyelids are
  handled only by masking unusual brightness, and off-axis gaze is not
  corrected.
- Presentation attacks are screened only for screen and print patterns
  (presentation_attack.py, run by enrolment and verification, not here); a
  good photographic print of an eye can pass (KI-021).

Examples
--------
::

    from biometrics.features import iris_features
    enrolled = iris_features.extract_from_image("alice_iris.pgm")
    probe = iris_features.extract_from_image("probe.pgm")
    iris_features.compare(enrolled, probe)  # >= 0.72 is a match by default
"""

import math

from biometrics.codecs import image_loader

WORK_SIZE = 160
DARK_PERCENTILE = 0.005
DARK_MARGIN = 25
MIN_PUPIL_RADIUS = 4
MIN_ROUNDNESS = 0.55
MIN_RATIO = 1.4
MAX_RATIO = 5.0
MIN_EDGE = 6.0
RADIAL_SAMPLES = 8
ANGULAR_SAMPLES = 128
BAND_INNER = 0.1
BAND_OUTER = 0.85
WAVELENGTHS = (16, 32)
POSITION_STEP = 2
CODE_POSITIONS = ANGULAR_SAMPLES // POSITION_STEP
CODE_BITS = RADIAL_SAMPLES * CODE_POSITIONS * len(WAVELENGTHS) * 2
FEATURE_VECTOR_LENGTH = 2 * CODE_BITS
MAX_SHIFT = 6
MIN_VALID_FRACTION = 0.35
WEAK_RESPONSE = 0.15


class IrisFeatureError(ValueError):
    """Raised when iris feature extraction or comparison cannot proceed."""


def _check_image(width, height, pixels) -> None:
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise IrisFeatureError("width and height must be positive.")
    if len(pixels) != width * height:
        raise IrisFeatureError("pixel buffer does not match dimensions.")


def _scaled(width: int, height: int, pixels: bytes) -> tuple:
    """Area-average the image down (or sample it up) so its longer side is WORK_SIZE."""
    scale = WORK_SIZE / float(max(width, height))
    new_w = max(1, int(round(width * scale)))
    new_h = max(1, int(round(height * scale)))
    rows = []
    for r in range(new_h):
        y0 = int(r / scale)
        y1 = max(y0 + 1, min(height, int((r + 1) / scale)))
        row = []
        for c in range(new_w):
            x0 = int(c / scale)
            x1 = max(x0 + 1, min(width, int((c + 1) / scale)))
            total = 0
            for y in range(y0, y1):
                base = y * width
                total += sum(pixels[base + x0:base + x1])
            row.append(total / float((y1 - y0) * (x1 - x0)))
        rows.append(row)
    return rows, scale


def _box_smooth(rows: list) -> list:
    height, width = len(rows), len(rows[0])
    out = []
    for r in range(height):
        out_row = []
        for c in range(width):
            total = count = 0
            for y in range(max(0, r - 1), min(height, r + 2)):
                for x in range(max(0, c - 1), min(width, c + 2)):
                    total += rows[y][x]
                    count += 1
            out_row.append(total / count)
        out.append(out_row)
    return out


def _find_pupil(rows: list) -> tuple:
    """Centre and radius of the largest round dark region, in working pixels."""
    height, width = len(rows), len(rows[0])
    flat = sorted(v for row in rows for v in row)
    threshold = flat[int(DARK_PERCENTILE * (len(flat) - 1))] + DARK_MARGIN
    seen = [[False] * width for _ in range(height)]
    best = None
    for r in range(height):
        for c in range(width):
            if seen[r][c] or rows[r][c] > threshold:
                continue
            stack = [(r, c)]
            seen[r][c] = True
            cells = []
            while stack:
                y, x = stack.pop()
                cells.append((y, x))
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= ny < height and 0 <= nx < width and not seen[ny][nx] \
                            and rows[ny][nx] <= threshold:
                        seen[ny][nx] = True
                        stack.append((ny, nx))
            if best is None or len(cells) > len(best):
                best = cells
    if not best:
        raise IrisFeatureError("no dark pupil region was found.")
    ys = [y for y, _ in best]
    xs = [x for _, x in best]
    cy, cx = sum(ys) / len(ys), sum(xs) / len(xs)
    radius = ((max(xs) - min(xs) + 1) + (max(ys) - min(ys) + 1)) / 4.0
    roundness = len(best) / (math.pi * radius * radius) if radius > 0 else 0.0
    if radius < MIN_PUPIL_RADIUS or roundness < MIN_ROUNDNESS:
        raise IrisFeatureError("no round dark pupil was found; is this an eye image?")
    return cx, cy, radius, threshold


def _bilinear(rows: list, x: float, y: float):
    height, width = len(rows), len(rows[0])
    if x < 0 or y < 0 or x > width - 1 or y > height - 1:
        return None
    x0, y0 = int(x), int(y)
    x1, y1 = min(x0 + 1, width - 1), min(y0 + 1, height - 1)
    fx, fy = x - x0, y - y0
    return ((1 - fx) * (1 - fy) * rows[y0][x0] + fx * (1 - fy) * rows[y0][x1]
            + (1 - fx) * fy * rows[y1][x0] + fx * fy * rows[y1][x1])


_LATERAL = [math.radians(a) for a in list(range(-40, 41, 4)) + list(range(140, 221, 4))]


def _find_iris_radius(rows: list, cx: float, cy: float, pupil: float) -> float:
    lo = int(math.ceil(pupil * MIN_RATIO))
    hi = int(pupil * MAX_RATIO)
    means = {}
    for radius in range(lo - 1, hi + 2):
        values = [_bilinear(rows, cx + radius * math.cos(a), cy + radius * math.sin(a))
                  for a in _LATERAL]
        values = [v for v in values if v is not None]
        if len(values) >= len(_LATERAL) // 3:
            means[radius] = sum(values) / len(values)
    best, best_step = None, 0.0
    for radius in range(lo, hi + 1):
        if radius - 1 in means and radius + 1 in means:
            step = (means[radius + 1] - means[radius - 1]) / 2.0
            if step > best_step:
                best, best_step = radius, step
    if best is None or best_step < MIN_EDGE:
        raise IrisFeatureError("the outer iris boundary has too little contrast.")
    return float(best)


def locate_iris(width: int, height: int, pixels: bytes) -> dict:
    """Locate the pupil and the outer iris boundary.

    Returns ``{"x", "y", "pupil_radius", "iris_radius"}`` in original-image
    pixels.
    """
    _check_image(width, height, pixels)
    rows, scale = _scaled(width, height, pixels)
    found = _locate_scaled(_box_smooth(rows))
    return {"x": found[0] / scale, "y": found[1] / scale,
            "pupil_radius": found[2] / scale, "iris_radius": found[3] / scale}


def _locate_scaled(rows: list) -> tuple:
    flat = [v for row in rows for v in row]
    if max(flat) - min(flat) < 2 * MIN_EDGE:
        raise IrisFeatureError("image has too little contrast to show an iris.")
    cx, cy, pupil, dark = _find_pupil(rows)
    iris = _find_iris_radius(rows, cx, cy, pupil)
    if not 1.0 / MAX_RATIO <= pupil / iris <= 1.0 / MIN_RATIO:
        raise IrisFeatureError("pupil and iris sizes are not plausible for an eye.")
    return cx, cy, pupil, iris, dark


def _unwrap(rows: list, cx, cy, pupil, iris) -> list:
    strip = []
    for i in range(RADIAL_SAMPLES):
        rho = BAND_INNER + (BAND_OUTER - BAND_INNER) * (i + 0.5) / RADIAL_SAMPLES
        radius = pupil + rho * (iris - pupil)
        line = []
        for j in range(ANGULAR_SAMPLES):
            angle = 2.0 * math.pi * j / ANGULAR_SAMPLES
            line.append(_bilinear(rows, cx + radius * math.cos(angle),
                                  cy + radius * math.sin(angle)))
        strip.append(line)
    return strip


def _valid_mask(strip: list, dark: float) -> list:
    values = sorted(v for line in strip for v in line if v is not None)
    if not values:
        raise IrisFeatureError("the iris lies outside the image.")
    median = values[len(values) // 2]
    spread = sorted(abs(v - median) for v in values)[len(values) // 2] + 1.0
    return [[v is not None and v > dark and abs(v - median) <= 4.0 * spread for v in line]
            for line in strip]


def _gabor(wavelength: int) -> list:
    sigma = wavelength / 2.0
    half = int(2 * sigma)
    taps = []
    for k in range(-half, half + 1):
        envelope = math.exp(-(k * k) / (2 * sigma * sigma))
        taps.append((k, envelope * math.cos(2 * math.pi * k / wavelength),
                     envelope * math.sin(2 * math.pi * k / wavelength)))
    mean_real = sum(t[1] for t in taps) / len(taps)
    return [(k, re - mean_real, im) for k, re, im in taps]


_KERNELS = [_gabor(w) for w in WAVELENGTHS]


def _encode(strip: list, valid: list) -> list:
    code, mask = [], []
    for i in range(RADIAL_SAMPLES):
        line = strip[i]
        known = [v for v, ok in zip(line, valid[i]) if ok]
        mean = sum(known) / len(known) if known else 0.0
        centred = [(v - mean) if ok else 0.0 for v, ok in zip(line, valid[i])]
        for kernel in _KERNELS:
            half = kernel[-1][0]
            responses = []
            for p in range(CODE_POSITIONS):
                j = p * POSITION_STEP
                re = im = 0.0
                for k, kr, ki in kernel:
                    v = centred[(j + k) % ANGULAR_SAMPLES]
                    re += kr * v
                    im += ki * v
                usable = valid[i][j] and sum(
                    valid[i][(j + k) % ANGULAR_SAMPLES] for k in range(-half, half + 1, 2)
                ) >= half
                responses.append((re, im, usable))
            magnitudes = sorted(math.hypot(re, im) for re, im, ok in responses if ok)
            floor = WEAK_RESPONSE * magnitudes[len(magnitudes) // 2] if magnitudes else 0.0
            for re, im, usable in responses:
                ok = usable and math.hypot(re, im) > floor
                code += [1.0 if re >= 0 else 0.0, 1.0 if im >= 0 else 0.0]
                mask += [1.0 if ok else 0.0, 1.0 if ok else 0.0]
    return code + mask


def extract_from_pixels(width: int, height: int, pixels: bytes) -> list:
    """Extract the fixed-length iris code (code bits, then mask bits)."""
    _check_image(width, height, pixels)
    rows, _scale = _scaled(width, height, pixels)
    rows = _box_smooth(rows)
    cx, cy, pupil, iris, dark = _locate_scaled(rows)
    strip = _unwrap(rows, cx, cy, pupil, iris)
    vector = _encode(strip, _valid_mask(strip, dark))
    if sum(vector[CODE_BITS:]) < MIN_VALID_FRACTION * CODE_BITS:
        raise IrisFeatureError("too little of the iris is visible to make a template.")
    return vector


def extract_from_image(path) -> list:
    """Load an image file and extract its iris code."""
    loaded = image_loader.load_image(path)
    return extract_from_pixels(loaded["width"], loaded["height"], loaded["pixels"])


def _bits(vector: list):
    out = []
    for value in vector:
        if value == 1.0:
            out.append(1)
        elif value == 0.0:
            out.append(0)
        else:
            return None
    return out


def compare(vector_a: list, vector_b: list) -> float:
    """Similarity in [0.0, 1.0]: 1 - smallest fractional Hamming distance."""
    if len(vector_a) != len(vector_b):
        raise IrisFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a, b = _bits(vector_a), _bits(vector_b)
    except TypeError:
        return 0.0
    if a is None or b is None:
        return 0.0
    code_a, mask_a = a[:CODE_BITS], a[CODE_BITS:]
    code_b, mask_b = b[:CODE_BITS], b[CODE_BITS:]
    # Bits are laid out as rows of CODE_POSITIONS positions x 2 bits for each
    # (radial row, wavelength) pair; a rotation shifts positions in every row.
    row_bits = CODE_POSITIONS * 2
    rows = CODE_BITS // row_bits
    best = None
    for shift in range(-MAX_SHIFT, MAX_SHIFT + 1):
        differ = valid = 0
        for row in range(rows):
            base = row * row_bits
            for p in range(CODE_POSITIONS):
                q = (p + shift) % CODE_POSITIONS
                for bit in (0, 1):
                    ia, ib = base + 2 * p + bit, base + 2 * q + bit
                    if mask_a[ia] and mask_b[ib]:
                        valid += 1
                        differ += code_a[ia] != code_b[ib]
        if valid >= MIN_VALID_FRACTION * CODE_BITS:
            distance = differ / valid
            if best is None or distance < best:
                best = distance
    if best is None:
        return 0.0
    return 1.0 - best
