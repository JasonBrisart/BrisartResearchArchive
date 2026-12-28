"""
File: biometrics/features/keystroke_features.py

Purpose
-------
Recognise a person by their typing rhythm on a fixed phrase: how long they
hold each key and how long they take to move from one key to the next.

Public interface:
- class KeystrokeFeatureError(ValueError) -- Raised when timings or a
  template cannot be processed.
- key_code(key) -- The number stored for a key name.
- extract_from_events(events) -- Template from (key, down_ms, up_ms) tuples.
- extract_from_file(path) -- Read a ``key,down_ms,up_ms`` CSV and extract.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].
- MAX_KEYS / FEATURE_VECTOR_LENGTH -- The template layout.

Key presses are ordered by the time each key went down. For each key the
template stores its code (the character's code point for one character, or a
hash above 0x110000 for a name such as ``space`` or ``shift``), its hold
time (up - down), and the time to the next key going down (0 for the last).
Overlapping presses (rolling from one key to the next) are allowed.

compare() returns 0.0 unless both samples typed the same keys in the same
order -- timings of different text are not comparable. Otherwise each hold
and key-to-key time differs by |a - b|, scaled by RELATIVE_TOLERANCE of their
mean plus ABSOLUTE_TOLERANCE_MS (a scaled Manhattan distance, after Killourhy
and Maxion, 2009), and the score is exp(-SCORE_SCALE x mean).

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
- MIN_KEYS = 8 / MAX_KEYS = 64 -- Phrase length in key presses.
- MAX_INTERVAL_MS = 5000 -- Longest hold or pause accepted.
- RELATIVE_TOLERANCE = 0.15 / ABSOLUTE_TOLERANCE_MS = 10.0 /
  SCORE_SCALE = 1.0.
- MAX_FILE_BYTES = 64 KiB.
- FEATURE_VECTOR_LENGTH = 1 + 64 x 3 = 193 -- Count, then code, hold and
  key-to-key time per key; unused slots are 0.
- The default match threshold, 0.50, lives in biometrics/engine/modalities.py.

Edge cases
----------
- extract_*() raise KeystrokeFeatureError for too few or too many keys, an
  empty key name, a hold that is not 1 to 5000 ms, or a pause over 5000 ms;
  a malformed CSV raises text_tables.TextTableError (a ValueError).
- compare() raises KeystrokeFeatureError when the vectors differ in length; it
  returns 0.0 for a wrong-length or non-finite template, a different key
  count, or any different key.

Known limitations
-----------------
- Fixed text only: the person must type the enrolled phrase exactly, with no
  corrections. Free-text typing recognition is not attempted.
- Typing rhythm changes with keyboard, posture, tiredness and practice; on
  real data, keystroke systems typically make far more errors than the
  synthetic benchmark shows. Treat it as a weak factor.
- The CSV must come from a trusted recorder: timings are easy to fabricate
  (KI-024).

Examples
--------
::

    from biometrics.features import keystroke_features
    keystroke_features.compare(keystroke_features.extract_from_file("alice_keystroke.csv"),
                               keystroke_features.extract_from_file("probe.csv"))
"""

import math

from biometrics.codecs import text_tables

MAX_KEYS = 64
MIN_KEYS = 8
MAX_FILE_BYTES = 64 * 1024
MAX_INTERVAL_MS = 5000.0
RELATIVE_TOLERANCE = 0.15
ABSOLUTE_TOLERANCE_MS = 10.0
SCORE_SCALE = 1.0
SLOT = 3
FEATURE_VECTOR_LENGTH = 1 + MAX_KEYS * SLOT
_WHAT = "keystroke"


class KeystrokeFeatureError(ValueError):
    """Raised when keystroke extraction or comparison cannot proceed."""


def key_code(key: str) -> float:
    """A stable number for a key name: its character code, or a hash of a longer name."""
    key = key.strip()
    if not key:
        raise KeystrokeFeatureError("a key name is empty.")
    if len(key) == 1:
        return float(ord(key))
    lowered = key.lower()
    value = 0
    for char in lowered:
        value = (value * 131 + ord(char)) % 1_000_003
    return float(0x110000 + value)


def extract_from_events(events: list) -> list:
    """Template from (key, down_ms, up_ms) tuples in the order the keys went down."""
    if not MIN_KEYS <= len(events) <= MAX_KEYS:
        raise KeystrokeFeatureError(
            f"a typing sample needs {MIN_KEYS} to {MAX_KEYS} key presses; got {len(events)}.")
    ordered = sorted(events, key=lambda e: e[1])
    vector = [float(len(ordered))]
    for index, (key, down, up) in enumerate(ordered):
        dwell = up - down
        if not 0 < dwell <= MAX_INTERVAL_MS:
            raise KeystrokeFeatureError(
                f"key {index + 1} ({key}) is held for {dwell:.0f} ms; expected 1 to {MAX_INTERVAL_MS:.0f}.")
        if index + 1 < len(ordered):
            flight = ordered[index + 1][1] - down
            if flight > MAX_INTERVAL_MS:
                raise KeystrokeFeatureError(
                    f"a {flight:.0f} ms pause after key {index + 1} is longer than "
                    f"{MAX_INTERVAL_MS:.0f} ms; type the phrase in one go.")
        else:
            flight = 0.0
        vector.extend((key_code(key), round(dwell, 2), round(flight, 2)))
    vector.extend([0.0] * (FEATURE_VECTOR_LENGTH - len(vector)))
    return vector


def extract_from_file(path) -> list:
    """Read a ``key,down_ms,up_ms`` CSV and extract its template."""
    header, rows = text_tables.read_table(path, MAX_FILE_BYTES, _WHAT)
    k_col = text_tables.column(header, ("key",), _WHAT)
    d_col = text_tables.column(header, ("down_ms", "down"), _WHAT)
    u_col = text_tables.column(header, ("up_ms", "up"), _WHAT)
    events = [(cells[k_col], text_tables.number(cells[d_col], line, _WHAT),
               text_tables.number(cells[u_col], line, _WHAT)) for line, cells in rows]
    return extract_from_events(events)


def compare(vector_a: list, vector_b: list) -> float:
    """exp(-mean tolerance-scaled timing difference) when the same keys were typed, else 0.0."""
    if len(vector_a) != len(vector_b):
        raise KeystrokeFeatureError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not all(math.isfinite(v) for v in a + b):
        return 0.0
    count = a[0]
    if count != b[0] or not MIN_KEYS <= count <= MAX_KEYS or count != int(count):
        return 0.0
    count = int(count)
    total = 0.0
    terms = 0
    for k in range(count):
        base = 1 + k * SLOT
        if a[base] != b[base]:
            return 0.0  # different text: timings are not comparable
        for offset in (1, 2) if k + 1 < count else (1,):
            x, y = a[base + offset], b[base + offset]
            total += abs(x - y) / (RELATIVE_TOLERANCE * (abs(x) + abs(y)) / 2 + ABSOLUTE_TOLERANCE_MS)
            terms += 1
    return math.exp(-SCORE_SCALE * total / terms)
