"""
File: hardware/connectors/frame_stream.py

Purpose
-------
The Brisart Frame Stream: a small binary record format any program, in any
language, can write to hand camera frames to Identity Tools, and the
built-in ``frame-stream`` connector that reads it. A lab that would rather
not write a Python connector runs its own capture program -- built on its
camera's SDK, in whatever language that SDK uses -- and has it write frame
records to a file, a pipe, standard output or a local TCP socket. Identity
Tools reads them, and every check after that is the same as for any other
FrameSource.

Record layout (all numbers big-endian), one per frame:

====== ======= ==================================================
Offset Size    Field
====== ======= ==================================================
0      4       magic ``BRF1``
4      16      pixel format name, ASCII, padded with zero bytes
               (any name in pixel_formats.FORMATS)
20     1       spectrum: 0 visible, 1 near-infrared, 2 thermal
               infrared, 3 depth
21     1       flags: 1 illuminator state known, 2 illuminator on,
               4 a 32-byte HMAC tag follows the header,
               8 YUV samples use the full 0-255 range
22     2       reserved, must be 0
24     4       width (0 for an encoded picture whose size is inside it)
28     4       height (likewise)
32     4       stride in bytes (0 for rows without padding)
36     8       timestamp in microseconds; must rise frame to frame
44     4       payload length in bytes
48     32      HMAC-SHA256 tag, only when flag 4 is set
48/80  n       payload: the frame buffer exactly as the camera gave it
====== ======= ==================================================

Public interface:
- class FrameStreamError(ConnectorError) -- A record is malformed or the
  stream cannot be opened.
- HEADER_SIZE = 48, MAGIC = b"BRF1", MAX_PAYLOAD = 256 MiB.
- encode_frame(frame, tag=None) -- One record for a frame dict (what a
  Python bridge writes; other languages follow the table above).
- decode_header(header) -- Parse 48 header bytes into a dict.
- class FrameStreamSource(FrameSource) -- Built-in name ``frame-stream``.
  Arguments: ``source`` (a file or named-pipe path, ``-`` for standard
  input, ``tcp://HOST:PORT`` to connect, or ``listen://HOST:PORT`` to wait
  for one local connection) and ``timeout`` (seconds, default 10, for
  sockets).

Communication / relationships
-----------------------------
Depends on: hardware/connectors/contracts.py, pixel_formats.py.
Standard library: socket, struct, sys.
Imported by: hardware/connectors/loader.py (built-in ``frame-stream``),
biometrics/app.py (``capture --stream``).
Covered by tests: hardware/tests/test_frame_stream.py.

Settings / parameters
---------------------
- SPECTRUM_CODES -- 0 visible, 1 near_infrared, 2 thermal_infrared, 3 depth.
- MAX_PAYLOAD = 256 MiB -- Larger records are refused before reading.

Edge cases
----------
- A clean end of stream before a record starts, a record cut short, a bad
  magic, unknown flags, non-zero reserved bytes, an unknown format name or
  a payload over the limit are refused with what was wrong.
- ``listen://`` accepts loopback addresses only (127.0.0.1, ::1,
  localhost), so a stream can come only from a program on the same machine.
- ``tcp://`` connects anywhere the lab points it; keep cameras and bridges
  on an isolated network, as the stream is not encrypted. Use tags
  (``--tag-key-file``) to detect changes in transit.

Known limitations
-----------------
- One stream carries one camera; run one capture per stream.

Examples
--------
::

    capture face.pgm --stream tcp://127.0.0.1:5600
    capture clip.brvid --stream - --clip 3 < frames.brf
"""

import socket
import struct
import sys

from hardware.connectors import pixel_formats
from hardware.connectors.contracts import SPECTRA, ConnectorError, FrameSource

MAGIC = b"BRF1"
HEADER = struct.Struct(">4s16sBBHIIIQI")
HEADER_SIZE = HEADER.size
TAG_SIZE = 32
MAX_PAYLOAD = 256 * 1024 * 1024
SPECTRUM_CODES = dict(enumerate(SPECTRA))
FLAG_ILLUMINATOR_KNOWN, FLAG_ILLUMINATOR_ON, FLAG_TAG, FLAG_FULL_RANGE = 1, 2, 4, 8
LOOPBACK = ("127.0.0.1", "::1", "localhost")


class FrameStreamError(ConnectorError):
    """A frame stream record is malformed, or the stream cannot be opened."""


