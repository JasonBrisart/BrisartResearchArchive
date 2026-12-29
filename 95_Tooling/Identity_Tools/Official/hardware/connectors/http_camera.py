"""
File: hardware/connectors/http_camera.py

Purpose
-------
The built-in FrameSource connector for network cameras that serve pictures
over plain HTTP: most IP, CCTV and document cameras, and phone webcam apps,
offer either a snapshot URL (one JPEG per request) or a Motion-JPEG stream
(one long response of JPEG parts). Both are read here with Identity Tools'
own HTTP client over a TCP socket and decoded with its own JPEG, PNG, BMP and
Netpbm readers; no outside program or library is involved.

The mode is chosen from the camera's first response: ``multipart/
x-mixed-replace`` is a stream, kept open and read part by part; a single
image is a snapshot URL, requested again for every frame.

Public interface:
- class HttpCameraError(HardwareError) -- Bad URL, refused or malformed response.
- parse_url(url) -- ``(host, port, path)`` for an ``http://`` URL.
- class HttpCameraFrameSource(FrameSource) -- The connector: ``--connector
  http-camera --connector-arg url=http://...``, or ``capture --camera URL``.
  Arguments: ``url``; ``user`` and ``password`` (HTTP Basic sign-in);
  ``spectrum`` ("visible"; "near_infrared" or "thermal_infrared" for such
  cameras, which HTTP cannot report); ``max_side`` (1024, longest side of
  the delivered frame); ``timeout`` (10 seconds per network wait).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts, hardware.exceptions,
biometrics.codecs.image_loader, biometrics.codecs.image_tools.
Standard library: base64, socket, time.
Imported by: hardware/connectors/loader.py (built-in name ``http-camera``);
biometrics/app.py (``capture --camera``).
Covered by tests: hardware/tests/test_cameras.py (a local test server).

Settings / parameters
---------------------
- MAX_HEADER_BYTES = 65536, MAX_HEADERS = 100 -- Response header limits.
- MAX_IMAGE_BYTES = 16 MiB -- Largest picture accepted.
- MAX_SIDE_LIMIT = 4096 -- Largest ``max_side`` allowed.

Edge cases
----------
- Only ``http://`` URLs are accepted. A user name or password inside the URL
  is refused; pass them as ``user``/``password`` so they are not printed.
- Redirects are not followed; a 3xx, 401 or other non-200 status is reported
  with its code. Only Basic sign-in is offered; a camera that requires
  Digest sign-in is refused with that reason.
- Bodies may use Content-Length, chunked transfer or close-delimited form;
  every size is capped before reading.
- A stream part without Content-Length is read up to the next boundary.
- Frames are 8-bit grayscale, timestamped when they arrive.

Known limitations
-----------------
- No HTTPS: TLS would need an outside cryptographic library. Keep cameras
  on an isolated network, or connect them through a lab connector.
- No RTSP, H.264 or H.265 video; most cameras that stream those also offer a
  snapshot or MJPEG URL.
- Decoding is pure Python: about 1.4 s for a 640x480 JPEG at full size and
  about 0.6 s at half size in development, so a stream delivers roughly one
  frame a second and older parts are read in turn, not skipped.
- Not tested against a physical camera; tested with a local server.

Examples
--------
::

    python cli.py biometrics capture face.pgm --camera http://10.0.0.20/snapshot.jpg
    python cli.py biometrics capture walk.brvid --connector http-camera \\
        --connector-arg url=http://10.0.0.20/video.mjpg --connector-arg user=lab \\
        --connector-arg password=... --clip 4 --fps 1
"""

import base64
import socket
import time

from biometrics.codecs import image_loader, image_tools
from hardware.connectors.contracts import FrameSource
from hardware.exceptions import HardwareError

MAX_HEADER_BYTES = 65536
MAX_HEADERS = 100
MAX_IMAGE_BYTES = 16 * 1024 * 1024
MAX_SIDE_LIMIT = 4096
_SPECTRA = ("visible", "near_infrared", "thermal_infrared")


