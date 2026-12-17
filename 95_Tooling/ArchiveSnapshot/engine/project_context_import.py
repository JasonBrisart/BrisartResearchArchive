"""
File: engine/project_context_import.py

Purpose
-------
Attach an already-made Project Context Helper bundle to a snapshot. The bundle's known files are
  copied from the SNAPSHOT_ACTIVE/PROJECT_CONTEXT_HELPER inbox inside the archived folder into
  the snapshot, checked against their sources, and indexed in PROJECT_CONTEXT_INDEX.json. The
  module also reads that index back to describe an attached bundle.

Communication / relationships
-----------------------------
Called by snapshot_builder.py (import_project_context_bundle), snapshot_index.py's callers and the
  calendar tab (project_context_display_text, ensure_project_context_active_dir,
  project_context_active_dir). Uses app_info.py names and files.py (sha256_file, is_link,
  timestamp_now, write_text_atomic). It does not generate Project Context Helper exports and does
  not import that tool.

Settings / parameters
---------------------
Only the files named in PROJECT_CONTEXT_KNOWN_FILES are imported, from exactly one folder:
  <archived folder>/SNAPSHOT_ACTIVE/PROJECT_CONTEXT_HELPER. import_project_context_bundle takes
  the source folder, the folder to copy into, and optionally the folder the snapshot will finally
  live in (recorded in the index, because a snapshot is built in a hidden folder first).

Edge cases
----------
No inbox or no known files returns None and the snapshot is made without a bundle. A known file
  that is a symbolic link is refused with an error naming it, because following it would copy
  something from outside the inbox. After each copy the copy is hashed and compared with its
  source; a mismatch raises, which discards the half-built snapshot. Copies keep the source's
  modification time but not its permissions, so a read-only source does not produce a
  read-only copy.

Known limitations
-----------------
The bundle is taken as it is: nothing checks that its files belong together or describe this
  folder. The helper version, profile and creation time come from PROJECT_MANIFEST.json and are
  empty when that file is missing or not valid JSON.

Examples
--------
    from engine.project_context_import import import_project_context_bundle

    bundle = import_project_context_bundle(source_root=root, snapshot_dir=build_dir)
    if bundle is not None:
        print(bundle.file_count, "Project Context Helper files attached")
"""

from __future__ import annotations

import json
import os
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .app_info import (
    PROJECT_CONTEXT_ACTIVE_DIRNAME,
    PROJECT_CONTEXT_ACTIVE_SUBDIRNAME,
    PROJECT_CONTEXT_DEST_DIRNAME,
    PROJECT_CONTEXT_INDEX_FILENAME,
    PROJECT_CONTEXT_KNOWN_FILES,
    PROJECT_CONTEXT_MANIFEST_FILENAME,
)
from .files import is_link, sha256_file, timestamp_now, write_json_atomic


@dataclass(slots=True)
class ProjectContextFile:
    """
    One imported Project Context Helper file.
    """

    relative_path: str
    size_bytes: int
    sha256: str


@dataclass(slots=True)
class ProjectContextBundle:
    """
    Metadata for a Project Context Helper bundle attached to a snapshot.
    """

    imported_at: str
    source_active_dir: str
    snapshot_project_context_dir: str
    file_count: int
    total_bytes: int
    files: list[ProjectContextFile]
    helper_created: str = ""
    helper_version: str = ""
    helper_root: str = ""
    helper_repository: str = ""
    helper_profile: str = ""
    manifest_summary: dict[str, Any] | None = None


def project_context_active_dir(source_root: Path) -> Path:
    """
    Return the active Project Context Helper inbox directory.

    Users place Project Context Helper export files here before creating
    an ArchiveSnapshot snapshot.
    """

    return source_root / PROJECT_CONTEXT_ACTIVE_DIRNAME / PROJECT_CONTEXT_ACTIVE_SUBDIRNAME


def project_context_snapshot_dir(snapshot_dir: Path) -> Path:
    """
    Return the destination folder inside a dated snapshot.
    """

    return snapshot_dir / PROJECT_CONTEXT_DEST_DIRNAME


def load_json_file(path: Path) -> dict[str, Any]:
    """
    Load a JSON object, returning an empty dict when the file is missing or not an object.
    """

    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def has_project_context_bundle(source_root: Path) -> bool:
    """
    Return True if the active inbox contains any Project Context Helper files.
    """

    active_dir = project_context_active_dir(source_root)
    if not active_dir.exists() or not active_dir.is_dir():
        return False

    for path in active_dir.iterdir():
        if path.is_file() and path.name in PROJECT_CONTEXT_KNOWN_FILES:
            return True

    return False


def ensure_project_context_active_dir(source_root: Path) -> Path:
    """
    Create the active inbox folder if it does not exist.
    """

    active_dir = project_context_active_dir(source_root)
    active_dir.mkdir(parents=True, exist_ok=True)
    return active_dir


