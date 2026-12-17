"""
File: automation/daily_snapshot_runner.py

Purpose
-------
Run snapshots on a schedule with no window open. A JSON config lists jobs (a name, a folder and
  options); `daily --once` runs every job that has not run today and exits, which suits a
  scheduled task or cron entry, and `daily --watch` stays running and does the same once a day.
  Jobs use the same engine as the window and the command line, so a scheduled snapshot is
  identical on disk to one made by hand.

Communication / relationships
-----------------------------
Started by cli.py (the daily command through add_daily_arguments and run_daily_command). Calls
  engine/snapshot_builder.create_snapshot, engine/retention (when a job asks for pruning),
  engine/schedule.daily_due and parse_run_time, engine/settings.megabytes_to_bytes, and
  engine/files (atomic writes). Writes the state file, the log and a lock file next to the config
  file. engine/ never imports this module.

Settings / parameters
---------------------
Config keys: jobs, run_hour (0-23), run_minute (0-59), state_filename, log_filename. Per job:
  name (unique), source_folder, archive_description, enabled, include_zip_snapshot,
  include_hashes, include_folder_tree, include_diff_report, include_project_context_bundle,
  max_file_mb, max_total_mb (both above zero), and, new in 3.0.0, keep_last and keep_within_days
  (default 0 = never delete anything; when either is above zero the job prunes its own store
  after a successful snapshot, using the same rules and safeguards as the prune command). A
  relative source_folder is resolved against the folder containing the config file, not the
  current directory. Exit codes of `daily --once`: 0 all jobs succeeded or nothing was due,
  1 a job failed or the config is invalid, 3 another run holds the lock.

Edge cases
----------
A config is rejected, with a message naming the problem, for an unknown type, a duplicate job
  name (jobs are tracked by name, so two jobs with one name used to share a last-run date and the
  second was silently skipped), an hour or minute out of range, a non-positive size limit, or a
  state or log file name that contains a folder. State is saved after every job, atomically, so a
  crash keeps earlier results; a state file that cannot be read is renamed aside (.corrupt) and
  the runner starts fresh instead of overwriting it. History is capped at MAX_HISTORY_ENTRIES.
  A job that fails is not marked as run today, so the next pass retries it. Two runs at once
  (a watcher plus a scheduled task) are prevented by a lock file; a lock older than
  STALE_LOCK_SECONDS (24 hours) is treated as left behind by a crash.

Known limitations
-----------------
Does not install itself as a service or scheduled task and does not hide itself; the person
  running it keeps it running. The lock is a file, so it cannot protect two computers sharing
  one config over a network share. The watcher checks every 30 seconds. Failed-job retry waits an
  hour in the watcher (engine/schedule.RETRY_AFTER) but not under repeated `--once` calls.

Examples
--------
    python run.py daily --init-config --config DAILY_SNAPSHOT_CONFIG.json
    python run.py daily --once --config DAILY_SNAPSHOT_CONFIG.json
    python run.py daily --once --force         # run jobs again even if they ran today
    python run.py daily --watch
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from engine.app_info import (
    APP_VERSION as ARCHIVE_SNAPSHOT_VERSION,
    DAILY_CONFIG_FILENAME,
    DAILY_LOCK_FILENAME,
    DAILY_LOG_FILENAME,
    DAILY_STATE_FILENAME,
)
from engine.files import timestamp_now, write_json_atomic
from engine.retention import RetentionPolicy, apply_retention
from engine.schedule import RETRY_AFTER, daily_due, parse_run_time
from engine.settings import ArchiveSettings, megabytes_to_bytes
from engine.snapshot_builder import create_snapshot
from engine.snapshot_writer import human_bytes

APP_NAME = "ArchiveSnapshot daily runner"
MAX_HISTORY_ENTRIES = 365
STALE_LOCK_SECONDS = 24 * 60 * 60
WATCH_POLL_SECONDS = 30
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_LOCKED = 3


class ConfigError(ValueError):
    """The daily snapshot config cannot be used; the message says why."""


class RunLockedError(RuntimeError):
    """Another daily run holds the lock file."""


@dataclass(slots=True)
class DailySnapshotJob:
    """
    One configured daily snapshot job.
    """

    name: str
    source_folder: str
    archive_description: str = ""
    enabled: bool = True
    include_zip_snapshot: bool = True
    include_hashes: bool = True
    include_folder_tree: bool = True
    include_diff_report: bool = True
    include_project_context_bundle: bool = True
    max_file_mb: float = 2000
    max_total_mb: float = 100000
    keep_last: int = 0
    keep_within_days: int = 0


@dataclass(slots=True)
class DailySnapshotConfig:
    """
    Daily snapshot configuration: a list of jobs plus a preferred run time.
    """

    jobs: list[DailySnapshotJob] = field(default_factory=list)
    run_hour: int = 2
    run_minute: int = 0
    state_filename: str = DAILY_STATE_FILENAME
    log_filename: str = DAILY_LOG_FILENAME

    def to_jsonable(self) -> dict[str, Any]:
        return {
            "jobs": [asdict(job) for job in self.jobs],
            "run_hour": self.run_hour,
            "run_minute": self.run_minute,
            "state_filename": self.state_filename,
            "log_filename": self.log_filename,
        }


def today_key() -> str:
    """
    Return today's local date key.
    """

    return datetime.datetime.now().astimezone().strftime("%Y-%m-%d")


def _plain_filename(value: Any, key: str) -> str:
    if not isinstance(value, str) or not value or Path(value).name != value or value in (".", ".."):
        raise ConfigError(f"{key} must be a plain file name without a folder, not {value!r}.")
    return value


def _whole_number(value: Any, key: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or int(value) != value:
        raise ConfigError(f"{key} must be a whole number, not {value!r}.")
    if value < minimum:
        raise ConfigError(f"{key} must be at least {minimum}.")
    return int(value)


def _flag(value: Any, key: str) -> bool:
    if not isinstance(value, bool):
        raise ConfigError(f"{key} must be true or false, not {value!r}.")
    return value


def _megabytes(value: Any, key: str) -> float:
    try:
        megabytes_to_bytes(value, key)
    except ValueError as error:
        raise ConfigError(str(error)) from None
    return float(value)


def load_config(path: Path) -> DailySnapshotConfig:
    """
    Load and validate daily snapshot config from disk.

    Raises FileNotFoundError when the file is missing and ConfigError for anything unusable.
    """

    if not path.exists():
        raise FileNotFoundError(
            f"Config file not found: {path}\n"
            f"Create one with: python run.py daily --init-config --config {path}"
        )

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise ConfigError(f"Config file is not valid JSON ({error}): {path}") from None
    if not isinstance(data, dict):
        raise ConfigError(f"Config file must hold a JSON object: {path}")

    raw_jobs = data.get("jobs", [])
    if not isinstance(raw_jobs, list):
        raise ConfigError("jobs must be a list.")

    try:
        run_hour, run_minute = parse_run_time(data.get("run_hour", 2), data.get("run_minute", 0))
    except ValueError as error:
        raise ConfigError(str(error)) from None

    jobs: list[DailySnapshotJob] = []
    seen: set[str] = set()
    for index, item in enumerate(raw_jobs, start=1):
        if not isinstance(item, dict):
            raise ConfigError(f"Job {index} must be an object.")
        name = item.get("name", "")
        if not isinstance(name, str):
            raise ConfigError(f"Job {index}: name must be text.")
        source = item.get("source_folder", "")
        if not isinstance(source, str):
            raise ConfigError(f"Job {index}: source_folder must be text.")
        if name.strip():
            if name in seen:
                raise ConfigError(
                    f"Two jobs are named {name!r}. Job names must be unique because the "
                    "last-run date is kept per name."
                )
            seen.add(name)
        description = item.get("archive_description", "")
        if not isinstance(description, str):
            raise ConfigError(f"Job {name or index}: archive_description must be text.")
        label = f"Job {name or index}"
        jobs.append(
            DailySnapshotJob(
                name=name,
                source_folder=source,
                archive_description=description,
                enabled=_flag(item.get("enabled", True), f"{label}: enabled"),
                include_zip_snapshot=_flag(item.get("include_zip_snapshot", True), f"{label}: include_zip_snapshot"),
                include_hashes=_flag(item.get("include_hashes", True), f"{label}: include_hashes"),
                include_folder_tree=_flag(item.get("include_folder_tree", True), f"{label}: include_folder_tree"),
                include_diff_report=_flag(item.get("include_diff_report", True), f"{label}: include_diff_report"),
                include_project_context_bundle=_flag(
                    item.get("include_project_context_bundle", True),
                    f"{label}: include_project_context_bundle",
                ),
                max_file_mb=_megabytes(item.get("max_file_mb", 2000), f"{label}: max_file_mb"),
                max_total_mb=_megabytes(item.get("max_total_mb", 100000), f"{label}: max_total_mb"),
                keep_last=_whole_number(item.get("keep_last", 0), f"{label}: keep_last"),
                keep_within_days=_whole_number(item.get("keep_within_days", 0), f"{label}: keep_within_days"),
            )
        )

    return DailySnapshotConfig(
        jobs=jobs,
        run_hour=run_hour,
        run_minute=run_minute,
        state_filename=_plain_filename(data.get("state_filename", DAILY_STATE_FILENAME), "state_filename"),
        log_filename=_plain_filename(data.get("log_filename", DAILY_LOG_FILENAME), "log_filename"),
    )


def save_config(path: Path, config: DailySnapshotConfig) -> None:
    """
    Save config file.
    """

    write_json_atomic(path, config.to_jsonable())


def create_default_config(path: Path) -> None:
    """
    Create an example config file.
    """

    if path.exists():
        raise FileExistsError(f"Config already exists: {path}")

    example = DailySnapshotConfig(
        jobs=[
            DailySnapshotJob(
                name="Example Snapshot Job",
                source_folder=str(Path.cwd()),
                archive_description=(
                    "Example daily snapshot job. Replace this with the folder "
                    "you want to preserve."
                ),
                enabled=False,
            )
        ],
        run_hour=2,
        run_minute=0,
    )
    save_config(path, example)


def load_state(path: Path) -> dict[str, Any]:
    """
    Load the state file.

    A missing file gives an empty state. A file that exists but cannot be read is moved aside
    to <name>.corrupt so it is not overwritten, and an empty state is returned.
    """

    empty: dict[str, Any] = {"last_run_by_job": {}, "history": []}
    if not path.exists():
        return empty

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("state is not an object")
    except (OSError, ValueError):
        try:
            os.replace(path, path.with_name(path.name + ".corrupt"))
        except OSError:
            pass
        return empty
    if not isinstance(data.get("last_run_by_job"), dict):
        data["last_run_by_job"] = {}
    if not isinstance(data.get("history"), list):
        data["history"] = []
    return data


def save_state(path: Path, state: dict[str, Any]) -> None:
    """
    Save state file atomically, keeping the history to the most recent MAX_HISTORY_ENTRIES.
    """

    history = state.get("history")
    if isinstance(history, list) and len(history) > MAX_HISTORY_ENTRIES:
        state["history"] = history[-MAX_HISTORY_ENTRIES:]
    write_json_atomic(path, state)


def append_log(path: Path, text: str) -> None:
    """
    Append to log file.
    """

    with path.open("a", encoding="utf-8") as handle:
        handle.write(text)
        if not text.endswith("\n"):
            handle.write("\n")


class RunLock:
    """
    A lock file that keeps two daily runs from working at the same time.

    Use as a context manager. Entering raises RunLockedError when another run holds a lock that
    is younger than STALE_LOCK_SECONDS.
    """

    def __init__(self, path: Path, stale_seconds: float = STALE_LOCK_SECONDS) -> None:
        self.path = path
        self.stale_seconds = stale_seconds
        self.held = False

    def __enter__(self) -> "RunLock":
        for _attempt in range(2):
            try:
                handle = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                try:
                    age = time.time() - self.path.stat().st_mtime
                except OSError:
                    continue
                if age >= self.stale_seconds:
                    try:
                        self.path.unlink()
                    except OSError:
                        pass
                    continue
                raise RunLockedError(
                    f"Another daily run appears to be in progress (lock file {self.path}). "
                    "If no run is active, delete that file."
                ) from None
            with os.fdopen(handle, "w", encoding="utf-8") as stream:
                stream.write(f"pid {os.getpid()} started {timestamp_now()}\n")
            self.held = True
            return self
        raise RunLockedError(f"Could not take the lock file {self.path}.")

    def __exit__(self, *_exc: object) -> None:
        if self.held:
            try:
                self.path.unlink()
            except OSError:
                pass
            self.held = False


def resolve_source_folder(job: DailySnapshotJob, config_dir: Path) -> Path:
    """Return the job's source folder, resolving a relative path against the config's folder."""
    folder = Path(job.source_folder).expanduser()
    if not folder.is_absolute():
        folder = config_dir / folder
    return folder


def run_job(job: DailySnapshotJob, config_dir: Path | None = None) -> dict[str, Any]:
    """
    Run one daily snapshot job using the shared engine.
    """

    source = resolve_source_folder(job, config_dir or Path.cwd())
    settings = ArchiveSettings(
        archive_name=job.name,
        archive_description=job.archive_description,
        include_zip_snapshot=job.include_zip_snapshot,
        include_hashes=job.include_hashes,
        include_folder_tree=job.include_folder_tree,
        include_diff_report=job.include_diff_report,
        include_project_context_bundle=job.include_project_context_bundle,
        max_file_bytes=megabytes_to_bytes(job.max_file_mb, "max_file_mb"),
        max_total_bytes=megabytes_to_bytes(job.max_total_mb, "max_total_mb"),
    )

    result = create_snapshot(source_root=source, settings=settings)

    outcome: dict[str, Any] = {
        "job_name": job.name,
        "source_folder": str(source),
        "created": timestamp_now(),
        "success": True,
        "export_dir": str(result.export_dir),
        "included_count": result.included_count,
        "skipped_count": result.skipped_count,
        "included_bytes": result.total_included_bytes,
        "included_size_readable": human_bytes(result.total_included_bytes),
        "summary_path": str(result.summary_path) if result.summary_path else "",
        "manifest_path": str(result.manifest_path) if result.manifest_path else "",
        "manifest_sha256": result.manifest_sha256,
        "hashes_path": str(result.hashes_path) if result.hashes_path else "",
        "tree_path": str(result.tree_path) if result.tree_path else "",
        "diff_path": str(result.diff_path) if result.diff_path else "",
        "project_context_path": str(result.project_context_path) if result.project_context_path else "",
        "zip_path": str(result.zip_path) if result.zip_path else "",
        "warnings": list(result.warnings),
    }

    if job.keep_last > 0 or job.keep_within_days > 0:
        plan = apply_retention(
            source,
            RetentionPolicy(keep_last=job.keep_last, keep_within_days=job.keep_within_days),
        )
        outcome["pruned_count"] = len(plan.removed)
        outcome["prune_failed_count"] = len(plan.failed)

    return outcome


def run_all_due_jobs(config_path: Path, force: bool = False) -> list[dict[str, Any]]:
    """
    Run all jobs that are due today.

    Raises RunLockedError when another run holds the lock, FileNotFoundError or ConfigError
    for an unusable config.
    """

    config = load_config(config_path)
    config_dir = config_path.parent
    state_path = config_dir / config.state_filename
    log_path = config_dir / config.log_filename

    with RunLock(config_dir / DAILY_LOCK_FILENAME):
        state = load_state(state_path)
        last_run_by_job = state.setdefault("last_run_by_job", {})
        history = state.setdefault("history", [])

        date_key = today_key()
        results: list[dict[str, Any]] = []

        append_log(
            log_path,
            (
                f"\n## Daily Snapshot Run - {timestamp_now()}\n\n"
                f"- Tool: `{APP_NAME} v{ARCHIVE_SNAPSHOT_VERSION}`\n"
                f"- Config: `{config_path}`\n"
                f"- Force run: `{force}`\n"
            ),
        )

        for job in config.jobs:
            if not job.enabled:
                append_log(log_path, f"- Skipped disabled job: `{job.name}`\n")
                continue

            if not job.name.strip():
                append_log(log_path, "- Skipped unnamed job.\n")
                continue

            if not job.source_folder.strip():
                append_log(log_path, f"- Skipped `{job.name}` because source folder is empty.\n")
                continue

            already_ran_today = last_run_by_job.get(job.name) == date_key
            if already_ran_today and not force:
                append_log(log_path, f"- Already ran today: `{job.name}`\n")
                continue

            try:
                result = run_job(job, config_dir)
                results.append(result)
                last_run_by_job[job.name] = date_key
                history.append(result)

                warning_lines = "".join(f"- Warning: {text}\n" for text in result["warnings"])
                prune_line = ""
                if "pruned_count" in result:
                    prune_line = (
                        f"- Pruned snapshots: `{result['pruned_count']}`"
                        f" (could not remove: `{result['prune_failed_count']}`)\n"
                    )
                append_log(
                    log_path,
                    (
                        f"### Job Complete: `{job.name}`\n\n"
                        f"- Source: `{result['source_folder']}`\n"
                        f"- Snapshot: `{result['export_dir']}`\n"
                        f"- Included files: `{result['included_count']}`\n"
                        f"- Skipped files: `{result['skipped_count']}`\n"
                        f"- Included size: `{result['included_size_readable']}`\n"
                        f"- Manifest SHA-256: `{result['manifest_sha256'] or 'not written'}`\n"
                        f"{prune_line}{warning_lines}"
                    ),
                )
            except Exception as exc:
                failure = {
                    "job_name": job.name,
                    "source_folder": job.source_folder,
                    "created": timestamp_now(),
                    "success": False,
                    "error": f"{type(exc).__name__}: {exc}",
                }
                results.append(failure)
                history.append(failure)

                append_log(
                    log_path,
                    (
                        f"### Job Failed: `{job.name}`\n\n"
                        f"- Source: `{job.source_folder}`\n"
                        f"- Error: `{failure['error']}`\n"
                    ),
                )
            save_state(state_path, state)

        save_state(state_path, state)
        return results


def should_run_now(
    config: DailySnapshotConfig,
    last_loop_date: str | None,
    last_failure: datetime.datetime | None = None,
    now: datetime.datetime | None = None,
) -> bool:
    """
    Determine if the long-running watcher should trigger now.
    """

    current = now or datetime.datetime.now().astimezone()
    return daily_due(
        current,
        config.run_hour,
        config.run_minute,
        last_loop_date,
        last_failure=last_failure,
        retry_after=RETRY_AFTER,
    )


def watch_daily(config_path: Path) -> None:
    """
    Long-running local watcher.

    This does not install itself. This does not hide itself. It only runs
    while the user keeps it running (e.g. in a terminal, or under a
    process manager / scheduled task the user sets up themselves).
    """

    print(f"{APP_NAME} v{ARCHIVE_SNAPSHOT_VERSION}")
    print("Daily snapshot watcher started.")
    print(f"Config: {config_path}")
    print("Press Ctrl+C to stop.")
    print()

    last_loop_date: str | None = None
    last_failure: datetime.datetime | None = None

    while True:
        try:
            config = load_config(config_path)
            if should_run_now(config, last_loop_date, last_failure):
                started_on = today_key()
                print(f"[{timestamp_now()}] Running due snapshot jobs...")
                results = run_all_due_jobs(config_path, force=False)
                if any(not item.get("success") for item in results):
                    last_failure = datetime.datetime.now().astimezone()
                    print(f"[{timestamp_now()}] Some jobs failed; they will be retried later today.")
                else:
                    last_failure = None
                    last_loop_date = started_on
                print(f"[{timestamp_now()}] Daily snapshot pass complete.")
            time.sleep(WATCH_POLL_SECONDS)
        except KeyboardInterrupt:
            print()
            print("Daily snapshot watcher stopped.")
            return
        except RunLockedError as exc:
            print(f"[{timestamp_now()}] {exc}")
            time.sleep(WATCH_POLL_SECONDS * 2)
        except Exception as exc:
            print(f"[{timestamp_now()}] Error: {exc}")
            time.sleep(WATCH_POLL_SECONDS * 2)


def add_daily_arguments(parser: argparse.ArgumentParser) -> None:
    """
    Attach daily-automation CLI arguments to a parser (used by cli.py).
    """

    parser.add_argument(
        "--config",
        default=DAILY_CONFIG_FILENAME,
        help="Path to daily snapshot config JSON file.",
    )
    parser.add_argument(
        "--init-config",
        action="store_true",
        help="Create an example config file.",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run due jobs once and exit (exit status 1 if any job failed).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Run jobs even if they already ran today.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Run as a visible daily watcher process.",
    )


def run_daily_command(parsed: argparse.Namespace) -> int:
    """
    Handle the 'daily' subcommand from cli.py.
    """

    config_path = Path(parsed.config).expanduser().resolve()

    try:
        if parsed.init_config:
            create_default_config(config_path)
            print(f"Created example config: {config_path}")
            return EXIT_OK

        if parsed.once:
            results = run_all_due_jobs(config_path, force=parsed.force)
            print(f"{APP_NAME} v{ARCHIVE_SNAPSHOT_VERSION}")
            print("Run complete.")
            print(f"Jobs processed: {len(results)}")
            failed = 0
            for result in results:
                if result.get("success"):
                    print(f"- {result.get('job_name')}: {result.get('export_dir')}")
                    for text in result.get("warnings", []):
                        print(f"    warning: {text}")
                else:
                    failed += 1
                    print(f"- {result.get('job_name')}: FAILED - {result.get('error')}")
            return EXIT_FAILED if failed else EXIT_OK

        if parsed.watch:
            watch_daily(config_path)
            return EXIT_OK
    except RunLockedError as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_LOCKED
    except (FileNotFoundError, FileExistsError, ConfigError) as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_FAILED

    print(f"{APP_NAME} v{ARCHIVE_SNAPSHOT_VERSION}")
    print("No action specified. Use --init-config, --once, or --watch.")
    return EXIT_OK
