"""
File: biometrics/codecs/tiff.py

Purpose
-------
Reads TIFF images -- the format most flatbed, slide, fingerprint and
document scanners and many microscope and scientific cameras save -- to 8-bit
grayscale, so their files can be enrolled without converting them first.

Public interface:
- class TiffFormatError(ValueError) -- The file is not a TIFF this reader handles.
- decode(data) -- TIFF bytes -> ``{"width", "height", "pixels",
  "source_format"}``; the first image in the file is read.

Supported:
- Little- and big-endian files; strips (not tiles); chunky pixels.
- Bilevel (1-bit), grayscale (8- and 16-bit, black-is-zero or
  white-is-zero), palette (8-bit) and RGB/RGBA (8- and 16-bit).
- No compression, PackBits, LZW and Deflate; horizontal-differencing
  predictor for 8- and 16-bit samples.
Colour becomes grayscale with the BT.601 weights, as in the PNG and BMP
readers; 16-bit samples are scaled to 0-255 with rounding, as in the PGM reader.

Communication / relationships
-----------------------------
Depends on: nothing in the project. Standard library: struct, zlib.
Imported by: biometrics/codecs/image_loader.py.
Covered by tests: biometrics/tests/test_reader_accuracy_121.py.

Settings / parameters
---------------------
- MAX_PIXELS = 64,000,000 -- Largest image accepted.
- MAX_STRIP_BYTES = 256 MiB -- Largest decompressed image data.

Edge cases
----------
- Tiled, planar (separate-plane), JPEG-compressed, CCITT fax, floating-point
  and CMYK images are refused with the reason named.
- Strip offsets and counts must lie inside the file; decompressed strips
  shorter than their rows are refused rather than padded.
- The Orientation tag is ignored: scanners write top-left, which is assumed.

Known limitations
-----------------
- Only the first image of a multi-page file is read.
- JPEG-in-TIFF and CCITT G3/G4 (some fax-style document scanners) are not read.

Examples
--------
::

    from biometrics.codecs import tiff
    image = tiff.decode(open("scan.tif", "rb").read())
"""

import struct
import zlib

MAX_PIXELS = 64_000_000
MAX_STRIP_BYTES = 256 * 1024 * 1024
_TYPE_SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8, 16: 8}


class TiffFormatError(ValueError):
    """Raised when bytes are not a TIFF this reader handles."""


def _luma(r: int, g: int, b: int) -> int:
    return (r * 299 + g * 587 + b * 114 + 500) // 1000


def _tags(data: bytes) -> tuple:
    if data[:4] == b"II*\0":
        order = "<"
    elif data[:4] == b"MM\0*":
        order = ">"
    else:
        raise TiffFormatError("not a TIFF file (BigTIFF is not read).")
    if len(data) < 8:
        raise TiffFormatError("the TIFF header is cut short.")
    ifd = struct.unpack(order + "I", data[4:8])[0]
    if ifd + 2 > len(data):
        raise TiffFormatError("the first image directory lies outside the file.")
    count = struct.unpack(order + "H", data[ifd:ifd + 2])[0]
    if count > 4096 or ifd + 2 + 12 * count > len(data):
        raise TiffFormatError("the image directory is damaged.")
    tags = {}
    for k in range(count):
        entry = data[ifd + 2 + 12 * k:ifd + 14 + 12 * k]
        tag, kind, n = struct.unpack(order + "HHI", entry[:8])
        size = _TYPE_SIZES.get(kind)
        if size is None or kind not in (1, 3, 4, 16) or n > 1 << 24:
            continue                     # rationals, text and unknown types are not needed here
        total = size * n
        if total <= 4:
            raw = entry[8:8 + total]
        else:
            offset = struct.unpack(order + "I", entry[8:12])[0]
            if offset + total > len(data):
                raise TiffFormatError(f"tag {tag} points outside the file.")
            raw = data[offset:offset + total]
        code = {1: "B", 3: "H", 4: "I", 16: "Q"}[kind]
        tags[tag] = list(struct.unpack(order + code * n, raw))
    return order, tags


def _packbits(data: bytes, limit: int) -> bytes:
    out = bytearray()
    i, n = 0, len(data)
    while i < n and len(out) < limit:
        header = data[i]
        i += 1
        if header < 128:
            out += data[i:i + header + 1]
            i += header + 1
        elif header > 128:
            if i >= n:
                break
            out += data[i:i + 1] * (257 - header)
            i += 1
    return bytes(out[:limit])


def _lzw(data: bytes, limit: int) -> bytes:
    """TIFF LZW: MSB-first codes, 256 clear, 257 end, early code-width change."""
    out = bytearray()
    table = [bytes([i]) for i in range(256)] + [b"", b""]
    width, bitbuf, bits, previous = 9, 0, 0, None
    for byte in data:
        bitbuf = (bitbuf << 8) | byte
        bits += 8
        while bits >= width:
            bits -= width
            code = (bitbuf >> bits) & ((1 << width) - 1)
            bitbuf &= (1 << bits) - 1
            if code == 256:
                table = table[:258]
                width, previous = 9, None
                continue
            if code == 257:
                return bytes(out[:limit])
            if previous is None:
                if code >= 256:
                    raise TiffFormatError("damaged LZW data.")
                entry = table[code]
            elif code < len(table):
                entry = table[code]
                table.append(previous + entry[:1])
            elif code == len(table):
                entry = previous + previous[:1]
                table.append(entry)
            else:
                raise TiffFormatError("damaged LZW data.")
            out += entry
            if len(out) >= limit:
                return bytes(out[:limit])
            previous = entry
            if len(table) + 1 >= (1 << width) and width < 12:
                width += 1
            if len(table) >= 4096:
                raise TiffFormatError("damaged LZW data (table overflow without a clear code).")
    return bytes(out[:limit])


