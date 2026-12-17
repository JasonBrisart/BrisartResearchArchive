"""
File: engine/settings.py

Purpose
-------
Define the data ArchiveSnapshot passes around: the settings for one snapshot, the record kept
  for each file included or skipped, the result of a scan and of a whole snapshot, a snapshot
  found in the store, and the saved window settings. It also owns the one conversion from the
  megabyte limits people type to the byte limits the engine uses.

Communication / relationships
-----------------------------
Imports DEFAULT_EXCLUDED_* from app_info.py. Imported by folder_scanner.py, snapshot_writer.py,
  snapshot_builder.py, snapshot_index.py, integrity_check.py, cli.py, automation/ and ui/.
  Holds no behaviour beyond validation and JSON conversion.

Settings / parameters
---------------------
ArchiveSettings.max_file_bytes (default 2,000,000,000) and max_total_bytes (default
  100,000,000,000) limit one file and the whole snapshot. The include_* flags choose which
  output files are written. excluded_dirs, excluded_files and excluded_suffixes start from the
  app_info defaults. megabytes_to_bytes(value, label) turns decimal megabytes (1 MB =
  1,000,000 bytes) into bytes.

Edge cases
----------
megabytes_to_bytes and ArchiveSettings.validate raise ValueError, naming the setting, for a
  limit that is not a number, is not finite, or is not above zero; a negative limit used to
  make every file look too large and a zero limit made an empty snapshot without saying why.
  ScanResult.warnings and SnapshotResult.warnings are plain strings for things that did not
  stop the snapshot but that a reader should know, such as a file that changed while it was
  being archived.

Known limitations
-----------------
Dataclasses use slots, so attributes cannot be added at run time. SkipRecord paths for whole
  skipped folders end with a path separator; there is no separate field marking them.

Examples
--------
    from engine.settings import ArchiveSettings, megabytes_to_bytes

    settings = ArchiveSettings(
        archive_name="Lab notebooks",
        max_file_bytes=megabytes_to_bytes("500", "Max file MB"),
    )
    settings.validate()
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .app_info import (
    DEFAULT_EXCLUDED_DIRS,
    DEFAULT_EXCLUDED_FILES,
    DEFAULT_EXCLUDED_SUFFIXES,
)


def megabytes_to_bytes(value: str | float | int, label: str = "Size limit") -> int:
    """
    Convert a decimal-megabyte setting to bytes, rejecting anything that is not a usable limit.

    Raises ValueError mentioning label for text that is not a number, for NaN or infinity, and
    for a value that is not greater than zero.
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a number.") from None
    if not math.isfinite(number):
        raise ValueError(f"{label} must be a finite number.")
    if number <= 0:
        raise ValueError(f"{label} must be greater than zero.")
    return max(1, int(number * 1_000_000))


@dataclass(slots=True)
class ArchiveSettings:
    """
    Settings used for one archive snapshot.
    """
    archive_name: str = ""
    archive_description: str = ""
    include_hashes: bool = True
    include_zip_snapshot: bool = True
    include_folder_tree: bool = True
    include_manifest: bool = True
    include_summary: bool = True
    include_diff_report: bool = True
    include_project_context_bundle: bool = True
    max_file_bytes: int = 2_000_000_000
    max_total_bytes: int = 100_000_000_000
    excluded_dirs: set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDED_DIRS))
    excluded_files: set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDED_FILES))
    excluded_suffixes: set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDED_SUFFIXES))

    def validate(self) -> None:
        """Raise ValueError if a size limit is not a positive whole number of bytes."""
        for label, value in (
            ("Max file size", self.max_file_bytes),
            ("Max total size", self.max_total_bytes),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{label} must be greater than zero.")

    def to_jsonable(self) -> dict[str, Any]:
        data = asdict(self)
        data["excluded_dirs"] = sorted(self.excluded_dirs)
        data["excluded_files"] = sorted(self.excluded_files)
        data["excluded_suffixes"] = sorted(self.excluded_suffixes)
        return data

    @classmethod
    def from_manifest(cls, manifest: dict[str, Any]) -> "ArchiveSettings":
        """
        Rebuild the scan rules a snapshot used from its manifest.

        Only the exclusion lists are read, so a later verification walks the source folder by
        the rules that were in force when the snapshot was made. Missing or malformed lists
        fall back to the current defaults.
        """
        settings = cls()
        recorded = manifest.get("settings") if isinstance(manifest, dict) else None
        if isinstance(recorded, dict):
            for name in ("excluded_dirs", "excluded_files", "excluded_suffixes"):
                value = recorded.get(name)
                if isinstance(value, list) and all(isinstance(item, str) for item in value):
                    setattr(settings, name, set(value))
        return settings


@dataclass(slots=True)
class FileRecord:
    """
    Metadata for a single file included in a snapshot.
    """
    relative_path: str
    size_bytes: int
    modified_time: str
    extension: str
    sha256: str | None = None


@dataclass(slots=True)
class SkipRecord:
    """
    Metadata for a file skipped during scanning.
    """
    relative_path: str
    reason: str
    size_bytes: int | None = None


@dataclass(slots=True)
class ScanResult:
    """
    Result of scanning a source folder.
    """
    included_paths: list[Path]
    included_records: list[FileRecord]
    skipped_records: list[SkipRecord]
    total_included_bytes: int
    warnings: list[str] = field(default_factory=list)


@dataclass(slots=True)
class SnapshotResult:
    """
    Result of building one complete dated snapshot.
    """
    export_dir: Path
    summary_path: Path | None
    manifest_path: Path | None
    hashes_path: Path | None
    tree_path: Path | None
    settings_path: Path
    zip_path: Path | None
    diff_path: Path | None
    project_context_path: Path | None
    included_count: int
    skipped_count: int
    total_included_bytes: int
    warnings: list[str] = field(default_factory=list)
    manifest_sha256: str = ""


@dataclass(slots=True)
class StoredSnapshot:
    """
    One snapshot entry discovered in the ArchiveSnapshot store.
    """
    date_key: str
    created: str
    snapshot_dir: Path
    manifest_path: Path
    archive_name: str
    included_count: int
    skipped_count: int
    included_bytes: int
    project_context_attached: bool = False
    project_context_file_count: int = 0
    project_context_dir: Path | None = None


@dataclass(slots=True)
class AppSettings:
    """
    Saved GUI application settings (last-used folder, options, daily mode).
    """
    selected_archive_folder: str = ""
    archive_name: str = ""
    archive_description: str = ""
    daily_mode_enabled: bool = False
    daily_run_hour: int = 2
    daily_run_minute: int = 0
    include_zip_snapshot: bool = True
    include_hashes: bool = True
    include_folder_tree: bool = True
    include_diff_report: bool = True
    include_project_context_bundle: bool = True
    max_file_mb: float = 2000
    max_total_mb: float = 100000

    def to_jsonable(self) -> dict[str, Any]:
        return asdict(self)
