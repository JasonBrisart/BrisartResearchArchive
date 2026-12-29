"""
File: biometrics/codecs/text_tables.py

Purpose
-------
Read the small UTF-8 text files the sensor and behaviour modalities take as
input -- signature, keystroke, DNA, saliva and breath recordings -- with one
set of size, encoding and format checks.

Public interface:
- class TextTableError(ValueError) -- Raised when a file or table cannot be
  read; messages name the record type and, where it applies, the line.
- read_text(path, max_bytes, what) -- The file's text, refusing anything
  larger than ``max_bytes`` or not UTF-8; a leading byte-order mark is
  dropped.
- parse_table(text, what) -- ``(header, rows)`` of comma-separated text: the
  first non-blank, non-``#`` line is the header (lower-cased); rows are
  ``(line number, cells)`` with surrounding spaces stripped.
- read_table(path, max_bytes, what) -- read_text() then parse_table().
- column(header, names, what, required=True) -- Index of the first of several
  accepted column names.
- number(cell, line, what) -- A finite float no larger than MAX_ABS_VALUE (1e12)
  in size, or an error naming the line. Larger values overflowed the signature
  and saliva extractors in the 1.17 fuzz campaign.

Communication / relationships
-----------------------------
Standard library: math, pathlib.
Imported by:
- biometrics/features/breath_features.py
- biometrics/features/dna_features.py
- biometrics/features/keystroke_features.py
- biometrics/features/saliva_features.py
- biometrics/features/signature_features.py
Covered by tests: biometrics/tests/test_record_modalities.py.

Settings / parameters
---------------------
No module-level constants; each caller passes its own byte limit.

Edge cases
----------
- read_text() raises TextTableError: "{what} file is {size} bytes; the limit
  is {max_bytes}." and "{what} file is not UTF-8 text."; a missing file
  raises OSError.
- parse_table() raises TextTableError for an empty file or a row whose number
  of cells differs from the header's.
- column() raises TextTableError naming the expected and found columns when a
  required column is missing.
- number() raises TextTableError for text that is not a number, and for NaN
  or infinity.

Known limitations
-----------------
- Plain comma separation: quoted cells and commas inside cells are not
  supported. None of the record formats need them.

Examples
--------
::

    from biometrics.codecs import text_tables
    header, rows = text_tables.read_table("probe.csv", 64 * 1024, "keystroke")
    for line, cells in rows:
        text_tables.number(cells[1], line, "keystroke")
"""

import math
from pathlib import Path


class TextTableError(ValueError):
    """Raised when a text record or table cannot be read."""


MAX_ABS_VALUE = 1.0e12   # bigger cells overflow later arithmetic; no capture format needs them


def read_text(path, max_bytes: int, what: str) -> str:
    """UTF-8 text of ``path`` (a leading byte-order mark is dropped), at most ``max_bytes``."""
    resolved = Path(path)
    size = resolved.stat().st_size
    if size > max_bytes:
        raise TextTableError(f"{what} file is {size} bytes; the limit is {max_bytes}.")
    try:
        text = resolved.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise TextTableError(f"{what} file is not UTF-8 text.") from exc
    return text[1:] if text.startswith("\ufeff") else text


def parse_table(text: str, what: str) -> tuple:
    """(header, rows) of comma-separated text; rows are (line number, cells).

    Blank lines and lines starting with ``#`` are skipped. The first other
    line is the header, lower-cased; every later line must have as many cells.
    """
    header = None
    rows = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cells = [cell.strip() for cell in line.split(",")]
        if header is None:
            header = [cell.lower() for cell in cells]
            continue
        if len(cells) != len(header):
            raise TextTableError(
                f"{what} line {number}: expected {len(header)} values, found {len(cells)}.")
        rows.append((number, cells))
    if header is None:
        raise TextTableError(f"{what} file is empty.")
    return header, rows


def read_table(path, max_bytes: int, what: str) -> tuple:
    """read_text() then parse_table()."""
    return parse_table(read_text(path, max_bytes, what), what)


def column(header: list, names: tuple, what: str, required: bool = True):
    """Index of the first of ``names`` present in ``header``, else None (or an error if required)."""
    for name in names:
        if name in header:
            return header.index(name)
    if required:
        raise TextTableError(f"{what} needs a column named {names[0]!r}; found {', '.join(header)}.")
    return None


def number(cell: str, line: int, what: str) -> float:
    """A finite float from ``cell``, or an error naming the line."""
    try:
        value = float(cell)
    except ValueError:
        raise TextTableError(f"{what} line {line}: {cell!r} is not a number.") from None
    if not math.isfinite(value):
        raise TextTableError(f"{what} line {line}: {cell!r} is not a finite number.")
    if abs(value) > MAX_ABS_VALUE:
        raise TextTableError(f"{what} line {line}: {cell!r} is larger than any real capture value "
                             f"(limit {MAX_ABS_VALUE:g}).")
    return value
