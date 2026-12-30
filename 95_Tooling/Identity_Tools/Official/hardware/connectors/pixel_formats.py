"""
File: hardware/connectors/pixel_formats.py

Purpose
-------
Turns the raw buffer a camera SDK hands a lab connector into the grayscale
samples the frame contract carries. A connector no longer has to convert
anything: it returns the buffer exactly as the device gave it, names its
``pixel_format`` (and ``stride`` when rows are padded), and this module does
the rest in Brisart code. Between them, the formats below cover what USB
webcams, machine-vision, scientific, infrared, document and network cameras
deliver.

Public interface:
- FORMATS -- every accepted ``pixel_format`` name.
- to_gray(item) -- ``(width, height, bit_depth, samples)`` for a frame dict
  that names a ``pixel_format``; samples are 8-bit, or 16-bit big-endian.

Communication / relationships
-----------------------------
Depends on: hardware/connectors/contracts.py (ConnectorError, via a late
import to avoid a cycle) and biometrics/codecs/image_loader.py (encoded
pictures). Standard library: none.
Imported by: hardware/connectors/contracts.py (check_frame).
Covered by tests: hardware/tests/test_pixel_formats.py.

Settings / parameters
---------------------
Formats (name -> output depth):
- gray8, gray16be, gray16le (10-, 12- and 14-bit sensors in 16-bit words
  are gray16le with the value in the low bits) -> 8 or 16.
- rgb24, bgr24, rgba32, bgra32, argb32, abgr32 -> 8 (BT.601 luma; alpha
  ignored, as a camera's alpha byte is padding).
- rgb48be, rgb48le -> 16.
- yuyv (also yuy2), uyvy, nv12, nv21, i420, yv12 -> 8: the Y plane,
  expanded from video range 16-235 unless ``yuv_range`` is ``"full"``.
- bayer_rggb8, bayer_bggr8, bayer_grbg8, bayer_gbrg8 and the same with
  16le -> 8 or 16: BT.601 luma of each 2x2 window, which always holds one
  red, two green and one blue site, so no colour interpolation is needed;
  each pixel averages the windows that contain it, keeping it centred.
- jpeg, mjpeg, png, bmp, tiff, netpbm, encoded -> 8: a complete picture in
  ``samples``, decoded by the Identity Tools image readers. ``width`` and
  ``height`` may be omitted; if given they must match the picture.
- ``stride``: bytes per row of a packed buffer (or of the Y plane for
  planar YUV); at least the row's own size, at most 4 x that plus 4096.

Edge cases
----------
- A buffer shorter than stride x height (plus chroma planes) is refused;
  trailing bytes past the last row are ignored, as SDKs often round
  allocations up.
- yuyv/uyvy and 4:2:0 formats need an even width (and even height for
  4:2:0), as those layouts cannot describe odd sizes.
- Bayer images need at least 2 x 2 pixels.

Known limitations
-----------------
- Packed 10/12-bit layouts (MIPI RAW10/RAW12) are not unpacked; ask the SDK
  for 16-bit words.
- Colour is reduced to grayscale, as every matcher works on gray images;
  sample_rgb(frame, step) reads the colour back from the camera's own
  samples for the Live View preview and the face finder (8-bit RGB/BGR(A)
  and YUV 4:2:2 / NV12 / NV21; None for anything else).

Examples
--------
::

    return {"width": 640, "height": 480, "pixel_format": "yuyv",
            "samples": raw_bytes, "spectrum": "visible",
            "timestamp_us": t}
"""

_LUMA = (299, 587, 114)

PACKED = {   # name -> (bytes per pixel, sample size, channel order r,g,b offsets or None for gray, big-endian)
    "gray8": (1, 1, None, False),
    "gray16be": (2, 2, None, True),
    "gray16le": (2, 2, None, False),
    "rgb24": (3, 1, (0, 1, 2), False),
    "bgr24": (3, 1, (2, 1, 0), False),
    "rgba32": (4, 1, (0, 1, 2), False),
    "bgra32": (4, 1, (2, 1, 0), False),
    "argb32": (4, 1, (1, 2, 3), False),
    "abgr32": (4, 1, (3, 2, 1), False),
    "rgb48be": (6, 2, (0, 1, 2), True),
    "rgb48le": (6, 2, (0, 1, 2), False),
}
YUV = ("yuyv", "yuy2", "uyvy", "nv12", "nv21", "i420", "yv12")
BAYER = {f"bayer_{p}{d}": (p, d) for p in ("rggb", "bggr", "grbg", "gbrg") for d in ("8", "16le")}
ENCODED = ("jpeg", "mjpeg", "png", "bmp", "tiff", "netpbm", "encoded")
FORMATS = tuple(PACKED) + YUV + tuple(BAYER) + ENCODED


def _error(message):
    from hardware.connectors.contracts import ConnectorError
    return ConnectorError(message)


