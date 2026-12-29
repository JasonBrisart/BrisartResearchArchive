"""
File: hardware/connectors/contracts.py

Purpose
-------
The line where Identity Tools stops and a lab's own hardware code begins.

A lab writes a small connector for its device -- usually a few dozen lines
around the vendor SDK, a serial port or a capture library -- that hands over
raw data in one of four shapes. Everything after that point is Brisart code:
the boundary checks in this file, then decoding, quality and attack
screening, templates, matching, encryption and audit records.

The four connector kinds:

- FrameSource -- any camera or imaging sensor (visible, near-infrared,
  thermal, depth). ``read_frame()`` returns ``{"width", "height",
  "bit_depth" (8 or 16), "samples" (bytes, row-major, 16-bit big-endian),
  "spectrum", "timestamp_us"}`` and optionally ``"illuminator_on"`` and
  ``"tag"``. Instead of ``bit_depth`` it may name the device's own
  ``"pixel_format"`` (RGB/BGR, YUV, Bayer, 16-bit little-endian, JPEG and
  other encoded pictures; see pixel_formats.py) with an optional
  ``"stride"``, and hand over the SDK's buffer unchanged.
- LineSource -- barcode, QR, magnetic-stripe and other scanners that deliver
  one code at a time. ``read_line()`` returns the scan as bytes.
- CardSource -- smart-card, NFC and RFID readers. ``read_card()`` returns
  ``{"uid" (bytes), "technology", "data" (bytes, may be empty)}`` and
  optionally ``"tag"``.
- SampleSource -- time-series sensors (signature pads, keystroke capture,
  electronic noses, ECG). ``read_recording()`` returns ``{"modality",
  "columns", "rows"}`` where rows are lists of finite numbers (keystroke rows
  start with a key name) in the CSV layout that modality reads, and
  optionally ``"tag"``.

Every connector also has ``open()``, ``close()`` and ``describe()`` (a dict
of short text such as vendor, model and serial, written to audit reports).

Public interface:
- class ConnectorError(HardwareError) -- Anything at the boundary that is
  refused: wrong shape, out-of-range values, replay, bad tag.
- class Connector, FrameSource, LineSource, CardSource, SampleSource -- The
  abstract contracts above.
- KINDS -- kind name -> contract class.
- SPECTRA -- ("visible", "near_infrared", "thermal_infrared", "depth").
- check_frame(item), check_line(item), check_card(item), check_recording(item)
  -- Validate one item; return it normalised (bytes, ints).
- class BoundaryGuard(kind, tag_key=None) -- Per-session checks across
  items: ``accept(item)`` validates, verifies the HMAC tag when a key is
  set, refuses a frame whose timestamp does not rise and any item
  byte-identical to the one before it.
- canonical_bytes(kind, item) -- The exact bytes a connector's tag covers
  (frame, card and samples; line scans cannot be tagged).
- tag_item(kind, item, key) -- What a connector puts in ``"tag"`` (for labs
  that want tamper-evident capture between device and Identity Tools).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.pixel_formats, hardware.exceptions. Standard
library: abc, hashlib, hmac, json, math.
Imported by: hardware/connectors/loader.py, conformance.py, reference.py,
http_camera.py, serial_port.py, brisart_stream.py, stream_discovery.py,
stream_bridge.py, stream_session.py, hardware/infrared/infrared_scanner.py,
biometrics/app.py.
Covered by tests: hardware/tests/test_connectors.py.

Settings / parameters
---------------------
- MAX_SIDE = 8192, MAX_LINE_BYTES = 4096, MAX_UID_BYTES = 32,
  MAX_CARD_DATA = 65536, MAX_ROWS = 200000, MAX_COLUMNS = 64.
- MIN_SPREAD = 4 -- A frame whose 5th-95th percentile spread is below this
  is refused as blank or covered (sampled, so large frames stay fast).

Edge cases
----------
- 16-bit samples must be exactly twice width x height bytes.
- A frame with a ``pixel_format`` keeps ``raw_samples`` (the buffer as
  delivered) alongside the converted ``samples``; its tag covers the raw
  buffer, the format, the width and height (except for encoded pictures,
  whose size comes from the picture), the stride and the YUV range.
- A tag must be 64 lowercase hex characters; with a key set, a missing tag
  is refused, and comparison is constant-time.
- Two identical frames in a row are refused, because a real sensor's noise
  makes that practically impossible and a replayed or frozen feed does not.

Known limitations
-----------------
- The boundary cannot tell a well-built fake device from a real one; tags
  only show the data was not changed after the connector produced it.
- Connector code runs inside Identity Tools with its permissions; load only
  connectors you trust.

Examples
--------
::

    class MyCamera(FrameSource):
        def open(self): self.dev = vendor_sdk.open(0)
        def close(self): self.dev.release()
        def describe(self): return {"vendor": "Acme", "model": "IR-200"}
        def read_frame(self):
            raw = self.dev.grab()
            return {"width": raw.w, "height": raw.h, "bit_depth": 8,
                    "samples": raw.bytes, "spectrum": "near_infrared",
                    "timestamp_us": raw.time_us}
"""

