"""
File: export/scan.py

Purpose
-------
Decide which project files go into an export and read each of them exactly once: walk the
  project, classify every entry as a candidate or a skip with a reason, apply per-file and
  total byte budgets, capture the selected files on a thread pool, enforce source
  completeness, and render the folder tree. Owns the records describing that result
  (FileRecord, SkipRecord, ScanResult).

Communication / relationships
-----------------------------
Imports application/identity.py (INTERNAL_NAME_PREFIX, CONTEXT_FILENAME, is_context_part_filename,
  is_export_output_name), export/events.py (Progress, checkpoint), and
  export/settings.py (ScanSettings, resolve_workers, and the BCC result constants), and
  export/memory.py (MemoryGuard, for type annotations and capture sizing). Imported by export/pipeline.py
  (collect_included_files, ScanResult), export/render.py (records, build_tree, visible_name,
  SOURCE_COMPLETENESS_FAILURE_REASONS), export/archives.py (Exclusions, visible_name), and
  export/snapshot.py (ScanResult).

Settings / parameters
---------------------
Reads the extension and exclusion sets, both byte limits, the hash and line-count toggles,
  require_complete_source, and workers from ScanSettings. The thread count is
  resolve_workers(settings.workers), cut further by guard.capture_threads when a MemoryGuard is
  passed and the threads' file buffers would not fit in the memory limit, and is returned as
  ScanResult.workers_used. Files are captured in batches of four times that count; the guard is
  checked before each batch, and once it has throttled, batches are one file. With a spool_dir, each capture thread
  writes its bytes to spool_dir/<relative path> itself (so disk writes run in parallel)
  and they are listed in captured_paths; without one, they are discarded.
  Discovery and the folder tree use os.scandir with the exclusion sets lowercased once per
  scan (Exclusions); line counts use count_lines, which skips decoding unless the bytes
  contain a line break other than \\n. Each captured file is checked with is_binary (a NUL byte,
  or more than a tenth undecodable UTF-8, in its first BINARY_SAMPLE_BYTES, 8192): a binary file
  (an .exe, an image under an included extension) is marked FileRecord.binary and gets no line
  count; its bytes and hash are kept like any other file's.

Folders are matched against the excluded folders list only; the file and suffix lists apply to
  files (before v4.8.0 a folder named like an excluded file or suffix, such as cache.db, was
  dropped whole without failing completeness). While PROJECT_CONTEXT.md is an excluded file, its
  continuation names (PROJECT_CONTEXT_2.md, ...) are too. The output folder is entered like any
  folder; inside it, what this tool wrote (is_export_output_name) is skipped as
  export_output_directory, one record per entry, so project files kept there are exported.
  Discovery, the folder tree, and make_folders keep their own lists instead of recursing, so
  folder depth is limited by the file system, not by Python's recursion limit. build_tree lists a
  symlinked folder as "name/ (symlink, not followed)" and never enters it. visible_name writes
  every control and bidirectional character in a name as \\uXXXX (line breaks as \\n and \\r),
  and the renderer and archive tree pass names through it.

Six skip reasons fail completeness: file_too_large, total_size_limit, size_unavailable,
  read_unavailable, source_changed, directory_unavailable. Intentional skips do not:
  excluded_directory/file/suffix, extension_not_included, symlink_not_followed,
  not_a_regular_file, export_output_directory, internal_tool_file.

Brisart Custom Code results: build/ is an excluded folder, but when the root is a BCC repository
  (is_bcc_repository: cli.bcc and a seed folder) the files directly in build/ and in the newest
  build/output/runs/<run>/ (bcc_result_folders) are read when their extension is in
  BCC_RESULT_FILE_EXTENSIONS (.out, .err, .txt, .bccdoc) and is an included extension, and only
  when .out or .err is included, so the archive profile exports what `bcc verify` wrote for each
  test and the standard profile reads nothing from build/. Nothing else in build/ is read,
  and no other folder is entered. build_tree lists those files after the tree.

Edge cases
----------
Budgets apply in sorted path order, so the worker count never changes which files are
  included. A file exactly at the limit fits. After the total budget is hit, smaller files
  later in order can still fit. A file whose size changed between discovery and capture is
  skipped as source_changed, and so is a name that is no longer a regular file when it is
  captured, or whose opened file is not the one an lstat just before saw (_same_file compares
  device and file id). O_NOFOLLOW already refuses a link at open on POSIX; the identity check
  is what refuses one on Windows, where os.open follows links. A file that cannot be copied into the staging folder (for
  example a path too long for Windows once the staging prefix is added) is skipped as
  read_unavailable, so archive mode names it instead of aborting with a bare OS error. Each
  staged copy gets the original file's modification time, which the ZIP then records.
  Compound include-extensions such as .env.example and compound exclude-suffixes such as
  .min.js match by filename ending, because a file's last suffix (.js) can never equal them.
  Extension, suffix, folder, and file exclusions all compare case-insensitively. With
  required completeness, a blocking skip raises ValueError listing every blocked file, both
  before and after capture.

Known limitations
-----------------
Completeness covers configured eligible files, not the whole repository. Files are read at
  slightly different moments, so an export is not an atomic snapshot. The folder tree comes
  from a separate walk that applies exclusions only, so it can show files that are absent
  from the index; the BCC results it lists after the tree are the exception. A result file over
  max_file_bytes is skipped as file_too_large and, like any eligible file, fails a required
  completeness check. Only the newest run folder is read, by name. Capture holds at most four buffers per thread, each up to max_file_bytes + 1.
  The export output folder is recognised by comparing normalised real paths, which assumes
  the walk never passes through a symlink (it never follows one).

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from export.settings import settings_for_profile
    from export.scan import collect_included_files, build_tree

    root = Path("/path/to/project").resolve()
    settings = settings_for_profile("archive")
    scan = collect_included_files(root, settings)
    print(len(scan.included_records), scan.workers_used)
    print(build_tree(root, settings))
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from threading import Event
from typing import Callable
import hashlib
import os
import stat

from application.identity import CONTEXT_FILENAME, INTERNAL_NAME_PREFIX, is_context_part_filename, is_export_output_name
from export.events import Progress, checkpoint
from export.memory import MemoryGuard
from export.settings import (
    BCC_RESULT_EXTENSIONS, BCC_RESULT_FILE_EXTENSIONS, BCC_RESULT_FOLDER, BCC_RESULT_RUNS, ScanSettings, resolve_workers,
)

SKIP_EXTENSION_NOT_INCLUDED = "extension_not_included"
SKIP_FILE_TOO_LARGE = "file_too_large"
SKIP_TOTAL_SIZE_LIMIT = "total_size_limit"
SKIP_SIZE_UNAVAILABLE = "size_unavailable"
SKIP_READ_UNAVAILABLE = "read_unavailable"
SKIP_SOURCE_CHANGED = "source_changed"
SKIP_DIRECTORY_UNAVAILABLE = "directory_unavailable"
SKIP_SYMLINK = "symlink_not_followed"
SKIP_SPECIAL_FILE = "not_a_regular_file"
SKIP_EXPORT_OUTPUT = "export_output_directory"
SKIP_INTERNAL = "internal_tool_file"

SOURCE_COMPLETENESS_FAILURE_REASONS = {
    SKIP_FILE_TOO_LARGE, SKIP_TOTAL_SIZE_LIMIT, SKIP_SIZE_UNAVAILABLE, SKIP_READ_UNAVAILABLE,
    SKIP_SOURCE_CHANGED, SKIP_DIRECTORY_UNAVAILABLE,
}


@dataclass(frozen=True, slots=True)
class FileRecord:
    relative_path: str
    size_bytes: int
    extension: str
    sha256: str | None = None
    line_count: int | None = None
    # A NUL byte or mostly undecodable bytes in the first BINARY_SAMPLE_BYTES (a program, an image): the
    # context file lists it without contents and with no line count; the ZIP and hash keep its exact bytes.
    binary: bool = False


@dataclass(frozen=True, slots=True)
class SkipRecord:
    relative_path: str
    reason: str
    size_bytes: int | None = None


@dataclass(frozen=True, slots=True)
class ScanResult:
    included_paths: tuple[Path, ...]
    included_records: tuple[FileRecord, ...]
    skipped_records: tuple[SkipRecord, ...]
    total_included_bytes: int
    captured_paths: tuple[Path, ...] = ()
    workers_used: int = 1


# os.open refuses to follow a final symlink where the platform supports it (POSIX); a module name so tests
# can switch it off and exercise the identity check that also protects Windows.
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)


@dataclass(frozen=True, slots=True)
class FileMeta:
    path: Path
    relative_path: str
    size_bytes: int | None
    suffix: str
    name_lower: str


# Characters that must never reach the export as themselves in a name: C0 and C1 controls (a terminal or
# editor acts on them) and the Unicode bidirectional controls, which reorder how the rest of a line is shown,
# so a file named "invoice\u202excod.exe" would read as "invoiceexe.docx" (the Trojan Source technique).
_HIDDEN_CHARACTERS = frozenset(
    [chr(code) for code in range(0x20) if code not in (0x0A, 0x0D)] + [chr(0x7F)] + [chr(code) for code in range(0x80, 0xA0)]
    + ["\u200e", "\u200f", "\u061c"] + [chr(code) for code in range(0x202A, 0x202F)] + [chr(code) for code in range(0x2066, 0x206A)]
)


def visible_name(name: str) -> str:
    """
    A file, folder, or archive member name as it may appear in an export: every control or bidirectional
    character is written as \\uXXXX, and line breaks as \\n and \\r, so a name can neither forge a line nor
    make the text around it read differently from what it is. Every other character is kept.
    """
    if name.isascii() and name.isprintable():
        return name
    out = []
    for char in name:
        if char == "\n":
            out.append("\\n")
        elif char == "\r":
            out.append("\\r")
        elif char in _HIDDEN_CHARACTERS:
            out.append(f"\\u{ord(char):04x}")
        else:
            out.append(char)
    return "".join(out)


def name_suffix(name: str) -> str:
    """Lowercased final suffix with pathlib's rule: '.gitignore' and 'foo.' have none."""
    index = name.rfind(".")
    return name[index:].lower() if 0 < index < len(name) - 1 else ""


