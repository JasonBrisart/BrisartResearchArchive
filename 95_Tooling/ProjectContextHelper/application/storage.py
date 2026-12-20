"""
File: application/storage.py

Purpose
-------
Own everything Project Context Helper remembers between runs: the window preferences
  (app_settings.json: open the folder after a build, which optional sections are
  hidden, and whether Expert Mode is on), last-used export settings (last_export_settings.json), named
  custom profiles (custom_profiles.json), and export history (build_history.json), including
  recording each finished export. All four files share one folder, one atomic writer, and one
  lock; atomic_write and state_lock are public so application/schedule.py writes the automatic
  export plan the same way, and the activity log (application/activity.py) lives in the same folder.

Communication / relationships
-----------------------------
Imports application/identity.py (state file names, .pch- prefix) and export/settings.py (ScanSettings,
  VALID_PROFILES for reserved names, upgrade_saved_lists and its version marker). BuildResult from export/pipeline.py is imported for type
  annotations only, so loading storage never loads the scanner, renderer, or pipeline. Imported by cli.py
  (profiles, last settings, upgrades), application/activity.py (record_export, save_last_settings,
  application_dir), application/schedule.py (application_dir, state_lock, atomic_write),
  gui/state.py (preferences, last settings), gui/extras_tab.py (profiles), and gui/exports_tab.py
  (history, remove_history_entry, clear_history).

Settings / parameters
---------------------
Files live in application_dir(): the PCH_STATE_DIR environment variable when set, otherwise
  the per-user folder, shared with other Brisart Research Archive tools: %APPDATA%\\Brisart Research Archive\\Project
  Context Helper on Windows, ~/Library/Application Support/... on macOS, and
  $XDG_CONFIG_HOME (or ~/.config)/... elsewhere. Every function also accepts an explicit
  app_dir. v4.2.0 and earlier kept the files beside run.py (legacy_state_dir());
  migrate_legacy_state() moves them once, at startup, from cli.main. upgrade_saved_lists_once()
  runs right after it and adds the Brisart Custom Code file types and generated folders to
  settings saved by v4.3.0 or earlier, and from v4.8.0 the credential file names and key-store
  suffixes to settings saved at lists version 3 or earlier. History keeps the newest MAX_HISTORY_ENTRIES (50). state_lock waits up to
  LOCK_TIMEOUT_SECONDS (5) and clears a lock older than STALE_LOCK_SECONDS (30).

Edge cases
----------
Migration never overwrites: if a file already exists in the new folder, the older copy
  beside run.py is left alone (delete it by hand). It never runs when PCH_STATE_DIR is set.
  Convenience paths never raise: unreadable or malformed preferences and last-used settings
  load as defaults/None, and failed saves of them are ignored, as is a failed record_export.
  Preferences accept only real JSON booleans, so the string "false" does not count as on;
  keys written by older versions (check_updates_startup, auto_install_updates) are ignored
  and dropped on the next save, and a file or profile window half written before Expert Mode
  existed loads with it off. Profile and history writes raise (ValueError, OSError, or
  TimeoutError when the folder is busy), and a corrupted custom_profiles.json is reported and
  left untouched. Profile names are trimmed and case-sensitive; standard and archive are
  reserved in any case. History items with the wrong shape are skipped: since v4.8.0 every field
  must have its own type (_history_entry_from_json; a count that is text or true, or a folder that
  is a list, used to load and fail later in the Exports tab), and keys a newer release adds are
  ignored instead of discarding the entry. remove_history_entry removes one entry and never
  touches its folder, and an entry of
  custom_profiles.json that is not a JSON object is not listed (it could never be loaded).

Known limitations
-----------------
Last-used settings and each custom profile carry lists_version, the version of the built-in
  lists they were saved with. Entries from v4.3.0 or earlier have none and are upgraded once,
  which only adds names: a Brisart Custom Code name removed by hand from such an entry before
  the upgrade is added back, and one removed after it stays removed. A corrupted
  custom_profiles.json is skipped, not repaired.
  On Windows, %APPDATA% is the roaming profile, which a domain can sync between computers;
  build_history.json holds this computer's paths. Set PCH_STATE_DIR to keep state elsewhere
  (for example beside the program on a USB drive); nothing else is portable-aware.
  Each file is replaced atomically, but there is no transaction across files. Locking is
  advisory between copies of this program and is untested on network filesystems. A hard
  kill can leave a .pch-*.tmp or lock file behind (the scanner skips both). Clearing history
  never deletes export folders.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from tempfile import TemporaryDirectory
    from export.settings import settings_for_profile
    from application import storage

    with TemporaryDirectory() as directory:
        app_dir = Path(directory)
        storage.save_profile("Review", settings_for_profile("archive"), app_dir)
        assert storage.list_profiles(app_dir) == ["Review"]
        assert storage.load_profile(" Review ", app_dir).profile == "archive"
        assert storage.delete_profile("Review", app_dir) is True
"""

