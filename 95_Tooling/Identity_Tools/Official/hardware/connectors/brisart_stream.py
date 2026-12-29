"""
File: hardware/connectors/brisart_stream.py

Purpose
-------
The Brisart Stream: the one connection a research lab needs to bring any
device to Identity Tools. The lab's own program -- built on its device's
SDK, in any language -- writes small binary records to a file, a pipe,
standard output or a socket, and every Identity Tools command that reads a
device reads them through ``--stream``. Four record types cover every
device the connector contracts describe:

- ``BRF1`` frame -- a camera or imaging-sensor frame in the camera's own
  pixel format (unchanged from 1.22.0's Brisart Frame Stream).
- ``BRL1`` line -- one barcode, QR or magnetic-stripe scan.
- ``BRC1`` card -- a smart-card, NFC or RFID read: UID, technology, data.
- ``BRS1`` samples -- a signature, keystroke, breath, ECG, DNA, saliva ...
  recording, as the same CSV text the modality's files use.

Nothing of Identity Tools runs in the lab's program, and nothing of the
lab's program runs in Identity Tools. After a record is read, the same
boundary checks, tags and replay checks apply as for any connector.

Record layouts (all numbers big-endian):

Frame ``BRF1`` -- 48-byte header: magic (4), pixel format name ASCII
zero-padded (16), spectrum (1: 0 visible, 1 near-infrared, 2 thermal
infrared, 3 depth), flags (1: 1 illuminator known, 2 illuminator on, 4 tag
follows, 8 full-range YUV), reserved 0 (2), width (4), height (4), stride
(4, 0 = unpadded), timestamp in microseconds (8), payload length (4); then
the 32-byte tag if flagged; then the frame buffer.

Line ``BRL1`` -- 12-byte header: magic (4), flags 0 (1), reserved 0 (3),
length (4); then the scan bytes. Scans carry no tags.

Card ``BRC1`` -- 12-byte header: magic (4), flags (1: 4 tag follows), UID
length (1), technology length (1), reserved 0 (1), data length (4); then
the tag if flagged; then UID bytes, technology ASCII, data bytes.

Samples ``BRS1`` -- 12-byte header: magic (4), flags (1: 4 tag follows),
reserved 0 (3), text length (4); then the tag if flagged; then UTF-8 text:
a first line ``modality=NAME``, a CSV header line, and one CSV line per
row, exactly as in that modality's recording files.

Tags are HMAC-SHA256 over contracts.canonical_bytes() of the item, the same
value a Python connector would put in ``"tag"``.

Public interface:
- class StreamError(ConnectorError) -- A record is malformed, of the wrong
  type for the command, or the stream cannot be opened.
- encode_frame(frame, tag=None), encode_line(data), encode_card(card,
  tag=None), encode_recording(recording, tag=None) -- One record each (for
  Python programs; other languages follow the layouts above).
- decode_frame_header(header) -- Parse a 48-byte frame header.
- StreamFrameSource, StreamLineSource, StreamCardSource, StreamSampleSource
  -- The connectors. Arguments: ``source`` (a file or named-pipe path, ``-``
  for standard input, ``tcp://HOST:PORT`` to connect, or
  ``listen://HOST:PORT`` to wait for one local connection) and ``timeout``
  (seconds, default 10, for sockets).
- for_kind(kind) -- The connector class for a contract kind.

Communication / relationships
-----------------------------
Depends on: hardware/connectors/contracts.py, pixel_formats.py.
Standard library: csv, io, socket, struct, sys.
Imported by: hardware/connectors/loader.py (built-in ``brisart-stream``
and its older name ``frame-stream``), stream_bridge.py (encoders),
biometrics/app.py (``--stream``).
Covered by tests: hardware/tests/test_brisart_stream.py.

Settings / parameters
---------------------
- MAX_PAYLOAD = 256 MiB for frames; MAX_TEXT = 16 MiB for recordings;
  lines, UIDs and card data follow the contract limits.

Edge cases
----------
- A clean end of stream before a record is "the stream ended"; a record cut
  short, a bad magic, reserved bytes or unknown flags are refused.
- A record of another type than the command reads is refused with both
  types named (for example a frame sent to ``scan``).
- ``listen://`` accepts loopback addresses only (127.0.0.1, ::1,
  localhost). ``tcp://`` connects anywhere; the stream is not encrypted,
  so keep it on the same machine or an isolated network and use tags.

Known limitations
-----------------
- One stream carries one device's records for one command at a time.

Examples
--------
::

    capture face.pgm --stream tcp://127.0.0.1:5600
    scan --stream -          < scans.brs
    read-card --stream listen://127.0.0.1:5601
    record sig.csv --modality signature --stream pad.brs
"""

import csv
import io
import socket
import struct
import sys