def decode(data: bytes) -> dict:
    """Decode the first image of a TIFF file to 8-bit grayscale."""
    if not isinstance(data, (bytes, bytearray)):
        raise TiffFormatError("image data must be bytes.")
    data = bytes(data)
    order, tags = _tags(data)

    def one(tag, default=None):
        value = tags.get(tag)
        return value[0] if value else default

    width, height = one(256), one(257)
    if not width or not height:
        raise TiffFormatError("the image has no width or height.")
    if width * height > MAX_PIXELS:
        raise TiffFormatError(f"the image is larger than {MAX_PIXELS} pixels.")
    if 322 in tags or 324 in tags:
        raise TiffFormatError("tiled TIFF is not read; save the scan with strips.")
    if one(284, 1) != 1:
        raise TiffFormatError("separate-plane TIFF is not read.")
    if one(339, 1) not in (1, 2):
        raise TiffFormatError("floating-point TIFF is not read.")
    compression = one(259, 1)
    if compression not in (1, 5, 8, 32946, 32773):
        name = {6: "old JPEG", 7: "JPEG", 2: "CCITT", 3: "CCITT G3", 4: "CCITT G4"}.get(compression, str(compression))
        raise TiffFormatError(f"{name} compression in TIFF is not read.")
    photometric = one(262, 1)
    spp = one(277, 1)
    bps = tags.get(258, [1] * spp)
    depth = bps[0]
    if any(b != depth for b in bps) or depth not in (1, 8, 16):
        raise TiffFormatError("only 1-, 8- and 16-bit samples are read.")
    if photometric in (0, 1):
        if spp not in (1, 2):
            raise TiffFormatError("a grayscale TIFF must have one sample per pixel (plus alpha).")
    elif photometric == 2:
        if spp not in (3, 4) or depth == 1:
            raise TiffFormatError("an RGB TIFF needs 3 or 4 samples of 8 or 16 bits.")
    elif photometric == 3:
        if spp != 1 or depth != 8 or 320 not in tags or len(tags[320]) != 768:
            raise TiffFormatError("a palette TIFF needs 8-bit indices and a 256-entry colour map.")
    else:
        raise TiffFormatError(f"photometric interpretation {photometric} (e.g. CMYK, YCbCr) is not read.")
    predictor = one(317, 1)
    if predictor not in (1, 2) or (predictor == 2 and depth == 1):
        raise TiffFormatError("only the horizontal-differencing predictor is read.")
    offsets, counts = tags.get(273), tags.get(279)
    if not offsets or not counts or len(offsets) != len(counts):
        raise TiffFormatError("the image has no usable strip offsets or byte counts.")
    rows_per_strip = min(one(278, height), height)
    row_bytes = (width * spp * depth + 7) // 8
    need = row_bytes * height
    if need > MAX_STRIP_BYTES:
        raise TiffFormatError("the image data is larger than 256 MiB.")
    raw = bytearray()
    for index, (offset, size) in enumerate(zip(offsets, counts)):
        if offset + size > len(data):
            raise TiffFormatError("a strip lies outside the file.")
        chunk = data[offset:offset + size]
        rows = min(rows_per_strip, height - index * rows_per_strip)
        if rows <= 0:
            break
        expect = rows * row_bytes
        if compression == 1:
            strip = chunk[:expect]
        elif compression == 32773:
            strip = _packbits(chunk, expect)
        elif compression == 5:
            strip = _lzw(chunk, expect)
        else:
            try:
                d = zlib.decompressobj()
                strip = d.decompress(chunk, expect)
            except zlib.error as exc:
                raise TiffFormatError(f"damaged Deflate data: {exc}") from None
        if len(strip) < expect:
            raise TiffFormatError("a strip holds fewer bytes than its rows need.")
        raw += strip
    if len(raw) < need:
        raise TiffFormatError("the strips hold fewer rows than the image height.")
    big = order == ">"
    pixels = bytearray(width * height)
    for y in range(height):
        row = raw[y * row_bytes:(y + 1) * row_bytes]
        if depth == 1:
            bits = [(row[x // 8] >> (7 - x % 8)) & 1 for x in range(width)]
            on, off = (0, 255) if photometric == 0 else (255, 0)
            pixels[y * width:(y + 1) * width] = bytes(on if b else off for b in bits)
            continue
        if depth == 8:
            samples = list(row)
            modulus = 256
        else:
            fmt = (">" if big else "<") + "H" * (width * spp)
            samples = list(struct.unpack(fmt, bytes(row)))
            modulus = 65536
        if predictor == 2:
            for i in range(spp, len(samples)):
                samples[i] = (samples[i] + samples[i - spp]) % modulus
        if depth == 16:
            samples = [(v * 255 + 32767) // 65535 for v in samples]
        base = y * width
        if photometric == 3:
            cmap = tags[320]
            pixels[base:base + width] = bytes(
                _luma(cmap[v] >> 8, cmap[256 + v] >> 8, cmap[512 + v] >> 8) for v in samples)
        elif photometric == 2:
            pixels[base:base + width] = bytes(
                _luma(samples[i], samples[i + 1], samples[i + 2]) for i in range(0, width * spp, spp))
        else:
            gray = samples[0::spp]
            pixels[base:base + width] = bytes(255 - v for v in gray) if photometric == 0 else bytes(gray)
    kind = {0: "gray", 1: "gray", 2: "rgb", 3: "palette"}[photometric]
    return {"width": width, "height": height, "pixels": bytes(pixels),
            "source_format": f"tiff_{kind}_{depth}"}
