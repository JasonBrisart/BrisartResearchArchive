"""
File: documents/markdown.py

Purpose
-------
Write text taken from a scanned project into Markdown safely and consistently: code spans and
  fenced blocks the text itself cannot close, table cells a pipe cannot split, the To do marker
  every document uses for a section the author must write, and a header section (such as Examples)
  turned into prose and code blocks.

Communication / relationships
-----------------------------
Imports nothing from the application. Imported by documents/readme.py (code, fenced,
  section_blocks, table, todo), documents/folders.py (code, table, todo), documents/analysis.py
  and documents/collection.py (code, table), documents/standard.py (table, TODO_MARKER), and
  documents/check.py (TODO_MARKER).

Settings / parameters
---------------------
code(text) wraps text in one more backtick than its longest run of backticks, padded with a space
  when it starts or ends with one. cell(text) is one table cell. fenced(text, language) uses a
  fence of at least three backticks and one more than the longest run inside. table(header, rows)
  writes a pipe table; cells have pipes escaped and line breaks turned into spaces. TODO_MARKER is
  "> **To do:**"; todo(text) writes one. section_blocks(text) keeps unindented lines as paragraphs
  and turns every run of lines indented by four or more spaces into a fenced block, labelled bash
  when every line starts with a command (python, py, pip, npm, node, cd, or ./), else python.

Edge cases
----------
Line breaks inside a code span or table cell are written as spaces, since neither can hold one.
  An empty table writes nothing.

Known limitations
-----------------
Only code spans, fences, and table cells are protected; paragraphs taken from docstrings are
  written as their authors wrote them, Markdown included.

Examples
--------
From the folder containing run.py:

    from documents.markdown import code, fenced, table
    print(code("odd`name.py"))
    print(fenced("tree```", "text"))
    print(table(("File", "What it is"), [("run.py", "Starts the program.")]))
"""

from __future__ import annotations

import re
import textwrap

TODO_MARKER = "> **To do:**"
COMMAND_WORDS = ("python ", "py ", "pip ", "npm ", "node ", "cd ", "./")


def _longest_run(text: str) -> int:
    return max((len(run) for run in re.findall(r"`+", text)), default=0)


def code(text: str) -> str:
    text = " ".join(str(text).splitlines())
    ticks = "`" * (_longest_run(text) + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{ticks}{pad}{text}{pad}{ticks}"


def fenced(text: str, language: str = "") -> str:
    ticks = "`" * max(3, _longest_run(text) + 1)
    return f"{ticks}{language}\n{text}\n{ticks}"


def cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def table(header: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    if not rows:
        return ""
    lines = ["| " + " | ".join(cell(item) for item in header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(cell(item) for item in row) + " |" for row in rows]
    return "\n".join(lines)


def todo(text: str) -> str:
    return f"{TODO_MARKER} {text}"


def section_blocks(text: str) -> str:
    out: list[str] = []
    prose: list[str] = []
    block: list[str] = []

    def flush_prose() -> None:
        if prose:
            out.append(" ".join(prose))
            prose.clear()

    def flush_block() -> None:
        while block and not block[-1].strip():
            block.pop()
        if block:
            body = textwrap.dedent("\n".join(block))
            lines = [line.strip() for line in body.splitlines() if line.strip()]
            out.append(fenced(body, "bash" if all(line.startswith(COMMAND_WORDS) for line in lines) else "python"))
            block.clear()

    for line in text.splitlines():
        if line.startswith("    ") and line.strip():
            flush_prose()
            block.append(line)
        elif not line.strip():
            if block:
                block.append("")
            else:
                flush_prose()
        else:
            flush_block()
            prose.append(line.strip())
    flush_block()
    flush_prose()
    return "\n\n".join(out)