class Exclusions:
    """
    The exclusion sets lowercased once per scan. Names compare case-insensitively,
    like suffixes, because Windows treats Build and build as the same folder. Callers
    walk top-down and never enter an excluded folder, so only an entry's own name is
    checked; a file literally named build is never mistaken for a folder.
    """

    __slots__ = ("dirs", "files", "suffixes", "compound_suffixes", "extensions", "compound_extensions", "context_parts")

    def __init__(self, settings: ScanSettings) -> None:
        self.dirs = frozenset(d.lower() for d in settings.exclude_dirs)
        self.files = frozenset(f.lower() for f in settings.exclude_files)
        # While PROJECT_CONTEXT.md is excluded, so are its continuation files (PROJECT_CONTEXT_2.md, ...).
        self.context_parts = CONTEXT_FILENAME.lower() in self.files
        self.suffixes = frozenset(s.lower() for s in settings.exclude_suffixes)
        self.compound_suffixes = tuple(sorted(s for s in self.suffixes if s.count(".") > 1))
        self.extensions = frozenset(e.lower() for e in settings.include_extensions)
        self.compound_extensions = tuple(sorted(e for e in self.extensions if e.count(".") > 1))

    def reason(self, name: str, is_dir: bool) -> str | None:
        lowered = name.lower()
        if is_dir:
            # Folders are matched by the folder list only. A folder named like an excluded file or
            # suffix (data.db, assets.zip) used to be dropped whole, silently, with every source
            # file inside it and without failing the completeness check.
            return f"excluded_directory:{name}" if lowered in self.dirs else None
        if lowered in self.files or (self.context_parts and is_context_part_filename(name)):
            return f"excluded_file:{name}"
        suffix = name_suffix(name)
        if suffix in self.suffixes:
            return f"excluded_suffix:{suffix}"
        # A compound suffix such as .min.js can never equal a file's last suffix (.js), so it
        # matches by filename ending, the same rule compound include-extensions use.
        for compound in self.compound_suffixes:
            if lowered.endswith(compound):
                return f"excluded_suffix:{compound}"
        return None

    def is_source(self, suffix: str, name_lower: str) -> bool:
        # Compound extensions such as .env.example match by filename ending.
        return (
            suffix in self.extensions or name_lower in self.extensions
            or any(name_lower.endswith(extension) for extension in self.compound_extensions)
        )