from __future__ import annotations
from contextlib import contextmanager
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import TYPE_CHECKING, Iterator
import json
import os
import shutil
import sys
import tempfile
import threading
import time

from application.identity import (
    APP_SETTINGS_FILENAME,
    BUILD_HISTORY_FILENAME,
    CUSTOM_PROFILES_FILENAME,
    INTERNAL_NAME_PREFIX,
    LAST_SETTINGS_FILENAME,
    STATE_APP_DIRNAME,
    STATE_FILENAMES,
    STATE_VENDOR_DIRNAME,
)
from export.settings import SAVED_LISTS_KEY, SAVED_LISTS_VERSION, VALID_PROFILES, ScanSettings, upgrade_saved_lists

if TYPE_CHECKING:
    from export.pipeline import BuildResult


# ---- Shared folder, lock, and atomic write
STATE_ENV_VAR = "PCH_STATE_DIR"
LOCK_FILENAME = f"{INTERNAL_NAME_PREFIX}state.lock"
LOCK_TIMEOUT_SECONDS = 5.0
STALE_LOCK_SECONDS = 30.0
MAX_HISTORY_ENTRIES = 50
_THREAD_LOCK = threading.RLock()


def per_user_state_dir(
    os_name: str = os.name, platform: str = sys.platform, environ=os.environ, home: Path | None = None,
) -> Path:
    """
    The per-user state folder for this operating system, shared vendor folder first:
    %APPDATA% on Windows (falling back to ~/AppData/Roaming), ~/Library/Application Support
    on macOS, and $XDG_CONFIG_HOME (falling back to ~/.config) elsewhere.
    """
    home = home or Path.home()
    if os_name == "nt":
        root = Path(environ.get("APPDATA") or home / "AppData" / "Roaming")
    elif platform == "darwin":
        root = home / "Library" / "Application Support"
    else:
        root = Path(environ.get("XDG_CONFIG_HOME") or home / ".config")
    return root / STATE_VENDOR_DIRNAME / STATE_APP_DIRNAME


def application_dir() -> Path:
    """
    PCH_STATE_DIR wins (tests use it so real state is never touched); otherwise the
    per-user folder from per_user_state_dir(), for source runs and frozen executables alike.
    """
    override = os.environ.get(STATE_ENV_VAR)
    if override:
        return Path(override).expanduser().resolve()
    return per_user_state_dir()


def legacy_state_dir() -> Path:
    """Where v4.2.0 and earlier kept the state files: beside run.py, or beside the frozen executable."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def _atomic_copy(source: Path, destination: Path) -> None:
    """Copy bytes through a .pch-*.tmp sibling, fsync, then os.replace, like atomic_write."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f"{INTERNAL_NAME_PREFIX}{destination.name}.", suffix=".tmp", dir=destination.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as handle, open(source, "rb") as reader:
            shutil.copyfileobj(reader, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, destination)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def migrate_legacy_state(legacy_dir: Path | None = None) -> list[str]:
    """
    Move state files from beside run.py into the per-user folder, once. Returns the names
    moved. Nothing happens when PCH_STATE_DIR is set (the user chose a folder, and tests
    must never touch real state) or when the two folders are the same. A file is copied and
    size-checked before the original is removed, an existing file in the new folder is
    never overwritten, and a failed delete (a read-only install folder) leaves the original,
    which the next run skips. Raises OSError if a copy fails; the original is kept.
    """
    if os.environ.get(STATE_ENV_VAR):
        return []
    source_dir = legacy_dir or legacy_state_dir()
    target_dir = application_dir()
    if source_dir.resolve() == target_dir.resolve() or not any((source_dir / name).is_file() for name in STATE_FILENAMES):
        return []
    moved: list[str] = []
    with state_lock(target_dir):
        # Re-check under the lock: another window may have finished the move first.
        for name in STATE_FILENAMES:
            source, destination = source_dir / name, target_dir / name
            if not source.is_file() or destination.exists():
                continue
            _atomic_copy(source, destination)
            if destination.stat().st_size != source.stat().st_size:
                destination.unlink(missing_ok=True)
                raise OSError(f"Copy of {name} to {target_dir} was incomplete; the original was kept.")
            moved.append(name)
            try:
                source.unlink()
            except OSError:
                pass
    return moved