from hardware.connectors import pixel_formats
from hardware.connectors.contracts import (MAX_CARD_DATA, MAX_LINE_BYTES, MAX_UID_BYTES, SPECTRA,
                                           TEXT_FIRST_COLUMN, CardSource, ConnectorError, FrameSource,
                                           LineSource, SampleSource)

FRAME, LINE, CARD, SAMPLES = b"BRF1", b"BRL1", b"BRC1", b"BRS1"
KIND_OF = {FRAME: "frame", LINE: "line", CARD: "card", SAMPLES: "samples"}
FRAME_HEADER = struct.Struct(">4s16sBBHIIIQI")
SHORT_HEADER = struct.Struct(">4sBBBBI")
TAG_SIZE = 32
MAX_PAYLOAD = 256 * 1024 * 1024
MAX_TEXT = 16 * 1024 * 1024
SPECTRUM_CODES = dict(enumerate(SPECTRA))
FLAG_ILLUMINATOR_KNOWN, FLAG_ILLUMINATOR_ON, FLAG_TAG, FLAG_FULL_RANGE = 1, 2, 4, 8
LOOPBACK = ("127.0.0.1", "::1", "localhost")


class StreamError(ConnectorError):
    """A Brisart Stream record is malformed or unexpected, or the stream cannot be opened."""


def _tag_bytes(tag) -> bytes:
    tag = bytes.fromhex(tag) if isinstance(tag, str) else bytes(tag)
    if len(tag) != TAG_SIZE:
        raise StreamError("a tag must be 32 bytes (64 hex characters).")
    return tag


# ---------------------------------------------------------------- writers

def encode_frame(frame: dict, tag=None) -> bytes:
    """One ``BRF1`` record for ``frame`` (keys as in the frame contract)."""
    fmt = frame.get("pixel_format") or ("gray8" if frame.get("bit_depth", 8) == 8 else "gray16be")
    if fmt not in pixel_formats.FORMATS:
        raise StreamError(f"unknown pixel format {fmt!r}.")
    codes = {name: code for code, name in SPECTRUM_CODES.items()}
    if frame.get("spectrum", "visible") not in codes:
        raise StreamError(f"spectrum must be one of {SPECTRA}.")
    flags = 0
    if frame.get("illuminator_on") is not None:
        flags |= FLAG_ILLUMINATOR_KNOWN | (FLAG_ILLUMINATOR_ON if frame["illuminator_on"] else 0)
    if tag is not None:
        flags |= FLAG_TAG
    if frame.get("yuv_range") == "full":
        flags |= FLAG_FULL_RANGE
    payload = bytes(frame["samples"])
    header = FRAME_HEADER.pack(FRAME, fmt.encode("ascii"), codes[frame.get("spectrum", "visible")], flags, 0,
                               frame.get("width") or 0, frame.get("height") or 0, frame.get("stride") or 0,
                               frame["timestamp_us"], len(payload))
    return header + (_tag_bytes(tag) if tag is not None else b"") + payload


def encode_line(data: bytes) -> bytes:
    """One ``BRL1`` record for a scan."""
    data = bytes(data)
    return SHORT_HEADER.pack(LINE, 0, 0, 0, 0, len(data)) + data


def encode_card(card: dict, tag=None) -> bytes:
    """One ``BRC1`` record for ``{"uid", "technology", "data"}``."""
    uid, tech, data = bytes(card["uid"]), card["technology"].encode("ascii"), bytes(card.get("data", b""))
    if not 1 <= len(uid) <= 255 or not 1 <= len(tech) <= 255:
        raise StreamError("uid and technology must each be 1 to 255 bytes.")
    header = SHORT_HEADER.pack(CARD, FLAG_TAG if tag is not None else 0, len(uid), len(tech), 0, len(data))
    return header + (_tag_bytes(tag) if tag is not None else b"") + uid + tech + data


def encode_recording(recording: dict, tag=None) -> bytes:
    """One ``BRS1`` record for ``{"modality", "columns", "rows"}``."""
    out = io.StringIO()
    out.write(f"modality={recording['modality']}\n")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(recording["columns"])
    writer.writerows([[repr(v) if isinstance(v, float) else v for v in row] for row in recording["rows"]])
    text = out.getvalue().encode("utf-8")
    header = SHORT_HEADER.pack(SAMPLES, FLAG_TAG if tag is not None else 0, 0, 0, 0, len(text))
    return header + (_tag_bytes(tag) if tag is not None else b"") + text


# ---------------------------------------------------------------- parsing

