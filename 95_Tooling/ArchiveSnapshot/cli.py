"""
File: cli.py

Purpose
-------
The command line of ArchiveSnapshot. It reads arguments, calls the engine, prints the result, and
  chooses the exit status, so a script or scheduled task can tell success from failure. Commands:
  snapshot, list, compare, verify, check, prune and daily; with no command it opens the window.

Communication / relationships
-----------------------------
Started by run.py. Calls engine/snapshot_builder (snapshot), engine/snapshot_index (list, choose a
  snapshot), engine/change_report (compare), engine/integrity_check (verify),
  engine/snapshot_check (check), engine/retention (prune) and automation/daily_snapshot_runner
  (daily). The window (ui/app.py) is imported only when it is needed, so command-line use never
  loads tkinter.

Settings / parameters
---------------------
Every command takes the archived folder as its first argument except daily. snapshot: --name,
  --description, --no-zip, --no-hashes, --no-diff, --no-project-context, --max-file-mb and
  --max-total-mb (both above zero). list: --json. compare: --old and --new (a snapshot name, a
  date, latest or previous; default previous and latest), --output. verify: --snapshot (default
  latest), --strict, --output. check: --snapshot (default latest) or --all, --no-zip,
  --expect-manifest-sha256, --output. prune: --keep-last, --keep-within-days, --apply. daily:
  --config, --init-config, --once, --force, --watch. --version prints the version.
  Exit status: 0 success; 1 a problem was found or the command failed (verify found changes,
  check found damage, a job failed, a bad argument value or a missing folder); 2 a usage error
  from the argument parser; 3 daily --once found another run in progress.

Edge cases
----------
Errors are printed as one line on standard error rather than as a traceback. verify treats files
  added since the snapshot as information unless --strict is given. prune is a dry run unless
  --apply is given. compare, verify and check write their Markdown report to --output as well as
  printing it; an existing output file is replaced.

Known limitations
-----------------
Output is plain text meant for people; only list has a --json form. There is no progress display
  for long snapshots beyond the stage messages.

Examples
--------
    python run.py snapshot "C:\\Lab\\Notebooks" --name "Notebooks"
    python run.py list "C:\\Lab\\Notebooks"
    python run.py verify "C:\\Lab\\Notebooks" --strict
    python run.py check "C:\\Lab\\Notebooks" --all
    python run.py prune "C:\\Lab\\Notebooks" --keep-last 30 --apply
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from automation.daily_snapshot_runner import add_daily_arguments, run_daily_command
from engine.app_info import APP_NAME, APP_VERSION, AUTHOR, REPOSITORY_NAME
from engine.change_report import build_diff_markdown, compare_snapshot_dirs
from engine.files import write_text_atomic
from engine.folder_scanner import validate_root
from engine.integrity_check import build_verify_report, verify_snapshot_against_source
from engine.retention import (
    RetentionPolicy,
    apply_retention,
    build_retention_report,
    plan_retention,
)
from engine.settings import ArchiveSettings, megabytes_to_bytes
from engine.snapshot_builder import create_snapshot
from engine.snapshot_check import build_check_report, check_snapshot
from engine.snapshot_index import (
    discover_snapshots,
    find_snapshot,
    list_problem_snapshots,
    store_root_for,
)
from engine.snapshot_writer import human_bytes

EXIT_OK = 0
EXIT_PROBLEM = 1


def positive_megabytes(text: str) -> float:
    """argparse type for a size limit in megabytes: a finite number above zero."""
    try:
        megabytes_to_bytes(text, "Size limit")
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None
    return float(text)


def non_negative_int(text: str) -> int:
    """argparse type for a count that may be zero."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number.") from None
    if value < 0:
        raise argparse.ArgumentTypeError("The value cannot be negative.")
    return value


