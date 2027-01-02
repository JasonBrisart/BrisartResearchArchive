"""
File: biometrics/engine/profile_storage.py

Purpose
-------
Where automatic profiles live and what the user has allowed: the on/off
switch, whether to ask before each new profile, whether matches strengthen
existing profiles, the storage folder, the linked folders that are sorted
into profiles, and the profiles whose storing is turned off. Also keeps the
list of linked-folder files already taken in, so a sync only reads new
files, and runs a sync: plan the new files, then save the plan.

Turning automatic profiles off, or storing off for one profile, only stops
new data being written. Nothing is deleted by either switch; deleting is a
separate, explicit action.

Public interface:
- DEFAULTS; load() -> dict; save(values) -> dict; update(**changes) -> dict;
  path() -> Path of the settings file.
- calibration(values) -> the camera's height, tilt and field of view when all three are set, else None; CALIBRATION
  -- the range each may take.
- location(values) -> Path of the storage folder (the default when unset).
- open_store(values) -> IdentityStore of automatic profiles
  (<location>/profiles).
- linked_files(values) -> supported files in the linked folders, sorted.
- new_files(values) -> linked files whose contents were not taken in yet.
- plan_sync(values, records, master_key, existing_ids, progress=None) ->
  (paths, plan) for the new linked files.
- apply_sync(values, plan_result, store, master_key, records) -> report
  lines; remembers the files that were filed.
- set_paused(identity_id, paused) -> dict; is_paused(values, identity_id).
- forget_files(values) -- forget which files were taken in, so the next
  sync reads every linked file again (used by "Delete All Automatic").

Communication / relationships
-----------------------------
Depends on: biometrics.engine.auto_profiles (plan, apply, modality_for),
biometrics.identity.identity_store, biometrics.config.settings (DATA_DIR),
common/atomic_io.py.
Standard library: hashlib, json, os, pathlib.
Imported by: gui/tabs/tab_biometrics.py,
biometrics/app.py (auto-profiles).
Covered by tests: biometrics/tests/test_profile_storage.py.

Settings / parameters
---------------------
- File: ~/.brisart/identity_tools/auto_profiles.json, or the path in
  BRISART_AUTO_PROFILES_SETTINGS.
- DEFAULTS: enabled False, agreed False (the storage notice was accepted),
  ask_each False, strengthen False, by_folder False, sync_on_unlock False
  -- kept for the command line (biometrics auto-profiles); the desktop no
  longer has these switches,
  keep_pictures False (seal a copy of each photo onto the profile it is filed
  under; off until a lab turns it on, like every other switch here; also read
  by ``enroll`` and the desktop's Enroll; see
  biometrics/engine/photo_library.py),
  read_traits False (Live View reads each face's look -- eye and hair colour,
  glasses, height and the rest of biometrics/engine/appearance.py -- and keeps
  it on the profile's history; off until turned on),
  camera_height_cm / camera_pitch_deg / camera_vfov_deg None (the camera's
  height above the floor, tilt below horizontal and vertical field of view:
  all three, or height is not measured; calibration(values) gives them),
  location "" (DATA_DIR/auto_profiles), folders [], paused [].
- MAX_FOLDERS = 50; MAX_SYNC_FILES = 2000 files per sync.
- Ledger: <location>/ingested.json, SHA-256 digests of file contents only.

Edge cases
----------
- Unknown keys, wrong types, unprintable or over-long text and
  non-existent ids are dropped on load and save.
- A file whose contents were taken in before is skipped even if it was
  renamed or moved; an edited file counts as new. Deleting one profile does
  not forget its files, so a sync does not bring the person straight back.
- combined_records() keeps the enrolled copy when an id is in both stores.
- Files that were unsure, unmatched, unreadable or in conflict are not
  remembered, so the next sync looks at them again.
- A settings or ledger file that cannot be written is ignored for the
  settings and reported for the ledger (the profiles are already saved).

Known limitations
-----------------
- Changing the storage folder does not move profiles; the old folder is
  left as it is and can be pointed at again.
- A sync compares every new file with every other new file of its
  modality, so very large folders take a long time in pure Python.

Examples
--------
::

    values = profile_storage.load()
    store = profile_storage.open_store(values)
    paths, result = profile_storage.plan_sync(values, records, key, ids)
    print(profile_storage.apply_sync(values, result, store, key, records))
"""

import hashlib
import json
import math
import os
from pathlib import Path

from biometrics.engine import auto_profiles
from biometrics.identity.identity_store import IdentityStore
from common.atomic_io import atomic_write_json

MAX_FOLDERS = 50
MAX_SYNC_FILES = 2000
MAX_TEXT = 1000
FLAGS = ("enabled", "agreed", "ask_each", "strengthen", "by_folder", "sync_on_unlock", "keep_pictures", "read_traits")
DEFAULTS = {"enabled": False, "agreed": False, "ask_each": False, "strengthen": False, "by_folder": False,
            "sync_on_unlock": False, "keep_pictures": False, "read_traits": False, "camera_height_cm": None,
            "camera_pitch_deg": None, "camera_vfov_deg": None, "location": "", "folders": [], "paused": []}
# The camera's own geometry, for measuring a standing person's height (appearance.estimate_height): set all
# three or none. (low, high) is the range each may take.
CALIBRATION = {"camera_height_cm": (30.0, 400.0), "camera_pitch_deg": (-30.0, 60.0), "camera_vfov_deg": (15.0, 120.0)}


