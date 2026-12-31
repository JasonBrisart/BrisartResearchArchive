"""
Brisart Research Archive -- Identity Tools: experimental picture readers.

Purpose
-------
Templates for the EXPERIMENTAL picture modalities added in 1.51.0 (see
biometrics.engine.catalogue). Two readers cover them:

- Texture (TEXTURE): toe and foot prints, lip and tongue prints, nail beds,
  back-of-hand, wrist, retina and eye-white veins, eyebrow shape, face heat
  maps, skin texture, teeth and marks/tattoos. The picture is area-resized
  to a square, locally normalised (so lighting does not matter), and
  described by soft gradient-direction histograms over a grid of cells --
  the same building blocks the knuckle and ear readers use -- plus a coarse
  grid of z-scored brightness, which carries where heat, marks and vessels
  sit. Ridged and veined patterns are told apart by the direction and
  position of their edges.
- Silhouette (SILHOUETTE): body proportions and posture. The person is the
  set of pixels that differ from the picture's border; the template is the
  width of the body and the sideways position of its centre in BANDS
  horizontal bands, each divided by the body's height, plus its aspect.

Communication / relationships
-----------------------------
- Reads pictures with biometrics.codecs.image_loader; resizes with
  biometrics.codecs.image_tools.resize_area; uses
  biometrics.features.gradient_histograms.
- READERS maps each modality to (extract_from_path, compare, vector length);
  biometrics.engine.modalities registers them.

Settings / parameters
---------------------
- TEXTURE -- modality -> (side, grid): the resized side in pixels and the
  number of cells across. Finer ridges get a finer grid.
- BINS = 8 directions; NORMALISE_WINDOW = 9; EDGE_FLOOR = 0.25.
- BANDS = 32; FOREGROUND_STEP = 40 grey levels from the border mean.
- MIN_SIDE = 24 pixels; MIN_FOREGROUND_SHARE = 0.03.

Edge cases
----------
- A picture smaller than MIN_SIDE on either side, or of one flat colour,
  raises ExperimentalImageError.
- A silhouette with almost no foreground raises ExperimentalImageError.
- Templates of different lengths, or holding a non-number or a non-finite
  value, compare as 0.0 (guarded); scores are kept in [0, 1].

Known limitations
-----------------
- Thresholds are set from synthetic captures only; no reader here has been
  measured on real people.
- Texture templates expect the same framing and orientation each time; no
  reader here finds or aligns the body part, so crop and rotate first.
- The silhouette needs the person against a plain background; a busy
  background is counted as body.

Examples
--------
::

    from biometrics.features import experimental_image_features as images
    extract, compare, length = images.READERS["toe_print"]
    score = compare(extract("toe_a.png"), extract("toe_b.png"))
"""

import math

from biometrics.codecs import image_loader, image_tools
from biometrics.features import gradient_histograms as gh

TEXTURE = {
    "toe_print": (64, 6), "footprint": (64, 6), "lip_print": (64, 6), "tongue_print": (64, 5),
    "nail_bed": (64, 6), "dorsal_hand_vein": (64, 5), "wrist_vein": (64, 5), "retina": (64, 6),
    "sclera_vein": (64, 6), "eyebrow_shape": (64, 5), "face_thermal": (48, 4), "skin_texture": (64, 6),
    "dental": (64, 6), "marks_and_tattoos": (64, 5),
}
SILHOUETTE = ("body_shape", "posture")
BINS = 8
NORMALISE_WINDOW = 9
NORMALISE_FLOOR = 8.0
EDGE_FLOOR = 0.25
BRIGHTNESS_GRID = 6
BRIGHTNESS_WEIGHT = 0.5
BANDS = 32
FOREGROUND_STEP = 40
MIN_SIDE = 24
MIN_FOREGROUND_SHARE = 0.03


class ExperimentalImageError(ValueError):
    """Raised for a picture an experimental reader cannot use."""


def _load(path) -> tuple:
    loaded = image_loader.load_image(path)
    width, height, pixels = loaded["width"], loaded["height"], loaded["pixels"]
    if width < MIN_SIDE or height < MIN_SIDE:
        raise ExperimentalImageError(f"the picture is {width} x {height}; at least {MIN_SIDE} x {MIN_SIDE} "
                                     "is needed.")
    if max(pixels) - min(pixels) < 8:
        raise ExperimentalImageError("the picture is one flat colour.")
    return width, height, pixels


def _unit(values: list) -> list:
    norm = math.sqrt(sum(v * v for v in values))
    return [v / norm for v in values] if norm else list(values)