def build_parser() -> argparse.ArgumentParser:
    """
    Build the ArchiveSnapshot command-line parser.
    """
    parser = argparse.ArgumentParser(
        prog="run.py",
        description=f"{APP_NAME} v{APP_VERSION}. With no command, opens the calendar window.",
    )
    parser.add_argument("--version", action="store_true", help="Print the version and exit.")
    subparsers = parser.add_subparsers(dest="command")

    snapshot_parser = subparsers.add_parser(
        "snapshot",
        help="Create one snapshot from the command line.",
    )
    snapshot_parser.add_argument("folder", help="Folder to archive.")
    snapshot_parser.add_argument("--name", default="", help="Archive name.")
    snapshot_parser.add_argument("--description", default="", help="Archive description.")
    snapshot_parser.add_argument("--no-zip", action="store_true", help="Do not create a ZIP snapshot.")
    snapshot_parser.add_argument("--no-hashes", action="store_true", help="Do not generate SHA256 hashes.")
    snapshot_parser.add_argument(
        "--no-diff",
        action="store_true",
        help="Do not generate a change report against the previous snapshot.",
    )
    snapshot_parser.add_argument(
        "--no-project-context",
        action="store_true",
        help="Do not attach a Project Context Helper bundle from SNAPSHOT_ACTIVE.",
    )
    snapshot_parser.add_argument(
        "--max-file-mb",
        type=positive_megabytes,
        default=2000,
        help="Maximum size of one included file in megabytes (above zero).",
    )
    snapshot_parser.add_argument(
        "--max-total-mb",
        type=positive_megabytes,
        default=100000,
        help="Maximum total included size in megabytes (above zero).",
    )

    list_parser = subparsers.add_parser("list", help="List the snapshots in a folder's store.")
    list_parser.add_argument("folder", help="Archived folder.")
    list_parser.add_argument("--json", action="store_true", help="Print JSON instead of a table.")

    compare_parser = subparsers.add_parser("compare", help="Compare two snapshots.")
    compare_parser.add_argument("folder", help="Archived folder.")
    compare_parser.add_argument("--old", default="previous", help="Older snapshot: name, date, latest or previous (default previous).")
    compare_parser.add_argument("--new", default="latest", help="Newer snapshot (default latest).")
    compare_parser.add_argument("--output", help="Also write the report to this file.")

    verify_parser = subparsers.add_parser(
        "verify",
        help="Verify a snapshot against the folder as it is now.",
    )
    verify_parser.add_argument("folder", help="Archived folder.")
    verify_parser.add_argument("--snapshot", default="latest", help="Snapshot name, date or latest (default latest).")
    verify_parser.add_argument("--strict", action="store_true", help="Also fail when files exist that the snapshot did not have.")
    verify_parser.add_argument("--output", help="Also write the report to this file.")

    check_parser = subparsers.add_parser(
        "check",
        help="Check a snapshot against itself (hash list, ZIP contents, attached bundle).",
    )
    check_parser.add_argument("folder", help="Archived folder.")
    check_parser.add_argument("--snapshot", default="latest", help="Snapshot name, date or latest (default latest).")
    check_parser.add_argument("--all", action="store_true", help="Check every snapshot.")
    check_parser.add_argument("--no-zip", action="store_true", help="Skip reading the ZIP's contents (faster, less thorough).")
    check_parser.add_argument(
        "--expect-manifest-sha256",
        metavar="HEX",
        help="A manifest SHA-256 you recorded when the snapshot was made; the check fails if it differs.",
    )
    check_parser.add_argument("--output", help="Also write the report to this file.")

    daily_parser = subparsers.add_parser(
        "daily",
        help="Headless daily snapshot automation.",
    )
    add_daily_arguments(daily_parser)

    prune_parser = subparsers.add_parser(
        "prune",
        help="Remove old snapshots according to a retention policy.",
    )
    prune_parser.add_argument(
        "folder",
        help="Archived folder whose ARCHIVE_SNAPSHOT store should be pruned.",
    )
    prune_parser.add_argument(
        "--keep-last",
        type=non_negative_int,
        default=10,
        help="Keep this many of the most recent snapshots (0 disables).",
    )
    prune_parser.add_argument(
        "--keep-within-days",
        type=non_negative_int,
        default=0,
        help="Also keep any snapshot newer than this many days (0 disables).",
    )
    prune_parser.add_argument(
        "--apply",
        action="store_true",
        help=(
            "Actually delete the selected snapshots. Without this flag a "
            "dry-run plan is printed and nothing is removed."
        ),
    )

    return parser


