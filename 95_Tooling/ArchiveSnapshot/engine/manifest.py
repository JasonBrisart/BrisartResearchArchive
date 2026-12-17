"""
File: engine/manifest.py

Purpose
-------
Read a snapshot's ARCHIVE_MANIFEST.json and answer the questions every comparison needs of it:
  which files it lists, under which normalized path, and whether it carries hashes. Before this
  file the loader was written twice (change_report.py and integrity_check.py) and the other
  helpers lived in change_report.py.

Communication / relationships
-----------------------------
Used by change_report.py (compare two manifests), integrity_check.py (verify against the
  source folder), snapshot_check.py (check a snapshot against itself) and snapshot_index.py
  (discovery reads the same file). It imports app_info.py and files.py only.

Settings / parameters
---------------------
load_manifest(snapshot_dir) takes a snapshot folder. file_map(manifest) returns
  {normalized relative path: record}. manifest_has_hashes(manifest) answers whether a diff
  can compare by hash.

Edge cases
----------
load_manifest raises FileNotFoundError for a missing file, json.JSONDecodeError for text that
  is not JSON, and ValueError for JSON that is not a manifest (not an object, or
  included_files that is not a list of objects). file_map normalizes separators so a manifest
  written on Windows (backslashes) and one written on Linux (slashes) describe the same file
  under the same key; entries without a usable relative_path are ignored.

Known limitations
-----------------
No schema validation beyond the shape checks above: a record with a wrong-typed size or hash is
  passed through and reported by the caller when it is compared.

Examples
--------
    from engine.manifest import file_map, load_manifest

    manifest = load_manifest(snapshot_dir)
    for path, record in file_map(manifest).items():
        print(path, record.get("sha256"))
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .app_info import MANIFEST_FILENAME
from .files import normalize_relative


def load_manifest(snapshot_dir: Path) -> dict[str, Any]:
    """Load and shape-check a snapshot manifest."""
    path = snapshot_dir / MANIFEST_FILENAME
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Manifest is not a JSON object: {path}")
    for key in ("included_files", "skipped_files"):
        value = data.get(key, [])
        if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
            raise ValueError(f"Manifest field {key} must be a list of objects: {path}")
    return data


def file_map(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Map each included file's normalized relative path to its record."""
    mapped: dict[str, dict[str, Any]] = {}
    for item in manifest.get("included_files", []):
        relative = item.get("relative_path")
        if isinstance(relative, str) and relative:
            mapped[normalize_relative(relative)] = item
    return mapped


def manifest_has_hashes(manifest: dict[str, Any]) -> bool:
    """
    Return True if this snapshot can be compared by hash.

    Prefers the recorded include_hashes setting, then falls back to checking whether the
    included files actually carry sha256 values. An empty snapshot is treated as hashed, since
    there is nothing whose change could be silently missed.
    """
    settings = manifest.get("settings")
    if isinstance(settings, dict) and "include_hashes" in settings:
        return bool(settings["include_hashes"])
    included = manifest.get("included_files", [])
    if not included:
        return True
    return all(item.get("sha256") for item in included)
