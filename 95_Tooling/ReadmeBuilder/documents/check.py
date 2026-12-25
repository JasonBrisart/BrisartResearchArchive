"""
File: documents/check.py

Purpose
-------
Check every README.md already in the project against the project as it is now, so stale
  documentation is found before it misleads anyone: which standard sections the root README lacks,
  which files and paths it mentions that no longer exist, which version numbers it gives that
  differ from the project's current version, which facts it states that the code no longer
  matches (test counts, the options table, the required Python version), which keep markers are
  broken, how many To do markers were never filled in, and which claims about the code the code
  itself contradicts (that it works offline, that it needs only the standard library, or an
  environment variable or option the code does not have). Also show how a new draft differs
  from the README it would replace.

Communication / relationships
-----------------------------
Imports project/scan.py (ProjectScan), documents/claims.py (code_claims: what the README claims
  about the code that the code contradicts), project/files.py (EXCLUDED_DIRS), version.py
  (OUTPUT_FILENAMES, SETTINGS_FILENAME), project/metadata.py (read_text, readme_lead),
  project/python_code.py (is_test_path), project/parallel.py (ordered_map, so every README.md is
  checked on its own thread and reported in file order), documents/standard.py (README_SECTIONS),
  documents/keep.py (kept_blocks), and documents/markdown.py (TODO_MARKER). Imported by
  documents/build.py (check_readmes), documents/collection.py (ReadmeCheck), cli.py
  (check_readmes for --check, draft_diff for --diff), and gui/window.py (draft_diff, the Preview's
  Changes page); the results appear in README_ANALYSIS.md (documents/analysis.py) and the manifest
  (documents/manifest.py). tests/test_documents.py exercises it, including against
  ReadmeBuilder's own README.md files.

Settings / parameters
---------------------
Every listed file named README.md (any case) is checked. Missing sections are reported for the
  root README only, since folder READMEs describe a single folder and follow a shorter layout; a
  section counts as present when any heading (#, ##, ###) matches its name or one of its
  accepted alternatives, case-insensitively; Overview also counts as present when an ordinary
  paragraph comes before the first level-2 heading.
A reference is a code span or a relative link target that looks like a path: it contains a slash,
  or ends in one of FILE_SUFFIXES. Each is looked for relative to the README's own folder and
  then to the project root, and reported when neither exists. Version mentions are v1.2.3 and
  "version 1.2.3"; one that differs from the current version is reported. MAX_REPORTED (25) caps
  the references listed per README.
drifted_facts(scan, text), for the root README only, compares what the README states with the
  scan: every "N tests in M files" (TEST_COUNT), every table row naming a test file and a count
  (TABLE_ROW), the flags in any table whose first column is headed Option against the argparse
  options the code declares, and every "Python X.Y or newer" (PYTHON_LINE) against the required
  version. It then passes the prose, and the commands in fenced blocks that start the program
  (_commands), to documents/claims.py code_claims, which reports what the README claims about the
  code that the code contradicts. Each mismatch is one sentence saying what the README says and
  what is true.
check_readmes(scan) returns one ReadmeCheck per README.md, in tree order: path,
  missing_sections, missing_references, other_versions, todo_markers, written_by_readmebuilder,
  drifted_facts, and keep_problems; ReadmeCheck.clean is true when all but written_by_readmebuilder
  are empty, and as_dict() is the form --check --json prints. draft_diff(existing, draft, name) is
  a unified diff from a README's text to a draft's, leaving out the first-line comment
  ReadmeBuilder writes in either one (WRITTEN_BY: "Draft written by" in a draft, "Written by" in
  a published README.md), so a regeneration that changes nothing but the date is "".
A path a README names is first looked up among the files the scan listed and the folders above
  them (_known), without touching the disk; only a path not found there (an excluded file, an
  ignored one, or one outside the project) is checked on disk as before.

Edge cases
----------
Text inside fenced code blocks is not checked for references or drifted facts (examples often
  name files that are created later), but version mentions are. URLs, anchors, options (-x),
  placeholders (<...>, {...}, $VAR), wildcards, pipes (including a table's escaped \\|, as in a
  signature written Path \\| None), and paths that would leave the project are ignored. So are
  bare file types (.bcc), a line number after a path (run.py:12 is checked as run.py,
  LINE_SUFFIX), Windows paths with a drive letter (DRIVE_PATH, such as the
  C:\\Path\\To\\Project in an example command, which no project can contain), paths inside a
  machine-local folder from project/files.py EXCLUDED_DIRS (.git/info/exclude), and ReadmeBuilder's own files (NOT_PROJECT_FILES: the three outputs and
  .readmebuilder.json from version.py), which a project need not contain, and the project's own
  folder inside its repository (ProjectScan.repository_path, or any path ending in the project
  folder's name when the copy checked is outside its repository), which Quick Start names. A README
  written by ReadmeBuilder, saved from a draft or published with --publish, is recognised by its
  first-line comment. A
  project with no tests or no argparse options has nothing for those facts to drift from, so
  they are not compared.

Known limitations
-----------------
A file mentioned by name alone, without a path, is looked for only where the README is and in
  the root, so a README that names a deep file by bare name is reported even when the file exists.
  Older version numbers mentioned on purpose (in a history section) are reported too; they are
  for a person to judge. Drift is found only for facts written in the shapes ReadmeBuilder writes
  them; "ninety-three tests" or a hand-made options list is not compared. See documents/claims.py
  for the limits of the claim checks.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.check import check_readmes
    from project.scan import scan_project, validate_root
    for result in check_readmes(scan_project(validate_root(Path("/path/to/project")))):
        print(result.path, result.missing_sections, result.missing_references)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import difflib
import posixpath
import re

from documents.keep import kept_blocks
from documents.markdown import TODO_MARKER
from documents.claims import code_claims
from documents.standard import README_SECTIONS
from project.files import EXCLUDED_DIRS
from project.metadata import read_text, readme_lead
from project.parallel import ordered_map
from project.python_code import is_test_path
from version import OUTPUT_FILENAMES, SETTINGS_FILENAME
from project.scan import ProjectScan

FILE_SUFFIXES = (".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".ini", ".cfg", ".bat", ".ps1", ".sh",
                 ".html", ".css", ".js", ".ts", ".csv", ".png", ".jpg", ".svg", ".zip", ".exe", ".docx", ".pdf",
                 ".bcc", ".log", ".xml", ".sql")
MAX_REPORTED = 25
NOT_PROJECT_FILES = frozenset(OUTPUT_FILENAMES) | {SETTINGS_FILENAME}
VERSION_PATTERN = re.compile(r"(?:\bv|\b[Vv]ersion\s+)(\d+\.\d+\.\d+)\b")


@dataclass(frozen=True)
class ReadmeCheck:
    path: str
    missing_sections: tuple[str, ...]
    missing_references: tuple[str, ...]
    other_versions: tuple[str, ...]
    todo_markers: int
    written_by_readmebuilder: bool
    drifted_facts: tuple[str, ...] = ()
    keep_problems: tuple[str, ...] = ()

    @property
    def clean(self) -> bool:
        return not (self.missing_sections or self.missing_references or self.other_versions or self.todo_markers
                    or self.drifted_facts or self.keep_problems)

    def as_dict(self) -> dict:
        return {"path": self.path, "clean": self.clean, "missing_sections": list(self.missing_sections),
                "missing_references": list(self.missing_references), "other_versions": list(self.other_versions),
                "todo_markers": self.todo_markers, "drifted_facts": list(self.drifted_facts),
                "keep_problems": list(self.keep_problems), "written_by_readmebuilder": self.written_by_readmebuilder}


def _headings(text: str) -> set[str]:
    return {match.strip().strip("#").strip().lower() for match in re.findall(r"^#{1,3}\s+(.+)$", text, flags=re.M)}


def _outside_fences(text: str) -> str:
    kept, fence = [], ""
    for line in text.splitlines():
        stripped = line.strip()
        marker = re.match(r"^(`{3,}|~{3,})", stripped)
        if marker and (not fence or marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence)):
            fence = "" if fence else marker.group(1)
            continue
        if not fence:
            kept.append(line)
    return "\n".join(kept)


def _candidates(text: str) -> list[str]:
    found = []
    for span in re.findall(r"(`+)(.+?)\1", text):
        found.extend(span[1].replace("\\|", " ").split())      # an escaped table pipe is not a path
    found.extend(target for target in re.findall(r"\]\(([^)\s]+)\)", text))
    out = []
    for raw in found:
        token = raw.strip("'\"(),;:")
        token = token.split("#")[0]
        token = LINE_SUFFIX.sub("", token)      # run.py:12, as "where in the code" writes it, names run.py
        lowered = token.lower()
        if (not token or "://" in token or token.startswith(("-", "mailto:", "#", "~")) or any(char in token for char in "<>{}$*?%=|")
                or not ("/" in token or "\\" in token or lowered.endswith(FILE_SUFFIXES))):
            continue
        token = token.replace("\\", "/")
        if (lowered in FILE_SUFFIXES or token.split("/")[0] in EXCLUDED_DIRS or token in NOT_PROJECT_FILES
                or DRIVE_PATH.match(token)):
            continue      # a file type, a machine-local folder such as .git/, ReadmeBuilder's own file, or C:/...
        out.append(token)
    return out


def _known(scan: ProjectScan) -> frozenset[str]:
    """Every listed file and every folder above one, relative to the project root, with "." for the root."""
    known = {"."}
    for path in scan.listing.files:
        text = path.as_posix()
        known.add(text)
        while "/" in text:
            text = text.rsplit("/", 1)[0]
            known.add(text)
    return frozenset(known)


def _exists(root: Path, base: PurePosixPath, reference: str, known: frozenset[str] = frozenset()) -> bool:
    """Whether reference, read from a README in base, names something in or outside the project.

    Paths the scan listed are answered from known without touching the disk; anything else (an
    excluded or ignored file, or a path through a link) is checked on disk as before.
    """
    relative_text = reference.lstrip("/")
    for start in (base.as_posix(), ""):
        joined = posixpath.normpath(posixpath.join(start, relative_text) if start not in ("", ".") else relative_text)
        if joined in known:
            return True
    relative = PurePosixPath(relative_text)
    for start in (base, PurePosixPath()):
        target = (root / start / relative).resolve()
        if target != root and root not in target.parents:
            return True      # outside the project: not this check's business
        if target.exists():
            return True
    return False


TEST_COUNT = re.compile(r"\b(\d+) tests? in (\d+) (?:test )?files?\b")
TABLE_ROW = re.compile(r"^\|\s*`([^`|]+)`\s*\|\s*(\d+)\s*\|\s*$")
PYTHON_LINE = re.compile(r"\bPython (\d+\.\d+) or newer\b")
DRIVE_PATH = re.compile(r"^[A-Za-z]:/")
LINE_SUFFIX = re.compile(r":\d+$")
WRITTEN_BY = re.compile(r"^<!-- (?:Draft written|Written) by ReadmeBuilder\b")
def _commands(text: str, run_command: str) -> str:
    """The lines of fenced blocks that start the program, as code spans, so their options are checked too."""
    out, inside = [], False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            inside = not inside
        elif inside and run_command and stripped.startswith(run_command + " "):
            out.append(f"`{stripped}`")
    return "\n".join(out)


def _options_cells(text: str) -> set[str] | None:
    """Every flag named in the first column of an "| Option |" table, or None when there is no such table."""
    found, inside = None, False
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^\|\s*Option\s*\|", stripped):
            found, inside = found or set(), True
        elif inside and stripped.startswith("|"):
            cells = stripped.strip("|").split("|")
            found.update(re.findall(r"`([^`]+)`", cells[0]))
        else:
            inside = False
    return found


def drifted_facts(scan: ProjectScan, text: str) -> tuple[str, ...]:
    """Facts a root README states that the project no longer matches: test counts, the test table, options, Python."""
    meta, out = scan.metadata, []
    prose = _outside_fences(text)
    if meta.test_files:
        for tests, files in sorted(set(TEST_COUNT.findall(prose))):
            if (int(tests), int(files)) != (meta.test_functions, meta.test_files):
                out.append(f"says {tests} tests in {files} files; the project has {meta.test_functions} in {meta.test_files}")
    for line in prose.splitlines():
        row = TABLE_ROW.match(line.strip())
        module = scan.module(row.group(1)) if row else None
        if module and is_test_path(module.path) and int(row.group(2)) != module.test_count:
            out.append(f"lists {module.path} with {row.group(2)} tests; it has {module.test_count}")
    listed = _options_cells(prose)
    if listed is not None and scan.python.options:
        actual = {flag for option in scan.python.options for flag in option.flags}
        missing, gone = sorted(actual - listed), sorted(listed - actual)
        if missing:
            out.append("does not list the options " + ", ".join(missing))
        if gone:
            out.append("lists options the code no longer declares: " + ", ".join(gone))
    if meta.python_requires and meta.python_requires[0].isdigit():
        for stated in sorted(set(PYTHON_LINE.findall(prose))):
            if stated != meta.python_requires:
                out.append(f"says Python {stated} or newer; the code requires {meta.python_requires}")
    out += code_claims(scan, prose + "\n" + _commands(text, scan.run_command))
    return tuple(out)


def _without_comment(text: str) -> str:
    lines = text.split("\n")
    if lines and WRITTEN_BY.match(lines[0]):
        lines = lines[1:]
    return "\n".join(lines).strip("\n")


def draft_diff(existing: str, draft: str, name: str = "README.md") -> str:
    """A unified diff from existing to draft, leaving out either one's ReadmeBuilder first-line comment; "" when they match."""
    body = _without_comment(draft) + "\n"
    kept = _without_comment(existing)
    before = kept + "\n" if kept.strip() else ""
    return "".join(difflib.unified_diff(before.splitlines(keepends=True), body.splitlines(keepends=True),
                                        fromfile=name, tofile=f"{name} (draft)"))


