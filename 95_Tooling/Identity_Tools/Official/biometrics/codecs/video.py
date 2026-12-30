"""
File: biometrics/codecs/video.py

Purpose
-------
Brisart's own video format, BRVID, for the video modality and for storing
camera footage. Three versions are read and written:

- BRVID001 -- 8-bit grayscale, whole frame rate, uncompressed.
- BRVID002 -- 8- or 16-bit grayscale, fractional rates, deflate per frame,
  timestamps, spectrum (visible, near/thermal infrared, depth).
- BRVID003 -- gray, RGB or RGBA; 8, 10, 12 or 16 bits; primaries
  (BT.709, BT.2020, Display P3, DCI-P3); transfer (SDR, sRGB, linear, PQ,
  HLG) with HDR mastering metadata (MaxCLL, MaxFALL, mastering display
  luminance); up to 32768 pixels a side (8K, 12K and 16K fit); written and
  read one frame at a time (BrvidWriter, BrvidReader) so a clip never has
  to fit in memory.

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
- class BrvidWriter(path, width, height, frame_rate, channels=3,
  bit_depth=8, primaries="bt709", transfer="sdr", spectrum="visible",
  compress=True, hdr=None) -- add_frame(frame, timestamp_us=None), close().
- class BrvidReader(path) -- .header, frames() -> (timestamp_us, samples),
  gray_frames() -> (timestamp_us, 8-bit gray tone-mapped for the readers).
- write_video_v3(path, width, height, frame_rate, frames, **options).
- display_table(bit_depth, transfer), to_gray8(samples, channels,
  bit_depth, table) -- HDR/high-bit-depth to 8-bit gray.
- read_video() and probe() recognise all three versions; read_video() of a
  BRVID003 clip returns tone-mapped gray ``frames`` plus its colour fields.
- rate_from_fps(fps) -- A frames-per-second number as a frame_rate BRVID can
  store (used by every capture and import path).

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
Covered by tests: biometrics/tests/test_brvid3.py,
biometrics/tests/test_liveness.py,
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
- BRVID003: MAX_DIMENSION_V3 = 32768; MAX_FRAME_BYTES_V3 = 1 GiB per
  decoded frame; MAX_FRAME_COUNT_V3 = 10,000,000; frame records are
  timestamp (u64), payload length (u64), CRC-32 of the samples; 10/12-bit
  samples use two bytes with the unused top bits zero.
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
- BRVID003 cannot import H.264, HEVC, AV1, ProRes, MP4, MOV or MKV; footage
  must be converted to raw frames and written with BrvidWriter (KI-049).
  Reducing large HDR frames to gray is pure Python: seconds per 8K frame.
- BRVID001 is uncompressed and grayscale only. A file is the 24-byte header plus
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
        header_bytes = handle.read(max(V2_HEADER_STRUCT.size, V3_HEADER_STRUCT.size))
    if header_bytes[:8] == MAGIC_V3:
        return dict(_parse_v3_header(header_bytes), path=str(resolved),
                    file_size_bytes=resolved.stat().st_size, size_matches_header=None)
    header_bytes = header_bytes[:V2_HEADER_STRUCT.size]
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
    """Read and decode a BRVID file from disk. A BRVID003 clip is read frame
    by frame and returned with ``frames`` as 8-bit grayscale (tone-mapped)
    plus its colour and HDR header fields."""
    with open(path, "rb") as handle:
        magic = handle.read(8)
    if magic == MAGIC_V3:
        return _decode_v3_file(path)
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
    if data[:8] == MAGIC_V3:
        import os
        import tempfile
        handle, name = tempfile.mkstemp(suffix=".brvid")
        try:
            with os.fdopen(handle, "wb") as out:
                out.write(data)
            return _decode_v3_file(name)
        finally:
            os.remove(name)
    if data[:8] == MAGIC_V2:
        return _decode_v2(data)
    return _decode_v1(data)


# ---------------------------------------------------------------- BRVID003
# Colour, high bit depth, HDR, very large pictures, written and read one
# frame at a time so a 16K frame never needs the whole clip in memory.
MAGIC_V3 = b"BRVID003"
# magic, header_length, flags, width, height, frame_count, rate_num, rate_den,
# spectrum, bit_depth, channels, primaries, transfer, reserved,
# max_cll, max_fall, mastering_max_nits, mastering_min_ten_thousandths, header_crc32
V3_HEADER_STRUCT = struct.Struct(">8sHHIIIIIBBBBBBHHHII")
V3_FRAME_STRUCT = struct.Struct(">QQI")      # timestamp (us), payload length, CRC-32 of the samples
V3_FLAG_COMPRESSED = 0x0001
V3_FLAG_HDR_METADATA = 0x0002
V3_KNOWN_FLAGS = V3_FLAG_COMPRESSED | V3_FLAG_HDR_METADATA
V3_BIT_DEPTHS = (8, 10, 12, 16)
V3_CHANNELS = {1: "gray", 3: "rgb", 4: "rgba"}
PRIMARIES = ("unspecified", "bt709", "bt2020", "display_p3", "dci_p3")
TRANSFERS = ("sdr", "srgb", "linear", "pq", "hlg")
HDR_TRANSFERS = ("pq", "hlg")
MAX_DIMENSION_V3 = 32768
MAX_FRAME_BYTES_V3 = 1 << 30          # one decoded frame; a 16K (15360x8640) RGB 16-bit frame is ~760 MiB
MAX_FRAME_COUNT_V3 = 10_000_000
COMPRESS_CHUNK = 16 * 1024 * 1024


def _v3_frame_bytes(width, height, channels, bit_depth) -> int:
    return width * height * channels * (1 if bit_depth == 8 else 2)


def _check_v3_fields(width, height, frame_rate_terms, spectrum, bit_depth, channels, primaries, transfer):
    for value, name in ((width, "width"), (height, "height")):
        if isinstance(value, bool) or not isinstance(value, int) or not 0 < value <= MAX_DIMENSION_V3:
            raise VideoFormatError(f"{name} must be a whole number from 1 to {MAX_DIMENSION_V3}.")
    _rate_terms(frame_rate_terms)
    if spectrum not in SPECTRA:
        raise VideoFormatError(f"spectrum must be one of {SPECTRA}.")
    if bit_depth not in V3_BIT_DEPTHS:
        raise VideoFormatError(f"bit_depth must be one of {V3_BIT_DEPTHS}.")
    if channels not in V3_CHANNELS:
        raise VideoFormatError("channels must be 1 (gray), 3 (RGB) or 4 (RGBA).")
    if primaries not in PRIMARIES:
        raise VideoFormatError(f"primaries must be one of {PRIMARIES}.")
    if transfer not in TRANSFERS:
        raise VideoFormatError(f"transfer must be one of {TRANSFERS}.")
    if _v3_frame_bytes(width, height, channels, bit_depth) > MAX_FRAME_BYTES_V3:
        raise VideoFormatError("one frame of this size, colour and bit depth exceeds the 1 GiB frame ceiling.")


def _check_samples(frame: bytes, bit_depth: int, index: int) -> None:
    """10- and 12-bit samples are stored in two bytes; the unused top bits must be 0."""
    if bit_depth in (10, 12):
        limit = (1 << (bit_depth - 8)) - 1
        high = frame[0::2]
        if max(high) > limit:
            raise VideoFormatError(f"frame {index} has a sample above {(1 << bit_depth) - 1} for {bit_depth}-bit.")


class BrvidWriter:
    """Writes a BRVID003 file one frame at a time.

    Frames are flat bytes: rows top to bottom, pixels left to right,
    channels interleaved (R, G, B[, A]); 8-bit samples are one byte, 10-,
    12- and 16-bit samples two bytes big-endian. ``hdr`` may give
    ``max_cll``, ``max_fall``, ``mastering_max_nits`` (whole nits) and
    ``mastering_min_nits``. Use as a context manager or call close(); the
    frame count in the header is filled in on close."""

    def __init__(self, path, width, height, frame_rate, channels=3, bit_depth=8, primaries="bt709",
                 transfer="sdr", spectrum="visible", compress=True, hdr=None):
        _check_v3_fields(width, height, frame_rate, spectrum, bit_depth, channels, primaries, transfer)
        self.width, self.height, self.channels, self.bit_depth = width, height, channels, bit_depth
        self.frame_bytes = _v3_frame_bytes(width, height, channels, bit_depth)
        self.compress = compress
        self._rate = _rate_terms(frame_rate)
        self._meta = (SPECTRA.index(spectrum), bit_depth, channels, PRIMARIES.index(primaries),
                      TRANSFERS.index(transfer))
        hdr = dict(hdr or {})
        unknown = set(hdr) - {"max_cll", "max_fall", "mastering_max_nits", "mastering_min_nits"}
        if unknown:
            raise VideoFormatError(f"unknown HDR metadata: {sorted(unknown)}.")
        try:
            self._hdr = (int(hdr.get("max_cll", 0)), int(hdr.get("max_fall", 0)),
                         int(hdr.get("mastering_max_nits", 0)), int(round(float(hdr.get("mastering_min_nits", 0)) * 10000)))
        except (TypeError, ValueError) as exc:
            raise VideoFormatError("HDR metadata values must be numbers.") from exc
        if not all(0 <= v <= 65535 for v in self._hdr[:3]) or not 0 <= self._hdr[3] < 2 ** 32:
            raise VideoFormatError("HDR metadata values are out of range (nits up to 65535).")
        self._flags = (V3_FLAG_COMPRESSED if compress else 0) | (V3_FLAG_HDR_METADATA if hdr else 0)
        self.count, self._last_stamp = 0, -1
        self._handle = open(path, "wb")
        self._handle.write(self._header(0))

    def _header(self, count) -> bytes:
        fields = (MAGIC_V3, V3_HEADER_STRUCT.size, self._flags, self.width, self.height, count, *self._rate,
                  *self._meta, 0, *self._hdr)
        partial = V3_HEADER_STRUCT.pack(*fields, 0)[:-4]
        return partial + struct.pack(">I", zlib.crc32(partial))

    def add_frame(self, frame, timestamp_us=None) -> None:
        if self._handle is None:
            raise VideoFormatError("the writer is closed.")
        if not isinstance(frame, (bytes, bytearray, memoryview)):
            raise VideoFormatError(f"frame {self.count} is not bytes.")
        frame = bytes(frame)
        if len(frame) != self.frame_bytes:
            raise VideoFormatError(f"frame {self.count} has {len(frame)} bytes, expected {self.frame_bytes}.")
        _check_samples(frame, self.bit_depth, self.count)
        if self.count >= MAX_FRAME_COUNT_V3:
            raise VideoFormatError(f"frame count exceeds the supported maximum of {MAX_FRAME_COUNT_V3}.")
        if timestamp_us is None:
            num, den = self._rate
            timestamp_us = (self.count * 1_000_000 * den) // num
        if (isinstance(timestamp_us, bool) or not isinstance(timestamp_us, int) or timestamp_us <= self._last_stamp
                or (self.count == 0 and timestamp_us != 0) or timestamp_us >= 2 ** 64):
            raise VideoFormatError("timestamps must be whole microseconds, rising, from 0.")
        payload = frame
        if self.compress:
            packer = zlib.compressobj(6)
            payload = b"".join(packer.compress(frame[i:i + COMPRESS_CHUNK])
                               for i in range(0, len(frame), COMPRESS_CHUNK)) + packer.flush()
        self._handle.write(V3_FRAME_STRUCT.pack(timestamp_us, len(payload), zlib.crc32(frame)) + payload)
        self._last_stamp = timestamp_us
        self.count += 1

    def close(self) -> None:
        if self._handle is None:
            return
        handle, self._handle = self._handle, None
        try:
            if self.count:
                handle.seek(0)
                handle.write(self._header(self.count))
        finally:
            handle.close()
        if not self.count:
            raise VideoFormatError("at least one frame is required.")

    def __enter__(self):
        return self

    def __exit__(self, kind, value, trace):
        if kind is None:
            self.close()
        elif self._handle is not None:
            self._handle.close()
            self._handle = None


def _parse_v3_header(data: bytes) -> dict:
    if len(data) < V3_HEADER_STRUCT.size:
        raise VideoFormatError("data is too short to contain a valid BRVID003 header.")
    (magic, header_length, flags, width, height, frame_count, num, den, spectrum, bit_depth, channels,
     primaries, transfer, reserved, max_cll, max_fall, mastering_max, mastering_min, crc) = \
        V3_HEADER_STRUCT.unpack(data[:V3_HEADER_STRUCT.size])
    if magic != MAGIC_V3:
        raise VideoFormatError("not a BRVID003 container (bad magic).")
    if zlib.crc32(data[:V3_HEADER_STRUCT.size - 4]) != crc:
        raise VideoFormatError("BRVID003 header checksum does not match; the file is damaged.")
    if header_length != V3_HEADER_STRUCT.size:
        raise VideoFormatError(f"unsupported BRVID003 header length {header_length}.")
    if flags & ~V3_KNOWN_FLAGS or reserved:
        raise VideoFormatError("BRVID003 header uses flags this version does not know.")
    if not 0 < frame_count <= MAX_FRAME_COUNT_V3:
        raise VideoFormatError("frame_count must be positive and within the supported maximum "
                               "(0 means the file was not closed properly).")
    if spectrum >= len(SPECTRA) or primaries >= len(PRIMARIES) or transfer >= len(TRANSFERS):
        raise VideoFormatError("unknown spectrum, primaries or transfer code.")
    if not 0 < num <= MAX_RATE_TERM or not 0 < den <= MAX_RATE_TERM:
        raise VideoFormatError("frame rate terms must be positive and at most 1,000,000.")
    _check_v3_fields(width, height, (num, den), SPECTRA[spectrum], bit_depth, channels, PRIMARIES[primaries],
                     TRANSFERS[transfer])
    header = {"width": width, "height": height, "frame_count": frame_count, "frame_rate": _rate_value(num, den),
              "frame_rate_fraction": (num, den), "spectrum": SPECTRA[spectrum], "bit_depth": bit_depth,
              "channels": channels, "color": V3_CHANNELS[channels], "primaries": PRIMARIES[primaries],
              "transfer": TRANSFERS[transfer], "hdr": TRANSFERS[transfer] in HDR_TRANSFERS,
              "compressed": bool(flags & V3_FLAG_COMPRESSED), "timestamps": True, "version": 3}
    if flags & V3_FLAG_HDR_METADATA:
        header["hdr_metadata"] = {"max_cll": max_cll, "max_fall": max_fall, "mastering_max_nits": mastering_max,
                                  "mastering_min_nits": mastering_min / 10000}
    return header


class BrvidReader:
    """Reads a BRVID003 file one frame at a time: .header, then frames()
    yields (timestamp_us, samples) without loading the rest of the file.
    Every frame's length and checksum are checked as it is read."""

    def __init__(self, path):
        self._handle = open(path, "rb")
        try:
            self.header = _parse_v3_header(self._handle.read(V3_HEADER_STRUCT.size))
        except Exception:
            self._handle.close()
            raise
        h = self.header
        self.frame_bytes = _v3_frame_bytes(h["width"], h["height"], h["channels"], h["bit_depth"])

    def frames(self):
        handle, previous = self._handle, -1
        handle.seek(V3_HEADER_STRUCT.size)
        for index in range(self.header["frame_count"]):
            head = handle.read(V3_FRAME_STRUCT.size)
            if len(head) != V3_FRAME_STRUCT.size:
                raise VideoFormatError(f"frame {index} header is missing.")
            stamp, length, crc = V3_FRAME_STRUCT.unpack(head)
            if stamp <= previous or (index == 0 and stamp != 0):
                raise VideoFormatError("timestamps must rise from 0.")
            previous = stamp
            if self.header["compressed"]:
                samples = self._inflate(handle, length, index)
            else:
                if length != self.frame_bytes:
                    raise VideoFormatError(f"frame {index} has {length} bytes, expected {self.frame_bytes}.")
                samples = handle.read(length)
                if len(samples) != length:
                    raise VideoFormatError(f"frame {index} claims {length} bytes; the file ends sooner.")
            if zlib.crc32(samples) != crc:
                raise VideoFormatError(f"frame {index} checksum does not match; the file is damaged.")
            yield stamp, samples
        if handle.read(1):
            raise VideoFormatError("unexpected bytes after the last frame.")

    def _inflate(self, handle, length, index) -> bytes:
        inflater, out, left = zlib.decompressobj(), bytearray(), length
        try:
            while left:
                chunk = handle.read(min(left, COMPRESS_CHUNK))
                if not chunk:
                    raise VideoFormatError(f"frame {index} claims {length} bytes; the file ends sooner.")
                left -= len(chunk)
                out += inflater.decompress(chunk, self.frame_bytes + 1 - len(out))
                if len(out) > self.frame_bytes or inflater.unconsumed_tail:
                    raise VideoFormatError(f"frame {index} does not inflate to exactly {self.frame_bytes} bytes.")
        except zlib.error as exc:
            raise VideoFormatError(f"frame {index} is not valid compressed data: {exc}") from exc
        if len(out) != self.frame_bytes or not inflater.eof or inflater.unused_data:
            raise VideoFormatError(f"frame {index} does not inflate to exactly {self.frame_bytes} bytes.")
        return bytes(out)

    def gray_frames(self):
        """frames() reduced to 8-bit grayscale for the biometric readers;
        HDR (PQ, HLG) and linear light are tone-mapped to SDR first."""
        table = display_table(self.header["bit_depth"], self.header["transfer"])
        for stamp, samples in self.frames():
            yield stamp, to_gray8(samples, self.header["channels"], self.header["bit_depth"], table)

    def close(self):
        self._handle.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def display_table(bit_depth: int, transfer: str) -> bytes:
    """A lookup from every code value to an 8-bit SDR display value. PQ is
    decoded to nits (SMPTE ST 2084) and rolled off above 100 nits; HLG and
    linear are brought to SDR gamma. One table per clip, so per-pixel work
    is a lookup."""
    top = (1 << bit_depth) - 1
    m1, m2, c1, c2, c3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
    out = bytearray(top + 1)
    for code in range(top + 1):
        v = code / top
        if transfer == "pq":
            p = v ** (1 / m2)
            nits = 10000 * (max(p - c1, 0.0) / (c2 - c3 * p)) ** (1 / m1)
            x = nits / 100.0
            linear = x / (1 + x / 4) if x > 0 else 0.0   # soft roll-off; 100 nits -> 0.8
            display = min(1.0, linear) ** (1 / 2.4)
        elif transfer == "hlg":
            a, b, c = 0.17883277, 0.28466892, 0.55991073
            linear = v * v / 3 if v <= 0.5 else (2.718281828459045 ** ((v - c) / a) + b) / 12
            display = min(1.0, linear) ** (1 / 2.4)
        elif transfer == "linear":
            display = v ** (1 / 2.2)
        else:
            display = v
        out[code] = max(0, min(255, int(round(display * 255))))
    return bytes(out)


