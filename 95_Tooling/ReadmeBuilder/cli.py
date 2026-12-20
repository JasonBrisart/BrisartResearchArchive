"""
File: cli.py

Purpose
-------
Run ReadmeBuilder from the command line: read the arguments, write the README draft, its
  analysis, and its manifest (and, with --folders, a draft for every folder) for the given
  project folder, and print every path written; with no folder, open the desktop window.

Communication / relationships
-----------------------------
Imports version.py (APP_NAME, APP_VERSION) and documents/build.py (create_readme_draft).
  gui/window.py is imported only when the window opens, so a command-line run never loads
  tkinter. Imported by run.py (main); tests/test_cli.py exercises it through run.py.

Settings / parameters
---------------------
root: the project folder (optional; without it the window opens). --output-dir DIR: write the
  files there instead of into the project folder; the folder must already exist, and folder
  drafts are placed in the same layout below it. --folders: also write README_DRAFT.md in every
  folder, describing only that folder. --version: print the name and version, then exit.
build_parser() returns the argparse parser; main(argv=None) reads sys.argv when argv is None and
  returns the exit code.

Edge cases
----------
A missing project folder, a file given as the project folder, an output path that is not an
  existing folder, or a file that cannot be written prints "Error: ..." to stderr and returns 1.
  Nothing is written when the folders are wrong or the scan fails; when a write fails, files
  already written in that run stay (see documents/build.py). With no folder on a Python that has
  no tkinter, it says so and returns 1 instead of a traceback. Unknown arguments return 2
  (argparse).

Known limitations
-----------------
There is no option to change the exclusions or the output names.

Examples
--------
From the folder containing run.py:

    python run.py "/path/to/project"
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
    python run.py "/path/to/project" --folders
    python run.py --version
"""

from __future__ import annotations

from pathlib import Path
import argparse
import sys

from documents.build import create_readme_draft
from version import APP_NAME, APP_VERSION


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run.py",
        description=f"{APP_NAME} v{APP_VERSION}: write a standard README draft, the analysis behind it, and a JSON manifest for a project folder.",
    )
    parser.add_argument("root", nargs="?", help="Project folder. Without it, the window opens.")
    parser.add_argument("--output-dir", metavar="DIR", help="Write the files here instead of into the project folder.")
    parser.add_argument("--folders", action="store_true", help="Also write a README_DRAFT.md for every folder, describing only that folder.")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} v{APP_VERSION}", help="Print the name and version, then exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.root is None:
        try:
            from gui.window import run_gui
        except ImportError as exc:
            print(f"Error: the window needs tkinter, which this Python does not have ({exc}). "
                  "Pass a project folder to use the command line instead.", file=sys.stderr)
            return 1
        run_gui()
        return 0
    try:
        paths = create_readme_draft(Path(args.root), Path(args.output_dir) if args.output_dir else None, args.folders)
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print("Created:")
    for path in paths:
        print(path)
    return 0
