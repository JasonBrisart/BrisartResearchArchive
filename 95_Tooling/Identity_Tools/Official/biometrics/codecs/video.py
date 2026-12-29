"""
File: biometrics/codecs/video.py

Purpose
-------
A minimal, custom frame-sequence container for the video modality.

Public interface:
- class VideoFormatError(ValueError) -- Raised when data does not parse as a
  well-formed BRVID container.
- encode(width, height, frame_rate, frames) -- Serialise a list of equal-sized
  grayscale frames into BRVID bytes.
- decode(data) -- Parse BRVID bytes into ``{"width", "height", "frame_rate",
  "frames"}``.
- probe(path) -- Read only the header, returning metadata without loading frame
  data.
- read_video(path) -- Read and decode a BRVID file from disk.
- write_video(path, width, height, frame_rate, frames) -- Encode and write a
  list of grayscale frames as a BRVID file.
- rate_from_fps(fps) -- A frames-per-second number as a frame_rate BRVID can
  store (used by every capture path, with or without FFmpeg).

Design notes:

There is no dependency on a real video codec here (no H.264, no container
muxer, no third-party library) because none is needed: video enrollment is a
short sequence of grayscale frames captured or generated for a single identity,
not general-purpose video playback. This module defines the smallest format
that can hold that: a fixed header followed by concatenated raw grayscale
frames, each exactly ``width * height`` bytes, with no per-frame compression.

Format layout::

    offset  size  field
    0       8     magic: the ASCII bytes BRVID001 (the version is in the magic)
    8       4     width, unsigned 32-bit, big-endian
    12      4     height, unsigned 32-bit, big-endian
    16      4     frame_count, unsigned 32-bit, big-endian
    20      4     frame_rate, unsigned 32-bit, big-endian
    24      body  frame_count blocks of width x height bytes: 8-bit grayscale,
                  row-major, one block after another, no compression

Communication / relationships
-----------------------------
Standard library: pathlib, struct.
Imported by:
- biometrics/app.py
- biometrics/engine/enrollment.py
- biometrics/engine/verification.py
- biometrics/features/video_features.py
- biometrics/samples/sample_generator.py
Covered by tests: biometrics/tests/test_liveness.py,
biometrics/tests/test_video_support.py.

Settings / parameters
---------------------
- SPECTRA (BRVID002) = visible, near_infrared, thermal_infrared, other, depth
  (depth added in 1.19.0 for depth cameras; stored as its index, so older
  readers refuse a depth clip rather than misreading it).
- MAGIC = b"BRVID001"
- HEADER_STRUCT = struct.Struct(">8sIIII")
- MAX_DIMENSION = 8192
- MAX_FRAME_COUNT = 100_000 -- generous ceiling; guards a corrupt header from
  driving an unbounded read.
- MAX_BODY_BYTES = 512 * 1024 * 1024 -- overall ceiling on the concatenated
  frame body. width, height, and frame_count are each individually bounded
  above, but their PRODUCT was not, so a header sitting at each individual
  maximum implied a body far larger than any real clip and forced a large slice
  allocation before the length mismatch could even be detected.

Edge cases
----------
- encode() raises VideoFormatError: "width and height must be positive."
- encode() raises VideoFormatError: "width or height exceeds the supported
  maximum."
- encode() raises VideoFormatError: "frame_rate must be positive."
- encode() raises VideoFormatError: "at least one frame is required."
- encode() raises VideoFormatError: "frame count exceeds the supported maximum
  of {...}."
- encode() raises VideoFormatError: "frame {...} is not bytes."
- encode() raises VideoFormatError: "frame {...} has {...} bytes, expected
  {...}."
- decode() raises VideoFormatError: "video data must be bytes."
- decode() raises VideoFormatError: "data is too short to contain a valid
  header."
- decode() raises VideoFormatError: "not a BRVID container (bad magic)."
- decode() raises VideoFormatError: "width and height must be positive."
- decode() raises VideoFormatError: "width or height exceeds the supported
  maximum."
- decode() raises VideoFormatError: "frame_count must be positive."
- decode() raises VideoFormatError: "frame count exceeds the supported maximum
  of {...}."
- decode() raises VideoFormatError: "frame_rate must be positive."
- decode() raises VideoFormatError: "frame_count * width * height exceeds the
  supported body-size ceiling."
- decode() raises VideoFormatError: "expected {...} bytes of frame data, found
  {...}."
- probe() raises VideoFormatError: "data is too short to contain a valid
  header."
- probe() raises VideoFormatError: "not a BRVID container (bad magic)."
- probe() raises VideoFormatError: "width and height must be positive."
- probe() raises VideoFormatError: "width or height exceeds the supported
  maximum."
- probe() raises VideoFormatError: "frame_count must be positive."
- probe() raises VideoFormatError: "frame count exceeds the supported maximum
  of {...}."
- probe() raises VideoFormatError: "frame_rate must be positive."
- probe() raises VideoFormatError: "frame_count * width * height exceeds the
  supported body-size ceiling."

Known limitations
-----------------
- Uncompressed and grayscale only. A file is the 24-byte header plus
  frame_count x width x height bytes, so size grows fast: a one-minute 640 x
  480 clip at 30 fps is about 553 MB, which is above MAX_BODY_BYTES (512 MiB)
  and would be refused by decode().
- encode() and decode() disagree about the body-size ceiling. encode() checks
  the dimensions and frame count but not MAX_BODY_BYTES, so it can write a file
  that decode() and read_video() then reject.
- Custom format, readable only by this project. The repository contains no
  converter from common video formats, so real footage must be converted to
  8-bit grayscale BRVID frames by other means.
- frame_rate is a positive whole number stored as an unsigned 32-bit integer,
  so rates such as 29.97 cannot be represented. There are no per-frame
  timestamps and no audio.
- probe() reads only the header and does not validate the body. For a truncated
  file it returns metadata with size_matches_header set to False instead of
  raising; read_video() and decode() raise VideoFormatError.

Examples
--------
Run from the repository root.

::

    import tempfile
    from pathlib import Path

    from biometrics.codecs.video import probe, read_video, write_video

    width, height = 8, 8
    frames = []
    for step in range(5):
        frames.append(bytes((x + y + step * 10) % 256
                            for y in range(height) for x in range(width)))

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "clip.brvid"
        write_video(path, width, height, 5, frames)    # frame_rate is whole
        print(probe(path))                             # header only
        clip = read_video(path)

    print(clip["width"], clip["height"], clip["frame_rate"])
    print(len(clip["frames"]))
"""