def _size(item, name, high):
    value = item.get(name)
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= high:
        raise _error(f"{name} must be a whole number from 1 to {high}.")
    return value


def _stride(item, row_bytes):
    stride = item.get("stride")
    if stride is None:
        return row_bytes
    if isinstance(stride, bool) or not isinstance(stride, int) or not row_bytes <= stride <= 4 * row_bytes + 4096:
        raise _error(f"stride must be a whole number from {row_bytes} (the row's size) to {4 * row_bytes + 4096}.")
    return stride


def _need(buf, size, name):
    if len(buf) < size:
        raise _error(f"samples hold {len(buf)} bytes; {name} needs at least {size}.")


def _pack16(values) -> bytes:
    out = bytearray(2 * len(values))
    out[0::2] = bytes(v >> 8 for v in values)
    out[1::2] = bytes(v & 0xFF for v in values)
    return bytes(out)


def _packed(buf, width, height, fmt, item):
    step, size, order, big = PACKED[fmt]
    stride = _stride(item, width * step)
    _need(buf, stride * (height - 1) + width * step, fmt)
    rows = [buf[y * stride:y * stride + width * step] for y in range(height)]
    if order is None and size == 1:
        return 8, b"".join(rows)
    if size == 1:
        r, g, b = order
        out = bytearray(width * height)
        for y, row in enumerate(rows):
            reds, greens, blues = row[r::step], row[g::step], row[b::step]
            out[y * width:(y + 1) * width] = bytes(
                (rr * 299 + gg * 587 + bb * 114 + 500) // 1000 for rr, gg, bb in zip(reds, greens, blues))
        return 8, bytes(out)
    values = []
    for row in rows:
        words = [(row[i] << 8) | row[i + 1] if big else row[i] | (row[i + 1] << 8) for i in range(0, len(row), 2)]
        if order is None:
            values += words
        else:
            r, g, b = order
            values += [(words[i + r] * 299 + words[i + g] * 587 + words[i + b] * 114 + 500) // 1000
                       for i in range(0, len(words), 3)]
    return 16, _pack16(values)


def _yuv(buf, width, height, fmt, item):
    full = item.get("yuv_range", "limited")
    if full not in ("limited", "full"):
        raise _error('yuv_range must be "limited" or "full".')
    if width % 2 or (fmt not in ("yuyv", "yuy2", "uyvy") and height % 2):
        raise _error(f"{fmt} needs an even width{'' if fmt in ('yuyv', 'yuy2', 'uyvy') else ' and height'}.")
    if fmt in ("yuyv", "yuy2", "uyvy"):
        stride = _stride(item, 2 * width)
        _need(buf, stride * (height - 1) + 2 * width, fmt)
        first = 1 if fmt == "uyvy" else 0
        luma = b"".join(buf[y * stride + first:y * stride + 2 * width:2] for y in range(height))
    else:
        stride = _stride(item, width)
        _need(buf, stride * (height - 1) + width + (width * height) // 2, fmt)    # Y plane, then 4:2:0 chroma
        luma = b"".join(buf[y * stride:y * stride + width] for y in range(height))
    if full == "full":
        return 8, bytes(luma)
    table = bytes(0 if v <= 16 else 255 if v >= 235 else ((v - 16) * 255 + 109) // 219 for v in range(256))
    return 8, bytes(luma).translate(table)


COLOUR_FORMATS = ("rgb24", "bgr24", "rgba32", "bgra32", "argb32", "abgr32", "yuyv", "yuy2", "uyvy", "nv12", "nv21")


def sample_rgb(frame: dict, step: int):
    """Every step-th pixel of every step-th row of a colour frame as
    (width, height, RGB bytes), read from the camera's own samples
    (``raw_samples`` on a checked frame, else ``samples``); None for frames
    that carry no colour (gray, 16-bit, Bayer, compressed)."""
    fmt = frame.get("pixel_format")
    if fmt not in COLOUR_FORMATS:
        return None
    buf = frame.get("raw_samples", frame.get("samples", b""))
    width, height = frame.get("width", 0), frame.get("height", 0)
    step = max(1, int(step))
    if not width or not height:
        return None
    xs = range(0, width, step)
    out = bytearray()
    try:
        if fmt in PACKED:
            size, _, (r, g, b), _ = PACKED[fmt]
            stride = frame.get("stride") or width * size
            if len(buf) < stride * (height - 1) + width * size:
                return None
            for y in range(0, height, step):
                row = buf[y * stride:y * stride + width * size]
                line = bytearray(len(xs) * 3)
                line[0::3], line[1::3], line[2::3] = (row[r::size * step], row[g::size * step],
                                                      row[b::size * step])
                out += line
            return len(xs), len(range(0, height, step)), bytes(out)
        packed = fmt in ("yuyv", "yuy2", "uyvy")
        stride = frame.get("stride") or (2 * width if packed else width)
        need = stride * height if packed else stride * height + (width * height) // 2
        if len(buf) < need:
            return None
        full = frame.get("yuv_range") == "full"
        for y in range(0, height, step):
            for x in xs:
                if packed:
                    base = y * stride + (x & ~1) * 2
                    y_at, u_at, v_at = (base + 1 + (x & 1) * 2, base, base + 2) if fmt == "uyvy" else \
                        (base + (x & 1) * 2, base + 1, base + 3)
                    luma, cb, cr = buf[y_at], buf[u_at], buf[v_at]
                else:
                    luma = buf[y * stride + x]
                    chroma = stride * height + (y // 2) * width + (x & ~1)
                    cb, cr = buf[chroma], buf[chroma + 1]
                    if fmt == "nv21":
                        cb, cr = cr, cb
                c = luma if full else (luma - 16) * 298 // 256
                d, e = cb - 128, cr - 128
                out += bytes((max(0, min(255, c + (359 * e >> 8))),
                              max(0, min(255, c - ((88 * d + 183 * e) >> 8))),
                              max(0, min(255, c + (454 * d >> 8)))))
        return len(xs), len(range(0, height, step)), bytes(out)
    except (IndexError, TypeError, ValueError):
        return None


def _bayer(buf, width, height, fmt, item):
    pattern, depth = BAYER[fmt]
    if width < 2 or height < 2:
        raise _error("a Bayer frame needs at least 2 x 2 pixels.")
    size = 1 if depth == "8" else 2
    stride = _stride(item, width * size)
    _need(buf, stride * (height - 1) + width * size, fmt)
    if size == 1:
        rows = [buf[y * stride:y * stride + width] for y in range(height)]
    else:
        rows = [[buf[y * stride + 2 * x] | (buf[y * stride + 2 * x + 1] << 8) for x in range(width)]
                for y in range(height)]
    red_site = pattern.index("r")
    blue_site = pattern.index("b")
    # Luma of every 2x2 window (one red, two green, one blue site each), in
    # thousandths; window (y, x) covers rows y..y+1 and columns x..x+1.
    windows = []
    for y in range(height - 1):
        top, bottom = rows[y], rows[y + 1]
        line = []
        for x in range(width - 1):
            window = (top[x], top[x + 1], bottom[x], bottom[x + 1])
            phase = (y % 2) * 2 + (x % 2)
            # window position k holds site ((y+k//2)%2)*2 + (x+k%2)%2, which is phase ^ k
            red = window[phase ^ red_site]
            blue = window[phase ^ blue_site]
            line.append(red * 598 + (sum(window) - red - blue) * 587 + blue * 228)
        windows.append(line)
    # Each pixel averages the windows that contain it, so the estimate is
    # centred on the pixel rather than half a pixel off.
    out = []
    for y in range(height):
        ys = [w for w in (y - 1, y) if 0 <= w < height - 1]
        for x in range(width):
            xs = [w for w in (x - 1, x) if 0 <= w < width - 1]
            total = sum(windows[a][b] for a in ys for b in xs)
            count = 2000 * len(ys) * len(xs)
            out.append((total + count // 2) // count)
    if size == 1:
        return 8, bytes(out)
    return 16, _pack16([min(65535, v) for v in out])


def _encoded(buf, item):
    from biometrics.codecs import image_loader
    try:
        image = image_loader.decode_image(bytes(buf))
    except ValueError as exc:
        raise _error(f"the encoded picture could not be read: {exc}") from None
    for name in ("width", "height"):
        if item.get(name) is not None and item.get(name) != image[name]:
            raise _error(f"{name} {item.get(name)} does not match the picture ({image[name]}).")
    return image["width"], image["height"], 8, image["pixels"]


def to_gray(item: dict, max_side: int = 8192) -> tuple:
    """(width, height, bit_depth, samples) for a frame that names its pixel_format."""
    fmt = item.get("pixel_format")
    if fmt not in FORMATS:
        raise _error(f"pixel_format must be one of: {', '.join(FORMATS)}.")
    buf = item.get("samples")
    if not isinstance(buf, (bytes, bytearray, memoryview)) or len(buf) == 0:
        raise _error("samples must be non-empty bytes.")
    buf = bytes(buf)
    if len(buf) > 4 * max_side * max_side * 2 + (1 << 20):
        raise _error("samples are larger than any frame this boundary accepts.")
    if fmt in ENCODED:
        return _encoded(buf, item)
    width = _size(item, "width", max_side)
    height = _size(item, "height", max_side)
    if fmt in PACKED:
        depth, samples = _packed(buf, width, height, fmt, item)
    elif fmt in BAYER:
        depth, samples = _bayer(buf, width, height, fmt, item)
    else:
        depth, samples = _yuv(buf, width, height, fmt, item)
    return width, height, depth, samples
