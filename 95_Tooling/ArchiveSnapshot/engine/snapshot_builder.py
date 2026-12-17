"""
File: engine/snapshot_builder.py

Purpose
-------
Make one complete snapshot of a folder. The snapshot is built inside a hidden folder in the store
  and moved to its dated place only when every file is written, so a snapshot that exists is a
  snapshot that finished. This module orders the work; scanning, writing, comparing and indexing
  are done by the modules it calls.

Communication / relationships
-----------------------------
Called by cli.py (snapshot), automation/daily_snapshot_runner.py (daily jobs) and
  ui/snapshot_tab.py (the window). Calls folder_scanner.scan_folder, snapshot_writer,
  project_context_import, change_report and snapshot_index, and returns a SnapshotResult from
  settings.py. engine/ never imports ui/ or automation/; the
  optional progress callback is how a caller shows what is happening.

Settings / parameters
---------------------
create_snapshot(source_root, settings=None, progress=None). settings is an ArchiveSettings (its
  limits are validated first). progress, if given, is called with one short sentence at each
  stage (scanning, writing the ZIP, writing the records, finishing); it may be called from the
  thread that runs create_snapshot.

Edge cases
----------
The dated folder name is YYYY-MM-DD_HHMMSS, with _2, _3 ... added when one already exists, so two
  snapshots in the same second are two snapshots. Work happens in <store>/.build-<token>; if
  anything fails, including a full disk or Ctrl+C, that folder is deleted and the store is left as
  it was. A rename that is refused with PermissionError is retried up to five times. A .build-
  folder older than 24 hours (a crashed run) is removed at the start of the next snapshot. The change report is written after the snapshot is in place; if it fails the snapshot
  stands and the reason is returned in SnapshotResult.warnings and written to the store log.
  The source folder may not be inside a store.

Known limitations
-----------------
The folder is not frozen while it is read: files are read one at a time, and a file that changes
  between being scanned and being zipped is reported as a warning (see snapshot_writer.py), not
  prevented. Two snapshots of the same folder at the same moment do not corrupt each other but
  each reads the folder independently. Cancelling from the window is not supported.

Examples
--------
    from engine.settings import ArchiveSettings
    from engine.snapshot_builder import create_snapshot

    result = create_snapshot("C:/Lab/Notebooks", ArchiveSettings(archive_name="Notebooks"),
                             progress=print)
    print(result.export_dir, result.included_count, "files", result.warnings)
"""

from __future__ import annotations

import datetime
import os
import secrets
import shutil
import time
import zipfile
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path

from .app_info import (
    BUILD_DIR_PREFIX,
    DIFF_FILENAME,
    STALE_BUILD_SECONDS,
    STORE_LOG_FILENAME,
    ZIP_FILENAME,
)
from .change_report import build_diff_markdown, compare_snapshot_dirs
from .files import sha256_file, timestamp_now, write_text_atomic
from .folder_scanner import scan_folder, validate_root
from .project_context_import import (
    import_project_context_bundle,
    project_context_snapshot_dir,
)
from .settings import ArchiveSettings, SnapshotResult
from .snapshot_index import (
    latest_snapshot_before,
    store_root_for,
    unique_snapshot_folder,
    write_store_index,
)
from .snapshot_writer import (
    append_zip_generated_files,
    write_snapshot_outputs,
    write_zip_source_files,
)

ProgressCallback = Callable[[str], None]


def date_key_now() -> str:
    """
    Local date key.
    """
    return datetime.datetime.now().astimezone().strftime("%Y-%m-%d")


def time_slug_now() -> str:
    """
    Local time slug.
    """
    return datetime.datetime.now().astimezone().strftime("%H%M%S")


def append_store_log(source_root: Path, text: str) -> None:
    """
    Append to the ArchiveSnapshot store log.
    """
    store_root = store_root_for(source_root)
    store_root.mkdir(parents=True, exist_ok=True)
    log_path = store_root / STORE_LOG_FILENAME
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(text)
        if not text.endswith("\n"):
            handle.write("\n")


