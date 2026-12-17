"""
File: engine/snapshot_check.py

Purpose
-------
Check a snapshot against itself, with no access to the original folder: does the manifest still
  agree with HASHES.sha256, do the generated records exist, does ARCHIVE_FILES.zip open and hold
  exactly the files the manifest lists with the recorded hashes and sizes, and do the attached
  Project Context Helper files still match their index? This is how bit rot, a truncated copy or
  a damaged ZIP is found years later, when the source folder no longer exists.

Communication / relationships
-----------------------------
Called by the CLI (check). Reads the manifest through manifest.py, names and the ZIP layout
  from app_info.py, and hashes through files.py. It is separate from integrity_check.py, which
  compares a snapshot with the live folder. It writes nothing and extracts nothing: ZIP members
  are read as streams and addressed by name only.

Settings / parameters
---------------------
check_snapshot(snapshot_dir, check_zip=True, expected_manifest_sha256=None) returns a
  dictionary with ok, manifest_sha256, a problems list of {"kind", "path", "detail"}, per-area
  counts and the list of checks that were skipped. check_zip=False skips reading the ZIP's
  contents (the slowest part). expected_manifest_sha256 is a digest recorded somewhere else
  (the CLI prints one when a snapshot is made and the store log keeps it).

Edge cases
----------
A snapshot with no manifest, or one that is not valid, is reported as a problem and the checks
  that need it are skipped, not crashed on. A snapshot made with hashing off has no hashes to check;
  its ZIP members are compared by size and the report says that. ZIP entry names are never
  turned into file paths, so a ZIP with ../ names cannot write anything; such an entry is
  reported as unexpected. A ZIP the manifest says should exist but is missing, truncated, or not a
  ZIP is a problem, as is a member whose stored checksum is wrong.

Known limitations
-----------------
Nothing here can prove a snapshot is authentic. Someone able to edit the manifest, HASHES.sha256
  and the ZIP together can make a consistent forgery; only expected_manifest_sha256, a digest
  kept outside the snapshot, detects that. Reading a large ZIP takes as long as hashing the
  archived files.

Examples
--------
    from engine.snapshot_check import build_check_report, check_snapshot

    result = check_snapshot(snapshot_dir)
    print(build_check_report(result))
    raise SystemExit(0 if result["ok"] else 1)
"""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any

from .app_info import (
    HASHES_FILENAME,
    MANIFEST_FILENAME,
    PROJECT_CONTEXT_DEST_DIRNAME,
    PROJECT_CONTEXT_INDEX_FILENAME,
    SETTINGS_FILENAME,
    SUMMARY_FILENAME,
    TREE_FILENAME,
    ZIP_FILENAME,
    ZIP_FILES_PREFIX,
)
from .files import CHUNK_SIZE, is_link, normalize_relative, safe_join, sha256_file
from .manifest import file_map, load_manifest


def _problem(problems: list[dict[str, str]], kind: str, path: str, detail: str) -> None:
    problems.append({"kind": kind, "path": path, "detail": detail})


def _hash_stream(handle) -> tuple[str, int]:
    digest = hashlib.sha256()
    total = 0
    for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
        digest.update(chunk)
        total += len(chunk)
    return digest.hexdigest(), total


def _check_hashes_file(
    snapshot_dir: Path,
    files: dict[str, dict[str, Any]],
    problems: list[dict[str, str]],
) -> None:
    path = snapshot_dir / HASHES_FILENAME
    if not path.is_file():
        _problem(problems, "hashes_file_missing", HASHES_FILENAME, "the hash list is missing")
        return
    listed: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        _problem(problems, "hashes_file_unreadable", HASHES_FILENAME, type(error).__name__)
        return
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        digest, separator, name = line.partition("  ")
        if not separator or len(digest) != 64:
            _problem(problems, "hashes_file_malformed", HASHES_FILENAME, f"line {number}")
            continue
        listed[normalize_relative(name)] = digest.lower()
    for name, record in files.items():
        expected = record.get("sha256")
        if not expected:
            continue
        if name not in listed:
            _problem(problems, "hashes_file_missing_entry", name, "not in HASHES.sha256")
        elif listed[name] != str(expected).lower():
            _problem(problems, "hashes_file_mismatch", name, "HASHES.sha256 disagrees with the manifest")
    for name in listed:
        if name not in files:
            _problem(problems, "hashes_file_extra_entry", name, "in HASHES.sha256 but not in the manifest")


