"""
File: engine/snapshot_index.py

Purpose
-------
Find the snapshots in a store, group and order them, choose one by name, and write the store's
  index file. This is the only place that knows what a snapshot folder looks like on disk.

Communication / relationships
-----------------------------
Used by snapshot_builder.py (choose a new folder name, find the previous snapshot, rewrite the
  index), retention.py (the list of snapshots to keep or remove), the CLI (list, compare, verify,
  check) and the calendar, compare and verify tabs. Reads each ARCHIVE_MANIFEST.json directly
  (only a few summary fields), builds StoredSnapshot from settings.py, takes names from
  app_info.py, and writes the index through files.py.

Settings / parameters
---------------------
A snapshot folder is <store>/YYYY/MM/YYYY-MM-DD_HHMMSS, with a _2, _3 ... suffix when several
  are made in the same second, and holds ARCHIVE_MANIFEST.json. find_snapshot accepts a folder
  name, a date (the latest that day), latest, or previous.

Edge cases
----------
Only folders that match that layout and hold a readable manifest count as snapshots. A manifest
  anywhere else (directly in the store, in a year or month folder, in an attached bundle) is
  ignored, which keeps retention from ever being pointed at a folder that is not a snapshot. Links
  are not followed, and the hidden .build- folders used while a snapshot is being made are
  invisible. A matching folder whose manifest is missing or unreadable is not listed by
  discover_snapshots; list_problem_snapshots returns those so they can be reported.

Known limitations
-----------------
Discovery reads every manifest on each call, which is fast for hundreds of snapshots but not
  designed for tens of thousands. The index file is a convenience copy; the manifests are the
  source of truth and nothing reads the index back.

Examples
--------
    from engine.snapshot_index import discover_snapshots, find_snapshot

    snapshots = discover_snapshots(root)
    latest = find_snapshot(root, "latest")
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .app_info import (
    MANIFEST_FILENAME,
    PROJECT_CONTEXT_DEST_DIRNAME,
    PROJECT_CONTEXT_INDEX_FILENAME,
    STORE_DIRNAME,
    STORE_INDEX_FILENAME,
)
from .files import is_link, write_json_atomic
from .settings import StoredSnapshot

SNAPSHOT_DIR_PATTERN = re.compile(r"^(\d{4})-(\d{2})-(\d{2})_(\d{6})(?:_(\d+))?$")


def store_root_for(
    source_root: Path,
    store_dir_name: str = STORE_DIRNAME,
) -> Path:
    """
    Return the ArchiveSnapshot store folder for a source folder.
    """
    return source_root / store_dir_name


def snapshot_folder_for(source_root: Path, date_key: str, time_slug: str) -> Path:
    """
    Build the dated snapshot folder path.

    date_key format: YYYY-MM-DD
    time_slug format: HHMMSS
    """
    year, month, _day = date_key.split("-")
    return store_root_for(source_root) / year / month / f"{date_key}_{time_slug}"


def unique_snapshot_folder(source_root: Path, date_key: str, time_slug: str) -> Path:
    """
    Return a snapshot folder path that does not exist yet.

    Two snapshots in the same second get _2, _3, ... so the second never lands on the first.
    """
    base = snapshot_folder_for(source_root, date_key, time_slug)
    if not base.exists():
        return base
    for number in range(2, 10_000):
        candidate = base.with_name(f"{base.name}_{number}")
        if not candidate.exists():
            return candidate
    raise RuntimeError(f"Could not find a free snapshot folder name beside {base}")


def load_project_context_meta(snapshot_dir: Path) -> tuple[bool, int, Path | None]:
    """
    Return Project Context Helper attachment state for a snapshot.
    """
    context_dir = snapshot_dir / PROJECT_CONTEXT_DEST_DIRNAME
    index_path = context_dir / PROJECT_CONTEXT_INDEX_FILENAME
    if not index_path.exists():
        return False, 0, None
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
        return True, int(data.get("file_count", 0)), context_dir
    except (OSError, ValueError, TypeError, AttributeError):
        return True, 0, context_dir


def _snapshot_dirs(source_root: Path) -> list[Path]:
    """Every folder in the store that matches the dated layout, in path order."""
    base = store_root_for(source_root)
    found: list[Path] = []
    if not base.is_dir() or is_link(base):
        return found
    try:
        years = sorted(p for p in base.iterdir() if re.fullmatch(r"\d{4}", p.name))
    except OSError:
        return found
    for year in years:
        if is_link(year) or not year.is_dir():
            continue
        try:
            months = sorted(p for p in year.iterdir() if re.fullmatch(r"\d{2}", p.name))
        except OSError:
            continue
        for month in months:
            if is_link(month) or not month.is_dir():
                continue
            try:
                children = sorted(month.iterdir())
            except OSError:
                continue
            for child in children:
                if is_link(child) or not child.is_dir():
                    continue
                match = SNAPSHOT_DIR_PATTERN.match(child.name)
                if match and match.group(1) == year.name and match.group(2) == month.name:
                    found.append(child)
    return found


def _read_stored_snapshot(snapshot_dir: Path) -> StoredSnapshot | None:
    manifest_path = snapshot_dir / MANIFEST_FILENAME
    if not manifest_path.is_file() or is_link(manifest_path):
        return None
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return None
        created = str(data.get("created", ""))
        summary = data.get("summary", {})
        if not isinstance(summary, dict):
            summary = {}
        attached, file_count, context_dir = load_project_context_meta(snapshot_dir)
        return StoredSnapshot(
            date_key=snapshot_dir.name[:10],
            created=created,
            snapshot_dir=snapshot_dir,
            manifest_path=manifest_path,
            archive_name=str(data.get("archive_name", "")),
            included_count=int(summary.get("included_count", 0)),
            skipped_count=int(summary.get("skipped_count", 0)),
            included_bytes=int(summary.get("included_bytes", 0)),
            project_context_attached=attached,
            project_context_file_count=file_count,
            project_context_dir=context_dir,
        )
    except (OSError, ValueError, TypeError):
        return None


def discover_snapshots(source_root: Path) -> list[StoredSnapshot]:
    """
    Discover snapshots by reading manifests in dated snapshot folders under the store root.

    Returns the snapshots oldest first.
    """
    snapshots = [
        stored
        for stored in (_read_stored_snapshot(path) for path in _snapshot_dirs(source_root))
        if stored is not None
    ]
    snapshots.sort(key=lambda item: str(item.snapshot_dir))
    return snapshots


def list_problem_snapshots(source_root: Path) -> list[Path]:
    """Return dated snapshot folders whose manifest is missing or unreadable."""
    return [path for path in _snapshot_dirs(source_root) if _read_stored_snapshot(path) is None]


def snapshots_by_date(source_root: Path) -> dict[str, list[StoredSnapshot]]:
    """
    Group discovered snapshots by date.
    """
    grouped: dict[str, list[StoredSnapshot]] = {}
    for snapshot in discover_snapshots(source_root):
        grouped.setdefault(snapshot.date_key, []).append(snapshot)
    return grouped


def latest_snapshot_before(
    source_root: Path,
    snapshot_dir: Path,
) -> StoredSnapshot | None:
    """
    Return the previous snapshot before a given snapshot directory.
    """
    snapshots = discover_snapshots(source_root)
    snapshots = [item for item in snapshots if str(item.snapshot_dir) < str(snapshot_dir)]
    if not snapshots:
        return None
    return snapshots[-1]


def find_snapshot(source_root: Path, identifier: str) -> StoredSnapshot:
    """
    Choose one snapshot by name.

    identifier is a snapshot folder name (2026-12-16_021500), a date (2026-12-16, the latest
    snapshot that day), latest, or previous (the one before the latest). Raises LookupError
    with a message listing what is available when nothing matches.
    """
    snapshots = discover_snapshots(source_root)
    if not snapshots:
        raise LookupError(f"No snapshots found under {store_root_for(source_root)}")
    wanted = identifier.strip()
    if wanted == "latest":
        return snapshots[-1]
    if wanted == "previous":
        if len(snapshots) < 2:
            raise LookupError("There is no previous snapshot: only one exists.")
        return snapshots[-2]
    for snapshot in snapshots:
        if snapshot.snapshot_dir.name == wanted:
            return snapshot
    same_day = [s for s in snapshots if s.date_key == wanted]
    if same_day:
        return same_day[-1]
    names = ", ".join(s.snapshot_dir.name for s in snapshots[-5:])
    raise LookupError(f"No snapshot named {wanted!r}. Most recent: {names}")


def write_store_index(source_root: Path) -> Path:
    """
    Write the ARCHIVE_SNAPSHOT_INDEX.json summary file.
    """
    base = store_root_for(source_root)
    base.mkdir(parents=True, exist_ok=True)
    snapshots = discover_snapshots(source_root)
    data = {
        "source_root": str(source_root),
        "snapshot_count": len(snapshots),
        "snapshots": [
            {
                "date_key": item.date_key,
                "created": item.created,
                "snapshot_dir": str(item.snapshot_dir),
                "manifest_path": str(item.manifest_path),
                "archive_name": item.archive_name,
                "included_count": item.included_count,
                "skipped_count": item.skipped_count,
                "included_bytes": item.included_bytes,
                "project_context_attached": item.project_context_attached,
                "project_context_file_count": item.project_context_file_count,
                "project_context_dir": str(item.project_context_dir) if item.project_context_dir else "",
            }
            for item in snapshots
        ],
    }
    path = base / STORE_INDEX_FILENAME
    write_json_atomic(path, data)
    return path