def collect_generated_files(outputs: dict[str, Path | None]) -> list[Path]:
    """
    Return existing generated files from an output map.
    """
    files: list[Path] = []
    for path in outputs.values():
        if path is not None and Path(path).exists():
            files.append(Path(path))
    return files


def project_context_generated_files(project_context_path: Path | None) -> list[Path]:
    """
    Return Project Context Helper files copied into the snapshot.
    """
    if project_context_path is None:
        return []
    if not project_context_path.exists() or not project_context_path.is_dir():
        return []
    return [path for path in sorted(project_context_path.iterdir()) if path.is_file()]


def remove_stale_builds(store_root: Path, now: float | None = None) -> None:
    """
    Delete hidden build folders left behind by a run that crashed.

    Only folders named with BUILD_DIR_PREFIX and untouched for STALE_BUILD_SECONDS are removed,
    so a snapshot that is being made right now is never disturbed.
    """
    current = time.time() if now is None else now
    try:
        entries = list(store_root.iterdir())
    except OSError:
        return
    for entry in entries:
        if not entry.name.startswith(BUILD_DIR_PREFIX) or not entry.is_dir() or entry.is_symlink():
            continue
        try:
            if current - entry.stat().st_mtime >= STALE_BUILD_SECONDS:
                shutil.rmtree(entry, ignore_errors=True)
        except OSError:
            continue


RENAME_ATTEMPTS = 5
RENAME_RETRY_SECONDS = 0.2


def _discard_empty_parents(final_dir: Path) -> None:
    """Remove the month and year folders made for a snapshot that was never placed, if empty."""
    for parent in (final_dir.parent, final_dir.parent.parent):
        try:
            parent.rmdir()
        except OSError:
            break


def _place_snapshot(build_dir: Path, source_root: Path, date_key: str, time_slug: str) -> Path:
    """
    Move a finished build folder to its dated name, picking the next free name if needed.

    A rename refused with PermissionError is retried a few times, because on Windows an indexer
    or antivirus scanning the new files can hold the folder for a moment. If the snapshot cannot be
    placed, the month and year folders made for it are removed again when they are empty.
    """
    final_dir = unique_snapshot_folder(source_root, date_key, time_slug)
    try:
        for _attempt in range(100):
            final_dir = unique_snapshot_folder(source_root, date_key, time_slug)
            final_dir.parent.mkdir(parents=True, exist_ok=True)
            for try_number in range(1, RENAME_ATTEMPTS + 1):
                try:
                    os.rename(build_dir, final_dir)
                    return final_dir
                except FileExistsError:
                    break
                except PermissionError:
                    if final_dir.exists() or try_number == RENAME_ATTEMPTS:
                        raise
                    time.sleep(RENAME_RETRY_SECONDS * try_number)
                except OSError:
                    if final_dir.exists():
                        break
                    raise
        raise RuntimeError("Could not find a free snapshot folder name.")
    except BaseException:
        _discard_empty_parents(final_dir)
        raise


