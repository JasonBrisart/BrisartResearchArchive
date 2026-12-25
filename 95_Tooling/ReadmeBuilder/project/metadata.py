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
  project/scan.py (read_metadata, ProjectMetadata, is_placeholder), which stores the result on ProjectScan for
  every document; documents/folders.py and documents/check.py (read_text, readme_lead);
  documents/readme.py, cli.py, and gui/window.py (read_text); documents/narrative.py (is_placeholder,
  so a placeholder docstring is described from the code); and tests/test_metadata.py
  (readme_lead, changelog_entries, changelog_latest, OVERVIEW_HEADINGS).

Settings / parameters
---------------------
read_metadata(root, files, python) returns ProjectMetadata. Sources, first found wins, each
  recorded in ProjectMetadata.sources:
  - name, version, author, affiliation, repository_url: the identity constants (APP_NAME,
    __title__, APP_VERSION, __version__, VERSION, AUTHOR, __author__, AFFILIATION, REPOSITORY_URL)
    of a root version.py, then of the main entry point, then of any other non-test module; then
    pyproject.toml ([project] name, version, authors, and the Repository, Source, or Homepage
    url); then package.json (name, version, author, repository); and, for the name only, the
    title of README.md.
  - description: pyproject.toml or package.json "description". (The README's overview prefers the
    existing README.md's lead paragraph; see ProjectScan.description_and_source in
    project/scan.py.)
  - Python version: the highest sys.version_info comparison in non-test code, else
    requires-python in pyproject.toml.
  - install: requirements.txt, then pyproject.toml, then package.json, else none.
  - tests: the test files under tests/ or test/ (or named test_*.py / *_test.py) and the test_*
    functions in them; test_files counts only the files that hold at least one test, so a shared
    helper such as tests/support.py is not counted. The command is python -m pytest when any test
    imports pytest, else python -m unittest discover -s <folder> for a tests or test folder, else
    python -m unittest.
  - changelog: CHANGELOG.md, CHANGELOG, CHANGES.md, HISTORY.md, or RELEASE_NOTES.md (any case) in
    the root, then in docs/ or doc/. Its latest entry is the first level-2 heading, and
    changelog_recent holds the first MAX_RECENT (5).
  - existing README: README.md in the root; its title is the first level-1 heading, and its lead
    is the first paragraph after the title that is not a heading, quote, image, badge, HTML
    comment, list, table, or the standard layout's byline (BYLINE: "Version" and one word, such as
    "Version 1.4.0" or a link to version.py, alone or followed by " · " and the author).
    When that lead is the same as the lead of a README.md in one of the project's folders, the
    root README is a copy of a folder README, not a description of the project: the lead is
    dropped and sources["readme_lead"] names the folder README it matched. A lead that is a
    placeholder (is_placeholder) is dropped the same way, and so is a placeholder description in
    pyproject.toml or package.json.
is_placeholder(text) is true for text that stands in for a description without being one
  (PLACEHOLDER): it opens with TODO, TBD, FIXME, WIP, or XXX followed by punctuation or nothing,
  says "lorem ipsum", "coming soon", "work in progress", or "description goes here", is an
  instruction such as "Add a description" or "Write docs" and nothing more, or is only
  punctuation, "N/A", or "none". "TODO list manager" and "Write a README for each
  folder" are descriptions and are kept.
read_text(path), readme_title(text), readme_lead(text), changelog_entries(text, limit), and
  changelog_latest(text) are the single-file readers behind these rules; read_text returns "" for
  a file it will not read. MAX_READ_BYTES (1,000,000) caps every file read here.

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
AFFILIATION_KEYS = ("AFFILIATION",)
REPOSITORY_KEYS = ("REPOSITORY_URL",)
MAX_RECENT = 5
# The Overview section's heading and its accepted alternatives (documents/standard.py; a test keeps them equal).
OVERVIEW_HEADINGS = frozenset({"overview", "about", "introduction", "description", "what it does", "summary"})
KEPT_TEXT = re.compile(r"^\s*<!--\s*readmebuilder:keep\b.*?<!--\s*readmebuilder:end\s*-->", re.S | re.M)
BYLINE = re.compile(r"Version \S+( · .+)?$")      # the line under the title in the standard layout
PLACEHOLDER = re.compile(
    r"^\W*(?:(?:todo|tbd|tba|fixme|wip|xxx)\b\s*(?:[:\-\u2013\u2014!.]|$)"
    r"|(?:lorem ipsum|placeholder|coming soon|under construction|work in progress)\b"
    r"|(?:(?:short |brief )?description|summary|docs|documentation)(?: goes)? here\b"
    r"|(?:add|write|insert|put)(?: a| the| some| your)?(?: short| brief| project)? (?:description|docs|documentation|readme|summary)"
    r"(?: here| later| soon)?\W*$"
    r"|(?:a |the )?(?:short |brief )?description of (?:the |this )?(?:project|module|file|package|program)\W*$"
    r"|\.\.\.\W*$|(?:n/?a|none|empty|blank|description)\W*$)", re.IGNORECASE)


