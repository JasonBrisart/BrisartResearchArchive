"""
File: hardware/barcode/barcode_scanner.py

Purpose
-------
Makes sense of what a barcode or 2-D code scanner sent. The scanner itself
is reached through a LineSource connector (the built-in ``keyboard`` one for
keyboard-wedge scanners, the optional ``serial`` one, or a lab's own); the
connector hands over one scan as bytes and this file decides whether it is a
well-formed code: it reads the AIM symbology identifier a scanner can prefix
(``]E0`` for EAN/UPC, ``]C1`` for GS1-128, ``]Q1`` for QR and so on),
validates GS1 check digits (EAN-8, UPC-A, EAN-13, GTIN-14), and refuses
scans with control characters or too many characters, which a tampered or
malfunctioning scanner could inject.

Public interface:
- class ScanError(HardwareError) -- Raised for an empty, oversized,
  malformed or wrong-check-digit scan.
- SYMBOLOGIES -- AIM identifier prefix -> symbology name.
- gs1_check_digit(digits) -- The GS1 mod-10 check digit for a digit string.
- parse_scan(text, require_identifier=False) -- One scan -> ``{"symbology",
  "data", "identifier", "gtin_valid"}``; ``gtin_valid`` is True or False for
  EAN/UPC/GTIN data and None for symbologies without a GS1 check digit.
- decode_scan(raw, require_identifier=False, reject_bad_check=True) -- The
  same from a connector's bytes, refusing a wrong check digit by default.

Communication / relationships
-----------------------------
Depends on: hardware.exceptions. Standard library: none.
Imported by: biometrics/app.py (scan, badge link, verify --badge-*),
hardware/connectors/reference.py (valid synthetic codes).
Covered by tests: hardware/tests/test_scanners.py.

Settings / parameters
---------------------
- MAX_SCAN_LENGTH = 4096 -- Longest accepted scan (a full QR code is under
  3,000 bytes).

Edge cases
----------
- An empty scan raises ScanError.
- Control characters other than the GS1 group separator (0x1D, used inside
  GS1-128 and GS1 DataMatrix data) raise ScanError.
- A 12-digit UPC-A, 13-digit EAN-13 and 14-digit GTIN-14 without an AIM
  prefix are still checked when they are all digits.

Known limitations
-----------------
- Decodes nothing optically; the scanner hardware does that.
- Only GS1 check digits are verified; Code 39 and Code 128 checksums are
  verified by the scanner itself and not sent.

Examples
--------
::

    from hardware.barcode.barcode_scanner import decode_scan
    decode_scan(b"]E04006381333931")   # {'symbology': 'EAN/UPC', 'data': '4006381333931', ...}
"""

from hardware.exceptions import HardwareError

MAX_SCAN_LENGTH = 4096
GROUP_SEPARATOR = "\x1d"
SYMBOLOGIES = {
    "A": "Code 39", "C": "Code 128", "E": "EAN/UPC", "F": "Codabar", "G": "Code 93",
    "I": "Interleaved 2 of 5", "L": "PDF417", "Q": "QR Code", "d": "Data Matrix",
    "z": "Aztec", "e": "GS1 DataBar",
}
_GTIN_LENGTHS = (8, 12, 13, 14)


class ScanError(HardwareError):
    """Raised for an empty, oversized, malformed or wrong-check-digit scan."""


def gs1_check_digit(digits: str) -> int:
    """GS1 mod-10 check digit of ``digits`` (the code without its check digit)."""
    if not digits or not digits.isdigit():
        raise ScanError("a GS1 check digit needs a string of digits.")
    total = 0
    for position, char in enumerate(reversed(digits)):
        total += int(char) * (3 if position % 2 == 0 else 1)
    return (10 - total % 10) % 10


def _gtin_valid(data: str):
    if data.isdigit() and data.isascii() and len(data) in _GTIN_LENGTHS:
        return gs1_check_digit(data[:-1]) == int(data[-1])
    return None


def parse_scan(text: str, require_identifier: bool = False) -> dict:
    """One scan line (terminator optional) -> ``{"symbology", "data", "identifier", "gtin_valid"}``."""
    if not isinstance(text, str):
        raise ScanError("a scan must be text.")
    line = text.rstrip("\r\n")
    if not line:
        raise ScanError("empty scan.")
    if len(line) > MAX_SCAN_LENGTH:
        raise ScanError(f"scan is longer than {MAX_SCAN_LENGTH} characters.")
    if any((ord(c) < 32 and c != GROUP_SEPARATOR) or ord(c) == 127 for c in line):
        raise ScanError("scan contains control characters.")
    identifier = None
    if line.startswith("]") and len(line) >= 3:
        identifier, line = line[:3], line[3:]
        if identifier[1] not in SYMBOLOGIES or not identifier[2].isalnum():
            raise ScanError(f"unknown symbology identifier {identifier!r}.")
        if not line:
            raise ScanError("scan has an identifier but no data.")
    elif require_identifier:
        raise ScanError("scan has no AIM symbology identifier; the scanner must be set to send one.")
    symbology = SYMBOLOGIES[identifier[1]] if identifier else None
    check = _gtin_valid(line) if symbology in (None, "EAN/UPC", "Interleaved 2 of 5", "GS1 DataBar") else None
    if symbology is None and check is not None:
        symbology = "EAN/UPC"
    return {"symbology": symbology or "unknown", "data": line, "identifier": identifier,
            "gtin_valid": check}


def decode_scan(raw: bytes, require_identifier: bool = False, reject_bad_check: bool = True) -> dict:
    """parse_scan() for a connector's bytes; a wrong GS1 check digit is refused unless told otherwise."""
    try:
        text = bytes(raw).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ScanError("scan is not valid UTF-8.") from exc
    result = parse_scan(text, require_identifier)
    if reject_bad_check and result["gtin_valid"] is False:
        raise ScanError(f"check digit of {result['data']!r} is wrong; the scan is damaged.")
    return result