def encode_frame(frame: dict, tag=None) -> bytes:
    """One Brisart Frame Stream record for ``frame`` (keys as in the frame contract)."""
    fmt = frame.get("pixel_format") or ("gray8" if frame.get("bit_depth", 8) == 8 else "gray16be")
    if fmt not in pixel_formats.FORMATS:
        raise FrameStreamError(f"unknown pixel format {fmt!r}.")
    codes = {name: code for code, name in SPECTRUM_CODES.items()}
    if frame.get("spectrum", "visible") not in codes:
        raise FrameStreamError(f"spectrum must be one of {SPECTRA}.")
    flags = 0
    if frame.get("illuminator_on") is not None:
        flags |= FLAG_ILLUMINATOR_KNOWN | (FLAG_ILLUMINATOR_ON if frame["illuminator_on"] else 0)
    if tag is not None:
        flags |= FLAG_TAG
    if frame.get("yuv_range") == "full":
        flags |= FLAG_FULL_RANGE
    payload = bytes(frame["samples"])
    header = HEADER.pack(MAGIC, fmt.encode("ascii"), codes[frame.get("spectrum", "visible")], flags, 0,
                         frame.get("width") or 0, frame.get("height") or 0, frame.get("stride") or 0,
                         frame["timestamp_us"], len(payload))
    if tag is not None:
        tag = bytes.fromhex(tag) if isinstance(tag, str) else bytes(tag)
        if len(tag) != TAG_SIZE:
            raise FrameStreamError("a tag must be 32 bytes (64 hex characters).")
        header += tag
    return header + payload


def decode_header(header: bytes) -> dict:
    """Parse the fixed 48-byte record header."""
    if len(header) != HEADER_SIZE:
        raise FrameStreamError("a record header is cut short.")
    magic, name, spectrum, flags, reserved, width, height, stride, timestamp, length = HEADER.unpack(header)
    if magic != MAGIC:
        raise FrameStreamError("not a Brisart Frame Stream record (bad magic); the stream may be out of step.")
    if reserved or flags & ~15:
        raise FrameStreamError("the record uses reserved bytes or unknown flags (written by a newer version?).")
    try:
        fmt = name.rstrip(b"\0").decode("ascii")
    except UnicodeDecodeError:
        fmt = ""
    if fmt not in pixel_formats.FORMATS or b"\0" in name.rstrip(b"\0"):
        raise FrameStreamError(f"unknown pixel format {name.rstrip(bytes(1))!r}.")
    if spectrum not in SPECTRUM_CODES:
        raise FrameStreamError(f"unknown spectrum code {spectrum}.")
    if length == 0 or length > MAX_PAYLOAD:
        raise FrameStreamError(f"a payload must be 1 byte to {MAX_PAYLOAD} bytes; this one is {length}.")
    if timestamp >= 2 ** 63:
        raise FrameStreamError("the timestamp is out of range.")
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


def _host_port(text: str):
    host, sep, port = text.rpartition(":")
    host = host.strip("[]")
    if not sep or not host or not port.isdigit() or not 1 <= int(port) <= 65535:
        raise FrameStreamError(f"{text!r} must be HOST:PORT with a port from 1 to 65535.")
    return host, int(port)


class FrameStreamSource(FrameSource):
    """Reads Brisart Frame Stream records from a file, pipe, standard input or TCP socket."""

    def __init__(self, source: str = "-", timeout=10):
        if not isinstance(source, str) or not source:
            raise FrameStreamError("source must be a path, -, tcp://HOST:PORT or listen://HOST:PORT.")
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0.1 <= timeout <= 3600:
            raise FrameStreamError("timeout must be from 0.1 to 3600 seconds.")
        self.source = source
        self.timeout = float(timeout)
        self._stream = None
        self._closers = []
        if source.startswith("listen://"):
            host, _ = _host_port(source[len("listen://"):])
            if host not in LOOPBACK:
                raise FrameStreamError("listen:// accepts loopback addresses only (127.0.0.1, ::1, localhost).")

    def describe(self) -> dict:
        return {"connector": "frame-stream", "source": self.source}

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
                family = socket.AF_INET6 if ":" in host else socket.AF_INET
                server = socket.socket(family, socket.SOCK_STREAM)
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
            raise FrameStreamError(f"cannot open the frame stream {source}: {exc}") from None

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
            raise FrameStreamError(f"the frame stream failed while reading {what}: {exc}") from None
        data = b"".join(chunks)
        if len(data) != size:
            if allow_end and not data:
                raise FrameStreamError("the frame stream ended; no more frames.")
            raise FrameStreamError(f"the frame stream ended inside {what}.")
        return data

    def read_frame(self) -> dict:
        if self._stream is None:
            raise FrameStreamError("the frame stream is not open; call open() first.")
        header = decode_header(self._exact(HEADER_SIZE, "a record header", allow_end=True))
        tag = self._exact(TAG_SIZE, "a tag").hex() if header.pop("has_tag") else None
        header["samples"] = self._exact(header.pop("length"), "a frame payload")
        if tag is not None:
            header["tag"] = tag
        return header