class HttpCameraError(HardwareError):
    """Raised when the camera URL or its response cannot be used."""


def parse_url(url) -> tuple:
    """``(host, port, path)`` of an ``http://host[:port]/path`` URL."""
    if not isinstance(url, str) or not url.lower().startswith("http://"):
        raise HttpCameraError("the camera URL must start with http:// (HTTPS is not supported).")
    if any(c in url for c in "\r\n\t ") or len(url) > 2048:
        raise HttpCameraError("the camera URL contains spaces or line breaks, or is too long.")
    rest = url[7:]
    slash = rest.find("/")
    authority, path = (rest, "/") if slash < 0 else (rest[:slash], rest[slash:])
    if "@" in authority:
        raise HttpCameraError("put the user name and password in user= and password=, not in the URL.")
    host, port = authority, 80
    if authority.startswith("["):
        end = authority.find("]")
        if end < 0:
            raise HttpCameraError("unclosed [ in the camera address.")
        host, tail = authority[1:end], authority[end + 1:]
        if tail:
            if not tail.startswith(":"):
                raise HttpCameraError("unexpected text after the camera address.")
            port = tail[1:]
    elif ":" in authority:
        host, port = authority.rsplit(":", 1)
    if not host:
        raise HttpCameraError("the camera URL has no host.")
    try:
        port = int(port)
    except ValueError:
        raise HttpCameraError("the camera port must be a number.") from None
    if not 1 <= port <= 65535:
        raise HttpCameraError("the camera port must be 1 to 65535.")
    return host, port, path


class _Reader:
    """Buffered reads from a socket with a size budget on every call."""

    def __init__(self, sock):
        self._sock = sock
        self._buf = bytearray()

    def _more(self) -> bool:
        try:
            chunk = self._sock.recv(65536)
        except socket.timeout:
            raise HttpCameraError("the camera stopped sending (timed out).") from None
        except OSError as exc:
            raise HttpCameraError(f"the connection to the camera failed: {exc}") from None
        self._buf += chunk
        return bool(chunk)

    def line(self, limit: int) -> bytes:
        while True:
            end = self._buf.find(b"\n")
            if end >= 0:
                out = bytes(self._buf[:end + 1])
                del self._buf[:end + 1]
                return out.rstrip(b"\r\n")
            if len(self._buf) > limit:
                raise HttpCameraError("a line from the camera is too long.")
            if not self._more():
                raise HttpCameraError("the camera closed the connection mid-response.")

    def exact(self, count: int) -> bytes:
        while len(self._buf) < count:
            if not self._more():
                raise HttpCameraError("the camera closed the connection mid-picture.")
        out = bytes(self._buf[:count])
        del self._buf[:count]
        return out

    def until(self, marker: bytes, limit: int) -> bytes:
        """Bytes up to (not including) ``marker``, which is consumed."""
        start = 0
        while True:
            found = self._buf.find(marker, start)
            if found >= 0:
                out = bytes(self._buf[:found])
                del self._buf[:found + len(marker)]
                return out
            if len(self._buf) > limit:
                raise HttpCameraError("a picture from the camera is larger than the limit.")
            start = max(0, len(self._buf) - len(marker))
            if not self._more():
                raise HttpCameraError("the camera closed the stream mid-picture.")

    def unread(self, data: bytes) -> None:
        self._buf[:0] = data

    def rest(self, limit: int) -> bytes:
        while self._more():
            if len(self._buf) > limit:
                raise HttpCameraError("a picture from the camera is larger than the limit.")
        out = bytes(self._buf)
        self._buf.clear()
        return out


def _headers(reader) -> dict:
    headers, total = {}, 0
    while True:
        line = reader.line(MAX_HEADER_BYTES)
        total += len(line) + 2
        if total > MAX_HEADER_BYTES or len(headers) > MAX_HEADERS:
            raise HttpCameraError("the camera sent too many or too large headers.")
        if not line:
            return headers
        name, sep, value = line.partition(b":")
        if not sep:
            raise HttpCameraError("the camera sent a malformed header line.")
        headers[name.strip().decode("latin-1").lower()] = value.strip().decode("latin-1")