def skip_record(meta: FileMeta, reason: str) -> SkipRecord:
    return SkipRecord(relative_path=meta.relative_path, reason=reason, size_bytes=meta.size_bytes)


def source_completeness_failures(skipped_records: list[SkipRecord]) -> list[SkipRecord]:
    return [r for r in skipped_records if r.reason in SOURCE_COMPLETENESS_FAILURE_REASONS]


def build_source_failure_message(failures: list[SkipRecord]) -> str:
    lines = [
        "SOURCE COMPLETENESS CHECK FAILED", "",
        "Archive mode requires every eligible source/text file to be captured.",
        "The build was stopped because one or more eligible files were not included.",
        "", "Skipped eligible source files:",
    ]
    for record in failures:
        size_display = "unknown" if record.size_bytes is None else str(record.size_bytes)
        lines.append(f"- {record.relative_path} ({record.reason}, {size_display} bytes)")
    lines.append("")
    lines.append("Increase the archive limits, remove the exclusion, or fix the unreadable file before building a preservation snapshot.")
    return "\n".join(lines)


def is_bcc_repository(root: Path) -> bool:
    """A BCC repository root holds cli.bcc and a seed folder (the folder BCC tools run from)."""
    return (root / "cli.bcc").is_file() and (root / "seed").is_dir()


