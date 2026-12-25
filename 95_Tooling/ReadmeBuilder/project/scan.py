"""
File: project/scan.py

Purpose
-------
Scan a project once and hold everything the documents describe (ProjectScan): the files and tree
  from project/files.py, the Python analysis from project/python_code.py, the project's own facts
  from project/metadata.py, file-type counts, top-level components, license and version files,
  whether it has a window or a command line, what kind of project it is, the description the
  README opens with, and what the program does when it runs (steps and touches, from
  project/behaviour.py). Every document in a run is built from this one scan.

Communication / relationships
-----------------------------
Imports project/files.py (list_project), project/python_code.py (analyze_python),
  project/cache.py (for_root, the remembered modules of the folder being scanned),
  project/bcc_code.py (analyze_bcc, BccModule), project/git.py (repository_root),
  project/behaviour.py (trace, touches, Action, Step), and project/metadata.py (read_metadata,
  is_placeholder). Imported by documents/build.py and cli.py (scan_project,
  validate_root); by documents/readme.py, documents/folders.py, documents/check.py,
  documents/analysis.py, documents/guide.py, and documents/manifest.py (ProjectScan); by
  documents/collection.py (ProjectScan, readable_name, for a collection's default title); and by
  the tests.

Settings / parameters
---------------------
scan_project(root, gitignore=False) returns ProjectScan, applying .gitignore rules to the walk when
  gitignore is True (ProjectScan.gitignore records it); validate_root resolves the folder and
  refuses one that is missing or is a file. The project's name is its own APP_NAME or __title__
  constant, pyproject.toml or package.json name, the title of its existing README.md, else
  readable_name(folder): separators (_ - .) become spaces, a word that already has capitals keeps
  them (ReadmeBuilder stays ReadmeBuilder), known short words take their usual form (API, CLI, GUI,
  JSON, CSV, AI, UI, URL, PDF, ID), and other words are capitalized. LICENSE_NAMES and VERSION_NAMES
  are the root files looked for, case-insensitively. When the project folder has no license file and
  sits inside a repository (project/git.py repository_root), the repository root's license is used
  instead: license_file is then a relative path such as ../../LICENSE.md and license_inherited is
  true. repository_path is the project folder relative to that repository root, such as
  95_Tooling/ReadmeBuilder ("" when the project is the root, None when no repository holds it), so
  a README can say which folder of the published repository to open even when it was written from
  a copy. Components group the files by top-level folder (root files as "(root files)"), largest
  first; EXAMPLES_PER_COMPONENT (5) caps the example files listed for each. bcc holds every .bcc
  file read by project/bcc_code.py; bcc_module(path) finds one, as module(path) finds a Python one.
  run_command is how the entry point is started (python run.py, quoted when the path has a space;
  python -m package for a package's __main__.py; "" with no entry point), and example_command the first indented python command in the entry
  point's Examples section that is more than run_command, or "".

  reused_files is how many Python files came from project/cache.py instead of being parsed again;
  documents/build.py adds them up for the summary a run prints.
The description, first found wins, with its source in description_source: the lead paragraph of
  the existing README.md ("README.md"), the pyproject.toml or package.json description, the
  Purpose of the main entry point, the Purpose of the first non-test module that has one; a
  Purpose counts only when it is not a placeholder and has at least MIN_PURPOSE_WORDS words
  (_says_something), so "Helpers." does not describe a project. Else empty, and
  documents/narrative.py writes one from the code; short_description keeps the first shorter
  Purpose as the last resort. steps (the trace from the entry point) and touches (everything the
  non-test code reads, writes, and connects to) are worked out once per scan, on first use.

Edge cases
----------
has_window is true when a non-test module imports tkinter; has_command_line when one uses
  argparse or sys.argv. A main block alone does not make a command line. created is local time on
  a 12-hour clock with the zone name, such as 2026-12-19 08:06:11 PM EST.

Known limitations
-----------------
Python is analyzed in depth and BCC for its headers and jobs; other languages are counted by
  extension and appear in the tree. The kind of project is inferred from those signals and can be
  wrong. The zone name in created comes from the operating system: Linux and macOS give an
  abbreviation such as EST, while Windows usually gives the full name, such as Eastern Standard
  Time.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from project.scan import scan_project, validate_root
    scan = scan_project(validate_root(Path("/path/to/project")))
    print(scan.name, scan.metadata.version, scan.project_type, scan.python.entry_points)
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path, PurePosixPath
import datetime
import os
import re

from project.bcc_code import BccModule, analyze_bcc
from project.behaviour import Action, Step, touches, trace
from project.cache import for_root
from project.files import ProjectFiles, list_project
from project.git import repository_root
from project.metadata import ProjectMetadata, is_placeholder, read_metadata
from project.python_code import MIN_PURPOSE_WORDS, ModuleInfo, PythonSummary, analyze_python, is_test_path

LICENSE_NAMES = ("license", "license.md", "license.txt", "copying", "copying.txt")
VERSION_NAMES = ("version.py", "version.txt", "version", "pyproject.toml", "package.json")
KNOWN_WORDS = {"api": "API", "cli": "CLI", "gui": "GUI", "json": "JSON", "csv": "CSV", "ai": "AI", "ui": "UI",
               "url": "URL", "pdf": "PDF", "id": "ID"}
EXAMPLES_PER_COMPONENT = 5


@dataclass(frozen=True)
class Component:
    name: str
    file_count: int
    extensions: dict[str, int]
    examples: tuple[str, ...]


@dataclass(frozen=True)
class ProjectScan:
    root: Path
    name: str
    created: str
    listing: ProjectFiles
    python: PythonSummary
    metadata: ProjectMetadata
    extension_counts: dict[str, int]
    components: tuple[Component, ...]
    root_files: frozenset[str]          # lower-case names of files directly in the root
    license_file: str = ""
    version_file: str = ""
    license_inherited: bool = False     # license_file is the repository root's, written relative to root
    bcc: tuple[BccModule, ...] = ()     # every .bcc file read by project/bcc_code.py
    gitignore: bool = False             # the walk applied .gitignore rules
    repository_path: str | None = None  # the project folder relative to its Git repository root ("" at the root); None outside one
    reused_files: int = 0               # Python files taken from project/cache.py instead of being parsed again

    @cached_property
    def steps(self) -> tuple[Step, ...]:
        """The steps the program takes from its entry point (project/behaviour.py trace), worked out once per scan."""
        return trace(self.python.modules, self.entry_point) if self.entry_point else ()

    @cached_property
    def touches(self) -> tuple[Action, ...]:
        """Everything the non-test code reads, writes, and connects to (project/behaviour.py touches), once per scan."""
        return touches(self.python.modules, self.entry_point, is_test_path)

    @property
    def has_window(self) -> bool:
        return self.python.uses_tkinter

    @property
    def has_command_line(self) -> bool:
        return self.python.uses_command_line

    @property
    def entry_point(self) -> str:
        return self.python.entry_points[0] if self.python.entry_points else ""

    @property
    def has_readme(self) -> bool:
        return "readme.md" in self.root_files

    def module(self, path: str) -> ModuleInfo | None:
        return next((module for module in self.python.modules if module.path == path), None)

    def bcc_module(self, path: str) -> BccModule | None:
        return next((module for module in self.bcc if module.path == path), None)

    @property
    def project_type(self) -> str:
        uses_python = ".py" in self.extension_counts
        web = {".html", ".css", ".js", ".ts", ".jsx", ".tsx"} & set(self.extension_counts)
        if self.has_window and self.has_command_line:
            return "Python application with a desktop window and a command line"
        if self.has_window:
            return "Python desktop application"
        if self.has_command_line:
            return "Python command-line tool"
        if uses_python and self.entry_point:
            return "Python program"
        if uses_python:
            return "Python library"
        if web:
            return "web project"
        return "project"

    @property
    def run_command(self) -> str:
        """How the entry point is started: python PATH, quoted when the path has a space; "" without one."""
        path = self.entry_point
        if not path:
            return ""
        parts = PurePosixPath(path).parts
        if parts[-1] == "__main__.py" and len(parts) > 1 and " " not in path:     # a package run as python -m package
            return "python -m " + ".".join(parts[:-1])
        return f'python "{path}"' if " " in path else f"python {path}"

    @property
    def example_command(self) -> str:
        """The first python command in the entry point's Examples that adds something to run_command; else ""."""
        entry = self.module(self.entry_point) if self.entry_point else None
        for line in (entry.sections.get("Examples", "") if entry else "").splitlines():
            stripped = line.strip()
            if line.startswith("    ") and stripped.startswith(("python ", "py ")) and stripped != self.run_command:
                return stripped
        return ""

    @property
    def description_and_source(self) -> tuple[str, str]:
        if self.metadata.readme_lead:
            return self.metadata.readme_lead, "README.md"
        if self.metadata.description:
            return self.metadata.description, self.metadata.sources.get("description", "")
        entry = self.module(self.entry_point) if self.entry_point else None
        if entry and _says_something(entry.purpose):
            return entry.purpose, entry.path
        module = next((module for module in self.python.modules
                       if not module.error and _says_something(module.purpose) and not is_test_path(module.path)), None)
        return (module.purpose, module.path) if module else ("", "")

    @property
    def short_description(self) -> tuple[str, str]:
        """A module Purpose too short to describe the project ("Helpers."), with its file: the last resort when neither
        the project's documents nor its code say what it is."""
        module = next((module for module in self.python.modules
                       if not module.error and module.purpose and not is_placeholder(module.purpose)
                       and not is_test_path(module.path)), None)
        return (module.purpose, module.path) if module else ("", "")

    @property
    def description(self) -> str:
        return self.description_and_source[0]