def decode_frame_header(header: bytes) -> dict:
    """Parse the fixed 48-byte frame header."""
    if len(header) != FRAME_HEADER.size:
        raise StreamError("a frame record header is cut short.")
    magic, name, spectrum, flags, reserved, width, height, stride, timestamp, length = FRAME_HEADER.unpack(header)
    if magic != FRAME:
        raise StreamError("not a frame record (bad magic); the stream may be out of step.")
    if reserved or flags & ~15:
        raise StreamError("the record uses reserved bytes or unknown flags (written by a newer version?).")
    stripped = name.rstrip(b"\0")
    fmt = stripped.decode("ascii", "replace")
    if fmt not in pixel_formats.FORMATS or b"\0" in stripped:
        raise StreamError(f"unknown pixel format {stripped!r}.")
    if spectrum not in SPECTRUM_CODES:
        raise StreamError(f"unknown spectrum code {spectrum}.")
    if length == 0 or length > MAX_PAYLOAD:
        raise StreamError(f"a payload must be 1 byte to {MAX_PAYLOAD} bytes; this one is {length}.")
    if timestamp >= 2 ** 63:
        raise StreamError("the timestamp is out of range.")
    item = {"pixel_format": fmt, "spectrum": SPECTRUM_CODES[spectrum], "timestamp_us": timestamp,
            "length": length, "has_tag": bool(flags & FLAG_TAG)}
    if width or height:
        item["width"], item["height"] = width, height
    if stride:
        item["stride"] = stride
    if flags & FLAG_ILLUMINATOR_KNOWN:
        item["illuminator_on"] = bool(flags & FLAG_ILLUMINATOR_ON)
    if flags & FLAG_FULL_RANGE:
        item["yuv_range"] = "full"
    return item


def _parse_recording(text: bytes) -> dict:
    try:
        lines = text.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        raise StreamError("a recording record is not UTF-8 text.") from None
    if len(lines) < 3 or not lines[0].startswith("modality="):
        raise StreamError("a recording record needs a modality= line, a header line and at least one row.")
    modality = lines[0][len("modality="):].strip()
    try:
        table = list(csv.reader(lines[1:]))
    except csv.Error as exc:
        raise StreamError(f"a recording record's CSV is damaged: {exc}") from None
    columns, rows = table[0], []
    for number, cells in enumerate(table[1:], 1):
        row = []
        for position, cell in enumerate(cells):
            if position == 0 and modality in TEXT_FIRST_COLUMN:
                row.append(cell)
                continue
            try:
                row.append(float(cell) if any(c in cell for c in ".eEn") else int(cell))
            except ValueError:
                raise StreamError(f"row {number} of the recording has a value that is not a number.") from None
        rows.append(row)
    return {"modality": modality, "columns": columns, "rows": rows}


def _host_port(text: str):
    host, sep, port = text.rpartition(":")
    host = host.strip("[]")
    if not sep or not host or not port.isdigit() or not 1 <= int(port) <= 65535:
        raise StreamError(f"{text!r} must be HOST:PORT with a port from 1 to 65535.")
    return host, int(port)


# ---------------------------------------------------------------- connectors

class _StreamReader:
    """Opening, closing and exact reads shared by the four stream connectors."""

    def __init__(self, source: str = "-", timeout=10):
        if not isinstance(source, str) or not source:
            raise StreamError("source must be a path, -, tcp://HOST:PORT or listen://HOST:PORT.")
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0.1 <= timeout <= 3600:
            raise StreamError("timeout must be from 0.1 to 3600 seconds.")
        self.source = source
        self.timeout = float(timeout)
        self._stream = None
        self._closers = []
        if source.startswith("listen://"):
            host, _ = _host_port(source[len("listen://"):])
            if host not in LOOPBACK:
                raise StreamError("listen:// accepts loopback addresses only (127.0.0.1, ::1, localhost).")

    def describe(self) -> dict:
        return {"connector": "brisart-stream", "kind": self.kind, "source": self.source}

    def open(self) -> None:
        if self._stream is not None:
            return
        source = self.source
        try:
            if source == "-":
                self._stream = sys.stdin.buffer
            elif source.startswith("tcp://"):
                conn = socket.create_connection(_host_port(source[len("tcp://"):]), timeout=self.timeout)
                self._closers.append(conn)
                self._stream = conn.makefile("rb")
            elif source.startswith("listen://"):
                host, port = _host_port(source[len("listen://"):])
                server = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET, socket.SOCK_STREAM)
                self._closers.append(server)
                server.bind((host, port))
                server.listen(1)
                server.settimeout(self.timeout)
                conn, _ = server.accept()
                conn.settimeout(self.timeout)
                self._closers.append(conn)
                self._stream = conn.makefile("rb")
            else:
                self._stream = open(source, "rb")
                self._closers.append(self._stream)
        except (OSError, socket.timeout) as exc:
            self.close()
            raise StreamError(f"cannot open the stream {source}: {exc}") from None

    def close(self) -> None:
        for item in reversed(self._closers):
            try:
                item.close()
            except OSError:
                pass
        self._closers = []
        self._stream = None

    def _exact(self, size: int, what: str, allow_end: bool = False) -> bytes:
        chunks, have = [], 0
        try:
            while have < size:
                chunk = self._stream.read(size - have)
                if not chunk:
                    break
                chunks.append(chunk)
                have += len(chunk)
        except (OSError, socket.timeout) as exc:
            raise StreamError(f"the stream failed while reading {what}: {exc}") from None
        data = b"".join(chunks)
        if len(data) != size:
            if allow_end and not data:
                raise StreamError("the stream ended; no more records.")
            raise StreamError(f"the stream ended inside {what}.")
        return data

    def _next(self, wanted: bytes) -> bytes:
        """Read the next record's magic and check it is the type this command reads."""
        if self._stream is None:
            raise StreamError("the stream is not open; call open() first.")
        magic = self._exact(4, "a record header", allow_end=True)
        if magic not in KIND_OF:
            raise StreamError("not a Brisart Stream record (bad magic); the stream may be out of step.")
        if magic != wanted:
            raise StreamError(f"this command reads {KIND_OF[wanted]} records, but the stream sent a "
                              f"{KIND_OF[magic]} record.")
        return magic

    def _short(self, magic: bytes) -> tuple:
        _, flags, a, b, reserved, length = SHORT_HEADER.unpack(magic + self._exact(8, "a record header"))
        if reserved or flags & ~FLAG_TAG:
            raise StreamError("the record uses reserved bytes or unknown flags (written by a newer version?).")
        tag = self._exact(TAG_SIZE, "a tag").hex() if flags & FLAG_TAG else None
        return a, b, length, tag


