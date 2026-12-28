"""
File: common/bundle_extract.py

Purpose
-------
Write the decrypted contents of a bundle back to disk without replacing,
following, or exposing anything. The Vault and the Biometrics tool both store
selected files and folders as one ZIP archive sealed in chunks; this module is
the single place that turns that archive back into files.

Public interface:
- class BundleExtractError(Exception) -- Raised when a bundle cannot be
  restored into the chosen folder. Nothing has been left behind when it is
  raised.
- extract_archive(zip_bytes, output_dir) -- Restore every file in a ZIP
  archive under ``output_dir`` and return
  ``{"output_dir": str, "files_restored": int}``.
- write_single_file(data, output_dir, filename) -- Restore one file of raw
  bytes as ``output_dir/filename`` under the same rules and return the same
  dict.

Rules every restore follows, checked for every entry before any byte is
written:

- An entry whose name is absolute, carries a drive, or contains ``..`` is
  refused (the archive was built by this tool, so such a name means it was
  not).
- On Windows, an entry whose name Windows cannot store safely is refused too:
  a character from ``<>:"|?*`` (a ``:`` would create an NTFS alternate data
  stream), a control character, a trailing dot or space, or a device name such
  as ``NUL`` or ``COM1``. ``zipfile.extractall()`` rewrote such names; this
  refuses the restore instead, so nothing is renamed behind the user's back.
- An entry whose target already exists is refused, so a restore never
  replaces a file the user has (KI-017).
- An entry whose path inside ``output_dir`` passes through an existing
  symbolic link or Windows junction is refused, so a restore never writes
  outside the folder the user chose.
- Each file is created exclusively (``O_EXCL``, plus ``O_NOFOLLOW`` where the
  platform has it) with owner-only permissions (``0o600``) on POSIX, and each
  folder the restore creates is ``0o700``.
- If anything fails after writing has begun, every file and folder this call
  created is removed again before the error is raised.

Communication / relationships
-----------------------------
Depends on (project modules): none.
Standard library: io, os, pathlib, zipfile.
Imported by:
- vault/store/bulk_file_service.py (``BulkFileService.restore_paths``)
- biometrics/engine/bulk_attachments.py (``restore_paths``)
Covered by tests: common/tests/test_bundle_extract.py,
vault/tests/test_bulk_file_service.py, biometrics/tests/test_bulk_attachments.py.

Settings / parameters
---------------------
- RESTORED_FILE_MODE = 0o600 -- Mode of every restored file on POSIX.
- RESTORED_FOLDER_MODE = 0o700 -- Mode of every folder a restore creates on
  POSIX. Folders that already exist keep their mode.
- COPY_BLOCK_BYTES = 1 MiB -- Size of each read from the archive while
  writing a file.
- _IS_WINDOWS -- ``os.name == "nt"``; selects the Windows name rules. Tests set
  it, or pass ``windows=`` to ``_safe_parts()``, to exercise them on any host.
- _WINDOWS_ILLEGAL_CHARACTERS / _WINDOWS_DEVICE_NAMES -- The characters and
  reserved names the Windows rules refuse.

Edge cases
----------
- extract_archive() raises BundleExtractError for bytes that are not a ZIP
  archive, for an unsafe entry name, for a target that already exists (the
  message lists up to five of them and the total), for a path that passes
  through a link, and (on Windows) for a name Windows cannot store safely.
  These are all raised before anything is written.
- extract_archive() raises BundleExtractError naming the file when writing
  fails partway (disk full, permission denied, a file appearing between the
  check and the write); everything written by the call is removed first.
- write_single_file() reduces ``filename`` to its last path component, so a
  stored name cannot point into another folder; an empty result is refused,
  and on Windows the name must pass the same rules as an archive entry.
- An archive with no file entries restores nothing and reports 0.
- ``output_dir`` itself is created if missing and may be a link the user
  chose; only paths below it are checked for links.

Known limitations
-----------------
- On Windows, a bundle made on another system that holds a name Windows cannot
  store (for example ``notes:v2.txt``) is refused as a whole and nothing is
  written; restore it on the system that made it. On other systems a ``:`` in
  a name is allowed; only a leading drive such as ``C:`` is refused.
- On Windows the POSIX modes do not apply; restored files take the ACLs of
  the folder they are written into (KI-020).
- The link check and the exclusive create close the ordinary cases, but a
  local attacker who can replace a folder with a link in the moment between
  the check and the write of a nested file is not fully excluded; restore into
  a folder other users cannot write to.
- A rollback removes the files and folders the call created; folders that
  existed before the restore are never removed.

Examples
--------
Run from the repository root.

::

    import io, tempfile, zipfile
    from common.bundle_extract import extract_archive

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("docs/a.txt", "hello")
    with tempfile.TemporaryDirectory() as folder:
        print(extract_archive(buffer.getvalue(), folder))
"""

import io
import os
import zipfile
from pathlib import Path, PurePosixPath

RESTORED_FILE_MODE = 0o600
RESTORED_FOLDER_MODE = 0o700
COPY_BLOCK_BYTES = 1024 * 1024

_IS_WINDOWS = os.name == "nt"
_WINDOWS_ILLEGAL_CHARACTERS = frozenset('<>:"|?*')
_WINDOWS_DEVICE_NAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{number}" for number in range(1, 10)}
    | {f"LPT{number}" for number in range(1, 10)}
)


class BundleExtractError(Exception):
    """Raised when a bundle cannot be restored into the chosen folder."""


def _is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(os.path, "isjunction", None)
    return bool(is_junction and is_junction(path))