def upgrade_saved_lists_once(app_dir: Path | None = None) -> list[str]:
    """
    Add the built-in lists' newer entries (today: the Brisart Custom Code file types and
    generated folders) to settings saved by an earlier release, once, and return what was
    upgraded ("last-used settings" and/or "N custom profile(s)"). Each saved entry carries the
    version of the lists it was saved with, so an entry is upgraded exactly once and a name
    the person removes afterwards stays removed (see export.settings.upgrade_saved_lists).
    Nothing is removed from any list, and nothing else in an entry changes. A file that is
    missing, or cannot be read as JSON (a corrupted custom_profiles.json is never rewritten),
    is skipped and tried again at the next start. Raises OSError or TimeoutError if the
    settings folder cannot be written; the files are then unchanged.
    """
    target_dir = app_dir or application_dir()
    last_path, profiles_file = last_settings_path(target_dir), profiles_path(target_dir)
    if not last_path.is_file() and not profiles_file.is_file():
        return []
    upgraded: list[str] = []
    with state_lock(target_dir):
        if last_path.is_file():
            try:
                raw = json.loads(last_path.read_text(encoding="utf-8"))
            except Exception:
                raw = None
            if upgrade_saved_lists(raw):
                atomic_write(last_path, json.dumps(raw, indent=2))
                upgraded.append("last-used settings")
        if profiles_file.is_file():
            try:
                profiles = _load_all_profiles(target_dir, strict=True)
            except ValueError:
                profiles = {}
            changed = [name for name, entry in profiles.items() if upgrade_saved_lists(entry)]
            if changed:
                _save_all_profiles(profiles, target_dir)
                upgraded.append(f"{len(changed)} custom profile{'s' if len(changed) != 1 else ''}")
    return upgraded


@contextmanager
def state_lock(app_dir: Path | None = None) -> Iterator[None]:
    """
    Serialize read-modify-write updates of profiles and history across threads
    (RLock) and processes (an O_EXCL lock file), so two simultaneous saves cannot
    silently drop one another's change. A lock file older than
    STALE_LOCK_SECONDS is treated as left behind by a killed process.
    """
    directory = app_dir or application_dir()
    with _THREAD_LOCK:
        directory.mkdir(parents=True, exist_ok=True)
        lock_path = directory / LOCK_FILENAME
        deadline = time.monotonic() + LOCK_TIMEOUT_SECONDS
        while True:
            try:
                fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                break
            except FileExistsError:
                try:
                    if time.time() - lock_path.stat().st_mtime > STALE_LOCK_SECONDS:
                        lock_path.unlink(missing_ok=True)
                        continue
                except OSError:
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError(
                        f"Settings folder is busy ({lock_path} is held by another Project "
                        "Context Helper process). Try again in a moment."
                    )
                time.sleep(0.02)
        try:
            os.write(fd, str(os.getpid()).encode("ascii"))
            yield
        finally:
            os.close(fd)
            try:
                lock_path.unlink()
            except OSError:
                pass


def atomic_write(path: Path, text: str) -> None:
    """
    Write through a unique .pch-*.tmp sibling, fsync, then os.replace, so a reader
    never sees a half-written file and a failed write leaves no temp file behind.
    The .pch- prefix keeps any leftover out of exports.
    """
    directory = path.parent
    directory.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f"{INTERNAL_NAME_PREFIX}{path.name}.", suffix=".tmp", dir=directory)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    except Exception:
        try:
            if temp_path.exists():
                temp_path.unlink()
        except Exception:
            pass
        raise


# ---- App Preferences (app_settings.json)
@dataclass(slots=True)
class AppPreferences:
    open_after_build: bool = False
    hidden_sections: tuple[str, ...] = ()
    expert_mode: bool = False


def app_settings_path(app_dir: Path | None = None) -> Path:
    return (app_dir or application_dir()) / APP_SETTINGS_FILENAME


def _preferences_from_json(raw: object) -> AppPreferences:
    """Parse preferences from JSON; anything of the wrong type falls back to its default."""
    defaults = AppPreferences()
    if not isinstance(raw, dict):
        return defaults
    # Only real JSON booleans count; bool("false") would be True.
    open_after = raw.get("open_after_build", defaults.open_after_build)
    expert = raw.get("expert_mode", defaults.expert_mode)
    hidden = raw.get("hidden_sections", [])
    return AppPreferences(
        open_after_build=open_after if isinstance(open_after, bool) else defaults.open_after_build,
        hidden_sections=tuple(item for item in hidden if isinstance(item, str)) if isinstance(hidden, list) else (),
        expert_mode=expert if isinstance(expert, bool) else defaults.expert_mode,
    )