def path() -> Path:
    override = os.environ.get("BRISART_AUTO_PROFILES_SETTINGS")
    return Path(override) if override else Path.home() / ".brisart" / "identity_tools" / "auto_profiles.json"


def _text(value) -> str:
    return value if isinstance(value, str) and len(value) <= MAX_TEXT and value.isprintable() else ""


def _clean(raw) -> dict:
    values = {key: (list(v) if isinstance(v, list) else v) for key, v in DEFAULTS.items()}
    if not isinstance(raw, dict):
        return values
    for key in FLAGS:
        if isinstance(raw.get(key), bool):
            values[key] = raw[key]
    values["location"] = _text(raw.get("location", ""))
    given = {key: raw.get(key) for key in CALIBRATION}
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and CALIBRATION[k][0] <= v <= CALIBRATION[k][1]
           for k, v in given.items()):
        values.update({k: float(v) for k, v in given.items()})         # all three or none: a partial set is dropped
    for key, limit in (("folders", MAX_FOLDERS), ("paused", 10000)):
        items = raw.get(key)
        if isinstance(items, list):
            for item in items:
                item = _text(item)
                if item and item not in values[key] and len(values[key]) < limit:
                    values[key].append(item)
    return values


def calibration(values: dict):
    """{"camera_height_cm", "camera_pitch_deg", "camera_vfov_deg"} when all three are set, else None."""
    found = {key: values.get(key) for key in CALIBRATION}
    return found if all(v is not None for v in found.values()) else None


def load() -> dict:
    try:
        return _clean(json.loads(path().read_text(encoding="utf-8")))
    except (OSError, ValueError, UnicodeDecodeError):
        return _clean(None)


def save(values: dict) -> dict:
    clean = _clean(values)
    try:
        atomic_write_json(path(), clean, file_mode=0o600)
    except Exception:                                      # noqa: BLE001 - a lost setting is not fatal
        pass
    return clean


def update(**changes) -> dict:
    values = load()
    values.update(changes)
    return save(values)


def location(values: dict) -> Path:
    if values.get("location"):
        return Path(values["location"])
    from biometrics.config import settings
    return settings.DATA_DIR / "auto_profiles"


def open_store(values: dict) -> IdentityStore:
    return IdentityStore(location(values) / "profiles")


def combined_records(main_store, auto_store) -> list:
    """The enrolled identities followed by the automatic profiles, one
    record per id: a copy of an enrolled identity left in the automatic
    store by 1.31.0/1.32.0 folder syncs is ignored, not compared twice."""
    records, seen = [], set()
    for record in main_store.list_records() + auto_store.list_records():
        if record["identity_id"] not in seen:
            seen.add(record["identity_id"])
            records.append(record)
    return records


def is_paused(values: dict, identity_id: str) -> bool:
    return identity_id in values.get("paused", [])


def set_paused(identity_id: str, paused: bool) -> dict:
    values = load()
    ids = [i for i in values["paused"] if i != identity_id]
    if paused:
        ids.append(identity_id)
    values["paused"] = ids
    return save(values)


def _ledger_path(values) -> Path:
    return location(values) / "ingested.json"


def _ledger(values) -> set:
    try:
        data = json.loads(_ledger_path(values).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return set()
    digests = data.get("sha256", []) if isinstance(data, dict) else []
    return {d for d in digests if isinstance(d, str) and len(d) == 64}


def _digest(file_path) -> str:
    digest = hashlib.sha256()
    with open(file_path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def linked_files(values: dict) -> list:
    found = set()
    for folder in values.get("folders", []):
        root = Path(folder)
        if not root.is_dir():
            continue
        for item in root.rglob("*"):
            if item.is_file() and not item.is_symlink() and item.suffix.lower() in auto_profiles.SUFFIX_MODALITY:
                found.add(str(item))
    return sorted(found)


def new_files(values: dict) -> list:
    seen = _ledger(values)
    fresh = []
    for file_path in linked_files(values):
        try:
            if _digest(file_path) not in seen:
                fresh.append(file_path)
        except OSError:
            continue
        if len(fresh) >= MAX_SYNC_FILES:
            break
    return fresh


def plan_sync(values, records, master_key, existing_ids, progress=None) -> tuple:
    paths = new_files(values)
    result = auto_profiles.plan(paths, auto_profiles.known_profiles(records, master_key), create=True,
                                group_by_folder=values.get("by_folder", False), existing_ids=existing_ids,
                                progress=progress)
    return paths, result


def apply_sync(values, plan_result, store, master_key, records, main_store=None) -> list:
    lines = auto_profiles.apply(plan_result, store, master_key, records,
                                strengthen=values.get("strengthen", False), paused=values.get("paused", []),
                                main_store=main_store, keep_pictures=values.get("keep_pictures", False))
    filed = [p for person in plan_result["people"] for paths in person["files"].values() for p in paths]
    remembered = _ledger(values)
    for file_path in filed:
        try:
            remembered.add(_digest(file_path))
        except OSError:
            continue
    try:
        location(values).mkdir(parents=True, exist_ok=True)
        atomic_write_json(_ledger_path(values), {"sha256": sorted(remembered)}, file_mode=0o600)
    except Exception as exc:                               # noqa: BLE001 - profiles are saved; say so
        lines.append(f"could not remember which files were taken in ({exc}); the next sync reads them again")
    return lines


def forget_files(values: dict) -> None:
    try:
        _ledger_path(values).unlink()
    except OSError:
        pass
