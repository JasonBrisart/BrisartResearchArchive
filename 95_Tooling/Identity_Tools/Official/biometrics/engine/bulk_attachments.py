"""
File: biometrics/engine/bulk_attachments.py

Purpose
-------
Chunked, multi-path bulk file/folder/drive attachments on a biometrics identity
record -- the biometrics-side counterpart to
vault.store.bulk_file_service.BulkFileService. A large file, or a zip built
from an entire folder/drive, is split into fixed-size sealed chunk attachments
plus a manifest, and reassembled and verified on the way back out. Since the encryption migration
crypto.envelope seals payloads of any size, so chunking is no longer forced by
a size cap; it remains the stored bundle format and keeps each sealed
attachment a bounded size.

Public interface:
- class BulkAttachmentError(ValueError) -- Raised when a bulk attach/restore
  operation cannot proceed.
- attach_large_bytes(record, name, data, master_key,
  chunk_bytes=DEFAULT_CHUNK_BYTES) -- Attach bytes of ANY size under `name`,
  split into fixed-size sealed chunks. Returns the updated
  record (attach_bytes' same not-mutate-in-place contract).
- restore_large_bytes(record, name, master_key) -- Reassemble a (possibly
  chunked) attach_large_bytes()/attach_paths() bundle back into the exact
  original bytes, verifying the whole-content SHA-256 recorded in the manifest.
- attach_paths(record, name, paths, master_key,
  chunk_bytes=DEFAULT_CHUNK_BYTES) -- Attach any combination of
  files/folders/drive roots to this identity as ONE bundle under `name`,
  zipping them first (preserving relative structure) then chunking as needed.
  Returns (updated_record, report).
- restore_paths(record, name, master_key, output_dir) -- Reassemble an
  attach_paths() bundle and unzip it back into a real directory tree at
  `output_dir`.
- bundle_chunk_names(record, name) -- Every attachment named
  ``<name>.chunkN``.
- visible_attachment_names(filenames) -- The names an attachment list shows:
  each bundle once by its name, plain attachments as themselves.
- remove_bulk_attachment(record, name, master_key) -- Remove every chunk + the
  manifest for a bundle named `name`. Needs the real master_key to decrypt the
  manifest and discover which chunk attachment names belong to this bundle
  (attachment names alone don't reveal that -- they're just opaque dict keys on
  the record). If the manifest cannot be decrypted (wrong key, or it's already
  gone), this still removes whatever attachment literally matches
  "{name}.manifest" and reports that the chunks could not be automatically
  identified, rather than silently doing nothing or raising and blocking the
  caller from cleaning up at all.

Design notes:

Manifest + chunk model: attaching a bundle under `name` actually creates
several REAL attachments on the record (via the existing
biometrics.engine.attachments.attach_bytes, unmodified) named "{name}.manifest"
(a small JSON-shaped payload describing the chunk attachment names, order,
total size, and whole-content SHA-256) and "{name}.chunk0", "{name}.chunk1",
... in order. Nothing about an individual chunk attachment's own storage is
special -- it is a completely ordinary sealed attachment; only the manifest
naming convention ties them together.

Since biometrics attachments seal raw bytes (not JSON) via
crypto.envelope.seal_bytes/open_bytes, the manifest itself is stored as
UTF-8-encoded JSON bytes through the exact same attach_bytes/
extract_attachment_bytes path every other attachment uses -- there is no
separate "JSON attachment" concept here, keeping this module's storage shape
uniform with single-file attachments rather than introducing a second payload
format.

Communication / relationships
-----------------------------
Depends on (project modules):
- common.bundle_extract (common/bundle_extract.py)
- common.hashing (common/hashing.py)
- biometrics.engine.attachments (biometrics/engine/attachments.py)
Standard library: io, json, pathlib, re, zipfile.
Imported by:
- biometrics/app.py
- gui/tabs/tab_biometrics.py
Covered by tests: biometrics/tests/test_attachment_cleanup.py,
biometrics/tests/test_bulk_attachments.py,
biometrics/tests/test_bundle_restore.py, gui/tests/test_tab_biometrics.py.

Settings / parameters
---------------------
- DEFAULT_CHUNK_BYTES = 8 * 1024 * 1024
- _MANIFEST_SUFFIX = ".manifest"

Edge cases
----------
- _build_zip_from_paths() raises BulkAttachmentError: "path does not exist:
  {...}"
- attach_large_bytes() raises BulkAttachmentError: "data must be bytes."
- restore_large_bytes() raises BulkAttachmentError: "no bulk attachment bundle
  named {...}: {...}"
- restore_large_bytes() raises BulkAttachmentError: "manifest for {...} is
  corrupted: {...}"
- restore_large_bytes() raises BulkAttachmentError: "manifest for {...} is
  missing required fields."
- restore_large_bytes() raises BulkAttachmentError: "manifest chunk count does
  not match its chunk name list."
- restore_large_bytes() raises BulkAttachmentError: "a chunk is missing or
  unreadable: {...}"
- restore_large_bytes() raises BulkAttachmentError: "reassembled size {...}
  does not match manifest's recorded size {...} -- a chunk is missing or
  truncated."
- restore_large_bytes() raises BulkAttachmentError: "reassembled content for
  {...} failed its SHA-256 check -- the bundle is corrupted or was tampered
  with."
- attach_paths() raises BulkAttachmentError: "at least one path is required."
- attach_large_bytes(), attach_paths() raise BulkAttachmentError: "chunk_bytes
  must be a positive integer (got {...})." for zero, a negative value, a
  non-integer, or a bool; attach_paths() checks before it reads any file.
- attach_paths() raises BulkAttachmentError: "no readable files were found
  under the given path(s)."
- _build_zip_from_paths(): catches OSError and handles it in place; it does not
  propagate to the caller.
- _build_zip_from_paths(): catches ValueError and handles it in place; it does
  not propagate to the caller.
- remove_bulk_attachment(): catches (AttachmentError, UnicodeDecodeError,
  json.JSONDecodeError) and handles it in place; it does not propagate to the
  caller.
- restore_large_bytes(): translates (UnicodeDecodeError, json.JSONDecodeError)
  into BulkAttachmentError; other exceptions may still propagate.
- restore_large_bytes(): translates AttachmentError into BulkAttachmentError;
  other exceptions may still propagate.

Known limitations
-----------------
- chunk_bytes must be a positive integer; anything else raises
  BulkAttachmentError (KI-006, fixed in 1.10.3 as LTS-2028-COR-10). The upper
  bound is not checked here; `biometrics attach-paths` limits --chunk-mb to 15.
- Attaching a bundle under an existing name removes every <name>.chunkN the
  new manifest does not list, and remove_bulk_attachment() removes every
  <name>.chunkN as well as the manifest (KI-012, fixed in 1.3.15, 1.4.6, and
  1.10.6 as LTS-2028-1.3-COR-20). A plain attachment that a person named
  exactly <name>.chunkN is removed with the bundle <name>, because the two
  cannot be told apart.
- The archive for attach_paths() is built in memory and restore_paths() reads
  it from memory (LTS-2028-1.3-SEC-8); no plaintext ZIP is written to the
  system temporary folder. The whole archive was already held in memory;
  building it there adds a second copy for a moment while it is taken out of
  the buffer.
- Tracked in docs/KNOWN_ISSUES.md: KI-003: Bulk processing is constrained by
  throughput, memory, and temporary storage

Examples
--------
Call shapes only, not a runnable script: record, name, data, master_key, paths
stand for values the caller supplies.

::

    from biometrics.engine.bulk_attachments import (
        attach_large_bytes,
        restore_large_bytes,
        attach_paths,
    )
    attach_large_bytes(record, name, data, master_key)
    restore_large_bytes(record, name, master_key)
    attach_paths(record, name, paths, master_key)
"""