def _check_zip(
    snapshot_dir: Path,
    files: dict[str, dict[str, Any]],
    problems: list[dict[str, str]],
    counts: dict[str, int],
) -> None:
    zip_path = snapshot_dir / ZIP_FILENAME
    if not zip_path.is_file():
        _problem(problems, "zip_missing", ZIP_FILENAME, "the snapshot should hold a ZIP but it is missing")
        return
    try:
        archive = zipfile.ZipFile(zip_path)
    except (zipfile.BadZipFile, OSError) as error:
        _problem(problems, "zip_unreadable", ZIP_FILENAME, f"{type(error).__name__}: {error}")
        return
    with archive:
        names = {info.filename for info in archive.infolist()}
        wanted = {f"{ZIP_FILES_PREFIX}{relative}" for relative in files}
        for relative, record in files.items():
            entry_name = f"{ZIP_FILES_PREFIX}{relative}"
            if entry_name not in names:
                _problem(problems, "zip_member_missing", relative, "recorded in the manifest, not in the ZIP")
                continue
            try:
                with archive.open(entry_name) as handle:
                    digest, size = _hash_stream(handle)
            except (zipfile.BadZipFile, OSError, RuntimeError, EOFError) as error:
                _problem(problems, "zip_member_unreadable", relative, f"{type(error).__name__}: {error}")
                continue
            counts["zip_members_checked"] += 1
            expected_hash = record.get("sha256")
            if expected_hash and digest != str(expected_hash).lower():
                _problem(problems, "zip_member_hash_mismatch", relative, "content differs from the recorded SHA-256")
            elif record.get("size_bytes") != size:
                _problem(problems, "zip_member_size_mismatch", relative, f"{size} bytes in the ZIP, {record.get('size_bytes')} recorded")
        generated = {
            SUMMARY_FILENAME, MANIFEST_FILENAME, HASHES_FILENAME, TREE_FILENAME, SETTINGS_FILENAME,
        }
        context_dir = snapshot_dir / PROJECT_CONTEXT_DEST_DIRNAME
        if context_dir.is_dir():
            generated.update(p.name for p in context_dir.iterdir() if p.is_file())
        for name in sorted(names):
            if name in wanted:
                continue
            if name in generated:
                local = snapshot_dir / name
                if not local.is_file():
                    local = context_dir / name
                if local.is_file() and not is_link(local):
                    try:
                        with archive.open(name) as handle:
                            zipped, _size = _hash_stream(handle)
                        if zipped != sha256_file(local)[0]:
                            _problem(problems, "zip_generated_mismatch", name, "the copy in the ZIP differs from the file in the folder")
                    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError) as error:
                        _problem(problems, "zip_member_unreadable", name, type(error).__name__)
                continue
            _problem(problems, "zip_unexpected_entry", name, "not listed in the manifest")


def _check_project_context(
    snapshot_dir: Path,
    problems: list[dict[str, str]],
    counts: dict[str, int],
) -> None:
    context_dir = snapshot_dir / PROJECT_CONTEXT_DEST_DIRNAME
    index_path = context_dir / PROJECT_CONTEXT_INDEX_FILENAME
    if not index_path.is_file():
        return
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
        entries = index.get("files", [])
        if not isinstance(entries, list):
            raise ValueError("files is not a list")
    except (OSError, ValueError, AttributeError) as error:
        _problem(problems, "project_context_index_unreadable", PROJECT_CONTEXT_INDEX_FILENAME, type(error).__name__)
        return
    for entry in entries:
        name = entry.get("relative_path") if isinstance(entry, dict) else None
        target = safe_join(context_dir, name) if isinstance(name, str) else None
        label = f"{PROJECT_CONTEXT_DEST_DIRNAME}/{name}"
        if target is None:
            _problem(problems, "project_context_unsafe_path", str(name), "the index lists a path outside its folder")
            continue
        if not target.is_file() or is_link(target):
            _problem(problems, "project_context_file_missing", label, "listed in the index, not on disk")
            continue
        try:
            digest, _size = sha256_file(target)
        except OSError as error:
            _problem(problems, "project_context_file_unreadable", label, type(error).__name__)
            continue
        counts["project_context_files_checked"] += 1
        if digest != str(entry.get("sha256", "")).lower():
            _problem(problems, "project_context_file_mismatch", label, "content differs from the index")


