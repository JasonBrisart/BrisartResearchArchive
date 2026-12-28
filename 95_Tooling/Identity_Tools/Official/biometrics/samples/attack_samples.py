"""
File: biometrics/samples/attack_samples.py

Purpose
-------
Make synthetic presentation attacks from a genuine image, so the
presentation-attack screen and its tests have something to catch: a photo
shown on a screen and re-photographed, and a halftone print of a photo held up
to the camera.

Public interface:
- class AttackSampleError(ValueError) -- Raised on invalid parameters.
- screen_replay(image, pitch=3, strength=0.35) -- The image as a phone or
  monitor shows it to a camera: a visible pixel grid, slight softening and a
  brightness lift.
- halftone_print(image, cell=4) -- The image printed as halftone dots on
  paper and re-photographed.
- ATTACKS -- Name -> function, for loops in tests and benchmarks.

``image`` is a ``{"width", "height", "pixels"}`` dict as the generators in
sample_generator.py and body_samples.py return; the result has the same
shape and size.

Communication / relationships
-----------------------------
Depends on (project modules): none.
Standard library: none.
Imported by: no runtime module; tests and benchmarks only.
Covered by tests: biometrics/tests/test_presentation_attack.py.

Settings / parameters
---------------------
- pitch -- Screen pixel-grid spacing in image pixels (2-8).
- strength -- How dark the grid lines are, as a share of the pixel (0-1).
- cell -- Halftone cell size in image pixels (3-8).

Edge cases
----------
- Both functions raise AttackSampleError for a pitch or cell outside its
  range, a strength outside 0-1, or a malformed image dict.

Known limitations
-----------------
- Two simple, axis-aligned attack models. Real screens, printers and cameras
  add rotation, moire, colour and focus effects these do not model, and many
  attacks (masks, high-resolution prints, patterned contact lenses) leave no
  such pattern at all.

Examples
--------
::

    from biometrics.samples import attack_samples, body_samples
    genuine = body_samples.generate_ear_pixels("alice")
    replay = attack_samples.screen_replay(genuine)
"""


class AttackSampleError(ValueError):
    """Raised on invalid attack-sample parameters."""


def _check(image: dict) -> tuple:
    try:
        width, height, pixels = image["width"], image["height"], image["pixels"]
    except (TypeError, KeyError) as exc:
        raise AttackSampleError("image must have width, height and pixels.") from exc
    if not isinstance(width, int) or not isinstance(height, int) or width <= 0 or height <= 0:
        raise AttackSampleError("width and height must be positive whole numbers.")
    if len(pixels) != width * height:
        raise AttackSampleError("pixel buffer does not match dimensions.")
    return width, height, pixels


def _clip(value: float) -> int:
    return 0 if value < 0 else 255 if value > 255 else int(value)


def screen_replay(image: dict, pitch: int = 3, strength: float = 0.35) -> dict:
    """The image as a screen shows it to a camera: grid lines every ``pitch`` pixels."""
    width, height, pixels = _check(image)
    if isinstance(pitch, bool) or not isinstance(pitch, int) or not 2 <= pitch <= 8:
        raise AttackSampleError("pitch must be a whole number from 2 to 8.")
    if not 0.0 <= strength <= 1.0:
        raise AttackSampleError("strength must be between 0 and 1.")
    out = bytearray(width * height)
    for y in range(height):
        for x in range(width):
            total = count = 0
            for yy in range(max(0, y - 1), min(height, y + 2)):
                for xx in range(max(0, x - 1), min(width, x + 2)):
                    total += pixels[yy * width + xx]
                    count += 1
            value = 30 + 0.85 * (total / count)  # screens lift the blacks
            if x % pitch == 0 or y % pitch == 0:
                value *= 1.0 - strength
            out[y * width + x] = _clip(value)
    return {"width": width, "height": height, "pixels": bytes(out)}


def halftone_print(image: dict, cell: int = 4) -> dict:
    """The image as halftone dots: each ``cell`` square becomes one dark dot on paper."""
    width, height, pixels = _check(image)
    if isinstance(cell, bool) or not isinstance(cell, int) or not 3 <= cell <= 8:
        raise AttackSampleError("cell must be a whole number from 3 to 8.")
    out = bytearray(width * height)
    centre = (cell - 1) / 2
    for cy in range(0, height, cell):
        for cx in range(0, width, cell):
            total = count = 0
            for y in range(cy, min(height, cy + cell)):
                for x in range(cx, min(width, cx + cell)):
                    total += pixels[y * width + x]
                    count += 1
            ink = 1.0 - (total / count) / 255.0
            radius_sq = ink * cell * cell / 3.0
            for y in range(cy, min(height, cy + cell)):
                for x in range(cx, min(width, cx + cell)):
                    inside = (x - cx - centre) ** 2 + (y - cy - centre) ** 2 <= radius_sq
                    out[y * width + x] = 45 if inside else 225
    return {"width": width, "height": height, "pixels": bytes(out)}


ATTACKS = {"screen_replay": screen_replay, "halftone_print": halftone_print}
