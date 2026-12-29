"""
File: biometrics/codecs/png.py

Purpose
-------
PNG reader for every non-interlaced PNG (grayscale, palette, RGB, with or
without alpha, 1 to 16 bits), returning 8-bit grayscale, and an 8-bit
grayscale PNG writer. Phone screenshots, exported camera frames and
scanner output can be enrolled without converting them first.

Public interface:
- class PngFormatError(ValueError) -- Raised when data does not parse as a
  supported grayscale PNG file.
- decode(data) -- Decode PNG bytes into ``{"width", "height", "pixels",
  "source_format"}`` with 8-bit grayscale pixels (colour via BT.601 luma).
- encode(width, height, pixels) -- Encode flat grayscale pixel data as an 8-bit
  grayscale PNG file.
- read_png(path) -- Read and decode a grayscale PNG file from disk.
- write_png(path, width, height, pixels) -- Encode and write flat grayscale
  pixel data as a PNG file.

Design notes:

The writer stays 8-bit grayscale; the reader accepts what cameras and
editors produce, so photos do not need converting before enrolment.

Compression is ``zlib`` and checksums are ``binascii.crc32`` /
``zlib.adler32``, both from the Python standard library.

Communication / relationships
-----------------------------
Standard library: struct, zlib.
Imported by:
- biometrics/codecs/image_loader.py
Covered by tests: biometrics/tests/test_codec_and_dsp_support.py,
biometrics/tests/test_photo_formats.py.

Settings / parameters
---------------------
- PNG_SIGNATURE = 8-byte constant
- COLOR_TYPE_GRAYSCALE = 0
- BIT_DEPTH = 8
- FILTER_NONE = 0
- MAX_DIMENSION = 8192

Edge cases
----------
- _read_chunks() raises PngFormatError: "truncated chunk header."
- _read_chunks() raises PngFormatError: "truncated chunk payload or CRC."
- _read_chunks() raises PngFormatError: "CRC mismatch in {...} chunk."
- _unfilter() raises PngFormatError: "scanline data is truncated."
- _unfilter() raises PngFormatError: "scanline is shorter than the image
  width."
- _unfilter() raises PngFormatError: "unsupported scanline filter type {...}."
- decode() raises PngFormatError: "PNG data must be bytes."
- decode() raises PngFormatError: "not a PNG file (bad signature)."
- decode() raises PngFormatError: "IHDR chunk has an invalid length."
- decode() raises PngFormatError for an invalid depth/colour-type pair, an
  interlaced file, a missing PLTE in a palette image, or a pixel past the
  palette's end.
- decode() raises PngFormatError: "unsupported PNG encoding options."
- Adam7-interlaced files are read (since 1.22.0); each pass is unfiltered
  on its own and its pixels are placed on the full grid.
- Transparent pixels (alpha channel or tRNS) are composited over white.
- decode() raises PngFormatError: "width and height must be positive."
- decode() raises PngFormatError: "width or height exceeds the supported
  maximum."
- decode() raises PngFormatError: "missing IHDR chunk."
- decode() raises PngFormatError: "missing IDAT chunk."
- decode() raises PngFormatError: "IDAT stream decompresses to more data than
  its IHDR dimensions allow (possible decompression bomb)."
- decode() raises PngFormatError: "IDAT stream failed to decompress."
- decode() raises PngFormatError: "decompressed scanline data is {...} bytes,
  expected {...} for a {...}x{...} image."
- encode() raises PngFormatError: "width and height must be positive."
- encode() raises PngFormatError: "width or height exceeds the supported
  maximum."
- encode() raises PngFormatError: "pixels must be bytes."
- encode() raises PngFormatError: "expected {...} pixel bytes, got {...}."
- decode(): translates zlib.error into PngFormatError; other exceptions may still propagate.

Known limitations
-----------------
- Interlaced (Adam7) PNGs are refused. Alpha and tRNS are ignored, so a
  transparent area reads as its underlying colour. Gamma and colour-profile
  chunks are ignored.
- That is consistent with the project's zero-third-party-dependency rule:
  nothing here is installed from PyPI, only what ships with the interpreter
  itself.

Examples
--------
Call shapes only, not a runnable script: data, width, height, pixels, path
stand for values the caller supplies.

::

    from biometrics.codecs.png import decode, encode, read_png
    decode(data)
    encode(width, height, pixels)
    read_png(path)
"""

import struct
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
COLOR_TYPE_GRAYSCALE = 0
BIT_DEPTH = 8
FILTER_NONE = 0
MAX_DIMENSION = 8192


