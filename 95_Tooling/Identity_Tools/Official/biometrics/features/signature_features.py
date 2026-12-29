"""
File: biometrics/features/signature_features.py

Purpose
-------
Verify a handwritten signature from a pen-tablet recording: both its shape
and how it was written (speed, rhythm and pressure along the way), so that
tracing someone's signature at your own pace still fails.

Public interface:
- class SignatureFeatureError(ValueError) -- Raised when a recording or a
  template cannot be processed.
- extract_from_points(points) -- Template from (t_ms, x, y, pressure) tuples;
  pressure 0 marks pen-up.
- extract_from_file(path) -- Read a CSV recording (columns ``t_ms``, ``x``,
  ``y`` and optionally ``pressure``) and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- POINTS / FEATURE_VECTOR_LENGTH -- The template layout.

Pen-down samples are kept in time order. Position is centred on the
signature's centroid and divided by its RMS radius (size and placement do not
matter), y is flipped so up is positive, and pressure is divided by its
peak. The recording is resampled at POINTS evenly spaced moments of its
pen-down time; velocity at each point is the central difference, divided by
the recording's own RMS speed (overall speed is kept separately as the
duration). The template is the duration, the number of pen lifts, and five
channels per point: x, y, vx, vy, pressure.

compare() aligns the two point sequences with dynamic time warping inside a
band of BAND x POINTS, with cost |dx| + |dy| + VELOCITY_WEIGHT(|dvx| + |dvy|)
+ PRESSURE_WEIGHT|dp|, and scores exp(-mean cost / SHAPE_SCALE). That is
discounted by up to DURATION_WEIGHT for a different duration (falling off
with DURATION_TOLERANCE on a log scale) and by 20% for a different number of
pen lifts.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.text_tables (CSV reading)
Standard library: math.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_file and compare)
Covered by tests: biometrics/tests/test_record_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- POINTS = 96 / CHANNELS = 5 -- FEATURE_VECTOR_LENGTH = 3 + 480 = 483.
- MIN_PEN_DOWN_POINTS = 20 / MIN_DURATION_S = 0.2 / MAX_ROWS = 20,000 /
  MAX_FILE_BYTES = 2 MiB.
- BAND = 0.12, VELOCITY_WEIGHT = 0.5, PRESSURE_WEIGHT = 1.0,
  SHAPE_SCALE = 0.35, DURATION_TOLERANCE = 0.25, DURATION_WEIGHT = 0.3.
- The default match threshold, 0.45, lives in biometrics/engine/modalities.py.

Edge cases
----------
- Repeated timestamps keep the first sample; negative pressure is refused.
- A recording without a pressure column counts every sample as pen-down and
  scores pressure as constant.
- extract_*() raise SignatureFeatureError (or text_tables.TextTableError, a
  ValueError) for a malformed file, too many rows, too few pen-down samples,
  too short a duration, or a pen that did not move.
- compare() raises SignatureFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length or non-finite template, a duration that is
  not positive, or a point count other than POINTS.

Known limitations
-----------------
- One enrolment sample: real systems enrol several signatures and learn how
  much this signer varies; here one tolerance serves everyone.
- Rotation is not normalised; a page turned by more than a few degrees
  lowers the score.
- Tuned and measured on synthetic signatures and synthetic traced forgeries
  only. A skilled forger who practised the rhythm is not modelled.
- The recording file is trusted: a copied file matches (KI-024).

Examples
--------
::

    from biometrics.features import signature_features
    signature_features.compare(signature_features.extract_from_file("alice_signature.csv"),
                               signature_features.extract_from_file("probe.csv"))
"""

import math

from biometrics.codecs import text_tables

POINTS = 96
CHANNELS = 5
MIN_PEN_DOWN_POINTS = 20
MIN_DURATION_S = 0.2
MAX_ROWS = 20000
MAX_FILE_BYTES = 2 * 1024 * 1024
BAND = 0.12
VELOCITY_WEIGHT = 0.5
PRESSURE_WEIGHT = 1.0
SHAPE_SCALE = 0.35
DURATION_TOLERANCE = 0.25
DURATION_WEIGHT = 0.3
HEADER_LENGTH = 3
FEATURE_VECTOR_LENGTH = HEADER_LENGTH + POINTS * CHANNELS
_WHAT = "signature"
MAX_ABS_VALUE = 1.0e9   # tablet coordinates, times and pressures beyond this are not real captures


class SignatureFeatureError(ValueError):
    """Raised when signature extraction or comparison cannot proceed."""


def _interpolate(times: list, values: list, at: float) -> float:
    lo, hi = 0, len(times) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if times[mid] <= at:
            lo = mid
        else:
            hi = mid
    span = times[hi] - times[lo]
    if span <= 0:
        return values[lo]
    w = (at - times[lo]) / span
    return values[lo] * (1 - w) + values[hi] * w


