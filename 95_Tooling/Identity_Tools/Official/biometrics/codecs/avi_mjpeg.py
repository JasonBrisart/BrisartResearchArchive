"""
File: biometrics/codecs/avi_mjpeg.py

Purpose
-------
Reads Motion-JPEG AVI files: the video format many IP cameras, dashcams,
document cameras, microscope cameras and older digital cameras record, in
which every frame is an ordinary JPEG. The RIFF container is walked here and
each frame is decoded by biometrics/codecs/jpeg.py, so a lab's recordings can
become BRVID002 clips with no outside program.

Public interface:
- class AviFormatError(ValueError) -- The file is not a readable MJPEG AVI.
- read_info(path) -- ``{"width", "height", "frame_rate", "frame_count",
  "codec"}`` without decoding any frame.
- read_frames(path, indices=None, max_pixels=...) -- Decode the frames at
  ``indices`` (all when None) to ``[{"width", "height", "pixels"}, ...]``.
- with_standard_tables(data) -- A JPEG frame with the standard Huffman
  tables inserted when it carries none (the usual MJPEG shortcut).
- STANDARD_DHT -- Those tables (ITU-T T.81 Annex K.3) as a DHT segment.

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.jpeg. Standard library: struct.
Imported by: biometrics/app.py (``import-video``).
Covered by tests: biometrics/tests/test_avi_mjpeg.py.

Settings / parameters
---------------------
- MAX_FILE_BYTES = 4 GiB -- Larger files are refused before reading.
- MAX_FRAMES = 1,000,000 -- Most frame chunks indexed.
- MAX_FRAME_BYTES = 16 MiB -- Largest single frame.
- MJPEG_CODES -- FourCC codes accepted as Motion-JPEG.

Edge cases
----------
- The first video stream is used; audio and other streams are skipped.
- A zero-length frame chunk (a dropped or repeated frame) repeats the frame
  before it; a file that starts with one is refused.
- Frames without Huffman tables get the standard ones.
- Chunks inside ``rec `` lists are found; odd-sized chunks are padded as RIFF requires.
- H.264, MPEG-4, DV and other codecs are refused with their FourCC named.

Known limitations
-----------------
- OpenDML extension segments (``AVIX``, files past 1 GiB from some
  recorders) are not read; frames in the first segment are.
- Decoding is pure Python: about 1.4 s for a 640x480 frame at full size, so
  reduce with ``max_pixels`` and take only the frames needed.

Examples
--------
::

    from biometrics.codecs import avi_mjpeg
    info = avi_mjpeg.read_info("walk.avi")
    frames = avi_mjpeg.read_frames("walk.avi", indices=range(0, info["frame_count"], 3))
"""

import struct

from biometrics.codecs import jpeg

MAX_FILE_BYTES = 4 * 1024 ** 3
MAX_FRAMES = 1_000_000
MAX_FRAME_BYTES = 16 * 1024 * 1024
MJPEG_CODES = (b"MJPG", b"mjpg", b"AVRn", b"dmb1", b"LJPG", b"jpeg", b"JPEG")

# The four Huffman tables of ITU-T T.81 Annex K.3 as one DHT segment. Many
# MJPEG recorders leave Huffman tables out of every frame and expect these
# (the AVI1 convention), so a frame without its own DHT gets them inserted.
STANDARD_DHT = bytes.fromhex(
    "ffc401a20000010501010101010100000000000000000102030405060708090a0b100002010303020403050504040000"
    "017d01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a2526"
    "2728292a3435363738393a434445464748494a535455565758595a636465666768696a737475767778797a8384858687"
    "88898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9da"
    "e1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9fa0100030101010101010101010000000000000102030405060708090a"
    "0b1100020102040403040705040400010277000102031104052131061241510761711322328108144291a1b1c1092333"
    "52f0156272d10a162434e125f11718191a262728292a35363738393a434445464748494a535455565758595a63646566"
    "6768696a737475767778797a82838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9ba"
    "c2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae2e3e4e5e6e7e8e9eaf2f3f4f5f6f7f8f9fa"
)


class AviFormatError(ValueError):
    """Raised when a file is not a readable Motion-JPEG AVI."""


def _chunks(handle, start: int, end: int):
    """(fourcc, data_offset, size, list_type) for each chunk between start and end."""
    pos = start
    while pos + 8 <= end:
        handle.seek(pos)
        head = handle.read(8)
        if len(head) < 8:
            return
        fourcc, size = head[:4], struct.unpack("<I", head[4:])[0]
        if pos + 8 + size > end:
            if fourcc in (b"LIST", b"RIFF"):
                raise AviFormatError("a list runs past the end of the file; the file is cut short.")
            size = end - pos - 8          # a recorder stopped mid-chunk: take what is there
        list_type = None
        if fourcc in (b"LIST", b"RIFF"):
            if size < 4:
                raise AviFormatError("an empty list header.")
            list_type = handle.read(4)
        yield fourcc, pos + 8, size, list_type
        pos += 8 + size + (size & 1)


