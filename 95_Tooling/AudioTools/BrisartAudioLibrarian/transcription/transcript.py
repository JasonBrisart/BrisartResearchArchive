"""
Brisart File Organizer — transcript data model.

Purpose:
    Defines Word and Transcript, the engine-neutral form every transcript takes
    once produced, plus the JSON shape used for the on-disk cache.

Communication / relationships:
    Produced by transcription/sidecar.py, cached by library/workspace.py,
    read by analysis/highlights.py, library/search.py and report/catalog.py.

Settings / parameters:
    Word.start / Word.end are seconds from the start of the recording, or None
    when the source had no timing (plain .txt sidecars).
    Transcript.engine names what produced the words ("sidecar").

Edge cases:
    from_dict tolerates missing "duration". An empty word list is a valid
    transcript (silence, music-only files).

Known limitations:
    Timing is per word only; there is no speaker attribution.

Examples:
    t = Transcript("sidecar", [Word("hello", 0.0, 0.4)], duration=0.4)
    Transcript.from_dict(t.to_dict()).text()   # "hello"
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Word:
    text: str
    start: float | None = None
    end: float | None = None


@dataclass
class Transcript:
    engine: str
    words: list = field(default_factory=list)
    duration: float | None = None

    @property
    def timed(self):
        return bool(self.words) and self.words[0].start is not None

    def text(self):
        return " ".join(word.text for word in self.words)

    def to_dict(self):
        return {
            "engine": self.engine,
            "duration": self.duration,
            "words": [[w.text, w.start, w.end] for w in self.words],
        }

    @classmethod
    def from_dict(cls, data):
        words = [Word(text, start, end) for text, start, end in data.get("words", [])]
        return cls(data.get("engine", "unknown"), words, data.get("duration"))

