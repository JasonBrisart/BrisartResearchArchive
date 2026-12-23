"""
File: cli.py

Purpose
-------
Run ReadmeBuilder from the command line: read the arguments and saved settings, then write the
  README draft, its analysis, and its manifest for the given project folder (or one collection
  draft for several folders, and with --folders a draft for every folder inside them), or, with
  --publish, README.md itself, and print every path written. Read-only modes write nothing:
  --check checks existing READMEs for CI (as text or, with --json, one JSON object), --diff shows how the draft differs from README.md,
  --preview prints the draft, and --standard prints the Brisart README Standard. --discover finds
  every project inside the folders given; --save-settings stores the options in the first
  project. With no folder, open the desktop window.

Communication / relationships
-----------------------------
Imports version.py (APP_NAME, APP_VERSION, PUBLISHED_FILENAME, SETTINGS_FILENAME),
  documents/build.py (ExistingReadme, plan_drafts, write_plan, save_settings, target_folder),
  documents/check.py (check_readmes, draft_diff), documents/markdown.py (TODO_MARKER), documents/preferences.py (AUDIENCES, ReadmeOptions, TITLES, arrange,
  audience_levels, read_settings, with_levels), documents/standard.py (render_standard),
  documents/template.py (load_template), project/files.py (discover_projects), project/metadata.py
  (read_text), and project/scan.py (scan_project, validate_root). gui/window.py is imported only
  when the window opens, so a command-line run never loads tkinter. Imported by run.py (main);
  tests/test_cli.py exercises it through run.py.

Settings / parameters
---------------------
folders (FOLDER ...): one or more project folders; none opens the window. One folder writes that
  project's files; two or more write one collection describing them all. --discover: search each
  FOLDER for projects (project/files.py discover_projects) and use those instead.
  --output-dir DIR: write the files there; the folder must already exist. --folders: also write
  a README for every folder (README_DRAFT.md, or README.md with --publish). --title TEXT: the collection's heading. --audience NAME: set
  both levels for a reader (AUDIENCE_HELP lists them). --detail 0..200 and --wording 0..200
  override that half of --audience. --exclude-section NAME (repeatable) and --section-order
  "A,B,...". --template FILE: lay the draft out in a Markdown template (documents/template.py).
  --gitignore: leave out what the project's .gitignore rules ignore.
Publishing: --publish writes README.md (the collection's, or the project's) instead of the three
  review files; with --folders each folder gets README.md too. --folder-artifacts (with --publish
  and --folders) also writes README_DRAFT.md, README_ANALYSIS.md, and README_BUILDER_MANIFEST.json
  beside the main README.md and in every folder. A README.md that already exists is replaced only
  with --overwrite-readme or a "y" typed at the question asked on an interactive terminal; a
  script or CI job is never asked and gets exit 1 with nothing written. After publishing, any To
  do markers left in the README.md files written are counted on stderr.
Modes: --check (exit 0 when every README passes, 1 when the root README is missing or any README
  is stale, including drifted facts and bad keep markers; --json prints one object with passed and
  one entry per project); --diff (unified diff from README.md to the draft on standard output, exit
  0 when they match and 1 when they differ); --preview; --save-settings (write SETTINGS_FILENAME in
  the first project and exit); --standard; --version.
Saved settings: unless --no-settings is given, the first project's SETTINGS_FILENAME supplies
  the starting options (documents/preferences.py read_settings), and every option given on the
  command line replaces its part of them. resolve_options(args, folders) does this.
build_parser() returns the argparse parser; main(argv=None) reads sys.argv when argv is None and
  returns the exit code. run_check and run_diff carry out the two read-only modes.

Edge cases
----------
A missing project folder, a file given as the project folder, an output path that is not an
  existing folder, folders that share no parent without --output-dir, an unknown section name in
  --section-order, a template that cannot be used, a settings file that is not valid, --discover
  finding no project, or a file that cannot be written prints "Error: ..." to stderr and returns 1.
  Combinations that cannot work (CONFLICTS, such as --check with --diff or --publish with
  --check), --json without --check, --overwrite-readme or --folder-artifacts without --publish,
  --folder-artifacts without folder READMEs, and a mode that needs a folder given none return 2, as do unknown arguments and a level outside
  0-200 (argparse). Nothing is written when the folders are wrong or a scan fails; a write that fails is undone
  (documents/write.py), and the error says that nothing was changed. With no folder on a
  Python that has no tkinter, it says so and returns 1 instead of a traceback.

Known limitations
-----------------
There is no option to change the exclusions or the output names. Nothing is printed while large
  projects are scanned. --diff compares only the main README draft, not the folder drafts. The
  only question the command line asks is whether to replace an existing README.md when
  publishing, and only on an interactive terminal; the window asks before every build.

Examples
--------
From the folder containing run.py:
    python run.py "/path/to/project"
    python run.py "/path/to/project" --publish
    python run.py "/path/to/project" --publish --folders --folder-artifacts
    python run.py "/path/to/project" --preview --audience newcomer
    python run.py "/path/to/project" --check --json
    python run.py "/path/to/project" --diff
    python run.py "/path/to/archive" --discover --check
    python run.py "/path/to/project" --gitignore --template house.md --save-settings
    python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"
    python run.py --standard
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import argparse
import json
import sys

from documents.build import ExistingReadme, plan_drafts, save_settings, target_folder, write_plan
from documents.check import check_readmes, draft_diff
from documents.markdown import TODO_MARKER
from documents.preferences import (AUDIENCES, MAX_LEVEL, ReadmeOptions, TITLES, arrange, audience_levels, read_settings,
                                   with_levels)
from documents.standard import render_standard
from documents.template import load_template
from project.files import discover_projects
from project.metadata import read_text
from project.scan import scan_project, validate_root
from version import APP_NAME, APP_VERSION, PUBLISHED_FILENAME, SETTINGS_FILENAME

AUDIENCE_HELP = ("Set detail and wording together for a reader: newcomer (20/20), user (60/60), standard (100/100), "
                 "contributor (140/140), or maintainer (200/200). Default standard.")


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
    parser.add_argument("--folders", dest="folder_drafts", action="store_true", default=None,
                        help="Also write a README for every folder, describing only that folder (README_DRAFT.md, or README.md with --publish).")
    parser.add_argument("--publish", action="store_true",
                        help="Write README.md, ready to publish, instead of the draft, analysis, and manifest.")
    parser.add_argument("--overwrite-readme", action="store_true",
                        help="With --publish, replace README.md files that already exist without asking.")
    parser.add_argument("--folder-artifacts", action="store_true",
                        help="With --publish --folders, also write the draft, analysis, and manifest beside every README.md.")
    parser.add_argument("--title", metavar="TEXT", help="Heading of a collection README. Default: the shared folder's name.")
    parser.add_argument("--audience", choices=[name.lower() for name, *_rest in AUDIENCES], type=str.lower,
                        help=AUDIENCE_HELP)
    parser.add_argument("--detail", type=_level, metavar="0..200",
                        help="How specific the code guide is, 0 broad to 200 specific; overrides --audience.")
    parser.add_argument("--wording", type=_level, metavar="0..200",
                        help="How technical the wording is, 0 plain to 200 technical; overrides --audience.")
    parser.add_argument("--exclude-section", action="append", choices=TITLES, default=None,
                        metavar="SECTION", help="Omit a standard section (repeatable).")
    parser.add_argument("--section-order", metavar="A,B,...",
                        help="Comma-separated sections to put first, in this order; the rest follow in standard order.")
    parser.add_argument("--template", metavar="FILE",
                        help="Lay the README draft out in this Markdown template ({{title}}, {{section: Usage}}, {{sections}}, ...).")
    parser.add_argument("--gitignore", action="store_true", default=None,
                        help="Leave out files and folders the project's .gitignore rules ignore.")
    parser.add_argument("--discover", action="store_true",
                        help="Treat each FOLDER as a place to search: use every project found inside it.")
    parser.add_argument("--check", action="store_true",
                        help="Check existing README.md files without writing; exit 1 if missing or stale.")
    parser.add_argument("--json", action="store_true",
                        help="With --check, print the results as one JSON object instead of text.")
    parser.add_argument("--diff", action="store_true",
                        help="Print how the draft differs from the existing README.md and write nothing; exit 1 if they differ.")
    parser.add_argument("--preview", action="store_true",
                        help="Print the README draft and the paths it would write, and write nothing.")
    parser.add_argument("--save-settings", action="store_true",
                        help=f"Save these settings to {SETTINGS_FILENAME} in the first project folder, then exit.")
    parser.add_argument("--no-settings", action="store_true",
                        help=f"Ignore a saved {SETTINGS_FILENAME}.")
    parser.add_argument("--standard", action="store_true", help="Print the Brisart README Standard and exit.")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} v{APP_VERSION}", help="Print the name and version, then exit.")
    return parser


CONFLICTS = (("check", "preview"), ("check", "diff"), ("diff", "preview"), ("save_settings", "check"),
             ("save_settings", "diff"), ("save_settings", "preview"), ("publish", "check"), ("publish", "diff"),
             ("publish", "save_settings"))


def _usage_error(args) -> str:
    for first, second in CONFLICTS:
        if getattr(args, first) and getattr(args, second):
            return f"--{first.replace('_', '-')} and --{second.replace('_', '-')} cannot be combined."
    if args.json and not args.check:
        return "--json is only used with --check."
    for flag in ("overwrite_readme", "folder_artifacts"):
        if getattr(args, flag) and not args.publish:
            return f"--{flag.replace('_', '-')} is only used with --publish."
    for flag in ("check", "diff", "save_settings", "discover"):
        if getattr(args, flag) and not args.folders:
            return f"--{flag.replace('_', '-')} requires at least one project folder."
    return ""


def resolve_options(args, folders: list[Path]) -> tuple[ReadmeOptions, bool]:
    """The options for this run: saved settings first, then whatever the command line gives explicitly."""
    saved = None if args.no_settings or not folders else read_settings(validate_root(folders[0]))
    options = saved.options if saved else ReadmeOptions()
    folder_drafts = saved.folders if saved else False
    if args.audience:
        options = with_levels(options, *audience_levels(args.audience))
    options = with_levels(options, args.detail, args.wording)
    if args.exclude_section is not None:
        options = replace(options, sections=tuple(title for title in TITLES if title not in args.exclude_section))
    if args.section_order:
        options = replace(options, order=arrange(name.strip() for name in args.section_order.split(",") if name.strip()))
    if args.gitignore:
        options = replace(options, gitignore=True)
    if args.template:
        options = replace(options, template=str(Path(args.template).expanduser().resolve()))
    if args.folder_drafts:
        folder_drafts = True
    if options.template:
        load_template(options.template)
    return options, folder_drafts


def _projects(args) -> list[Path]:
    folders = [Path(folder) for folder in args.folders]
    if not args.discover:
        return folders
    found: list[Path] = []
    for folder in folders:
        for project in discover_projects(validate_root(folder)):
            if project not in found:
                found.append(project)
    if not found:
        raise ValueError("No projects were found inside " + ", ".join(str(folder) for folder in folders)
                         + " (a project folder holds version.py, pyproject.toml, package.json, setup.py, run.py, main.py, or app.py).")
    return found


def run_check(folders: list[Path], options: ReadmeOptions, as_json: bool) -> int:
    results, failed, seen = [], False, set()
    for folder in folders:
        root = validate_root(folder)
        if root in seen:
            continue
        seen.add(root)
        checks = check_readmes(scan_project(root, options.gitignore))
        has_root = any(check.path.lower() == "readme.md" for check in checks)
        failed = failed or not has_root or any(not check.clean for check in checks)
        results.append({"root": str(root), "root_readme": has_root, "readmes": [check.as_dict() for check in checks]})
    if as_json:
        print(json.dumps({"app_name": APP_NAME, "version": APP_VERSION, "passed": not failed, "projects": results},
                         indent=2, ensure_ascii=False))
        return 1 if failed else 0
    labels = (("missing_sections", "Missing sections"), ("missing_references", "Missing paths"),
              ("other_versions", "Outdated versions"), ("drifted_facts", "Drifted facts"), ("keep_problems", "Keep markers"))
    for project in results:
        root = Path(project["root"])
        if not project["root_readme"]:
            print(f"STALE {root / 'README.md'}: missing root README")
        for check in project["readmes"]:
            if check["clean"]:
                print(f"OK {root / check['path']}")
                continue
            print(f"STALE {root / check['path']}:")
            for key, label in labels:
                if check[key]:
                    print(f"  {label}: " + ("; " if key in ("drifted_facts", "keep_problems") else ", ").join(check[key]))
            if check["todo_markers"]:
                print(f"  To do markers: {check['todo_markers']}")
    return 1 if failed else 0


def run_diff(folders: list[Path], output: Path | None, folder_drafts: bool, title: str | None, options: ReadmeOptions) -> int:
    plan = plan_drafts(folders, output, folder_drafts, title, options)
    readme = target_folder(folders) / "README.md"
    existing = read_text(readme) if readme.is_file() else ""
    difference = draft_diff(existing, plan[0][1], str(readme))
    if not readme.is_file():
        print(f"No README.md at {readme}; the whole draft is new.", file=sys.stderr)
    sys.stdout.write(difference)
    return 1 if difference else 0


def _confirm_replace(paths) -> bool:
    """Ask on an interactive terminal whether README.md files may be replaced; never asks a script or CI job."""
    if not sys.stdin.isatty():
        return False
    print("These README.md files already exist:", *paths, sep="\n  ", file=sys.stderr)
    try:
        answer = input("Replace them? [y/N] ")
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.standard:
        sys.stdout.write(render_standard())
        return 0
    problem = _usage_error(args)
    if problem:
        print(f"Error: {problem}", file=sys.stderr)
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
        folders = _projects(args)
        options, folder_drafts = resolve_options(args, folders)
        output = Path(args.output_dir) if args.output_dir else None
        if args.save_settings:
            print("Saved:", save_settings(folders[0], options, folder_drafts), sep="\n")
            return 0
        if args.check:
            return run_check(folders, options, args.json)
        if args.diff:
            return run_diff(folders, output, folder_drafts, args.title, options)
        if args.folder_artifacts and not folder_drafts:
            print("Error: --folder-artifacts needs --folders (or saved settings that turn folder READMEs on).",
                  file=sys.stderr)
            return 2
        plan = plan_drafts(folders, output, folder_drafts, args.title, options, args.publish, args.folder_artifacts)
        if args.preview:
            sys.stdout.write(plan[0][1] + "\n")
            print("Would write (nothing was written):", *(path for path, _text in plan), sep="\n", file=sys.stderr)
            return 0
        try:
            paths = write_plan(plan, args.overwrite_readme)
        except ExistingReadme as exc:
            if not _confirm_replace(exc.paths):
                print(f"Error: {exc}. Nothing was written; add --overwrite-readme to replace them.", file=sys.stderr)
                return 1
            paths = write_plan(plan, overwrite=True)
        except OSError as exc:
            print(f"Error: could not write the files ({exc}). Nothing was changed; every file is as it was before.",
                  file=sys.stderr)
            return 1
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print("Created:")
    for path in paths:
        print(path)
    unfinished = sum(text.count(TODO_MARKER) for path, text in plan if path.name == PUBLISHED_FILENAME)
    if unfinished:
        print(f"Note: the README.md written still has {unfinished} To do marker{'s' if unfinished != 1 else ''}; "
              "fill them in, then run --check.", file=sys.stderr)
    return 0