def _length(headers) -> int:
    value = headers.get("content-length")
    if value is None:
        return None
    if not (value.isascii() and value.isdigit()):     # "²" passes isdigit() alone
        raise HttpCameraError("the camera sent an invalid Content-Length.")
    length = int(value)
    if length > MAX_IMAGE_BYTES:
        raise HttpCameraError(f"the camera's picture is over {MAX_IMAGE_BYTES} bytes.")
    return length


def _chunked(reader) -> bytes:
    body = bytearray()
    while True:
        size_line = reader.line(1024).split(b";", 1)[0].strip()
        try:
            size = int(size_line, 16)
        except ValueError:
            raise HttpCameraError("the camera sent a malformed chunk size.") from None
        if size == 0:
            _headers(reader)          # trailers, normally none
            return bytes(body)
        if len(body) + size > MAX_IMAGE_BYTES:
            raise HttpCameraError(f"the camera's picture is over {MAX_IMAGE_BYTES} bytes.")
        body += reader.exact(size)
        if reader.exact(2) != b"\r\n":
            raise HttpCameraError("the camera sent a malformed chunk.")


class HttpCameraFrameSource(FrameSource):
    """FrameSource over an HTTP snapshot URL or Motion-JPEG stream."""

    def __init__(self, url="", user=None, password=None, spectrum="visible", max_side=1024, timeout=10):
        self._host, self._port, self._path = parse_url(url)
        self._url = url
        if spectrum not in _SPECTRA:
            raise HttpCameraError(f"spectrum must be one of {_SPECTRA}.")
        if isinstance(max_side, bool) or not isinstance(max_side, int) or not 16 <= max_side <= MAX_SIDE_LIMIT:
            raise HttpCameraError(f"max_side must be a whole number from 16 to {MAX_SIDE_LIMIT}.")
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0.1 <= timeout <= 300:
            raise HttpCameraError("timeout must be 0.1 to 300 seconds.")
        if (user is None) != (password is None):
            raise HttpCameraError("give both user and password, or neither.")
        self._auth = None
        if user is not None:
            token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
            self._auth = f"Basic {token}"
        self._spectrum, self._max_side, self._timeout = spectrum, max_side, float(timeout)
        self._sock = self._reader = None
        self._boundary = self._token = None
        self._first = None
        self._open = False

    # -- HTTP ---------------------------------------------------------------
    def _request(self) -> dict:
        try:
            sock = socket.create_connection((self._host, self._port), timeout=self._timeout)
        except OSError as exc:
            raise HttpCameraError(f"cannot reach the camera at {self._host}:{self._port}: {exc}") from None
        host = f"[{self._host}]" if ":" in self._host else self._host
        lines = [f"GET {self._path} HTTP/1.1", f"Host: {host}:{self._port}",
                 "User-Agent: BrisartIdentityTools", "Accept: image/*, multipart/x-mixed-replace",
                 "Connection: close"]
        if self._auth:
            lines.append(f"Authorization: {self._auth}")
        try:
            sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode("latin-1"))
        except OSError as exc:
            sock.close()
            raise HttpCameraError(f"cannot send the request to the camera: {exc}") from None
        reader = _Reader(sock)
        try:
            status = reader.line(MAX_HEADER_BYTES).split(b" ", 2)
            if len(status) < 2 or not status[0].startswith(b"HTTP/1.") or not status[1].isdigit():
                raise HttpCameraError("the camera's reply is not HTTP/1.x.")
            code = int(status[1])
            headers = _headers(reader)
            if code == 401:
                scheme = headers.get("www-authenticate", "").split(" ", 1)[0] or "unknown"
                raise HttpCameraError(f"the camera refused the sign-in (401; it asks for {scheme}). "
                                      + ("Only Basic sign-in is supported." if scheme.lower() != "basic"
                                         else "Check user and password."))
            if code != 200:
                where = f" to {headers.get('location')[:200]}" if 300 <= code < 400 and headers.get("location") else ""
                raise HttpCameraError(f"the camera answered HTTP {code}{where}; redirects are not followed.")
        except HttpCameraError:
            sock.close()
            raise
        return {"sock": sock, "reader": reader, "headers": headers}

    def _snapshot(self) -> bytes:
        reply = self._request()
        try:
            headers, reader = reply["headers"], reply["reader"]
            if headers.get("content-type", "").lower().startswith("multipart/"):
                raise HttpCameraError("the snapshot URL turned into a stream; reopen the connector.")
            if headers.get("transfer-encoding", "").lower() == "chunked":
                return _chunked(reader)
            length = _length(headers)
            return reader.exact(length) if length is not None else reader.rest(MAX_IMAGE_BYTES)
        finally:
            reply["sock"].close()

    def _next_part(self) -> bytes:
        reader = self._reader
        for _ in range(16):               # skip the preamble or the CRLF before a boundary
            line = reader.line(MAX_HEADER_BYTES)
            if line.startswith(b"--") and line.lstrip(b"-").startswith(self._token):
                break
        else:
            raise HttpCameraError("the stream has data where a part boundary should be.")
        if line.rstrip().endswith(self._token + b"--"):
            raise HttpCameraError("the camera ended the stream.")
        headers = _headers(reader)
        length = _length(headers)
        if length is not None:
            return reader.exact(length)
        data = reader.until(b"\r\n" + self._boundary, MAX_IMAGE_BYTES)
        reader.unread(self._boundary)     # the next part starts at this boundary
        return data

    # -- FrameSource --------------------------------------------------------
    def open(self) -> None:
        reply = self._request()
        content_type = reply["headers"].get("content-type", "")
        if content_type.lower().startswith("multipart/x-mixed-replace"):
            boundary = None
            for param in content_type.split(";")[1:]:
                key, _, value = param.strip().partition("=")
                if key.lower() == "boundary":
                    boundary = value.strip().strip('"')
            if not boundary or len(boundary) > 200:
                reply["sock"].close()
                raise HttpCameraError("the camera's stream has no usable boundary.")
            # Cameras differ on whether the declared boundary already carries the
            # leading "--"; the delimiter in the body is "--" + boundary either way
            # in the standard, and the declared value itself in some firmware.
            self._token = boundary.lstrip("-").encode("latin-1")
            self._boundary = boundary.encode("latin-1") if boundary.startswith("--") \
                else b"--" + boundary.encode("latin-1")
            self._sock, self._reader = reply["sock"], reply["reader"]
        else:
            try:
                headers, reader = reply["headers"], reply["reader"]
                if headers.get("transfer-encoding", "").lower() == "chunked":
                    self._first = _chunked(reader)
                else:
                    length = _length(headers)
                    self._first = reader.exact(length) if length is not None else reader.rest(MAX_IMAGE_BYTES)
            finally:
                reply["sock"].close()
        self._open = True

    def close(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
        self._sock = self._reader = self._boundary = self._first = None
        self._open = False

    def describe(self) -> dict:
        return {"connector": "http-camera", "host": self._host[:200], "port": str(self._port),
                "path": self._path[:200], "mode": "stream" if self._boundary else "snapshot",
                "signed_in": "yes" if self._auth else "no"}

    def read_frame(self) -> dict:
        if not self._open:
            raise HttpCameraError("the camera connector is not open.")
        if self._boundary is not None:
            data = self._next_part()
        elif self._first is not None:
            data, self._first = self._first, None
        else:
            data = self._snapshot()
        arrived = time.time_ns() // 1000
        try:
            image = image_loader.decode_image(data, max_pixels=max(4096, 4 * self._max_side * self._max_side))
        except ValueError as exc:
            raise HttpCameraError(f"the camera sent a picture that cannot be read: {exc}") from None
        width, height, pixels = image_tools.shrink_area(image["width"], image["height"], image["pixels"],
                                                        self._max_side)
        return {"width": width, "height": height, "bit_depth": 8, "samples": pixels,
                "spectrum": self._spectrum, "timestamp_us": arrived}
