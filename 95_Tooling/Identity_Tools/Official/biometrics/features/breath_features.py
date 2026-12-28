"""
File: biometrics/features/breath_features.py

Purpose
-------
Compare exhaled-breath "breathprints" recorded by an electronic nose: an
array of gas sensors (typically metal-oxide) read over one exhalation. Each
sensor reacts differently to the mix of volatile compounds in a person's
breath, so the pattern of responses across the array is the feature.

Public interface:
- class BreathFeatureError(ValueError) -- Raised when a recording or a
  template cannot be processed.
- sensor_set_id(names) -- CRC-32 of the sensor names in order, stored so
  recordings from different arrays are never compared.
- extract_from_readings(names, readings) -- Template from sensor names and
  rows of readings in time order.
- extract_from_file(path) -- Read a CSV (an optional first ``time_s`` column,
  then one column per sensor) and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- MAX_SENSORS / FEATURE_VECTOR_LENGTH -- The template layout.

The first BASELINE_FRACTION of rows (at least MIN_BASELINE_ROWS) is clean
air: each sensor's mean there is its baseline. After it, each reading becomes
a change relative to baseline, and a sensor's response is the mean of its
largest quarter of changes, taken as a magnitude. The template keeps the
logarithm of each response minus the mean logarithm across sensors -- the
shape of the pattern, not its size -- so a deeper or shallower breath (which
scales every sensor alike) does not matter.

compare() returns 0.0 for recordings from different sensor sets. Otherwise
it takes the root-mean-square difference of the two patterns and scores
1 - difference / MAX_DIFFERENCE, clamped to [0, 1].

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.text_tables (CSV reading)
Standard library: math, zlib.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_file and compare)
Covered by tests: biometrics/tests/test_record_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- MIN_SENSORS = 4 / MAX_SENSORS = 32 / MIN_ROWS = 12 / MAX_ROWS = 20,000 /
  MAX_FILE_BYTES = 2 MiB.
- BASELINE_FRACTION = 0.15 / MIN_BASELINE_ROWS = 3.
- MIN_RESPONSE = 0.01 -- Least relative change on the strongest sensor.
- RESPONSE_FLOOR = 1e-4 -- Smallest response before taking its logarithm.
- MAX_DIFFERENCE = 0.5 -- RMS log difference that scores 0.
- FEATURE_VECTOR_LENGTH = 2 + 32 -- Sensor count, sensor-set id, then the
  pattern (unused slots 0).
- The default match threshold, 0.80, lives in biometrics/engine/modalities.py.

Edge cases
----------
- A first column named time_s, time, t, seconds or timestamp is skipped.
- extract_*() raise BreathFeatureError for too few or too many sensors or
  rows, repeated sensor names, a zero baseline, no rows after the baseline, or
  sensors that barely respond; a malformed CSV raises
  text_tables.TextTableError (a ValueError).
- compare() raises BreathFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length or non-finite template, a different sensor
  count or a different sensor set.

Known limitations
-----------------
- Weak and unproven as identification: breath composition changes with food,
  drink, smoking, illness, medication and time of day, and metal-oxide
  sensors drift with temperature, humidity and age. Published breathprint
  studies used mass spectrometry and small groups. Even on the synthetic
  benchmark this is the least separable modality (KI-025).
- Not a breathalyser: the response is a pattern across sensors, not a
  measured concentration of any compound, and alcohol is not reported.
- No sensor driver: the recording must be exported to CSV. A file can be
  copied or fabricated (KI-024).

Examples
--------
::

    from biometrics.features import breath_features
    breath_features.compare(breath_features.extract_from_file("alice_breath.csv"),
                            breath_features.extract_from_file("probe.csv"))
"""

import math
import zlib

from biometrics.codecs import text_tables

