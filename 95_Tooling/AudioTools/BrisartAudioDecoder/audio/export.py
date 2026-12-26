"""
Brisart Audio Decoder — writing decoded audio to WAV.

Purpose:
    Saves decoded mono audio as a standard 16-bit PCM WAV file, optionally with
    the source's tags, so any decoded MP3, FLAC or AIFF can be opened by tools
    that only understand WAV.

Communication / relationships:
    Called by cli.py (`decode`). Tag names come from audio/tags.py
    (RIFF_INFO_KEYS), so a file written here reads back with the same tags
    through audio/source.py. Other Brisart programs use it to write test audio.

Settings / parameters:
    samples — floats in [-1, 1]; values outside are clipped to full scale.
    rate — sample rate in Hz. tags — optional dict using the normalised keys
    (title, artist, album, date, track, comment, genre).

Edge cases:
    An empty sample list writes a valid, empty WAV. Odd-length tag text is
    padded as RIFF requires. Writing is atomic (temp file, then rename).

Known limitations:
    Mono 16-bit PCM only.

Examples:
    write_wav("out.wav", samples, 22050, {"title": "Interview"})
"""

import array
import os
import struct
import sys

from audio.tags import RIFF_INFO_KEYS

_INFO_IDS = {}
for _id, _key in RIFF_INFO_KEYS.items():
    _INFO_IDS.setdefault(_key, _id)


def _chunk(name, body):
    return name + struct.pack("<I", len(body)) + body + (b"\x00" if len(body) & 1 else b"")


def write_wav(path, samples, rate, tags=None):
    data = array.array("h", (int(round(max(-1.0, min(1.0, v)) * 32767)) for v in samples))
    if sys.byteorder == "big":
        data.byteswap()
    chunks = _chunk(b"fmt ", struct.pack("<HHIIHH", 1, 1, rate, rate * 2, 2, 16))
    if tags:
        info = b"".join(_chunk(_INFO_IDS[key].encode("ascii"), str(value).encode("utf-8") + b"\x00")
                        for key, value in tags.items() if key in _INFO_IDS)
        if info:
            chunks += _chunk(b"LIST", b"INFO" + info)
    chunks += _chunk(b"data", data.tobytes())
    temporary = path + ".tmp"
    with open(temporary, "wb") as handle:
        handle.write(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)
    os.replace(temporary, path)
