"""
File: cli.py

Purpose
-------
Run ReadmeBuilder from the command line: read the arguments, write the README draft, its
  analysis, and its manifest for the given project folder (or one collection draft for several
  folders, and with --folders a draft for every folder inside them), and print every path
  written; with --preview, print the README draft instead and write nothing; print the Brisart
  README Standard with --standard; with no folder, open the desktop window.

Communication / relationships
-----------------------------
Imports version.py (APP_NAME, APP_VERSION), documents/build.py (create_drafts, plan_drafts),
  documents/preferences.py (AUDIENCES, ReadmeOptions, TITLES, arrange, audience_levels), and
  documents/standard.py (render_standard). gui/window.py is imported only when the window opens, so
  a command-line run never loads tkinter. Imported by run.py (main); tests/test_cli.py exercises it
  through run.py.

Settings / parameters
---------------------
folders (FOLDER ...): one or more project folders; none opens the window. One folder writes that
  project's files; two or more write one collection describing them all. --output-dir DIR: write the
  files there instead; the folder must already exist. Without it a single project's files go into
  the project folder and a collection's into the folder the projects share. --folders: also write
  README_DRAFT.md in every folder of every project, describing only that folder. --title TEXT: the
  collection's heading (ignored for one folder). --audience NAME: set both levels for a reader
  (newcomer, user, standard, contributor, or maintainer; documents/preferences.py). --detail 0..200:
  how specific the code guide is (documents/guide.py). --wording 0..200: how plain or technical the
  wording is (documents/wording.py). An explicit --detail or --wording overrides that half of
  --audience, which is how the unusual combinations are reached. --exclude-section NAME
  (repeatable): leave a section out. --section-order "A,B,...": put these sections first, in this
  order, and the rest after them in standard order. --preview: print the README draft to standard
  output and the paths that would be written to standard error, and write nothing. --standard: print
  the standard as Markdown and exit. --version: print the name and version, then exit.
build_parser() returns the argparse parser; main(argv=None) reads sys.argv when argv is None and
  returns the exit code.

Edge cases
----------
A missing project folder, a file given as the project folder, an output path that is not an
  existing folder, folders that share no parent without --output-dir, an unknown section name in
  --section-order, or a file that cannot be written prints "Error: ..." to stderr and returns 1.
  Nothing is written when the folders are wrong or a scan fails; when a write fails, files already
  written in that run stay (see documents/build.py). With no folder on a Python that has no
  tkinter, it says so and returns 1 instead of a traceback. Unknown arguments, a level outside
  0-200, and an unknown --exclude-section name return 2 (argparse).

Known limitations
-----------------
There is no option to change the exclusions or the output names. Nothing is printed while large
  projects are scanned; the paths appear once every file has been written. The command line never
  asks for confirmation; the window does.

Examples
--------
From the folder containing run.py:
    python run.py "/path/to/project"
    python run.py "/path/to/project" --preview --audience newcomer
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
    python run.py "/path/to/project" --folders --detail 60 --section-order "Quick Start,Usage"
    python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"
    python run.py --standard
"""

from __future__ import annotations

from pathlib import Path
import argparse
import sys

from documents.build import create_drafts, plan_drafts
from documents.check import check_readmes
from project.scan import scan_project, validate_root
from documents.preferences import AUDIENCES, MAX_LEVEL, ReadmeOptions, TITLES, arrange, audience_levels
from documents.standard import render_standard
from version import APP_NAME, APP_VERSION


def _level(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if not 0 <= value <= MAX_LEVEL:
        raise argparse.ArgumentTypeError(f"{value} is outside 0-{MAX_LEVEL}")
    return value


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
    parser.add_argument("--audience", choices=[name.lower() for name, *_rest in AUDIENCES], type=str.lower,
                        help="Set detail and wording together for a reader: " + ", ".join(
                            f"{name.lower()} ({detail}/{wording})" for name, detail, wording, _who in AUDIENCES)
                        + ". Default standard.")
    parser.add_argument("--detail", type=_level, metavar="0..200",
                        help="How specific the code guide is, 0 broad to 200 specific; overrides --audience.")
    parser.add_argument("--wording", type=_level, metavar="0..200",
                        help="How technical the wording is, 0 plain to 200 technical; overrides --audience.")
    parser.add_argument("--exclude-section", action="append", choices=TITLES, default=[],
                        metavar="SECTION", help="Omit a standard section (repeatable).")
    parser.add_argument("--section-order", metavar="A,B,...",
                        help="Comma-separated sections to put first, in this order; the rest follow in standard order.")
    parser.add_argument("--check", action="store_true",
                        help="Check existing README.md files without writing; exit 1 if missing or stale.")
    parser.add_argument("--preview", action="store_true",
                        help="Print the README draft and the paths it would write, and write nothing.")
    parser.add_argument("--standard", action="store_true", help="Print the Brisart README Standard and exit.")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} v{APP_VERSION}", help="Print the name and version, then exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.standard:
        sys.stdout.write(render_standard())
        return 0
    if args.check and args.preview:
        print("Error: --check and --preview cannot be combined.", file=sys.stderr)
        return 2
    if args.check and not args.folders:
        print("Error: --check requires at least one project folder.", file=sys.stderr)
        return 2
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
        order = arrange(name.strip() for name in args.section_order.split(",") if name.strip()) if args.section_order else None
        detail, wording = audience_levels(args.audience or "standard")
        detail = detail if args.detail is None else args.detail
        wording = wording if args.wording is None else args.wording
        options = ReadmeOptions(tuple(s for s in TITLES if s not in args.exclude_section), detail, wording, order)
        folders = [Path(folder) for folder in args.folders]
        output = Path(args.output_dir) if args.output_dir else None
        if args.check:
            failed = False
            seen = set()
            for folder in folders:
                root = validate_root(folder)
                if root in seen:
                    continue
                seen.add(root)
                scan = scan_project(root)
                checks = check_readmes(scan)
                if not any(check.path.lower() == "readme.md" for check in checks):
                    print(f"STALE {root / 'README.md'}: missing root README")
                    failed = True
                for check in checks:
                    if check.clean:
                        print(f"OK {root / check.path}")
                        continue
                    failed = True
                    print(f"STALE {root / check.path}:")
                    if check.missing_sections:
                        print("  Missing sections: " + ", ".join(check.missing_sections))
                    if check.missing_references:
                        print("  Missing paths: " + ", ".join(check.missing_references))
                    if check.other_versions:
                        print("  Outdated versions: " + ", ".join(check.other_versions))
                    if check.todo_markers:
                        print(f"  To do markers: {check.todo_markers}")
            return 1 if failed else 0
        if args.preview:
            plan = plan_drafts(folders, output, args.folder_drafts, args.title, options)
            sys.stdout.write(plan[0][1] + "\n")
            print("Would write (nothing was written):", *(path for path, _text in plan), sep="\n", file=sys.stderr)
            return 0
        paths = create_drafts(folders, output, args.folder_drafts, args.title, options)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print("Created:")
    for path in paths:
        print(path)
    return 0
