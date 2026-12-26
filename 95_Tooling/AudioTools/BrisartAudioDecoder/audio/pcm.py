"""
Brisart Audio Decoder — WAV and AIFF readers.

Purpose:
    Reads uncompressed WAV (RIFF) and AIFF/AIFF-C files in pure Python and
    yields mono floating-point audio, seeking straight to each listening span
    so sampled listening reads only the parts it needs. Also reads the titles
    and comments stored in RIFF INFO, AIFF text chunks and embedded ID3 chunks.

Communication / relationships:
    Opened through audio/source.py. Tag parsing from audio/tags.py.
    to_mono() converts raw PCM bytes for PcmSource only.

Settings / parameters:
    WAV: PCM 8/16/24/32-bit, IEEE float 32/64-bit, WAVE_FORMAT_EXTENSIBLE with a
    PCM or float subformat, and G.711 µ-law / A-law.
    AIFF: big-endian PCM 8/16/24/32-bit; AIFF-C "NONE", "sowt" (little-endian),
    "fl32" and "fl64".
    READ_SECONDS — largest piece read from disk at once (10 s).

Edge cases:
    Data chunks whose declared size runs past the end of the file (recorders
    that crashed or never finalised the header) are clamped to the real file
    size. Odd-sized chunks honour the RIFF pad byte. Multichannel audio is
    averaged to mono. 8-bit WAV is unsigned and 8-bit AIFF signed, as their
    specifications require.

Known limitations:
    Compressed WAV formats other than µ-law/A-law (ADPCM, MP3-in-WAV) and RF64
    files over 4 GB are rejected with a clear error.

Examples:
    source = PcmSource.open("ep03.wav")
    for start, samples in source.spans(15, 60):
        ...
"""

import array
import math
import struct
import sys
from operator import add

from audio.tags import RIFF_INFO_KEYS, read_id3

READ_SECONDS = 10


class PcmError(Exception):
    """Raised when a WAV/AIFF file cannot be read."""


def _g711_table(alaw):
    table = []
    for byte in range(256):
        if alaw:
            v = byte ^ 0x55
            exponent, mantissa = (v >> 4) & 7, v & 15
            magnitude = (mantissa << 4) + 8 if exponent == 0 else ((mantissa << 4) + 0x108) << (exponent - 1)
            table.append((magnitude if v & 0x80 else -magnitude) / 32768)
        else:
            v = ~byte & 0xFF
            exponent, mantissa = (v >> 4) & 7, v & 15
            magnitude = (((mantissa << 3) + 0x84) << exponent) - 0x84
            table.append((-magnitude if v & 0x80 else magnitude) / 32768)
    return table


G711 = {"alaw": _g711_table(True), "ulaw": _g711_table(False)}