def create_snapshot(
    source_root: str | Path,
    settings: ArchiveSettings | None = None,
    progress: ProgressCallback | None = None,
) -> SnapshotResult:
    """
    Create one archive snapshot.
    """
    say: ProgressCallback = progress or (lambda _message: None)
    root = validate_root(source_root)
    settings = settings or ArchiveSettings()
    settings.validate()

    store_root = store_root_for(root)
    store_root.mkdir(parents=True, exist_ok=True)
    remove_stale_builds(store_root)

    created = timestamp_now()
    date_key = date_key_now()
    time_slug = time_slug_now()

    build_dir = store_root / f"{BUILD_DIR_PREFIX}{secrets.token_hex(6)}"
    build_dir.mkdir()
    expected_final = unique_snapshot_folder(root, date_key, time_slug)

    warnings: list[str] = []
    try:
        project_context_bundle = None
        project_context_data = None
        if settings.include_project_context_bundle:
            project_context_bundle = import_project_context_bundle(
                source_root=root,
                snapshot_dir=build_dir,
                recorded_snapshot_dir=expected_final,
            )
            if project_context_bundle is not None:
                project_context_data = asdict(project_context_bundle)

        say("Scanning the folder...")
        scan = scan_folder(root, settings)

        zip_path = build_dir / ZIP_FILENAME
        archive: zipfile.ZipFile | None = None
        try:
            if settings.include_zip_snapshot:
                say("Writing the ZIP of archived files...")
                archive = zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, allowZip64=True)
                write_zip_source_files(archive, root, scan, settings)

            say("Writing the snapshot records...")
            outputs = write_snapshot_outputs(
                root=root,
                export_dir=build_dir,
                scan=scan,
                settings=settings,
                created=created,
                project_context=project_context_data,
            )
            if archive is not None:
                generated_files = collect_generated_files(outputs)
                generated_files.extend(
                    project_context_generated_files(project_context_snapshot_dir(build_dir))
                )
                append_zip_generated_files(archive, generated_files)
        finally:
            if archive is not None:
                archive.close()

        manifest_digest = ""
        manifest_in_build = outputs.get("manifest")
        if manifest_in_build is not None:
            manifest_digest, _size = sha256_file(manifest_in_build)

        say("Finishing the snapshot...")
        export_dir = _place_snapshot(build_dir, root, date_key, time_slug)
    except BaseException:
        shutil.rmtree(build_dir, ignore_errors=True)
        raise

    warnings.extend(scan.warnings)

    paths = {name: (export_dir / path.name if path is not None else None) for name, path in outputs.items()}
    project_context_path = (
        project_context_snapshot_dir(export_dir) if project_context_bundle is not None else None
    )

    diff_path: Path | None = None
    if settings.include_diff_report and paths.get("manifest") is not None:
        previous = latest_snapshot_before(root, export_dir)
        if previous is not None:
            try:
                diff = compare_snapshot_dirs(previous.snapshot_dir, export_dir)
                diff_path = export_dir / DIFF_FILENAME
                write_text_atomic(diff_path, build_diff_markdown(diff))
            except (OSError, ValueError) as error:
                diff_path = None
                warnings.append(
                    f"The change report could not be written ({type(error).__name__}: {error}); "
                    "the snapshot itself is complete."
                )

    write_store_index(root)

    project_context_log = "none"
    if project_context_bundle is not None:
        project_context_log = f"{project_context_bundle.file_count} files"
    warning_log = "".join(f"- Warning: {text}\n" for text in warnings)
    append_store_log(
        root,
        (
            f"\n## Snapshot Created - {created}\n\n"
            f"- Folder: `{root}`\n"
            f"- Snapshot: `{export_dir}`\n"
            f"- Included files: `{len(scan.included_records)}`\n"
            f"- Skipped files: `{len(scan.skipped_records)}`\n"
            f"- Included bytes: `{scan.total_included_bytes}`\n"
            f"- Project Context Helper bundle: `{project_context_log}`\n"
            f"- Manifest SHA-256: `{manifest_digest or 'not written'}`\n"
            f"{warning_log}"
        ),
    )
    say("Snapshot complete.")
    return SnapshotResult(
        export_dir=export_dir,
        summary_path=paths.get("summary"),
        manifest_path=paths.get("manifest"),
        hashes_path=paths.get("hashes"),
        tree_path=paths.get("tree"),
        settings_path=paths["settings"],
        zip_path=export_dir / ZIP_FILENAME if settings.include_zip_snapshot else None,
        diff_path=diff_path,
        project_context_path=project_context_path,
        included_count=len(scan.included_records),
        skipped_count=len(scan.skipped_records),
        total_included_bytes=scan.total_included_bytes,
        warnings=warnings,
        manifest_sha256=manifest_digest,
    )
