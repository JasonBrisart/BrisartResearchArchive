"""
Brisart File Organizer — transcripts that sit next to the audio.

Purpose:
    Reads an existing transcript saved beside a recording with the same name
    (.srt, .vtt or .txt — the files hosting platforms, editors such as
    Descript/Riverside, or caption tools export) so its words can be used for
    titles, keywords, highlights, topic grouping, word rules and search.
    Brisart File Organizer does not turn speech into words itself.

Communication / relationships:
    Uses transcription/transcript.py for the data model. Called by
    library/scan.py, which caches the result through library/workspace.py.

Settings / parameters:
    SIDECAR_EXTENSIONS — checked in order .srt, .vtt, .txt with the audio's
    name (ep12.mp3 → ep12.srt).
    cache_tag() — changes whenever the transcript file changes, so an edited
    transcript is re-read on the next scan.

Edge cases:
    SRT/VTT cue text is spread evenly across the cue's time span, so word times
    inside a cue are approximate. VTT styling and voice tags are stripped. Cues
    with unparseable times are skipped. .txt transcripts have no timestamps.
    A UTF-8 byte-order mark is ignored; undecodable bytes are replaced.

Known limitations:
    Speaker labels inside captions ("JASON:") are kept as words.

Examples:
    path = find_sidecar("recordings/ep12.mp3")      # "recordings/ep12.srt"
    transcript = read_sidecar(path)
"""

import os
import re

from transcription.transcript import Transcript, Word

SIDECAR_EXTENSIONS = (".srt", ".vtt", ".txt")
_STAMP = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})")


def find_sidecar(audio_path):
    stem = os.path.splitext(audio_path)[0]
    for ext in SIDECAR_EXTENSIONS:
        if os.path.isfile(stem + ext):
            return stem + ext
    return None


def cache_tag(sidecar_path):
    stat = os.stat(sidecar_path)
    return f"sidecar:{os.path.basename(sidecar_path)}:{stat.st_size}:{stat.st_mtime_ns}"


def read_sidecar(path):
    with open(path, encoding="utf-8-sig", errors="replace") as handle:
        text = handle.read()
    if path.lower().endswith(".txt"):
        return Transcript("sidecar", [Word(token) for token in text.split()])
    words = parse_cues(text)
    return Transcript("sidecar", words, words[-1].end if words else None)


def parse_cues(text):
    """Words with approximate timings from SRT or WebVTT text."""
    words = []
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    for block in re.split(r"\n\s*\n", text):
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        for index, line in enumerate(lines):
            if "-->" not in line:
                continue
            left, right = line.split("-->", 1)
            start, end = _seconds(left), _seconds(right)
            if start is not None and end is not None:
                body = re.sub(r"<[^>]+>", "", " ".join(lines[index + 1:]))
                tokens = body.split()
                step = max(end - start, 0.0) / max(len(tokens), 1)
                for k, token in enumerate(tokens):
                    words.append(Word(token, round(start + k * step, 2), round(start + (k + 1) * step, 2)))
            break
    return words


def _seconds(stamp):
    match = _STAMP.search(stamp)
    if not match:
        return None
    hours, minutes, seconds, fraction = match.groups()
    return int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds) + int(fraction.ljust(3, "0")) / 1000
