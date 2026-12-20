"""
File: application/activity.py

Purpose
-------
Run one export the way both interfaces do (run_export: create it, record it in the history, remember
  the settings when asked, and write it to the activity log) and own the activity log itself
  (pch_activity.log): one line per export started, finished, stopped, cancelled, or failed, and per
  change to automatic exports, so what the tool did, when, and with how much memory can be read back
  later.

Communication / relationships
-----------------------------
Imports application/identity.py (the log's file name), application/storage.py (application_dir,
  record_export, save_last_settings), export/pipeline.py (create_context, BuildResult), and
  export/events.py (BuildCancelled). Imported by cli.py (run_export, read_log), gui/build_tab.py
  (run_export), and gui/extras_tab.py (log, read_log, log_path).

Settings / parameters
---------------------
The log lives beside the other state files (storage.application_dir(), or PCH_STATE_DIR). Each line
  is "<local time with offset>  <EVENT>  key=value ...", values with spaces quoted and line breaks
  removed. Events: EXPORT_STARTED, EXPORT_DONE (files, skipped, bytes, parts, seconds, memory peak
  and limit, folder), EXPORT_STOPPED (a completeness or memory stop), EXPORT_CANCELLED, EXPORT_FAILED,
  and AUTO_SCHEDULE. source says who started it: window, automatic, or command-line. At MAX_LOG_BYTES
  (1 MB) the log is renamed to pch_activity.log.1 (replacing an older one) and a new one starts.

Edge cases
----------
Logging never fails an export: a log that cannot be written is skipped silently. run_export records
  history and the log for a finished export even when a later step fails, and re-raises every
  export error after logging it, so callers keep their own messages. read_log returns the last lines,
  or nothing when there is no log yet.

Known limitations
-----------------
Two processes writing at the same moment can interleave within the same second, but each line is
  written with one call. The log holds paths of this computer and is not redacted; it never holds
  file contents.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from application import activity
    from export.settings import settings_for_profile

    result = activity.run_export(Path("/path/to/project"), settings_for_profile("archive"), source="command-line")
    print("\\n".join(activity.read_log(5)))
"""

from __future__ import annotations

from pathlib import Path
from threading import Event, Lock
from typing import Callable
import datetime
import os
import time

from application import storage
from application.identity import ACTIVITY_LOG_FILENAME
from export.events import BuildCancelled
from export.pipeline import BuildResult, create_context
from export.settings import ScanSettings

MAX_LOG_BYTES = 1_000_000
_LOCK = Lock()


def log_path(app_dir: Path | None = None) -> Path:
    return (app_dir or storage.application_dir()) / ACTIVITY_LOG_FILENAME


def _value(value: object) -> str:
    text = " ".join(str(value).split())
    return f'"{text}"' if (" " in text or not text) else text


def log(event: str, app_dir: Path | None = None, **fields: object) -> None:
    """Append one line to the activity log. Never raises."""
    stamp = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    line = f"{stamp}  {event}" + "".join(f"  {key}={_value(value)}" for key, value in fields.items()) + "\n"
    try:
        with _LOCK:
            path = log_path(app_dir)
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                if path.stat().st_size >= MAX_LOG_BYTES:
                    os.replace(path, path.with_name(path.name + ".1"))
            except FileNotFoundError:
                pass
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(line)
    except OSError:
        pass


def read_log(lines: int = 50, app_dir: Path | None = None) -> list[str]:
    """The last lines of the activity log, oldest first."""
    try:
        with open(log_path(app_dir), encoding="utf-8", errors="replace") as handle:
            return [line.rstrip("\n") for line in handle.readlines()[-max(0, lines):]]
    except OSError:
        return []


def _megabytes(value: int | None) -> str:
    return "unknown" if not value else f"{value / 1e6:.0f}MB"


def run_export(
    root: Path,
    settings: ScanSettings,
    source: str,
    cancel: Event | None = None,
    progress: Callable | None = None,
    remember: bool = False,
    app_dir: Path | None = None,
) -> BuildResult:
    """Create one export, then record it in the history and the activity log (and remember the settings when asked)."""
    log("EXPORT_STARTED", app_dir, source=source, project=root, profile=settings.profile)
    started = time.monotonic()
    try:
        result = create_context(root, settings=settings, cancel=cancel, progress=progress)
    except BuildCancelled:
        log("EXPORT_CANCELLED", app_dir, source=source, project=root)
        raise
    except ValueError as exc:
        log("EXPORT_STOPPED", app_dir, source=source, project=root, reason=str(exc).splitlines()[0])
        raise
    except Exception as exc:
        log("EXPORT_FAILED", app_dir, source=source, project=root, error=f"{type(exc).__name__}: {exc}")
        raise
    if remember:
        storage.save_last_settings(settings, app_dir)
    storage.record_export(result, settings, app_dir)
    log(
        "EXPORT_DONE", app_dir, source=source, project=result.root, files=result.included_count,
        skipped=result.skipped_count, bytes=result.total_included_bytes, parts=len(result.context_paths),
        seconds=f"{time.monotonic() - started:.1f}", memory_peak=_megabytes(result.memory_peak),
        memory_limit=_megabytes(result.memory_budget), folder=result.export_dir,
    )
    return result
