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
  "source_format", "orientation"}``; the first image in the file is read.

Supported:
- Little- and big-endian files; strips or tiles; chunky or separate planes.
- Bilevel (1-bit), grayscale (8- and 16-bit, black-is-zero or
  white-is-zero), palette (8-bit), RGB/RGBA and CMYK (8- and 16-bit).
- The Orientation tag: the image is returned upright, as for JPEG.
- Alpha (associated or unassociated) is shown over white.
- No compression, PackBits, LZW and Deflate; horizontal-differencing
  predictor for 8- and 16-bit samples.
Colour becomes grayscale with the BT.601 weights, as in the PNG and BMP
readers; 16-bit samples are scaled to 0-255 with rounding, as in the PGM reader.

Communication / relationships
-----------------------------
Depends on: biometrics/codecs/image_tools.py (orient). Standard library: struct, zlib.
Imported by: biometrics/codecs/image_loader.py.
Covered by tests: biometrics/tests/test_reader_accuracy_121.py.

Settings / parameters
---------------------
- MAX_PIXELS = 64,000,000 -- Largest image accepted.
- MAX_STRIP_BYTES = 256 MiB -- Largest decompressed image data.

Edge cases
----------
- JPEG-compressed, CCITT fax, floating-point, YCbCr and CIELab images are
  refused with the reason named.
- Strip and tile offsets and counts must lie inside the file; decompressed
  blocks shorter than their rows are refused rather than padded.
- Tile sizes must be multiples of 16, as the TIFF specification requires;
  edge tiles are cropped to the image.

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

from biometrics.codecs import image_tools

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


def _decompress(chunk: bytes, compression: int, expect: int) -> bytes:
    if compression == 1:
        out = chunk[:expect]
    elif compression == 32773:
        out = _packbits(chunk, expect)
    elif compression == 5:
        out = _lzw(chunk, expect)
    else:
        try:
            out = zlib.decompressobj().decompress(chunk, expect)
        except zlib.error as exc:
            raise TiffFormatError(f"damaged Deflate data: {exc}") from None
    if len(out) < expect:
        raise TiffFormatError("a strip or tile holds fewer bytes than its rows need.")
    return bytes(out)


def _undo_predictor(block: bytes, block_width: int, rows: int, spp: int, depth: int, big: bool) -> bytes:
    """Undo horizontal differencing row by row inside one strip or tile."""
    if depth == 8:
        out = bytearray(block)
        row_bytes = block_width * spp
        for y in range(rows):
            base = y * row_bytes
            for i in range(base + spp, base + row_bytes):
                out[i] = (out[i] + out[i - spp]) & 0xFF
        return bytes(out)
    code = (">" if big else "<") + "H" * (block_width * spp)
    row_bytes = block_width * spp * 2
    out = bytearray()
    for y in range(rows):
        values = list(struct.unpack(code, block[y * row_bytes:(y + 1) * row_bytes]))
        for i in range(spp, len(values)):
            values[i] = (values[i] + values[i - spp]) & 0xFFFF
        out += struct.pack(code, *values)
    return bytes(out)


def _planes(data, tags, one, width, height, depth, spp, compression, predictor, big) -> list:
    """Decoded sample bytes as a list of full-image planes (one plane when chunky)."""
    planar = one(284, 1) == 2
    plane_count = spp if planar else 1
    per_pixel = 1 if planar else spp
    if (width * per_pixel * depth + 7) // 8 * height * plane_count > MAX_STRIP_BYTES:
        raise TiffFormatError("the image data is larger than 256 MiB.")
    tiled = 322 in tags or 323 in tags or 324 in tags or 325 in tags
    if tiled:
        block_w, block_h = one(322), one(323)
        offsets, counts = tags.get(324), tags.get(325)
        if not block_w or not block_h or block_w % 16 or block_h % 16 or block_w * block_h > MAX_PIXELS:
            raise TiffFormatError("tile width and length must be positive multiples of 16.")
    else:
        block_w, block_h = width, max(1, min(one(278, height), height))
        offsets, counts = tags.get(273), tags.get(279)
    across = (width + block_w - 1) // block_w
    down = (height + block_h - 1) // block_h
    per_plane = across * down
    if not offsets or not counts or len(offsets) != len(counts) or len(offsets) < per_plane * plane_count:
        raise TiffFormatError("the image has no usable strip or tile offsets and byte counts.")
    block_row = (block_w * per_pixel * depth + 7) // 8
    image_row = (width * per_pixel * depth + 7) // 8
    planes = []
    for p in range(plane_count):
        plane = bytearray(image_row * height)
        for index in range(per_plane):
            offset, size = offsets[p * per_plane + index], counts[p * per_plane + index]
            if offset + size > len(data):
                raise TiffFormatError("a strip or tile lies outside the file.")
            ty, tx = divmod(index, across)
            rows = block_h if tiled else min(block_h, height - ty * block_h)
            block = _decompress(data[offset:offset + size], compression, rows * block_row)
            if predictor == 2:
                block = _undo_predictor(block, block_w, rows, per_pixel, depth, big)
            x_byte = tx * block_row
            copy = min(block_row, image_row - x_byte)
            for r in range(min(rows, height - ty * block_h)):
                y = ty * block_h + r
                plane[y * image_row + x_byte:y * image_row + x_byte + copy] = block[r * block_row:r * block_row + copy]
        planes.append(bytes(plane))
    return planes