import io
import json
import re
import zipfile
from pathlib import Path

from common.bundle_extract import BundleExtractError, extract_archive, write_single_file
from common.hashing import sha256_bytes
from biometrics.engine.attachments import (
    AttachmentError, attach_bytes, extract_attachment_bytes, remove_identity_attachment,
)

DEFAULT_CHUNK_BYTES = 8 * 1024 * 1024
_MANIFEST_SUFFIX = ".manifest"
_CHUNK_NAME = re.compile(r"\.chunk[0-9]+")


def bundle_chunk_names(record: dict, name: str) -> list:
    """Every attachment of ``record`` named ``<name>.chunkN``: the chunk
    names a bundle called ``name`` uses, including any left over from an
    earlier, larger bundle of that name. Only this exact pattern counts, so
    ``notes.chunked.txt`` or another bundle's chunks never match."""
    prefix = f"{name}.chunk"
    found = []
    for filename in record.get("attachments", {}):
        if filename.startswith(prefix) and _CHUNK_NAME.fullmatch(filename[len(name):]):
            found.append(filename)
    return sorted(found)


def visible_attachment_names(filenames) -> list:
    """The attachment names a list for people should show, in the given
    order: a bundle as its name (``doc.manifest`` shows as ``doc``), every
    plain attachment as itself, and no internal ``<bundle>.chunkN`` entry of a
    bundle that has a manifest.

    Fix (2026-12-19, LTS-2028-1.3-COR-18, KI-007): the desktop list hid every
    name containing ``.chunk``, so a file such as ``notes.chunked.txt`` was
    stored but never shown. A name is hidden now only when it is
    ``<bundle>.chunkN`` and ``<bundle>.manifest`` exists."""
    names = list(filenames)
    bundles = {n[: -len(_MANIFEST_SUFFIX)] for n in names if n.endswith(_MANIFEST_SUFFIX)}
    shown = []
    for filename in names:
        index = filename.rfind(".chunk")
        if index > 0 and filename[:index] in bundles and _CHUNK_NAME.fullmatch(filename[index:]):
            continue
        if filename.endswith(_MANIFEST_SUFFIX):
            shown.append(filename[: -len(_MANIFEST_SUFFIX)])
        else:
            shown.append(filename)
    return shown


