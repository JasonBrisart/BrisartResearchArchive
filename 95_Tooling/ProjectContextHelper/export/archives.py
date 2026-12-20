"""
File: export/archives.py

Purpose
-------
Open every archive and compressed folder in a project, read every file inside it, and open the
  archives inside those archives, down to a chosen number of layers, so an export can show what
  is inside them in an Archive Contents section at the bottom of PROJECT_CONTEXT.md. Text files
  are captured in full (to the spool folder, one file each, like the project's own files);
  binary files, files over the size limit, and anything unreadable are still listed, with the
  reason. Nothing is written to the project or left on disk after the export.

Communication / relationships
-----------------------------
Imports application/identity.py (INTERNAL_NAME_PREFIX, is_export_output_name), export/events.py
  (checkpoint), export/scan.py (Exclusions, visible_name), and export/settings.py (ScanSettings,
  SECRET_SUFFIXES, UNLIMITED_DEPTH). Imported by export/pipeline.py
  (scan_archives, only when scan_archives is on) and export/render.py (ArchiveReport,
  ArchiveEntry, archive_tree, display_size). ZIP, TAR, gzip, bzip2, and xz are read with the
  standard library. 7z, RAR, CAB, ISO, and the other formats libarchive reads are extracted to a
  scratch folder by the system's bsdtar (tar.exe on Windows 10 and later) and read from there.
  find_program looks bsdtar up itself: on Windows, %SystemRoot%\\System32 first, then only the
  absolute folders of PATH. The current folder is never searched (shutil.which on Windows searches
  it first, which would run a tar.exe left in the folder the tool was started from).

Settings / parameters
---------------------
scan_archives turns the whole feature on (off by default). archive_depth is how many layers are
  opened: 1 opens the archives found in the project and nothing inside them, 10 (the default)
  opens archives inside archives ten layers down, and UNLIMITED_DEPTH opens every layer there
  is. An archive past the limit is listed as an entry with a note and is not opened. A text file
  is captured when it is at most max_file_bytes, and the text and nested archives read from all
  archives together stop at max_total_bytes; entries past either are listed with the reason. A
  member is never decompressed past what is left of that budget (and a member whose header already says
  it is larger than what is left is not opened at all), so an archive of thousands of large members, or a
  stream of unknown size such as a .gz, costs at most max_total_bytes of work. scan_archives needs the
  spool_dir the caller owns and removes after rendering; it creates no folder of its own outside it.
  redact_sensitive_lines applies to archive text exactly as it does to project files. Since
  v4.8.0 a file inside an archive whose name is in exclude_files (.env, credentials.json, ...) or
  ends in an excluded suffix from SECRET_SUFFIXES (.key, .pem, .pfx, ...) is listed with status
  excluded and is never read; removing the name or suffix from its list shows it again. The other
  exclusions are not applied inside archives, and exclude_suffixes is not applied to the archives
  themselves: turning the feature on is the request to see everything else. At most
  MAX_ARCHIVE_ENTRIES (200,000) entries are listed per export; the archive that reaches the limit
  and every later one carry a note (OVER_ENTRY_LIMIT) instead of more entries. Only regular files
  are opened as archives: a named pipe or device called data.zip is not listed at all. Inside
  the output folder, what this tool wrote is not searched. When the pipeline passes its MemoryGuard
  (guard), it is checked once per member read, so a large archive scan stops cleanly at the memory
  limit instead of exhausting the computer.

Edge cases
----------
An archive that cannot be read (damaged, password-protected, or a format with no reader here) is
  listed with a note and never stops the export, and neither does one unreadable entry; READ_ERRORS is
  the one list of what counts, including zlib.error from a corrupt deflate stream. A name that is
  both a file and a folder inside one archive (docs and docs/readme.txt) is drawn as the folder, with
  the file's size beside it. Whether
  a file is text is decided from its content (a NUL byte in the first 8192 bytes, or mostly
  undecodable bytes, makes it binary), not from its extension. Archives are recognised by file
  extension only, so a .docx or .xlsx (which are ZIP files) is one file, not an archive. Links
  inside archives are listed and never followed, and a link that an extraction leaves in the
  scratch folder is skipped. Entry names with backslashes are shown with forward slashes. A
  .gz, .bz2, or .xz that is not a tar holds one file, named without the suffix. archive_tree
  keeps its own stack, so a member path deeper than Python's recursion limit still renders, and
  shows names through visible_name. An archive that
  contains itself is stopped by the byte budget, or by Python's recursion limit with a note when
  the depth is unlimited.

Known limitations
-----------------
7z, RAR, CAB, ISO, and the like need bsdtar. Windows 10 and later ship it as tar.exe; where it
  is missing, those archives are listed with a note saying so. libarchive does not read
  encrypted archives or every RAR variant. Extracting with bsdtar first needs scratch disk space
  equal to the archive's contents, so an archive whose listed contents exceed max_total_bytes is
  not extracted. Extraction is by bsdtar, which refuses entries that climb out of the folder (..);
  the results are also checked by path (os.path.commonpath), not by string prefix, and anything
  that is a link or resolves outside the scratch folder is listed and skipped. Time stamps, permissions, and owners are not recorded.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from export.settings import settings_for_profile
    from export.archives import scan_archives, archive_tree

    settings = settings_for_profile("archive")
    reports = scan_archives(Path("/path/to/project"), settings, Path("/tmp/spool"))
    for report in reports:
        print(archive_tree(report))
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from threading import Event
from typing import BinaryIO, Callable, Iterator
import bz2
import gzip
import lzma
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
import zlib

from application.identity import INTERNAL_NAME_PREFIX, is_export_output_name
from export.events import Progress, checkpoint
from export.scan import Exclusions, visible_name
from export.settings import SECRET_SUFFIXES, UNLIMITED_DEPTH, ScanSettings

# Longest suffix first, so .tar.gz is a TAR and not a gzip file.
ARCHIVE_KINDS: tuple[tuple[str, str, str], ...] = (
    (".tar.gz", "TAR", "tar"), (".tar.bz2", "TAR", "tar"), (".tar.xz", "TAR", "tar"),
    (".tar.zst", "TAR (zstd)", "libarchive"), (".tzst", "TAR (zstd)", "libarchive"),
    (".tgz", "TAR", "tar"), (".tbz2", "TAR", "tar"), (".tbz", "TAR", "tar"), (".txz", "TAR", "tar"),
    (".tar", "TAR", "tar"),
    (".zip", "ZIP", "zip"), (".jar", "ZIP", "zip"), (".war", "ZIP", "zip"), (".ear", "ZIP", "zip"),
    (".whl", "ZIP", "zip"), (".egg", "ZIP", "zip"), (".nupkg", "ZIP", "zip"), (".vsix", "ZIP", "zip"),
    (".apk", "ZIP", "zip"), (".aar", "ZIP", "zip"),
    (".gz", "gzip", "stream"), (".bz2", "bzip2", "stream"), (".xz", "xz", "stream"),
    (".7z", "7z", "libarchive"), (".rar", "RAR", "libarchive"), (".cab", "CAB", "libarchive"),
    (".iso", "ISO", "libarchive"), (".cpio", "cpio", "libarchive"), (".ar", "ar", "libarchive"),
    (".xar", "XAR", "libarchive"), (".lzh", "LHA", "libarchive"), (".lha", "LHA", "libarchive"),
    (".zst", "zstd", "libarchive"),
)
# Everything a damaged, truncated, encrypted, or unsupported archive or member can raise. zlib.error is
# what a corrupt deflate stream raises (in a ZIP member and in a .gz); NotImplementedError (an unsupported
# compression method) is a RuntimeError. BuildCancelled is deliberately not here, so cancelling still works.
READ_ERRORS = (OSError, RuntimeError, ValueError, EOFError, zlib.error, zipfile.BadZipFile, tarfile.TarError, lzma.LZMAError)
SAMPLE_BYTES = 8192
OVER_BUDGET_FILE = "The Max Total MB setting was reached before this file."
COPY_CHUNK = 1 << 20
EXTRACT_SECONDS = 1800
# Entries listed across all archives of one export. A small ZIP can name millions of empty files, and every one
# would become a manifest record and a tree line; past this many, the rest of that archive and every later
# archive are not read, with a note saying so.
MAX_ARCHIVE_ENTRIES = 200_000
OVER_ENTRY_LIMIT = f"Not read further: the export reached its limit of {MAX_ARCHIVE_ENTRIES} entries inside archives."


@dataclass(slots=True)
class ArchiveEntry:
    """One thing inside an archive. path joins layers with '!/', for example outer.zip!/inner.zip!/a.txt."""
    path: str
    kind: str = "file"           # file, folder, archive, or link
    size: int | None = None
    status: str = "shown"        # shown, binary, too_large, over_budget, unreadable, excluded, not_opened, or opened (a nested archive that was read)
    note: str = ""
    spool: Path | None = None
    sha256: str | None = None
    lines: int | None = None


@dataclass(slots=True)
class ArchiveReport:
    relative_path: str
    kind: str
    size_bytes: int | None
    note: str = ""
    entries: list[ArchiveEntry] = field(default_factory=list)
    archives_opened: int = 0     # this archive and every archive inside it that was opened

    @property
    def files(self) -> int:
        """Everything inside that is not a folder: files, archives (opened or not), and links."""
        return sum(1 for entry in self.entries if entry.kind != "folder")

    @property
    def captured(self) -> int:
        """Files whose full text is in the export."""
        return sum(1 for entry in self.entries if entry.kind == "file" and entry.status == "shown")

    @property
    def listed_only(self) -> int:
        """Files, archives, and links that are listed without contents (binary, too large, not opened, ...)."""
        return sum(1 for entry in self.entries if entry.kind != "folder" and entry.status not in ("shown", "opened"))


@dataclass(slots=True)
class _Member:
    name: str
    size: int | None
    is_dir: bool = False
    is_link: bool = False
    opener: Callable[[], BinaryIO] | None = None


class _Budget:
    def __init__(self, total: int) -> None:
        self.left = total

    def take(self, amount: int) -> bool:
        if amount > self.left:
            return False
        self.left -= amount
        return True


class _Scanner:
    def __init__(
        self, settings: ScanSettings, spool_dir: Path, work_dir: Path,
        redact: Callable[[str], str] | None, cancel: Event | None,
    ) -> None:
        self.settings = settings
        self.spool_dir = spool_dir
        self.work_dir = work_dir
        self.redact = redact
        self.cancel = cancel
        self.budget = _Budget(settings.max_total_bytes)
        self.depth = settings.archive_depth
        self.spooled = 0
        self.entries = 0
        self.exclusions = Exclusions(settings)
        self.tool = find_bsdtar()
        self.guard = None

    @property
    def full(self) -> bool:
        return self.entries >= MAX_ARCHIVE_ENTRIES


def archive_info(name: str) -> tuple[str, str] | None:
    """(label, reader) for a file name that is an archive, or None."""
    lowered = name.lower()
    for suffix, label, reader in ARCHIVE_KINDS:
        if lowered.endswith(suffix):
            return label, reader
    return None


def archive_kind(name: str) -> str | None:
    info = archive_info(name)
    return info[0] if info else None


_BSDTAR: list[str | None] = []


def find_program(name: str, environ=os.environ, windows: bool = sys.platform == "win32") -> str | None:
    """
    The full path of a program, looked up only in the absolute folders of PATH. shutil.which is not used:
    on Windows it searches the current folder first, so a tar.exe left in whatever folder the tool was
    started from (a project, a download) would be run. On Windows the copy in System32 is tried first.
    """
    candidates: list[str] = []
    if windows:
        system_root = environ.get("SystemRoot") or environ.get("SYSTEMROOT")
        if system_root and os.path.isabs(system_root):
            candidates.append(os.path.join(system_root, "System32", name + ".exe"))
    for folder in (environ.get("PATH") or "").split(os.pathsep):
        folder = folder.strip().strip('"')
        if not folder or not os.path.isabs(folder):
            continue
        candidates.append(os.path.join(folder, name + (".exe" if windows else "")))
    for path in candidates:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def find_bsdtar() -> str | None:
    """The bsdtar (libarchive) command, or None. Windows 10+ ships it as tar.exe; GNU tar does not qualify."""
    if _BSDTAR:
        return _BSDTAR[0]
    found = None
    for candidate in ("bsdtar", "tar"):
        path = find_program(candidate)
        if not path:
            continue
        try:
            version = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=20).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        if "bsdtar" in version.lower() or "libarchive" in version.lower():
            found = path
            break
    _BSDTAR.append(found)
    return found


def display_size(size: int | None) -> str:
    return "size unknown" if size is None else f"{size} bytes"


def _clean(name: str) -> str:
    name = name.replace("\\", "/")
    while name.startswith("./"):
        name = name[2:]
    return name.strip("/")


# --- readers -----------------------------------------------------------------------------------
# Each reader is a context manager that yields the archive's members and keeps the archive (or
# its scratch folder) open until every member has been read.

@contextmanager
def _zip_members(path: Path, scanner: _Scanner) -> Iterator[list[_Member]]:
    with zipfile.ZipFile(path) as archive:
        members = []
        for info in archive.infolist():
            link = ((info.external_attr >> 16) & 0o170000) == 0o120000
            members.append(_Member(
                info.filename, info.file_size, info.is_dir(), link,
                lambda info=info: archive.open(info),
            ))
        yield members


@contextmanager
def _tar_members(path: Path, scanner: _Scanner) -> Iterator[list[_Member]]:
    with tarfile.open(path, "r:*") as archive:
        members = []
        for member in archive:
            if member.isdir():
                members.append(_Member(member.name, 0, True))
            elif member.issym() or member.islnk():
                members.append(_Member(member.name, 0, False, True))
            elif member.isfile():
                members.append(_Member(member.name, member.size, False, False, lambda member=member: archive.extractfile(member)))
        yield members


@contextmanager
def _stream_members(path: Path, scanner: _Scanner) -> Iterator[list[_Member]]:
    lowered = path.name.lower()
    for suffix, opener in ((".gz", gzip.open), (".bz2", bz2.open), (".xz", lzma.open)):
        if lowered.endswith(suffix):
            yield [_Member(path.name[: -len(suffix)] or path.name, None, False, False, lambda: opener(path, "rb"))]
            return
    yield []


def _tool_sizes(listing: str) -> int:
    """Total bytes of the regular files in a `bsdtar -tv` listing (the fifth column)."""
    total = 0
    for line in listing.splitlines():
        parts = line.split(None, 8)
        if len(parts) >= 9 and parts[0][:1] == "-" and parts[4].isdigit():
            total += int(parts[4])
    return total


def _run_tool(command: list[str], cancel: Event | None, seconds: int) -> subprocess.CompletedProcess:
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace")
    started = time.monotonic()
    try:
        while True:
            try:
                out, err = process.communicate(timeout=0.5)
                return subprocess.CompletedProcess(command, process.returncode, out, err)
            except subprocess.TimeoutExpired:
                checkpoint(cancel)
                if time.monotonic() - started > seconds:
                    raise TimeoutError("extraction took too long") from None
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


def _inside(root: str, path: str) -> bool:
    """True when path is root or below it. A string prefix test would accept /tmp/xyz as inside /tmp/x."""
    try:
        return os.path.commonpath([root, path]) == root
    except ValueError:  # different drives on Windows
        return False


@contextmanager
def _libarchive_members(path: Path, scanner: _Scanner) -> Iterator[list[_Member]]:
    tool = scanner.tool
    if tool is None:
        raise LookupError("this format needs bsdtar (tar.exe on Windows 10 and later), which was not found")
    listing = _run_tool([tool, "-tvf", str(path)], scanner.cancel, 300)
    if listing.returncode != 0:
        raise ValueError((listing.stderr or "bsdtar could not read it").strip().splitlines()[0])
    if _tool_sizes(listing.stdout) > scanner.settings.max_total_bytes:
        raise ValueError("its contents are larger than the Max Total MB setting, so it was not extracted")
    scratch = Path(tempfile.mkdtemp(prefix="x", dir=scanner.work_dir))
    try:
        result = _run_tool([tool, "-xf", str(path), "-C", str(scratch)], scanner.cancel, EXTRACT_SECONDS)
        if result.returncode != 0 and not any(scratch.iterdir()):
            raise ValueError((result.stderr or "bsdtar could not extract it").strip().splitlines()[0])
        root = os.path.realpath(scratch)
        members = []
        for folder, dirnames, filenames in os.walk(scratch, followlinks=False):
            for name in dirnames:
                full = os.path.join(folder, name)
                members.append(_Member(os.path.relpath(full, scratch), 0, True, os.path.islink(full)))
            for name in filenames:
                full = os.path.join(folder, name)
                relative = os.path.relpath(full, scratch)
                if os.path.islink(full) or not _inside(root, os.path.realpath(full)):
                    members.append(_Member(relative, 0, False, True))
                else:
                    members.append(_Member(relative, os.path.getsize(full), False, False, lambda full=full: open(full, "rb")))
        yield members
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


_READERS = {"zip": _zip_members, "tar": _tar_members, "stream": _stream_members, "libarchive": _libarchive_members}


# --- scanning ----------------------------------------------------------------------------------

def _is_binary(sample: bytes) -> bool:
    if b"\x00" in sample:
        return True
    if not sample:
        return False
    text = sample.decode("utf-8", errors="replace")
    return text.count("\ufffd") > max(2, len(text) // 10)


def _copy_limited(source: BinaryIO, target: BinaryIO, scanner: _Scanner) -> bool:
    """Copy a nested archive out, counting every byte against the budget. False when the budget ran out."""
    while True:
        chunk = source.read(COPY_CHUNK)
        if not chunk:
            return True
        if not scanner.budget.take(len(chunk)):
            return False
        target.write(chunk)


def _spool_text(scanner: _Scanner, data: bytes, entry: ArchiveEntry) -> None:
    text = data.decode("utf-8", errors="replace")
    if scanner.redact is not None:
        text = scanner.redact(text)
    scanner.spooled += 1
    spool = scanner.spool_dir / f"{scanner.spooled:07d}.txt"
    spool.write_text(text, encoding="utf-8", newline="")
    entry.spool = spool
    entry.sha256 = sha256(data).hexdigest()
    entry.lines = len(text.splitlines())


def _scan_member(scanner: _Scanner, report: ArchiveReport, prefix: str, member: _Member, layer: int) -> None:
    name = _clean(member.name)
    if not name:
        return
    scanner.entries += 1
    path = f"{prefix}!/{name}"
    if member.is_dir:
        report.entries.append(ArchiveEntry(path, "folder", None, "shown"))
        return
    if member.is_link:
        report.entries.append(ArchiveEntry(path, "link", None, "not_opened", "A link; links are listed and never followed."))
        return
    info = archive_info(name)
    settings = scanner.settings
    try:
        if info is not None:
            _scan_nested(scanner, report, path, name, member, info, layer)
            return
        entry = ArchiveEntry(path, "file", member.size)
        report.entries.append(entry)
        # The exclusions that keep secrets out of an export (.env, credential files, .key and .pem, ...) hold
        # inside archives too: the file is listed and its contents are not read.
        excluded = _withheld(scanner, name.rsplit("/", 1)[-1])
        if excluded is not None:
            entry.status, entry.note = "excluded", f"Not shown: {excluded}."
            return
        if member.size is not None and member.size > settings.max_file_bytes:
            entry.status, entry.note = "too_large", f"Larger than the Max File MB setting ({settings.max_file_bytes} bytes)."
            return
        if member.size is not None and member.size > scanner.budget.left:
            entry.status, entry.note = "over_budget", OVER_BUDGET_FILE
            return
        # Never decompress more than the budget has left, so a header that understates a size, or an archive
        # of thousands of large members, cannot cost more than max_total_bytes of work.
        allowed = min(settings.max_file_bytes, scanner.budget.left)
        with member.opener() as handle:  # type: ignore[misc]
            sample = handle.read(min(SAMPLE_BYTES, allowed + 1))
            if _is_binary(sample):
                entry.status, entry.note = "binary", "Binary file; its contents are not shown."
                return
            data = sample + handle.read(allowed + 1 - len(sample))
        if len(data) > allowed:
            if len(data) > settings.max_file_bytes:
                entry.status, entry.note = "too_large", f"Larger than the Max File MB setting ({settings.max_file_bytes} bytes)."
            else:
                entry.status, entry.note = "over_budget", OVER_BUDGET_FILE
            return
        entry.size = len(data)
        if not scanner.budget.take(len(data)):
            entry.status, entry.note = "over_budget", OVER_BUDGET_FILE
            return
        _spool_text(scanner, data, entry)
    except READ_ERRORS as exc:
        message = str(exc)
        if isinstance(exc, RuntimeError) and "password" in message.lower():
            message = "password-protected"
        entry = report.entries[-1] if report.entries and report.entries[-1].path == path else None
        if entry is None:
            entry = ArchiveEntry(path, "file", member.size)
            report.entries.append(entry)
        entry.status, entry.note = "unreadable", f"Could not be read ({message or type(exc).__name__})."


def _withheld(scanner: _Scanner, name: str) -> str | None:
    """Why a file inside an archive is listed without its contents for being secret, or None."""
    exclusions = scanner.exclusions
    lowered = name.lower()
    if lowered in exclusions.files:
        return f"{name} is in the excluded files list"
    for suffix in exclusions.suffixes & SECRET_SUFFIXES:
        if lowered.endswith(suffix):
            return f"{suffix} is an excluded suffix for keys and certificates"
    return None


def _scan_nested(scanner: _Scanner, report: ArchiveReport, path: str, name: str, member: _Member, info: tuple[str, str], layer: int) -> None:
    label, reader = info
    entry = ArchiveEntry(path, "archive", member.size)
    report.entries.append(entry)
    if scanner.depth != UNLIMITED_DEPTH and layer + 1 > scanner.depth:
        entry.status = "not_opened"
        entry.note = f"{label} archive not opened: the nesting limit of {scanner.depth} layer{'s' if scanner.depth != 1 else ''} was reached."
        return
    checkpoint(scanner.cancel)
    handle, temp_name = tempfile.mkstemp(prefix="n", suffix=Path(name).suffix, dir=scanner.work_dir)
    temp = Path(temp_name)
    try:
        with os.fdopen(handle, "wb") as target, member.opener() as source:  # type: ignore[misc]
            fits = _copy_limited(source, target, scanner)
        if not fits:
            entry.status, entry.note = "over_budget", "The Max Total MB setting was reached before this archive could be opened."
            return
        entry.size = temp.stat().st_size
        _open_archive(scanner, report, path, temp, name, info, layer + 1, entry)
    except (*READ_ERRORS, LookupError) as exc:
        entry.status, entry.note = "unreadable", f"Could not be opened ({str(exc) or type(exc).__name__})."
    finally:
        try:
            temp.unlink()
        except OSError:
            pass


def _open_archive(scanner: _Scanner, report: ArchiveReport, prefix: str, path: Path, name: str, info: tuple[str, str], layer: int, parent: ArchiveEntry | None) -> None:
    label, reader = info
    with _READERS[reader](path, scanner) as members:
        if parent is not None:
            parent.status = "opened"
            parent.note = f"{label} archive, layer {layer}."
        report.archives_opened += 1
        for member in sorted(members, key=lambda m: (_clean(m.name).lower(), _clean(m.name))):
            checkpoint(scanner.cancel)
            if scanner.guard is not None:
                scanner.guard.check("reading archives")
            if scanner.full:
                report.note = report.note or OVER_ENTRY_LIMIT
                return
            try:
                _scan_member(scanner, report, prefix, member, layer)
            except RecursionError:
                report.entries.append(ArchiveEntry(f"{prefix}!/{_clean(member.name)}", "archive", member.size, "not_opened", "Not opened: archives are nested deeper than Python can follow."))


def scan_archives(
    root: Path,
    settings: ScanSettings,
    spool_dir: Path,
    output_dir: Path | None = None,
    cancel: Event | None = None,
    progress: Callable[[Progress], None] | None = None,
    redact: Callable[[str], str] | None = None,
    guard=None,
) -> tuple[ArchiveReport, ...]:
    """
    Every archive under root, opened to settings.archive_depth layers, as reports sorted by path. The text of
    each captured file is written under spool_dir, which the caller owns and removes after rendering.
    """
    emit = progress or (lambda _event: None)
    found = _find_archives(root, settings, output_dir, cancel)
    spool = Path(spool_dir)
    spool.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="archive-work-", dir=spool))
    scanner = _Scanner(settings, spool, work, redact, cancel)
    scanner.guard = guard
    reports: list[ArchiveReport] = []
    try:
        for index, (full, relative) in enumerate(found, start=1):
            emit(Progress("archives", index - 1, len(found), relative))
            checkpoint(cancel)
            label, reader = archive_info(full.name) or ("archive", "zip")
            try:
                size = full.stat().st_size
            except OSError:
                size = None
            report = ArchiveReport(relative, label, size)
            if scanner.full:
                report.note = OVER_ENTRY_LIMIT
                reports.append(report)
                continue
            try:
                _open_archive(scanner, report, relative.replace("\\", "/"), full, full.name, (label, reader), 1, None)
            except LookupError as exc:
                report.note = str(exc)
            except READ_ERRORS as exc:
                report.note = f"Could not be opened ({str(exc) or type(exc).__name__})."
            except RecursionError:
                report.note = "Archives are nested deeper than Python can follow; the rest was not opened."
            reports.append(report)
        emit(Progress("archives", len(found), len(found), "Archive scan finished"))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return tuple(reports)


def _find_archives(root: Path, settings: ScanSettings, output_dir: Path | None, cancel: Event | None) -> list[tuple[Path, str]]:
    """
    Every regular file under root named like an archive. Excluded folders, .pch- entries, links, and what this
    tool wrote inside the output folder are not entered or listed. Only regular files count: a named pipe or
    device called data.zip would block the export the moment it was opened.
    """
    exclude_dirs = {name.lower() for name in settings.exclude_dirs}
    exclude_files = {name.lower() for name in settings.exclude_files}
    output_key = os.path.normcase(os.path.realpath(output_dir)) if output_dir is not None else None
    found: list[tuple[Path, str]] = []
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        checkpoint(cancel)
        in_output = output_key is not None and os.path.normcase(os.path.realpath(directory)) == output_key
        dirnames[:] = sorted(
            name for name in dirnames
            if name.lower() not in exclude_dirs and not name.startswith(INTERNAL_NAME_PREFIX)
            and not os.path.islink(os.path.join(directory, name))
            and not (in_output and is_export_output_name(name))
        )
        for name in sorted(filenames):
            full = os.path.join(directory, name)
            if (
                archive_info(name) is None or name.lower() in exclude_files
                or name.startswith(INTERNAL_NAME_PREFIX) or (in_output and is_export_output_name(name))
            ):
                continue
            try:
                if not stat.S_ISREG(os.lstat(full).st_mode):
                    continue
            except OSError:
                continue
            found.append((Path(full), os.path.relpath(full, root)))
    found.sort(key=lambda item: item[1])
    return found


def archive_tree(report: ArchiveReport) -> str:
    """
    The entries as a folder tree in the style of the project's Folder Tree; opened nested archives show as
    folders. A name that is both a file and a folder (a ZIP may hold docs and docs/readme.txt) is drawn as the
    folder, with the file's size beside it.
    """
    tree: dict = {}  # name -> [entry or None, children]
    base = report.relative_path.replace("\\", "/")
    for entry in report.entries:
        tail = entry.path[len(base):] if entry.path.startswith(base) else entry.path
        parts = [part for part in tail.replace("!/", "/").split("/") if part]
        node = tree
        for index, part in enumerate(parts):
            slot = node.setdefault(part, [None, {}])
            if index == len(parts) - 1:
                if entry.kind in ("file", "link") or (entry.kind == "archive" and entry.status != "opened"):
                    slot[0] = entry
            else:
                node = slot[1]
    lines = [visible_name(Path(base).name) + "/"]

    def label(name: str, entry, children: dict) -> str:
        name = visible_name(name)
        if children:
            tag = f"  (also a file, {display_size(entry.size)})" if entry is not None and entry.kind != "link" else ""
            return name + "/" + tag
        if entry is None:
            return name + "/"
        return name if entry.kind == "link" else f"{name}  ({display_size(entry.size)})"

    def ordered(node: dict) -> list:
        return sorted(node.items(), key=lambda item: (not item[1][1], item[0].lower()))

    # Its own stack, so a member path hundreds of folders deep renders instead of exhausting recursion.
    stack = [(ordered(tree), 0, "")]
    while stack:
        items, index, prefix = stack[-1]
        if index >= len(items):
            stack.pop()
            continue
        stack[-1] = (items, index + 1, prefix)
        name, (entry, children) = items[index]
        last = index == len(items) - 1
        lines.append(prefix + ("\u2514\u2500\u2500 " if last else "\u251c\u2500\u2500 ") + label(name, entry, children))
        if children:
            stack.append((ordered(children), 0, prefix + ("    " if last else "\u2502   ")))
    return "\n".join(lines)
