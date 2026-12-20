"""
File: cli.py

Purpose
-------
Run Project Context Helper from the command line: parse arguments, build export settings from
  the preset, remembered settings, a named profile, and explicit flags, run the export (once, or
  again every few hours with --every-hours), and print the result including the memory peak. Also
  lists and deletes saved custom profiles, prints the activity log (--show-log), and opens the
  desktop window when no project folder is given.

Communication / relationships
-----------------------------
Imports application/identity.py (banner), export/settings.py (presets and flag parsing),
  export/memory.py (the memory limit's range), export/events.py (--progress), application/activity.py
  (run_export, which creates the export, records history, remembers settings when asked, and logs it;
  read_log and log_path for --show-log), application/schedule.py (parse_hours for --every-hours),
  and application/storage.py (profiles, last settings). Imported by run.py (main) and tests/test_cli.py. gui/window.py is imported
  only when the window opens, so command-line exports load neither tkinter nor any network
  module.

Settings / parameters
---------------------
--scan-archives opens every archive in the project and writes what is inside, files included, in an
  Archive Contents section at the bottom of PROJECT_CONTEXT.md; --no-scan-archives turns it off
  (it is off by default). --max-context-chars N splits PROJECT_CONTEXT.md so no file holds more than
  N characters (PROJECT_CONTEXT_2.md, _3.md, ...; 0, the default, means one file, and any other value
  must be at least 10000). --archive-depth N|unlimited sets how many layers of archives inside
  archives are opened (1 to 99, default 10) and does nothing unless scanning is on.
  --toc, --export-settings, --type-summary, and --largest-files turn the four overview sections on, and
  their --no- forms turn them off; without either, the profile decides (archive: all four; standard: the
  type summary only). --export-summary, --completeness-check, --skip-summary, --manifest, and
  --summary-file (each with a --no- form) are the expert output switches, on in both profiles;
  --no-completeness-check hides the section only, and the check still stops an export when the
  settings require it. OPTIONAL_OUTPUT_FLAGS and OPTIONAL_OUTPUT_FIELDS are the one table of these
  pairs. Settings are applied in order, later winning: the --profile preset (archive by default),
  --use-last-settings, --load-profile NAME, then explicit flags. --extensions replaces the
  extension set; --exclude-dir/--exclude-file add to it. --workers accepts auto (default,
  every detected CPU core) or 1-32. Byte limits must be positive; negative detail and Git
  history limits count as 0. --progress writes phases to stderr so stdout stays parseable.
  The result lists every context part file, and omits the manifest and summary lines when
  those files were turned off. --max-memory-percent N (1 to 100, default 60) is the share of the
  computer's physical memory the export may plan for (export/memory.py); --max-memory-mb MB (at
  least 64) sets the limit in MB instead, and the two cannot be combined. A percent flag clears an
  MB limit from remembered settings or a profile. The result's Memory line is the export's own
  (BuildResult.memory_report): the peak against the limit. --show-log lists the newest line first. --every-hours H (0.25 to 720) exports now and
  again every H hours in the foreground until Ctrl+C, each run a new timestamped folder; a run that
  stops or fails is printed and logged and the next run still happens. --max-runs N ends the loop
  after N exports. --show-log [N] prints the last N (default 50) activity log lines and exits. Every successful export is added to history; --remember-settings and --save-profile NAME
  store its settings.

Edge cases
----------
Expected failures (bad settings, missing folder, completeness stop, filesystem errors) print
  "Build failed: ..." and exit 1; Ctrl+C exits 130 with nothing published; unknown flags,
  including the removed --check-updates, --install-updates, and --open-releases, exit 2.
  --no-git-state beats --git-state. A missing --load-profile prints a warning and continues.
  A failed --save-profile is reported without failing the finished export. On the first
  run after upgrading from v4.2.0 or earlier, saved settings are moved from beside run.py to
  the per-user folder before anything reads them; if that fails, a warning names both
  folders and the originals are left in place. On the first run after upgrading from v4.3.0
  or earlier, last-used settings and custom profiles gain the Brisart Custom Code file types
  and generated folders once (storage.upgrade_saved_lists_once) and a line on stderr says so;
  if the settings folder cannot be written, a warning says so and the files are unchanged.
  Settings that would silently do nothing fail
  with "Build failed: ..." instead: an empty extension list (--extensions ","), and a path
  given to --exclude-dir or --exclude-file, which take bare names because the scanner compares
  one folder or file name at a time. Without a project
  folder, --list-profiles and --delete-profile run and return instead of opening the window.

Known limitations
-----------------
Not every setting has a flag, and no flag turns hashes, contents, and similar sections back
  on after the standard preset disables them; use a saved profile. (The overview sections and the
  expert output switches are the exception: each has a --NAME and --no-NAME pair.) main() reads sys.argv; it
  takes no argument list.

Examples
--------
From the directory containing run.py (or with its full path from anywhere):

    python run.py "/path/to/project"
    python run.py "/path/to/project" --profile standard --no-zip
    python run.py "/path/to/project" --workers 4 --progress
    python run.py "/path/to/project" --max-context-chars 500000 --no-summary-file
    python run.py "/path/to/project" --max-memory-percent 40
    python run.py "/path/to/project" --max-memory-mb 4000
    python run.py "/path/to/project" --every-hours 6
    python run.py --show-log 20
    python run.py "/path/to/project" --save-profile "Review"
    python run.py "/path/to/project" --load-profile "Review" --no-redact
    python run.py --list-profiles
    python run.py --delete-profile "Review"
"""

