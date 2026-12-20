"""
File: application/schedule.py

Purpose
-------
Own automatic exports: whether they are on, how many hours apart, which project folder, and when the
  last one ran (automatic_exports.json beside the other state files), and decide when the next one is
  due. The desktop window runs them while it is open (gui/extras_tab.py); the command line runs them
  in the foreground with --every-hours (cli.py).

Communication / relationships
-----------------------------
Imports application/identity.py (the file name) and application/storage.py (application_dir,
  state_lock, atomic_write). Imported by gui/extras_tab.py (load, save,
  mark_ran, next_due, describe_next) and cli.py (MIN_HOURS, MAX_HOURS, parse_hours).

Settings / parameters
---------------------
Schedule(enabled, every_hours, project_folder, last_run). every_hours is a number of hours from
  MIN_HOURS (0.25, fifteen minutes) to MAX_HOURS (720, thirty days), decimals allowed; the default
  is DEFAULT_HOURS (1). last_run is a Unix time, 0 when it never ran. next_due is last_run plus the
  interval, or now when it never ran. Each export uses the export settings the window shows at the
  moment it starts.

Edge cases
----------
A file that is missing, unreadable, or has values of the wrong type or out of range loads as the
  defaults for those values (off, 1 hour, no folder). A last_run in the future (a clock moved back) is
  treated as now, so automatic exports never stop for longer than one interval. A failed save of the
  last run is ignored; the next start may then run one export early.

Known limitations
-----------------
Nothing runs while neither the window nor a command-line loop is running; this is not an operating
  system service. A missed export is not caught up more than once: after a long gap, one export runs
  and the next follows one interval later.

Examples
--------
Usage from the directory containing run.py:

    import time
    from application import schedule

    plan = schedule.Schedule(enabled=True, every_hours=6, project_folder="/path/to/project")
    schedule.save(plan)
    print(schedule.describe_next(schedule.load(), time.time()))
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import datetime
import json
import math
import time

from application import storage
from application.identity import SCHEDULE_FILENAME

MIN_HOURS = 0.25
MAX_HOURS = 720.0
DEFAULT_HOURS = 1.0


@dataclass(slots=True)
class Schedule:
    enabled: bool = False
    every_hours: float = DEFAULT_HOURS
    project_folder: str = ""
    last_run: float = 0.0


def parse_hours(value: object) -> float:
    """Hours from a field, a saved file, or the command line; ValueError when not a number from MIN_HOURS to MAX_HOURS."""
    if isinstance(value, bool):
        raise ValueError("Every ... hours must be a number.")
    try:
        hours = float(str(value).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Every ... hours must be a number, for example 1, 6, or 0.5.") from None
    if not math.isfinite(hours) or not MIN_HOURS <= hours <= MAX_HOURS:
        raise ValueError(f"Every ... hours must be from {MIN_HOURS:g} (15 minutes) to {MAX_HOURS:g} (30 days).")
    return hours


def schedule_path(app_dir: Path | None = None) -> Path:
    return (app_dir or storage.application_dir()) / SCHEDULE_FILENAME


def load(app_dir: Path | None = None) -> Schedule:
    try:
        raw = json.loads(schedule_path(app_dir).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Schedule()
    if not isinstance(raw, dict):
        return Schedule()
    plan = Schedule()
    if isinstance(raw.get("enabled"), bool):
        plan.enabled = raw["enabled"]
    try:
        plan.every_hours = parse_hours(raw.get("every_hours", DEFAULT_HOURS))
    except ValueError:
        pass
    if isinstance(raw.get("project_folder"), str):
        plan.project_folder = raw["project_folder"]
    last = raw.get("last_run")
    if isinstance(last, (int, float)) and not isinstance(last, bool) and math.isfinite(last) and last >= 0:
        plan.last_run = float(last)
    return plan


def save(plan: Schedule, app_dir: Path | None = None) -> None:
    """Write the schedule. Raises OSError or TimeoutError when the settings folder cannot be written."""
    with storage.state_lock(app_dir):
        storage.atomic_write(schedule_path(app_dir), json.dumps(asdict(plan), indent=2))


def mark_ran(plan: Schedule, when: float, app_dir: Path | None = None) -> None:
    plan.last_run = when
    try:
        save(plan, app_dir)
    except (OSError, TimeoutError):
        pass


def next_due(plan: Schedule, now: float) -> float:
    """When the next automatic export is due (a Unix time); now when it never ran or the clock went back."""
    if plan.last_run <= 0 or plan.last_run > now:
        return now
    return plan.last_run + plan.every_hours * 3600


def describe_next(plan: Schedule, now: float | None = None) -> str:
    now = time.time() if now is None else now
    if not plan.enabled:
        return "Automatic exports are off."
    if not plan.project_folder:
        return "Choose a project folder to start automatic exports."
    due = next_due(plan, now)
    when = datetime.datetime.fromtimestamp(due).astimezone().strftime("%Y-%m-%d %H:%M")
    last = (
        datetime.datetime.fromtimestamp(plan.last_run).astimezone().strftime("%Y-%m-%d %H:%M")
        if plan.last_run else "never"
    )
    hours = f"{plan.every_hours:g} hour" + ("" if plan.every_hours == 1 else "s")
    return f"Every {hours}. Last automatic export: {last}. Next: {'now' if due <= now else when} (while this window is open)."
