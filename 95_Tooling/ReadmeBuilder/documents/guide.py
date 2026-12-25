"""
File: documents/guide.py

Purpose
-------
Write the README's code guide at one of 200 detail levels. Levels 1-40 are the Tour: up to four
  lines saying what the program is, how to use it, what it is for, and what to keep in mind, the
  same at every level, for someone deciding whether the project is what they need. From 41 the
  level picks both how the guide is written (four voices, from a table of files to a
  line-numbered symbol reference) and how many names it shows inside the files (one more per
  step), so each tick to the right gives a more specific guide, and each 40-step band reads
  differently. Every file always has its row; the level only decides how much is named inside.

Communication / relationships
-----------------------------
Imports project/scan.py (ProjectScan, including its BCC files, run_command, and
  example_command, and each module's symbols from project/python_code.py, so no file is parsed a
  second time), project/files.py (visible), project/kinds.py (file_role), project/python_code.py
  (first_sentence, is_test_path, shorten, statements), documents/narrative.py (description,
  example_from_options, module_summary: a module with no docstring is described from its code,
  touched_line),
  documents/purpose.py (detect_purposes, for the Tour's "What it is for"), documents/wording.py
  (described, so every row reads as a description), and documents/markdown.py (code, table).
  Imported by documents/readme.py (How It Works: reading_guide with describe, BAND, and
  VERSION_REQUIREMENT, which Known Limitations also leaves to Requirements), gui/window.py (describe_level, the line under the detail slider), and
  tests/test_guide.py and tests/test_bcc_code.py.

Settings / parameters
---------------------
reading_guide(scan, level, describe=True): level 0 returns "" (broadest README, no guide); 1-200
  return the guide. describe is passed to the Tour and ignored by the other voices.
  band = (level - 1) // 40 picks the voice in VOICES:
  - 0 Tour (tour(scan, describe)): a "### In short" heading and up to five lines. What it is: the
    first sentence of the project's description (documents/narrative.py description, so a project
    with none is described from its code), else its project type; left out with
    describe=False, which documents/readme.py passes when the README's Overview already says it. How to use it: the run command and
    whether it opens a window, takes arguments, or both, with the first example command from the
    entry point's Examples when it has a command line, or a command built from its positional
    options with what each one is; a project with modules but no entry point is to be imported
    instead. What it touches: the files, databases, and addresses the code names
    (documents/narrative.py touched_line), left out when it names none. What it is for: the documents/purpose.py labels found that say what
    a project is for (MEANT_FOR), left out when none is found. Keep in mind: the entry point's first
    Known limitations statement that is not a Python version requirement (VERSION_REQUIREMENT,
    which Requirements already states), cut to a whole clause under KEEP_IN_MIND_CHARS (160);
    left out when there is none. Files, folders, and code are left to the later voices.
  - 1 Orientation (one table row per file: what it is and what is inside), 2 Task map (one row per
    file: what it does, the file, and its main parts), 3 Walkthrough (each file once, with its
    public API under it), 4 Reference (symbol index), each under "### Where to look in the code".
  Every voice from 41 lists every file, in a fixed order: entry point, other modules, each BCC
  file, then other files (from step 10). The classes, functions, methods, and jobs found
  (project/bcc_code.py, kind "Job") are named under their file, and `level` of them are shown,
  shared out by _allotted one name per file in turn: every file shows its first part before any
  file shows its second, so the last files never come up empty however many parts the first ones
  have. A file with more parts than it shows says "and N more" (Reference counts them under its
  table). Descriptions go through documents/wording.py described, so rows read "Runs ...", not a
  mix of "Run ..." and "Runs ...". Row descriptions are cut to ROW_CHARS (120). step = (level - 1)
  % 40 adds, cumulatively: roles for non-Python files (step >= 10), line numbers (>= 20), and, in
  Walkthrough and Reference, first docstring sentences (>= 30). The symbols are the ones
  project/python_code.py found while scanning, so a file too large to parse there has none.
  describe_level(level) is the line the window shows under the detail slider.

Edge cases
----------
Files that fail to parse still appear as modules without symbols. A project with no description
  is "A Python command-line tool." (or its other project type) in the Tour. Private names (leading
  underscore) are skipped. With fewer parts than the level, extra steps change nothing until the
  next knob or voice; small projects therefore have fewer distinct guides than large ones. A file
  with no public names has an empty parts cell, never "and 0 more".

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

import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from documents.purpose import detect_purposes
from documents.markdown import code, table
from documents.narrative import description, example_from_options, module_summary, touched_line
from documents.wording import described
from project.files import visible
from project.kinds import file_role
from project.python_code import first_sentence, is_test_path, shorten, statements
from project.scan import ProjectScan

MAX_LEVEL = 200
BAND = 40
ROW_CHARS = 120
KEEP_IN_MIND_CHARS = 160
VERSION_REQUIREMENT = re.compile(r"\b(?:needs|requires)\b.*\bPython \d", re.IGNORECASE)
VOICES = (
    ("Tour", "What the program is, how to use it, what it is for, and what to keep in mind, for someone deciding whether it is what they need."),
    ("Orientation", "What each file is, so you know which one to open first."),
    ("Task map", "What each file does and its main parts, so a change starts in the right place."),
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


def findings(scan: ProjectScan) -> list[Finding]:
    modules = [m for m in scan.python.modules if not is_test_path(m.path)]
    modules.sort(key=lambda m: (m.path != scan.entry_point, m.path.count("/"), m.path))
    items = [Finding(m.path, "Module", m.path, 0, "", module_summary(scan, m) or file_role(PurePosixPath(m.path)))
             for m in modules]
    for m in modules:       # the symbols come from the scan's own parse of each module; nothing is read again
        items += [Finding(m.path, symbol.kind, symbol.name, symbol.line, symbol.signature, symbol.doc) for symbol in m.symbols]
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
    return described(item.doc).rstrip(".") if item.doc else f"Everything in {code(visible(item.path))}"


def _by_file(items: list[Finding]) -> list[tuple[Finding, list[Finding]]]:
    """Findings grouped under the module or file they belong to, in order; a symbol always follows its module."""
    groups: dict[str, tuple[Finding, list[Finding]]] = {}
    for item in items:
        if item.kind in ("Module", "File"):
            groups.setdefault(item.path, (item, []))
        elif item.path in groups:
            groups[item.path][1].append(item)
    return list(groups.values())


def _allotted(groups: list[tuple[Finding, list[Finding]]], budget: int) -> list[tuple[Finding, list[Finding], int]]:
    """Each file with the parts shown at this budget and how many are left out.

    The budget is shared out one name per file in turn, in file order, so every file shows its first
    part before any file shows its second, and each extra step shows one more name somewhere.
    """
    shown: list[list[Finding]] = [[] for _group in groups]
    depth, left = 0, budget
    while left > 0:
        added = False
        for index, (_item, parts) in enumerate(groups):
            if left > 0 and depth < len(parts):
                shown[index].append(parts[depth])
                left -= 1
                added = True
        if not added:
            break
        depth += 1
    return [(item, shown[index], len(parts) - len(shown[index])) for index, (item, parts) in enumerate(groups)]


def _parts(parts: list[Finding], lines: bool, hidden: int = 0) -> str:
    """The classes, functions, methods, and jobs a grouped row names, with line numbers once that knob is on,
    and how many more the file has."""
    text = ", ".join(code(part.name) + (f" ({part.line})" if lines and part.line else "") for part in parts)
    if hidden:
        text += (", " if text else "") + f"and {hidden} more"
    return text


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
    built, placeholders = example_from_options(scan) if scan.has_command_line and not scan.has_window else ("", [])
    if built:
        explained = [f"{code(name)} is {what}" for name, what in placeholders if what]
        return (f"Run {code(built)} in a terminal" + (", where " + _joined(explained) if explained else "")
                + "; the other options are under Usage.")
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
        text = description(scan)[0]
        lines.append(f"**What it is:** {described(first_sentence(text)) if text else f'A {scan.project_type}.'}")
    how = _how_to_use(scan)
    if how:
        lines.append(f"**How to use it:** {how}")
    purposes = [MEANT_FOR[purpose.label] for purpose in detect_purposes(scan) if purpose.label in MEANT_FOR]
    if purposes:
        lines.append(f"**What it is for:** {_joined(purposes)[:1].upper() + _joined(purposes)[1:]}.")
    touching = touched_line(scan)
    if touching:
        lines.append(f"**What it touches:** {touching}")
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
    groups = _allotted(_by_file([i for i in findings(scan) if roles or i.kind != "File"]), level)
    if not groups:
        return ""
    name, intent = VOICES[band]
    head = f"### Where to look in the code\n\n**{name}:** {intent}\n\n"
    if band == 1:
        rows = [(code(visible(item.path)), shorten(described(item.doc), ROW_CHARS) if item.doc else "-",
                 _parts(parts, lines, hidden)) for item, parts, hidden in groups]
        return head + table(("Open", "What it is", "Inside"), rows)
    if band == 2:
        rows = [(shorten(_task(item), ROW_CHARS).rstrip("."), code(visible(item.path)), _parts(parts, lines, hidden))
                for item, parts, hidden in groups]
        return head + table(("What it does", "Open", "Main parts"), rows)
    if band == 3:
        out = []
        for item, parts, hidden in groups:
            out.append(f"**{code(visible(item.path))}**" + (f": {described(item.doc)}" if item.doc else ""))
            for part in parts:
                label = code(part.signature or part.name) + (f" (line {part.line})" if lines and part.line else "")
                out.append(f"- {part.kind} {label}" + (f": {described(part.doc)}" if docs and part.doc else ""))
            if hidden:
                out.append(f"- and {hidden} more")
            out.append("")
        return head + "\n".join(out).rstrip("\n")
    rows, left_out = [], 0
    for item, parts, hidden in groups:
        left_out += hidden
        for i in [item] + parts:
            rows.append((code(visible(i.path)), str(i.line) if lines and i.line else "", i.kind,
                         code(i.signature) if i.signature else "",
                         described(i.doc) if docs or i.kind in ("Module", "File") else ""))
    more = (f"\n\n{left_out} more public name{'s are' if left_out != 1 else ' is'} not listed at this level."
            if left_out else "")
    return head + table(("File", "Line", "Kind", "Signature", "Description"), rows) + more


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
    return (f"{level}: {name}. {intent} Every file, with up to {level} names inside them"
            + (f", and {', '.join(extras)}." if extras else "."))
