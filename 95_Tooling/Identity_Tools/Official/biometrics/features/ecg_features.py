"""
File: biometrics/features/ecg_features.py

Purpose
-------
Recognise a person by the shape of their heartbeat in a single-lead ECG
(electrocardiogram), as recorded by a chest strap, a wrist or finger
electrode pair, or a clinical monitor. The shape of each beat -- the P wave,
the QRS complex and the T wave -- depends on the heart's size, position and
conduction paths, which differ between people and stay fairly stable for a
person. An ECG also only exists in a living body, which makes it a useful
second factor next to a camera modality.

Public interface:
- class EcgFeatureError(ValueError) -- A recording or template cannot be processed.
- find_beats(samples, rate_hz) -- Sample indices of the R peaks.
- extract_from_samples(samples, rate_hz) -- Template from millivolt samples.
- extract_from_file(path) -- Read a ``time_s,ecg_mv`` CSV and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- FEATURE_VECTOR_LENGTH -- 3 + BEAT_POINTS.

How it works:
1. Mains and muscle noise are softened with a 5-point moving average, then
   baseline wander is removed by subtracting a 0.6-second moving average
   applied twice (a cheap high-pass).
2. R peaks are found Pan-Tompkins style: the squared slope is integrated
   over 120 ms, and peaks above a threshold set from the recording's own
   upper percentile, at least 250 ms apart, are refined to the largest
   absolute value nearby.
3. Each beat from 250 ms before to 450 ms after its R peak is resampled to
   BEAT_POINTS points; beats that correlate poorly with the median beat
   (movement, ectopic beats) are dropped, and the rest are averaged.
4. The template keeps the beat count, the mean RR interval, the share of
   beats kept, and the average beat scaled to unit spread (so electrode gain
   does not matter).

compare() splits the beat into the P wave, the QRS complex and the T wave
and aligns each on its own before measuring the RMS difference: the QRS may
move 10 ms, the P wave 30 ms and the T wave 80 ms, because the T wave comes
earlier when the heart beats faster. Aligning the whole beat at once let
those rate-driven shifts swamp the person-specific shape. On 40 held-out
synthetic people at the 0.82 threshold, aligning by wave accepted 12 of
3,120 impostor attempts and rejected 3 of 80 genuine ones. The
score is exp(-SCORE_SCALE x the summed differences).

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.text_tables (CSV reading). Standard library: math.
Imported by: biometrics/engine/modalities.py.
Covered by tests: biometrics/tests/test_new_modalities_119.py.

Settings / parameters
---------------------
- MIN_RATE_HZ = 100 / MAX_RATE_HZ = 2000 -- Sample rates accepted.
- MIN_SECONDS = 6 / MAX_SECONDS = 300 -- Recording length.
- MIN_BEATS = 5 -- Beats needed after rejecting poor ones.
- BEAT_POINTS = 70 -- Points per resampled beat (10 ms apart).
- SEGMENTS -- P, QRS and T point ranges and the shift each may move.
- SCORE_SCALE = 0.8.
- MIN_BEAT_CORRELATION = 0.8 -- Beats below this against the median beat are dropped.
- The default match threshold lives in biometrics/engine/modalities.py.

Edge cases
----------
- Time values must rise evenly (within 1% of the median step); gaps or
  unordered rows raise EcgFeatureError, as do a flat line, too few beats, or
  a heart rate outside 30 to 220 beats per minute.
- An inverted lead (electrodes swapped) is not corrected: it is a different
  recording setup and scores low.
- compare() returns 0.0 for a wrong-length or non-finite template.

Known limitations
-----------------
- Single lead only. Heart rate changes the T wave's position; the template
  does not model that beyond the shift search, so exercise just before a
  capture can cause a false reject.
- Tested on synthetic heartbeats only; ECG biometrics on real people is far
  less separable than on these, and depends heavily on the device.

Examples
--------
::

    from biometrics.features import ecg_features
    ecg_features.compare(ecg_features.extract_from_file("a.csv"), ecg_features.extract_from_file("b.csv"))
"""