def discover_project_context_files(active_dir: Path) -> list[Path]:
    """
    Discover known Project Context Helper files in the active inbox.

    The design is intentionally strict so ArchiveSnapshot does not become
    a generic importer. It imports the known Project Context Helper bundle.
    A known name that is a symbolic link raises OSError rather than being followed.
    """

    if not active_dir.exists() or not active_dir.is_dir():
        return []

    found: list[Path] = []
    for filename in sorted(PROJECT_CONTEXT_KNOWN_FILES):
        path = active_dir / filename
        if is_link(path):
            raise OSError(
                f"Refusing to import {path}: it is a symbolic link, and following it could "
                "copy a file from outside the Project Context Helper inbox."
            )
        if path.exists() and path.is_file():
            found.append(path)

    return found


def build_bundle_metadata(
    source_root: Path,
    snapshot_dir: Path,
    copied_files: list[ProjectContextFile],
    recorded_snapshot_dir: Path | None = None,
) -> ProjectContextBundle:
    """
    Build Project Context Helper bundle metadata.
    """

    active_dir = project_context_active_dir(source_root)
    destination_dir = project_context_snapshot_dir(snapshot_dir)
    recorded_dir = project_context_snapshot_dir(recorded_snapshot_dir or snapshot_dir)

    manifest_path = destination_dir / PROJECT_CONTEXT_MANIFEST_FILENAME
    manifest = load_json_file(manifest_path)

    settings = manifest.get("settings", {}) if isinstance(manifest.get("settings"), dict) else {}

    total_bytes = sum(item.size_bytes for item in copied_files)

    return ProjectContextBundle(
        imported_at=timestamp_now(),
        source_active_dir=str(active_dir),
        snapshot_project_context_dir=str(recorded_dir),
        file_count=len(copied_files),
        total_bytes=total_bytes,
        files=copied_files,
        helper_created=str(manifest.get("created", "")),
        helper_version=str(manifest.get("version", "")),
        helper_root=str(manifest.get("root", "")),
        helper_repository=str(manifest.get("repository_name", "")),
        helper_profile=str(settings.get("profile", "")),
        manifest_summary=manifest.get("summary") if isinstance(manifest.get("summary"), dict) else {},
    )


def import_project_context_bundle(
    source_root: Path,
    snapshot_dir: Path,
    recorded_snapshot_dir: Path | None = None,
) -> ProjectContextBundle | None:
    """
    Import Project Context Helper files into a snapshot.

    Returns None if no active bundle exists. Each copy is hashed and compared with its source;
    a difference raises OSError.
    """

    active_dir = project_context_active_dir(source_root)
    files = discover_project_context_files(active_dir)

    if not files:
        return None

    destination_dir = project_context_snapshot_dir(snapshot_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)

    copied: list[ProjectContextFile] = []

    for source_path in files:
        destination_path = destination_dir / source_path.name
        source_digest, _source_size = sha256_file(source_path)
        shutil.copyfile(source_path, destination_path)
        try:
            stat = source_path.stat()
            os.utime(destination_path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        except OSError:
            pass
        digest, size = sha256_file(destination_path)
        if digest != source_digest:
            raise OSError(
                f"{source_path.name} changed while it was being copied into the snapshot. "
                "Finish writing the Project Context Helper export and try again."
            )

        copied.append(
            ProjectContextFile(
                relative_path=source_path.name,
                size_bytes=size,
                sha256=digest,
            )
        )

    bundle = build_bundle_metadata(
        source_root=source_root,
        snapshot_dir=snapshot_dir,
        copied_files=copied,
        recorded_snapshot_dir=recorded_snapshot_dir,
    )

    write_json_atomic(destination_dir / PROJECT_CONTEXT_INDEX_FILENAME, asdict(bundle))

    return bundle


def load_project_context_index(snapshot_dir: Path) -> dict[str, Any]:
    """
    Load Project Context Helper index from a snapshot.
    """

    index_path = project_context_snapshot_dir(snapshot_dir) / PROJECT_CONTEXT_INDEX_FILENAME
    return load_json_file(index_path)


def project_context_display_text(snapshot_dir: Path) -> str:
    """
    Build readable calendar detail text for an attached Project Context bundle.
    """

    data = load_project_context_index(snapshot_dir)
    if not data:
        return "Project Context: none"

    lines: list[str] = []
    lines.append("Project Context Helper bundle: attached")
    lines.append(f"Imported: {data.get('imported_at', '')}")
    lines.append(f"Files: {data.get('file_count', 0)}")
    lines.append(f"Helper version: {data.get('helper_version', '')}")
    lines.append(f"Helper profile: {data.get('helper_profile', '')}")

    helper_created = data.get("helper_created", "")
    if helper_created:
        lines.append(f"Helper export created: {helper_created}")

    helper_root = data.get("helper_root", "")
    if helper_root:
        lines.append(f"Helper root: {helper_root}")

    files = data.get("files", [])
    if files:
        lines.append("")
        lines.append("Imported files:")
        for item in files:
            if isinstance(item, dict):
                lines.append(f"- {item.get('relative_path', '')}")

    return "\n".join(lines)