from pathlib import Path
import argparse
import sys

from application.identity import APP_NAME, APP_VERSION
from export.events import Progress
from export.settings import (
    AUTO_WORKERS,
    DEFAULT_PROFILE,
    MAX_ARCHIVE_DEPTH,
    MAX_WORKERS,
    MIN_CONTEXT_CHARS,
    VALID_PROFILES,
    normalize_extension,
    parse_archive_depth,
    settings_for_profile,
)
from application import activity, schedule, storage
from export.memory import DEFAULT_MEMORY_PERCENT, MAX_MEMORY_PERCENT, MIN_MEMORY_MB, MIN_MEMORY_PERCENT
import time


# (flag, argparse dest, what it turns on or off, ScanSettings field). Each gets --flag and --no-flag.
OPTIONAL_OUTPUT_FLAGS = (
    ("toc", "table_of_contents", "the Table of Contents"), ("export-settings", "export_settings", "the Export Settings section"),
    ("type-summary", "type_summary", "the File Type Summary"), ("largest-files", "largest_files", "the Largest Files list"),
    ("export-summary", "export_summary", "the Export Summary section"),
    ("completeness-check", "completeness_check", "the Source Completeness Check section (the check itself always runs)"),
    ("skip-summary", "skip_summary", "the Skip Reason Summary section"),
    ("manifest", "manifest", "writing PROJECT_MANIFEST.json"), ("summary-file", "summary_file", "writing PROJECT_SUMMARY.txt"),
)
OPTIONAL_OUTPUT_FIELDS = {
    "table_of_contents": "include_table_of_contents", "export_settings": "include_export_settings",
    "type_summary": "include_type_summary", "largest_files": "include_largest_files",
    "export_summary": "include_export_summary", "completeness_check": "include_completeness_check",
    "skip_summary": "include_skip_summary", "manifest": "write_manifest", "summary_file": "write_summary_file",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=f"{APP_NAME} v{APP_VERSION}")
    parser.add_argument("root", nargs="?", help="Project folder to export. If omitted, GUI mode launches.")
    parser.add_argument("--profile", choices=sorted(VALID_PROFILES), default=DEFAULT_PROFILE)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--max-file-bytes", type=int, default=None)
    parser.add_argument("--max-total-bytes", type=int, default=None)
    parser.add_argument("--extensions", default=None)
    parser.add_argument("--exclude-dir", action="append", default=[])
    parser.add_argument("--exclude-file", action="append", default=[])
    parser.add_argument("--no-zip", action="store_true")
    parser.add_argument("--no-redact", action="store_true")
    parser.add_argument("--no-hashes", action="store_true")
    parser.add_argument("--no-line-counts", action="store_true")
    parser.add_argument("--no-tree", action="store_true")
    parser.add_argument("--no-index", action="store_true")
    parser.add_argument("--no-contents", action="store_true")
    parser.add_argument("--no-skipped-details", action="store_true")
    parser.add_argument("--skipped-details-limit", type=int, default=None)
    parser.add_argument(
        "--max-context-chars", type=int, default=None, metavar="N",
        help=f"Most characters in one context file; the rest continues in PROJECT_CONTEXT_2.md, ... (0: no limit, the default; otherwise at least {MIN_CONTEXT_CHARS}).",
    )
    for flag, dest, label in OPTIONAL_OUTPUT_FLAGS:
        parser.add_argument(
            f"--{flag}", action=argparse.BooleanOptionalAction, default=None, dest=dest,
            help=f"Turn {label} on (--{flag}) or off (--no-{flag}). Without either, the profile decides.",
        )
    parser.add_argument("--scan-archives", action="store_true", help="Open every archive in the project and write its files in an Archive Contents section at the bottom of PROJECT_CONTEXT.md (off by default).")
    parser.add_argument("--no-scan-archives", action="store_true")
    parser.add_argument("--archive-depth", metavar="N|unlimited", default=None, help="How many layers of archives inside archives to open: 1 to 99, or unlimited (default 10).")
    parser.add_argument("--git-state", action="store_true")
    parser.add_argument("--no-git-state", action="store_true")
    parser.add_argument("--git-state-commit-limit", type=int, default=None)
    parser.add_argument("--use-last-settings", action="store_true")
    parser.add_argument("--remember-settings", action="store_true")
    parser.add_argument("--load-profile", metavar="NAME", default=None)
    parser.add_argument("--save-profile", metavar="NAME", default=None)
    parser.add_argument("--delete-profile", metavar="NAME", default=None)
    parser.add_argument("--list-profiles", action="store_true")
    parser.add_argument("--flat-output", action="store_true")
    parser.add_argument(
        "--workers", default=None, metavar="auto|N",
        help=f"Capture threads: 'auto' (default, every detected CPU core) or 1-{MAX_WORKERS}.",
    )
    parser.add_argument("--progress", action="store_true", help="Print build phases to stderr.")
    memory = parser.add_mutually_exclusive_group()
    memory.add_argument(
        "--max-memory-percent", type=int, default=None, metavar="N",
        help=f"Most of this computer's memory an export may use, in percent ({MIN_MEMORY_PERCENT}-{MAX_MEMORY_PERCENT}, default {DEFAULT_MEMORY_PERCENT}).",
    )
    memory.add_argument(
        "--max-memory-mb", type=int, default=None, metavar="MB",
        help=f"The same limit in MB (1 MB = 1,000,000 bytes, at least {MIN_MEMORY_MB}) instead of a percent.",
    )
    parser.add_argument(
        "--every-hours", default=None, metavar="H",
        help=f"Keep running and export again every H hours ({schedule.MIN_HOURS:g}-{schedule.MAX_HOURS:g}, decimals allowed) until Ctrl+C.",
    )
    parser.add_argument("--max-runs", type=int, default=None, metavar="N", help="With --every-hours: stop after N exports.")
    parser.add_argument("--show-log", nargs="?", const=50, type=int, default=None, metavar="N",
                        help="Print the last N lines of the activity log (default 50).")
    return parser