class PngFormatError(ValueError):
    """Raised when data does not parse as a supported grayscale PNG file."""


def _chunk(chunk_type: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + chunk_type
        + payload
        + struct.pack(">I", zlib.crc32(chunk_type + payload) & 0xFFFFFFFF)
    )


def _read_chunks(data: bytes):
    offset = len(PNG_SIGNATURE)
    length = len(data)
    while offset < length:
        if offset + 8 > length:
            raise PngFormatError("truncated chunk header.")
        chunk_length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        payload_start = offset + 8
        payload_end = payload_start + chunk_length
        crc_end = payload_end + 4
        if crc_end > length:
            raise PngFormatError("truncated chunk payload or CRC.")
        payload = data[payload_start:payload_end]
        stored_crc = struct.unpack(">I", data[payload_end:crc_end])[0]
        calculated_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        if stored_crc != calculated_crc:
            raise PngFormatError(f"CRC mismatch in {chunk_type!r} chunk.")
        yield chunk_type, payload
        offset = crc_end
        if chunk_type == b"IEND":
            return


def _unfilter(raw: bytes, width: int, height: int, bpp: int = 1, stride: int = None) -> bytes:
    """Undo PNG scanline filters. ``bpp`` is bytes per complete pixel (at least 1)."""
    stride = width if stride is None else stride
    out_rows = []
    previous = bytes(stride)
    position = 0
    for _ in range(height):
        if position >= len(raw):
            raise PngFormatError("scanline data is truncated.")
        filter_type = raw[position]
        position += 1
        row = bytearray(raw[position:position + stride])
        if len(row) != stride:
            raise PngFormatError("scanline is shorter than the image width.")
        position += stride
        if filter_type == 0:
            pass
        elif filter_type == 1:  # Sub
            for index in range(bpp, stride):
                row[index] = (row[index] + row[index - bpp]) & 0xFF
        elif filter_type == 2:  # Up
            for index in range(stride):
                row[index] = (row[index] + previous[index]) & 0xFF
        elif filter_type == 3:  # Average
            for index in range(stride):
                left = row[index - bpp] if index >= bpp else 0
                row[index] = (row[index] + ((left + previous[index]) // 2)) & 0xFF
        elif filter_type == 4:  # Paeth
            for index in range(stride):
                left = row[index - bpp] if index >= bpp else 0
                up = previous[index]
                up_left = previous[index - bpp] if index >= bpp else 0
                predictor = left + up - up_left
                distance_left = abs(predictor - left)
                distance_up = abs(predictor - up)
                distance_up_left = abs(predictor - up_left)
                if distance_left <= distance_up and distance_left <= distance_up_left:
                    nearest = left
                elif distance_up <= distance_up_left:
                    nearest = up
                else:
                    nearest = up_left
                row[index] = (row[index] + nearest) & 0xFF
        else:
            raise PngFormatError(f"unsupported scanline filter type {filter_type}.")
        out_rows.append(bytes(row))
        previous = row
    return b"".join(out_rows)


def _filter_none(pixels: bytes, width: int, height: int) -> bytes:
    rows = []
    for row_index in range(height):
        start = row_index * width
        rows.append(bytes([FILTER_NONE]) + pixels[start:start + width])
    return b"".join(rows)


CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}   # colour type -> samples per pixel
ALLOWED_DEPTHS = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}


ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))
BACKGROUND = 255   # transparent pixels are shown over white, as image viewers show them