def _over(value: int, alpha: int, associated: bool) -> int:
    if associated:                       # colour is already multiplied by alpha
        return min(255, value + 255 - alpha)
    return (value * alpha + 255 * (255 - alpha) + 127) // 255


def decode(data: bytes) -> dict:
    """Decode the first image of a TIFF file to upright 8-bit grayscale."""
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
    if one(284, 1) not in (1, 2):
        raise TiffFormatError("unknown planar configuration.")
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
    if len(bps) < spp or any(b != depth for b in bps[:spp]) or depth not in (1, 8, 16):
        raise TiffFormatError("only 1-, 8- and 16-bit samples are read.")
    extra = tags.get(338, [])
    if photometric in (0, 1):
        colours = 1
        if spp not in (1, 2):
            raise TiffFormatError("a grayscale TIFF must have one sample per pixel (plus alpha).")
    elif photometric == 2:
        colours = 3
        if spp not in (3, 4) or depth == 1:
            raise TiffFormatError("an RGB TIFF needs 3 or 4 samples of 8 or 16 bits.")
    elif photometric == 3:
        colours = 1
        if spp != 1 or depth != 8 or 320 not in tags or len(tags[320]) != 768:
            raise TiffFormatError("a palette TIFF needs 8-bit indices and a 256-entry colour map.")
    elif photometric == 5:
        colours = 4
        if one(332, 1) != 1 or spp not in (4, 5) or depth == 1:
            raise TiffFormatError("a separated TIFF must be CMYK with 8- or 16-bit samples.")
    else:
        raise TiffFormatError(f"photometric interpretation {photometric} (e.g. YCbCr, CIELab) is not read.")
    alpha_kind = extra[0] if spp > colours and extra else 0       # 1 associated, 2 unassociated
    predictor = one(317, 1)
    if predictor not in (1, 2) or (predictor == 2 and depth == 1):
        raise TiffFormatError("only the horizontal-differencing predictor is read.")
    big = order == ">"
    planes = _planes(data, tags, one, width, height, depth, spp, compression, predictor, big)

    pixels = bytearray(width * height)
    if depth == 1:
        row_bytes = (width + 7) // 8
        on, off = (0, 255) if photometric == 0 else (255, 0)
        plane = planes[0]
        for y in range(height):
            row = plane[y * row_bytes:(y + 1) * row_bytes]
            pixels[y * width:(y + 1) * width] = bytes(
                on if (row[x >> 3] >> (7 - (x & 7))) & 1 else off for x in range(width))
    else:
        size = depth // 8
        code = (">" if big else "<") + ("B" if depth == 8 else "H")
        for y in range(height):
            if len(planes) == 1:
                count = width * spp
                row = planes[0][y * count * size:(y + 1) * count * size]
                samples = list(row) if depth == 8 else list(struct.unpack(code[0] + "H" * count, row))
            else:
                columns = []
                for plane in planes:
                    row = plane[y * width * size:(y + 1) * width * size]
                    columns.append(list(row) if depth == 8 else list(struct.unpack(code[0] + "H" * width, row)))
                samples = [v for pixel in zip(*columns) for v in pixel]
            if depth == 16:
                samples = [(v * 255 + 32767) // 65535 for v in samples]
            base = y * width
            out = pixels
            for x in range(width):
                i = x * spp
                if photometric == 3:
                    cmap = tags[320]
                    v = samples[i]
                    value = _luma(cmap[v] >> 8, cmap[256 + v] >> 8, cmap[512 + v] >> 8)
                elif photometric == 2:
                    value = _luma(samples[i], samples[i + 1], samples[i + 2])
                elif photometric == 5:
                    k = 255 - samples[i + 3]
                    value = _luma((255 - samples[i]) * k // 255, (255 - samples[i + 1]) * k // 255,
                                  (255 - samples[i + 2]) * k // 255)
                else:
                    value = 255 - samples[i] if photometric == 0 else samples[i]
                if alpha_kind in (1, 2):
                    value = _over(value, samples[i + colours], alpha_kind == 1)
                out[base + x] = value
    orientation = one(274, 1)
    width, height, result = image_tools.orient(width, height, bytes(pixels), orientation)
    kind = {0: "gray", 1: "gray", 2: "rgb", 3: "palette", 5: "cmyk"}[photometric]
    return {"width": width, "height": height, "pixels": result,
            "source_format": f"tiff_{kind}_{depth}", "orientation": orientation}
