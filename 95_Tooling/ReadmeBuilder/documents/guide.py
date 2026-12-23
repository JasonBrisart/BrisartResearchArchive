"""
File: documents/guide.py

Purpose
-------
Write the README's code guide at one of 200 detail levels. Levels 1-40 are the Tour: up to four
  lines saying what the program is, how to use it, what it is for, and what to keep in mind, the
  same at every level, for someone deciding whether the project is what they need. From 41 the level picks both how the
  guide is written (four voices, from a table of files to a line-numbered symbol reference) and
  how much it shows (one more real finding per step), so each tick to the right gives a more
  specific guide, and each 40-step band reads differently.

Communication / relationships
-----------------------------
Imports ast, project/scan.py (ProjectScan, including its BCC files, run_command, and
  example_command), project/files.py (visible), project/kinds.py (file_role), project/metadata.py
  (read_text), project/python_code.py (first_sentence, is_test_path, shorten, statements),
  documents/purpose.py (detect_purposes, for the Tour's "What it is for"), and
  documents/markdown.py (code, table). Imported by documents/readme.py (How It Works:
  reading_guide with describe, BAND), gui/window.py (describe_level, the line under the detail slider), and
  tests/test_guide.py and tests/test_bcc_code.py.

Settings / parameters
---------------------
reading_guide(scan, level, describe=True): level 0 returns "" (broadest README, no guide); 1-200
  return the guide. describe is passed to the Tour and ignored by the other voices.
  band = (level - 1) // 40 picks the voice in VOICES:
  - 0 Tour (tour(scan, describe)): a "### In short" heading and up to four lines. What it is: the
    first sentence of the project's description, else its project type; left out with
    describe=False, which documents/readme.py passes when the README's Overview already says it. How to use it: the run command and
    whether it opens a window, takes arguments, or both, with the first example command from the
    entry point's Examples when it has a command line; a project with modules but no entry point
    is to be imported instead. What it is for: the documents/purpose.py labels found that say what
    a project is for (MEANT_FOR), left out when none is found. Keep in mind: the entry point's first
    Known limitations statement that is not a Python version requirement (VERSION_REQUIREMENT,
    which Requirements already states), cut to a whole clause under KEEP_IN_MIND_CHARS (160);
    left out when there is none. Files, folders, and code are left to the later voices.
  - 1 Orientation (one table row per file: what it is and what is inside), 2 Task map (one row per
    file: the responsibility, the file, and its main parts), 3 Walkthrough (per-file public API),
    4 Reference (symbol index), each under "### Where to look in the code".
  In Orientation and Task map the classes, functions, methods, and jobs found are named inside
  their file's row (_by_file, _parts) rather than given rows of their own, so a README at the
  default level has one row per file, and each step still adds one name. Row descriptions are cut
  to ROW_CHARS (120). step = (level - 1) % 40 adds, cumulatively: roles for non-Python files
  (step >= 10), line numbers (>= 20), and, in Walkthrough and Reference, first docstring sentences
  (>= 30). These voices show the first `level` findings in a fixed order: entry point, other
  modules, their public classes, functions, and methods, then each BCC file with its jobs
  (project/bcc_code.py, kind "Job"), then other files. Parsing stops at MAX_PARSE_BYTES per file.
  describe_level(level) is the line the window shows under the detail slider.

Edge cases
----------
Files that fail to parse still appear as modules without symbols. A project with no description
  is "A Python command-line tool." (or its other project type) in the Tour. Private names (leading
  underscore) are skipped. With fewer findings than the level, extra steps change nothing until
  the next knob or voice; small projects therefore have fewer distinct guides than large ones.

Known limitations
-----------------
"Keep in mind" is the first limitation the author wrote, which is not always the one a newcomer most
  needs; reordering the entry point's Known limitations changes it. "What it is for" comes from
  documents/purpose.py, which guesses from imports and file names; a
  project whose purpose matches none of its rules gets no such line, and a misleading file name
  can suggest the wrong one. Python is read for symbols through its syntax tree and BCC for job
  declarations by line; other languages are described by file role. Task-map wording is built
  from each module's own summary, so a vague docstring yields a vague task.

Examples
--------
    from pathlib import Path
    from project.scan import scan_project
    from documents.guide import reading_guide
    print(reading_guide(scan_project(Path(".")), 120))
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from documents.purpose import detect_purposes
from documents.markdown import code, table
from documents.wording import described
from project.files import visible
from project.kinds import file_role
from project.metadata import read_text
from project.python_code import first_sentence, is_test_path, shorten, statements
from project.scan import ProjectScan

MAX_LEVEL = 200
BAND = 40
MAX_PARSE_BYTES = 400_000
ROW_CHARS = 120
KEEP_IN_MIND_CHARS = 160
VERSION_REQUIREMENT = re.compile(r"\b(?:needs|requires)\b.*\bPython \d", re.IGNORECASE)
VOICES = (
    ("Tour", "What the program is, how to use it, what it is for, and what to keep in mind, for someone deciding whether it is what they need."),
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


MEANT_FOR = {      # documents/purpose.py labels that say what a project is for; interfaces are said under "How to use it"
    "Web service or HTTP client": "serving or calling web services",
    "Data analysis": "analysing data",
    "Compiler, interpreter, or language tool": "reading, compiling, or running a programming language",
    "Archiving, backup, or packaging": "archiving, backing up, or packaging files",
    "Security, hashing, or encryption": "hashing, encryption, and other security work",
    "Database-backed application": "keeping information in a database",
    "Game or interactive simulation": "games and interactive simulations",
    "Documentation generator": "writing and checking project documentation",
    "Operating-system or low-level tool": "operating-system and low-level work",
    "Reusable library": "use from other Python programs",
}


def _joined(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _how_to_use(scan: ProjectScan) -> str:
    run = scan.run_command
    if not run:
        return "Import it from your own Python code; it has no program of its own to start." if scan.python.modules else ""
    example = scan.example_command if scan.has_command_line else ""
    if scan.has_window and scan.has_command_line:
        text = f"Run {code(run)} to open its window, or add arguments to use it from the command line"
    elif scan.has_window:
        text = f"Run {code(run)} to open its window"
    elif scan.has_command_line:
        text = f"Run {code(run)} in a terminal, with the options listed under Usage"
    else:
        text = f"Run {code(run)}"
    return text + (f", for example {code(example)}." if example else ".")


def _keep_in_mind(scan: ProjectScan) -> str:
    """The entry point's first Known limitation that is not a Python version requirement, cut to a whole clause."""
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    for limit in statements(entry.sections.get("Known limitations", "")) if entry else []:
        if not VERSION_REQUIREMENT.search(limit):
            text = shorten(limit, KEEP_IN_MIND_CHARS)
            return text if text.endswith((".", "…", "!", "?")) else text + "."
    return ""


