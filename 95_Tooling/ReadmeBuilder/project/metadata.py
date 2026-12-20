"""
File: project/metadata.py

Purpose
-------
Find what a project already says about itself, so the README repeats the project's own facts
  instead of guessing: its name, version, author, and one-line description; the Python version it
  needs; how it is installed; how its tests are run; where its changelog is and what the latest
  entry is called; and what its existing README.md says first.

Communication / relationships
-----------------------------
Imports project/python_code.py (PythonSummary, is_test_path, paragraphs). Imported by
  project/scan.py (read_metadata, ProjectMetadata), which stores the result on ProjectScan for
  every document; documents/folders.py and documents/check.py (read_text, readme_lead); and
  tests/test_metadata.py (readme_lead, changelog_latest).

Settings / parameters
---------------------
Sources, first found wins, each recorded in ProjectMetadata.sources:
  - name, version, author: the identity constants (APP_NAME, __title__, APP_VERSION, __version__,
    VERSION, AUTHOR, __author__) of a root version.py, then of the main entry point, then of any
    other non-test module; then pyproject.toml ([project] name, version, authors); then
    package.json (name, version, author); and, for the name only, the title of README.md.
  - description: pyproject.toml or package.json "description". (The README's overview prefers the
    existing README.md's lead paragraph; see ProjectScan.description_and_source in
    project/scan.py.)
  - Python version: the highest sys.version_info comparison in non-test code, else
    requires-python in pyproject.toml.
  - install: requirements.txt, then pyproject.toml, then package.json, else none.
  - tests: the test files under tests/ or test/ (or named test_*.py / *_test.py) and the test_*
    functions in them. The command is python -m pytest when any test imports pytest, else
    python -m unittest discover -s <folder> for a tests or test folder, else python -m unittest.
  - changelog: CHANGELOG.md, CHANGELOG, CHANGES.md, HISTORY.md, or RELEASE_NOTES.md (any case) in
    the root, then in docs/ or doc/. Its latest entry is the first level-2 heading.
  - existing README: README.md in the root; its title is the first level-1 heading, and its lead
    is the first paragraph after the title that is not a heading, quote, image, badge, HTML
    comment, list, table, or the standard layout's byline (BYLINE: "Version" and one word, such as
    "Version 1.4.0" or a link to version.py, alone or followed by " · " and the author).
read_text(path), readme_title(text), readme_lead(text), and changelog_latest(text) are the
  single-file readers behind these rules; read_text returns "" for a file it will not read.
  MAX_READ_BYTES (1,000,000) caps every file read here.

Edge cases
----------
A file that is missing, too large, unreadable, or malformed (pyproject.toml that is not TOML,
  package.json that is not a JSON object) is ignored as if absent. pyproject.toml is read only
  where the standard library has tomllib (Python 3.11 and newer); on 3.10 it still counts for
  install, but its fields are not read. package.json "author" may be a string or an object with
  "name". Nothing here runs project code.

Known limitations
-----------------
setup.py and setup.cfg are not read. A version written as anything other than a plain string
  constant (computed, imported, read from a file) is not found. The changelog's latest entry is
  assumed to be its first level-2 heading, which is true for newest-first changelogs. A byline
  that gives only the author, with no version, cannot be told from an opening sentence and is
  taken as the lead.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from project.files import list_project
    from project.metadata import read_metadata
    from project.python_code import analyze_python
    root = Path("/path/to/project")
    listing = list_project(root)
    print(read_metadata(root, listing.files, analyze_python(root, listing.files)))
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
import json
import re

from project.python_code import PythonSummary, is_test_path, paragraphs

MAX_READ_BYTES = 1_000_000
CHANGELOG_NAMES = ("changelog.md", "changelog", "changes.md", "history.md", "release_notes.md")
DOC_FOLDERS = ("docs", "doc")
NAME_KEYS = ("APP_NAME", "__title__")
VERSION_KEYS = ("APP_VERSION", "__version__", "VERSION")
AUTHOR_KEYS = ("AUTHOR", "__author__")
BYLINE = re.compile(r"Version \S+( · .+)?$")      # the line under the title in the standard layout


@dataclass(frozen=True)
class ProjectMetadata:
    name: str = ""
    version: str = ""
    author: str = ""
    description: str = ""
    python_requires: str = ""          # "3.10" or a requires-python specifier such as ">=3.10"
    install: str = ""                  # "requirements.txt", "pyproject.toml", "package.json", or ""
    test_files: int = 0
    test_functions: int = 0
    test_command: str = ""
    changelog: str = ""                # path relative to the root, forward slashes
    changelog_latest: str = ""         # the first level-2 heading, without the ##
    readme_lead: str = ""
    npm_scripts: tuple[str, ...] = ()
    sources: dict[str, str] = field(default_factory=dict)


def read_text(path: Path) -> str:
    try:
        if path.stat().st_size > MAX_READ_BYTES:
            return ""
        return path.read_bytes().decode("utf-8-sig", errors="replace")
    except OSError:
        return ""


def _pyproject(root: Path) -> dict:
    try:
        import tomllib
    except ImportError:
        return {}
    try:
        project = tomllib.loads(read_text(root / "pyproject.toml")).get("project", {})
    except (tomllib.TOMLDecodeError, AttributeError):
        return {}
    return project if isinstance(project, dict) else {}


def _package_json(root: Path) -> dict:
    try:
        data = json.loads(read_text(root / "package.json") or "{}")
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def readme_lead(text: str) -> str:
    """The first ordinary paragraph after a README's title, past a byline such as 'Version 1.4.0 · Jane Doe'."""
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    in_fence = False
    lines = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            lines.append("")
            continue
        lines.append("" if in_fence else line)
    for paragraph in paragraphs("\n".join(lines)):
        if (not paragraph.startswith(("#", ">", "!", "[!", "<", "-", "*", "|", "=")) and not re.match(r"\d+\. ", paragraph)
                and not BYLINE.match(paragraph)):
            return paragraph
    return ""