def to_gray8(samples: bytes, channels: int, bit_depth: int, table: bytes) -> bytes:
    """One frame of interleaved samples as 8-bit grayscale (Rec. 709 luma
    weights on display values; alpha ignored)."""
    if bit_depth == 8:
        values = samples if table == bytes(range(256)) else samples.translate(table)
    else:
        high, low = samples[0::2], samples[1::2]
        values = bytes(table[(h << 8) | l] for h, l in zip(high, low))
    if channels == 1:
        return bytes(values)
    r, g, b = values[0::channels], values[1::channels], values[2::channels]
    return bytes((54 * x + 183 * y + 19 * z) >> 8 for x, y, z in zip(r, g, b))


def write_video_v3(path, width, height, frame_rate, frames, **options) -> None:
    """Write a whole list of frames as BRVID003 (see BrvidWriter)."""
    stamps = options.pop("timestamps_us", None)
    try:
        with BrvidWriter(path, width, height, frame_rate, **options) as writer:
            for index, frame in enumerate(frames):
                writer.add_frame(frame, None if stamps is None else stamps[index])
    except VideoFormatError:
        try:
            Path(path).unlink()
        except OSError:
            pass
        raise


def _decode_v3_file(path) -> dict:
    with BrvidReader(path) as reader:
        h = reader.header
        if h["width"] * h["height"] * h["frame_count"] > MAX_BODY_BYTES:
            raise VideoFormatError("this clip is too large to load whole; read it frame by frame with "
                                   "BrvidReader.")
        frames, stamps = [], []
        for stamp, gray in reader.gray_frames():
            stamps.append(stamp)
            frames.append(gray)
    return dict(h, frames=frames, timestamps_us=stamps)
