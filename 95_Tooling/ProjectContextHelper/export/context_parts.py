"""
File: export/context_parts.py

Purpose
-------
Write PROJECT_CONTEXT.md, and when a character limit is set, continue it in PROJECT_CONTEXT_2.md,
  PROJECT_CONTEXT_3.md, and so on, so no file holds more characters than the limit. The renderer
  writes to a ContextParts exactly as it would to one open file and marks the places a new part
  may start (each section and each embedded file); this module decides where each part ends.

Communication / relationships
-----------------------------
Imports application/identity.py (context_part_filename). Imported by export/pipeline.py, which
  creates one ContextParts in the staging folder, hands it to export/render.py's
  write_context_markdown, and closes it to learn which part files were written and how many
  characters each holds (recorded in the manifest and summary). export/render.py only calls
  write() and, through getattr, boundary(); it does not import this module.

Settings / parameters
---------------------
ContextParts(folder, limit, newline_chars=len(os.linesep)). limit is ScanSettings.max_context_chars:
  0 writes a single PROJECT_CONTEXT.md of any length, straight through, as before v4.8.0. Any other
  value is the most characters one part may hold, counted as they are in the file on disk: the files
  are written in text mode, so on Windows each line break is two characters (\r\n) and newline_chars
  is 2; elsewhere it is 1. export/settings.py requires a limit of 0 or at least MIN_CONTEXT_CHARS.

Edge cases
----------
A part ends at the last marked place that fits. When a single section or embedded file is longer
  than the limit by itself, it is continued at a line break, and a single line longer than the
  limit is cut inside the line. Nothing is added or dropped at a cut: joining the parts in order
  gives exactly the file a build without a limit writes, which tests/test_export.py checks. A part
  can therefore begin in the middle of a code block. PROJECT_CONTEXT.md is always created, even when
  the export is empty.

Known limitations
-----------------
The text between two marked places (one section or one embedded file, at most max_file_bytes of
  source) is held in memory until it is placed. Parts carry no "continued" note, because any added
  text would break the exact join.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from export.context_parts import ContextParts

    parts = ContextParts(Path("out"), limit=10_000)
    parts.write("# Title\n")
    parts.boundary()
    parts.write("## Section\n" + "text\n" * 5000)
    for path, characters in parts.close():
        print(path.name, characters)
"""

from __future__ import annotations

from pathlib import Path
from typing import TextIO
import os

from application.identity import context_part_filename


class ContextParts:
    def __init__(self, folder: Path, limit: int = 0, newline_chars: int = len(os.linesep)) -> None:
        self.folder = Path(folder)
        self.limit = limit
        self.newline_extra = max(0, newline_chars - 1)
        self.parts: list[list] = []  # [path, characters] per part
        self.handle: TextIO | None = None
        self.pending: list[str] = []
        self._new_part()

    # ---- what the renderer calls
    def write(self, text: str) -> int:
        if not self.limit:
            self.handle.write(text)
            self.parts[-1][1] += self._weight(text)
        else:
            self.pending.append(text)
        return len(text)

    def boundary(self) -> None:
        """A new part may start here. Places the text written since the previous boundary."""
        if not self.limit or not self.pending:
            return
        block, self.pending = "".join(self.pending), []
        self._place(block)

    def close(self) -> list[tuple[Path, int]]:
        """Write what is left, close the last part, and return (path, characters) for every part in order."""
        self.boundary()
        if self.handle is not None:
            self.handle.close()
            self.handle = None
        return [(path, characters) for path, characters in self.parts]

    def abort(self) -> None:
        if self.handle is not None:
            self.handle.close()
            self.handle = None

    # ---- placement
    def _weight(self, text: str) -> int:
        return len(text) + self.newline_extra * text.count("\n")

    def _room(self) -> int:
        return self.limit - self.parts[-1][1]

    def _new_part(self) -> None:
        if self.handle is not None:
            self.handle.close()
        path = self.folder / context_part_filename(len(self.parts) + 1)
        self.handle = open(path, "w", encoding="utf-8")
        self.parts.append([path, 0])

    def _put(self, text: str) -> None:
        self.handle.write(text)
        self.parts[-1][1] += self._weight(text)

    def _place(self, block: str) -> None:
        weight = self._weight(block)
        if weight <= self._room():
            self._put(block)
            return
        if self.parts[-1][1]:
            self._new_part()
            if weight <= self._room():
                self._put(block)
                return
        # Longer than a whole part: continue it at line breaks.
        start = 0
        while start < len(block):
            end = block.find("\n", start)
            line = block[start:] if end < 0 else block[start:end + 1]
            start += len(line)
            self._place_line(line)

    def _place_line(self, line: str) -> None:
        while line:
            room = self._room()
            if self._weight(line) <= room:
                self._put(line)
                return
            if self.parts[-1][1]:
                self._new_part()
                continue
            # One line longer than a whole part: cut it. Only its last character can be a line break.
            take = room if not line[:room].endswith("\n") else room - self.newline_extra
            take = max(1, take)
            self._put(line[:take])
            line = line[take:]
            if line:
                self._new_part()
