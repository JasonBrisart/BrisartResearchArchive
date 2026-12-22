"""
File: documents/folders.py

Purpose
-------
Write a README draft for each folder of a project, describing only that folder: what it holds,
  one line per file, and how it connects to the rest of the project (what its code uses, what
  uses it, and which tests exercise it). Large projects keep one README per folder; these drafts
  give each one the same shape.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/files.py (visible),
  project/python_code.py (is_test_path, first_sentence), project/metadata.py (readme_lead,
  read_text), project/kinds.py (file_role, for files with no header or title), documents/keep.py
  (kept_blocks, for text kept from a folder's README.md), and documents/markdown.py. Imported by
  documents/build.py (folder_readmes), documents/readme.py (file_summary and folder_summary for
  Project Structure, folder_role for Features, module_links for How It Works), and
  documents/guide.py (folder_role, for the Tour's opening paragraph).

Settings / parameters
---------------------
folder_readmes(scan) returns {folder: text} for every folder that holds at least one listed file,
  directly or below it; the root is left out, since README_DRAFT.md covers it. Each draft has a
  title (the folder's path), an overview, and the sections Contents, How It Connects, and (when
  any exist) Tests.
  - Overview: the lead paragraph of the folder's own README.md; else a To do.
  - Contents: one row per subfolder (its folder_summary) and per file other than the folder's
    own README.md (file_summary).
  - How It Connects (only when the folder holds Python or is imported): Uses lists the project's
    modules outside the folder that code in the folder imports; Used by lists modules outside the
    folder that import code in it. Both come from import statements, matched to the project's own
    .py files by dotted name.
  - Tests: test files outside the folder that import code in it.
  - Kept text: every keep block in the folder's own README.md (documents/keep.py), unchanged, at
    the end of the draft.
file_summary(scan, path) is a Python module's or a BCC file's summary, a Markdown file's title, or
  the role project/kinds.py gives its name; a README.md is "This README." at the root and its
  kinds.py role in a folder, since its title only repeats a name. folder_summary(scan, folder, counts=True) is the first
  sentence of the folder's README.md lead, else the number of files and up to MAX_NAMED (4) of their
  names; with counts=False it is empty when there is no lead. folder_role(scan, folder) is what a
  top-level folder is for: its folder_summary without counts, else the summary of the first
  documented module inside it, else "". module_links(scan) maps each Python file to the project
  files it imports.

Edge cases
----------
A folder with only subfolders still gets a draft listing them. Imports of a name inside a module
  (from project.files import list_project) count as importing that module. A module imported by
  its top-level folder name alone (import project) counts for no file.

Known limitations
-----------------
Connections are only those visible in import statements; files loaded by path, run as
  subprocesses, or reached through plug-in registries are not seen. Non-Python files are listed
  without a description, except Markdown files, which show their title.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.folders import folder_readmes
    from project.scan import scan_project, validate_root
    scan = scan_project(validate_root(Path("/path/to/project")))
    for folder, text in folder_readmes(scan).items():
        print(folder, len(text))
"""

from __future__ import annotations

from pathlib import PurePosixPath

from documents.keep import kept_blocks
from documents.markdown import code, table, todo
from project.files import visible
from project.kinds import file_role
from project.metadata import read_text, readme_lead
from project.python_code import first_sentence, is_test_path
from project.scan import ProjectScan
from version import APP_NAME, APP_VERSION

MAX_NAMED = 4


def _folder_lead(scan: ProjectScan, folder: PurePosixPath) -> str:
    readme = next((path for path in scan.listing.files if path.parent == folder and path.name.lower() == "readme.md"), None)
    return readme_lead(read_text(scan.root.joinpath(*readme.parts))) if readme else ""


def file_summary(scan: ProjectScan, path: PurePosixPath) -> str:
    """A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py)."""
    module = scan.module(path.as_posix()) or scan.bcc_module(path.as_posix())
    if module and module.summary:
        return module.summary
    if path.name.lower() == "readme.md":     # its title is the project's or folder's name, which says nothing
        return "This README." if len(path.parts) == 1 else file_role(path)
    if path.suffix.lower() == ".md":
        text = read_text(scan.root.joinpath(*path.parts))
        return next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), "")
    return file_role(path)


def folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool = True) -> str:
    lead = _folder_lead(scan, folder)
    if lead:
        return first_sentence(lead)
    if not counts:
        return ""
    inside = [path for path in scan.listing.files if folder in path.parents]
    names = [path.name for path in inside if path.parent == folder][:MAX_NAMED]
    more = len(inside) - len(names)
    listed = (", ".join(names) + (f", and {more} more" if more else "")) if names else "all in subfolders"
    return f"{len(inside)} file{'s' if len(inside) != 1 else ''}: {listed}"


def folder_role(scan: ProjectScan, folder: str) -> str:
    """What a top-level folder is for: its README lead, else the summary of its first documented module; "" when neither exists."""
    summary = folder_summary(scan, PurePosixPath(folder), counts=False)
    if summary:
        return summary
    module = next((module for module in scan.python.modules
                   if module.path.startswith(folder + "/") and module.summary and not module.error), None)
    return module.summary if module else ""


def _module_index(scan: ProjectScan) -> dict[str, str]:
    """Dotted module name to file path, for the project's own .py files."""
    index = {}
    for module in scan.python.modules:
        parts = PurePosixPath(module.path).with_suffix("").parts
        index[".".join(parts)] = module.path
    return index


def _resolve(name: str, index: dict[str, str]) -> str:
    parts = name.split(".")
    while parts:
        candidate = ".".join(parts)
        if candidate in index:
            return index[candidate]
        parts.pop()
    return ""


def module_links(scan: ProjectScan) -> dict[str, set[str]]:
    """File path to the set of project files it imports."""
    index = _module_index(scan)
    return {module.path: {target for target in (_resolve(name, index) for name in module.imported_modules)
                          if target and target != module.path}
            for module in scan.python.modules}


def folder_readmes(scan: ProjectScan) -> dict[str, str]:
    folders = sorted({str(parent) for path in scan.listing.files for parent in path.parents if str(parent) != "."},
                     key=lambda text: text.lower())
    links = module_links(scan)
    drafts = {}
    for name in folders:
        folder = PurePosixPath(name)
        inside = lambda path: folder in PurePosixPath(path).parents
        lead = _folder_lead(scan, folder)
        out = [f"<!-- Draft written by {APP_NAME} v{APP_VERSION} on {scan.created}. "
               "Fill in every To do, then save it as README.md in this folder. -->", "",
               f"# {visible(name)}/", ""]
        out += [lead, ""] if lead else [todo("Say what this folder holds and why it is a folder of its own."), ""]
        rows = []
        children = sorted({path.relative_to(folder).parts[0] for path in scan.listing.files
                           if inside(path) and path.parent != folder}, key=str.lower)
        for child in children:
            rows.append((code(visible(child) + "/"), folder_summary(scan, folder / child)))
        for path in scan.listing.files:
            if path.parent == folder and path.name.lower() != "readme.md":
                rows.append((code(visible(path.name)), file_summary(scan, path)))
        out += ["## Contents", "", table(("Path", "What it is"), rows) or "Only a README.", ""]
        mine = [path for path in links if inside(path)]
        uses = sorted({target for path in mine for target in links[path] if not inside(target)})
        users = sorted({path for path, targets in links.items()
                        if not inside(path) and not is_test_path(path) and any(inside(target) for target in targets)})
        tests = sorted({path for path, targets in links.items()
                        if not inside(path) and is_test_path(path) and any(inside(target) for target in targets)})
        if mine or users:
            out += ["## How It Connects", ""]
            out += [f"- Uses: {', '.join(code(path) for path in uses) if uses else 'no other project modules'}",
                    f"- Used by: {', '.join(code(path) for path in users) if users else 'no other project modules'}", ""]
        if tests:
            out += ["## Tests", "", "Exercised by " + ", ".join(code(path) for path in tests) + ".", ""]
        own = next((path for path in scan.listing.files if path.parent == folder and path.name.lower() == "readme.md"), None)
        if own is not None:
            blocks, _problems = kept_blocks(read_text(scan.root.joinpath(*own.parts)))
            out += [block.text + "\n" for block in blocks]
        drafts[name] = "\n".join(out)
    return drafts