def texture_from_pixels(width: int, height: int, pixels: bytes, side: int, grid: int) -> list:
    small = image_tools.resize_area(width, height, bytes(pixels), side, side)
    rows = gh.to_rows(side, side, small)
    field = gh.gradient_field(gh.local_normalise(rows, NORMALISE_WINDOW, NORMALISE_FLOOR), BINS, soft=True)
    hist, _quality = gh.cell_histograms(field, (0, 0, side, side), (grid, grid), BINS, EDGE_FLOOR, 0.5)
    cell = side // BRIGHTNESS_GRID
    means = [sum(rows[y][x] for y in range(r * cell, (r + 1) * cell) for x in range(c * cell, (c + 1) * cell))
             / (cell * cell) for r in range(BRIGHTNESS_GRID) for c in range(BRIGHTNESS_GRID)]
    centre = sum(means) / len(means)
    spread = math.sqrt(sum((m - centre) ** 2 for m in means) / len(means)) or 1.0
    brightness = [BRIGHTNESS_WEIGHT * v for v in _unit([(m - centre) / spread for m in means])]
    return _unit(hist) + brightness


def _texture_reader(modality: str):
    side, grid = TEXTURE[modality]

    def extract(path) -> list:
        return texture_from_pixels(*_load(path), side, grid)
    extract.__name__ = f"extract_{modality}"
    return extract, grid * grid * BINS + BRIGHTNESS_GRID * BRIGHTNESS_GRID


def compare_texture(vector_a: list, vector_b: list) -> float:
    """Correlation of two texture templates, clamped to [0, 1]."""
    if len(vector_a) != len(vector_b) or not vector_a:
        return 0.0
    return max(0.0, gh.correlation(list(vector_a), list(vector_b)))


def silhouette_from_pixels(width: int, height: int, pixels: bytes) -> list:
    border = [pixels[x] for x in range(width)] + [pixels[(height - 1) * width + x] for x in range(width)]
    border += [pixels[y * width] for y in range(height)] + [pixels[y * width + width - 1] for y in range(height)]
    background = sum(border) / len(border)
    body = [abs(v - background) > FOREGROUND_STEP for v in pixels]
    if sum(body) < MIN_FOREGROUND_SHARE * width * height:
        raise ExperimentalImageError("no person stands out from the background.")
    rows = [y for y in range(height) if any(body[y * width:(y + 1) * width])]
    top, bottom = rows[0], rows[-1] + 1
    cols = [x for x in range(width) if any(body[y * width + x] for y in range(top, bottom))]
    tall = bottom - top
    widths, centres = [], []
    left_all, right_all = cols[0], cols[-1] + 1
    middle = (left_all + right_all) / 2
    for band in range(BANDS):
        y0 = top + band * tall // BANDS
        y1 = max(y0 + 1, top + (band + 1) * tall // BANDS)
        count = total = 0
        for y in range(y0, y1):
            for x in range(width):
                if body[y * width + x]:
                    count += 1
                    total += x
        widths.append(count / (y1 - y0) / tall)
        centres.append(((total / count) - middle) / tall if count else 0.0)
    return widths + centres + [(right_all - left_all) / tall]


def extract_silhouette(path) -> list:
    return silhouette_from_pixels(*_load(path))


def _silhouette_compare(width_weight: float, centre_weight: float, scale: float):
    def compare(vector_a: list, vector_b: list) -> float:
        if len(vector_a) != len(vector_b) or len(vector_a) != SILHOUETTE_LENGTH:
            return 0.0
        dw = sum((a - b) ** 2 for a, b in zip(vector_a[:BANDS], vector_b[:BANDS])) / BANDS
        dc = sum((a - b) ** 2 for a, b in zip(vector_a[BANDS:2 * BANDS], vector_b[BANDS:2 * BANDS])) / BANDS
        da = (vector_a[-1] - vector_b[-1]) ** 2
        return math.exp(-scale * math.sqrt(width_weight * (dw + da) + centre_weight * dc))
    return compare


SILHOUETTE_LENGTH = 2 * BANDS + 1
compare_body_shape = _silhouette_compare(1.0, 0.25, 40.0)
compare_posture = _silhouette_compare(0.25, 1.0, 40.0)

def guarded(compare):
    """``compare`` made safe for any two templates: different lengths, a
    non-number, a non-finite value or values too large to compare score
    0.0, and the score is kept in
    [0, 1]. Templates come out of sealed storage, so a damaged one must
    lower the score, never raise or return NaN."""
    def safe(vector_a, vector_b) -> float:
        try:
            if len(vector_a) != len(vector_b) or not vector_a:
                return 0.0
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in list(vector_a) + list(vector_b)):
                return 0.0
        except TypeError:
            return 0.0
        try:
            score = compare(vector_a, vector_b)
        except (OverflowError, ZeroDivisionError):        # values too large to square
            return 0.0
        return min(1.0, max(0.0, score)) if math.isfinite(score) else 0.0
    safe.__name__ = getattr(compare, "__name__", "compare")
    return safe


READERS = {}
for _modality in TEXTURE:
    _extract, _length = _texture_reader(_modality)
    READERS[_modality] = (_extract, guarded(compare_texture), _length)
READERS["body_shape"] = (extract_silhouette, guarded(compare_body_shape), SILHOUETTE_LENGTH)
READERS["posture"] = (extract_silhouette, guarded(compare_posture), SILHOUETTE_LENGTH)