def _says_something(purpose: str) -> bool:
    """A module Purpose long enough to describe a project: not a placeholder, at least MIN_PURPOSE_WORDS words."""
    return bool(purpose) and not is_placeholder(purpose) and len(purpose.split()) >= MIN_PURPOSE_WORDS


def validate_root(root: Path) -> Path:
    root = Path(root).expanduser()
    if not root.exists():
        raise FileNotFoundError(f"Folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Not a folder: {root}")
    return root.resolve()


def readable_name(folder: str) -> str:
    words = [word for word in re.split(r"[\s_\-.]+", folder) if word]
    if not words:
        return "Project"
    shown = []
    for word in words:
        if word.lower() in KNOWN_WORDS:
            shown.append(KNOWN_WORDS[word.lower()])
        elif any(char.isupper() for char in word):
            shown.append(word)
        else:
            shown.append(word[:1].upper() + word[1:])
    return " ".join(shown)


def _components(files: tuple[PurePosixPath, ...]) -> tuple[Component, ...]:
    grouped: dict[str, list[PurePosixPath]] = {}
    for path in files:
        grouped.setdefault(path.parts[0] if len(path.parts) > 1 else "(root files)", []).append(path)
    components = [
        Component(
            name, len(paths), dict(sorted(Counter(path.suffix.lower() or "(no extension)" for path in paths).items())),
            tuple(path.as_posix() for path in paths[:EXAMPLES_PER_COMPONENT]),
        )
        for name, paths in grouped.items()
    ]
    return tuple(sorted(components, key=lambda component: (-component.file_count, component.name.lower())))


