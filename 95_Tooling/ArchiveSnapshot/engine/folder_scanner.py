"""
File: engine/folder_scanner.py

Purpose
-------
Walk a source folder and decide, file by file, what goes into a snapshot: apply the exclusion
  rules and size limits, never follow symbolic links, hash what is included, and draw the
  readable folder tree. It produces the ScanResult every snapshot is built from.

Communication / relationships
-----------------------------
Called by snapshot_builder.py (scan_folder, validate_root), snapshot_writer.py
  (build_folder_tree) and integrity_check.py (iter_source_files, exclusion_reason, to find files
  that appeared after a snapshot). Reads ArchiveSettings, FileRecord, SkipRecord and ScanResult
  from settings.py and the hashing and link helpers from files.py. It writes nothing.

Settings / parameters
---------------------
ArchiveSettings supplies excluded_dirs, excluded_files, excluded_suffixes, max_file_bytes,
  max_total_bytes and include_hashes. TREE_MAX_DEPTH (100) stops the folder tree from
  descending without limit.

Edge cases
----------
An excluded folder is not entered at all: it is recorded as one skipped entry whose path ends
  with a separator (for example node_modules/), instead of one entry per file inside it.
  Symbolic links and Windows junctions are never followed, so a link cannot pull a file from
  outside the folder into the snapshot or send the walk around in a circle; each is skipped as
  symlink or symlink_directory. A file that cannot be read for hashing is skipped as
  unreadable:<error name>, never listed without a hash in a snapshot that promises hashes. If a
  file's size changes while it is being hashed, the size that was hashed is recorded. A folder
  that cannot be listed is skipped as unreadable_directory. Excluded folder names apply to
  folders only: a file that happens to be named build is included.

Known limitations
-----------------
Files are read once at scan time and again if a ZIP is written; snapshot_writer.py checks
  that the two reads agree and warns when they do not. Special files (devices, sockets) are
  not files and are ignored. Hard links are archived as separate files.

Examples
--------
    from engine.folder_scanner import scan_folder, validate_root
    from engine.settings import ArchiveSettings

    root = validate_root("C:/Lab/Notebooks")
    scan = scan_folder(root, ArchiveSettings())
    print(len(scan.included_records), "files,", len(scan.skipped_records), "skipped")
"""

from __future__ import annotations

import datetime
import os
from pathlib import Path

from .app_info import STORE_DIRNAME
from .files import is_link, sha256_file
from .settings import ArchiveSettings, FileRecord, ScanResult, SkipRecord

TREE_MAX_DEPTH = 100


def validate_root(path_value: str | Path) -> Path:
    """
    Resolve and validate an archive source folder.
    """

    root = Path(path_value).expanduser().resolve()

    if not root.exists():
        raise FileNotFoundError(f"Archive source folder does not exist: {root}")

    if not root.is_dir():
        raise NotADirectoryError(f"Archive source path is not a folder: {root}")

    if STORE_DIRNAME in root.parts:
        raise ValueError(
            f"Archive source folder is inside an {STORE_DIRNAME} store, which holds "
            f"snapshots rather than source files: {root}"
        )

    return root


def relative_string(path: Path, root: Path) -> str:
    """
    Return a safe relative path string.
    """

    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def safe_size(path: Path) -> int | None:
    """
    Return file size, or None if unavailable.
    """

    try:
        return path.stat().st_size
    except OSError:
        return None


def modified_time(path: Path) -> str:
    """
    Return file modified time as a readable timestamp.
    """

    try:
        value = datetime.datetime.fromtimestamp(path.stat().st_mtime).astimezone()
        return value.strftime("%Y-%m-%d %H:%M:%S %z")
    except (OSError, OverflowError, ValueError):
        return ""


def exclusion_reason(
    path: Path,
    root: Path,
    settings: ArchiveSettings,
    is_dir: bool | None = None,
) -> str | None:
    """
    Return a reason string if the path should be excluded, otherwise None.

    Folder names are matched against every folder on the way to the path (and against the
    path itself when it is a folder); file names and suffixes are matched against files.
    """

    try:
        relative_parts = path.relative_to(root).parts
    except ValueError:
        return "outside_root"

    if not relative_parts:
        return None

    if is_dir is None:
        is_dir = path.is_dir()

    folder_parts = relative_parts if is_dir else relative_parts[:-1]
    for part in folder_parts:
        if part in settings.excluded_dirs:
            return f"excluded_directory:{part}"

    if is_dir:
        return None

    if path.name in settings.excluded_files:
        return f"excluded_file:{path.name}"

    suffix = path.suffix.lower()
    if suffix in settings.excluded_suffixes:
        return f"excluded_suffix:{suffix}"

    return None


