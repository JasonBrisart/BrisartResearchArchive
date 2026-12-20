"""
File: documents/readme.py

Purpose
-------
Write README_DRAFT.md for the whole project in the standard README layout: the same twelve
  sections, in the same order, for every project, filled from the project's own files and marked
  "To do" wherever the scan cannot know the answer. The author edits the draft and saves it as
  README.md.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/files.py (visible),
  project/python_code.py (statements, is_test_path), documents/folders.py (file_summary,
  folder_summary), and documents/markdown.py. Imported by documents/build.py (build_readme),
  documents/check.py (README_SECTIONS, to judge an existing README against the same layout),
  documents/manifest.py (README_SECTIONS, DraftReadme), documents/analysis.py (DraftReadme), and
  tests/test_documents.py.

Settings / parameters
---------------------
README_SECTIONS is the standard layout, in order, each with the other headings accepted for it
  when an existing README is checked:
  Overview, Features, Requirements, Installation, Usage, Configuration, Project Structure, Testing,
  Known Limitations, Version History, Author, License.
Where each section's content comes from:
  - Title and the line under it: the project's name, version, and author (project/metadata.py).
  - Overview: the description (project/scan.py: existing README.md, package description, entry
    point Purpose); a placeholder when there is none.
  - Features: what the scan can see (window, command line, standard library only, other file
    types, tests), always with a To do, because what a program does for its user is not in the
    syntax tree.
  - Requirements: the Python version from a sys.version_info check or requires-python, and the
    dependencies from requirements.txt, pyproject.toml, or the third-party imports found.
  - Installation: the install command for requirements.txt, pyproject.toml, or package.json;
    that nothing beyond Python is needed when the code imports only the standard library; else a
    To do, since an import name does not say which package provides it.
  - Usage: the run command for the main entry point (quoted when its path has a space), whether
    it opens a window, the command-line options declared with argparse (with their help text),
    one Examples section (the entry point's, else that of the first non-test module that declares
    options), and npm scripts.
  - Configuration: environment variables the code reads and configuration files in the root.
  - Project Structure: a table of the root files and top-level folders with what each is, then
    the folder tree.
  - Testing: the command and the number of test files and tests.
  - Known Limitations: the entry point's Known limitations section, one bullet per statement.
  - Version History: the version, the changelog's path, and its latest entry.
  - Author and License: the author found, and the license file.
DraftReadme.todo lists the sections left with a To do marker; README_ANALYSIS.md and the
  manifest repeat it.

Edge cases
----------
A section with nothing found is still written, with a To do saying what belongs there, so every
  draft has the same shape. Facts that are genuinely absent (no tests, no configuration, no
  changelog) are stated, not marked To do. The first line is an HTML comment naming the tool,
  version, and time; Markdown viewers do not show it.

Known limitations
-----------------
The draft describes what the files say. It cannot judge whether a docstring is still true, and a
  project whose modules have no documentation gets mostly To do markers.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.readme import build_readme
    from project.scan import scan_project, validate_root
    print(build_readme(scan_project(validate_root(Path("/path/to/project")))).text)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath

from documents.folders import file_summary, folder_summary
from documents.markdown import code, fenced, section_blocks, table, todo
from project.files import visible
from project.python_code import is_test_path, statements
from project.scan import ProjectScan
from version import APP_NAME, APP_VERSION

README_SECTIONS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Overview", ("about", "introduction", "description", "what it does", "summary")),
    ("Features", ("highlights", "capabilities")),
    ("Requirements", ("prerequisites", "dependencies", "system requirements")),
    ("Installation", ("install", "setup", "getting started", "quick start", "quickstart")),
    ("Usage", ("how to use", "running", "examples", "commands")),
    ("Configuration", ("settings", "options", "environment variables", "environment")),
    ("Project Structure", ("structure", "layout", "contents", "files", "folder structure", "architecture")),
    ("Testing", ("tests", "running tests", "running the tests")),
    ("Known Limitations", ("limitations", "known issues", "caveats")),
    ("Version History", ("changelog", "changes", "release notes", "history", "versions")),
    ("Author", ("authors", "credits", "maintainer", "maintainers", "contact")),
    ("License", ("licence", "licensing", "copyright")),
)
CONFIG_SUFFIXES = (".ini", ".cfg", ".toml", ".yaml", ".yml", ".json", ".env.example")
NOT_CONFIG = {"pyproject.toml", "package.json", "package-lock.json"}


@dataclass(frozen=True)
class DraftReadme:
    text: str
    todo: tuple[str, ...]


def command(path: str) -> str:
    return f'python "{path}"' if " " in path else f"python {path}"


def _features(scan: ProjectScan) -> list[str]:
    items = []
    if scan.has_window:
        items.append("A desktop window (tkinter)")
    if scan.has_command_line:
        items.append("A command line")
    if ".py" in scan.extension_counts:
        items.append("Written in Python with the standard library only" if not scan.python.external_imports
                     else "Written in Python")
    others = [suffix for suffix in scan.extension_counts if suffix not in (".py", ".md", ".txt", "(no extension)")]
    if others:
        items.append("Also contains " + ", ".join(code(suffix) for suffix in others[:8]) + (" and more" if len(others) > 8 else "") + " files")
    if scan.metadata.test_files:
        items.append(f"Automated tests ({scan.metadata.test_functions} tests in {scan.metadata.test_files} files)")
    return items


def _requirements(scan: ProjectScan) -> list[str]:
    lines = []
    requires = scan.metadata.python_requires
    if requires:
        lines.append(f"Python {requires} or newer" if requires[0].isdigit() else f"Python {code(requires)}")
    elif ".py" in scan.extension_counts:
        lines.append("Python 3")
    if "requirements.txt" in scan.root_files:
        lines.append(f"The packages listed in {code('requirements.txt')}")
    elif "pyproject.toml" in scan.root_files:
        lines.append(f"The dependencies declared in {code('pyproject.toml')}")
    elif scan.python.external_imports:
        lines.append("Third-party packages imported: " + ", ".join(code(name) for name in scan.python.external_imports))
    elif ".py" in scan.extension_counts:
        lines.append("No third-party packages")
    if "package.json" in scan.root_files:
        lines.append(f"Node.js, with the packages in {code('package.json')}")
    return lines


def _installation(scan: ProjectScan) -> list[str]:
    install = scan.metadata.install
    if install == "requirements.txt":
        return [fenced("pip install -r requirements.txt", "bash")]
    if install == "pyproject.toml":
        return [fenced("pip install .", "bash")]
    if install == "package.json":
        return [fenced("npm install", "bash")]
    if ".py" in scan.extension_counts and not scan.python.external_imports:
        return ["Nothing to install beyond Python. Copy the project folder and run it from there."]
    return []      # third-party imports without a requirements file: only the author knows the packages


def _usage(scan: ProjectScan) -> list[str]:
    out = []
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    if entry:
        out.append(fenced(command(entry.path), "bash"))
        if scan.has_window:
            out.append("Opens the window when run without arguments." if scan.has_command_line else "Opens the window.")
    options = scan.python.options
    if options:
        rows = [(", ".join(code(flag) for flag in option.flags), option.help or "") for option in options]
        out.append("Command-line options:")
        out.append(table(("Option", "What it does"), rows))
    for module in [entry] + [module for module in scan.python.modules if module.options and not is_test_path(module.path)]:
        examples = module.sections.get("Examples", "").strip("\n") if module else ""
        if examples:
            out.append("Examples:")
            out.append(section_blocks(examples))
            break
    if scan.metadata.npm_scripts:
        out.append("npm scripts: " + ", ".join(code(f"npm run {name}") for name in scan.metadata.npm_scripts))
    return out


def _configuration(scan: ProjectScan) -> list[str]:
    out = []
    if scan.python.env_vars:
        out.append("Environment variables read by the code: " + ", ".join(code(name) for name in scan.python.env_vars))
    files = sorted(path.name for path in scan.listing.files
                   if len(path.parts) == 1 and path.name.lower() not in NOT_CONFIG and path.name.lower().endswith(CONFIG_SUFFIXES))
    if files:
        out.append("Configuration files: " + ", ".join(code(name) for name in files))
    if not out:
        out.append("No environment variables or configuration files were found"
                   + ("; the program is configured through the command-line options under Usage." if scan.python.options else "."))
    return out


def _structure(scan: ProjectScan) -> list[str]:
    rows = []
    folders = sorted({path.parts[0] for path in scan.listing.files if len(path.parts) > 1}, key=str.lower)
    for folder in folders:
        rows.append((code(visible(folder) + "/"), folder_summary(scan, PurePosixPath(folder))))
    for path in scan.listing.files:
        if len(path.parts) == 1:
            rows.append((code(visible(path.name)), file_summary(scan, path)))
    out = [table(("Path", "What it is"), rows)] if rows else []
    out.append(fenced("\n".join(scan.listing.tree), "text"))
    return out


def build_readme(scan: ProjectScan) -> DraftReadme:
    meta = scan.metadata
    sections: list[tuple[str, list[str], str]] = []   # (title, blocks, to-do text or "")

    description = scan.description
    sections.append(("Overview", [description] if description else [],
                     "" if description else "Say in two or three sentences what the project is for and who uses it."))
    features = _features(scan)
    sections.append(("Features", ["\n".join(f"- {item}" for item in features)] if features else [],
                     "List what the project does for its user. The points above are only what the scan could detect."))
    requirements = _requirements(scan)
    sections.append(("Requirements", ["\n".join(f"- {item}" for item in requirements)] if requirements else [],
                     "" if requirements else "List what is needed to run the project."))
    installation = _installation(scan)
    sections.append(("Installation", installation, "" if installation else "Explain how to install the project."))
    usage = _usage(scan)
    sections.append(("Usage", usage, "" if usage else "Show how to run or use the project."))
    sections.append(("Configuration", _configuration(scan), ""))
    sections.append(("Project Structure", _structure(scan), ""))
    if meta.test_command:
        testing = [fenced(meta.test_command, "bash"),
                   f"Runs {meta.test_functions} tests in {meta.test_files} test file{'s' if meta.test_files != 1 else ''}."]
    else:
        testing = ["No automated tests were found."]
    sections.append(("Testing", testing, ""))
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    limits = statements(entry.sections.get("Known limitations", "")) if entry else []
    if len(limits) > 1:
        limits = ["\n".join(f"- {item}" for item in limits)]
    sections.append(("Known Limitations", limits, "" if limits else "Record what the project does not do or does not handle."))
    history = []
    if meta.version:
        history.append(f"Current version: {code(meta.version)}.")
    if meta.changelog:
        history.append(f"Changes are recorded in {code(meta.changelog)}"
                       + (f"; the latest entry is {code(meta.changelog_latest)}." if meta.changelog_latest else "."))
    else:
        history.append("No changelog was found.")
    sections.append(("Version History", [" ".join(history)], ""))
    sections.append(("Author", [meta.author] if meta.author else [], "" if meta.author else "Name the author or maintainer."))
    sections.append(("License", [f"See {code(scan.license_file)}."] if scan.license_file else [],
                     "" if scan.license_file else "No license file was found. Add one, or state the terms here."))

    out = [f"<!-- Draft written by {APP_NAME} v{APP_VERSION} on {scan.created}. "
           "Fill in every To do, then save it as README.md. -->", "", f"# {scan.name}", ""]
    byline = " · ".join(part for part in (f"Version {meta.version}" if meta.version else "", meta.author) if part)
    if byline:
        out += [byline, ""]
    todos = []
    for title, blocks, todo_text in sections:
        out += [f"## {title}", ""]
        for block in blocks:
            if block:
                out += [block, ""]
        if todo_text:
            out += [todo(todo_text), ""]
            todos.append(title)
    return DraftReadme("\n".join(out), tuple(todos))