from fractions import Fraction
import struct
import zlib
from pathlib import Path

MAGIC = b"BRVID001"
HEADER_STRUCT = struct.Struct(">8sIIII")
MAX_DIMENSION = 8192
MAX_FRAME_COUNT = 100_000  # generous ceiling; guards a corrupt header from
# driving an unbounded read.
MAX_BODY_BYTES = 512 * 1024 * 1024  # overall ceiling on the concatenated frame
# body. width, height, and frame_count are each individually bounded above,
# but their PRODUCT was not, so a header sitting at each individual maximum
# implied a body far larger than any real clip and forced a large slice
# allocation before the length mismatch could even be detected.


class VideoFormatError(ValueError):
    """Raised when data does not parse as a well-formed BRVID container."""


def _encode_v1(width: int, height: int, frame_rate: int, frames: list) -> bytes:
    """Serialise a list of equal-sized grayscale frames into BRVID001 bytes."""
    if width <= 0 or height <= 0:
        raise VideoFormatError("width and height must be positive.")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise VideoFormatError("width or height exceeds the supported maximum.")
    if frame_rate <= 0:
        raise VideoFormatError("frame_rate must be positive.")
    if not frames:
        raise VideoFormatError("at least one frame is required.")
    if len(frames) > MAX_FRAME_COUNT:
        raise VideoFormatError(
            f"frame count exceeds the supported maximum of {MAX_FRAME_COUNT}."
        )
    frame_bytes = width * height
    body = bytearray()
    for index, frame in enumerate(frames):
        if not isinstance(frame, (bytes, bytearray)):
            raise VideoFormatError(f"frame {index} is not bytes.")
        if len(frame) != frame_bytes:
            raise VideoFormatError(
                f"frame {index} has {len(frame)} bytes, expected {frame_bytes}."
            )
        body += frame
    header = HEADER_STRUCT.pack(MAGIC, width, height, len(frames), frame_rate)
    return header + bytes(body)