def iter_source_files(
    root: Path,
    settings: ArchiveSettings,
) -> tuple[list[Path], list[SkipRecord]]:
    """
    List the files under root that are candidates for a snapshot, and the entries skipped on
    the way.

    Excluded folders and links are pruned without being entered. The files come back in path
    order. Nothing here applies file-level exclusions or size limits; should_include_file does.
    """

    files: list[Path] = []
    skipped: list[SkipRecord] = []

    def note_error(error: OSError) -> None:
        name = getattr(error, "filename", None)
        relative = relative_string(Path(name), root) if name else ""
        skipped.append(
            SkipRecord(
                relative_path=relative + os.sep if relative else "",
                reason="unreadable_directory",
            )
        )

    for current, dirnames, filenames in os.walk(root, followlinks=False, onerror=note_error):
        directory = Path(current)
        kept: list[str] = []
        for name in sorted(dirnames):
            child = directory / name
            relative = relative_string(child, root) + os.sep
            if is_link(child):
                skipped.append(SkipRecord(relative_path=relative, reason="symlink_directory"))
            elif name in settings.excluded_dirs:
                skipped.append(
                    SkipRecord(relative_path=relative, reason=f"excluded_directory:{name}")
                )
            else:
                kept.append(name)
        dirnames[:] = kept
        files.extend(directory / name for name in filenames)

    return sorted(files), skipped


def should_include_file(
    path: Path,
    root: Path,
    settings: ArchiveSettings,
    current_total_bytes: int,
) -> tuple[bool, SkipRecord | None]:
    """
    Decide whether a file should be included in the scan.
    """

    relative_path = relative_string(path, root)

    if is_link(path):
        return False, SkipRecord(relative_path=relative_path, reason="symlink", size_bytes=None)

    if not path.is_file():
        return False, None

    reason = exclusion_reason(path, root, settings, is_dir=False)
    if reason:
        return False, SkipRecord(
            relative_path=relative_path,
            reason=reason,
            size_bytes=safe_size(path),
        )

    size = safe_size(path)
    if size is None:
        return False, SkipRecord(
            relative_path=relative_path,
            reason="size_unavailable",
            size_bytes=None,
        )

    if size > settings.max_file_bytes:
        return False, SkipRecord(
            relative_path=relative_path,
            reason="file_too_large",
            size_bytes=size,
        )

    if current_total_bytes + size > settings.max_total_bytes:
        return False, SkipRecord(
            relative_path=relative_path,
            reason="total_size_limit",
            size_bytes=size,
        )

    return True, None


def scan_folder(root: Path, settings: ArchiveSettings) -> ScanResult:
    """
    Scan the source folder and build a ScanResult.
    """

    candidates, skipped_records = iter_source_files(root, settings)
    included_paths: list[Path] = []
    included_records: list[FileRecord] = []
    total_bytes = 0

    for path in candidates:
        include, skip = should_include_file(
            path=path,
            root=root,
            settings=settings,
            current_total_bytes=total_bytes,
        )

        if skip is not None:
            skipped_records.append(skip)
            continue

        if not include:
            continue

        size = safe_size(path)
        if size is None:
            skipped_records.append(
                SkipRecord(
                    relative_path=relative_string(path, root),
                    reason="size_unavailable",
                    size_bytes=None,
                )
            )
            continue

        checksum: str | None = None
        if settings.include_hashes:
            try:
                checksum, hashed_size = sha256_file(path)
            except OSError as error:
                skipped_records.append(
                    SkipRecord(
                        relative_path=relative_string(path, root),
                        reason=f"unreadable:{type(error).__name__}",
                        size_bytes=size,
                    )
                )
                continue
            size = hashed_size
            if would_exceed_total(total_bytes, size, settings):
                skipped_records.append(
                    SkipRecord(
                        relative_path=relative_string(path, root),
                        reason="total_size_limit",
                        size_bytes=size,
                    )
                )
                continue

        included_paths.append(path)
        included_records.append(
            FileRecord(
                relative_path=relative_string(path, root),
                size_bytes=size,
                modified_time=modified_time(path),
                extension=path.suffix.lower() or path.name.lower(),
                sha256=checksum,
            )
        )
        total_bytes += size

    return ScanResult(
        included_paths=included_paths,
        included_records=included_records,
        skipped_records=skipped_records,
        total_included_bytes=total_bytes,
    )


def would_exceed_total(total_bytes: int, size: int, settings: ArchiveSettings) -> bool:
    """
    Return True if adding size would pass the total limit (used after a hash re-measures a file).
    """

    return total_bytes + size > settings.max_total_bytes


def build_folder_tree(root: Path, settings: ArchiveSettings) -> str:
    """
    Build a readable folder tree, honoring the same exclusion rules as the scan.

    Linked folders are listed but not entered, and the tree stops at TREE_MAX_DEPTH levels.
    """

    lines: list[str] = [root.name + "/"]

    def walk(directory: Path, prefix: str = "", depth: int = 0) -> None:
        try:
            entries = sorted(
                [
                    entry
                    for entry in directory.iterdir()
                    if not exclusion_reason(entry, root, settings)
                ],
                key=lambda item: (not item.is_dir(), item.name.lower()),
            )
        except OSError:
            return

        for index, entry in enumerate(entries):
            is_last = index == len(entries) - 1
            connector = "└── " if is_last else "├── "
            linked = is_link(entry)
            is_folder = entry.is_dir()
            label = entry.name + "/" if is_folder else entry.name
            if linked:
                label += " -> (link, not followed)"
            lines.append(prefix + connector + label)

            if is_folder and not linked:
                extension = "    " if is_last else "│   "
                if depth + 1 >= TREE_MAX_DEPTH:
                    lines.append(prefix + extension + "└── ... (depth limit reached)")
                else:
                    walk(entry, prefix + extension, depth + 1)

    walk(root)
    return "\n".join(lines)
