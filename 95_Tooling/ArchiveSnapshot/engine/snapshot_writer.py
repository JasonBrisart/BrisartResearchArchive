"""
File: engine/snapshot_writer.py

Purpose
-------
Write the files of one snapshot: the human-readable summary, the machine-readable manifest, the
  SHA-256 list, the folder tree, the settings record, and the ZIP of the archived files. The ZIP
  is written by streaming each source file through a hash, so the bytes in the ZIP are checked
  against what the manifest will say and any difference is reported.

Communication / relationships
-----------------------------
Called by snapshot_builder.py, in this order: write_zip_source_files (the files), then
  write_snapshot_outputs (the records), then append_zip_generated_files (the records go into the
  ZIP too). Reads ScanResult and ArchiveSettings from settings.py, filenames from app_info.py,
  build_folder_tree from folder_scanner.py and write_text_atomic from files.py. The ZIP layout
  (generated files at the top, source files under archive_files/) is read back by
  snapshot_check.py.

Settings / parameters
---------------------
ArchiveSettings flags choose which records are written (include_summary, include_manifest,
  include_hashes, include_folder_tree); the settings record is always written. ZIP entries are
  deflated, keep each file's modification time, and use ZIP64 when a file is larger than 2 GiB.

Edge cases
----------
If a file changes between the scan and the ZIP, the ZIP holds the bytes that were read, the
  record for that file is corrected to match them, and a warning is added to scan.warnings. If a
  file disappears or cannot be read at that point it is left out of the ZIP, removed from the
  included list, listed as skipped (vanished_during_snapshot or unreadable_during_snapshot), and a
  warning is added. A modification time before 1980 is stored as 1980-01-01 because ZIP cannot
  represent earlier dates. Manifest, summary and hash text are written without a time-of-
  writing field other than the one passed in, so the same scan and created value always
  produce identical files.

Known limitations
-----------------
The ZIP is written once and not read back here (snapshot_check.py does that on request). Files
  that change while being streamed are caught only if their size or hash differs at the end;
  a file edited and restored within the read is indistinguishable from an unchanged one. With
  hashing off only the size is compared.

Examples
--------
    scan = scan_folder(root, settings)
    with zipfile.ZipFile(zip_path, "w") as archive:
        write_zip_source_files(archive, root, scan, settings)
        outputs = write_snapshot_outputs(root, export_dir, scan, settings, created)
        append_zip_generated_files(archive, list(outputs.values()))
"""

from __future__ import annotations

import hashlib
import json
import zipfile
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .app_info import (
    APP_NAME,
    APP_VERSION,
    AUTHOR,
    HASHES_FILENAME,
    MANIFEST_FILENAME,
    MANIFEST_VERSION,
    REPOSITORY_NAME,
    SETTINGS_FILENAME,
    SUMMARY_FILENAME,
    TREE_FILENAME,
    ZIP_FILENAME,
    ZIP_FILES_PREFIX,
)
from .files import CHUNK_SIZE, is_link, normalize_relative, write_text_atomic
from .folder_scanner import build_folder_tree
from .settings import ArchiveSettings, ScanResult, SkipRecord

ZIP64_THRESHOLD = 2 * 1024 * 1024 * 1024


def human_bytes(value: int) -> str:
    """
    Convert bytes to readable text.
    """

    units = ["B", "KB", "MB", "GB", "TB"]
    amount = float(value)

    for unit in units:
        if amount < 1024 or unit == units[-1]:
            return f"{amount:.2f} {unit}"
        amount /= 1024

    return f"{value} B"


def extension_counts(scan: ScanResult) -> dict[str, int]:
    """
    Count included file extensions.
    """

    counts: dict[str, int] = {}

    for record in scan.included_records:
        counts[record.extension] = counts.get(record.extension, 0) + 1

    return dict(sorted(counts.items()))


