"""
File: biometrics/codecs/bmp.py

Purpose
-------
Reads Windows BMP/DIB images to 8-bit grayscale. BMP is what many
fingerprint, palm and vein scanner SDKs save, and what Windows tools such as
Paint write by default, so these captures can be enrolled without converting
them first.

Public interface:
- class BmpFormatError(ValueError) -- Raised for anything that is not a
  readable, uncompressed BMP.
- decode(data) -- BMP bytes -> ``{"width", "height", "pixels", "source_format"}``.

Communication / relationships
-----------------------------
Standard library: struct.
Imported by: biometrics/codecs/image_loader.py.
Covered by tests: biometrics/tests/test_photo_formats.py.

Settings / parameters
---------------------
- MAX_DIMENSION = 16384 -- Larger headers are refused as corrupt.

Edge cases
----------
- Bottom-up (positive height) and top-down (negative height) rows are both read.
- Rows are padded to 4 bytes; the padding is skipped.
- 16- and 32-bit images with BI_BITFIELDS use their own channel masks.
- A palette index past the palette's end, a truncated pixel array, or a
  pixel-data offset outside the file is refused.

Known limitations
-----------------
- RLE-compressed (BI_RLE4/BI_RLE8), JPEG- and PNG-in-BMP files are refused.
- Alpha is ignored; colour is converted with BT.601 luma weights.

Examples
--------
::

    from biometrics.codecs import bmp
    image = bmp.decode(open("finger.bmp", "rb").read())
"""

import struct

MAX_DIMENSION = 16384
BI_RGB, BI_BITFIELDS, BI_ALPHABITFIELDS = 0, 3, 6


class BmpFormatError(ValueError):
    """Raised when data is not a readable BMP image."""


def _luma(r: int, g: int, b: int) -> int:
    return (r * 299 + g * 587 + b * 114 + 500) // 1000


def _mask_shift(mask: int) -> tuple:
    """(shift, max value) for one BITFIELDS channel mask."""
    if mask == 0:
        return 0, 0
    shift = (mask & -mask).bit_length() - 1
    return shift, mask >> shift


def decode(data: bytes) -> dict:
    """Decode an uncompressed BMP (1, 4, 8, 16, 24 or 32 bits) to 8-bit grayscale."""
    if not isinstance(data, (bytes, bytearray)):
        raise BmpFormatError("BMP data must be bytes.")
    data = bytes(data)
    if len(data) < 26 or data[:2] != b"BM":
        raise BmpFormatError("not a BMP file (missing BM signature).")
    pixel_offset = struct.unpack_from("<I", data, 10)[0]
    header_size = struct.unpack_from("<I", data, 14)[0]
    if header_size == 12:
        width, height, planes, bits = struct.unpack_from("<HHHH", data, 18)
        compression, colours_used = BI_RGB, 0
        palette_entry = 3
    elif header_size >= 40 and len(data) >= 14 + 40:
        width, height, planes, bits, compression = struct.unpack_from("<iiHHI", data, 18)
        colours_used = struct.unpack_from("<I", data, 46)[0]
        palette_entry = 4
    else:
        raise BmpFormatError(f"unsupported BMP header size {header_size}.")
    top_down = height < 0
    height = abs(height)
    if width <= 0 or height <= 0 or width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise BmpFormatError("width or height is zero, negative or too large.")
    if planes != 1:
        raise BmpFormatError("BMP planes must be 1.")
    if bits not in (1, 4, 8, 16, 24, 32):
        raise BmpFormatError(f"unsupported BMP bit depth {bits}.")
    if compression not in (BI_RGB, BI_BITFIELDS, BI_ALPHABITFIELDS):
        raise BmpFormatError("compressed BMP (RLE, JPEG or PNG inside BMP) is not supported.")

    palette = None
    if bits <= 8:
        count = colours_used or (1 << bits)
        if count > (1 << bits):
            raise BmpFormatError("palette is larger than the bit depth allows.")
        start = 14 + header_size
        end = start + count * palette_entry
        if end > len(data):
            raise BmpFormatError("palette is truncated.")
        palette = [_luma(data[i + 2], data[i + 1], data[i]) for i in range(start, end, palette_entry)]

    masks = None
    if bits in (16, 32):
        if compression in (BI_BITFIELDS, BI_ALPHABITFIELDS):
            mask_at = 14 + 40 if header_size == 40 else 54
            if mask_at + 12 > len(data):
                raise BmpFormatError("BITFIELDS masks are missing.")
            masks = struct.unpack_from("<III", data, mask_at)
        else:
            masks = (0x7C00, 0x03E0, 0x001F) if bits == 16 else (0xFF0000, 0x00FF00, 0x0000FF)
        masks = [_mask_shift(m) for m in masks]
        if any(top == 0 for _, top in masks):
            raise BmpFormatError("a BITFIELDS colour mask is empty.")

    stride = ((width * bits + 31) // 32) * 4
    if pixel_offset < 14 or pixel_offset + stride * height > len(data):
        raise BmpFormatError("pixel data is truncated or its offset is outside the file.")

    out = bytearray(width * height)
    for row in range(height):
        src = pixel_offset + row * stride
        y = row if top_down else height - 1 - row
        base = y * width
        if bits == 24:
            for x in range(width):
                i = src + 3 * x
                out[base + x] = _luma(data[i + 2], data[i + 1], data[i])
        elif bits in (16, 32):
            step = bits // 8
            fmt = "<H" if bits == 16 else "<I"
            (rs, rm), (gs, gm), (bs, bm) = masks
            for x in range(width):
                v = struct.unpack_from(fmt, data, src + step * x)[0]
                out[base + x] = _luma(((v >> rs) & rm) * 255 // rm,
                                      ((v >> gs) & gm) * 255 // gm,
                                      ((v >> bs) & bm) * 255 // bm)
        else:
            per_byte = 8 // bits
            mask = (1 << bits) - 1
            for x in range(width):
                byte = data[src + x // per_byte]
                index = (byte >> (8 - bits * (x % per_byte + 1))) & mask
                if index >= len(palette):
                    raise BmpFormatError("a pixel refers past the end of the palette.")
                out[base + x] = palette[index]
    return {"width": width, "height": height, "pixels": bytes(out), "source_format": f"bmp{bits}"}