def _write_report(path_text: str | None, text: str) -> None:
    if path_text:
        write_text_atomic(Path(path_text).expanduser(), text + "\n")


def run_snapshot_command(parsed: argparse.Namespace) -> int:
    """
    Create one snapshot from parsed command-line arguments.
    """
    settings = ArchiveSettings(
        archive_name=parsed.name,
        archive_description=parsed.description,
        include_zip_snapshot=not parsed.no_zip,
        include_hashes=not parsed.no_hashes,
        include_diff_report=not parsed.no_diff,
        include_project_context_bundle=not parsed.no_project_context,
        max_file_bytes=megabytes_to_bytes(parsed.max_file_mb, "--max-file-mb"),
        max_total_bytes=megabytes_to_bytes(parsed.max_total_mb, "--max-total-mb"),
    )
    result = create_snapshot(
        Path(parsed.folder),
        settings=settings,
    )
    print(f"{APP_NAME} v{APP_VERSION}")
    print(f"Created by {AUTHOR}")
    print(f"Part of {REPOSITORY_NAME}")
    print()
    print("Archive snapshot complete.")
    print(f"Export folder  : {result.export_dir}")
    print(f"Included files : {result.included_count}")
    print(f"Skipped files  : {result.skipped_count}")
    print(f"Included size  : {human_bytes(result.total_included_bytes)}")
    if result.summary_path:
        print(f"Summary        : {result.summary_path}")
    if result.manifest_path:
        print(f"Manifest       : {result.manifest_path}")
    if result.manifest_sha256:
        print(f"Manifest SHA256: {result.manifest_sha256}")
    if result.hashes_path:
        print(f"Hashes         : {result.hashes_path}")
    if result.tree_path:
        print(f"Folder tree    : {result.tree_path}")
    if result.diff_path:
        print(f"Diff report    : {result.diff_path}")
    if result.project_context_path:
        print(f"Project Context: {result.project_context_path}")
    if result.zip_path:
        print(f"ZIP snapshot   : {result.zip_path}")
    for warning in result.warnings:
        print(f"WARNING: {warning}")
    if result.manifest_sha256:
        print()
        print(
            "Keep the manifest SHA256 somewhere outside the snapshot to detect later tampering "
            "with: python run.py check <folder> --expect-manifest-sha256 <value>"
        )
    return EXIT_OK


def run_list_command(parsed: argparse.Namespace) -> int:
    """
    List the snapshots in a folder's store.
    """
    root = validate_root(parsed.folder)
    snapshots = discover_snapshots(root)
    problems = list_problem_snapshots(root)
    if parsed.json:
        print(
            json.dumps(
                {
                    "store": str(store_root_for(root)),
                    "snapshots": [
                        {
                            "name": item.snapshot_dir.name,
                            "path": str(item.snapshot_dir),
                            "created": item.created,
                            "archive_name": item.archive_name,
                            "included_count": item.included_count,
                            "skipped_count": item.skipped_count,
                            "included_bytes": item.included_bytes,
                            "project_context_attached": item.project_context_attached,
                        }
                        for item in snapshots
                    ],
                    "unreadable": [str(path) for path in problems],
                },
                indent=2,
            )
        )
        return EXIT_OK
    print(f"{len(snapshots)} snapshot(s) in {store_root_for(root)}")
    for item in snapshots:
        bundle = "  [Project Context Helper]" if item.project_context_attached else ""
        print(
            f"  {item.snapshot_dir.name}  created {item.created or 'unknown'}  "
            f"{item.included_count} files  {human_bytes(item.included_bytes)}{bundle}"
        )
    for path in problems:
        print(f"  {path.name}  UNREADABLE: no valid manifest (run check on it for details)")
    return EXIT_OK


def run_compare_command(parsed: argparse.Namespace) -> int:
    """
    Compare two snapshots and print the change report.
    """
    root = validate_root(parsed.folder)
    old = find_snapshot(root, parsed.old)
    new = find_snapshot(root, parsed.new)
    if old.snapshot_dir == new.snapshot_dir:
        raise ValueError("Choose two different snapshots to compare.")
    text = build_diff_markdown(compare_snapshot_dirs(old.snapshot_dir, new.snapshot_dir))
    print(text)
    _write_report(parsed.output, text)
    return EXIT_OK


