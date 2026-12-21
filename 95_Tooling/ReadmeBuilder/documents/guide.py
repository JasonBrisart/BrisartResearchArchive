"""
File: documents/guide.py

Purpose
-------
Write the README's "Where to look in the code" guide at one of 200 detail levels. The level picks
  both how the guide is written (five voices, from a broad prose tour to a line-numbered symbol
  reference) and how much it shows (one more real finding per step), so moving the slider one tick
  to the right always gives a more specific guide, and each 40-step band reads differently.

Communication / relationships
-----------------------------
Imports ast, project/scan.py (ProjectScan, including its BCC files), project/files.py (visible),
  project/kinds.py (file_role), project/metadata.py (read_text), project/python_code.py
  (first_sentence, is_test_path), and documents/markdown.py (code, table). Imported by
  documents/readme.py (How It Works), gui/window.py (describe_level, the line under the detail
  slider), and tests/test_guide.py and tests/test_bcc_code.py.

Settings / parameters
---------------------
reading_guide(scan, level): level 0 returns "" (broadest README, no guide); 1-200 return the guide.
  band = (level - 1) // 40 picks the voice in VOICES: 0 Tour (prose), 1 Orientation (what each file
  is), 2 Task map (responsibility -> file), 3 Walkthrough (per-file public API), 4 Reference (symbol
  index). step = (level - 1) % 40 adds, cumulatively: roles for non-Python files (step >= 10), line
  numbers (>= 20), and first docstring sentences (>= 30). The guide shows the first `level` findings
  in a fixed order: entry point, other modules, their public classes, functions, and methods, then
  each BCC file with its jobs (project/bcc_code.py, kind "Job"), then other files. Parsing stops at
  MAX_PARSE_BYTES per file. describe_level(level) is the line the window shows under the detail
  slider.

Edge cases
----------
Files that fail to parse still appear as modules without symbols. Private names (leading underscore)
  are skipped. With fewer findings than the level, extra steps change nothing until the next knob or
  voice; small projects therefore have fewer distinct guides than large ones.

Known limitations
-----------------
Python is read for symbols through its syntax tree and BCC for job declarations by line; other
  languages are described by file role. Task-map wording is
  built from each module's own summary, so a vague docstring yields a vague task.

Examples
--------
    from pathlib import Path
    from project.scan import scan_project
    from documents.guide import reading_guide
    print(reading_guide(scan_project(Path(".")), 120))
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import PurePosixPath

from documents.markdown import code, table
from project.files import visible
from project.kinds import file_role
from project.metadata import read_text
from project.python_code import first_sentence, is_test_path
from project.scan import ProjectScan

MAX_LEVEL = 200
BAND = 40
MAX_PARSE_BYTES = 400_000
VOICES = (
    ("Tour", "A short walk through the project in plain sentences, for someone deciding whether it is what they need."),
    ("Orientation", "What each file is, so you know which one to open first."),
    ("Task map", "Each responsibility and the file that owns it, so a change starts in the right place."),
    ("Walkthrough", "Each file's public classes and functions, for someone about to edit it."),
    ("Reference", "Every public symbol with its signature, for someone working in the code."),
)


@dataclass(frozen=True)
class Finding:
    path: str
    kind: str            # Module, Class, Function, Method, Job (BCC), File
    name: str
    line: int = 0
    signature: str = ""
    doc: str = ""


def _symbols(scan: ProjectScan, path: str) -> list[Finding]:
    file = scan.root.joinpath(*PurePosixPath(path).parts)
    try:
        if file.stat().st_size > MAX_PARSE_BYTES:
            return []
        tree = ast.parse(read_text(file))
    except (OSError, SyntaxError, ValueError):
        return []
    out = []

    def add(node, kind, prefix=""):
        if node.name.startswith("_"):
            return
        args = ast.unparse(node.args) if not isinstance(node, ast.ClassDef) else ", ".join(ast.unparse(b) for b in node.bases)
        out.append(Finding(path, kind, prefix + node.name, node.lineno, f"{prefix}{node.name}({args})",
                           first_sentence(ast.get_docstring(node) or "")))

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            add(node, "Class")
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    add(child, "Method", node.name + ".")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            add(node, "Function")
    return out


def findings(scan: ProjectScan) -> list[Finding]:
    modules = [m for m in scan.python.modules if not is_test_path(m.path)]
    modules.sort(key=lambda m: (m.path != scan.entry_point, m.path.count("/"), m.path))
    items = [Finding(m.path, "Module", m.path, 0, "", m.summary or file_role(PurePosixPath(m.path))) for m in modules]
    for m in modules:
        if not m.error:
            items += _symbols(scan, m.path)
    bcc = sorted((b for b in scan.bcc if not is_test_path(b.path) and not b.error), key=lambda b: (b.path.count("/"), b.path))
    for b in bcc:
        items.append(Finding(b.path, "Module", b.path, 0, "", b.summary or file_role(PurePosixPath(b.path))))
        items += [Finding(b.path, "Job", job.name, job.line, f"{job.name}({job.parameters})") for job in b.jobs]
    seen = {m.path for m in modules} | {b.path for b in bcc}
    for path in scan.listing.files:
        text = path.as_posix()
        if text not in seen and not is_test_path(text):
            items.append(Finding(text, "File", text, 0, "", file_role(path)))
    return items


def _where(item: Finding, lines: bool) -> str:
    return code(visible(item.path) + (f":{item.line}" if lines and item.line else ""))


def _task(item: Finding) -> str:
    return item.doc.rstrip(".") if item.doc else f"Everything in {code(visible(item.path))}"


def reading_guide(scan: ProjectScan, level: int) -> str:
    if not 0 <= level <= MAX_LEVEL:
        raise ValueError("level must be 0-200")
    if level == 0:
        return ""
    band, step = min((level - 1) // BAND, len(VOICES) - 1), (level - 1) % BAND
    roles, lines, docs = step >= 10, step >= 20, step >= 30
    items = [i for i in findings(scan) if roles or i.kind != "File"][:level]
    if not items:
        return ""
    name, intent = VOICES[band]
    head = f"### Where to look in the code\n\n**{name}:** {intent}\n\n"
    if band == 0:
        sentences = []
        for item in items:
            what = item.doc.rstrip(".") if (item.doc and (docs or item.kind in ("Module", "File"))) else item.kind.lower()
            subject = code(visible(item.path)) if item.kind in ("Module", "File") else f"{code(item.name)} in {_where(item, lines)}"
            sentences.append(f"{subject}: {what}.")
        return head + " ".join(sentences)
    if band == 1:
        rows = [(_where(i, lines), i.kind, i.doc or "-") for i in items]
        return head + table(("Open", "Kind", "What it is"), rows)
    if band == 2:
        rows = []
        for i in items:
            if i.kind in ("Module", "File"):
                rows.append((_task(i), _where(i, lines)))
            else:
                rows.append((f"{i.kind} {code(i.name)}" + (f": {i.doc}" if docs and i.doc else ""), _where(i, lines)))
        return head + table(("To work on", "Open"), rows)
    if band == 3:
        parts, current = [], None
        for i in items:
            if i.path != current:
                current = i.path
                parts.append(f"\n**{code(visible(i.path))}**" + (f": {i.doc}" if i.doc and i.kind in ("Module", "File") else ""))
                if i.kind in ("Module", "File"):
                    continue
            label = code(i.signature or i.name) + (f" (line {i.line})" if lines and i.line else "")
            parts.append(f"- {i.kind} {label}" + (f": {i.doc}" if docs and i.doc else ""))
        return head + "\n".join(parts).lstrip("\n")
    rows = [(code(visible(i.path)), str(i.line) if lines and i.line else "", i.kind,
             code(i.signature) if i.signature else "", i.doc if docs or i.kind in ("Module", "File") else "")
            for i in items]
    return head + table(("File", "Line", "Kind", "Signature", "Description"), rows)


def describe_level(level: int) -> str:
    """The line under the detail slider: which voice the level uses and what it adds."""
    if not 0 <= level <= MAX_LEVEL:
        raise ValueError("level must be 0-200")
    if level == 0:
        return "0: broadest README; no code guide."
    band, step = min((level - 1) // BAND, len(VOICES) - 1), (level - 1) % BAND
    name, intent = VOICES[band]
    extras = [label for threshold, label in ((10, "file roles"), (20, "line numbers"), (30, "docstrings")) if step >= threshold]
    return (f"{level}: {name}. {intent} Up to {level} finding" + ("s" if level != 1 else "")
            + (f", with {', '.join(extras)}." if extras else "."))
