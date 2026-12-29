"""
File: biometrics/features/presentation_attack.py

Purpose
-------
Screen a camera image for the regular pattern that a screen replay or a
halftone print leaves: a photo of a face shown on a phone, or a printed iris,
carries the display's pixel grid or the printer's dot grid into the capture.
Live skin, eyes and veins do not repeat like that at small spacings.

Public interface:
- class PresentationAttackError(ValueError) -- Raised when the image cannot be
  assessed.
- CHECKED_MODALITIES -- Modalities this screen applies to.
- assess_pixels(width, height, pixels) -- ``{"pattern_score", "threshold",
  "is_attack"}`` for decoded grayscale pixels.
- assess_image(path) -- The same for a PGM/PNG file.
- applies_to(modality) -- Whether the screen runs for ``modality``.

The image's fine detail is isolated by subtracting a 3 x 3 average from each
pixel. The detail's autocorrelation is measured along rows and along columns at
spacings of MIN_LAG to MAX_LAG pixels, and the highest value in each direction
is kept. ``pattern_score`` is the smaller of the two, so a pattern must repeat
both across and down -- as screen grids and halftone dots do -- while a single
run of parallel lines (palm creases, a lid edge) does not count. A capture
scoring at or above PATTERN_THRESHOLD is treated as an attack. Images larger
than MAX_SIDE are assessed on their central MAX_SIDE square, at full
resolution, because shrinking would erase the pattern.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader (image decoding)
Standard library: none.
Imported by:
- biometrics/engine/enrollment.py (refuses to enrol a flagged capture)
- biometrics/engine/verification.py (a flagged probe scores 0 and fails)
Covered by tests: biometrics/tests/test_presentation_attack.py.

Settings / parameters
---------------------
- CHECKED_MODALITIES -- iris, face, ear, palmprint, periocular, finger_vein,
  palm_vein, knuckle. Fingerprint is left out because ridges are themselves a regular
  pattern at these spacings; hand geometry reads only a silhouette; voice,
  video and gait have other checks or none; the file-based modalities are not
  images.
- MIN_LAG = 2 / MAX_LAG = 8 -- Pattern spacings searched, in pixels.
- PATTERN_THRESHOLD = 0.45 -- On synthetic data (8 people x 4 captures x 7
  modalities) the 224 genuine captures scored at most 0.24, and the 448
  screen replays (pitch 2-5) and halftone prints (cell 3-6) made from them at
  least 0.52.
- MAX_SIDE = 192 -- Largest square assessed.
- MIN_SIDE = 24 -- Smallest image assessed.

Edge cases
----------
- assess_pixels() raises PresentationAttackError for bad dimensions or
  buffers, or an image smaller than MIN_SIDE on either side.
- A completely flat image scores 0.0 (no detail, no pattern); the capture
  quality check rejects such an image separately.

Known limitations
-----------------
- This is a heuristic screen against two kinds of attack, not presentation-
  attack detection in the ISO/IEC 30107 sense. A high-resolution print, a
  replay on a screen too fine for the camera to resolve, a mask, a prosthetic
  or a patterned contact lens leaves no regular pattern and passes (KI-021).
- Calibrated on synthetic attacks (attack_samples.py), which are axis-aligned
  and stronger than many real ones.
- A genuine capture that contains a fine regular pattern -- a patterned
  fabric, a mesh, strong JPEG blocking -- can be flagged.

Examples
--------
::

    from biometrics.features import presentation_attack
    presentation_attack.assess_image("probe_face.pgm")
    # {"pattern_score": 0.04, "threshold": 0.45, "is_attack": False}
"""

from biometrics.codecs import image_loader

CHECKED_MODALITIES = (
    "iris", "face", "ear", "palmprint", "periocular", "finger_vein", "palm_vein", "knuckle",
)
MIN_LAG = 2
MAX_LAG = 8
PATTERN_THRESHOLD = 0.45
MAX_SIDE = 192
MIN_SIDE = 24


class PresentationAttackError(ValueError):
    """Raised when an image cannot be screened."""


def applies_to(modality: str) -> bool:
    """Whether the screen runs for ``modality``."""
    return modality in CHECKED_MODALITIES


def _detail(width: int, height: int, pixels: bytes) -> list:
    side_w, side_h = min(width, MAX_SIDE), min(height, MAX_SIDE)
    x0, y0 = (width - side_w) // 2, (height - side_h) // 2
    rows = [list(pixels[(y0 + y) * width + x0:(y0 + y) * width + x0 + side_w])
            for y in range(side_h)]
    detail = [[0.0] * side_w for _ in range(side_h)]
    for y in range(1, side_h - 1):
        above, here, below = rows[y - 1], rows[y], rows[y + 1]
        line = detail[y]
        for x in range(1, side_w - 1):
            total = (above[x - 1] + above[x] + above[x + 1] + here[x - 1] + here[x]
                     + here[x + 1] + below[x - 1] + below[x] + below[x + 1])
            line[x] = here[x] - total / 9.0
    return detail


def assess_pixels(width: int, height: int, pixels: bytes) -> dict:
    """Score how strongly the image repeats at small spacings, across and down."""
    if (isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0):
        raise PresentationAttackError("width and height must be positive.")
    if len(pixels) != width * height:
        raise PresentationAttackError("pixel buffer does not match dimensions.")
    if width < MIN_SIDE or height < MIN_SIDE:
        raise PresentationAttackError(
            f"image is {width} x {height}; the attack screen needs at least "
            f"{MIN_SIDE} x {MIN_SIDE}.")
    detail = _detail(width, height, pixels)
    h, w = len(detail), len(detail[0])
    energy = sum(v * v for line in detail for v in line)
    if energy <= 0:
        score = 0.0
    else:
        strongest = []
        for dx, dy in ((1, 0), (0, 1)):
            best = -1.0
            for lag in range(MIN_LAG, MAX_LAG + 1):
                total = 0.0
                for y in range(1, h - 1 - lag * dy):
                    line, other = detail[y], detail[y + lag * dy]
                    for x in range(1, w - 1 - lag * dx):
                        total += line[x] * other[x + lag * dx]
                best = max(best, total / energy)
            strongest.append(best)
        score = max(0.0, min(strongest))
    return {"pattern_score": round(score, 4), "threshold": PATTERN_THRESHOLD,
            "is_attack": score >= PATTERN_THRESHOLD}


def assess_image(path) -> dict:
    """Load a PGM/PNG file and screen it."""
    loaded = image_loader.load_image(path)
    return assess_pixels(loaded["width"], loaded["height"], loaded["pixels"])