def bcc_result_folders(root: Path, exclusions: "Exclusions") -> list[tuple[str, str]]:
    """
    The folders inside an excluded build/ whose results are still exported, as (absolute path,
    relative path): build/ itself and the newest build/output/runs/<run>/ (run folders are named
    by time, so the last name is the newest). Empty unless root is a BCC repository, build is an
    excluded folder, and .out or .err is an included extension (the archive profile), so the
    standard profile, which includes .txt and .bccdoc, never reads build/.
    """
    build = root / BCC_RESULT_FOLDER
    if (
        not is_bcc_repository(root) or not build.is_dir() or build.is_symlink()
        or BCC_RESULT_FOLDER not in exclusions.dirs
        or not (exclusions.extensions & BCC_RESULT_EXTENSIONS)
    ):
        return []
    folders = [(str(build), BCC_RESULT_FOLDER)]
    runs = build.joinpath(*BCC_RESULT_RUNS)
    try:
        names = sorted(
            entry.name for entry in os.scandir(runs)
            if entry.is_dir(follow_symlinks=False) and not entry.name.startswith(INTERNAL_NAME_PREFIX)
        )
    except OSError:
        names = []
    if names:
        relative = os.sep.join((BCC_RESULT_FOLDER, *BCC_RESULT_RUNS, names[-1]))
        folders.append((str(runs / names[-1]), relative))
    return folders


def is_bcc_result(exclusions: "Exclusions", name: str) -> bool:
    suffix = name_suffix(name)
    return (
        suffix in BCC_RESULT_FILE_EXTENSIONS and suffix in exclusions.extensions
        and exclusions.reason(name, is_dir=False) is None
    )


