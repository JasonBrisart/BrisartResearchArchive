"""
File: cli.py

Purpose
-------
Run ReadmeBuilder from the command line: read the arguments, write the README draft, its
  analysis, and its manifest for the given project folder (or one collection draft for several
  folders, and with --folders a draft for every folder inside them), and print every path
  written; print the Brisart README Standard with --standard; with no folder, open the desktop
  window.

Communication / relationships
-----------------------------
Imports version.py (APP_NAME, APP_VERSION), documents/build.py (create_drafts), and
  documents/standard.py (render_standard). gui/window.py is imported only when the window opens,
  so a command-line run never loads tkinter. Imported by run.py (main); tests/test_cli.py
  exercises it through run.py.

Settings / parameters
---------------------
folders (FOLDER ...): one or more project folders; none opens the window. One folder writes that
  project's files; two or more write one collection describing them all. --output-dir DIR: write
  the files there instead; the folder must already exist. Without it a single project's files go
  into the project folder and a collection's into the folder the projects share. --folders: also
  write README_DRAFT.md in every folder of every project, describing only that folder. --title
  TEXT: the collection's heading (ignored for one folder). --standard: print the standard as
  Markdown and exit. --version: print the name and version, then exit.
build_parser() returns the argparse parser; main(argv=None) reads sys.argv when argv is None and
  returns the exit code.

Edge cases
----------
A missing project folder, a file given as the project folder, an output path that is not an
  existing folder, folders that share no parent without --output-dir, or a file that cannot be
  written prints "Error: ..." to stderr and returns 1. Nothing is written when the folders are
  wrong or a scan fails; when a write fails, files already written in that run stay (see
  documents/build.py). With no folder on a Python that has no tkinter, it says so and returns 1
  instead of a traceback. Unknown arguments return 2 (argparse).

Known limitations
-----------------
There is no option to change the exclusions or the output names. Nothing is printed while large
  projects are scanned; the paths appear once every file has been written.

Examples
--------
From the folder containing run.py:

    python run.py "/path/to/project"
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
    python run.py "/path/to/project" --folders
    python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"
    python run.py --standard
    python run.py --version
"""

from __future__ import annotations

from pathlib import Path
import argparse
import sys

from documents.build import create_drafts
from documents.preferences import ReadmeOptions, TITLES
from documents.standard import render_standard
from version import APP_NAME, APP_VERSION


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run.py",
        description=f"{APP_NAME} v{APP_VERSION}: write a standard README draft, the analysis behind it, and a JSON "
                    "manifest for one project folder, or one collection README for several.",
    )
    parser.add_argument("folders", nargs="*", metavar="FOLDER",
                        help="Project folders. One writes its README; several write one collection README. None opens the window.")
    parser.add_argument("--output-dir", metavar="DIR", help="Write the files here instead of into the project folder.")
    parser.add_argument("--folders", dest="folder_drafts", action="store_true",
                        help="Also write a README_DRAFT.md for every folder, describing only that folder.")
    parser.add_argument("--title", metavar="TEXT", help="Heading of a collection README. Default: the shared folder's name.")
    parser.add_argument("--detail", type=int, default=100, metavar="0..200",
                        help="Source-level detail, 0 broad to 200 specific; one evidence slot per tick.")
    parser.add_argument("--exclude-section", action="append", choices=TITLES, default=[],
                        metavar="SECTION", help="Omit a standard section (repeatable).")
    parser.add_argument("--standard", action="store_true", help="Print the Brisart README Standard and exit.")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} v{APP_VERSION}", help="Print the name and version, then exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.standard:
        sys.stdout.write(render_standard())
        return 0
    if not args.folders:
        try:
            from gui.window import run_gui
        except ImportError as exc:
            print(f"Error: the window needs tkinter, which this Python does not have ({exc}). "
                  "Pass a project folder to use the command line instead.", file=sys.stderr)
            return 1
        run_gui()
        return 0
    try:
        options = ReadmeOptions(tuple(s for s in TITLES if s not in args.exclude_section), args.detail)
        paths = create_drafts([Path(folder) for folder in args.folders],
                              Path(args.output_dir) if args.output_dir else None, args.folder_drafts, args.title, options)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print("Created:")
    for path in paths:
        print(path)
    return 0