@dataclass(frozen=True)
class ProjectMetadata:
    name: str = ""
    version: str = ""
    author: str = ""
    affiliation: str = ""
    repository_url: str = ""
    description: str = ""
    python_requires: str = ""          # "3.10" or a requires-python specifier such as ">=3.10"
    install: str = ""                  # "requirements.txt", "pyproject.toml", "package.json", or ""
    test_files: int = 0
    test_functions: int = 0
    test_command: str = ""
    changelog: str = ""                # path relative to the root, forward slashes
    changelog_latest: str = ""         # the first level-2 heading, without the ##
    changelog_recent: tuple[str, ...] = ()   # up to MAX_RECENT level-2 headings, newest first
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
    """The first ordinary paragraph after a README's title, past the standard byline (version, author, affiliation)."""
    body = KEPT_TEXT.sub("", text)      # hand-kept blocks are the author's extras, not the project's description
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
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
        if paragraph.startswith("## ") and paragraph[3:].strip().lower() not in OVERVIEW_HEADINGS:
            return ""      # past the opening and the Overview section: anything later describes something else
        if (not paragraph.startswith(("#", ">", "!", "[!", "<", "-", "*", "|", "=")) and not re.match(r"\d+\. ", paragraph)
                and not BYLINE.match(paragraph)):
            return paragraph
    return ""


def is_placeholder(text: str) -> bool:
    """True for text that stands in for a description without being one: "TODO: write docs", "Description goes
    here", "TBD", "...", or nothing but punctuation."""
    stripped = text.strip()
    return not any(char.isalnum() for char in stripped) or bool(PLACEHOLDER.match(stripped))


def readme_title(text: str) -> str:
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return next((line[2:].strip() for line in body.splitlines() if line.startswith("# ")), "")


def changelog_entries(text: str, limit: int = MAX_RECENT) -> tuple[str, ...]:
    """The first limit level-2 headings outside code fences, without the ##."""
    found: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
        elif not in_fence and line.startswith("## "):
            found.append(line[3:].strip())
            if len(found) >= limit:
                break
    return tuple(found)


def changelog_latest(text: str) -> str:
    entries = changelog_entries(text, 1)
    return entries[0] if entries else ""


def read_metadata(root: Path, files: tuple[PurePosixPath, ...], python: PythonSummary) -> ProjectMetadata:
    sources: dict[str, str] = {}
    found: dict[str, str] = {}
    root_names = {path.name.lower(): path.as_posix() for path in files if len(path.parts) == 1}

    modules = [module for module in python.modules if not module.error and not is_test_path(module.path)]
    ordered = sorted(modules, key=lambda module: (module.path.lower() != "version.py",
                                                  module.path != (python.entry_points[0] if python.entry_points else ""),
                                                  module.path.lower()))
    for key, names in (("name", NAME_KEYS), ("version", VERSION_KEYS), ("author", AUTHOR_KEYS),
                       ("affiliation", AFFILIATION_KEYS), ("repository_url", REPOSITORY_KEYS)):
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
    urls = pyproject.get("urls")
    pyproject_repository = next((urls[key] for key in ("Repository", "Source", "Homepage")
                                 if isinstance(urls, dict) and isinstance(urls.get(key), str)), "")
    package_repository = package.get("repository", "")
    package_repository = package_repository.get("url", "") if isinstance(package_repository, dict) else package_repository
    for key, candidates in (
        ("name", (("pyproject.toml", pyproject.get("name")), ("package.json", package.get("name")))),
        ("version", (("pyproject.toml", pyproject.get("version")), ("package.json", package.get("version")))),
        ("author", (("pyproject.toml", pyproject_author), ("package.json", package_author))),
        ("repository_url", (("pyproject.toml", pyproject_repository), ("package.json", package_repository))),
        ("description", (("pyproject.toml", pyproject.get("description")), ("package.json", package.get("description")))),
    ):
        if key not in found:
            for source, value in candidates:
                if isinstance(value, str) and value.strip() and not (key == "description" and is_placeholder(value)):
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
    entries = changelog_entries(read_text(root.joinpath(*PurePosixPath(changelog).parts))) if changelog else ()
    readme = read_text(root / root_names["readme.md"]) if "readme.md" in root_names else ""
    lead = readme_lead(readme) if readme else ""
    copied = next((path.as_posix() for path in files if len(path.parts) > 1 and path.name.lower() == "readme.md"
                   and lead and readme_lead(read_text(root.joinpath(*path.parts))) == lead), "")
    if copied:
        lead = ""      # the root README repeats a folder README; it does not describe the project
        sources["readme_lead"] = f"ignored: same opening paragraph as {copied}"
    elif lead and is_placeholder(lead):
        sources["readme_lead"] = f"ignored: a placeholder, not a description ({lead[:60]})"
        lead = ""
    if "name" not in found and readme_title(readme):
        found["name"], sources["name"] = readme_title(readme), "README.md"
    return ProjectMetadata(
        name=found.get("name", ""), version=found.get("version", ""), author=found.get("author", ""),
        affiliation=found.get("affiliation", ""), repository_url=found.get("repository_url", ""),
        description=found.get("description", ""), python_requires=requires, install=install,
        test_files=sum(1 for module in tests if module.test_count), test_functions=sum(module.test_count for module in tests),
        test_command=command,
        changelog=changelog,
        changelog_latest=entries[0] if entries else "", changelog_recent=entries,
        readme_lead=lead,
        npm_scripts=tuple(sorted(key for key in scripts if isinstance(key, str))) if isinstance(scripts, dict) else (),
        sources=sources,
    )