class StreamFrameSource(_StreamReader, FrameSource):
    """Camera frames from ``BRF1`` records."""

    def read_frame(self) -> dict:
        magic = self._next(FRAME)
        header = decode_frame_header(magic + self._exact(FRAME_HEADER.size - 4, "a frame header"))
        tag = self._exact(TAG_SIZE, "a tag").hex() if header.pop("has_tag") else None
        header["samples"] = self._exact(header.pop("length"), "a frame payload")
        if tag is not None:
            header["tag"] = tag
        return header


class StreamLineSource(_StreamReader, LineSource):
    """Scanner lines from ``BRL1`` records."""

    def read_line(self) -> bytes:
        magic = self._next(LINE)
        _, flags, a, b, reserved, length = SHORT_HEADER.unpack(magic + self._exact(8, "a record header"))
        if flags or a or b or reserved:
            raise StreamError("a line record must have flags and reserved bytes of 0; scans carry no tags.")
        if not 1 <= length <= MAX_LINE_BYTES:
            raise StreamError(f"a scan must be 1 to {MAX_LINE_BYTES} bytes; this one is {length}.")
        return self._exact(length, "a scan")


class StreamCardSource(_StreamReader, CardSource):
    """Card reads from ``BRC1`` records."""

    def read_card(self) -> dict:
        uid_length, tech_length, data_length, tag = self._short(self._next(CARD))
        if not 1 <= uid_length <= MAX_UID_BYTES or not 1 <= tech_length <= 64 or data_length > MAX_CARD_DATA:
            raise StreamError(f"a card record needs a 1-{MAX_UID_BYTES} byte UID, a 1-64 character technology "
                              f"and at most {MAX_CARD_DATA} data bytes.")
        uid = self._exact(uid_length, "a card UID")
        technology = self._exact(tech_length, "a card technology").decode("ascii", "replace")
        card = {"uid": uid, "technology": technology, "data": self._exact(data_length, "card data")}
        if tag is not None:
            card["tag"] = tag
        return card


class StreamSampleSource(_StreamReader, SampleSource):
    """Sensor recordings from ``BRS1`` records."""

    def read_recording(self) -> dict:
        a, b, length, tag = self._short(self._next(SAMPLES))
        if a or b:
            raise StreamError("a recording record must have reserved bytes of 0.")
        if not 1 <= length <= MAX_TEXT:
            raise StreamError(f"a recording must be 1 byte to {MAX_TEXT} bytes of text; this one is {length}.")
        recording = _parse_recording(self._exact(length, "a recording"))
        if tag is not None:
            recording["tag"] = tag
        return recording


_CLASSES = {"frame": StreamFrameSource, "line": StreamLineSource, "card": StreamCardSource,
            "samples": StreamSampleSource}


def for_kind(kind: str):
    """The stream connector class for a contract kind (frame, line, card or samples)."""
    if kind not in _CLASSES:
        raise StreamError(f"kind must be one of {sorted(_CLASSES)}.")
    return _CLASSES[kind]
