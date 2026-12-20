"""
File: documents/markdown.py

Purpose
-------
Write text from a scanned project into Markdown safely: code spans and fenced blocks that the
  text itself cannot close, whatever backticks a file name or docstring holds.

Communication / relationships
-----------------------------
Imports nothing. Imported by documents/readme.py and documents/analysis.py.

Settings / parameters
---------------------
code(text) wraps text in one more backtick than its longest run of backticks, padded with a
  space when it starts or ends with one. fenced(text, language) uses a fence of at least three
  backticks and one more than the longest run inside.

Edge cases
----------
Line breaks inside a code span are written as spaces, since a span cannot hold one.

Known limitations
-----------------
Only code spans and fences are protected; plain paragraphs (a module's Purpose) are written as
  the author wrote them, Markdown included.

Examples
--------
From the folder containing run.py:

    from documents.markdown import code, fenced
    print(code("odd`name.py"))
    print(fenced("tree```", "text"))
"""

from __future__ import annotations

import re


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