def discover_candidates(
    root: Path,
    settings: ScanSettings,
    output_dir: Path | None = None,
    cancel: Event | None = None,
) -> tuple[list[FileMeta], list[SkipRecord]]:
    """
    Walk the project depth-first with os.scandir, never entering excluded folders, .pch- entries, or
    symlinks. The output folder is entered like any other folder, but what this tool wrote directly
    inside it (export folders, flat outputs, staging) is skipped as export_output_directory, so project
    files kept there are still exported and still counted by the completeness check. Each skipped
    folder yields one record instead of one per descendant file. One lstat per entry (free on Windows,
    where scandir returns it with the listing); paths are built only for candidates. The walk keeps
    its own stack, so folder depth is limited by the file system, not by Python's recursion limit.
    """
    exclusions = Exclusions(settings)
    output_key = os.path.normcase(str(output_dir.resolve())) if output_dir is not None else None
    candidates: list[FileMeta] = []
    skipped: list[SkipRecord] = []

    def listing(directory: str, relative_dir: str, directory_size: int | None):
        checkpoint(cancel)
        try:
            with os.scandir(directory) as iterator:
                entries = sorted(iterator, key=lambda entry: entry.name)
        except OSError:
            skipped.append(SkipRecord(relative_dir or ".", SKIP_DIRECTORY_UNAVAILABLE, directory_size))
            return None
        in_output = output_key is not None and os.path.normcase(directory) == output_key
        return iter(entries), relative_dir, in_output

    def visit_entry(entry: os.DirEntry, relative_dir: str, in_output: bool) -> tuple | None:
        """Classify one entry; return the listing of a folder to enter next, or None."""
        name = entry.name
        relative = f"{relative_dir}{os.sep}{name}" if relative_dir else name
        if name.startswith(INTERNAL_NAME_PREFIX):
            skipped.append(SkipRecord(relative, SKIP_INTERNAL, _size_or_none(entry)))
            return None
        if in_output and is_export_output_name(name):
            skipped.append(SkipRecord(relative, SKIP_EXPORT_OUTPUT))
            return None
        try:
            info = entry.stat(follow_symlinks=False)
        except OSError:
            skipped.append(SkipRecord(relative, SKIP_SIZE_UNAVAILABLE))
            return None
        mode = info.st_mode
        if stat.S_ISLNK(mode):
            skipped.append(SkipRecord(relative, SKIP_SYMLINK, info.st_size))
            return None
        if stat.S_ISDIR(mode):
            reason = exclusions.reason(name, is_dir=True)
            if reason:
                skipped.append(SkipRecord(relative, reason))
                return None
            return listing(entry.path, relative, info.st_size)
        if not stat.S_ISREG(mode):
            skipped.append(SkipRecord(relative, SKIP_SPECIAL_FILE, info.st_size))
            return None
        size = info.st_size
        name_lower = name.lower()
        suffix = name_suffix(name)
        reason = exclusions.reason(name, is_dir=False)
        if reason:
            skipped.append(SkipRecord(relative, reason, size))
        elif not exclusions.is_source(suffix, name_lower):
            skipped.append(SkipRecord(relative, SKIP_EXTENSION_NOT_INCLUDED, size))
        elif size > settings.max_file_bytes:
            skipped.append(SkipRecord(relative, SKIP_FILE_TOO_LARGE, size))
        else:
            candidates.append(FileMeta(Path(entry.path), relative, size, suffix, name_lower))
        return None

    def visit_results(directory: str, relative_dir: str) -> None:
        # Only regular files directly in this folder, and only BCC results; nothing below it.
        checkpoint(cancel)
        try:
            with os.scandir(directory) as iterator:
                entries = sorted(iterator, key=lambda entry: entry.name)
        except OSError:
            skipped.append(SkipRecord(relative_dir, SKIP_DIRECTORY_UNAVAILABLE))
            return
        for entry in entries:
            name = entry.name
            if name.startswith(INTERNAL_NAME_PREFIX) or not is_bcc_result(exclusions, name):
                continue
            try:
                info = entry.stat(follow_symlinks=False)
            except OSError:
                continue
            if not stat.S_ISREG(info.st_mode):
                continue
            relative = f"{relative_dir}{os.sep}{name}"
            if info.st_size > settings.max_file_bytes:
                skipped.append(SkipRecord(relative, SKIP_FILE_TOO_LARGE, info.st_size))
            else:
                candidates.append(FileMeta(Path(entry.path), relative, info.st_size, name_suffix(name), name.lower()))

    try:
        root_size = root.lstat().st_size
    except OSError:
        root_size = None
    first = listing(str(root), "", root_size)
    stack = [first] if first is not None else []
    while stack:
        entries, relative_dir, in_output = stack[-1]
        entry = next(entries, None)
        if entry is None:
            stack.pop()
            continue
        folder = visit_entry(entry, relative_dir, in_output)
        if folder is not None:
            stack.append(folder)
    for directory, relative_dir in bcc_result_folders(root, exclusions):
        visit_results(directory, relative_dir)
    return candidates, skipped


def _size_or_none(entry: os.DirEntry) -> int | None:
    try:
        return entry.stat(follow_symlinks=False).st_size
    except OSError:
        return None


# Byte sequences that str.splitlines() treats as line breaks besides \n, as they appear
# in UTF-8. Each `in` test is a C memchr/memmem scan, far faster than one regex here.
_EXTRA_LINE_BREAKS = (b"\r", b"\x0b", b"\x0c", b"\x1c", b"\x1d", b"\x1e", b"\xc2\x85", b"\xe2\x80\xa8", b"\xe2\x80\xa9")


BINARY_SAMPLE_BYTES = 8192


def is_binary(sample: bytes) -> bool:
    """True for a NUL byte, or for more than a tenth undecodable UTF-8, in sample (the first 8192 bytes of a file)."""
    if b"\x00" in sample:
        return True
    if not sample:
        return False
    text = sample.decode("utf-8", errors="replace")
    return text.count("\ufffd") > max(2, len(text) // 10)


def count_lines(data: bytes) -> int:
    """
    Exactly len(data.decode("utf-8", "replace").splitlines()), without decoding when
    the bytes contain no line break other than \n (nearly every source file).
    """
    if any(sequence in data for sequence in _EXTRA_LINE_BREAKS):
        return len(data.decode("utf-8", errors="replace").splitlines())
    return data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)