def _decode_v1(data: bytes) -> dict:
    """Parse BRVID001 bytes."""
    if len(data) < HEADER_STRUCT.size:
        raise VideoFormatError("data is too short to contain a valid header.")
    magic, width, height, frame_count, frame_rate = HEADER_STRUCT.unpack(
        data[:HEADER_STRUCT.size]
    )
    if magic != MAGIC:
        raise VideoFormatError("not a BRVID container (bad magic).")
    if width <= 0 or height <= 0:
        raise VideoFormatError("width and height must be positive.")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise VideoFormatError("width or height exceeds the supported maximum.")
    if frame_count <= 0:
        raise VideoFormatError("frame_count must be positive.")
    if frame_count > MAX_FRAME_COUNT:
        raise VideoFormatError(
            f"frame count exceeds the supported maximum of {MAX_FRAME_COUNT}."
        )
    if frame_rate <= 0:
        raise VideoFormatError("frame_rate must be positive.")
    frame_bytes = width * height
    expected_body = frame_count * frame_bytes
    # Fix 1 (2026-09-09): bound frame_count * width * height BEFORE slicing the
    # body, so a header whose fields are each individually valid cannot
    # multiply into an absurd expected-body size and force a large allocation
    # before the length mismatch below is reached.
    if expected_body > MAX_BODY_BYTES:
        raise VideoFormatError(
            "frame_count * width * height exceeds the supported body-size ceiling."
        )
    body = data[HEADER_STRUCT.size:]
    if len(body) != expected_body:
        raise VideoFormatError(
            f"expected {expected_body} bytes of frame data, found {len(body)}."
        )
    frames = [
        body[index * frame_bytes:(index + 1) * frame_bytes]
        for index in range(frame_count)
    ]
    return {
        "width": width,
        "height": height,
        "frame_rate": frame_rate,
        "frames": frames,
        "version": 1,
        "spectrum": "visible",
        "bit_depth": 8,
        "timestamps_us": None,
    }


def probe(path) -> dict:
    """Read only the header, returning metadata without loading frame data.

    Used by ``biometrics.app``'s "probe" command so inspecting a large capture
    does not require reading the whole file into memory.
    """
    resolved = Path(path)
    with open(resolved, "rb") as handle:
        header_bytes = handle.read(V2_HEADER_STRUCT.size)
    if header_bytes[:8] == MAGIC_V2:
        header = _parse_v2_header(header_bytes)
        return {"path": str(resolved), "width": header["width"], "height": header["height"],
                "frame_count": header["frame_count"], "frame_rate": header["frame_rate"],
                "version": 2, "spectrum": header["spectrum"], "bit_depth": header["bit_depth"],
                "compressed": header["compressed"], "timestamps": header["timestamps"],
                "file_size_bytes": resolved.stat().st_size, "size_matches_header": None}
    header_bytes = header_bytes[:HEADER_STRUCT.size]
    if len(header_bytes) != HEADER_STRUCT.size:
        raise VideoFormatError("data is too short to contain a valid header.")
    magic, width, height, frame_count, frame_rate = HEADER_STRUCT.unpack(header_bytes)
    if magic != MAGIC:
        raise VideoFormatError("not a BRVID container (bad magic).")
    if width <= 0 or height <= 0:
        raise VideoFormatError("width and height must be positive.")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise VideoFormatError("width or height exceeds the supported maximum.")
    if frame_count <= 0:
        raise VideoFormatError("frame_count must be positive.")
    if frame_count > MAX_FRAME_COUNT:
        raise VideoFormatError(
            f"frame count exceeds the supported maximum of {MAX_FRAME_COUNT}."
        )
    if frame_rate <= 0:
        raise VideoFormatError("frame_rate must be positive.")
    # Fix 2 (2026-09-11): apply the same frame_count * width * height ceiling
    # decode() gained in 1.3.3 (Fix 1 above), so probe() and decode() agree on
    # what a well-formed header is rather than probe() silently accepting a
    # header decode() would refuse.
    if frame_count * width * height > MAX_BODY_BYTES:
        raise VideoFormatError(
            "frame_count * width * height exceeds the supported body-size ceiling."
        )
    file_size = resolved.stat().st_size
    expected_size = HEADER_STRUCT.size + frame_count * width * height
    return {
        "path": str(resolved),
        "width": width,
        "height": height,
        "frame_count": frame_count,
        "frame_rate": frame_rate,
        "version": 1,
        "spectrum": "visible",
        "bit_depth": 8,
        "compressed": False,
        "timestamps": False,
        "file_size_bytes": file_size,
        "size_matches_header": file_size == expected_size,
    }


