"""
File: biometrics/features/gait_features.py

Purpose
-------
Recognise a person by the way they walk, from a BRVID clip of them walking
past a still camera: the average shape of their moving silhouette (a "gait
energy image") and the time one full stride takes.

Public interface:
- class GaitFeatureError(ValueError) -- Raised when a clip or a template
  cannot be processed.
- extract_from_frames(width, height, frame_rate, frames) -- Template from
  decoded grayscale frames.
- extract_from_video(path) -- Read a BRVID file and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- GEI_ROWS / GEI_COLS / FEATURE_VECTOR_LENGTH -- The template layout.

The background is the per-pixel median over the clip, which holds as long as
the walker keeps moving. In each frame, pixels more than FOREGROUND_STEP gray
levels from the background are the walker; a frame is skipped when the
walker is too small, too large, or touches the edge of the picture. The
walker's box is scaled to GEI_ROWS rows high and centred on their middle,
keeping proportions, and the clip's silhouettes are averaged into the energy
image (Han and Bhanu, 2006). The box's width-to-height ratio swells with
every step, so twice the first autocorrelation peak of that ratio, refined
to a fraction of a frame, gives the stride time.

compare() takes the mean absolute difference of the energy images at the
best of a +/- MAX_SHIFT column shift, scores exp(-difference / SHAPE_SCALE),
and discounts it by up to CYCLE_WEIGHT when the stride times differ (falling
off with CYCLE_TOLERANCE on a log scale).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.video (BRVID reading)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_video and compare)
Covered by tests: biometrics/tests/test_body_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- GEI_ROWS = 32 / GEI_COLS = 22 -- Energy-image size (704 values).
- MIN_FRAMES = 16 / MAX_FRAMES = 120 / MIN_USABLE_FRAMES = 12 /
  MIN_FRAME_RATE = 5 -- Clip requirements; frames past MAX_FRAMES are
  ignored.
- FOREGROUND_STEP = 30 -- Gray-level difference that marks the walker.
- MIN_BODY_FRACTION = 0.002 / MAX_BODY_FRACTION = 0.4 -- Usable walker size
  as a share of the frame.
- MAX_SHIFT = 1, SHAPE_SCALE = 0.05, CYCLE_TOLERANCE = 0.08,
  CYCLE_WEIGHT = 0.3 -- Scoring.
- FEATURE_VECTOR_LENGTH = 706 -- Energy image, stride seconds, mean
  width-to-height ratio (kept for inspection; not compared).
- The default match threshold, 0.56, lives in biometrics/engine/modalities.py.

Edge cases
----------
- extract_from_frames() raises GaitFeatureError for a low frame rate, too few
  frames, a frame of the wrong size, too few usable frames, a walker whose
  shape never changes, or no repeating stride.
- extract_from_video() lets BRVID read errors (VideoFormatError, a
  ValueError) through.
- compare() raises GaitFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length template, non-finite values or a stride time
  that is not positive.

Known limitations
-----------------
- Needs a fixed camera, a still background, one person, side-on walking and
  at least two full strides in view. Clothing, bags, footwear, slope and
  walking speed change gait; the benchmark does not model them.
- The video liveness gate is not applied; a gait clip must show movement to be
  extracted at all, but a replayed recording is not detected (KI-021).
- Tuned and measured on synthetic walkers only.

Examples
--------
::

    from biometrics.features import gait_features
    gait_features.compare(gait_features.extract_from_video("alice_gait.brvid"),
                          gait_features.extract_from_video("probe.brvid"))
"""

import math

from biometrics.codecs import video as video_codec

GEI_ROWS = 32
GEI_COLS = 22
MIN_FRAMES = 16
MAX_FRAMES = 120
MIN_FRAME_RATE = 5
FOREGROUND_STEP = 30
MIN_BODY_FRACTION = 0.002
MAX_BODY_FRACTION = 0.4
MIN_USABLE_FRAMES = 12
MAX_SHIFT = 1
SHAPE_SCALE = 0.05
CYCLE_TOLERANCE = 0.08
CYCLE_WEIGHT = 0.3
GEI_LENGTH = GEI_ROWS * GEI_COLS
FEATURE_VECTOR_LENGTH = GEI_LENGTH + 2


class GaitFeatureError(ValueError):
    """Raised when gait extraction or comparison cannot proceed."""


def _background(width: int, height: int, frames: list) -> list:
    middle = len(frames) // 2
    return [sorted(frame[i] for frame in frames)[middle] for i in range(width * height)]