MAX_SENSORS = 32
MIN_SENSORS = 4
MIN_ROWS = 12
MAX_ROWS = 20000
MAX_FILE_BYTES = 2 * 1024 * 1024
BASELINE_FRACTION = 0.15
MIN_BASELINE_ROWS = 3
MIN_RESPONSE = 0.01
RESPONSE_FLOOR = 1e-4
MAX_DIFFERENCE = 0.5
HEADER_LENGTH = 2
FEATURE_VECTOR_LENGTH = HEADER_LENGTH + MAX_SENSORS
_TIME_COLUMNS = ("time_s", "time", "t", "seconds", "timestamp")
_WHAT = "breath recording"


class BreathFeatureError(ValueError):
    """Raised when breath extraction or comparison cannot proceed."""


def sensor_set_id(names: list) -> float:
    """A number identifying the sensor names and their order (CRC-32 of the joined names)."""
    return float(zlib.crc32("\n".join(n.strip().lower() for n in names).encode("utf-8")))


def extract_from_readings(names: list, readings: list) -> list:
    """Template from sensor names and rows of readings (one value per sensor, in time order)."""
    count = len(names)
    if not MIN_SENSORS <= count <= MAX_SENSORS:
        raise BreathFeatureError(f"a breath recording needs {MIN_SENSORS} to {MAX_SENSORS} sensors; got {count}.")
    if len(set(n.strip().lower() for n in names)) != count:
        raise BreathFeatureError("sensor names must be unique.")
    if not MIN_ROWS <= len(readings) <= MAX_ROWS:
        raise BreathFeatureError(f"a breath recording needs {MIN_ROWS} to {MAX_ROWS} rows; got {len(readings)}.")
    settle = max(MIN_BASELINE_ROWS, int(len(readings) * BASELINE_FRACTION))
    baseline = [sum(row[i] for row in readings[:settle]) / settle for i in range(count)]
    if any(b == 0 for b in baseline):
        raise BreathFeatureError("a sensor reads zero during the clean-air baseline.")
    relative = [[(row[i] - baseline[i]) / abs(baseline[i]) for i in range(count)] for row in readings[settle:]]
    if len(relative) < 2:
        raise BreathFeatureError("the recording has no exhalation after the baseline.")
    response = []
    for i in range(count):
        trace = [row[i] for row in relative]
        strongest = sorted(trace, key=abs)[-max(1, len(trace) // 4):]
        response.append(abs(sum(strongest) / len(strongest)))
    if max(response) < MIN_RESPONSE:
        raise BreathFeatureError("the sensors barely responded; was there an exhalation?")
    logs = [math.log(max(r, RESPONSE_FLOOR)) for r in response]
    centre = sum(logs) / count
    pattern = [round(v - centre, 6) for v in logs]
    return [float(count), sensor_set_id(names)] + pattern + [0.0] * (MAX_SENSORS - count)


def extract_from_file(path) -> list:
    """Read a ``time_s,<sensor>,<sensor>,...`` CSV and extract its template."""
    header, rows = text_tables.read_table(path, MAX_FILE_BYTES, _WHAT)
    skip = 1 if header and header[0] in _TIME_COLUMNS else 0
    names = header[skip:]
    readings = [[text_tables.number(c, line, _WHAT) for c in cells[skip:]] for line, cells in rows]
    return extract_from_readings(names, readings)


def compare(vector_a: list, vector_b: list) -> float:
    """1 - RMS difference of the response patterns / MAX_DIFFERENCE; 0.0 for different sensor sets."""
    if len(vector_a) != len(vector_b):
        raise BreathFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b):
        return 0.0
    if a[0] != b[0] or a[1] != b[1] or not MIN_SENSORS <= a[0] <= MAX_SENSORS:
        return 0.0
    count = int(a[0])
    pa = a[HEADER_LENGTH:HEADER_LENGTH + count]
    pb = b[HEADER_LENGTH:HEADER_LENGTH + count]
    difference = math.sqrt(sum((p - q) ** 2 for p, q in zip(pa, pb)) / count)
    return max(0.0, 1.0 - difference / MAX_DIFFERENCE)