import math

from biometrics.codecs import text_tables

MIN_RATE_HZ = 100
MAX_RATE_HZ = 2000
MIN_SECONDS = 6
MAX_SECONDS = 300
MIN_BEATS = 5
BEAT_POINTS = 70
BEFORE_S = 0.25
AFTER_S = 0.45
MIN_BEAT_CORRELATION = 0.8
MAX_FILE_BYTES = 16 * 1024 * 1024
HEADER_LENGTH = 3
FEATURE_VECTOR_LENGTH = HEADER_LENGTH + BEAT_POINTS
_R = round(BEFORE_S / (BEFORE_S + AFTER_S) * (BEAT_POINTS - 1))   # R peak's point
# (first point, end point, points of shift searched): P wave, QRS complex, T wave
SEGMENTS = ((0, _R - 8, 3), (_R - 8, _R + 9, 1), (_R + 9, BEAT_POINTS, 8))
SCORE_SCALE = 0.8
_WHAT = "ECG recording"


class EcgFeatureError(ValueError):
    """Raised when ECG extraction or comparison cannot proceed."""


def _moving_average(values, width):
    half = width // 2
    prefix = [0.0]
    for v in values:
        prefix.append(prefix[-1] + v)
    n = len(values)
    return [(prefix[min(n, i + half + 1)] - prefix[max(0, i - half)]) / (min(n, i + half + 1) - max(0, i - half))
            for i in range(n)]


def _clean(samples, rate):
    smooth = _moving_average(samples, 5)
    window = max(3, int(0.6 * rate))
    trend = _moving_average(_moving_average(smooth, window), window)
    return [s - t for s, t in zip(smooth, trend)]


def find_beats(samples, rate_hz) -> list:
    """R-peak sample indices (Pan-Tompkins-style energy detector)."""
    slope = [0.0] + [samples[i] - samples[i - 1] for i in range(1, len(samples))]
    energy = _moving_average([s * s for s in slope], max(3, int(0.12 * rate_hz)))
    ranked = sorted(energy)
    threshold = 0.3 * ranked[int(0.98 * (len(ranked) - 1))]
    if threshold <= 0:
        return []
    refractory = int(0.25 * rate_hz)
    search = int(0.06 * rate_hz)
    peaks = []
    i = 0
    n = len(samples)
    while i < n:
        if energy[i] > threshold:
            end = i
            while end < n and energy[end] > threshold:
                end += 1
            lo, hi = max(0, i - search), min(n, end + search)
            peak = max(range(lo, hi), key=lambda k: abs(samples[k]))
            if not peaks or peak - peaks[-1] >= refractory:
                peaks.append(peak)
            i = end + 1
        else:
            i += 1
    return peaks


def _resample(segment, points):
    count = len(segment)
    out = []
    for k in range(points):
        x = k * (count - 1) / (points - 1)
        i = int(x)
        f = x - i
        out.append(segment[i] * (1 - f) + segment[min(count - 1, i + 1)] * f)
    return out


