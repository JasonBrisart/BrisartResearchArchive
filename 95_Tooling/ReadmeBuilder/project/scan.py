"""
File: project/scan.py

Purpose
-------
Scan a project once and hold everything the three documents describe (ProjectScan): its
  readable name, the files and tree from project/files.py, the Python analysis from
  project/python_code.py, file-type counts, top-level components, license, version, and
  dependency files, whether it has a window or a command line, what kind of project it is, and
  the description taken from its main entry point. Version 1.0.0 analyzed every Python file three
  times, once per document; the documents now share this one scan.

Communication / relationships
-----------------------------
Imports project/files.py (list_project) and project/python_code.py (analyze_python). Imported by
  documents/build.py (scan_project, validate_root) and by documents/readme.py,
  documents/analysis.py, and documents/manifest.py (ProjectScan, for type annotations).

Settings / parameters
---------------------
validate_root resolves the folder and refuses one that is missing or is a file. readable_name
  turns a folder name into a title: separators (_ - .) become spaces, a word that already has
  capitals keeps them (ReadmeBuilder stays ReadmeBuilder), known short words take their usual
  form (API, CLI, GUI, JSON, CSV, AI, UI, URL, PDF, ID), and other words are capitalized.
  LICENSE_NAMES and VERSION_NAMES are the root files looked for, case-insensitively.
  EXAMPLES_PER_COMPONENT (5) caps the example files listed per top-level folder.

Edge cases
----------
has_window is true when a non-test module imports tkinter; has_command_line when one uses
  argparse or sys.argv. A main block alone does not make a command line. The description is the
  Purpose (or first docstring paragraph) of the best entry point, else of the first module that
  has one, else empty, and the README then uses a sentence built from project_type. created is
  local time on a 12-hour clock with the zone name, such as 2026-12-19 08:06:11 PM EST.

Known limitations
-----------------
Only Python is analyzed in depth; other languages are counted by extension and appear in the
  tree. The kind of project is inferred from those signals and can be wrong. The zone name in
  created comes from the operating system: Linux and macOS give an abbreviation such as EST,
  while Windows usually gives the full name, such as Eastern Standard Time.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from project.scan import scan_project, validate_root

    scan = scan_project(validate_root(Path("/path/to/project")))
    print(scan.name, scan.project_type, scan.python.entry_points)
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
import datetime
import re

from project.files import ProjectFiles, list_project
from project.python_code import PythonSummary, analyze_python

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
    extension_counts: dict[str, int]
    components: tuple[Component, ...]
    root_files: frozenset[str] = field(default_factory=frozenset)   # lower-case names of files directly in the root
    license_file: str = ""
    version_file: str = ""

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
    def description(self) -> str:
        by_path = {module.path: module for module in self.python.modules}
        if self.entry_point and by_path[self.entry_point].purpose:
            return by_path[self.entry_point].purpose
        return next((module.purpose for module in self.python.modules if module.purpose and not module.error), "")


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


def scan_project(root: Path) -> ProjectScan:
    listing = list_project(root)
    root_files = frozenset(path.name.lower() for path in listing.files if len(path.parts) == 1)
    original = {path.name.lower(): path.name for path in listing.files if len(path.parts) == 1}
    return ProjectScan(
        root=root,
        name=readable_name(root.name),
        created=datetime.datetime.now().astimezone().strftime("%Y-%m-%d %I:%M:%S %p %Z"),
        listing=listing,
        python=analyze_python(root, listing.files),
        extension_counts=dict(sorted(Counter(path.suffix.lower() or "(no extension)" for path in listing.files).items())),
        components=_components(listing.files),
        root_files=root_files,
        license_file=next((original[name] for name in LICENSE_NAMES if name in root_files), ""),
        version_file=next((original[name] for name in VERSION_NAMES if name in root_files), ""),
    )