def run_verify_command(parsed: argparse.Namespace) -> int:
    """
    Verify a snapshot against the folder as it is now.
    """
    root = validate_root(parsed.folder)
    snapshot = find_snapshot(root, parsed.snapshot)
    result = verify_snapshot_against_source(snapshot.snapshot_dir, root)
    text = build_verify_report(result)
    print(text)
    _write_report(parsed.output, text)
    failed = not result["ok"] or (parsed.strict and result["added_count"] > 0)
    print()
    print("RESULT: " + ("DIFFERENCES FOUND" if failed else "OK"))
    return EXIT_PROBLEM if failed else EXIT_OK


def run_check_command(parsed: argparse.Namespace) -> int:
    """
    Check one snapshot, or all of them, against themselves.
    """
    root = validate_root(parsed.folder)
    if parsed.all and parsed.expect_manifest_sha256:
        raise ValueError("--expect-manifest-sha256 belongs to one snapshot; use --snapshot, not --all.")
    if parsed.all:
        targets = discover_snapshots(root)
        if not targets:
            raise LookupError(f"No snapshots found under {store_root_for(root)}")
        directories = [item.snapshot_dir for item in targets] + list_problem_snapshots(root)
    else:
        directories = [find_snapshot(root, parsed.snapshot).snapshot_dir]
    reports: list[str] = []
    failed = 0
    for directory in sorted(directories):
        result = check_snapshot(
            directory,
            check_zip=not parsed.no_zip,
            expected_manifest_sha256=parsed.expect_manifest_sha256,
        )
        reports.append(build_check_report(result))
        if not result["ok"]:
            failed += 1
    text = "\n\n---\n\n".join(reports)
    print(text)
    _write_report(parsed.output, text)
    print()
    print(
        f"RESULT: {len(directories) - failed} of {len(directories)} snapshot(s) OK"
        + ("" if not failed else f", {failed} with problems")
    )
    return EXIT_PROBLEM if failed else EXIT_OK


def run_prune_command(parsed: argparse.Namespace) -> int:
    """
    Show, and optionally apply, a snapshot retention policy.

    The default is a dry run: the plan is printed and nothing is removed
    unless --apply is passed. This mirrors the engine's safe-by-default
    contract so a prune is always previewed before anything is deleted.
    """
    policy = RetentionPolicy(
        keep_last=parsed.keep_last,
        keep_within_days=parsed.keep_within_days,
    )
    root = validate_root(parsed.folder)
    if parsed.apply:
        plan = apply_retention(root, policy)
    else:
        plan = plan_retention(root, policy)

    print(f"{APP_NAME} v{APP_VERSION}")
    print()
    print(build_retention_report(plan))
    if not parsed.apply and plan.removed:
        print()
        print("Dry run only. Re-run with --apply to remove these snapshots.")
    return EXIT_PROBLEM if plan.failed else EXIT_OK


def run_gui_command() -> int:
    """
    Open the calendar window.
    """
    try:
        from ui.app import run_gui
    except ImportError as error:
        print(
            f"The window needs tkinter and a display ({error}). "
            "Use a command instead; python run.py --help lists them.",
            file=sys.stderr,
        )
        return EXIT_PROBLEM
    run_gui()
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    """
    Run ArchiveSnapshot and return the exit status.
    """
    parser = build_parser()
    parsed = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if parsed.version:
        print(f"{APP_NAME} {APP_VERSION}")
        return EXIT_OK
    try:
        if parsed.command == "snapshot":
            return run_snapshot_command(parsed)
        if parsed.command == "list":
            return run_list_command(parsed)
        if parsed.command == "compare":
            return run_compare_command(parsed)
        if parsed.command == "verify":
            return run_verify_command(parsed)
        if parsed.command == "check":
            return run_check_command(parsed)
        if parsed.command == "daily":
            return run_daily_command(parsed)
        if parsed.command == "prune":
            return run_prune_command(parsed)
        return run_gui_command()
    except (OSError, ValueError, LookupError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return EXIT_PROBLEM