class BulkAttachmentError(ValueError):
    """Raised when a bulk attach/restore operation cannot proceed."""


def _validate_chunk_bytes(chunk_bytes) -> int:
    # Fix (2026-11-23, LTS-2028-COR-10, KI-006): chunk_bytes was never checked.
    # Zero escaped as a bare ValueError from range(); a negative value made
    # _iter_chunks() yield nothing, so a bundle was attached and reported as a
    # success with a manifest but no data chunks, and could never be restored.
    # A bool is refused because True would silently mean one-byte chunks.
    if isinstance(chunk_bytes, bool) or not isinstance(chunk_bytes, int) or chunk_bytes < 1:
        raise BulkAttachmentError(
            f"chunk_bytes must be a positive integer (got {chunk_bytes!r})."
        )
    return chunk_bytes


def _iter_chunks(data: bytes, chunk_size: int):
    for offset in range(0, len(data), chunk_size):
        yield data[offset:offset + chunk_size]


def _unique_arcname(candidate: str, used_names: set) -> str:
    """Return an archive entry name that does not collide with any name
    already in `used_names`, reserving whichever name is returned.

    Two selected files can share a bare filename (e.g. two folders each with
    their own "report.pdf"). Without disambiguation, zipfile writes both
    under the same entry with no error, and extractall() silently overwrites
    one on restore -- so a file would be lost with the bundle still reporting
    success. A colliding name is disambiguated by inserting " (2)", " (3)",
    etc. before the extension, the same convention a filesystem uses, so
    nothing is silently discarded and names stay readable after restore.

    (This helper is deliberately duplicated in
    vault.store.bulk_file_service rather than shared, so biometrics/ keeps no
    import dependency on vault/.)
    """
    # Fix (2026-12-25, LTS-2028-1.3-COR-24): names were compared exactly, so
    # "Report.txt" and "report.txt" from two selected folders were both
    # kept, and restoring on Windows or macOS (case-insensitive file
    # systems) put both in one file. Names are now compared casefolded.
    if candidate.casefold() not in used_names:
        used_names.add(candidate.casefold())
        return candidate
    candidate_path = Path(candidate)
    stem, suffix, parent = candidate_path.stem, candidate_path.suffix, candidate_path.parent
    counter = 2
    while True:
        disambiguated = str(parent / f"{stem} ({counter}){suffix}")
        if disambiguated.casefold() not in used_names:
            used_names.add(disambiguated.casefold())
            return disambiguated
        counter += 1


