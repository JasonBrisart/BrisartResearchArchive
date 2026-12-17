"""
File: ui/app_settings.py

Purpose
-------
Load and save what the window remembers between runs: the last folder, the snapshot options, the
  daily-mode time, and which day daily mode last ran for each folder. It decides where those files
  live, and migrates the old location without deleting anything.

Communication / relationships
-----------------------------
Used by ui/app.py (load_app_settings at start-up), ui/settings_tab.py (save_app_settings, the
  daily-mode state functions) and tests. Reads AppSettings from engine/settings.py, file names and
  the state-folder names from engine/app_info.py, atomic writes from engine/files.py and the time
  check from engine/schedule.py. It does not import tkinter.

Settings / parameters
---------------------
State folder: the folder named by ARCHIVE_SNAPSHOT_STATE_DIR when set, otherwise
  %APPDATA%\\Brisart Research Archive\\ArchiveSnapshot on Windows, ~/Library/Application
  Support/Brisart Research Archive/ArchiveSnapshot on macOS, and
  $XDG_CONFIG_HOME (or ~/.config)/Brisart Research Archive/ArchiveSnapshot elsewhere. Files:
  ARCHIVE_SNAPSHOT_SETTINGS.json and ARCHIVE_SNAPSHOT_GUI_DAILY_STATE.json.

Edge cases
----------
Before 3.0.0 the settings were read from and written to whatever the current folder was when the
  program started, so double-clicking from different places scattered several copies and could drop
  one inside an archived folder. If no settings file exists in the state folder, the one in the
  current folder is read (not moved or deleted) the first time, and the next save writes to the state
  folder. That fallback is skipped when ARCHIVE_SNAPSHOT_STATE_DIR is set. A settings file that
  is missing, not JSON, or the wrong shape gives defaults; one bad field falls back to its default
  without discarding the others, and a daily time outside 0-23 / 0-59 or a size limit that is not
  above zero is replaced by the default. Daily-mode state is kept per archived folder, so choosing
  another folder no longer inherits "already ran today".

Known limitations
-----------------
On Windows the roaming profile may be synchronised between computers by a domain; the settings hold
  folder paths for this computer. Set ARCHIVE_SNAPSHOT_STATE_DIR to keep them elsewhere. Two windows
  open at once overwrite each other's settings (the last save wins).

Examples
--------
    from ui.app_settings import load_app_settings, save_app_settings

    settings = load_app_settings()
    settings.archive_name = "Lab notebooks"
    save_app_settings(settings)
"""

from __future__ import annotations

import datetime
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

from engine.app_info import (
    APP_SETTINGS_FILENAME,
    GUI_DAILY_STATE_FILENAME,
    STATE_APP_DIRNAME,
    STATE_ENV_VAR,
    STATE_VENDOR_DIRNAME,
)
from engine.files import write_json_atomic
from engine.schedule import parse_run_time
from engine.settings import AppSettings


def per_user_state_dir(
    os_name: str = os.name,
    platform: str = sys.platform,
    environ=os.environ,
    home: Path | None = None,
) -> Path:
    """
    The per-user folder for this operating system, vendor folder first.
    """
    home = home or Path.home()
    if os_name == "nt":
        root = Path(environ.get("APPDATA") or home / "AppData" / "Roaming")
    elif platform == "darwin":
        root = home / "Library" / "Application Support"
    else:
        root = Path(environ.get("XDG_CONFIG_HOME") or home / ".config")
    return root / STATE_VENDOR_DIRNAME / STATE_APP_DIRNAME


def state_dir() -> Path:
    """
    ARCHIVE_SNAPSHOT_STATE_DIR when set, otherwise the per-user folder.
    """
    override = os.environ.get(STATE_ENV_VAR)
    if override:
        return Path(override).expanduser().resolve()
    return per_user_state_dir()


def app_settings_path() -> Path:
    """
    Return the current GUI settings file path.
    """
    return state_dir() / APP_SETTINGS_FILENAME


def legacy_app_settings_path() -> Path:
    """
    Where versions before 3.0.0 kept the GUI settings: the current folder.
    """
    return Path.cwd() / APP_SETTINGS_FILENAME


def daily_state_path() -> Path:
    """
    Return the window's daily-mode state file path.
    """
    return state_dir() / GUI_DAILY_STATE_FILENAME


