"""
File: documents/check.py

Purpose
-------
Check every README.md already in the project against the project as it is now, so stale
  documentation is found before it misleads anyone: which standard sections the root README lacks,
  which files and paths it mentions that no longer exist, which version numbers it gives that
  differ from the project's current version, and how many To do markers were never filled in.

Communication / relationships
-----------------------------
Imports project/scan.py (ProjectScan), project/metadata.py (read_text, readme_lead),
  documents/standard.py (README_SECTIONS), and documents/markdown.py (TODO_MARKER). Imported by
  documents/build.py (check_readmes) and documents/collection.py (ReadmeCheck); the results appear
  in README_ANALYSIS.md (documents/analysis.py) and the manifest (documents/manifest.py).
  tests/test_documents.py exercises it through create_readme_draft, including against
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
check_readmes(scan) returns one ReadmeCheck per README.md, in tree order: path,
  missing_sections, missing_references, other_versions, todo_markers, and
  written_by_readmebuilder; ReadmeCheck.clean is true when the first four are all empty.

Edge cases
----------
Text inside fenced code blocks is not checked for references (examples often name files that
  are created later), but version mentions are. URLs, anchors, options (-x), placeholders (<...>,
  {...}, $VAR), wildcards, pipes (including a table's escaped \\|, as in a signature written
  Path \\| None), and paths that would leave the project are ignored. A README written
  by ReadmeBuilder and published unedited is recognised by its first-line comment.

Known limitations
-----------------
A file mentioned by name alone, without a path, is looked for only where the README is and in
  the root, so a README that names a deep file by bare name is reported even when the file exists.
  Older version numbers mentioned on purpose (in a history section) are reported too; they are
  for a person to judge.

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
import re

from documents.markdown import TODO_MARKER
from documents.standard import README_SECTIONS
from project.metadata import read_text, readme_lead
from project.scan import ProjectScan

FILE_SUFFIXES = (".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".ini", ".cfg", ".bat", ".ps1", ".sh",
                 ".html", ".css", ".js", ".ts", ".csv", ".png", ".jpg", ".svg", ".zip", ".exe", ".docx", ".pdf",
                 ".bcc", ".log", ".xml", ".sql")
MAX_REPORTED = 25
VERSION_PATTERN = re.compile(r"(?:\bv|\b[Vv]ersion\s+)(\d+\.\d+\.\d+)\b")


@dataclass(frozen=True)
class ReadmeCheck:
    path: str
    missing_sections: tuple[str, ...]
    missing_references: tuple[str, ...]
    other_versions: tuple[str, ...]
    todo_markers: int
    written_by_readmebuilder: bool

    @property
    def clean(self) -> bool:
        return not (self.missing_sections or self.missing_references or self.other_versions or self.todo_markers)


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
        lowered = token.lower()
        if (not token or "://" in token or token.startswith(("-", "mailto:", "#", "~")) or any(char in token for char in "<>{}$*?%=|")
                or not ("/" in token or "\\" in token or lowered.endswith(FILE_SUFFIXES))):
            continue
        out.append(token.replace("\\", "/"))
    return out


def _exists(root: Path, base: PurePosixPath, reference: str) -> bool:
    relative = PurePosixPath(reference.lstrip("/"))
    for start in (base, PurePosixPath()):
        target = (root / start / relative).resolve()
        if target != root and root not in target.parents:
            return True      # outside the project: not this check's business
        if target.exists():
            return True
    return False


def check_readmes(scan: ProjectScan) -> tuple[ReadmeCheck, ...]:
    results = []
    root = scan.root.resolve()
    for path in scan.listing.files:
        if path.name.lower() != "readme.md":
            continue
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
            if reference not in missing and not _exists(root, path.parent, reference):
                missing.append(reference)
        current = scan.metadata.version
        versions = sorted({found for found in VERSION_PATTERN.findall(text) if current and found != current})
        results.append(ReadmeCheck(
            path=path.as_posix(), missing_sections=missing_sections, missing_references=tuple(missing[:MAX_REPORTED]),
            other_versions=tuple(versions), todo_markers=text.count(TODO_MARKER),
            written_by_readmebuilder="Draft written by ReadmeBuilder" in text.split("\n", 1)[0],
        ))
    return tuple(results)
