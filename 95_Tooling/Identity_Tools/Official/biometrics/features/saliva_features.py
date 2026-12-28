"""
File: biometrics/features/saliva_features.py

Purpose
-------
Compare saliva samples by their chemical fingerprint: a vibrational
(Raman-style) spectrum of intensity against wavenumber over the region where
proteins, lipids and other molecules show distinct peaks. This is chemistry,
not DNA -- a saliva sample's DNA belongs in the dna modality.

Public interface:
- class SalivaFeatureError(ValueError) -- Raised when a spectrum or template
  cannot be processed.
- extract_from_spectrum(points) -- Template from (wavenumber, intensity)
  pairs.
- extract_from_file(path) -- Read a CSV (columns ``wavenumber_cm1`` -- or
  ``wavenumber`` / ``raman_shift`` -- and ``intensity``) and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- GRID_START / GRID_END / GRID_STEP / FEATURE_VECTOR_LENGTH -- The template
  layout.

The spectrum is sorted, linearly resampled every GRID_STEP cm-1 from
GRID_START to GRID_END, and its slowly varying background (fluorescence) is
removed by subtracting a rolling minimum that has itself been smoothed with a
rolling mean, both over 2 x BASELINE_HALF_WINDOW + 1 points. The result is
lightly smoothed and standardised to zero mean and unit spread, so overall
signal strength does not matter.

compare() takes the best Pearson correlation over shifts of up to MAX_SHIFT
grid steps (absorbing a small calibration offset between instruments or
days), clamped to [0, 1].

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
- GRID_START = 450.0 / GRID_END = 1750.0 / GRID_STEP = 2.0 cm-1 --
  FEATURE_VECTOR_LENGTH = 651.
- BASELINE_HALF_WINDOW = 50 points (100 cm-1) / SMOOTH_HALF_WINDOW = 2.
- MAX_SHIFT = 2 grid steps (4 cm-1).
- MIN_POINTS = 200 / MAX_ROWS = 50,000 / MAX_FILE_BYTES = 4 MiB.
- The default match threshold, 0.92, lives in biometrics/engine/modalities.py.

Edge cases
----------
- extract_*() raise SalivaFeatureError for too few or too many points, a
  spectrum that does not cover GRID_START to GRID_END, or one that is flat
  after background removal; a malformed CSV raises text_tables.TextTableError
  (a ValueError).
- compare() raises SalivaFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length or non-finite template.

Known limitations
-----------------
- Research-grade idea, not an established biometric: saliva chemistry changes
  with food, drink, medication, health and time of day, and no published
  evidence shows it separates individuals reliably. The synthetic benchmark
  assumes a stable personal pattern; real samples may not have one
  (KI-025).
- No instrument support: the spectrum must be exported from a spectrometer as
  CSV. Different instruments, lasers and sample preparation give different
  spectra; enrol and verify on the same set-up.
- A spectrum file is easy to copy or fabricate; nothing proves it came from
  the person present (KI-024).

Examples
--------
::

    from biometrics.features import saliva_features
    saliva_features.compare(saliva_features.extract_from_file("alice_saliva.csv"),
                            saliva_features.extract_from_file("probe.csv"))
"""

import math

from biometrics.codecs import text_tables

GRID_START = 450.0
GRID_END = 1750.0
GRID_STEP = 2.0
BASELINE_HALF_WINDOW = 50
SMOOTH_HALF_WINDOW = 2
MAX_SHIFT = 2
MIN_POINTS = 200
MAX_ROWS = 50000
MAX_FILE_BYTES = 4 * 1024 * 1024
GRID_POINTS = int(round((GRID_END - GRID_START) / GRID_STEP)) + 1
FEATURE_VECTOR_LENGTH = GRID_POINTS
_WHAT = "saliva spectrum"


class SalivaFeatureError(ValueError):
    """Raised when saliva-spectrum extraction or comparison cannot proceed."""


def _rolling(values: list, half: int, pick) -> list:
    n = len(values)
    return [pick(values[max(0, i - half):min(n, i + half + 1)]) for i in range(n)]


def extract_from_spectrum(points: list) -> list:
    """Template from (wavenumber, intensity) pairs: background-removed, standardised spectrum."""
    if len(points) > MAX_ROWS:
        raise SalivaFeatureError(f"a spectrum may have at most {MAX_ROWS} points.")
    ordered = sorted(points)
    if len(ordered) < MIN_POINTS:
        raise SalivaFeatureError(f"a spectrum needs at least {MIN_POINTS} points; got {len(ordered)}.")
    if ordered[0][0] > GRID_START or ordered[-1][0] < GRID_END:
        raise SalivaFeatureError(
            f"the spectrum must cover {GRID_START:g} to {GRID_END:g} cm-1; "
            f"it covers {ordered[0][0]:g} to {ordered[-1][0]:g}.")
    xs = [p[0] for p in ordered]
    ys = [p[1] for p in ordered]
    grid = []
    j = 0
    for k in range(GRID_POINTS):
        at = GRID_START + k * GRID_STEP
        while j + 1 < len(xs) - 1 and xs[j + 1] < at:
            j += 1
        span = xs[j + 1] - xs[j]
        w = 0.0 if span <= 0 else min(1.0, max(0.0, (at - xs[j]) / span))
        grid.append(ys[j] * (1 - w) + ys[j + 1] * w)
    floor = _rolling(_rolling(grid, BASELINE_HALF_WINDOW, min), BASELINE_HALF_WINDOW,
                     lambda window: sum(window) / len(window))
    signal = _rolling([g - f for g, f in zip(grid, floor)], SMOOTH_HALF_WINDOW,
                      lambda window: sum(window) / len(window))
    mean = sum(signal) / len(signal)
    spread = math.sqrt(sum((v - mean) ** 2 for v in signal) / len(signal))
    if spread <= 1e-9:
        raise SalivaFeatureError("the spectrum is flat after background removal.")
    return [round((v - mean) / spread, 5) for v in signal]


def extract_from_file(path) -> list:
    """Read a ``wavenumber,intensity`` CSV and extract its template."""
    header, rows = text_tables.read_table(path, MAX_FILE_BYTES, _WHAT)
    x_col = text_tables.column(header, ("wavenumber_cm1", "wavenumber", "raman_shift"), _WHAT)
    y_col = text_tables.column(header, ("intensity",), _WHAT)
    if len(rows) > MAX_ROWS:
        raise SalivaFeatureError(f"a spectrum may have at most {MAX_ROWS} points.")
    return extract_from_spectrum([(text_tables.number(cells[x_col], line, _WHAT),
                                   text_tables.number(cells[y_col], line, _WHAT))
                                  for line, cells in rows])


def compare(vector_a: list, vector_b: list) -> float:
    """Best correlation of the two spectra over +/- MAX_SHIFT grid steps, clamped to [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise SalivaFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b):
        return 0.0
    best = -1.0
    n = len(a)
    for shift in range(-MAX_SHIFT, MAX_SHIFT + 1):
        x = a[max(0, shift):n + min(0, shift)]
        y = b[max(0, -shift):n + min(0, -shift)]
        mx, my = sum(x) / len(x), sum(y) / len(y)
        sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
        sxx = sum((p - mx) ** 2 for p in x)
        syy = sum((q - my) ** 2 for q in y)
        if sxx > 0 and syy > 0:
            best = max(best, sxy / math.sqrt(sxx * syy))
    return max(0.0, min(1.0, best))