def settings_from_args(args):
    settings = settings_for_profile(args.profile)
    if args.use_last_settings:
        remembered = storage.load_last_settings()
        if remembered is not None:
            settings = remembered
    if args.load_profile:
        loaded = storage.load_profile(args.load_profile)
        if loaded is not None:
            settings = loaded
        else:
            print(f"Warning: custom profile '{args.load_profile}' was not found; continuing with the settings that would otherwise apply.")
    if args.output_dir:
        settings.output_dir_name = args.output_dir
    if args.max_file_bytes is not None:
        if args.max_file_bytes <= 0:
            raise ValueError(f"--max-file-bytes must be a positive integer (got {args.max_file_bytes}).")
        settings.max_file_bytes = args.max_file_bytes
    if args.max_total_bytes is not None:
        if args.max_total_bytes <= 0:
            raise ValueError(f"--max-total-bytes must be a positive integer (got {args.max_total_bytes}).")
        settings.max_total_bytes = args.max_total_bytes
    if args.extensions:
        settings.include_extensions = {normalize_extension(i) for i in args.extensions.split(",") if i.strip()}
    if args.exclude_dir:
        settings.exclude_dirs.update(args.exclude_dir)
    if args.exclude_file:
        settings.exclude_files.update(args.exclude_file)
    if args.no_zip:
        settings.include_snapshot_zip = False
    if args.no_redact:
        settings.redact_sensitive_lines = False
    if args.no_hashes:
        settings.include_hashes = False
    if args.no_line_counts:
        settings.include_line_counts = False
    if args.no_tree:
        settings.include_folder_tree = False
    if args.no_index:
        settings.include_file_index = False
    if args.no_contents:
        settings.include_file_contents = False
    if args.no_skipped_details:
        settings.include_skipped_details = False
    if args.skipped_details_limit is not None:
        settings.skipped_details_limit = max(0, args.skipped_details_limit)
    if args.max_memory_percent is not None:
        settings.max_memory_percent = args.max_memory_percent
        settings.max_memory_mb = 0  # a percent on the command line replaces an MB limit from a profile
    if args.max_memory_mb is not None:
        settings.max_memory_mb = args.max_memory_mb
    if args.max_context_chars is not None:
        settings.max_context_chars = args.max_context_chars
    for dest, field in OPTIONAL_OUTPUT_FIELDS.items():
        if getattr(args, dest) is not None:
            setattr(settings, field, getattr(args, dest))
    if args.scan_archives:
        settings.scan_archives = True
    if args.no_scan_archives:
        settings.scan_archives = False
    if args.archive_depth is not None:
        settings.archive_depth = parse_archive_depth_arg(args.archive_depth)
    if args.git_state:
        settings.include_git_state = True
    if args.no_git_state:
        settings.include_git_state = False
    if args.git_state_commit_limit is not None:
        settings.git_state_commit_limit = max(0, args.git_state_commit_limit)
    if args.flat_output:
        settings.timestamped_export_folder = False
    if args.workers is not None:
        settings.workers = parse_workers_arg(args.workers)
    return settings


