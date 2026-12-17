"""
File: engine/files.py

Purpose
-------
Hold the small file-system helpers the rest of the engine shares so each is written once: the
  local timestamp, streaming SHA-256, atomic text and JSON writes, symlink and junction
  detection, and the one rule for turning a relative path from a manifest into a path inside a
  folder.

Communication / relationships
-----------------------------
Used by folder_scanner.py (hashing, link detection), snapshot_writer.py (hashing while
  zipping), snapshot_builder.py, snapshot_index.py, project_context_import.py,
  integrity_check.py, snapshot_check.py, manifest.py, retention.py, schedule.py's callers, and
  automation/daily_snapshot_runner.py and ui/app_settings.py (atomic writes). It imports only
  the standard library.

Settings / parameters
---------------------
CHUNK_SIZE (1 MiB) is the read size for hashing and copying. safe_join(root, relative) takes a
  folder and the text of a relative path.

Edge cases
----------
safe_join accepts a forward slash or a backslash as the separator (manifests written on
  Windows hold backslashes) and returns None for an empty path, an absolute path, a drive letter, a NUL byte, or any
  .. component. It never touches the disk, so it cannot be fooled by a link that exists
  only on one machine. write_text_atomic writes a sibling temporary file, flushes it to disk,
  then replaces the target, so a reader never sees half a file and a failed write leaves the
  old file intact.

Known limitations
-----------------
safe_join checks the text of the path, not what the path points at on disk; callers that must
  not follow links also call is_link. Atomic replacement depends on the operating system
  making os.replace atomic within one folder, which holds on Windows and POSIX local disks but
  not necessarily on every network share.

Examples
--------
    from engine.files import safe_join, sha256_file

    safe_join(Path("/data/project"), "docs/a.txt")     # /data/project/docs/a.txt
    safe_join(Path("/data/project"), "../etc/passwd")  # None
    digest, size = sha256_file(Path("/data/project/docs/a.txt"))
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any

CHUNK_SIZE = 1024 * 1024


def timestamp_now() -> str:
    """Return the local time with its UTC offset, e.g. 2026-12-16 21:44:11 -0500."""
    return datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def sha256_file(path: Path) -> tuple[str, int]:
    """
    Return (hex SHA-256, number of bytes read) for a file.

    The byte count is what was actually hashed, which is the truth to record if the file
    changes size while it is being read. Raises OSError when the file cannot be read.
    """
    digest = hashlib.sha256()
    total = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
            total += len(chunk)
    return digest.hexdigest(), total


def is_link(path: Path) -> bool:
    """Return True for a symbolic link or, on Windows, a directory junction."""
    try:
        if path.is_symlink():
            return True
        junction = getattr(path, "is_junction", None)
        return bool(junction()) if junction is not None else False
    except OSError:
        return False


def write_text_atomic(path: Path, text: str, encoding: str = "utf-8") -> None:
    """Write text to path through a temporary sibling so readers never see a partial file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle_fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(handle_fd, "w", encoding=encoding, newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    except BaseException:
        try:
            temp_path.unlink()
        except OSError:
            pass
        raise


def write_json_atomic(path: Path, data: Any) -> None:
    """Write JSON (indented, UTF-8) to path atomically."""
    write_text_atomic(path, json.dumps(data, indent=2))


def safe_join(root: Path, relative: str) -> Path | None:
    """
    Return root joined with a relative path, or None if the text could leave root.

    Rejects empty paths, absolute paths, drive letters, NUL bytes, and any .. component.
    """
    if not isinstance(relative, str) or not relative or "\x00" in relative:
        return None
    normalized = relative.replace("\\", "/")
    if normalized.startswith("/") or (len(normalized) > 1 and normalized[1] == ":"):
        return None
    parts = [part for part in PurePosixPath(normalized).parts if part not in ("", ".")]
    if not parts or any(part == ".." for part in parts):
        return None
    return root.joinpath(*parts)


def normalize_relative(relative: str) -> str:
    """Return a manifest path with forward slashes, so Windows and POSIX manifests compare equal."""
    return relative.replace("\\", "/").strip("/")