def _samples(row: bytes, width: int, depth: int, channels: int) -> list:
    """One unfiltered scanline -> a flat list of samples, each scaled to 0-255.

    16-bit samples are rounded to the nearest 8-bit value, not truncated.
    """
    if depth == 8:
        return list(row[:width * channels])
    if depth == 16:
        return [(((row[i] << 8) | row[i + 1]) * 255 + 32767) // 65535 for i in range(0, 2 * width * channels, 2)]
    per_byte = 8 // depth
    mask = (1 << depth) - 1
    out = []
    for i in range(width * channels):
        out.append((row[i // per_byte] >> (8 - depth * (i % per_byte + 1))) & mask)
    return out


def _raw_samples(row: bytes, width: int, depth: int, channels: int) -> list:
    """Samples at their own depth, for comparing against a tRNS key."""
    if depth == 16:
        return [(row[i] << 8) | row[i + 1] for i in range(0, 2 * width * channels, 2)]
    if depth == 8:
        return list(row[:width * channels])
    return _samples(row, width, depth, channels)


def _over(value: int, alpha: int) -> int:
    return (value * alpha + BACKGROUND * (255 - alpha) + 127) // 255


def _gray_rows(unfiltered, width, height, stride, bit_depth, color_type, palette, alphas, key) -> bytes:
    channels = CHANNELS[color_type]
    if color_type == 0 and bit_depth == 8 and key is None:
        return bytes(unfiltered)
    out = bytearray(width * height)
    scale = 255 // ((1 << bit_depth) - 1) if bit_depth < 8 else 1
    for y in range(height):
        row = unfiltered[y * stride:(y + 1) * stride]
        samples = _samples(row, width, bit_depth, channels)
        raw = _raw_samples(row, width, bit_depth, channels) if key is not None else None
        base = y * width
        if color_type == 3:
            for x in range(width):
                index = samples[x]
                if index >= len(palette):
                    raise PngFormatError("a pixel refers past the end of the palette.")
                alpha = alphas[index] if index < len(alphas) else 255
                out[base + x] = palette[index] if alpha == 255 else _over(palette[index], alpha)
        elif color_type == 0:
            for x in range(width):
                value = samples[x] * scale
                out[base + x] = BACKGROUND if key is not None and raw[x] == key[0] else value
        elif color_type == 4:
            for x in range(width):
                out[base + x] = _over(samples[2 * x], samples[2 * x + 1])
        else:
            for x in range(width):
                i = x * channels
                value = (samples[i] * 299 + samples[i + 1] * 587 + samples[i + 2] * 114 + 500) // 1000
                if channels == 4:
                    value = _over(value, samples[i + 3])
                elif key is not None and tuple(raw[i:i + 3]) == key:
                    value = BACKGROUND
                out[base + x] = value
    return bytes(out)


def decode(data: bytes) -> dict:
    """Decode any PNG, interlaced or not, into ``{"width", "height", "pixels"}``.

    Grayscale, grayscale+alpha, RGB, RGBA and palette images at every bit
    depth the PNG standard allows are read; colour is converted to 8-bit
    grayscale with the ITU-R BT.601 luma weights. Transparency (an alpha
    channel or a tRNS chunk) is shown over white. Output for opaque 8-bit
    grayscale files is byte-for-byte what earlier releases returned.
    ``source_format`` names what the file held.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise PngFormatError("PNG data must be bytes.")
    data = bytes(data)
    if not data.startswith(PNG_SIGNATURE):
        raise PngFormatError("not a PNG file (bad signature).")

    width = height = None
    idat_parts = []
    palette = None
    trns = None
    saw_ihdr = False
    for chunk_type, payload in _read_chunks(data):
        if chunk_type == b"IHDR":
            if len(payload) != 13:
                raise PngFormatError("IHDR chunk has an invalid length.")
            (width, height, bit_depth, color_type, compression,
             filter_method, interlace) = struct.unpack(">IIBBBBB", payload)
            if color_type not in CHANNELS or bit_depth not in ALLOWED_DEPTHS[color_type]:
                raise PngFormatError(
                    f"bit depth {bit_depth} with colour type {color_type} is not a valid PNG combination.")
            if compression != 0 or filter_method != 0 or interlace not in (0, 1):
                raise PngFormatError("unsupported PNG encoding options.")
            if width <= 0 or height <= 0:
                raise PngFormatError("width and height must be positive.")
            if width > MAX_DIMENSION or height > MAX_DIMENSION:
                raise PngFormatError("width or height exceeds the supported maximum.")
            saw_ihdr = True
        elif chunk_type == b"PLTE":
            if len(payload) % 3 or not 3 <= len(payload) <= 768:
                raise PngFormatError("PLTE chunk has an invalid length.")
            palette = [(payload[i] * 299 + payload[i + 1] * 587 + payload[i + 2] * 114 + 500) // 1000
                       for i in range(0, len(payload), 3)]
        elif chunk_type == b"tRNS":
            trns = payload
        elif chunk_type == b"IDAT":
            idat_parts.append(payload)
        elif chunk_type == b"IEND":
            break

    if not saw_ihdr:
        raise PngFormatError("missing IHDR chunk.")
    if not idat_parts:
        raise PngFormatError("missing IDAT chunk.")
    if color_type == 3 and palette is None:
        raise PngFormatError("palette image has no PLTE chunk.")

    alphas, key = (), None
    if trns is not None:
        if color_type == 3:
            alphas = tuple(trns[:256])
        elif color_type == 0 and len(trns) == 2:
            key = (struct.unpack(">H", trns)[0],)
        elif color_type == 2 and len(trns) == 6:
            key = struct.unpack(">HHH", trns)
        if key is not None and bit_depth == 8 and max(key) > 255:
            key = None      # a key no 8-bit sample can equal

    channels = CHANNELS[color_type]
    bits_per_pixel = channels * bit_depth
    bpp = max(1, bits_per_pixel // 8)
    if interlace:
        passes = []
        for x0, y0, dx, dy in ADAM7:
            pw, ph = (width - x0 + dx - 1) // dx, (height - y0 + dy - 1) // dy
            if pw > 0 and ph > 0:
                passes.append((x0, y0, dx, dy, pw, ph, (pw * bits_per_pixel + 7) // 8))
    else:
        passes = [(0, 0, 1, 1, width, height, (width * bits_per_pixel + 7) // 8)]

    # Fix 1 (2026-09-09): decompression is capped at exactly the size the
    # validated IHDR implies, so a decompression bomb is refused before the
    # oversized buffer exists. 1.18.0 keeps the cap; it now allows for the
    # bytes per row of colour and 16-bit images, and 1.22.0 for the seven
    # Adam7 passes.
    compressed = b"".join(idat_parts)
    max_raw = sum(ph * (stride + 1) for *_, ph, stride in passes)
    decompressor = zlib.decompressobj()
    try:
        raw = decompressor.decompress(compressed, max_raw)
        if decompressor.unconsumed_tail:
            raise PngFormatError(
                "IDAT stream decompresses to more data than its IHDR "
                "dimensions allow (possible decompression bomb).")
        raw += decompressor.flush()
    except zlib.error as exc:
        raise PngFormatError("IDAT stream failed to decompress.") from exc
    if len(raw) != max_raw:
        raise PngFormatError(
            f"decompressed scanline data is {len(raw)} bytes, "
            f"expected {max_raw} for a {width}x{height} image.")

    kind = {0: "gray", 2: "rgb", 3: "palette", 4: "gray_alpha", 6: "rgba"}[color_type]
    source = f"{kind}{bit_depth}" + ("_interlaced" if interlace else "")
    if not interlace:
        stride = passes[0][6]
        gray = _gray_rows(_unfilter(raw, width, height, bpp, stride), width, height, stride,
                          bit_depth, color_type, palette, alphas, key)
        return {"width": width, "height": height, "pixels": gray, "source_format": source}
    out = bytearray(width * height)
    position = 0
    for x0, y0, dx, dy, pw, ph, stride in passes:
        size = ph * (stride + 1)
        gray = _gray_rows(_unfilter(raw[position:position + size], pw, ph, bpp, stride), pw, ph, stride,
                          bit_depth, color_type, palette, alphas, key)
        position += size
        for j in range(ph):
            out[(y0 + j * dy) * width + x0:(y0 + j * dy + 1) * width:dx] = gray[j * pw:(j + 1) * pw]
    return {"width": width, "height": height, "pixels": bytes(out), "source_format": source}


def encode(width: int, height: int, pixels: bytes) -> bytes:
    """Encode flat grayscale pixel data as an 8-bit grayscale PNG file."""
    if width <= 0 or height <= 0:
        raise PngFormatError("width and height must be positive.")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise PngFormatError("width or height exceeds the supported maximum.")
    if not isinstance(pixels, (bytes, bytearray)):
        raise PngFormatError("pixels must be bytes.")
    expected_bytes = width * height
    if len(pixels) != expected_bytes:
        raise PngFormatError(
            f"expected {expected_bytes} pixel bytes, got {len(pixels)}."
        )
    ihdr = struct.pack(
        ">IIBBBBB", width, height, BIT_DEPTH, COLOR_TYPE_GRAYSCALE, 0, 0, 0
    )
    filtered = _filter_none(bytes(pixels), width, height)
    idat = zlib.compress(filtered, level=9)
    return (
        PNG_SIGNATURE
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", idat)
        + _chunk(b"IEND", b"")
    )


def read_png(path) -> dict:
    """Read and decode a grayscale PNG file from disk."""
    with open(path, "rb") as handle:
        return decode(handle.read())


def write_png(path, width: int, height: int, pixels: bytes) -> None:
    """Encode and write flat grayscale pixel data as a PNG file."""
    encoded = encode(width, height, pixels)
    with open(path, "wb") as handle:
        handle.write(encoded)