def check_snapshot(
    snapshot_dir: Path,
    check_zip: bool = True,
    expected_manifest_sha256: str | None = None,
) -> dict[str, Any]:
    """
    Check one snapshot for internal consistency and damage.
    """

    problems: list[dict[str, str]] = []
    skipped: list[str] = []
    counts = {"files_recorded": 0, "zip_members_checked": 0, "project_context_files_checked": 0}
    manifest_digest = ""

    manifest_path = snapshot_dir / MANIFEST_FILENAME
    manifest: dict[str, Any] | None = None
    try:
        manifest = load_manifest(snapshot_dir)
        manifest_digest, _size = sha256_file(manifest_path)
    except FileNotFoundError:
        _problem(problems, "manifest_missing", MANIFEST_FILENAME, "the snapshot has no manifest")
    except (ValueError, OSError) as error:
        _problem(problems, "manifest_unreadable", MANIFEST_FILENAME, f"{type(error).__name__}: {error}")

    if expected_manifest_sha256 and manifest_digest:
        if manifest_digest != expected_manifest_sha256.strip().lower():
            _problem(
                problems,
                "manifest_digest_mismatch",
                MANIFEST_FILENAME,
                "the manifest's SHA-256 is not the one you supplied",
            )

    if manifest is not None:
        settings = manifest.get("settings") if isinstance(manifest.get("settings"), dict) else {}
        files = file_map(manifest)
        counts["files_recorded"] = len(files)
        included_hashes = bool(settings.get("include_hashes", True))
        had_zip = bool(settings.get("include_zip_snapshot", True))
        if included_hashes:
            _check_hashes_file(snapshot_dir, files, problems)
        else:
            skipped.append("hash list (the snapshot was made without hashes)")
        if had_zip and check_zip:
            _check_zip(snapshot_dir, files, problems, counts)
        elif not had_zip:
            skipped.append("ZIP (the snapshot was made without one)")
        else:
            skipped.append("ZIP contents (skipped by request)")
        if not included_hashes:
            skipped.append("content hashes (ZIP members are compared by size only)")
        for key, name in (
            ("include_summary", SUMMARY_FILENAME),
            ("include_folder_tree", TREE_FILENAME),
        ):
            if settings.get(key, True) and not (snapshot_dir / name).is_file():
                _problem(problems, "record_missing", name, "a record the snapshot should hold is missing")
        if not (snapshot_dir / SETTINGS_FILENAME).is_file():
            _problem(problems, "record_missing", SETTINGS_FILENAME, "a record the snapshot should hold is missing")
    _check_project_context(snapshot_dir, problems, counts)

    return {
        "snapshot_dir": str(snapshot_dir),
        "created": (manifest or {}).get("created", ""),
        "manifest_sha256": manifest_digest,
        "problems": problems,
        "problem_count": len(problems),
        "skipped_checks": skipped,
        **counts,
        "ok": not problems,
    }


def build_check_report(result: dict[str, Any]) -> str:
    """
    Build a human-readable snapshot check report.
    """

    lines: list[str] = []
    lines.append("# Archive Snapshot Integrity Check")
    lines.append("")
    lines.append(f"Snapshot: `{result.get('snapshot_dir', '')}`")
    lines.append(f"Snapshot created: `{result.get('created', '')}`")
    lines.append(f"Manifest SHA-256: `{result.get('manifest_sha256', '') or 'unavailable'}`")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Result: `{'OK' if result.get('ok') else 'PROBLEMS FOUND'}`")
    lines.append(f"- Files recorded in the manifest: `{result.get('files_recorded', 0)}`")
    lines.append(f"- ZIP members read and checked: `{result.get('zip_members_checked', 0)}`")
    lines.append(f"- Project Context Helper files checked: `{result.get('project_context_files_checked', 0)}`")
    lines.append(f"- Problems: `{result.get('problem_count', 0)}`")
    lines.append("")
    lines.append("## Problems")
    lines.append("")
    problems = result.get("problems", [])
    if problems:
        for item in problems:
            lines.append(f"- `{item.get('kind', '')}` `{item.get('path', '')}`: {item.get('detail', '')}")
    else:
        lines.append("- None.")
    lines.append("")
    skipped = result.get("skipped_checks", [])
    if skipped:
        lines.append("## Checks Not Performed")
        lines.append("")
        for item in skipped:
            lines.append(f"- {item}")
        lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append(
        "This check compares the snapshot with itself. It detects damage and accidental "
        "change; it cannot prove the snapshot is authentic, because whoever can change the "
        "manifest, the hash list and the ZIP together can make them agree. Keep the manifest "
        "SHA-256 above somewhere outside the snapshot and pass it back with "
        "--expect-manifest-sha256 to detect that."
    )
    return "\n".join(lines)