def tour(scan: ProjectScan, describe: bool = True) -> str:
    """The Tour: what the program is, how to use it, what it is for, and what to keep in mind; nothing else.

    describe=False leaves out "What it is" when the README's Overview already says it.
    """
    lines = []
    if describe:
        lines.append(f"**What it is:** {described(first_sentence(scan.description)) if scan.description else f'A {scan.project_type}.'}")
    how = _how_to_use(scan)
    if how:
        lines.append(f"**How to use it:** {how}")
    purposes = [MEANT_FOR[purpose.label] for purpose in detect_purposes(scan) if purpose.label in MEANT_FOR]
    if purposes:
        lines.append(f"**What it is for:** {_joined(purposes)[:1].upper() + _joined(purposes)[1:]}.")
    caution = _keep_in_mind(scan)
    if caution:
        lines.append(f"**Keep in mind:** {caution}")
    return "### In short\n\n" + "\n\n".join(lines) if lines else ""


def reading_guide(scan: ProjectScan, level: int, describe: bool = True) -> str:
    if not 0 <= level <= MAX_LEVEL:
        raise ValueError("level must be 0-200")
    if level == 0:
        return ""
    band, step = min((level - 1) // BAND, len(VOICES) - 1), (level - 1) % BAND
    if band == 0:
        return tour(scan, describe)
    roles, lines, docs = step >= 10, step >= 20, step >= 30
    items = [i for i in findings(scan) if roles or i.kind != "File"][:level]
    if not items:
        return ""
    name, intent = VOICES[band]
    head = f"### Where to look in the code\n\n**{name}:** {intent}\n\n"
    if band <= 2:
        groups = _by_file(items)
        if band == 1:
            rows = [(code(visible(item.path)), shorten(described(item.doc), ROW_CHARS) if item.doc else "-", _parts(parts, lines))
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
    if band == 0:
        return f"{level}: {name}. {intent} The same at every level from 1 to {BAND}."
    return (f"{level}: {name}. {intent} Up to {level} finding" + ("s" if level != 1 else "")
            + (f", with {', '.join(extras)}." if extras else "."))