def _read_json_object(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _text(data: dict[str, Any], key: str, default: str = "") -> str:
    value = data.get(key, default)
    return value if isinstance(value, str) else default


def _flag(data: dict[str, Any], key: str, default: bool) -> bool:
    value = data.get(key, default)
    return value if isinstance(value, bool) else default


def _megabytes(data: dict[str, Any], key: str, default: float) -> float:
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    if not math.isfinite(value) or value <= 0:
        return default
    return float(value)


def settings_from_data(data: dict[str, Any]) -> AppSettings:
    """
    Build AppSettings from decoded JSON, replacing each unusable field with its default.
    """
    defaults = AppSettings()
    try:
        hour, minute = parse_run_time(
            data.get("daily_run_hour", defaults.daily_run_hour),
            data.get("daily_run_minute", defaults.daily_run_minute),
        )
    except ValueError:
        hour, minute = defaults.daily_run_hour, defaults.daily_run_minute
    return AppSettings(
        selected_archive_folder=_text(data, "selected_archive_folder"),
        archive_name=_text(data, "archive_name"),
        archive_description=_text(data, "archive_description"),
        daily_mode_enabled=_flag(data, "daily_mode_enabled", defaults.daily_mode_enabled),
        daily_run_hour=hour,
        daily_run_minute=minute,
        include_zip_snapshot=_flag(data, "include_zip_snapshot", defaults.include_zip_snapshot),
        include_hashes=_flag(data, "include_hashes", defaults.include_hashes),
        include_folder_tree=_flag(data, "include_folder_tree", defaults.include_folder_tree),
        include_diff_report=_flag(data, "include_diff_report", defaults.include_diff_report),
        include_project_context_bundle=_flag(
            data, "include_project_context_bundle", defaults.include_project_context_bundle
        ),
        max_file_mb=_megabytes(data, "max_file_mb", defaults.max_file_mb),
        max_total_mb=_megabytes(data, "max_total_mb", defaults.max_total_mb),
    )


def load_app_settings() -> AppSettings:
    """
    Load the current ArchiveSnapshot GUI settings file.

    Default settings are returned when no file exists or it cannot be decoded. The pre-3.0.0
    file in the current folder is read when the state folder has none.
    """
    path = app_settings_path()
    data = _read_json_object(path) if path.exists() else None
    if data is None and not path.exists() and not os.environ.get(STATE_ENV_VAR):
        legacy = legacy_app_settings_path()
        if legacy.exists():
            data = _read_json_object(legacy)
    if data is None:
        return AppSettings()
    return settings_from_data(data)


def save_app_settings(settings: AppSettings) -> None:
    """
    Save GUI settings to the state folder.
    """
    write_json_atomic(app_settings_path(), settings.to_jsonable())


# ---- Daily mode (window open) -------------------------------------------------------------

def load_daily_state() -> dict[str, Any]:
    """
    Load the window's daily-mode state: last success date and last failure time per folder.
    """
    data = _read_json_object(daily_state_path()) or {}
    for key in ("last_run_by_folder", "last_failure_by_folder"):
        if not isinstance(data.get(key), dict):
            data[key] = {}
    return data


def save_daily_state(state: dict[str, Any]) -> None:
    """
    Save the window's daily-mode state.
    """
    write_json_atomic(daily_state_path(), state)


def daily_state_view(
    state: dict[str, Any],
    folder: str,
) -> tuple[str | None, datetime.datetime | None]:
    """
    Return (date of the last successful daily snapshot, time of the last failure) for a folder.
    """
    last_run = state.get("last_run_by_folder", {}).get(folder)
    failure_text = state.get("last_failure_by_folder", {}).get(folder)
    failure: datetime.datetime | None = None
    if isinstance(failure_text, str):
        try:
            failure = datetime.datetime.fromisoformat(failure_text)
        except ValueError:
            failure = None
    return (last_run if isinstance(last_run, str) else None), failure


def record_daily_success(state: dict[str, Any], folder: str, date_key: str) -> None:
    """
    Note that today's daily snapshot for a folder succeeded and clear its failure mark.
    """
    state.setdefault("last_run_by_folder", {})[folder] = date_key
    state.setdefault("last_failure_by_folder", {}).pop(folder, None)


def record_daily_failure(state: dict[str, Any], folder: str, when: datetime.datetime) -> None:
    """
    Note when a daily snapshot for a folder failed, so it is not retried every minute.
    """
    state.setdefault("last_failure_by_folder", {})[folder] = when.isoformat()