def parse_archive_depth_arg(value: str) -> int | str:
    depth = parse_archive_depth(value)
    if depth is None:
        raise ValueError(f"--archive-depth must be 'unlimited' or a whole number from 1 to {MAX_ARCHIVE_DEPTH} (got {value!r}).")
    return depth


def parse_workers_arg(value: str) -> int | str:
    text = value.strip().lower()
    if text == AUTO_WORKERS:
        return AUTO_WORKERS
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"--workers must be 'auto' or a whole number from 1 to {MAX_WORKERS} (got {value!r}).") from None


def run_profile_list() -> None:
    names = storage.list_profiles()
    print(f"{APP_NAME} v{APP_VERSION}")
    print()
    if names:
        print("Custom profiles:")
        for name in names:
            print(f"  - {name}")
    else:
        print("No custom profiles saved yet.")


def run_profile_delete(name: str) -> None:
    deleted = storage.delete_profile(name)
    print(f"{APP_NAME} v{APP_VERSION}")
    print()
    if deleted:
        print(f"Deleted custom profile '{name}'.")
    else:
        print(f"No custom profile named '{name}' was found.")


def move_legacy_state() -> None:
    """Bring settings saved beside run.py by v4.2.0 or earlier into the per-user folder, once."""
    try:
        moved = storage.migrate_legacy_state()
    except (OSError, TimeoutError) as exc:
        print(
            f"Warning: could not move saved settings to {storage.application_dir()}: {exc}\n"
            f"Your existing files in {storage.legacy_state_dir()} were left untouched.",
            file=sys.stderr,
        )
        return
    if moved:
        print(f"Moved saved settings ({', '.join(moved)}) to {storage.application_dir()}.", file=sys.stderr)