def read_video(path) -> dict:
    """Read and decode a BRVID file from disk."""
    with open(path, "rb") as handle:
        return decode(handle.read())


def write_video(path, width: int, height: int, frame_rate, frames: list, **options) -> None:
    """Encode and write frames as a BRVID file; ``options`` as for encode()."""
    encoded = encode(width, height, frame_rate, frames, **options)
    with open(path, "wb") as handle:
        handle.write(encoded)


# ---------------------------------------------------------------- BRVID002
MAGIC_V2 = b"BRVID002"
# magic, header_length, flags, width, height, frame_count, rate_num, rate_den,
# spectrum, bit_depth, reserved, header_crc32
V2_HEADER_STRUCT = struct.Struct(">8sHHIIIIIBBHI")
V2_FRAME_STRUCT = struct.Struct(">II")       # payload length, CRC-32 of the samples
V2_TIMESTAMP_STRUCT = struct.Struct(">Q")    # microseconds from the first frame
FLAG_COMPRESSED = 0x0001
FLAG_TIMESTAMPS = 0x0002
KNOWN_FLAGS = FLAG_COMPRESSED | FLAG_TIMESTAMPS
SPECTRA = ("visible", "near_infrared", "thermal_infrared", "other", "depth")
BIT_DEPTHS = (8, 16)
MAX_RATE_TERM = 1_000_000


def _rate_terms(frame_rate) -> tuple:
    if isinstance(frame_rate, tuple) and len(frame_rate) == 2:
        num, den = frame_rate
    elif isinstance(frame_rate, int) and not isinstance(frame_rate, bool):
        num, den = frame_rate, 1
    else:
        raise VideoFormatError("frame_rate must be a whole number or a (numerator, denominator) pair.")
    for term in (num, den):
        if isinstance(term, bool) or not isinstance(term, int) or not 0 < term <= MAX_RATE_TERM:
            raise VideoFormatError(f"frame rate terms must be whole numbers from 1 to {MAX_RATE_TERM}.")
    return num, den


def rate_from_fps(fps):
    """A frame rate as BRVID stores it: a whole number, or a (numerator,
    denominator) pair with a denominator up to 1001 (12.5 is 25/2)."""
    if isinstance(fps, bool) or not isinstance(fps, (int, float)) or not 0 < fps <= MAX_RATE_TERM:
        raise VideoFormatError(f"fps must be a number above 0 and at most {MAX_RATE_TERM}.")
    if float(fps).is_integer():
        return int(fps)
    fraction = Fraction(fps).limit_denominator(1001)
    return (fraction.numerator, fraction.denominator)


def _rate_value(num: int, den: int):
    return num if den == 1 else num / den