def extract_from_points(points: list) -> list:
    """Template from (t_ms, x, y, pressure) tuples; pressure 0 means the pen was up."""
    if len(points) > MAX_ROWS:
        raise SignatureFeatureError(f"a signature may have at most {MAX_ROWS} samples.")
    for point in points:
        if not all(math.isfinite(v) and abs(v) <= MAX_ABS_VALUE for v in point):
            raise SignatureFeatureError(
                f"signature samples must be finite numbers no larger than {MAX_ABS_VALUE:g} in size.")
    ordered = sorted(points, key=lambda p: p[0])
    lifts = 0
    down = []
    was_down = False
    for t, x, y, pressure in ordered:
        if pressure > 0:
            if down and down[-1][0] == t:
                continue
            down.append((t / 1000.0, x, y, pressure))
            was_down = True
        else:
            if was_down:
                lifts += 1
            was_down = False
    if len(down) < MIN_PEN_DOWN_POINTS:
        raise SignatureFeatureError(
            f"a signature needs at least {MIN_PEN_DOWN_POINTS} pen-down samples; got {len(down)}.")
    start, end = down[0][0], down[-1][0]
    duration = end - start
    if duration < MIN_DURATION_S:
        raise SignatureFeatureError("the signature is too short to compare.")
    cx = sum(p[1] for p in down) / len(down)
    cy = sum(p[2] for p in down) / len(down)
    radius = math.sqrt(sum((p[1] - cx) ** 2 + (p[2] - cy) ** 2 for p in down) / len(down))
    if radius <= 0:
        raise SignatureFeatureError("the pen did not move.")
    peak = max(p[3] for p in down)
    times = [(p[0] - start) / duration for p in down]
    xs = [(p[1] - cx) / radius for p in down]
    ys = [-(p[2] - cy) / radius for p in down]  # tablet y grows downwards
    ps = [p[3] / peak for p in down]
    grid = [k / (POINTS - 1) for k in range(POINTS)]
    rx = [_interpolate(times, xs, g) for g in grid]
    ry = [_interpolate(times, ys, g) for g in grid]
    rp = [_interpolate(times, ps, g) for g in grid]
    vx = [rx[min(k + 1, POINTS - 1)] - rx[max(k - 1, 0)] for k in range(POINTS)]
    vy = [ry[min(k + 1, POINTS - 1)] - ry[max(k - 1, 0)] for k in range(POINTS)]
    speed = math.sqrt(sum(a * a + b * b for a, b in zip(vx, vy)) / POINTS) or 1.0
    vector = [round(duration, 4), float(lifts), float(POINTS)]
    for k in range(POINTS):
        vector.extend((round(rx[k], 5), round(ry[k], 5), round(vx[k] / speed, 5),
                       round(vy[k] / speed, 5), round(rp[k], 5)))
    return vector


def extract_from_file(path) -> list:
    """Read a ``t_ms,x,y[,pressure]`` CSV recording and extract its template."""
    header, rows = text_tables.read_table(path, MAX_FILE_BYTES, _WHAT)
    t_col = text_tables.column(header, ("t_ms", "t", "time_ms"), _WHAT)
    x_col = text_tables.column(header, ("x",), _WHAT)
    y_col = text_tables.column(header, ("y",), _WHAT)
    p_col = text_tables.column(header, ("pressure", "p"), _WHAT, required=False)
    if len(rows) > MAX_ROWS:
        raise SignatureFeatureError(f"a signature may have at most {MAX_ROWS} samples.")
    points = []
    for line, cells in rows:
        pressure = text_tables.number(cells[p_col], line, _WHAT) if p_col is not None else 1.0
        if pressure < 0:
            raise SignatureFeatureError(f"signature line {line}: pressure cannot be negative.")
        points.append((text_tables.number(cells[t_col], line, _WHAT),
                       text_tables.number(cells[x_col], line, _WHAT),
                       text_tables.number(cells[y_col], line, _WHAT), pressure))
    return extract_from_points(points)


def _frames(values: list) -> list:
    body = values[HEADER_LENGTH:]
    return [body[k * CHANNELS:(k + 1) * CHANNELS] for k in range(POINTS)]


def _dtw(a: list, b: list) -> float:
    """Mean per-step cost along the best alignment inside a Sakoe-Chiba band."""
    band = max(1, int(BAND * POINTS))
    inf = float("inf")
    previous = [inf] * (POINTS + 1)
    previous_len = [0] * (POINTS + 1)
    previous[0] = 0.0
    for i in range(1, POINTS + 1):
        current = [inf] * (POINTS + 1)
        current_len = [0] * (POINTS + 1)
        fa = a[i - 1]
        for j in range(max(1, i - band), min(POINTS, i + band) + 1):
            fb = b[j - 1]
            cost = (abs(fa[0] - fb[0]) + abs(fa[1] - fb[1])
                    + VELOCITY_WEIGHT * (abs(fa[2] - fb[2]) + abs(fa[3] - fb[3]))
                    + PRESSURE_WEIGHT * abs(fa[4] - fb[4]))
            options = ((previous[j - 1], previous_len[j - 1]), (previous[j], previous_len[j]),
                       (current[j - 1], current_len[j - 1]))
            best, length = min(options, key=lambda o: o[0])
            current[j] = best + cost
            current_len[j] = length + 1
        previous, previous_len = current, current_len
    return previous[POINTS] / max(1, previous_len[POINTS])


def compare(vector_a: list, vector_b: list) -> float:
    """Shape-and-motion agreement after time warping, discounted by duration difference, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise SignatureFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b) or a[0] <= 0 or b[0] <= 0:
        return 0.0
    if a[2] != POINTS or b[2] != POINTS:
        return 0.0
    shape = math.exp(-_dtw(_frames(a), _frames(b)) / SHAPE_SCALE)
    timing = math.exp(-abs(math.log(a[0] / b[0])) / DURATION_TOLERANCE)
    lifts = 1.0 if a[1] == b[1] else 0.8
    return shape * ((1 - DURATION_WEIGHT) + DURATION_WEIGHT * timing) * lifts