def _preferences_to_json(preferences: AppPreferences) -> dict:
    data = asdict(preferences)
    data["hidden_sections"] = sorted(set(preferences.hidden_sections))
    return data


def load_preferences(app_dir: Path | None = None) -> AppPreferences:
    path = app_settings_path(app_dir)
    if not path.exists():
        return AppPreferences()
    try:
        return _preferences_from_json(json.loads(path.read_text(encoding="utf-8")))
    except Exception:
        return AppPreferences()


def save_preferences(preferences: AppPreferences, app_dir: Path | None = None) -> None:
    path = app_settings_path(app_dir)
    try:
        atomic_write(path, json.dumps(_preferences_to_json(preferences), indent=2))
    except Exception:
        pass


# ---- Last Used Settings (last_export_settings.json)
def last_settings_path(app_dir: Path | None = None) -> Path:
    return (app_dir or application_dir()) / LAST_SETTINGS_FILENAME


def save_last_settings(settings: ScanSettings, app_dir: Path | None = None) -> None:
    try:
        path = last_settings_path(app_dir)
        atomic_write(path, json.dumps({**settings.to_jsonable(), SAVED_LISTS_KEY: SAVED_LISTS_VERSION}, indent=2))
    except Exception:
        pass


def load_last_settings(app_dir: Path | None = None) -> ScanSettings | None:
    path = last_settings_path(app_dir)
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    try:
        return ScanSettings.from_jsonable(raw)
    except Exception:
        return None


# ---- Custom Profiles (custom_profiles.json)
def profiles_path(app_dir: Path | None = None) -> Path:
    return (app_dir or application_dir()) / CUSTOM_PROFILES_FILENAME


def is_reserved_name(name: str) -> bool:
    return name.strip().lower() in VALID_PROFILES


def _load_all_profiles(app_dir: Path | None = None, strict: bool = False) -> dict[str, dict]:
    """
    Readers get {} for a missing or unreadable file. Writers pass strict=True and
    get ValueError instead, so an unreadable file is never overwritten with only
    the newly saved profile.
    """
    path = profiles_path(app_dir)
    if not path.exists():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        if strict:
            raise ValueError(f"{path.name} could not be read ({exc}); it was not modified. Repair or move it, then try again.") from exc
        return {}
    profiles = raw.get("profiles") if isinstance(raw, dict) else None
    if not isinstance(profiles, dict):
        if strict:
            raise ValueError(f"{path.name} does not contain a profiles object; it was not modified. Repair or move it, then try again.")
        return {}
    return profiles


def _save_all_profiles(profiles: dict[str, dict], app_dir: Path | None = None) -> None:
    path = profiles_path(app_dir)
    atomic_write(path, json.dumps({"profiles": profiles}, indent=2))


def list_profiles(app_dir: Path | None = None) -> list[str]:
    """The saved profile names, sorted. An entry that is not a JSON object cannot be loaded, so it is not listed."""
    return sorted(name for name, entry in _load_all_profiles(app_dir).items() if isinstance(entry, dict))




@dataclass(frozen=True, slots=True)
class ProfileWindow:
    """
    The window half of a custom profile: the preferences the window remembers (open the
    folder after a build, which View sections are hidden, Expert Mode) and, when the person
    saving chose to include it, the project folder ("" means none was stored).
    """

    preferences: AppPreferences
    project_folder: str = ""


WINDOW_KEY = "window"


def save_profile(
    name: str, settings: ScanSettings, app_dir: Path | None = None, window: ProfileWindow | None = None,
) -> None:
    """
    Store settings under name. The entry is the ScanSettings JSON plus, when window is given,
    a "window" block, so readers that only know settings (the command line, older releases)
    ignore it. With window=None an existing entry's window block is kept, so saving from the
    command line never strips what the window stored.
    """
    name = name.strip()
    if not name:
        raise ValueError("Profile name cannot be empty.")
    if is_reserved_name(name):
        raise ValueError(f"'{name}' is a built-in profile name and cannot be used for a custom profile.")
    with state_lock(app_dir):
        profiles = _load_all_profiles(app_dir, strict=True)
        entry = {**settings.to_jsonable(), SAVED_LISTS_KEY: SAVED_LISTS_VERSION}
        if window is not None:
            entry[WINDOW_KEY] = {**_preferences_to_json(window.preferences), "project_folder": window.project_folder}
        elif isinstance(profiles.get(name), dict) and isinstance(profiles[name].get(WINDOW_KEY), dict):
            entry[WINDOW_KEY] = profiles[name][WINDOW_KEY]
        profiles[name] = entry
        _save_all_profiles(profiles, app_dir)


