"""
Brisart Audio Decoder — shared test helpers.

Purpose:
    Puts the project root on sys.path and writes test audio in pure Python:
    WAV and AIFF writers for every sample format the readers support
    (audio/export.py only writes 16-bit mono, which is all the product needs).

Communication / relationships:
    Imported first by every tests/test_*.py module.

Settings / parameters:
    ROOT — project root (parent of tests/).

Edge cases:
    write_wav accepts floats (scaled to the sample width) or ready integers.

Known limitations:
    Writers cover the formats under test, not every WAV/AIFF variant.

Examples:
    write_wav(path, [0.5, -0.5], channels=2, rate=8000, width=3)
"""

import math
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

def _riff_chunk(name, body):
    return name + struct.pack("<I", len(body)) + body + (b"\x00" if len(body) & 1 else b"")


def write_wav(path, samples, channels=1, rate=16000, width=2, kind="pcm", info=None):
    """samples: interleaved floats in [-1, 1] (or ints for width 2 when already integers)."""
    if kind == "float":
        data = struct.pack(f"<{len(samples)}f", *samples)
        tag, bits = 3, 32
    elif kind == "ulaw":
        data = bytes(samples)
        tag, bits, width = 7, 8, 1
    else:
        tag, bits = 1, 8 * width
        ints = [v if isinstance(v, int) else int(round(max(-1.0, min(1.0, v)) * (2 ** (bits - 1) - 1)))
                for v in samples]
        if width == 1:
            data = bytes(v + 128 for v in ints)
        elif width == 2:
            data = struct.pack(f"<{len(ints)}h", *ints)
        elif width == 3:
            data = b"".join(struct.pack("<i", v)[:3] for v in ints)
        else:
            data = struct.pack(f"<{len(ints)}i", *ints)
    block = channels * (bits // 8 if kind != "ulaw" else 1)
    fmt = struct.pack("<HHIIHH", tag, channels, rate, rate * block, block, bits)
    chunks = _riff_chunk(b"fmt ", fmt)
    if info:
        body = b"INFO" + b"".join(_riff_chunk(k.encode(), v.encode() + b"\x00") for k, v in info.items())
        chunks += _riff_chunk(b"LIST", body)
    chunks += _riff_chunk(b"data", data)
    with open(path, "wb") as handle:
        handle.write(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)


def _extended(value):
    exponent = int(math.floor(math.log2(value)))
    mantissa = int(value * 2 ** (63 - exponent))
    return struct.pack(">HQ", exponent + 16383, mantissa)


def write_aiff(path, samples, channels=1, rate=16000, width=2, name=None):
    bits = 8 * width
    ints = [int(round(max(-1.0, min(1.0, v)) * (2 ** (bits - 1) - 1))) for v in samples]
    if width == 2:
        data = struct.pack(f">{len(ints)}h", *ints)
    else:
        data = b"".join(struct.pack(">i", v)[1:] for v in ints)
    comm = struct.pack(">hIh", channels, len(ints) // channels, bits) + _extended(rate)
    body = b"AIFF" + b"COMM" + struct.pack(">I", len(comm)) + comm
    if name:
        text = name.encode() + (b"\x00" if len(name) & 1 else b"")
        body += b"NAME" + struct.pack(">I", len(name)) + text
    ssnd = struct.pack(">II", 0, 0) + data
    body += b"SSND" + struct.pack(">I", len(ssnd)) + ssnd
    with open(path, "wb") as handle:
        handle.write(b"FORM" + struct.pack(">I", len(body)) + body)
