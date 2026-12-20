"""
File: documents/analysis.py

Purpose
-------
Write README_ANALYSIS.md, the technical record behind the draft: when and where the scan ran, what
  it detected and why, file types, top-level components, ranked entry points, every Python
  module's summary, classes, and functions, the imports sorted into standard library, internal,
  and possibly third-party, and anything that could not be analyzed.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/files.py (visible),
  project/python_code.py (ENTRY_FILENAMES), and
  documents/markdown.py (code). Imported by documents/build.py (build_analysis).

Settings / parameters
---------------------
Sections, in order: Scan, Detected, File Types, Components, Entry Points, Modules, Imports,
  Not Analyzed (only when something was skipped). Names go through code(), so a backtick in a
  file name cannot break the page; module paths are written with forward slashes on every
  platform.

Edge cases
----------
Not Analyzed lists files over the size limit, unreadable or unparsable files, .py files past the
  module limit, symbolic links not followed, unreadable folders, and a tree cut at its entry
  limit, so a reader knows what the draft could not see.

Known limitations
-----------------
Possibly third-party imports are a guess (see project/python_code.py) and are labelled as one.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.analysis import build_analysis
    from project.scan import scan_project, validate_root

    print(build_analysis(scan_project(validate_root(Path("/path/to/project")))))
"""

from __future__ import annotations

from documents.markdown import code
from project.files import visible
from project.python_code import ENTRY_FILENAMES
from project.scan import ProjectScan
from version import AFFILIATION, APP_NAME, APP_VERSION, AUTHOR


def _names(names) -> str:
    return ", ".join(code(name) for name in names) if names else "none"


def build_analysis(scan: ProjectScan) -> str:
    python = scan.python
    out = [f"# {scan.name}: README Analysis", "",
           f"What {APP_NAME} found when it wrote README_DRAFT.md. Use it to check the draft; it is not meant to be published.", ""]
    out += ["## Scan", "",
            f"- Created: {code(scan.created)}",
            f"- Project folder: {code(visible(str(scan.root)))}",
            f"- Files described: {len(scan.listing.files)}",
            f"- Existing README.md: {'yes' if scan.has_readme else 'no'}",
            f"- License file: {code(scan.license_file) if scan.license_file else 'none'}",
            f"- Version or project file: {code(scan.version_file) if scan.version_file else 'none'}", ""]
    out += ["## Detected", "",
            f"- Kind of project: {scan.project_type}",
            f"- Desktop window: {'yes (a non-test module imports tkinter)' if scan.has_window else 'no'}",
            f"- Command line: {'yes (a non-test module uses argparse or sys.argv)' if scan.has_command_line else 'no'}",
            f"- Main entry point: {code(scan.entry_point) if scan.entry_point else 'none'}", ""]
    out += ["## File Types", ""]
    out += [f"- {code(suffix)}: {count}" for suffix, count in scan.extension_counts.items()] or ["- none"]
    out += ["", "## Components", ""]
    for component in scan.components:
        out += [f"### {code(visible(component.name))}", "",
                f"- Files: {component.file_count}",
                "- Types: " + ", ".join(f"{code(suffix)} ({count})" for suffix, count in component.extensions.items()),
                "- Examples: " + ", ".join(code(visible(example)) for example in component.examples), ""]
    if not scan.components:
        out += ["No files were found.", ""]
    out += ["## Entry Points", "",
            "Modules with an `if __name__ == \"__main__\":` block or a conventional name (run.py, main.py, app.py, ...), "
            "tests left out, best first.", ""]
    by_path = {module.path: module for module in python.modules}
    for path in python.entry_points:
        module = by_path[path]
        reasons = (["main block"] if module.has_main_block else []) + (["conventional name"] if path.split("/")[-1].lower() in ENTRY_FILENAMES else [])
        out.append(f"- {code(visible(path))} ({', '.join(reasons)})")
    if not python.entry_points:
        out.append("- none")
    out += ["", "## Modules", ""]
    for module in python.modules:
        if module.error:
            continue
        out += [f"### {code(visible(module.path))}", ""]
        if module.summary:
            out += [module.summary, ""]
        if module.classes:
            out += ["- Classes: " + _names(module.classes)]
        if module.functions:
            out += ["- Functions: " + _names(module.functions)]
        flags = [label for label, on in (("main block", module.has_main_block), ("argparse", module.uses_argparse),
                                         ("sys.argv", module.uses_sys_argv), ("tkinter", module.uses_tkinter)) if on]
        if flags:
            out += ["- Uses: " + ", ".join(flags)]
        out += [""]
    if not python.modules:
        out += ["No Python modules were found.", ""]
    out += ["## Imports", "",
            f"- Standard library: {_names(python.stdlib_imports)}",
            f"- Internal (the project's own modules and folders): {_names(python.internal_imports)}",
            f"- Possibly third-party (neither of the above; check by hand): {_names(python.external_imports)}", ""]
    skipped = [f"- {code(visible(module.path))}: {module.error}" for module in python.modules if module.error]
    if python.not_analyzed:
        skipped.append(f"- {python.not_analyzed} more .py files past the limit of {len(python.modules)} modules")
    if scan.listing.skipped_links:
        skipped.append(f"- {scan.listing.skipped_links} symbolic links, not followed")
    if scan.listing.unreadable_folders:
        skipped.append(f"- {scan.listing.unreadable_folders} folders that could not be read")
    if scan.listing.tree_truncated:
        skipped.append("- The folder tree in the draft stops at its entry limit; every file is still described here")
    if skipped:
        out += ["## Not Analyzed", ""] + skipped + [""]
    out += ["---", "", f"{APP_NAME} v{APP_VERSION} · {AUTHOR} · {AFFILIATION}", ""]
    return "\n".join(out)
