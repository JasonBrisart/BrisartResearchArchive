"""
File: biometrics/codecs/image_loader.py

Purpose
-------
Format-agnostic image loading. Files are recognised by their content, so
photos from phones, webcams, IP cameras, fingerprint/palm/vein scanner SDKs
and document scanners load as they are: JPEG (baseline and progressive), PNG (any colour
type), BMP, TIFF (strips; uncompressed, PackBits, LZW or Deflate) and Netpbm
of every kind. Everything comes back as 8-bit grayscale.

Public interface:
- class UnsupportedImageFormatError(ValueError) -- Raised for a file in no
  supported format, or a write to an unsupported extension.
- sniff(data) -- Format name from the first bytes.
- decode_image(data, max_pixels) -- Bytes of any supported format -> grayscale.
- load_image(path, max_pixels) -- Load an image file, returning ``{"width",
  "height", "pixels", "path", "source_format"}``.
- save_image(path, width, height, pixels) -- Save flat grayscale pixel data,
  choosing the codec by file extension.

Design notes:

Every other part of biometrics that needs a still image (fingerprint capture, a
frame lifted from ``video.py``, a generated sample) should go through this
module rather than importing ``pgm`` or ``png`` directly. That keeps the "which
codec handles this file" decision in exactly one place.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm (biometrics/codecs/pgm.py)
- biometrics.codecs.png, jpeg, bmp, tiff
Standard library: pathlib.
Imported by: every image modality's features module, capture_quality,
presentation_attack, the import-image command and the camera capture code.
Covered by tests: biometrics/tests/test_photo_formats.py, hardware/tests/test_scanners.py.

Settings / parameters
---------------------
- READ_SUFFIXES -- Extensions offered in file
  pickers; reading itself goes by content.
- WRITE_SUFFIXES = (".pgm", ".pbm", ".png")
- MAX_FILE_BYTES = 256 MiB -- Larger files are refused before reading.

Edge cases
----------
- load_image()/decode_image() raise UnsupportedImageFormatError for unknown
  content, and the codec's own error (a ValueError) for a damaged file.
- save_image() raises UnsupportedImageFormatError: "unsupported image extension
  {...}; expected one of {...}."

Known limitations
-----------------
- HEIC, WebP, GIF, camera RAW, and tiled or JPEG-compressed TIFF are not
  read; save such images as JPEG, PNG, BMP or plain TIFF first (KI-035).

Examples
--------
Call shapes only, not a runnable script: path, width, height, pixels stand for
values the caller supplies.

::

    from biometrics.codecs.image_loader import load_image, save_image
    load_image(path)
    save_image(path, width, height, pixels)
"""

from pathlib import Path

from biometrics.codecs import bmp, jpeg, pgm, png, tiff

READ_SUFFIXES = (".pgm", ".pbm", ".pnm", ".ppm", ".png", ".jpg", ".jpeg", ".jpe", ".jfif", ".bmp", ".dib",
                 ".tif", ".tiff")
WRITE_SUFFIXES = (".pgm", ".pbm", ".png")
MAX_FILE_BYTES = 256 * 1024 * 1024   # no camera or scanner image is near this


class UnsupportedImageFormatError(ValueError):
    """Raised when a file is not in any image format this module reads or writes."""


def sniff(data: bytes) -> str:
    """The format named by the file's first bytes: "png", "jpeg", "bmp", "tiff", "netpbm" or ""."""
    if data[:8] == png.PNG_SIGNATURE:
        return "png"
    if data[:2] == b"\xff\xd8":
        return "jpeg"
    if data[:2] == b"BM":
        return "bmp"
    if data[:4] in (b"II*\0", b"MM\0*"):
        return "tiff"
    if data[:2] in (b"P1", b"P2", b"P3", b"P4", b"P5", b"P6"):
        return "netpbm"
    return ""


def decode_image(data: bytes, max_pixels: int = jpeg.MAX_OUTPUT_PIXELS) -> dict:
    """Decode image bytes of any supported format, chosen by content, to 8-bit grayscale."""
    kind = sniff(data)
    if kind == "png":
        return png.decode(data)
    if kind == "jpeg":
        return jpeg.decode(data, max_pixels=max_pixels)
    if kind == "bmp":
        return bmp.decode(data)
    if kind == "tiff":
        return tiff.decode(data)
    if kind == "netpbm":
        return pgm.decode_any(data)
    raise UnsupportedImageFormatError(
        "not a PNG, JPEG, BMP, TIFF or Netpbm image "
        "(HEIC, WebP, GIF and camera RAW files need converting first).")


def load_image(path, max_pixels: int = jpeg.MAX_OUTPUT_PIXELS) -> dict:
    """Load an image file, returning ``{"width", "height", "pixels", "path", "source_format"}``.

    The format is decided by the file's content, not its extension, so a
    JPEG saved as ``.png`` by a camera app still loads. ``pixels`` is always
    flat 8-bit grayscale bytes, row-major. JPEGs larger than ``max_pixels``
    are decoded at a reduced size.
    """
    resolved = Path(path)
    if resolved.stat().st_size > MAX_FILE_BYTES:
        raise UnsupportedImageFormatError(f"{resolved.name} is larger than {MAX_FILE_BYTES} bytes.")
    with open(resolved, "rb") as handle:
        data = handle.read()
    decoded = decode_image(data, max_pixels=max_pixels)
    return {
        "width": decoded["width"],
        "height": decoded["height"],
        "pixels": decoded["pixels"],
        "path": str(resolved),
        "source_format": decoded.get("source_format", ""),
    }


def save_image(path, width: int, height: int, pixels: bytes) -> None:
    """Save flat grayscale pixel data, choosing the codec by file extension."""
    resolved = Path(path)
    suffix = resolved.suffix.lower()
    if suffix == ".pgm":
        pgm.write_pgm(resolved, width, height, pixels)
    elif suffix == ".pbm":
        with open(resolved, "wb") as handle:
            handle.write(pgm.encode_pbm(width, height, pixels))
    elif suffix == ".png":
        png.write_png(resolved, width, height, pixels)
    else:
        raise UnsupportedImageFormatError(
            f"cannot write {suffix!r}; expected one of {WRITE_SUFFIXES}."
        )