def make_folders(folder: Path) -> None:
    """
    Create folder and any missing parents, like mkdir(parents=True, exist_ok=True). pathlib and os.makedirs
    create parents by calling themselves once per level, so a project folders deeper than Python's recursion
    limit failed with RecursionError while its copy was staged; this walks up and back down with a list.
    """
    missing = []
    current = Path(folder)
    while not current.is_dir():
        missing.append(current)
        if current.parent == current:
            break
        current = current.parent
    for path in reversed(missing):
        try:
            os.mkdir(path)
        except FileExistsError:
            if not path.is_dir():
                raise


def _same_file(first: os.stat_result, second: os.stat_result) -> bool:
    """Same device and file id. A file system that reports no id (0) cannot be checked and is trusted."""
    if not first.st_ino or not second.st_ino:
        return True
    return (first.st_dev, first.st_ino) == (second.st_dev, second.st_ino)


def capture_file(
    meta: FileMeta, settings: ScanSettings, spool_path: Path | None = None,
) -> tuple[FileRecord | None, str | None]:
    """
    Read one file exactly once. Its hash, line count, rendered text, and ZIP copy all
    come from these bytes, so they always describe the same content. Runs on a capture
    thread, including the spool write, so disk writes are parallel too.
    """
    try:
        # The name must still be a regular file, not a link put in its place since discovery. O_NOFOLLOW
        # enforces that at open on POSIX; Windows has no such flag and os.open follows links there, so the
        # file that was opened must also be the one this lstat saw (same device and file id).
        before = os.lstat(meta.path)
        if not stat.S_ISREG(before.st_mode):
            return None, SKIP_SOURCE_CHANGED
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | _NOFOLLOW
        fd = os.open(meta.path, flags)
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or not _same_file(before, info):
                return None, SKIP_SOURCE_CHANGED
            data = handle.read(settings.max_file_bytes + 1)
    except OSError:
        return None, SKIP_READ_UNAVAILABLE
    if len(data) != meta.size_bytes:
        return None, SKIP_SOURCE_CHANGED
    if spool_path is not None:
        try:
            make_folders(spool_path.parent)
            spool_path.write_bytes(data)
        except OSError:
            # Typically a path too long for the staging folder. Report this one file (a
            # completeness failure) instead of aborting the whole export with a bare OS error.
            return None, SKIP_READ_UNAVAILABLE
        try:
            # The ZIP is built from this copy, so it must carry the original modification time.
            os.utime(spool_path, ns=(info.st_atime_ns, info.st_mtime_ns))
        except OSError:
            pass
    binary = is_binary(data[:BINARY_SAMPLE_BYTES])
    record = FileRecord(
        relative_path=meta.relative_path, size_bytes=len(data),
        extension=meta.suffix or meta.name_lower,
        sha256=(hashlib.sha256(data).hexdigest() if settings.include_hashes else None),
        line_count=(count_lines(data) if settings.include_line_counts and not binary else None),
        binary=binary,
    )
    return record, None