def readme_title(text: str) -> str:
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return next((line[2:].strip() for line in body.splitlines() if line.startswith("# ")), "")


def changelog_latest(text: str) -> str:
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
        elif not in_fence and line.startswith("## "):
            return line[3:].strip()
    return ""


def read_metadata(root: Path, files: tuple[PurePosixPath, ...], python: PythonSummary) -> ProjectMetadata:
    sources: dict[str, str] = {}
    found: dict[str, str] = {}
    root_names = {path.name.lower(): path.as_posix() for path in files if len(path.parts) == 1}

    modules = [module for module in python.modules if not module.error and not is_test_path(module.path)]
    ordered = sorted(modules, key=lambda module: (module.path.lower() != "version.py",
                                                  module.path != (python.entry_points[0] if python.entry_points else ""),
                                                  module.path.lower()))
    for key, names in (("name", NAME_KEYS), ("version", VERSION_KEYS), ("author", AUTHOR_KEYS)):
        for module in ordered:
            value = next((module.identity[name] for name in names if module.identity.get(name)), "")
            if value:
                found[key], sources[key] = value, module.path
                break

    pyproject = _pyproject(root) if "pyproject.toml" in root_names else {}
    package = _package_json(root) if "package.json" in root_names else {}
    authors = pyproject.get("authors")
    pyproject_author = authors[0].get("name", "") if isinstance(authors, list) and authors and isinstance(authors[0], dict) else ""
    package_author = package.get("author", "")
    package_author = package_author.get("name", "") if isinstance(package_author, dict) else package_author
    for key, candidates in (
        ("name", (("pyproject.toml", pyproject.get("name")), ("package.json", package.get("name")))),
        ("version", (("pyproject.toml", pyproject.get("version")), ("package.json", package.get("version")))),
        ("author", (("pyproject.toml", pyproject_author), ("package.json", package_author))),
        ("description", (("pyproject.toml", pyproject.get("description")), ("package.json", package.get("description")))),
    ):
        if key not in found:
            for source, value in candidates:
                if isinstance(value, str) and value.strip():
                    found[key], sources[key] = " ".join(value.split()), source
                    break

    requires = ""
    if python.python_requires:
        requires = ".".join(str(part) for part in python.python_requires)
        sources["python_requires"] = "a sys.version_info check"
    elif isinstance(pyproject.get("requires-python"), str):
        requires = pyproject["requires-python"].strip()
        sources["python_requires"] = "pyproject.toml"

    install = next((name for name in ("requirements.txt", "pyproject.toml", "package.json") if name in root_names), "")

    tests = [module for module in python.modules if is_test_path(module.path)]
    test_folder = next((folder for folder in ("tests", "test") if any(module.path.split("/")[0] == folder for module in tests)), "")
    if not tests:
        command = ""
    elif any(module.uses_pytest for module in tests):
        command = "python -m pytest"
    elif test_folder:
        command = f"python -m unittest discover -s {test_folder}"
    else:
        command = "python -m unittest"

    changelog = next((root_names[name] for name in CHANGELOG_NAMES if name in root_names), "")
    if not changelog:
        for folder in DOC_FOLDERS:
            names = {path.name.lower(): path.as_posix() for path in files
                     if len(path.parts) == 2 and path.parts[0].lower() == folder}
            changelog = next((names[name] for name in CHANGELOG_NAMES if name in names), "")
            if changelog:
                break

    scripts = package.get("scripts")
    readme = read_text(root / root_names["readme.md"]) if "readme.md" in root_names else ""
    if "name" not in found and readme_title(readme):
        found["name"], sources["name"] = readme_title(readme), "README.md"
    return ProjectMetadata(
        name=found.get("name", ""), version=found.get("version", ""), author=found.get("author", ""),
        description=found.get("description", ""), python_requires=requires, install=install,
        test_files=len(tests), test_functions=sum(module.test_count for module in tests), test_command=command,
        changelog=changelog,
        changelog_latest=changelog_latest(read_text(root.joinpath(*PurePosixPath(changelog).parts))) if changelog else "",
        readme_lead=readme_lead(readme) if readme else "",
        npm_scripts=tuple(sorted(key for key in scripts if isinstance(key, str))) if isinstance(scripts, dict) else (),
        sources=sources,
    )
