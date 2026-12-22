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
  (first_sentence, is_test_path, shorten), documents/folders.py (folder_role), and
  documents/markdown.py (code, table). Imported by
  documents/readme.py (How It Works), gui/window.py (describe_level, the line under the detail
  slider), and tests/test_guide.py and tests/test_bcc_code.py.

Settings / parameters
---------------------
reading_guide(scan, level): level 0 returns "" (broadest README, no guide); 1-200 return the guide.
  band = (level - 1) // 40 picks the voice in VOICES: 0 Tour (a "How it fits together" paragraph
  naming the start file, how it is used, and each top-level folder's role from folder_role in
  documents/folders.py, then one bullet per file, its description cut to a whole clause under
  TOUR_CHARS (90) characters with shorten), 1 Orientation (one table row per file: what it is and
  what is inside), 2 Task map (one row per file: the responsibility, the file, and its main
  parts), 3 Walkthrough (per-file public API), 4 Reference (symbol index). In the first three
  voices the classes, functions, methods, and jobs found are named inside their file's bullet or
  row (_by_file, _parts) rather than given rows of their own, so a README at the default level
  has one row per file, and each step still adds one name. Row descriptions are cut to ROW_CHARS
  (120). step = (level - 1) % 40 adds, cumulatively: roles for non-Python files (step >= 10), line
  numbers (>= 20), and, in Walkthrough and Reference, first docstring sentences (>= 30). The guide shows the first `level` findings
  in a fixed order: entry point, other modules, their public classes, functions, and methods, then
  each BCC file with its jobs (project/bcc_code.py, kind "Job"), then other files. Parsing stops at
  MAX_PARSE_BYTES per file. describe_level(level) is the line the window shows under the detail
  slider.

Edge cases
----------
Files that fail to parse still appear as modules without symbols. The Tour's opening paragraph
  is the same at every Tour level and leaves out test folders' roles and folders with no README
  lead or documented module; a project with no entry point and no folders gets no paragraph.
  Private names (leading underscore) are skipped. With fewer findings than the level, extra steps change nothing until the next knob or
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

from documents.folders import folder_role
from documents.markdown import code, table
from project.files import visible
from project.kinds import file_role
from project.metadata import read_text
from project.python_code import first_sentence, is_test_path, shorten
from project.scan import ProjectScan

MAX_LEVEL = 200
BAND = 40
MAX_PARSE_BYTES = 400_000
TOUR_CHARS = 90
ROW_CHARS = 120
TEST_FOLDERS = ("tests", "test")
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


def _by_file(items: list[Finding]) -> list[tuple[Finding, list[Finding]]]:
    """Findings grouped under the module or file they belong to, in order; a symbol always follows its module."""
    groups: dict[str, tuple[Finding, list[Finding]]] = {}
    for item in items:
        if item.kind in ("Module", "File"):
            groups.setdefault(item.path, (item, []))
        elif item.path in groups:
            groups[item.path][1].append(item)
    return list(groups.values())


def _parts(parts: list[Finding], lines: bool) -> str:
    """The classes, functions, methods, and jobs a grouped row names, with line numbers once that knob is on."""
    return ", ".join(code(part.name) + (f" ({part.line})" if lines and part.line else "") for part in parts)


def _fits_together(scan: ProjectScan) -> str:
    """The Tour's opening paragraph: where the program starts, how it is used, what each top-level folder does."""
    sentences = []
    if scan.entry_point:
        how = ("which opens a window, or works on the command line when given arguments"
               if scan.has_window and scan.has_command_line else
               "which opens a window" if scan.has_window else
               "which you run from the command line" if scan.has_command_line else "")
        sentences.append(f"You start the program with {code(visible(scan.entry_point))}" + (f", {how}." if how else "."))
    folders = sorted({path.parts[0] for path in scan.listing.files if len(path.parts) > 1}, key=str.lower)
    parts = []
    for folder in folders:
        if folder.lower() in TEST_FOLDERS:
            continue
        role = shorten(folder_role(scan, folder), TOUR_CHARS).rstrip(".")
        if role:
            parts.append(f"{code(visible(folder) + '/')} ({role[:1].lower() + role[1:]})")
    if parts:
        joined = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
        sentences.append(f"The work is split between {joined}.")
    tests = next((folder for folder in folders if folder.lower() in TEST_FOLDERS), "")
    if tests:
        sentences.append(f"The automated checks are in {code(visible(tests) + '/')}.")
    return ("**How it fits together:** " + " ".join(sentences)) if sentences else ""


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
    if band <= 2:
        groups = _by_file(items)
        if band == 0:
            bullets = []
            for item, parts in groups:
                what = shorten(item.doc or item.kind.lower(), TOUR_CHARS)
                what += "" if what.endswith((".", "…", "!", "?")) else "."
                bullets.append(f"- {code(visible(item.path))}: {what}" + (f" Includes {_parts(parts, lines)}." if parts else ""))
            overview = _fits_together(scan)
            return head + (overview + "\n\n" if overview else "") + "\n".join(bullets)
        if band == 1:
            rows = [(code(visible(item.path)), shorten(item.doc, ROW_CHARS) if item.doc else "-", _parts(parts, lines))
                    for item, parts in groups]
            return head + table(("Open", "What it is", "Inside"), rows)
        rows = [(shorten(_task(item), ROW_CHARS).rstrip("."), code(visible(item.path)), _parts(parts, lines)) for item, parts in groups]
        return head + table(("To work on", "Open", "Main parts"), rows)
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
    extras = [label for threshold, label in ((10, "file roles"), (20, "line numbers"), (30, "docstrings")) if step >= threshold
              and (label != "docstrings" or band >= 3)]
    return (f"{level}: {name}. {intent} Up to {level} finding" + ("s" if level != 1 else "")
            + (f", with {', '.join(extras)}." if extras else "."))