def collect_included_files(
    root: Path,
    settings: ScanSettings,
    output_dir: Path | None = None,
    spool_dir: Path | None = None,
    cancel: Event | None = None,
    progress: Callable[[Progress], None] | None = None,
    guard: MemoryGuard | None = None,
) -> ScanResult:
    emit = progress or (lambda _event: None)
    emit(Progress("discovering", message="Scanning project folders"))
    candidates, skipped_records = discover_candidates(root, settings, output_dir, cancel)

    selected: list[FileMeta] = []
    total_bytes = 0
    for meta in sorted(candidates, key=lambda m: m.path):
        if total_bytes + (meta.size_bytes or 0) > settings.max_total_bytes:
            skipped_records.append(skip_record(meta, SKIP_TOTAL_SIZE_LIMIT))
            continue
        selected.append(meta)
        total_bytes += meta.size_bytes or 0

    failures = source_completeness_failures(skipped_records)
    if settings.require_complete_source and failures:
        raise ValueError(build_source_failure_message(failures))

    included_paths: list[Path] = []
    included_records: list[FileRecord] = []
    captured_paths: list[Path] = []
    workers = resolve_workers(settings.workers)
    if guard is not None:
        # Fewer threads when their file buffers would not fit in the memory limit.
        workers = guard.capture_threads(workers, settings.max_file_bytes)
    done = 0

    def capture(meta: FileMeta) -> tuple[FileRecord | None, str | None, Path | None]:
        spool_path = spool_dir / meta.path.relative_to(root) if spool_dir is not None else None
        record, reason = capture_file(meta, settings, spool_path)
        return record, reason, spool_path

    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="pch-capture") as pool:
        start = 0
        while start < len(selected):
            checkpoint(cancel)
            if guard is not None:
                guard.check("capturing files")
            # Over the memory limit once: one file at a time for the rest of the capture.
            batch_size = 1 if guard is not None and guard.throttled else workers * 4
            batch = selected[start:start + batch_size]
            start += len(batch)
            for meta, (record, reason, spool_path) in zip(batch, pool.map(capture, batch)):
                done += 1
                if reason is not None:
                    skipped_records.append(skip_record(meta, reason))
                    continue
                included_paths.append(meta.path)
                included_records.append(record)
                if spool_path is not None:
                    captured_paths.append(spool_path)
            emit(Progress("capturing", done, len(selected)))
    checkpoint(cancel)

    skipped_records.sort(key=lambda r: r.relative_path)
    failures = source_completeness_failures(skipped_records)
    if settings.require_complete_source and failures:
        raise ValueError(build_source_failure_message(failures))

    return ScanResult(
        included_paths=tuple(included_paths), included_records=tuple(included_records),
        skipped_records=tuple(skipped_records),
        total_included_bytes=sum(r.size_bytes for r in included_records),
        captured_paths=tuple(captured_paths),
        workers_used=workers,
    )


def build_tree(root: Path, settings: ScanSettings, output_dir: Path | None = None) -> str:
    """
    Render a directory-first folder tree using exclusion rules only. A symlinked folder is listed
    as "name/ (symlink, not followed)" and never entered: following it could list a whole drive
    (a link to C:\\ or /) into the export, and the scan never follows one either. Inside the output
    folder, what this tool wrote is left out (is_export_output_name). Names pass through
    visible_name. The walk keeps its own stack, so any folder depth renders.
    """
    exclusions = Exclusions(settings)
    lines: list[str] = [visible_name(root.name) + "/"]
    output_key = os.path.normcase(str(output_dir.resolve())) if output_dir is not None else None

    def children(directory: str) -> list[tuple[str, bool, bool, str]]:
        try:
            with os.scandir(directory) as iterator:
                listed = list(iterator)
        except OSError:
            return []
        in_output = output_key is not None and os.path.normcase(directory) == output_key
        entries = []
        for entry in listed:
            try:
                is_link = entry.is_symlink()
                is_dir = entry.is_dir()
            except OSError:
                is_dir = is_link = False
            if entry.name.startswith(INTERNAL_NAME_PREFIX) or exclusions.reason(entry.name, is_dir):
                continue
            if in_output and is_export_output_name(entry.name):
                continue
            entries.append((not is_dir, entry.name.lower(), entry.name, is_dir, is_link, entry.path))
        entries.sort(key=lambda item: (item[0], item[1]))
        return [(name, is_dir, is_link, path) for _, _, name, is_dir, is_link, path in entries]

    stack = [(children(str(root)), 0, "")]
    while stack:
        items, index, prefix = stack[-1]
        if index >= len(items):
            stack.pop()
            continue
        stack[-1] = (items, index + 1, prefix)
        name, is_dir, is_link, path = items[index]
        is_last = index == len(items) - 1
        connector = "\u2514\u2500\u2500 " if is_last else "\u251c\u2500\u2500 "
        suffix = "/ (symlink, not followed)" if is_dir and is_link else ("/" if is_dir else "")
        lines.append(prefix + connector + visible_name(name) + suffix)
        if is_dir and not is_link:
            stack.append((children(path), 0, prefix + ("    " if is_last else "\u2502   ")))

    results = []
    for directory, relative_dir in bcc_result_folders(root, exclusions):
        try:
            with os.scandir(directory) as iterator:
                names = sorted(
                    entry.name for entry in iterator
                    if entry.is_file(follow_symlinks=False) and not entry.name.startswith(INTERNAL_NAME_PREFIX)
                    and is_bcc_result(exclusions, entry.name)
                )
        except OSError:
            continue
        results.extend(visible_name(relative_dir.replace(os.sep, "/") + "/" + name) for name in names)
    if results:
        lines.append("")
        lines.append("BCC results read from the excluded build/ folder:")
        lines.extend(results)
    return "\n".join(lines)