def encode(width: int, height: int, frame_rate, frames: list, version: int = 1,
           compress: bool = True, spectrum: str = "visible", bit_depth: int = 8,
           timestamps_us: list = None) -> bytes:
    """Serialise frames into BRVID bytes.

    ``version=1`` writes BRVID001 (8-bit, whole frame rate, uncompressed;
    the other options must keep their defaults). ``version=2`` writes
    BRVID002: ``frame_rate`` may be a whole number or a (numerator,
    denominator) pair such as (30000, 1001); ``compress`` deflates each frame;
    ``spectrum`` is one of SPECTRA; ``bit_depth`` 16 takes frames of
    ``2 * width * height`` big-endian bytes; ``timestamps_us`` gives each
    frame's time in microseconds, rising, starting at 0.
    """
    if version == 1:
        if spectrum != "visible" or bit_depth != 8 or timestamps_us is not None:
            raise VideoFormatError("BRVID001 holds only visible-light 8-bit frames without timestamps.")
        return _encode_v1(width, height, frame_rate, frames)
    if version != 2:
        raise VideoFormatError("version must be 1 or 2.")
    if width <= 0 or height <= 0:
        raise VideoFormatError("width and height must be positive.")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise VideoFormatError("width or height exceeds the supported maximum.")
    num, den = _rate_terms(frame_rate)
    if spectrum not in SPECTRA:
        raise VideoFormatError(f"spectrum must be one of {SPECTRA}.")
    if bit_depth not in BIT_DEPTHS:
        raise VideoFormatError("bit_depth must be 8 or 16.")
    if not frames:
        raise VideoFormatError("at least one frame is required.")
    if len(frames) > MAX_FRAME_COUNT:
        raise VideoFormatError(f"frame count exceeds the supported maximum of {MAX_FRAME_COUNT}.")
    frame_bytes = width * height * (bit_depth // 8)
    if frame_bytes * len(frames) > MAX_BODY_BYTES:
        raise VideoFormatError("frame_count * frame size exceeds the supported body-size ceiling.")
    if timestamps_us is not None:
        if len(timestamps_us) != len(frames):
            raise VideoFormatError("give one timestamp per frame.")
        previous = -1
        for t in timestamps_us:
            if isinstance(t, bool) or not isinstance(t, int) or t < 0 or t <= previous or t >= 2 ** 64:
                raise VideoFormatError("timestamps must be whole microseconds, rising, from 0.")
            previous = t
        if timestamps_us[0] != 0:
            raise VideoFormatError("the first timestamp must be 0.")
    flags = (FLAG_COMPRESSED if compress else 0) | (FLAG_TIMESTAMPS if timestamps_us is not None else 0)
    fields = (MAGIC_V2, V2_HEADER_STRUCT.size, flags, width, height, len(frames), num, den,
              SPECTRA.index(spectrum), bit_depth, 0)
    partial = V2_HEADER_STRUCT.pack(*fields, 0)[:-4]
    out = bytearray(partial + struct.pack(">I", zlib.crc32(partial)))
    for index, frame in enumerate(frames):
        if not isinstance(frame, (bytes, bytearray)):
            raise VideoFormatError(f"frame {index} is not bytes.")
        if len(frame) != frame_bytes:
            raise VideoFormatError(f"frame {index} has {len(frame)} bytes, expected {frame_bytes}.")
        if timestamps_us is not None:
            out += V2_TIMESTAMP_STRUCT.pack(timestamps_us[index])
        payload = zlib.compress(bytes(frame), 6) if compress else bytes(frame)
        out += V2_FRAME_STRUCT.pack(len(payload), zlib.crc32(frame)) + payload
    return bytes(out)


def _parse_v2_header(data: bytes) -> dict:
    if len(data) < V2_HEADER_STRUCT.size:
        raise VideoFormatError("data is too short to contain a valid BRVID002 header.")
    (magic, header_length, flags, width, height, frame_count, num, den,
     spectrum, bit_depth, reserved, crc) = V2_HEADER_STRUCT.unpack(data[:V2_HEADER_STRUCT.size])
    if magic != MAGIC_V2:
        raise VideoFormatError("not a BRVID002 container (bad magic).")
    if zlib.crc32(data[:V2_HEADER_STRUCT.size - 4]) != crc:
        raise VideoFormatError("BRVID002 header checksum does not match; the file is damaged.")
    if header_length != V2_HEADER_STRUCT.size:
        raise VideoFormatError(f"unsupported BRVID002 header length {header_length}.")
    if flags & ~KNOWN_FLAGS or reserved:
        raise VideoFormatError("BRVID002 header uses flags this version does not know.")
    if width <= 0 or height <= 0:
        raise VideoFormatError("width and height must be positive.")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise VideoFormatError("width or height exceeds the supported maximum.")
    if frame_count <= 0:
        raise VideoFormatError("frame_count must be positive.")
    if frame_count > MAX_FRAME_COUNT:
        raise VideoFormatError(f"frame count exceeds the supported maximum of {MAX_FRAME_COUNT}.")
    if not 0 < num <= MAX_RATE_TERM or not 0 < den <= MAX_RATE_TERM:
        raise VideoFormatError("frame rate terms must be positive and at most 1,000,000.")
    if spectrum >= len(SPECTRA):
        raise VideoFormatError("unknown spectrum code.")
    if bit_depth not in BIT_DEPTHS:
        raise VideoFormatError("bit_depth must be 8 or 16.")
    if frame_count * width * height * (bit_depth // 8) > MAX_BODY_BYTES:
        raise VideoFormatError("frame_count * frame size exceeds the supported body-size ceiling.")
    return {"width": width, "height": height, "frame_count": frame_count,
            "frame_rate": _rate_value(num, den), "frame_rate_fraction": (num, den),
            "spectrum": SPECTRA[spectrum], "bit_depth": bit_depth,
            "compressed": bool(flags & FLAG_COMPRESSED), "timestamps": bool(flags & FLAG_TIMESTAMPS)}


def _inflate(payload: bytes, expected: int, index: int) -> bytes:
    inflater = zlib.decompressobj()
    try:
        out = inflater.decompress(payload, expected + 1)
    except zlib.error as exc:
        raise VideoFormatError(f"frame {index} is not valid compressed data: {exc}") from exc
    if len(out) != expected or inflater.unconsumed_tail or not inflater.eof or inflater.unused_data:
        raise VideoFormatError(f"frame {index} does not inflate to exactly {expected} bytes.")
    return out


def _decode_v2(data: bytes) -> dict:
    header = _parse_v2_header(data)
    width, height, depth = header["width"], header["height"], header["bit_depth"]
    frame_bytes = width * height * (depth // 8)
    offset = V2_HEADER_STRUCT.size
    frames, frames16, stamps = [], [], [] if header["timestamps"] else None
    previous = -1
    for index in range(header["frame_count"]):
        if stamps is not None:
            if offset + V2_TIMESTAMP_STRUCT.size > len(data):
                raise VideoFormatError(f"frame {index} timestamp is missing.")
            (stamp,) = V2_TIMESTAMP_STRUCT.unpack_from(data, offset)
            offset += V2_TIMESTAMP_STRUCT.size
            if stamp <= previous or (index == 0 and stamp != 0):
                raise VideoFormatError("timestamps must rise from 0.")
            previous = stamp
            stamps.append(stamp)
        if offset + V2_FRAME_STRUCT.size > len(data):
            raise VideoFormatError(f"frame {index} header is missing.")
        length, crc = V2_FRAME_STRUCT.unpack_from(data, offset)
        offset += V2_FRAME_STRUCT.size
        if length > len(data) - offset:
            raise VideoFormatError(f"frame {index} claims {length} bytes; the file ends sooner.")
        payload = data[offset:offset + length]
        offset += length
        if header["compressed"]:
            samples = _inflate(payload, frame_bytes, index)
        else:
            if length != frame_bytes:
                raise VideoFormatError(f"frame {index} has {length} bytes, expected {frame_bytes}.")
            samples = payload
        if zlib.crc32(samples) != crc:
            raise VideoFormatError(f"frame {index} checksum does not match; the file is damaged.")
        if depth == 16:
            frames16.append(samples)
            frames.append(bytes(samples[0::2]))   # high byte = value scaled to 8 bits
        else:
            frames.append(samples)
    if offset != len(data):
        raise VideoFormatError(f"{len(data) - offset} unexpected bytes after the last frame.")
    result = {"width": width, "height": height, "frame_rate": header["frame_rate"],
              "frame_rate_fraction": header["frame_rate_fraction"], "frames": frames,
              "version": 2, "spectrum": header["spectrum"], "bit_depth": depth,
              "timestamps_us": stamps}
    if depth == 16:
        result["frames16"] = frames16
    return result


def decode(data: bytes) -> dict:
    """Parse BRVID001 or BRVID002 bytes.

    Returns ``{"width", "height", "frame_rate", "frames", "version",
    "spectrum", "bit_depth", "timestamps_us"}``; ``frames`` are always flat
    8-bit grayscale bytes (16-bit frames are reduced to their high byte, and
    the full samples are kept in ``frames16``).
    """
    if not isinstance(data, (bytes, bytearray)):
        raise VideoFormatError("video data must be bytes.")
    data = bytes(data)
    if data[:8] == MAGIC_V2:
        return _decode_v2(data)
    return _decode_v1(data)