def _silhouette(width, height, frame, background):
    """(normalised silhouette, bbox width over height), or None for an unusable frame."""
    mask = [abs(frame[i] - background[i]) > FOREGROUND_STEP for i in range(width * height)]
    count = sum(mask)
    if not MIN_BODY_FRACTION * width * height <= count <= MAX_BODY_FRACTION * width * height:
        return None
    ys = [i // width for i in range(width * height) if mask[i]]
    xs = [i % width for i in range(width * height) if mask[i]]
    top, bottom = min(ys), max(ys)
    left, right = min(xs), max(xs)
    if left == 0 or right == width - 1 or top == 0 or bottom == height - 1:
        return None  # walker partly out of frame
    tall = bottom - top + 1
    if tall < GEI_ROWS // 2:
        return None
    centre = sum(xs) / len(xs)
    scale = tall / GEI_ROWS
    out = []
    for r in range(GEI_ROWS):
        y = top + int((r + 0.5) * scale)
        for c in range(GEI_COLS):
            x = int(centre + (c - GEI_COLS / 2 + 0.5) * scale)
            out.append(1.0 if 0 <= x < width and mask[y * width + x] else 0.0)
    return out, (right - left + 1) / tall


def _cycle_seconds(widths: list, frame_rate: int) -> float:
    """Seconds per gait cycle (two steps): twice the first autocorrelation peak of stride width."""
    n = len(widths)
    mean = sum(widths) / n
    centred = [w - mean for w in widths]
    energy = sum(v * v for v in centred)
    if energy <= 0:
        raise GaitFeatureError("the figure's stride does not change; is the person walking?")
    corr = [sum(centred[i] * centred[i + lag] for i in range(n - lag)) / energy
            for lag in range(n // 2 + 1)]
    for lag in range(2, len(corr) - 1):
        if corr[lag] > corr[lag - 1] and corr[lag] >= corr[lag + 1] and corr[lag] > 0.1:
            left, mid, right = corr[lag - 1], corr[lag], corr[lag + 1]
            bend = left - 2 * mid + right
            offset = 0.5 * (left - right) / bend if bend < 0 else 0.0
            return 2 * (lag + offset) / frame_rate
    raise GaitFeatureError("no repeating stride found; the clip needs at least two full steps.")


def extract_from_frames(width: int, height: int, frame_rate, frames: list) -> list:
    """Template: gait energy image, then cycle seconds and mean width-to-height ratio.

    ``frame_rate`` may be fractional (BRVID002 stores rates such as 29.97).
    """
    if (isinstance(frame_rate, bool) or not isinstance(frame_rate, (int, float))
            or not math.isfinite(frame_rate) or frame_rate < MIN_FRAME_RATE):
        raise GaitFeatureError(f"frame rate must be at least {MIN_FRAME_RATE} frames per second.")
    if len(frames) < MIN_FRAMES:
        raise GaitFeatureError(f"a gait clip needs at least {MIN_FRAMES} frames; got {len(frames)}.")
    frames = frames[:MAX_FRAMES]
    if any(len(frame) != width * height for frame in frames):
        raise GaitFeatureError("a frame does not match the clip dimensions.")
    background = _background(width, height, frames)
    silhouettes, ratios = [], []
    for frame in frames:
        result = _silhouette(width, height, frame, background)
        if result is None:
            continue
        silhouettes.append(result[0])
        ratios.append(result[1])
    if len(silhouettes) < MIN_USABLE_FRAMES:
        raise GaitFeatureError(
            f"only {len(silhouettes)} frames show the whole walker against a still background; "
            f"{MIN_USABLE_FRAMES} are needed.")
    gei = [round(sum(s[i] for s in silhouettes) / len(silhouettes), 4) for i in range(GEI_LENGTH)]
    cycle = _cycle_seconds(ratios, frame_rate)
    return gei + [round(cycle, 4), round(sum(ratios) / len(ratios), 4)]


def extract_from_video(path) -> list:
    """Read a BRVID clip and extract its gait template."""
    decoded = video_codec.read_video(path)
    return extract_from_frames(decoded["width"], decoded["height"], decoded["frame_rate"], decoded["frames"])


def _shifted(gei: list, shift: int) -> list:
    out = []
    for r in range(GEI_ROWS):
        for c in range(GEI_COLS):
            source = c - shift
            out.append(gei[r * GEI_COLS + source] if 0 <= source < GEI_COLS else 0.0)
    return out


def compare(vector_a: list, vector_b: list) -> float:
    """Energy-image agreement, discounted by any difference in walking rhythm, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise GaitFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b):
        return 0.0
    cycle_a, cycle_b = a[GEI_LENGTH], b[GEI_LENGTH]
    if cycle_a <= 0 or cycle_b <= 0:
        return 0.0
    gei_a, gei_b = a[:GEI_LENGTH], b[:GEI_LENGTH]
    difference = min(
        sum(abs(p - q) for p, q in zip(gei_a, _shifted(gei_b, s))) / GEI_LENGTH
        for s in range(-MAX_SHIFT, MAX_SHIFT + 1))
    shape = math.exp(-difference / SHAPE_SCALE)
    rhythm = math.exp(-abs(math.log(cycle_a / cycle_b)) / CYCLE_TOLERANCE)
    return shape * ((1 - CYCLE_WEIGHT) + CYCLE_WEIGHT * rhythm)