def load_profile(name: str, app_dir: Path | None = None) -> ScanSettings | None:
    raw = _load_all_profiles(app_dir).get(name.strip())
    if raw is None:
        return None
    try:
        return ScanSettings.from_jsonable(raw)
    except Exception:
        return None


def load_profile_window(name: str, app_dir: Path | None = None) -> ProfileWindow | None:
    """The window half of a profile, or None when it was saved without one (command line, v4.2.0)."""
    raw = _load_all_profiles(app_dir).get(name.strip())
    block = raw.get(WINDOW_KEY) if isinstance(raw, dict) else None
    if not isinstance(block, dict):
        return None
    folder = block.get("project_folder", "")
    return ProfileWindow(_preferences_from_json(block), folder if isinstance(folder, str) else "")


def delete_profile(name: str, app_dir: Path | None = None) -> bool:
    name = name.strip()
    with state_lock(app_dir):
        profiles = _load_all_profiles(app_dir, strict=True)
        if name not in profiles:
            return False
        del profiles[name]
        _save_all_profiles(profiles, app_dir)
    return True


# ---- Build History (build_history.json)
@dataclass(frozen=True, slots=True)
class HistoryEntry:
    created: str
    root: str
    profile: str
    export_dir: str
    included_count: int
    skipped_count: int
    total_included_bytes: int
    git_branch: str = ""
    git_commit_short: str = ""


def history_path(app_dir: Path | None = None) -> Path:
    return (app_dir or application_dir()) / BUILD_HISTORY_FILENAME


def load_history(app_dir: Path | None = None) -> list[HistoryEntry]:
    path = history_path(app_dir)
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not isinstance(raw, list):
        return []
    entries: list[HistoryEntry] = []
    for item in raw:
        entry = _history_entry_from_json(item)
        if entry is not None:
            entries.append(entry)
    return entries


_HISTORY_TYPES = {"created": str, "root": str, "profile": str, "export_dir": str, "included_count": int,
                  "skipped_count": int, "total_included_bytes": int, "git_branch": str, "git_commit_short": str}


def _history_entry_from_json(item: object) -> HistoryEntry | None:
    """
    One history item, or None when it cannot be one. Every field must have its own type (a count that is a
    string or true, a folder that is a list, would otherwise reach the Exports tab and fail there), the
    required fields must be present, and keys a newer release added are ignored, so its entries still load.
    """
    if not isinstance(item, dict):
        return None
    kept = {}
    for spec in fields(HistoryEntry):
        if spec.name not in item:
            continue
        value, wanted = item[spec.name], _HISTORY_TYPES[spec.name]
        if not isinstance(value, wanted) or (wanted is int and isinstance(value, bool)):
            return None
        kept[spec.name] = value
    try:
        return HistoryEntry(**kept)
    except TypeError:
        return None


def save_history(entries: list[HistoryEntry], app_dir: Path | None = None) -> None:
    path = history_path(app_dir)
    atomic_write(path, json.dumps([asdict(e) for e in entries], indent=2))


def append_history_entry(entry: HistoryEntry, app_dir: Path | None = None) -> list[HistoryEntry]:
    with state_lock(app_dir):
        entries = load_history(app_dir)
        entries.insert(0, entry)
        entries = entries[:MAX_HISTORY_ENTRIES]
        save_history(entries, app_dir)
    return entries


def recent_entries(limit: int = 10, app_dir: Path | None = None) -> list[HistoryEntry]:
    return load_history(app_dir)[:limit]


def remove_history_entry(entry: HistoryEntry, app_dir: Path | None = None) -> bool:
    """Remove the first entry equal to entry from the list. Returns whether one was removed. Never touches export folders."""
    with state_lock(app_dir):
        entries = load_history(app_dir)
        if entry not in entries:
            return False
        entries.remove(entry)
        save_history(entries, app_dir)
    return True


def clear_history(app_dir: Path | None = None) -> None:
    with state_lock(app_dir):
        save_history([], app_dir)


def record_export(result: BuildResult, settings: ScanSettings, app_dir: Path | None = None) -> None:
    # History is a convenience list; a full disk or busy lock must never fail a finished export.
    try:
        append_history_entry(HistoryEntry(
            created=result.created, root=str(result.root), profile=settings.profile,
            export_dir=str(result.export_dir), included_count=result.included_count,
            skipped_count=result.skipped_count, total_included_bytes=result.total_included_bytes,
            git_branch=result.git_branch or "", git_commit_short=result.git_commit_short or "",
        ), app_dir)
    except Exception:
        pass
