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
scoring at or above PATTERN_THRESHOLD is treated as an attack. A picture larger
than MAX_SIDE is assessed on up to five MAX_SIDE squares, at full resolution
because shrinking would erase the pattern: its centre and its four corners.
The highest square counts, so a pattern over only part of the picture is still
seen. (Before 1.54.0 only the centre square was assessed, and spacings above 8
pixels were not searched, so a grid of spacing 9 or more, or one outside the
centre of a large picture, scored as if it were not there.)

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
- MIN_LAG = 2 / MAX_LAG = 16 -- Pattern spacings searched, in pixels.
- PATTERN_THRESHOLD = 0.45 -- On synthetic data (8 people x 4 captures x 7
  modalities) the 224 genuine captures scored at most 0.24, and the 448
  screen replays (pitch 2-5) and halftone prints (cell 3-6) made from them at
  least 0.52. With the 1.54.0 spacings (up to 16) and squares, genuine
  synthetic captures of the eight screened modalities still scored at most
  0.25, and a dark grid (60% off each line pixel) at spacing 9 to 12 scored at
  least 0.55.
- MAX_SIDE = 192 -- Side of each square assessed.
- MIN_SIDE = 24 -- Smallest image assessed.

Edge cases
----------
- assess_pixels() raises PresentationAttackError for bad dimensions or
  buffers, or an image smaller than MIN_SIDE on either side.
- A completely flat image scores 0.0 (no detail, no pattern); the capture
  quality check rejects such an image separately.
- A picture whose sides are 24 to MAX_SIDE is assessed as one square, so the
  corner squares only exist for larger pictures.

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
- A faint pattern escapes: a grid that takes only 35% off a pixel at spacing
  9 to 12 scored 0.38 to 0.42 on a synthetic periocular picture, and a
  dark one at spacing 16 scored 0.42 (KI-057).
- Only eight modalities are screened. The other image modalities, including
  fingerprint and the experimental pictures, are not: their synthetic
  genuine captures score up to 0.64 on this measure, too close to the
  threshold to screen without turning real people away (KI-057).

Examples
--------
::

    from biometrics.features import presentation_attack
    presentation_attack.assess_image("probe_face.pgm")
    # {"pattern_score": 0.04, "threshold": 0.45, "is_attack": False}
"""

import operator

from biometrics.codecs import image_loader

CHECKED_MODALITIES = (
    "iris", "face", "ear", "palmprint", "periocular", "finger_vein", "palm_vein", "knuckle",
)
MIN_LAG = 2
MAX_LAG = 16
PATTERN_THRESHOLD = 0.45
MAX_SIDE = 192
MIN_SIDE = 24


class PresentationAttackError(ValueError):
    """Raised when an image cannot be screened."""


def applies_to(modality: str) -> bool:
    """Whether the screen runs for ``modality``."""
    return modality in CHECKED_MODALITIES


def _tiles(width: int, height: int) -> list:
    """The squares assessed: the centre, and for a larger image the four corners too."""
    side_w, side_h = min(width, MAX_SIDE), min(height, MAX_SIDE)
    centre = ((width - side_w) // 2, (height - side_h) // 2)
    corners = [(0, 0), (width - side_w, 0), (0, height - side_h), (width - side_w, height - side_h)]
    tiles = [centre]
    for corner in corners:
        if corner not in tiles:
            tiles.append(corner)
    return [(x, y, side_w, side_h) for x, y in tiles]


def _detail(width: int, pixels: bytes, x0: int, y0: int, side_w: int, side_h: int) -> list:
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


def _tile_score(detail: list) -> float:
    h, w = len(detail), len(detail[0])
    energy = sum(v * v for line in detail for v in line)
    if energy <= 0:
        return 0.0
    strongest = []
    for dx, dy in ((1, 0), (0, 1)):
        best = -1.0
        for lag in range(MIN_LAG, MAX_LAG + 1):
            if w - 1 - lag * dx <= 1 or h - 1 - lag * dy <= 1:
                break
            total = 0.0
            for y in range(1, h - 1 - lag * dy):
                line, other = detail[y], detail[y + lag * dy]
                total += sum(map(operator.mul, line[1:w - 1 - lag * dx],
                                 other[1 + lag * dx:w - 1]))
            best = max(best, total / energy)
        strongest.append(best)
    return max(0.0, min(strongest))


def assess_pixels(width: int, height: int, pixels: bytes) -> dict:
    """Score how strongly the image repeats at small spacings, across and down.

    The highest score over the assessed squares is kept, so a pattern that
    covers only part of the picture still counts.
    """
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
    score = max(_tile_score(_detail(width, pixels, *tile)) for tile in _tiles(width, height))
    return {"pattern_score": round(score, 4), "threshold": PATTERN_THRESHOLD,
            "is_attack": score >= PATTERN_THRESHOLD}


def assess_image(path) -> dict:
    """Load a PGM/PNG file and screen it."""
    loaded = image_loader.load_image(path)
    return assess_pixels(loaded["width"], loaded["height"], loaded["pixels"])