def check_readmes(scan: ProjectScan) -> tuple[ReadmeCheck, ...]:
    root = scan.root.resolve()
    known = _known(scan)

    def check(path: PurePosixPath) -> ReadmeCheck:
        text = read_text(root.joinpath(*path.parts))
        missing_sections: tuple[str, ...] = ()
        if len(path.parts) == 1:
            headings = _headings(text)
            if readme_lead(text.split("\n## ", 1)[0]):
                headings.add("overview")      # an untitled opening paragraph is the overview
            missing_sections = tuple(title for title, others in README_SECTIONS
                                     if title.lower() not in headings and not headings & set(others))
        missing = []
        for reference in _candidates(_outside_fences(text)):
            named = reference.rstrip("/")
            if named == scan.repository_path or ("/" in named and PurePosixPath(named).name == root.name):
                continue      # the project's own folder in its repository, as Quick Start names it, even from a copy
            if reference not in missing and not _exists(root, path.parent, reference, known):
                missing.append(reference)
        current = scan.metadata.version
        versions = sorted({found for found in VERSION_PATTERN.findall(text) if current and found != current})
        return ReadmeCheck(
            path=path.as_posix(), missing_sections=missing_sections, missing_references=tuple(missing[:MAX_REPORTED]),
            other_versions=tuple(versions), todo_markers=text.count(TODO_MARKER),
            written_by_readmebuilder=bool(WRITTEN_BY.match(text.split("\n", 1)[0])),
            drifted_facts=drifted_facts(scan, text) if len(path.parts) == 1 else (),
            keep_problems=kept_blocks(text)[1],
        )
    return tuple(ordered_map(check, [path for path in scan.listing.files if path.name.lower() == "readme.md"]))