import hashlib
import hmac
import json
import math
from abc import ABC, abstractmethod

from hardware.connectors import pixel_formats
from hardware.exceptions import HardwareError

MAX_SIDE = 8192
MAX_LINE_BYTES = 4096
MAX_UID_BYTES = 32
MAX_CARD_DATA = 65536
MAX_ROWS = 200000
MAX_COLUMNS = 64
MIN_SPREAD = 4
TEXT_FIRST_COLUMN = ("keystroke", "dna")   # rows start with a key name or a locus name
SPECTRA = ("visible", "near_infrared", "thermal_infrared", "depth")
_SAMPLE_POINTS = 4096


class ConnectorError(HardwareError):
    """Raised when data from a connector is refused at the boundary."""


class Connector(ABC):
    kind = None

    @abstractmethod
    def open(self) -> None:
        pass

    @abstractmethod
    def close(self) -> None:
        pass

    def describe(self) -> dict:
        return {}


class FrameSource(Connector):
    kind = "frame"

    @abstractmethod
    def read_frame(self) -> dict:
        pass


class LineSource(Connector):
    kind = "line"

    @abstractmethod
    def read_line(self) -> bytes:
        pass


class CardSource(Connector):
    kind = "card"

    @abstractmethod
    def read_card(self) -> dict:
        pass


class SampleSource(Connector):
    kind = "samples"

    @abstractmethod
    def read_recording(self) -> dict:
        pass


KINDS = {"frame": FrameSource, "line": LineSource, "card": CardSource, "samples": SampleSource}
READERS = {"frame": "read_frame", "line": "read_line", "card": "read_card", "samples": "read_recording"}


