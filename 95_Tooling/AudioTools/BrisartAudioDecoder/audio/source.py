"""
Brisart Audio Decoder — opening any audio file.

Purpose:
    One entry point for every audio format: recognises the file from its first
    bytes (not just its extension), opens the matching pure-Python decoder, and
    turns formats that cannot be decoded into one clear error that says what
    to do about it.

Communication / relationships:
    Dispatches to audio/mp3.py, audio/flac.py and audio/pcm.py. Called by
    cli.py, and by other Brisart programs (Brisart Audio Analyzer listens
    through it; Brisart File Organizer uses AUDIO_EXTENSIONS when scanning).

Settings / parameters:
    DECODABLE — extensions with a decoder (MP3, WAV, FLAC, AIFF).
    RECOGNISED — formats that are found and listed but cannot be decoded
    (AAC/M4A, Ogg Vorbis/Opus, WMA, MP2, WebM, MKA).
    Every source exposes: format, rate, channels, tags, duration, damaged_frames,
    output_rate(bandwidth), spans(span, period, bandwidth) and close().

Edge cases:
    A file whose content disagrees with its extension (a WAV named .mp3) is
    opened by content. Empty and unreadable files raise AudioError.

Known limitations:
    AAC (.m4a), Ogg Vorbis/Opus and WMA need decoders far larger than the rest
    of this project combined and are not supported; they are reported so they
    can be converted.

Examples:
    source = open_audio("ep01.mp3")
    for start, samples in source.spans(15, 60, bandwidth=8000):
        ...
    source.close()
"""

import os

from audio.flac import FlacError, FlacSource
from audio.mp3 import Mp3Error, Mp3Source
from audio.pcm import PcmError, PcmSource
from audio.tags import id3v2_size

DECODABLE = frozenset({".mp3", ".wav", ".wave", ".flac", ".aif", ".aiff", ".aifc"})
RECOGNISED = frozenset({".m4a", ".m4b", ".aac", ".mp4", ".ogg", ".oga", ".opus", ".wma", ".mp2", ".webm", ".mka"})
AUDIO_EXTENSIONS = DECODABLE | RECOGNISED
CONVERT_HINT = "convert it to MP3, FLAC or WAV to include it"


class AudioError(Exception):
    """Raised when a file cannot be opened as audio."""


def _kind(head):
    tag = id3v2_size(head) if head[:3] == b"ID3" else 0
    body = head[tag:tag + 12] if tag < len(head) else b""
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return "pcm"
    if head[:4] == b"FORM" and head[8:12] in (b"AIFF", b"AIFC"):
        return "pcm"
    if head[:4] == b"fLaC" or body[:4] == b"fLaC":
        return "flac"
    if head[:4] == b"OggS":
        return "Ogg (Vorbis/Opus)"
    if head[4:8] == b"ftyp":
        return "AAC/M4A"
    if head[:4] == b"\x30\x26\xb2\x75":
        return "WMA"
    if head[:4] == b"\x1a\x45\xdf\xa3":
        return "WebM/Matroska"
    if tag or (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0):
        return "mp3"
    return None


def open_audio(path):
    try:
        with open(path, "rb") as handle:
            head = handle.read(1 << 16)
            if head[:3] == b"ID3":
                size = id3v2_size(head)
                if size > len(head) - 16:
                    handle.seek(size)
                    kind = "flac" if handle.read(4) == b"fLaC" else "mp3"
                else:
                    kind = _kind(head)
            else:
                kind = _kind(head)
    except OSError as exc:
        raise AudioError(f"cannot read the file ({exc.strerror or exc})") from None
    if not head:
        raise AudioError("the file is empty")
    if kind is None:
        kind = {".mp3": "mp3", ".flac": "flac"}.get(os.path.splitext(path)[1].lower(), "pcm")
    try:
        if kind == "mp3":
            return Mp3Source.open(path)
        if kind == "flac":
            return FlacSource.open(path)
        if kind == "pcm":
            return PcmSource.open(path)
    except (Mp3Error, FlacError, PcmError) as exc:
        raise AudioError(str(exc)) from None
    raise AudioError(f"{kind} audio has no pure-Python decoder here; {CONVERT_HINT}")