def _windows_cannot_store(part: str) -> bool:
    if any(ch in _WINDOWS_ILLEGAL_CHARACTERS or ord(ch) < 32 for ch in part):
        return True
    if part[-1] in ". ":
        return True
    return part.split(".")[0].rstrip().upper() in _WINDOWS_DEVICE_NAMES


def _safe_parts(name: str, windows: bool = None) -> tuple:
    """Path components of an archive entry name, or BundleExtractError.

    ``windows`` defaults to the host (``_IS_WINDOWS``); tests pass it to check
    the Windows rules on any system.
    """
    if windows is None:
        windows = _IS_WINDOWS
    normalised = name.replace("\\", "/")
    pure = PurePosixPath(normalised)
    parts = tuple(part for part in pure.parts if part not in ("", "."))
    if (normalised.startswith("/") or not parts or ".." in parts
            or (len(parts[0]) >= 2 and parts[0][1] == ":" and parts[0][0].isalpha())):
        raise BundleExtractError(f"bundle entry {name!r} has an unsafe name.")
    if windows and any(_windows_cannot_store(part) for part in parts):
        raise BundleExtractError(
            f"bundle entry {name!r} has a name Windows cannot store safely; "
            f"nothing was restored."
        )
    return parts


def _check_target(output_dir: Path, parts: tuple) -> Path:
    """Refuse a target that exists or whose path runs through a link."""
    current = output_dir
    for part in parts[:-1]:
        current = current / part
        if _is_link(current):
            raise BundleExtractError(
                f"{current} is a link; a restore does not write through links."
            )
        if current.exists() and not current.is_dir():
            raise BundleExtractError(f"{current} exists and is not a folder.")
    return output_dir.joinpath(*parts)


def _create_exclusive(path: Path) -> int:
    flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_BINARY", 0))
    descriptor = os.open(str(path), flags, RESTORED_FILE_MODE)
    if os.name != "nt" and hasattr(os, "fchmod"):
        try:
            os.fchmod(descriptor, RESTORED_FILE_MODE)
        except OSError:
            pass
    return descriptor


def _make_folders(output_dir: Path, parts: tuple, created: list) -> None:
    current = output_dir
    for part in parts[:-1]:
        current = current / part
        if not current.exists():
            current.mkdir(mode=RESTORED_FOLDER_MODE)
            created.append(current)
        elif _is_link(current):
            raise BundleExtractError(
                f"{current} is a link; a restore does not write through links."
            )


def _rollback(files: list, folders: list) -> None:
    for path in reversed(files):
        try:
            path.unlink()
        except OSError:
            pass
    for path in reversed(folders):
        try:
            path.rmdir()
        except OSError:
            pass


def _write_all(output_dir: Path, items: list) -> int:
    """items: (parts, opener) pairs; opener() returns a readable binary stream."""
    files, folders = [], []
    try:
        for parts, opener in items:
            _make_folders(output_dir, parts, folders)
            target = output_dir.joinpath(*parts)
            try:
                descriptor = _create_exclusive(target)
            except FileExistsError as exc:
                raise BundleExtractError(f"{target} already exists.") from exc
            files.append(target)
            with os.fdopen(descriptor, "wb") as handle, opener() as source:
                while True:
                    block = source.read(COPY_BLOCK_BYTES)
                    if not block:
                        break
                    handle.write(block)
                handle.flush()
                os.fsync(handle.fileno())
    except BundleExtractError:
        _rollback(files, folders)
        raise
    except (OSError, zipfile.BadZipFile, EOFError) as exc:
        _rollback(files, folders)
        failed = files[-1] if files else output_dir
        raise BundleExtractError(f"could not write {failed}: {exc}") from exc
    return len(files)


def _prepare_output(output_dir) -> Path:
    output_dir = Path(output_dir)
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise BundleExtractError(f"could not create {output_dir}: {exc}") from exc
    if not output_dir.is_dir():
        raise BundleExtractError(f"{output_dir} is not a folder.")
    return output_dir


def _refuse_existing(targets: list) -> None:
    existing = [str(path) for path in targets if os.path.lexists(path)]
    if existing:
        shown = ", ".join(existing[:5])
        more = f" and {len(existing) - 5} more" if len(existing) > 5 else ""
        raise BundleExtractError(
            f"{len(existing)} file(s) to restore already exist: {shown}{more}. "
            f"Nothing was restored; choose an empty folder or move them first."
        )


def extract_archive(zip_bytes: bytes, output_dir) -> dict:
    """Restore every file in a ZIP archive under ``output_dir``."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(zip_bytes), "r")
    except zipfile.BadZipFile as exc:
        raise BundleExtractError("the bundle is not a folder archive.") from exc
    with archive:
        entries = [info for info in archive.infolist() if not info.is_dir()]
        planned = [(_safe_parts(info.filename), info) for info in entries]
        output_dir = _prepare_output(output_dir)
        targets = [_check_target(output_dir, parts) for parts, _ in planned]
        _refuse_existing(targets)
        items = [(parts, (lambda info=info: archive.open(info, "r")))
                 for parts, info in planned]
        count = _write_all(output_dir, items)
    return {"output_dir": str(output_dir), "files_restored": count}


def write_single_file(data: bytes, output_dir, filename: str) -> dict:
    """Restore raw bytes as one file ``output_dir/filename``."""
    name = PurePosixPath(str(filename).replace("\\", "/")).name
    if not name or name in (".", ".."):
        raise BundleExtractError(f"bundle name {filename!r} cannot be used as a file name.")
    parts = _safe_parts(name)
    output_dir = _prepare_output(output_dir)
    target = _check_target(output_dir, parts)
    _refuse_existing([target])
    count = _write_all(output_dir, [(parts, lambda: io.BytesIO(bytes(data)))])
    return {"output_dir": str(output_dir), "files_restored": count}