def to_mono(raw, width, channels, kind, big_endian=False):
    """Convert interleaved PCM bytes to a list of mono floats in [-1, 1]."""
    frame = width * channels
    raw = raw[: len(raw) - len(raw) % frame]
    swap = big_endian != (sys.byteorder == "big")
    if kind in G711:
        table = G711[kind]
        values = [table[b] for b in raw]
        scale = 1.0
    elif kind == "float":
        values = array.array("f" if width == 4 else "d")
        values.frombytes(raw)
        if swap:
            values.byteswap()
        scale = 1.0
    elif width == 1:
        values = array.array("b" if kind == "signed8" else "B", raw)
        if kind != "signed8":
            values = [v - 128 for v in values]
        scale = 1 / 128
    elif width == 2:
        values = array.array("h")
        values.frombytes(raw)
        if swap:
            values.byteswap()
        scale = 1 / 32768
    elif width == 3:
        wide = bytearray(len(raw) // 3 * 4)
        if big_endian:
            wide[3::4], wide[2::4], wide[1::4] = raw[0::3], raw[1::3], raw[2::3]
        else:
            wide[1::4], wide[2::4], wide[3::4] = raw[0::3], raw[1::3], raw[2::3]
        values = array.array("i")
        values.frombytes(bytes(wide))
        if sys.byteorder == "big":
            values.byteswap()
        scale = 1 / 2147483648
    elif width == 4:
        values = array.array("i")
        values.frombytes(raw)
        if swap:
            values.byteswap()
        scale = 1 / 2147483648
    else:
        raise PcmError(f"{8 * width}-bit samples are not supported")
    if channels == 1:
        return [v * scale for v in values]
    if channels == 2:
        scale *= 0.5
        return [v * scale for v in map(add, values[0::2], values[1::2])]
    scale /= channels
    return [sum(frame) * scale for frame in zip(*(values[c::channels] for c in range(channels)))]


def _extended(data):
    exponent = ((data[0] & 0x7F) << 8) | data[1]
    mantissa = int.from_bytes(data[2:10], "big")
    if not mantissa:
        return 0.0
    value = mantissa * 2.0 ** (exponent - 16383 - 63)
    return -value if data[0] & 0x80 else value


class PcmSource:
    def __init__(self, path, fmt, rate, channels, width, kind, big_endian, offset, size, tags):
        self.path, self.format = path, fmt
        self.rate, self.channels, self.width, self.kind, self.big_endian = rate, channels, width, kind, big_endian
        self.offset, self.frames = offset, size // (width * channels)
        self.tags = tags
        self.damaged_frames = 0
        self.duration = self.frames / rate

    @classmethod
    def open(cls, path):
        with open(path, "rb") as handle:
            head = handle.read(12)
            handle.seek(0, 2)
            file_size = handle.tell()
            if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
                return cls._open_wav(path, handle, file_size)
            if head[:4] == b"FORM" and head[8:12] in (b"AIFF", b"AIFC"):
                return cls._open_aiff(path, handle, file_size, head[8:12] == b"AIFC")
        raise PcmError("not a WAV or AIFF file")

    @staticmethod
    def _chunks(handle, start, file_size, big_endian):
        pos = start
        while pos + 8 <= file_size:
            handle.seek(pos)
            header = handle.read(8)
            name = header[:4]
            size = int.from_bytes(header[4:8], "big" if big_endian else "little")
            yield name, pos + 8, min(size, file_size - pos - 8)
            pos += 8 + size + (size & 1)

    @classmethod
    def _open_wav(cls, path, handle, file_size):
        fmt = data = None
        tags = {}
        for name, start, size in cls._chunks(handle, 12, file_size, False):
            handle.seek(start)
            if name == b"fmt ":
                fmt = handle.read(min(size, 64))
            elif name == b"data":
                data = (start, size)
            elif name == b"LIST":
                body = handle.read(min(size, 65536))
                if body[:4] == b"INFO":
                    pos = 4
                    while pos + 8 <= len(body):
                        key, length = body[pos:pos + 4].decode("latin-1"), int.from_bytes(body[pos + 4:pos + 8], "little")
                        value = body[pos + 8:pos + 8 + length].split(b"\x00")[0].decode("utf-8", "replace").strip()
                        if key in RIFF_INFO_KEYS and value:
                            tags.setdefault(RIFF_INFO_KEYS[key], value)
                        pos += 8 + length + (length & 1)
            elif name in (b"id3 ", b"ID3 "):
                tags.update(read_id3(handle.read(min(size, 1 << 20))))
        if fmt is None or data is None:
            raise PcmError("WAV file has no fmt or data chunk")
        tag, channels, rate = struct.unpack_from("<HHI", fmt, 0)
        bits = struct.unpack_from("<H", fmt, 14)[0]
        if tag == 0xFFFE and len(fmt) >= 26:
            tag = struct.unpack_from("<H", fmt, 24)[0]
        kinds = {1: "pcm", 3: "float", 6: "alaw", 7: "ulaw"}
        if tag not in kinds:
            raise PcmError(f"compressed WAV (format 0x{tag:04x}) is not supported; only PCM, float, µ-law and A-law")
        width = 1 if tag in (6, 7) else (bits + 7) // 8
        if not channels or not rate or width not in (1, 2, 3, 4, 8) or (tag == 3 and width not in (4, 8)):
            raise PcmError(f"unsupported WAV layout ({bits}-bit, {channels} channels)")
        return cls(path, "WAV", rate, channels, width, kinds[tag], False, data[0], data[1], tags)

    @classmethod
    def _open_aiff(cls, path, handle, file_size, compressed):
        comm = ssnd = None
        tags = {}
        text_keys = {b"NAME": "title", b"AUTH": "artist", b"ANNO": "comment"}
        for name, start, size in cls._chunks(handle, 12, file_size, True):
            handle.seek(start)
            if name == b"COMM":
                comm = handle.read(min(size, 64))
            elif name == b"SSND":
                offset = int.from_bytes(handle.read(4), "big")
                ssnd = (start + 8 + offset, size - 8 - offset)
            elif name in text_keys:
                value = handle.read(min(size, 4096)).split(b"\x00")[0].decode("latin-1").strip()
                if value:
                    tags.setdefault(text_keys[name], value)
            elif name == b"ID3 ":
                tags.update(read_id3(handle.read(min(size, 1 << 20))))
        if comm is None or ssnd is None:
            raise PcmError("AIFF file has no COMM or SSND chunk")
        channels, _, bits = struct.unpack_from(">HIH", comm, 0)
        rate = int(round(_extended(comm[8:18])))
        kind, big_endian, width = "signed8" if bits <= 8 else "pcm", True, (bits + 7) // 8
        if compressed:
            codec = comm[18:22]
            if codec == b"sowt":
                big_endian = False
            elif codec in (b"fl32", b"FL32"):
                kind, width = "float", 4
            elif codec in (b"fl64", b"FL64"):
                kind, width = "float", 8
            elif codec != b"NONE":
                raise PcmError(f"compressed AIFF-C ({codec.decode('latin-1')}) is not supported")
        if not channels or not rate or width not in (1, 2, 3, 4, 8):
            raise PcmError(f"unsupported AIFF layout ({bits}-bit, {channels} channels)")
        return cls(path, "AIFF", rate, channels, width, kind, big_endian, ssnd[0], ssnd[1], tags)

    def output_rate(self, bandwidth=None):
        return self.rate

    def close(self):
        pass

    def spans(self, span, period, bandwidth=None):
        frame_bytes = self.width * self.channels
        total = self.frames / self.rate
        starts = [0.0] if span >= period else [i * period for i in range(int(math.ceil(total / period)))]
        length = total if span >= period else span
        with open(self.path, "rb") as handle:
            for start in starts:
                first = int(start * self.rate)
                last = min(self.frames, int((start + length) * self.rate))
                samples = []
                position = first
                while position < last:
                    count = min(last - position, READ_SECONDS * self.rate)
                    handle.seek(self.offset + position * frame_bytes)
                    raw = handle.read(count * frame_bytes)
                    if not raw:
                        break
                    samples.extend(to_mono(raw, self.width, self.channels, self.kind, self.big_endian))
                    position += count
                if samples:
                    yield start, samples
