"""
File: hardware/barcode/barcode_scanner.py

Purpose
-------
A ScannerBase implementation for barcode and 2-D code scanners that deliver
each scan as a line of text: USB "keyboard wedge" scanners, USB virtual-COM
scanners and RS-232 scanners all work this way. Everything that can be done
in pure Python is here: reading one line from a caller-supplied text source,
stripping the line terminator, reading the AIM symbology identifier the
scanner can prefix (``]E0`` for EAN/UPC, ``]C1`` for GS1-128, ``]Q1`` for QR
and so on), validating GS1 check digits (EAN-8, UPC-A, EAN-13, GTIN-14), and
refusing scans with control characters or too many characters, which a
tampered or malfunctioning scanner could inject.

Like the PC/SC reader, it opens no port and imports no driver: the caller
supplies ``line_source``, any object with ``readline()`` (an opened serial
port, ``sys.stdin`` for a keyboard-wedge scanner, or ``io.StringIO`` in
tests). This keeps the trust boundary obvious: the scanner hands over text,
and this file decides whether that text is a well-formed code.

Public interface:
- class ScanError(HardwareError) -- Raised for an empty, oversized,
  malformed or wrong-check-digit scan.
- class BarcodeScanner(ScannerBase) -- Public methods: name, connect,
  disconnect, health_check, read_code.
- SYMBOLOGIES -- AIM identifier prefix -> symbology name.
- gs1_check_digit(digits) -- The GS1 mod-10 check digit for a digit string.
- parse_scan(text, require_identifier=False) -- One scan line -> result dict.

read_code() returns ``{"symbology", "data", "identifier", "gtin_valid"}``.
``gtin_valid`` is True or False for EAN/UPC/GTIN data and None for
symbologies without a GS1 check digit.

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.base.scanner_base (hardware/base/scanner_base.py)
- hardware.exceptions (hardware/exceptions.py)
Standard library: none.
Imported by: biometrics/app.py (scan, badge link, verify --badge-port),
with hardware/barcode/serial_port.py supplying ``line_source``.
Covered by tests: hardware/tests/test_scanners.py.

Settings / parameters
---------------------
- MAX_SCAN_LENGTH = 4096 -- Longest accepted scan (a full QR code is under
  3,000 bytes); a longer line is refused rather than buffered.
- BarcodeScanner(line_source, require_identifier=False, reject_bad_check=True)
  -- ``require_identifier`` refuses scans without an AIM prefix, so only a
  scanner configured to send one is trusted; ``reject_bad_check`` refuses
  EAN/UPC/GTIN data whose check digit is wrong.

Edge cases
----------
- An empty line or end of input raises ScanError.
- Control characters other than the GS1 group separator (0x1D, used inside
  GS1-128 and GS1 DataMatrix data) raise ScanError.
- A 12-digit UPC-A, 13-digit EAN-13 and 14-digit GTIN-14 without an AIM
  prefix are still checked when they are all digits.

Known limitations
-----------------
- Decodes nothing optically; the scanner hardware does that. Image-based
  decoding of barcodes from camera frames is not implemented.
- Only GS1 check digits are verified; Code 39 and Code 128 checksums are
  verified by the scanner itself and not sent.

Examples
--------
::

    import io
    from hardware.barcode.barcode_scanner import BarcodeScanner

    scanner = BarcodeScanner(io.StringIO("]E04006381333931\\n"))
    scanner.connect()
    scanner.read_code()   # {'symbology': 'EAN/UPC', 'data': '4006381333931', ...}
"""

from hardware.base.scanner_base import ScannerBase
from hardware.exceptions import DeviceConnectionError, HardwareError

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


class BarcodeScanner(ScannerBase):
    """A line-oriented barcode scanner over a caller-supplied text source."""

    def __init__(self, line_source, require_identifier: bool = False,
                 reject_bad_check: bool = True, display_name: str = "Barcode scanner"):
        if not callable(getattr(line_source, "readline", None)):
            raise TypeError("BarcodeScanner needs a line_source with a readline() method, "
                            "such as an opened serial port or sys.stdin.")
        self._source = line_source
        self._require_identifier = require_identifier
        self._reject_bad_check = reject_bad_check
        self._name = display_name
        self._connected = False

    @property
    def name(self) -> str:
        return self._name

    def connect(self) -> bool:
        self._connected = True
        return True

    def disconnect(self) -> None:
        self._connected = False

    def health_check(self) -> bool:
        return self._connected and not getattr(self._source, "closed", False)

    def read_code(self) -> dict:
        if not self._connected:
            raise DeviceConnectionError(f"{self._name} is not connected; call connect() first.")
        line = self._source.readline(MAX_SCAN_LENGTH + 2)
        if isinstance(line, bytes):
            try:
                line = line.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ScanError("scan is not valid UTF-8.") from exc
        if not line:
            raise ScanError("no scan: the source reached its end.")
        if not line.endswith("\n") and len(line) > MAX_SCAN_LENGTH:
            raise ScanError(f"scan is longer than {MAX_SCAN_LENGTH} characters.")
        result = parse_scan(line, self._require_identifier)
        if self._reject_bad_check and result["gtin_valid"] is False:
            raise ScanError(f"check digit of {result['data']!r} is wrong; the scan is damaged.")
        return result