def _build_zip_from_paths(paths, zip_target) -> dict:
    """Zip every file under every given path into `zip_path`, preserving
    relative structure. Duplicated (not imported) from
    vault.store.bulk_file_service so biometrics/ has no import dependency on
    vault/. Every arcname is passed through `_unique_arcname()` so two source
    files that would map to the same entry name are disambiguated instead of
    silently colliding.
    """
    resolved_paths = [Path(p) for p in paths]
    for p in resolved_paths:
        if not p.exists():
            raise BulkAttachmentError(f"path does not exist: {p}")
    file_count = 0
    skipped = []
    used_names: set = set()
    with zipfile.ZipFile(zip_target, "w", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as archive:
        for root_path in resolved_paths:
            if root_path.is_file():
                arcname = _unique_arcname(root_path.name, used_names)
                try:
                    archive.write(root_path, arcname=arcname)
                    file_count += 1
                except OSError as exc:
                    skipped.append({"path": str(root_path), "reason": str(exc)})
                continue
            # Folder (or drive root, which is just a folder with no parent):
            # walk every file underneath it, preserving the relative structure
            # under a top-level folder named after the root itself, so
            # restoring multiple selected folders together never collides
            # their contents into one flat namespace.
            base_name = root_path.name or root_path.drive.rstrip(":\\/") or "root"
            for candidate in root_path.rglob("*"):
                if not candidate.is_file():
                    continue
                try:
                    relative = candidate.relative_to(root_path)
                except ValueError:
                    continue
                arcname = _unique_arcname(str(Path(base_name) / relative), used_names)
                try:
                    archive.write(candidate, arcname=arcname)
                    file_count += 1
                except OSError as exc:
                    skipped.append({"path": str(candidate), "reason": str(exc)})
    return {"file_count": file_count, "skipped": skipped}


def attach_large_bytes(record: dict, name: str, data: bytes, master_key: bytes,
                       chunk_bytes: int = DEFAULT_CHUNK_BYTES) -> dict:
    """Attach bytes of ANY size under `name`, split into fixed-size sealed
    chunks. Returns the updated record (attach_bytes'
    same not-mutate-in-place contract)."""
    _validate_chunk_bytes(chunk_bytes)
    if not isinstance(data, (bytes, bytearray)):
        raise BulkAttachmentError("data must be bytes.")
    data = bytes(data)
    whole_sha256 = sha256_bytes(data)
    chunk_names = []
    chunk_index = 0
    for chunk in _iter_chunks(data, chunk_bytes) if data else [b""]:
        chunk_name = f"{name}.chunk{chunk_index}"
        record = attach_bytes(record, chunk_name, chunk, master_key)
        chunk_names.append(chunk_name)
        chunk_index += 1
    manifest = {
        "chunk_names": chunk_names, "chunk_count": len(chunk_names),
        "total_size_bytes": len(data), "whole_sha256": whole_sha256, "chunk_bytes": chunk_bytes,
    }
    manifest_bytes = json.dumps(manifest, sort_keys=True).encode("utf-8")
    record = attach_bytes(record, f"{name}{_MANIFEST_SUFFIX}", manifest_bytes, master_key)
    # Fix (2026-12-19, LTS-2028-1.3-COR-20, KI-012): attaching a smaller bundle
    # under an existing name overwrote only the chunk names the new bundle
    # used, so the rest of the old bundle stayed in the record, sealed, after
    # the user had replaced it. Every <name>.chunkN the new manifest does not
    # list is removed once the new bundle is attached.
    for stale in bundle_chunk_names(record, name):
        if stale not in chunk_names:
            record = remove_identity_attachment(record, stale)
    return record


def restore_large_bytes(record: dict, name: str, master_key: bytes) -> bytes:
    """Reassemble a (possibly chunked) attach_large_bytes()/attach_paths()
    bundle back into the exact original bytes, verifying the whole-content
    SHA-256 recorded in the manifest."""
    try:
        manifest_bytes = extract_attachment_bytes(record, f"{name}{_MANIFEST_SUFFIX}", master_key)
    except AttachmentError as exc:
        raise BulkAttachmentError(f"no bulk attachment bundle named {name!r}: {exc}") from exc
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BulkAttachmentError(f"manifest for {name!r} is corrupted: {exc}") from exc
    required = {"chunk_names", "chunk_count", "total_size_bytes", "whole_sha256"}
    if not required.issubset(manifest):
        raise BulkAttachmentError(f"manifest for {name!r} is missing required fields.")
    if len(manifest["chunk_names"]) != manifest["chunk_count"]:
        raise BulkAttachmentError("manifest chunk count does not match its chunk name list.")
    # Wrap so a missing/deleted chunk is reported as a BulkAttachmentError
    # (this module's own failure type) rather than letting AttachmentError
    # escape uncaught, consistent with every other failure mode here.
    try:
        pieces = [extract_attachment_bytes(record, chunk_name, master_key)
                 for chunk_name in manifest["chunk_names"]]
    except AttachmentError as exc:
        raise BulkAttachmentError(f"a chunk is missing or unreadable: {exc}") from exc
    reassembled = b"".join(pieces)
    if len(reassembled) != manifest["total_size_bytes"]:
        raise BulkAttachmentError(
            f"reassembled size {len(reassembled)} does not match manifest's "
            f"recorded size {manifest['total_size_bytes']} -- a chunk is missing or truncated."
        )
    if sha256_bytes(reassembled) != manifest["whole_sha256"]:
        raise BulkAttachmentError(
            f"reassembled content for {name!r} failed its SHA-256 check -- "
            f"the bundle is corrupted or was tampered with."
        )
    return reassembled


def attach_paths(record: dict, name: str, paths, master_key: bytes,
                 chunk_bytes: int = DEFAULT_CHUNK_BYTES) -> tuple:
    """Attach any combination of files/folders/drive roots to this identity
    as ONE bundle under `name`, zipping them first (preserving relative
    structure) then chunking as needed. Returns (updated_record, report)."""
    if not paths:
        raise BulkAttachmentError("at least one path is required.")
    _validate_chunk_bytes(chunk_bytes)
    # Fix (2026-12-19, LTS-2028-1.3-SEC-8): built in memory instead of as a
    # plaintext ZIP file in the system temporary folder; see the same fix in
    # vault.store.bulk_file_service.upsert_paths().
    buffer = io.BytesIO()
    zip_report = _build_zip_from_paths(paths, buffer)
    if zip_report["file_count"] == 0:
        raise BulkAttachmentError("no readable files were found under the given path(s).")
    zip_bytes = buffer.getvalue()
    buffer.close()
    updated = attach_large_bytes(record, name, zip_bytes, master_key, chunk_bytes=chunk_bytes)
    report = {"files_bundled": zip_report["file_count"], "files_skipped": zip_report["skipped"],
             "total_size_bytes": len(zip_bytes)}
    return updated, report


def restore_paths(record: dict, name: str, master_key: bytes, output_dir) -> dict:
    """Reassemble a bundle into `output_dir`: an attach_paths() bundle is
    unzipped back into its directory tree, and a single large file stored by
    attach_large_bytes() is written as `output_dir/<name>`."""
    data = restore_large_bytes(record, name, master_key)
    # Fix (2026-12-19, LTS-2028-1.3-SEC-8): read from memory, not from a
    # decrypted restore.zip in the system temporary folder.
    # Fix (2026-12-25, LTS-2028-1.3-COR-22, LTS-2028-1.3-COR-23,
    # LTS-2028-1.3-SEC-10, LTS-2028-1.3-SEC-11): extractall() replaced files
    # that already existed (KI-017), left a partial tree when it failed
    # partway, wrote files with the umask default (KI-016), and followed a
    # link already inside the output folder. common.bundle_extract refuses
    # existing files and links before writing, creates each file
    # exclusively and owner-only, and removes what it wrote on failure.
    # Fix (2026-12-25, LTS-2028-1.3-COR-25): a single file larger than one
    # chunk, attached with `attach`, is also stored as a bundle, but it is not
    # a ZIP archive, so restoring it here (the desktop Extract action and
    # `restore-paths`) failed with an uncaught BadZipFile. It is now written
    # as one file named after the bundle.
    try:
        if zipfile.is_zipfile(io.BytesIO(data)):
            return extract_archive(data, output_dir)
        return write_single_file(data, output_dir, name)
    except BundleExtractError as exc:
        raise BulkAttachmentError(str(exc)) from exc


def remove_bulk_attachment(record: dict, name: str, master_key: bytes) -> dict:
    """Remove every chunk + the manifest for a bundle named `name`. Needs
    the real master_key to decrypt the manifest and discover which chunk
    attachment names belong to this bundle (attachment names alone don't
    reveal that -- they're just opaque dict keys on the record). If the
    manifest cannot be decrypted (wrong key, or it's already gone), this
    still removes whatever attachment literally matches
    "{name}.manifest" and reports that the chunks could not be
    automatically identified, rather than silently doing nothing or
    raising and blocking the caller from cleaning up at all.
    """
    # Fix (2026-12-19, LTS-2028-1.3-COR-20, KI-012): only the chunks the
    # current manifest listed were removed, so chunks left by an earlier,
    # larger bundle of the same name stayed in the record. Every
    # <name>.chunkN is removed as well, whether or not the manifest opens.
    for chunk_name in bundle_chunk_names(record, name):
        record = remove_identity_attachment(record, chunk_name)
    try:
        manifest_bytes = extract_attachment_bytes(record, f"{name}{_MANIFEST_SUFFIX}", master_key)
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        for chunk_name in manifest.get("chunk_names", []):
            record = remove_identity_attachment(record, chunk_name)
    except (AttachmentError, UnicodeDecodeError, json.JSONDecodeError):
        # Manifest could not be decrypted or parsed (wrong key, or it was
        # already removed) -- chunk names can't be identified in that case,
        # but the manifest attachment itself is still cleaned up below so the
        # caller is never left with no way to remove a bundle whose manifest
        # has become unreadable.
        pass
    return remove_identity_attachment(record, f"{name}{_MANIFEST_SUFFIX}")
