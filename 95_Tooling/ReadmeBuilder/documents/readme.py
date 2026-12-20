"""
File: documents/readme.py

Purpose
-------
Write README_DRAFT.md, the GitHub-facing README a person edits and then publishes: the project's
  name, what it does (from its main entry point's own docstring), its features, requirements,
  how to run it, its folder tree, and its license.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/python_code.py
  (is_test_path), and documents/markdown.py (code,
  fenced). Imported by documents/build.py (build_readme).

Settings / parameters
---------------------
The first line is an HTML comment naming the tool, version, and time; GitHub does not show it, so
  it can stay when the draft is published. The description is ProjectScan.description, or a
  sentence built from project_type when no module describes itself. Usage shows python <entry
  point> (quoted when the path has spaces) and points to --help only when a non-test module uses
  argparse. Requirements name requirements.txt or pyproject.toml when present, else the
  third-party imports found, else say none were found. The tree is the scan's, in a fence the
  names cannot close.

Edge cases
----------
With no Python entry point the Usage section says so instead of inventing a command (version
  1.0.0 printed the same command under GUI and CLI, for whichever module matched first). With no
  license file the License section says one was not found.

Known limitations
-----------------
It describes what the scan can see; the wording of What It Does comes from the code's own
  docstrings, and a project whose modules have none gets a generic sentence to replace.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.readme import build_readme
    from project.scan import scan_project, validate_root

    print(build_readme(scan_project(validate_root(Path("/path/to/project")))))
"""

from __future__ import annotations

from documents.markdown import code, fenced
from project.python_code import is_test_path
from project.scan import ProjectScan
from version import APP_NAME, APP_VERSION


def command(path: str) -> str:
    return f'python "{path}"' if " " in path else f"python {path}"


def features(scan: ProjectScan) -> list[str]:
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
    tests = sum(1 for module in scan.python.modules if module.path.split("/")[0] in ("tests", "test"))
    if tests:
        items.append(f"Automated tests ({tests} test file{'s' if tests != 1 else ''})")
    return items or ["Project files listed under Project Structure"]


def requirements(scan: ProjectScan) -> list[str]:
    lines = []
    if ".py" in scan.extension_counts:
        lines.append("Python 3")
    if "requirements.txt" in scan.root_files:
        lines.append(f"The packages in {code('requirements.txt')}: {code('pip install -r requirements.txt')}")
    elif "pyproject.toml" in scan.root_files:
        lines.append(f"The dependencies declared in {code('pyproject.toml')}")
    elif scan.python.external_imports:
        lines.append("Third-party packages imported: " + ", ".join(code(name) for name in scan.python.external_imports))
    elif ".py" in scan.extension_counts:
        lines.append("No third-party packages")
    return lines or ["None found"]


def build_readme(scan: ProjectScan) -> str:
    out = [f"<!-- Draft written by {APP_NAME} v{APP_VERSION} on {scan.created}. Review it before publishing it as README.md. -->", ""]
    out += [f"# {scan.name}", "", scan.description or f"{scan.name} is a {scan.project_type}.", ""]
    out += ["## Features", ""] + [f"- {item}" for item in features(scan)] + [""]
    out += ["## Requirements", ""] + [f"- {item}" for item in requirements(scan)] + [""]
    out += ["## Usage", ""]
    entry = scan.entry_point
    if entry:
        argparse = any(module.uses_argparse for module in scan.python.modules if not is_test_path(module.path))
        out += [fenced(command(entry), "bash"), ""]
        notes = []
        if scan.has_window:
            notes.append("opens the window when run without arguments" if scan.has_command_line else "opens the window")
        if argparse:
            notes.append(f"{code(command(entry) + ' --help')} lists the command-line options")
        if notes:
            out += [f"Run from the project folder; {'; '.join(notes)}.", ""]
    else:
        out += ["No runnable Python entry point was found. Describe how to use the project here.", ""]
    out += ["## Project Structure", "", fenced("\n".join(scan.listing.tree), "text"), ""]
    out += ["## License", ""]
    out += [f"See {code(scan.license_file)}." if scan.license_file else "No license file was found. Add one before publishing.", ""]
    return "\n".join(out)