def build_manifest(
    root: Path,
    scan: ScanResult,
    settings: ArchiveSettings,
    created: str,
    project_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Build archive manifest dictionary.
    """

    return {
        "manifest_version": MANIFEST_VERSION,
        "created": created,
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "author": AUTHOR,
        "repository_name": REPOSITORY_NAME,
        "archive_name": settings.archive_name,
        "archive_description": settings.archive_description,
        "source_root": str(root),
        "settings": settings.to_jsonable(),
        "summary": {
            "included_count": len(scan.included_records),
            "skipped_count": len(scan.skipped_records),
            "included_bytes": scan.total_included_bytes,
            "included_size_readable": human_bytes(scan.total_included_bytes),
            "extension_counts": extension_counts(scan),
            "warnings": list(scan.warnings),
        },
        "project_context": project_context or {},
        "included_files": [asdict(record) for record in scan.included_records],
        "skipped_files": [asdict(record) for record in scan.skipped_records],
    }


def build_summary_markdown(
    root: Path,
    scan: ScanResult,
    settings: ArchiveSettings,
    created: str,
    project_context: dict[str, Any] | None = None,
) -> str:
    """
    Build human-readable summary.
    """

    title = settings.archive_name.strip() or root.name
    counts = extension_counts(scan)
    project_context = project_context or {}

    lines: list[str] = []

    lines.append(f"# Archive Snapshot: {title}")
    lines.append("")
    lines.append(f"Generated: `{created}`")
    lines.append(f"Generated by: `{APP_NAME} v{APP_VERSION}`")
    lines.append(f"Author: `{AUTHOR}`")
    lines.append(f"Part of: `{REPOSITORY_NAME}`")
    lines.append("")

    lines.append("## Purpose")
    lines.append("")
    lines.append(
        "This archive snapshot preserves the state and context of a digital "
        "collection at a specific point in time."
    )
    lines.append("")

    lines.append("## Archive Description")
    lines.append("")
    lines.append(settings.archive_description.strip() or "_No archive description provided._")
    lines.append("")

    lines.append("## Source")
    lines.append("")
    lines.append(f"- Source folder: `{root}`")
    lines.append("")

    lines.append("## Snapshot Summary")
    lines.append("")
    lines.append(f"- Included files: `{len(scan.included_records)}`")
    lines.append(f"- Skipped files: `{len(scan.skipped_records)}`")
    lines.append(f"- Included size: `{human_bytes(scan.total_included_bytes)}`")
    lines.append(f"- Hashes generated: `{settings.include_hashes}`")
    lines.append(f"- ZIP snapshot generated: `{settings.include_zip_snapshot}`")
    lines.append("")

    if scan.warnings:
        lines.append("## Warnings")
        lines.append("")
        for warning in scan.warnings:
            lines.append(f"- {warning}")
        lines.append("")

    lines.append("## Project Context Helper Bundle")
    lines.append("")
    if project_context:
        lines.append("- Status: `attached`")
        lines.append(f"- Imported files: `{project_context.get('file_count', 0)}`")
        lines.append(f"- Helper version: `{project_context.get('helper_version', '')}`")
        lines.append(f"- Helper profile: `{project_context.get('helper_profile', '')}`")
        helper_created = project_context.get("helper_created", "")
        if helper_created:
            lines.append(f"- Helper export created: `{helper_created}`")
    else:
        lines.append("- Status: `not attached`")
    lines.append("")

    lines.append("## File Types")
    lines.append("")
    if counts:
        for ext, count in counts.items():
            lines.append(f"- `{ext}`: {count}")
    else:
        lines.append("- No included files.")
    lines.append("")

    lines.append("## Preservation Notes")
    lines.append("")
    lines.append(
        "This snapshot is designed so future users can inspect what existed, "
        "how the collection was organized, and whether preserved files remain intact."
    )
    lines.append("")
    lines.append("Generated files may include:")
    lines.append("")
    lines.append(f"- `{SUMMARY_FILENAME}`")
    lines.append(f"- `{MANIFEST_FILENAME}`")
    lines.append(f"- `{HASHES_FILENAME}`")
    lines.append(f"- `{TREE_FILENAME}`")
    lines.append(f"- `{SETTINGS_FILENAME}`")
    lines.append(f"- `{ZIP_FILENAME}`")

    return "\n".join(lines)


def build_hashes_text(scan: ScanResult) -> str:
    """
    Build HASHES.sha256 text.
    """

    lines: list[str] = []

    for record in scan.included_records:
        if record.sha256:
            path = record.relative_path.replace("\\", "/")
            lines.append(f"{record.sha256}  {path}")

    return "\n".join(lines) + ("\n" if lines else "")


def write_snapshot_outputs(
    root: Path,
    export_dir: Path,
    scan: ScanResult,
    settings: ArchiveSettings,
    created: str,
    project_context: dict[str, Any] | None = None,
) -> dict[str, Path | None]:
    """
    Write all generated snapshot files.
    """

    summary_path = export_dir / SUMMARY_FILENAME if settings.include_summary else None
    manifest_path = export_dir / MANIFEST_FILENAME if settings.include_manifest else None
    hashes_path = export_dir / HASHES_FILENAME if settings.include_hashes else None
    tree_path = export_dir / TREE_FILENAME if settings.include_folder_tree else None
    settings_path = export_dir / SETTINGS_FILENAME

    if summary_path:
        write_text_atomic(
            summary_path,
            build_summary_markdown(root, scan, settings, created, project_context),
        )

    if manifest_path:
        write_text_atomic(
            manifest_path,
            json.dumps(
                build_manifest(root, scan, settings, created, project_context),
                indent=2,
            ),
        )

    if hashes_path:
        write_text_atomic(hashes_path, build_hashes_text(scan))

    if tree_path:
        write_text_atomic(tree_path, build_folder_tree(root, settings))

    write_text_atomic(settings_path, json.dumps(settings.to_jsonable(), indent=2))

    return {
        "summary": summary_path,
        "manifest": manifest_path,
        "hashes": hashes_path,
        "tree": tree_path,
        "settings": settings_path,
    }


def _zip_info(path: Path, arcname: str) -> zipfile.ZipInfo:
    """Build a deflated ZIP entry that keeps the file's modification time."""
    try:
        info = zipfile.ZipInfo.from_file(path, arcname, strict_timestamps=False)
    except (OSError, ValueError, OverflowError):
        info = zipfile.ZipInfo(arcname)
    info.compress_type = zipfile.ZIP_DEFLATED
    return info


def _stream_into_zip(
    archive: zipfile.ZipFile,
    path: Path,
    arcname: str,
    size_hint: int,
) -> tuple[str, int]:
    """Copy a file into the ZIP in chunks and return (SHA-256, bytes written)."""
    digest = hashlib.sha256()
    total = 0
    info = _zip_info(path, arcname)
    with path.open("rb") as source:
        with archive.open(info, "w", force_zip64=size_hint >= ZIP64_THRESHOLD) as target:
            for chunk in iter(lambda: source.read(CHUNK_SIZE), b""):
                digest.update(chunk)
                total += len(chunk)
                target.write(chunk)
    return digest.hexdigest(), total


def write_zip_source_files(
    archive: zipfile.ZipFile,
    root: Path,
    scan: ScanResult,
    settings: ArchiveSettings,
) -> None:
    """
    Stream every included source file into the ZIP under archive_files/ and reconcile the scan.

    Each file is hashed as it is written. If the bytes differ from the record made at scan time
    the record is corrected to match the ZIP and a warning is added; a file that has vanished
    or cannot be read is dropped from the included list and recorded as skipped.
    """

    kept_paths: list[Path] = []
    kept_records = []
    total_bytes = 0

    for path, record in zip(scan.included_paths, scan.included_records):
        relative = normalize_relative(record.relative_path)
        try:
            if is_link(path):
                raise OSError("path became a link")
            digest, written = _stream_into_zip(
                archive, path, f"{ZIP_FILES_PREFIX}{relative}", record.size_bytes
            )
        except FileNotFoundError:
            scan.skipped_records.append(
                SkipRecord(record.relative_path, "vanished_during_snapshot", record.size_bytes)
            )
            scan.warnings.append(
                f"{record.relative_path} disappeared before it could be written to the ZIP "
                "and is not in this snapshot."
            )
            continue
        except OSError as error:
            scan.skipped_records.append(
                SkipRecord(
                    record.relative_path,
                    f"unreadable_during_snapshot:{type(error).__name__}",
                    record.size_bytes,
                )
            )
            scan.warnings.append(
                f"{record.relative_path} could not be read while writing the ZIP "
                f"({type(error).__name__}) and is not in this snapshot."
            )
            continue

        changed_hash = bool(settings.include_hashes and record.sha256 and digest != record.sha256)
        changed_size = written != record.size_bytes
        if changed_hash or changed_size:
            scan.warnings.append(
                f"{record.relative_path} changed while the snapshot was being made; the ZIP "
                "and the manifest describe the version that was written to the ZIP."
            )
            record.size_bytes = written
            if record.sha256 is not None:
                record.sha256 = digest

        kept_paths.append(path)
        kept_records.append(record)
        total_bytes += record.size_bytes

    scan.included_paths = kept_paths
    scan.included_records = kept_records
    scan.total_included_bytes = total_bytes


def append_zip_generated_files(archive: zipfile.ZipFile, generated_files: list[Path | None]) -> None:
    """Add the generated records (and any attached Project Context Helper files) to the ZIP."""
    seen: set[str] = set()
    for generated in generated_files:
        if generated is None:
            continue
        path = Path(generated)
        if path.name in seen or not path.is_file():
            continue
        seen.add(path.name)
        archive.write(path, path.name)