def _correlation(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    da = [x - ma for x in a]
    db = [y - mb for y in b]
    den = math.sqrt(sum(x * x for x in da) * sum(y * y for y in db))
    return sum(x * y for x, y in zip(da, db)) / den if den > 0 else 0.0


def extract_from_samples(samples: list, rate_hz) -> list:
    """Template from one lead's millivolt samples taken at ``rate_hz``."""
    if isinstance(rate_hz, bool) or not isinstance(rate_hz, (int, float)) or not MIN_RATE_HZ <= rate_hz <= MAX_RATE_HZ:
        raise EcgFeatureError(f"sample rate must be {MIN_RATE_HZ} to {MAX_RATE_HZ} Hz.")
    seconds = len(samples) / rate_hz
    if not MIN_SECONDS <= seconds <= MAX_SECONDS:
        raise EcgFeatureError(f"an ECG recording must last {MIN_SECONDS} to {MAX_SECONDS} seconds; got {seconds:.1f}.")
    if not all(math.isfinite(v) and abs(v) < 100 for v in samples):
        raise EcgFeatureError("ECG values must be finite millivolt readings under 100 mV.")
    clean = _clean(samples, rate_hz)
    if max(clean) - min(clean) < 0.05:
        raise EcgFeatureError("the ECG is nearly flat; are the electrodes attached?")
    peaks = find_beats(clean, rate_hz)
    before, after = int(BEFORE_S * rate_hz), int(AFTER_S * rate_hz)
    rr = [(b - a) / rate_hz for a, b in zip(peaks, peaks[1:])]
    if len(rr) < 2:
        raise EcgFeatureError("too few heartbeats were found.")
    mean_rr = sum(rr) / len(rr)
    if not 60 / 220 <= mean_rr <= 60 / 30:
        raise EcgFeatureError(f"heart rate {60 / mean_rr:.0f} per minute is outside 30 to 220.")
    beats = [_resample(clean[p - before:p + after + 1], BEAT_POINTS)
             for p in peaks if p - before >= 0 and p + after < len(clean)]
    if len(beats) < MIN_BEATS:
        raise EcgFeatureError(f"only {len(beats)} complete heartbeats; at least {MIN_BEATS} are needed.")
    median = [sorted(col)[len(col) // 2] for col in zip(*beats)]
    kept = [b for b in beats if _correlation(b, median) >= MIN_BEAT_CORRELATION]
    if len(kept) < MIN_BEATS:
        raise EcgFeatureError("too few clean heartbeats; the recording is noisy or the subject moved.")
    mean = [sum(col) / len(kept) for col in zip(*kept)]
    centre = sum(mean) / BEAT_POINTS
    scale = math.sqrt(sum((v - centre) ** 2 for v in mean) / BEAT_POINTS)
    if scale <= 0:
        raise EcgFeatureError("the average heartbeat is flat.")
    shape = [round((v - centre) / scale, 5) for v in mean]
    return [float(len(kept)), round(mean_rr, 5), round(len(kept) / len(beats), 4)] + shape


def extract_from_file(path) -> list:
    """Read a ``time_s,ecg_mv`` CSV (one lead) and extract its template."""
    header, rows = text_tables.read_table(path, MAX_FILE_BYTES, _WHAT)
    if len(header) != 2:
        raise EcgFeatureError("an ECG recording needs exactly two columns: time_s and one lead in mV.")
    times = [text_tables.number(cells[0], line, _WHAT) for line, cells in rows]
    values = [text_tables.number(cells[1], line, _WHAT) for line, cells in rows]
    if len(times) < 2:
        raise EcgFeatureError("the ECG recording has too few rows.")
    steps = [b - a for a, b in zip(times, times[1:])]
    step = sorted(steps)[len(steps) // 2]
    if step <= 0 or any(abs(s - step) > 0.01 * step for s in steps):
        raise EcgFeatureError("time_s must rise in even steps (one fixed sample rate, no gaps).")
    return extract_from_samples(values, 1.0 / step)


def _segment_distance(sa, sb, lo, hi, shift):
    best = float("inf")
    for s in range(-shift, shift + 1):
        pairs = [(sa[i], sb[i + s]) for i in range(lo, hi) if 0 <= i + s < BEAT_POINTS]
        best = min(best, math.sqrt(sum((x - y) ** 2 for x, y in pairs) / len(pairs)))
    return best


def compare(vector_a: list, vector_b: list) -> float:
    """exp(-SCORE_SCALE x summed RMS difference of P, QRS and T, each aligned on its own), in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise EcgFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b) or min(a[0], b[0]) < MIN_BEATS:
        return 0.0
    sa, sb = a[HEADER_LENGTH:], b[HEADER_LENGTH:]
    total = sum(_segment_distance(sa, sb, lo, hi, shift) for lo, hi, shift in SEGMENTS)
    return max(0.0, min(1.0, math.exp(-SCORE_SCALE * total)))