def _root_license(root: Path) -> str:
    """A license file in the repository root above root, as a relative path with forward slashes, or ""."""
    repository = repository_root(root)
    if repository is None or repository == root:
        return ""
    try:
        with os.scandir(repository) as iterator:
            names = {entry.name.lower(): entry.name for entry in iterator if entry.is_file(follow_symlinks=False)}
    except OSError:
        return ""
    found = next((names[name] for name in LICENSE_NAMES if name in names), "")
    return PurePosixPath(*Path(os.path.relpath(repository / found, root)).parts).as_posix() if found else ""


def _repository_path(root: Path) -> str | None:
    """root relative to the Git repository holding it, with forward slashes ("" for the root itself); None outside a repository."""
    repository = repository_root(root)
    if repository is None:
        return None
    return PurePosixPath(*Path(os.path.relpath(root, repository)).parts).as_posix() if repository != root else ""


def scan_project(root: Path, gitignore: bool = False) -> ProjectScan:
    listing = list_project(root, gitignore)
    cache = for_root(root)
    python = analyze_python(root, listing.files, cache)
    metadata = read_metadata(root, listing.files, python)
    root_files = frozenset(path.name.lower() for path in listing.files if len(path.parts) == 1)
    original = {path.name.lower(): path.name for path in listing.files if len(path.parts) == 1}
    own_license = next((original[name] for name in LICENSE_NAMES if name in root_files), "")
    inherited = "" if own_license else _root_license(root)
    return ProjectScan(
        root=root,
        name=metadata.name or readable_name(root.name),
        created=datetime.datetime.now().astimezone().strftime("%Y-%m-%d %I:%M:%S %p %Z"),
        listing=listing,
        python=python,
        metadata=metadata,
        extension_counts=dict(sorted(Counter(path.suffix.lower() or "(no extension)" for path in listing.files).items())),
        components=_components(listing.files),
        root_files=root_files,
        license_file=own_license or inherited,
        version_file=next((original[name] for name in VERSION_NAMES if name in root_files), ""),
        license_inherited=bool(inherited and not own_license),
        bcc=analyze_bcc(root, listing.files),
        gitignore=gitignore,
        repository_path=_repository_path(root),
        reused_files=cache.hits,
    )