def _scan(path) -> dict:
    try:
        handle = open(path, "rb")
    except OSError as exc:
        raise AviFormatError(f"cannot open {path}: {exc}") from exc
    with handle:
        handle.seek(0, 2)
        file_size = handle.tell()
        if file_size > MAX_FILE_BYTES:
            raise AviFormatError("the file is larger than 4 GiB.")
        handle.seek(0)
        head = handle.read(12)
        if len(head) < 12 or head[:4] != b"RIFF" or head[8:12] != b"AVI ":
            raise AviFormatError("not an AVI file (no RIFF AVI header).")
        riff_end = min(file_size, 8 + struct.unpack("<I", head[4:8])[0])
        info = {"width": None, "height": None, "rate": None, "scale": None, "codec": None, "stream": None}
        movi = None
        stream_index = 0
        for fourcc, offset, size, list_type in _chunks(handle, 12, riff_end):
            if fourcc == b"LIST" and list_type == b"hdrl":
                for f2, o2, s2, t2 in _chunks(handle, offset + 4, offset + size):
                    if f2 == b"avih" and s2 >= 40:
                        handle.seek(o2)
                        avih = handle.read(40)
                        info["width"], info["height"] = struct.unpack("<II", avih[32:40])
                    if f2 == b"LIST" and t2 == b"strl":
                        strh = strf = None
                        for f3, o3, s3, _t3 in _chunks(handle, o2 + 4, o2 + s2):
                            handle.seek(o3)
                            if f3 == b"strh" and s3 >= 32:
                                strh = handle.read(32)
                            elif f3 == b"strf" and s3 >= 20:
                                strf = handle.read(20)
                        if strh is not None and strh[:4] == b"vids" and info["stream"] is None:
                            info["stream"] = stream_index
                            info["scale"], info["rate"] = struct.unpack("<II", strh[20:28])
                            codec = strf[16:20] if strf is not None else strh[4:8]
                            info["codec"] = codec
                            if strf is not None:
                                w, h = struct.unpack("<ii", strf[4:12])
                                info["width"], info["height"] = w, abs(h)
                        stream_index += 1
            elif fourcc == b"LIST" and list_type == b"movi" and movi is None:
                movi = (offset + 4, offset + size)
        if info["stream"] is None:
            raise AviFormatError("the AVI has no video stream.")
        if info["codec"] not in MJPEG_CODES:
            name = info["codec"].decode("latin-1", "replace") if info["codec"] else "unknown"
            raise AviFormatError(f"the video is {name!r}, not Motion-JPEG; only MJPEG AVI files are read.")
        if not info["scale"] or not info["rate"]:
            raise AviFormatError("the video stream has no frame rate.")
        if movi is None:
            raise AviFormatError("the AVI has no frame data (no movi list).")
        wanted = (f"{info['stream']:02d}dc".encode(), f"{info['stream']:02d}db".encode())
        frames = []

        def walk(start, end):
            for f4, o4, s4, t4 in _chunks(handle, start, end):
                if f4 == b"LIST" and t4 == b"rec ":
                    walk(o4 + 4, o4 + s4)
                elif f4 in wanted:
                    if s4 > MAX_FRAME_BYTES:
                        raise AviFormatError("a frame is larger than 16 MiB.")
                    frames.append((o4, s4))
                    if len(frames) > MAX_FRAMES:
                        raise AviFormatError("the AVI has more than 1,000,000 frames.")

        walk(*movi)
        if not frames:
            raise AviFormatError("the AVI's video stream has no frames.")
        return {"width": info["width"], "height": info["height"], "frame_rate": info["rate"] / info["scale"],
                "codec": info["codec"].decode("latin-1"), "frames": frames}


def with_standard_tables(data: bytes) -> bytes:
    """``data`` with STANDARD_DHT inserted after SOI if no DHT comes before the first scan."""
    if not data.startswith(b"\xff\xd8"):
        return data
    pos = 2
    while pos + 4 <= len(data) and data[pos] == 0xFF:
        marker = data[pos + 1]
        if marker == 0xC4:
            return data
        if marker == 0xDA:
            return data[:2] + STANDARD_DHT + data[2:]
        pos += 2 + int.from_bytes(data[pos + 2:pos + 4], "big")
    return data


def read_info(path) -> dict:
    """Size, frame rate, frame count and codec of an MJPEG AVI."""
    scan = _scan(path)
    return {"width": scan["width"], "height": scan["height"], "frame_rate": scan["frame_rate"],
            "frame_count": len(scan["frames"]), "codec": scan["codec"]}


def read_frames(path, indices=None, max_pixels: int = jpeg.MAX_OUTPUT_PIXELS) -> list:
    """Decode the frames at ``indices`` (every frame when None) to grayscale."""
    scan = _scan(path)
    count = len(scan["frames"])
    chosen = list(range(count)) if indices is None else [int(i) for i in indices]
    if any(not 0 <= i < count for i in chosen):
        raise AviFormatError(f"frame indices must be 0 to {count - 1}.")
    out, cache = [], {}
    with open(path, "rb") as handle:
        for index in chosen:
            source = index
            while source >= 0 and scan["frames"][source][1] == 0:
                source -= 1               # an empty chunk repeats the frame before it
            if source < 0:
                raise AviFormatError("the AVI starts with an empty frame.")
            if source not in cache:
                offset, size = scan["frames"][source]
                handle.seek(offset)
                data = with_standard_tables(handle.read(size))
                try:
                    cache = {source: jpeg.decode(data, max_pixels=max_pixels)}
                except ValueError as exc:
                    raise AviFormatError(f"frame {source} is not a readable JPEG: {exc}") from exc
            frame = cache[source]
            out.append({"width": frame["width"], "height": frame["height"], "pixels": frame["pixels"]})
    return out