def upgrade_saved_settings() -> None:
    """Add the Brisart Custom Code lists to settings saved by v4.3.0 or earlier, once."""
    try:
        upgraded = storage.upgrade_saved_lists_once()
    except (OSError, TimeoutError) as exc:
        print(
            f"Warning: could not add the Brisart Custom Code file types to saved settings in {storage.application_dir()}: {exc}\n"
            f"Your saved settings were left untouched.",
            file=sys.stderr,
        )
        return
    if upgraded:
        print(f"Added the Brisart Custom Code file types to saved settings ({', '.join(upgraded)}).", file=sys.stderr)


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    move_legacy_state()
    upgrade_saved_settings()

    if args.list_profiles:
        run_profile_list()
        if not args.root:
            return

    if args.delete_profile:
        run_profile_delete(args.delete_profile)
        if not args.root:
            return

    if args.show_log is not None:
        lines = activity.read_log(args.show_log)
        print("\n".join(lines) if lines else f"No activity logged yet ({activity.log_path()}).")
        if not args.root:
            return

    if not args.root:
        from gui.window import run_gui
        run_gui()
        return

    def print_progress(event: Progress) -> None:
        count = f" {event.completed}/{event.total}" if event.total else ""
        print(f"[{event.phase}]{count} {event.message}".rstrip(), file=sys.stderr)

    try:
        settings = settings_from_args(args)
        every = schedule.parse_hours(args.every_hours) if args.every_hours is not None else None
        if every is not None:
            run_repeatedly(args, settings, every, print_progress if args.progress else None)
            return
        result = activity.run_export(
            Path(args.root), settings, source="command-line", progress=print_progress if args.progress else None,
            remember=args.remember_settings,
        )
    except (ValueError, OSError) as exc:
        print(f"{APP_NAME} v{APP_VERSION}")
        print()
        print(f"Build failed: {exc}")
        sys.exit(1)
    except KeyboardInterrupt:
        print(f"{APP_NAME} v{APP_VERSION}")
        print()
        print("Build interrupted; no export was published.")
        sys.exit(130)

    if args.save_profile:
        try:
            storage.save_profile(args.save_profile, settings)
            print(f"Saved custom profile '{args.save_profile}'.")
        except (ValueError, OSError) as exc:
            print(f"Could not save custom profile: {exc}")

    print(f"{APP_NAME} v{APP_VERSION}")
    print()
    print("Build completed")
    print("----------------")
    print(f"Export Folder: {result.export_dir}")
    print(f"Context File : {result.context_path}")
    for extra in result.context_paths[1:]:
        print(f"Context Part : {extra}")
    if result.manifest_path:
        print(f"Manifest File: {result.manifest_path}")
    if result.summary_path:
        print(f"Summary File : {result.summary_path}")
    print(f"Settings File: {result.settings_path}")
    if result.snapshot_path:
        print(f"Snapshot Zip : {result.snapshot_path}")
    if result.git_branch or result.git_commit_short:
        dirty_display = "unverified" if result.git_is_dirty is None else ("dirty" if result.git_is_dirty else "clean")
        print(f"Git State    : {result.git_branch or '(detached HEAD)'} @ {result.git_commit_short or 'unknown'} ({dirty_display})")
    print()
    print(f"Included Files: {result.included_count}")
    print(f"Skipped Files : {result.skipped_count}")
    print(f"Included Bytes: {result.total_included_bytes}")
    print(f"Capture Workers: {result.capture_workers}")
    print(f"Memory        : {result.memory_report}")


def run_repeatedly(args, settings, every_hours: float, progress) -> None:
    """Export now and then every every_hours until Ctrl+C or --max-runs exports. A failed run is logged and the loop goes on."""
    runs = 0
    activity.log("AUTO_SCHEDULE", source="command-line", every_hours=f"{every_hours:g}", project=args.root)
    print(f"{APP_NAME} v{APP_VERSION}: exporting {args.root} every {every_hours:g} hours. Press Ctrl+C to stop.")
    try:
        while True:
            try:
                result = activity.run_export(Path(args.root), settings, source="command-line", progress=progress,
                                             remember=args.remember_settings)
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Export written: {result.export_dir}", flush=True)
            except (ValueError, OSError) as exc:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Export stopped: {str(exc).splitlines()[0]}", flush=True)
            runs += 1
            if args.max_runs is not None and runs >= args.max_runs:
                return
            time.sleep(every_hours * 3600)
    except KeyboardInterrupt:
        print("Automatic exports stopped.")