def _int(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ConnectorError(f"{name} must be a whole number from {low} to {high}.")
    return value


def _bytes(value, name, high, allow_empty=False):
    if not isinstance(value, (bytes, bytearray)):
        raise ConnectorError(f"{name} must be bytes.")
    if len(value) > high or (not allow_empty and not value):
        raise ConnectorError(f"{name} must be {'0' if allow_empty else '1'} to {high} bytes.")
    return bytes(value)


def _tag(item):
    tag = item.get("tag")
    if tag is None:
        return None
    if not isinstance(tag, str) or len(tag) != 64 or any(c not in "0123456789abcdef" for c in tag):
        raise ConnectorError("tag must be 64 lowercase hex characters (HMAC-SHA256).")
    return tag


def eight_bit(frame: dict) -> bytes:
    """8-bit pixels of a checked frame: 8-bit as is; 16-bit stretched between its 1st and 99th percentiles."""
    if frame["bit_depth"] == 8:
        return frame["samples"]
    s = frame["samples"]
    values = [(s[i] << 8) | s[i + 1] for i in range(0, len(s), 2)]
    step = max(1, len(values) // _SAMPLE_POINTS)
    ranked = sorted(values[::step])
    low, high = ranked[len(ranked) // 100], ranked[(99 * len(ranked)) // 100]
    span = max(1, high - low)
    return bytes(0 if v <= low else 255 if v >= high else ((v - low) * 255) // span for v in values)


def check_frame(item) -> dict:
    if not isinstance(item, dict):
        raise ConnectorError("read_frame() must return a dict.")
    raw = None
    if item.get("pixel_format") is not None:
        width, height, depth, samples = pixel_formats.to_gray(item, MAX_SIDE)
        raw = {"pixel_format": item["pixel_format"], "raw_samples": bytes(item["samples"])}
        for key in ("stride", "yuv_range"):
            if item.get(key) is not None:
                raw[key] = item[key]
    else:
        width = _int(item.get("width"), "width", 1, MAX_SIDE)
        height = _int(item.get("height"), "height", 1, MAX_SIDE)
        depth = item.get("bit_depth")
        if depth not in (8, 16) or isinstance(depth, bool):
            raise ConnectorError("bit_depth must be 8 or 16 (or name a pixel_format).")
        samples = _bytes(item.get("samples"), "samples", width * height * depth // 8)
        if len(samples) != width * height * depth // 8:
            raise ConnectorError(f"samples must be exactly {width * height * depth // 8} bytes "
                                 f"for {width}x{height} at {depth} bits.")
    spectrum = item.get("spectrum")
    if spectrum not in SPECTRA:
        raise ConnectorError(f"spectrum must be one of {SPECTRA}.")
    timestamp = _int(item.get("timestamp_us"), "timestamp_us", 0, 2 ** 63 - 1)
    illuminator = item.get("illuminator_on")
    if illuminator not in (None, True, False):
        raise ConnectorError("illuminator_on must be True, False or absent.")
    frame = {"width": width, "height": height, "bit_depth": depth, "samples": samples,
             "spectrum": spectrum, "timestamp_us": timestamp, "illuminator_on": illuminator,
             "tag": _tag(item)}
    if raw is not None:
        frame.update(raw)
    pixels = eight_bit(frame)
    step = max(1, len(pixels) // _SAMPLE_POINTS)
    ranked = sorted(pixels[::step])
    n = len(ranked)
    if ranked[min(n - 1, (95 * n) // 100)] - ranked[(5 * n) // 100] < MIN_SPREAD and n > 16:
        raise ConnectorError("the frame is blank or nearly uniform; the sensor may be covered.")
    return frame


def check_line(item) -> bytes:
    line = _bytes(item, "read_line() result", MAX_LINE_BYTES)
    if any(b < 0x20 and b not in (0x1D, 0x1E, 0x04) or b == 0x7F for b in line):
        raise ConnectorError("a scan may not contain control characters other than GS, RS and EOT.")
    return line


def check_card(item) -> dict:
    if not isinstance(item, dict):
        raise ConnectorError("read_card() must return a dict.")
    uid = _bytes(item.get("uid"), "uid", MAX_UID_BYTES)
    if len(uid) < 4:
        raise ConnectorError("uid must be at least 4 bytes.")
    technology = item.get("technology")
    if not isinstance(technology, str) or not 1 <= len(technology) <= 64 or not technology.isprintable():
        raise ConnectorError("technology must be 1 to 64 printable characters.")
    data = _bytes(item.get("data", b""), "data", MAX_CARD_DATA, allow_empty=True)
    return {"uid": uid, "technology": technology, "data": data, "tag": _tag(item)}


def check_recording(item) -> dict:
    if not isinstance(item, dict):
        raise ConnectorError("read_recording() must return a dict.")
    modality = item.get("modality")
    if not isinstance(modality, str) or not modality.isidentifier():
        raise ConnectorError("modality must be a modality name.")
    columns = item.get("columns")
    if (not isinstance(columns, list) or not 1 <= len(columns) <= MAX_COLUMNS
            or not all(isinstance(c, str) and c.replace("_", "").isalnum() and len(c) <= 32 for c in columns)):
        raise ConnectorError(f"columns must be 1 to {MAX_COLUMNS} names of letters, digits and underscores.")
    rows = item.get("rows")
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_ROWS:
        raise ConnectorError(f"rows must be a list of 1 to {MAX_ROWS} rows.")
    clean = []
    for index, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != len(columns):
            raise ConnectorError(f"row {index} does not have {len(columns)} values.")
        out = []
        for value in row:
            if isinstance(value, str) and modality in TEXT_FIRST_COLUMN and not out:
                if not value or len(value) > 32 or not value.isprintable() or "," in value:
                    raise ConnectorError(f"row {index} has an unusable key or locus name.")
                out.append(value)
                continue
            if isinstance(value, str) and modality == "dna" and 1 <= len(value) <= 16 \
                    and value.replace(".", "").isalnum():
                out.append(value)     # alleles such as X, Y or 9.3
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or abs(value) > 1e12:
                raise ConnectorError(f"row {index} has a value that is not a finite number of sensible size.")
            out.append(value)
        clean.append(out)
    return {"modality": modality, "columns": list(columns), "rows": clean, "tag": _tag(item)}


CHECKS = {"frame": check_frame, "line": check_line, "card": check_card, "samples": check_recording}


def canonical_bytes(kind: str, item) -> bytes:
    """The bytes an HMAC tag covers: kind, a sorted JSON header, then the payload.

    Frames, cards and recordings only: a scan line is plain bytes with
    nowhere to carry a tag, so ``"line"`` is refused like an unknown kind.
    """
    if kind == "frame" and item.get("pixel_format") is not None:
        # A converted frame is tagged as the device delivered it: the
        # connector cannot be expected to reproduce Brisart's conversion.
        header = {k: item[k] for k in ("pixel_format", "spectrum", "timestamp_us")}
        sizes = () if item["pixel_format"] in pixel_formats.ENCODED else ("width", "height")
        header.update({k: item[k] for k in sizes + ("stride", "yuv_range") if item.get(k) is not None})
        payload = bytes(item.get("raw_samples", item["samples"]))
    elif kind == "frame":
        header = {k: item[k] for k in ("width", "height", "bit_depth", "spectrum", "timestamp_us")}
        payload = bytes(item["samples"])
    elif kind == "card":
        header = {"technology": item["technology"], "uid": bytes(item["uid"]).hex()}
        payload = bytes(item.get("data", b""))
    elif kind == "samples":
        header = {"modality": item["modality"], "columns": item["columns"]}
        payload = json.dumps(item["rows"], separators=(",", ":")).encode()
    else:
        raise ConnectorError(f"unknown connector kind {kind!r}.")
    return (kind.encode() + b"\x00" + json.dumps(header, sort_keys=True, separators=(",", ":")).encode()
            + b"\x00" + payload)


def tag_item(kind: str, item, key: bytes) -> str:
    """HMAC-SHA256 tag for ``item`` under ``key`` (what a connector puts in "tag")."""
    return hmac.new(key, canonical_bytes(kind, item), hashlib.sha256).hexdigest()


class BoundaryGuard:
    """Checks a session of items from one connector."""

    def __init__(self, kind: str, tag_key: bytes = None):
        if kind not in CHECKS:
            raise ConnectorError(f"unknown connector kind {kind!r}.")
        if tag_key is not None and (not isinstance(tag_key, (bytes, bytearray)) or len(tag_key) < 16):
            raise ConnectorError("a tag key must be at least 16 bytes.")
        self.kind = kind
        self._key = bytes(tag_key) if tag_key is not None else None
        self._last_digest = None
        self._last_time = None

    def accept(self, item):
        checked = CHECKS[self.kind](item)
        if self._key is not None:
            tag = checked.get("tag") if isinstance(checked, dict) else None
            if self.kind == "line":
                raise ConnectorError("line scans cannot carry tags; use a CardSource or FrameSource "
                                     "for tamper-evident capture.")
            if tag is None:
                raise ConnectorError("this session requires tagged data and the item has no tag.")
            if not hmac.compare_digest(tag, tag_item(self.kind, checked, self._key)):
                raise ConnectorError("the item's tag does not match; it was changed after the "
                                     "connector produced it, or the key is wrong.")
        if self.kind == "frame":
            if self._last_time is not None and checked["timestamp_us"] <= self._last_time:
                raise ConnectorError("frame timestamps must rise; this frame is not newer than the last.")
            self._last_time = checked["timestamp_us"]
            digest = hashlib.sha256(checked["samples"]).digest()
            if digest == self._last_digest:
                raise ConnectorError("this frame is byte-identical to the previous one; the feed may be "
                                     "frozen or replayed.")
            self._last_digest = digest
        return checked
