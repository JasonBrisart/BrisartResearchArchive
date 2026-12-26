"""
Brisart File Organizer — shared test helpers.

Purpose:
    Puts the project root on sys.path, links the required Brisart programs
    through cli.py, and builds test audio in pure Python:
    WAV and AIFF writers for every sample format the readers support, and
    synthetic "voices" — vowel-like harmonic sounds with a speaker-specific
    pitch and vocal-tract scale — so voice recognition can be tested without
    recordings or external tools.

Communication / relationships:
    Imported first by every tests/test_*.py module.

Settings / parameters:
    ROOT — project root (parent of tests/).
    VOWELS — first three formant frequencies of five vowels. A synthetic speaker
    glides between random blends of them, scaled by `tract`, with pitch
    contours around `f0`.

Edge cases:
    synth_voice() is deterministic for a given seed.

Known limitations:
    Synthetic voices are far simpler than real speech; they test the
    machinery, not real-world recognition accuracy.

Examples:
    write_wav(path, synth_voice(110, 1.0, 12, seed=1), rate=8000)
"""

import math
import os
import random
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import cli  # noqa: E402,F401  (links Brisart Audio Decoder and Brisart Audio Analyzer)

VOWELS = ((730, 1090, 2440), (270, 2290, 3010), (300, 870, 2240), (530, 1840, 2480), (570, 840, 2410))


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


def _cycle(rate, pitch, formants):
    period = max(2, int(round(rate / pitch)))
    top = int((rate / 2 - 200) * period / rate)
    harmonics = [(k, sum(1 / (1 + ((k * rate / period - f) / 90) ** 2) for f in formants)) for k in range(1, top)]
    cycle = [sum(a * math.sin(2 * math.pi * k * i / period) for k, a in harmonics) for i in range(period)]
    peak = max(abs(v) for v in cycle) or 1.0
    return [v / peak for v in cycle]


def synth_voice(f0, tract, seconds, rate=8000, seed=0, level=0.3):
    """Speech-like sound from one 'speaker': syllables gliding between random
    vowel blends, pitch contours around f0, formants scaled by `tract`, a little
    breath noise, and short pauses. Deterministic for a given seed."""
    rnd = random.Random(seed)
    piece = int(0.04 * rate)
    out = []
    previous = [f * tract for f in rnd.choice(VOWELS)]
    while len(out) < seconds * rate:
        a, b = rnd.sample(VOWELS, 2)
        mix = rnd.random()
        target = [(mix * x + (1 - mix) * y) * tract for x, y in zip(a, b)]
        start_pitch, end_pitch = f0 * rnd.uniform(0.85, 1.15), f0 * rnd.uniform(0.85, 1.15)
        pieces = rnd.randint(5, 9)
        total = pieces * piece
        for p in range(pieces):
            t = p / (pieces - 1)
            formants = [u + (v - u) * min(1.0, 2 * t) for u, v in zip(previous, target)]
            cycle = _cycle(rate, start_pitch + (end_pitch - start_pitch) * t, formants)
            for i in range(piece):
                n = p * piece + i
                envelope = math.sin(math.pi * n / total)
                out.append(level * (envelope * cycle[i % len(cycle)] + 0.02 * rnd.uniform(-1, 1)))
        previous = target
        out.extend(level * 0.01 * rnd.uniform(-1, 1) for _ in range(int(rnd.uniform(0.03, 0.12) * rate)))
    return out[: int(seconds * rate)]


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def srt(lines, seconds_each=10):
    blocks = []
    for index, line in enumerate(lines):
        start, end = index * seconds_each, (index + 1) * seconds_each
        stamp = lambda s: f"00:{s // 60:02d}:{s % 60:02d},000"
        blocks.append(f"{index + 1}\n{stamp(start)} --> {stamp(end)}\n{line}\n")
    return "\n".join(blocks)
