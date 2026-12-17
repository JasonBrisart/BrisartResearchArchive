"""
File: engine/integrity_check.py

Purpose
-------
Verify a snapshot against the live source folder: which recorded files still match, which
  changed, which are gone, which cannot be read, and which files now exist that the snapshot
  never saw. The answer is "how has the folder drifted since the snapshot", not "is the snapshot
  itself intact" (snapshot_check.py answers that).

Communication / relationships
-----------------------------
Called by the CLI (verify) and the Verify tab. Reads the manifest through manifest.py, walks the
  source with folder_scanner.iter_source_files and exclusion_reason using the exclusion rules
  the snapshot recorded, and hashes through files.py. It writes nothing. load_manifest is
  re-exported here because earlier versions defined it in this module.

Settings / parameters
---------------------
verify_snapshot_against_source(snapshot_dir, source_root, detect_added=True) returns a
  dictionary: total_recorded, matched/changed/missing (and their *_count), unreadable and
  invalid (lists of {"relative_path", "reason"}), added (paths present now and unknown to the
  snapshot) and added_count, plus snapshot_dir, source_root, created and archive_name. ok is True
  when nothing is changed, missing, unreadable or invalid; added files do not make ok False.

Edge cases
----------
A manifest path that could leave the source folder (absolute, drive-lettered, or containing ..)
  is reported as invalid and never opened; before 3.0.0 such a path was read, and its hash
  compared, wherever it pointed. A recorded file that is now a symbolic link is reported as
  unreadable rather than followed. A file that cannot be hashed is unreadable, not changed. A
  recorded file that is now a folder counts as missing. A snapshot made without hashes is
  compared by size, and the report says so. Files the snapshot skipped on purpose (too large, a
  skipped folder) are not reported as added.

Known limitations
-----------------
Verification reads every recorded file in full, so it takes as long as hashing the folder. Added
  files are found by walking the folder with the snapshot's own exclusion lists; a file allowed by
  those rules but over a size limit is treated as skipped only if the snapshot listed it as such.
  Matching ignores modification times.

Examples
--------
    from engine.integrity_check import build_verify_report, verify_snapshot_against_source

    result = verify_snapshot_against_source(snapshot_dir, source_root)
    print(build_verify_report(result))
    raise SystemExit(0 if result["ok"] else 1)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .files import is_link, normalize_relative, safe_join, sha256_file
from .folder_scanner import exclusion_reason, iter_source_files, relative_string
from .manifest import load_manifest
from .settings import ArchiveSettings

__all__ = [
    "build_verify_report",
    "load_manifest",
    "verify_snapshot_against_source",
]


def _find_added(manifest: dict[str, Any], source_root: Path, known: set[str]) -> list[str]:
    """Return source files the snapshot neither recorded nor skipped, using its own rules."""
    settings = ArchiveSettings.from_manifest(manifest)
    skipped_files: set[str] = set()
    skipped_dirs: list[str] = []
    for record in manifest.get("skipped_files", []):
        relative = record.get("relative_path")
        if not isinstance(relative, str) or not relative:
            continue
        normalized = normalize_relative(relative)
        if relative.endswith(("/", "\\")):
            skipped_dirs.append(normalized + "/")
        else:
            skipped_files.add(normalized)

    candidates, _skipped = iter_source_files(source_root, settings)
    added: list[str] = []
    for path in candidates:
        if is_link(path) or not path.is_file():
            continue
        if exclusion_reason(path, source_root, settings, is_dir=False):
            continue
        relative = normalize_relative(relative_string(path, source_root))
        if relative in known or relative in skipped_files:
            continue
        if any(relative.startswith(prefix) for prefix in skipped_dirs):
            continue
        added.append(relative)
    return sorted(added)


def verify_snapshot_against_source(
    snapshot_dir: Path,
    source_root: Path,
    detect_added: bool = True,
) -> dict[str, Any]:
    """
    Verify a snapshot's recorded files against the current source folder.

    Returns a dictionary describing:
    - files that still match (hash and size unchanged)
    - files that have changed since the snapshot
    - files that are missing from the source folder
    - files that could not be read, and manifest paths that were refused as unsafe
    - files that exist now but were not in the snapshot
    """

    manifest = load_manifest(snapshot_dir)
    included_files = manifest.get("included_files", [])

    matched: list[str] = []
    changed: list[dict[str, Any]] = []
    missing: list[str] = []
    unreadable: list[dict[str, str]] = []
    invalid: list[dict[str, str]] = []
    known: set[str] = set()

    for record in included_files:
        relative_path = record.get("relative_path", "")
        if not relative_path:
            continue

        known.add(normalize_relative(relative_path))
        source_path = safe_join(source_root, relative_path)
        if source_path is None:
            invalid.append(
                {
                    "relative_path": relative_path,
                    "reason": "the path is absolute or leaves the source folder",
                }
            )
            continue

        if is_link(source_path):
            unreadable.append(
                {
                    "relative_path": relative_path,
                    "reason": "now a symbolic link (not followed)",
                }
            )
            continue

        if not source_path.exists() or not source_path.is_file():
            missing.append(relative_path)
            continue

        recorded_hash = record.get("sha256")
        recorded_size = record.get("size_bytes")

        try:
            current_size = source_path.stat().st_size
        except OSError:
            missing.append(relative_path)
            continue

        current_hash: str | None = None
        if recorded_hash:
            try:
                current_hash, current_size = sha256_file(source_path)
            except OSError as error:
                unreadable.append(
                    {"relative_path": relative_path, "reason": type(error).__name__}
                )
                continue

        different = (
            current_hash != recorded_hash if recorded_hash else current_size != recorded_size
        )
        if different:
            changed.append(
                {
                    "relative_path": relative_path,
                    "recorded_sha256": recorded_hash,
                    "current_sha256": current_hash,
                    "recorded_size_bytes": recorded_size,
                    "current_size_bytes": current_size,
                }
            )
        else:
            matched.append(relative_path)

    added = _find_added(manifest, source_root, known) if detect_added else []

    return {
        "snapshot_dir": str(snapshot_dir),
        "source_root": str(source_root),
        "created": manifest.get("created", ""),
        "archive_name": manifest.get("archive_name", ""),
        "total_recorded": len(included_files),
        "matched_count": len(matched),
        "changed_count": len(changed),
        "missing_count": len(missing),
        "unreadable_count": len(unreadable),
        "invalid_count": len(invalid),
        "added_count": len(added),
        "matched": matched,
        "changed": changed,
        "missing": missing,
        "unreadable": unreadable,
        "invalid": invalid,
        "added": added,
        "compared_by_hash": all(bool(item.get("sha256")) for item in included_files),
        "ok": not (changed or missing or unreadable or invalid),
    }


def build_verify_report(result: dict[str, Any]) -> str:
    """
    Build a human-readable verification report.
    """

    lines: list[str] = []

    lines.append("# Archive Snapshot Verification Report")
    lines.append("")
    lines.append(f"Snapshot: `{result.get('snapshot_dir', '')}`")
    lines.append(f"Source folder: `{result.get('source_root', '')}`")
    lines.append(f"Snapshot created: `{result.get('created', '')}`")
    lines.append(f"Archive name: `{result.get('archive_name', '')}`")
    lines.append("")

    if result.get("compared_by_hash") is False:
        lines.append(
            "> WARNING: Some recorded files have no SHA-256 hash, so they were compared by "
            "size only. An edit that keeps a file's size can go undetected."
        )
        lines.append("")

    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Recorded files: `{result.get('total_recorded', 0)}`")
    lines.append(f"- Matched (unchanged): `{result.get('matched_count', 0)}`")
    lines.append(f"- Changed since snapshot: `{result.get('changed_count', 0)}`")
    lines.append(f"- Missing from source: `{result.get('missing_count', 0)}`")
    lines.append(f"- Could not be read: `{result.get('unreadable_count', 0)}`")
    lines.append(f"- Refused as unsafe paths: `{result.get('invalid_count', 0)}`")
    lines.append(f"- New since snapshot: `{result.get('added_count', 0)}`")
    lines.append("")

    lines.append("## Changed Files")
    lines.append("")
    changed = result.get("changed", [])
    if changed:
        for item in changed:
            lines.append(f"- `{item.get('relative_path', '')}`")
    else:
        lines.append("- No changed files detected.")
    lines.append("")

    lines.append("## Missing Files")
    lines.append("")
    missing = result.get("missing", [])
    if missing:
        for path in missing:
            lines.append(f"- `{path}`")
    else:
        lines.append("- No missing files detected.")
    lines.append("")

    unreadable = result.get("unreadable", [])
    if unreadable:
        lines.append("## Files That Could Not Be Read")
        lines.append("")
        for item in unreadable:
            lines.append(f"- `{item.get('relative_path', '')}`: {item.get('reason', '')}")
        lines.append("")

    invalid = result.get("invalid", [])
    if invalid:
        lines.append("## Refused Paths")
        lines.append("")
        lines.append(
            "The manifest lists these paths, but they would leave the source folder, so "
            "they were not opened. The manifest may have been edited."
        )
        lines.append("")
        for item in invalid:
            lines.append(f"- `{item.get('relative_path', '')}`")
        lines.append("")

    added = result.get("added", [])
    if added:
        lines.append("## New Files Since The Snapshot")
        lines.append("")
        for path in added:
            lines.append(f"- `{path}`")
        lines.append("")

    lines.append("## Verification Notes")
    lines.append("")
    if result.get("ok", False) or (
        result.get("changed_count", 0) == 0
        and result.get("missing_count", 0) == 0
        and result.get("unreadable_count", 0) == 0
        and result.get("invalid_count", 0) == 0
    ):
        lines.append(
            "All recorded files were found in the source folder and match "
            "the hashes and sizes captured at snapshot time."
        )
        if result.get("added_count", 0):
            lines.append(
                "The folder also holds files that were not in the snapshot (listed above), so "
                "it is not an exact match for the snapshot as a whole."
            )
    else:
        lines.append(
            "Some recorded files differ from, are missing from, or could not be checked in "
            "the current source folder. Review the lists above before relying on this "
            "snapshot as an exact historical match."
        )

    return "\n".join(lines)
