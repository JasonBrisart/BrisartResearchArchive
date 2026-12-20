"""
File: export/settings.py

Purpose
-------
Own everything about export settings: the ScanSettings record, the standard and archive
  presets, JSON loading and saving, validation before a build, extension normalization, and
  how many capture threads a build runs (CPU core detection and the 'auto' rule).

Communication / relationships
-----------------------------
Imports application/identity.py (output and state file names for the default exclusions) and
  export/memory.py (the memory limit's range). Imported by
  export/scan.py (ScanSettings, resolve_workers), export/render.py and export/pipeline.py
  (ScanSettings, validate_settings, settings_for_profile), application/storage.py (ScanSettings for
  last-used settings and profiles), cli.py (presets, normalize_extension, AUTO_WORKERS,
  MAX_WORKERS), gui/state.py and gui/extras_tab.py (presets, core detection, worker
  limits, reserved names), gui/build_tab.py (the profile list), and application/activity.py
  (ScanSettings).

Settings / parameters
---------------------
Presets differ only in extensions, size limits, which detail sections are on, the skipped-
  detail cap, and required completeness; everything else is shared. The four overview sections
  added in v4.7.0 (include_table_of_contents, include_export_settings, include_type_summary,
  include_largest_files) are all on in archive; standard turns on only the type summary. Settings saved
  by an earlier release have none of the four keys and load with them on, like every other output
  section a file does not mention, so a saved standard profile shows them until it is picked again. Standard: 350000 bytes
  per file, 5000000 total, no hashes/line counts/contents/skipped details, completeness not
  required. Archive (the default): 2000000 per file, 100000000 total, everything on,
  completeness required. Both enable ZIP and redaction, disable Git State, and use
  workers='auto'. max_memory_percent (v4.8.0) is the share of physical memory an export may plan for:
  a whole number from MIN_MEMORY_PERCENT (1) to MAX_MEMORY_PERCENT (100), default 60 in both presets
  (v4.8.0 allowed 5 to 60). max_memory_mb (v4.9.0) sets the limit in MB (1 MB = 1,000,000 bytes)
  instead: 0 (NO_MEMORY_MB, the default) uses the percent, any other value must be at least
  MIN_MEMORY_MB (64) and replaces it. Settings saved before v4.9.0 have no max_memory_mb and load
  with 0, so their percent still applies; settings saved before v4.8.0 load with 60%.

workers is 'auto' or a whole number 1-MAX_WORKERS (32). 'auto' runs one thread per logical
  core the OS reports for this process; an explicit count is clamped to that, so a profile
  saved on a 16-core machine runs 4 threads on a 4-core one. The requested value is what gets
  saved; the resolved count is reported in each export.

Brisart Custom Code (BCC) is supported by both presets. BCC_LANGUAGE_EXTENSIONS (.bcc source,
  .bccdoc documents, .bccv value files, .bccpkg packages) are in standard and therefore in
  archive. BCC_RECORDED_EXTENSIONS (.args, .exit, .expected, .input: what each recorded command
  test runs and must print; .seal and .sha256: the seed's seal and hash) and
  BCC_RESULT_EXTENSIONS (.out, .err: what `bcc verify` wrote for each test) and
  BCC_RECORD_EXTENSIONS (.led ledger, .chain and .code run log, .history revision history: what bcc
  records about its own runs) are archive only,
  because those names also turn up in projects that are not BCC. build/ stays excluded, but in
  a BCC repository root export/scan.py reads its results: the files directly in build/ and in
  the newest build/output/runs/<run>/ whose extension is in BCC_RESULT_FILE_EXTENSIONS and is
  included. Since v4.9.0 the archive profile includes .exe (PROGRAM_EXTENSIONS) and .exe is no longer
  an excluded suffix, so the seed's bcc.exe is exported: its exact bytes and hash go into the ZIP and
  the manifest, and PROJECT_CONTEXT.md lists it as a binary file without its contents. Like any file
  it must fit in max_file_bytes, or the archive profile's completeness check stops the export.
  BCC_GENERATED_DIRS (.bcc-runlog, .bcc-revisions, .bcc-lease, .bcc-tmp) are what bcc writes
  beside a repository (the run log, revision history, leases, and scratch files) and are in
  DEFAULT_EXCLUDE_DIRS, so run log and revision history files are exported only after those two
  names are removed from Excluded folders (Expert Mode); the .bcc-ledger-<version> folders are not
  excluded, so the archive profile exports the ledger. A compiled .bccbin is not an included
  extension. The BCC signing keys
  live outside a repository (BCC_KEYRING, else %USERPROFILE%\\.bcc-keys) as .key files, and
  .key is an excluded suffix, so an export of a repository holds no key.

scan_archives is an on/off switch, off in both presets: when on, the export ends with an Archive
  Contents section holding every file inside the project's ZIP, TAR, 7z, RAR, and other archives
  (export/archives.py). archive_depth is how many layers of archives inside archives are opened:
  a whole number from 1 to MAX_ARCHIVE_DEPTH (99) or UNLIMITED_DEPTH ("unlimited"), default
  DEFAULT_ARCHIVE_DEPTH (10) in both presets. Settings saved before v4.6.0 have neither key and
  load with scanning off and depth 10. Archive text uses the existing max_file_bytes,
  max_total_bytes, and redact_sensitive_lines settings and adds no extension or exclusion.
max_context_chars is the most characters one context file may hold: NO_CONTEXT_LIMIT (0, the
  default in both presets) writes one PROJECT_CONTEXT.md as before, and any other value must be at
  least MIN_CONTEXT_CHARS (10,000), so a typo cannot produce thousands of files. Five expert output
  switches (v4.8.0) are on in both presets: include_export_summary, include_completeness_check (the
  section only; require_complete_source still decides whether an export stops), include_skip_summary,
  write_manifest, and write_summary_file. Settings saved earlier have none of these six keys and load
  with no limit and every switch on.
CREDENTIAL_FILES (.npmrc, .pypirc, .netrc, .git-credentials, SSH private key names, credentials.json,
  client_secret.json, service-account.json, secrets.json/.yaml/.yml, and similar) are in
  DEFAULT_EXCLUDE_FILES, and CREDENTIAL_SUFFIXES (.ppk, .jks, .keystore, .kdbx, .p8) in
  DEFAULT_EXCLUDE_SUFFIXES, in both presets. SECRET_SUFFIXES is every excluded suffix that marks a
  key or certificate; export/archives.py uses it to withhold such files inside archives.
DEFAULT_EXCLUDE_DIRS keeps "updates": installs older than v4.0.1 kept self-update downloads and
  full application backups there, and exporting this tool's own folder must not pick them up.

Edge cases
----------
from_jsonable never raises for bad field values: wrong types are dropped and fall back to the
  raw dataclass defaults, booleans are never accepted as integers, integer strings and
  integral floats are converted, and strings like '--5' are dropped. Unknown keys are
  ignored. Settings saved before v4.0.0 have no workers key and load as 'auto'; a number
  saved by v4.0.x (usually the old default 4) is kept as an explicit choice.

validate_settings returns a validated deep copy and raises ValueError for an unsupported
  profile, a nonpositive or non-int size limit, a workers value other than 'auto' or 1-32
  (including True, 2.0, and '4'), an archive_depth other than 'unlimited' or 1-99, an empty
  output folder name, an empty extension list, an
  extension or suffix without a leading dot (or a lone "."), a folder or file exclusion containing a
  path separator, and a max_context_chars other than 0 or a whole number of at least
  MIN_CONTEXT_CHARS (True and "20000" included), a max_memory_percent outside 1-100, and a
  max_memory_mb other than 0 or at least MIN_MEMORY_MB. Those last three would otherwise be accepted and silently do nothing. Core
  detection never returns less than 1.

Known limitations
-----------------
Settings saved before v4.4.0 (last-used settings, custom profiles) hold their own lists, so at
  the first start of v4.4.0 application/storage.py's upgrade_saved_lists_once adds the BCC names
  to them once (upgrade_saved_lists here does the adding, and SAVED_LISTS_KEY marks an entry as
  done; v4.5.0 raised it to 2 so archive entries also get .out and .err, v4.7.0 to 3 for .led, .chain, .code, and .history,
  v4.8.0 to 4, which adds CREDENTIAL_FILES and CREDENTIAL_SUFFIXES to the exclusions of every entry, and v4.9.0
  to 5, which adds .exe to archive entries' extensions and removes it from every entry's excluded suffixes). Apart from that one removal it only adds: archive
  entries get the language, recorded, and result extensions, standard entries only the
  language ones, every entry the generated folders; a name removed afterwards stays removed. A .bccpkg or other BCC file is read as UTF-8 text for PROJECT_CONTEXT.md (invalid bytes become replacement
  characters); the ZIP and the hashes always hold the exact bytes.

Raw ScanSettings() is not a preset: its extension and exclusion sets are empty, so it fails
  validation. Use settings_for_profile. Validation does not lowercase extensions (the scanner
  compares case-insensitively) and does not check the output folder (export/pipeline.py does).

Core counts are logical processors (hyper-threads count individually). On Windows and macOS
  before Python 3.13, the count is machine-wide and ignores CPU affinity.

Examples
--------
Usage from the directory containing run.py:

    from export.settings import ScanSettings, resolve_workers, settings_for_profile

    settings = settings_for_profile("archive")
    assert settings.workers == "auto" and settings.require_complete_source
    restored = ScanSettings.from_jsonable(settings.to_jsonable())
    assert restored == settings
    assert resolve_workers("auto", cores=8) == 8
    assert resolve_workers(16, cores=4) == 4
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
from typing import Any
import os

from application.identity import EXPORTS_DIRNAME, OUTPUT_FILENAMES, STATE_FILENAMES
from export.memory import DEFAULT_MEMORY_PERCENT, MAX_MEMORY_PERCENT, MIN_MEMORY_MB, MIN_MEMORY_PERCENT, NO_MEMORY_MB

UNLIMITED_DEPTH = "unlimited"
MAX_ARCHIVE_DEPTH = 99
DEFAULT_ARCHIVE_DEPTH = 10
AUTO_WORKERS = "auto"
MAX_WORKERS = 32
# max_context_chars: 0 writes one PROJECT_CONTEXT.md of any length; any other value is the most characters
# one context file may hold, and must be at least MIN_CONTEXT_CHARS so a typo cannot produce thousands of files.
NO_CONTEXT_LIMIT = 0
MIN_CONTEXT_CHARS = 10_000

PROFILE_STANDARD = "standard"
PROFILE_ARCHIVE = "archive"
DEFAULT_PROFILE = PROFILE_ARCHIVE
VALID_PROFILES = frozenset({PROFILE_STANDARD, PROFILE_ARCHIVE})

# Brisart Custom Code (BCC). The language's own files are in both presets: source, documents,
# value files, and packages. The files a BCC repository records beside its source (what each
# command test runs, what it must print and return, the seed's hash and seal) are archive only,
# because names such as .input, .exit, and .sha256 also turn up in projects that are not BCC.
BCC_LANGUAGE_EXTENSIONS = frozenset({".bcc", ".bccdoc", ".bccv", ".bccpkg"})
BCC_RECORDED_EXTENSIONS = frozenset({".args", ".exit", ".expected", ".input", ".seal", ".sha256"})
# What `bcc verify` and `bcc test` write into build/: each test executable's output
# (build/NAME-tests.out), each command test's output and errors (build/command.out, .err), and
# the audit and evidence checks. Archive only, for the same reason as the recorded files. build/
# stays an excluded folder; export/scan.py reads only these results from it (BCC_RESULT_FOLDER).
BCC_RESULT_EXTENSIONS = frozenset({".out", ".err"})
# What BCC records about its own runs: the ledger (.led, one file per process in .bcc-ledger-<version>),
# the run log (.chain and .code, in .bcc-runlog), and the revision history (.history, in .bcc-revisions).
# Archive only, like the results. .bcc-ledger-* is not an excluded folder, so ledger files are exported
# as soon as .led is included; .bcc-runlog and .bcc-revisions are still excluded folders (BCC_GENERATED_DIRS),
# because they grow without bound and an overrun of the total limit fails required completeness.
BCC_RECORD_EXTENSIONS = frozenset({".led", ".chain", ".code", ".history"})
# Inside a BCC repository root (a cli.bcc file and a seed folder beside it), the files directly in
# build/ and in the newest build/output/runs/<run>/ folder (where BCC Studio.bat keeps each run's
# results) are exported when their extension is one of these and is also an included extension:
# the results above, the launch log (build/studio-launch.txt), and crash reports and evidence
# (.bccdoc). Every other file there (executables, caches, older runs) is still left out.
BCC_RESULT_FOLDER = "build"
BCC_RESULT_RUNS = ("output", "runs")
BCC_RESULT_FILE_EXTENSIONS = BCC_RESULT_EXTENSIONS | {".txt", ".bccdoc"}
# Generated beside a BCC repository by bcc itself (the run log, revision history, leases, and
# scratch files). Not source, and a record of one machine, so exports leave them out.
BCC_GENERATED_DIRS = frozenset({".bcc-runlog", ".bcc-revisions", ".bcc-lease", ".bcc-tmp"})
# Saved settings (last-used settings and custom profiles) carry the version of the built-in lists
# they were saved with. Entries without it were saved before the BCC lists existed; upgrade_saved_lists
# adds the BCC entries to them once.
SAVED_LISTS_KEY = "lists_version"
SAVED_LISTS_VERSION = 5
# Files that hold credentials by convention: package-registry and Git credential stores, SSH private keys, and
# the JSON and YAML key files cloud SDKs and frameworks write. Several of them end in an included extension
# (.json, .yml, .yaml), so without these names an archive export would embed them. Excluded in both presets and,
# from SAVED_LISTS_VERSION 4, added once to settings saved earlier.
CREDENTIAL_FILES = frozenset({
    ".npmrc", ".pypirc", ".netrc", "_netrc", ".git-credentials", ".pgpass", ".htpasswd",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
    "credentials.json", "client_secret.json", "client_secrets.json", "service-account.json",
    "secrets.json", "secrets.yaml", "secrets.yml",
})
# Key stores and private-key formats not already in DEFAULT_EXCLUDE_SUFFIXES (.pem, .key, .pfx, .p12 are).
CREDENTIAL_SUFFIXES = frozenset({".ppk", ".jks", ".keystore", ".kdbx", ".p8"})
# Every excluded suffix that marks a key or certificate. Inside archives, a file with one of these suffixes (while
# the suffix is still excluded) is listed without its contents, as is a file named in the excluded files list;
# other excluded suffixes (images, binaries, databases) are binary and are listed as such.
SECRET_SUFFIXES = frozenset({".pem", ".key", ".crt", ".pfx", ".p12"}) | CREDENTIAL_SUFFIXES
STANDARD_EXTENSIONS = frozenset({
    ".py", ".json", ".csv", ".txt", ".md", ".toml", ".ini", ".cfg",
    ".yaml", ".yml", ".html", ".css", ".js", ".ts", ".tsx", ".jsx",
    ".sql", ".xml", ".bat", ".ps1", ".sh", ".gitignore", ".dockerignore",
}) | BCC_LANGUAGE_EXTENSIONS
# Windows programs, kept byte for byte in the ZIP; the context file lists them without their contents.
PROGRAM_EXTENSIONS = frozenset({".exe"})
ARCHIVE_EXTENSIONS = STANDARD_EXTENSIONS | BCC_RECORDED_EXTENSIONS | BCC_RESULT_EXTENSIONS | BCC_RECORD_EXTENSIONS | PROGRAM_EXTENSIONS | {
    ".rst", ".log", ".env.example", ".sample", ".template", ".lock",
    ".java", ".c", ".cpp", ".h", ".hpp", ".cs", ".go", ".rs", ".rb",
    ".php", ".swift", ".kt", ".kts", ".r", ".m", ".mm", ".pl", ".lua",
}
DEFAULT_EXCLUDE_DIRS = frozenset({
    ".git", ".venv", "venv", "env", "__pycache__", ".mypy_cache",
    ".pytest_cache", "node_modules", "build", "dist", ".idea",
    ".vscode", "updates", EXPORTS_DIRNAME, *BCC_GENERATED_DIRS,
})
DEFAULT_EXCLUDE_FILES = frozenset({
    *OUTPUT_FILENAMES, *STATE_FILENAMES,
    ".env", ".env.local", ".env.development", ".env.production", ".env.test",
    *CREDENTIAL_FILES,
})
DEFAULT_EXCLUDE_SUFFIXES = frozenset({
    ".pem", ".key", ".crt", ".pfx", ".p12", ".sqlite", ".db",
    ".dll", ".so", ".dylib", ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".ico", ".pdf", ".zip", ".7z", ".rar", *CREDENTIAL_SUFFIXES,
})

_PRESETS: dict[str, dict[str, Any]] = {
    PROFILE_STANDARD: dict(
        include_extensions=STANDARD_EXTENSIONS, max_file_bytes=350_000, max_total_bytes=5_000_000,
        include_hashes=False, include_line_counts=False, include_file_contents=False,
        include_skipped_details=False, skipped_details_limit=100, require_complete_source=False,
        include_table_of_contents=False, include_export_settings=False, include_type_summary=True, include_largest_files=False,
    ),
    PROFILE_ARCHIVE: dict(
        include_extensions=ARCHIVE_EXTENSIONS, max_file_bytes=2_000_000, max_total_bytes=100_000_000,
        include_hashes=True, include_line_counts=True, include_file_contents=True,
        include_skipped_details=True, skipped_details_limit=1000, require_complete_source=True,
        include_table_of_contents=True, include_export_settings=True, include_type_summary=True, include_largest_files=True,
    ),
}

_SET_FIELDS = ("include_extensions", "exclude_dirs", "exclude_files", "exclude_suffixes")
_INT_FIELDS = ("max_file_bytes", "max_total_bytes", "skipped_details_limit", "git_state_commit_limit", "max_context_chars", "max_memory_percent", "max_memory_mb")
_BOOL_FIELDS = (
    "include_snapshot_zip", "redact_sensitive_lines", "include_hashes", "include_line_counts",
    "include_folder_tree", "include_file_index", "include_file_contents", "include_skipped_details",
    "include_table_of_contents", "include_export_settings", "include_type_summary", "include_largest_files",
    "timestamped_export_folder", "require_complete_source", "include_git_state", "scan_archives",
    "include_export_summary", "include_completeness_check", "include_skip_summary", "write_manifest", "write_summary_file",
)
_STR_FIELDS = ("profile", "output_dir_name")


@dataclass(slots=True)
class ScanSettings:
    profile: str = PROFILE_STANDARD
    output_dir_name: str = EXPORTS_DIRNAME
    include_extensions: set[str] = field(default_factory=set)
    exclude_dirs: set[str] = field(default_factory=set)
    exclude_files: set[str] = field(default_factory=set)
    exclude_suffixes: set[str] = field(default_factory=set)
    max_file_bytes: int = 350_000
    max_total_bytes: int = 5_000_000
    include_snapshot_zip: bool = True
    redact_sensitive_lines: bool = True
    include_hashes: bool = True
    include_line_counts: bool = True
    include_folder_tree: bool = True
    include_file_index: bool = True
    include_file_contents: bool = True
    include_skipped_details: bool = True
    include_table_of_contents: bool = True
    include_export_settings: bool = True
    include_type_summary: bool = True
    include_largest_files: bool = True
    # Expert output switches (v4.8.0). On in both presets; settings saved earlier have none of them and load on.
    include_export_summary: bool = True
    include_completeness_check: bool = True
    include_skip_summary: bool = True
    write_manifest: bool = True
    write_summary_file: bool = True
    timestamped_export_folder: bool = True
    skipped_details_limit: int = 250
    require_complete_source: bool = False
    include_git_state: bool = False
    scan_archives: bool = False
    archive_depth: int | str = DEFAULT_ARCHIVE_DEPTH
    git_state_commit_limit: int = 5
    workers: int | str = AUTO_WORKERS
    max_context_chars: int = NO_CONTEXT_LIMIT
    max_memory_percent: int = DEFAULT_MEMORY_PERCENT
    max_memory_mb: int = NO_MEMORY_MB

    def to_jsonable(self) -> dict[str, Any]:
        data = asdict(self)
        for name in _SET_FIELDS:
            data[name] = sorted(data[name])
        return data

    @classmethod
    def from_jsonable(cls, data: dict[str, Any]) -> "ScanSettings":
        kept: dict[str, Any] = {}
        for name, value in data.items():
            if name in _SET_FIELDS and isinstance(value, (list, tuple, set)):
                kept[name] = {item for item in value if isinstance(item, str)}
            elif name in _INT_FIELDS and (number := _parse_int(value)) is not None:
                kept[name] = number
            elif name in _BOOL_FIELDS and isinstance(value, bool):
                kept[name] = value
            elif name in _STR_FIELDS and isinstance(value, str):
                kept[name] = value
            elif name == "workers" and (workers := _parse_workers(value)) is not None:
                kept[name] = workers
            elif name == "archive_depth" and (depth := parse_archive_depth(value)) is not None:
                kept[name] = depth
        return cls(**kept)


def upgrade_saved_lists(raw: Any) -> bool:
    """
    Bring one saved settings entry (the JSON of last-used settings or of a custom profile)
    up to the current built-in lists, in place, and return whether anything changed. Each
    version's additions are applied once, from the version the entry was saved with: version
    1 adds the BCC language extensions and the generated BCC folders, and the recorded BCC
    extensions when the entry was saved from the archive profile; version 2 adds the BCC
    result extensions (.out, .err) to archive entries; version 3 adds the BCC record extensions (.led,
    .chain, .code, .history) to archive entries; version 4 adds CREDENTIAL_FILES to the excluded files
    and CREDENTIAL_SUFFIXES to the excluded suffixes of every entry; version 5 adds .exe to the included
    extensions of archive entries and removes .exe from the excluded suffixes of every entry (the only
    name an upgrade has ever removed, because an excluded .exe would cancel the new extension). An
    entry already marked with SAVED_LISTS_VERSION is left alone, so a name added or removed afterwards
    stays that way. A list that is missing or is not a list of text is left
    as it is.
    """
    if not isinstance(raw, dict):
        return False
    marker = raw.get(SAVED_LISTS_KEY)
    saved = marker if isinstance(marker, int) and not isinstance(marker, bool) else 0
    if saved >= SAVED_LISTS_VERSION:
        return False
    archive = raw.get("profile") == PROFILE_ARCHIVE
    extensions: frozenset[str] = frozenset()
    folders: frozenset[str] = frozenset()
    if saved < 1:
        extensions = BCC_LANGUAGE_EXTENSIONS | (BCC_RECORDED_EXTENSIONS if archive else frozenset())
        folders = BCC_GENERATED_DIRS
    if saved < 2 and archive:
        extensions = extensions | BCC_RESULT_EXTENSIONS
    if saved < 3 and archive:
        extensions = extensions | BCC_RECORD_EXTENSIONS
    if saved < 5 and archive:
        extensions = extensions | PROGRAM_EXTENSIONS
    files: frozenset[str] = CREDENTIAL_FILES if saved < 4 else frozenset()
    suffixes: frozenset[str] = CREDENTIAL_SUFFIXES if saved < 4 else frozenset()
    # Version 5 is the one removal: .exe stops being an excluded suffix, or the extension added above would do nothing.
    removed_suffixes: frozenset[str] = PROGRAM_EXTENSIONS if saved < 5 else frozenset()
    for name, additions, removals in (
        ("include_extensions", extensions, frozenset()), ("exclude_dirs", folders, frozenset()),
        ("exclude_files", files, frozenset()), ("exclude_suffixes", suffixes, removed_suffixes),
    ):
        current = raw.get(name)
        if isinstance(current, list) and all(isinstance(item, str) for item in current):
            raw[name] = sorted((set(current) | additions) - removals)
    raw[SAVED_LISTS_KEY] = SAVED_LISTS_VERSION
    return True


def _parse_int(value: Any) -> int | None:
    # bool is an int subclass; a saved true/false is never a valid count or limit.
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        digits = text[1:] if text.startswith("-") else text
        if digits.isdigit():
            return int(text)
    return None


def parse_archive_depth(value: Any) -> int | str | None:
    """A depth from saved settings, a profile, or the command line: 1-99, 'unlimited', or None when it is neither."""
    if isinstance(value, str):
        text = value.strip().lower()
        if text == UNLIMITED_DEPTH:
            return UNLIMITED_DEPTH
        value = text
    number = _parse_int(value)
    if number is not None and 1 <= number <= MAX_ARCHIVE_DEPTH:
        return number
    return None


def _parse_workers(value: Any) -> int | str | None:
    if isinstance(value, str) and value.strip().lower() == AUTO_WORKERS:
        return AUTO_WORKERS
    return _parse_int(value)


def settings_for_profile(profile: str) -> ScanSettings:
    profile = profile.lower().strip()
    if profile not in _PRESETS:
        raise ValueError(f"Invalid profile: {profile}")
    preset = {name: set(value) if isinstance(value, frozenset) else value for name, value in _PRESETS[profile].items()}
    return ScanSettings(
        profile=profile,
        exclude_dirs=set(DEFAULT_EXCLUDE_DIRS),
        exclude_files=set(DEFAULT_EXCLUDE_FILES),
        exclude_suffixes=set(DEFAULT_EXCLUDE_SUFFIXES),
        include_snapshot_zip=True,
        redact_sensitive_lines=True,
        include_folder_tree=True,
        include_file_index=True,
        timestamped_export_folder=True,
        include_git_state=False,
        git_state_commit_limit=5,
        workers=AUTO_WORKERS,
        **preset,
    )


def validate_settings(settings: ScanSettings) -> ScanSettings:
    settings = deepcopy(settings)
    if settings.profile not in VALID_PROFILES:
        raise ValueError(f"Unsupported profile: {settings.profile!r}.")
    for name in ("max_file_bytes", "max_total_bytes"):
        value = getattr(settings, name)
        if type(value) is not int or value <= 0:
            raise ValueError(f"{name} must be a positive integer (got {value!r}).")
    workers = settings.workers
    if workers != AUTO_WORKERS and (type(workers) is not int or not 1 <= workers <= MAX_WORKERS):
        raise ValueError(f"workers must be 'auto' or a whole number from 1 to {MAX_WORKERS} (got {workers!r}).")
    chars = settings.max_context_chars
    if type(chars) is not int or (chars != NO_CONTEXT_LIMIT and chars < MIN_CONTEXT_CHARS):
        raise ValueError(
            f"max_context_chars must be 0 (no limit) or a whole number of at least {MIN_CONTEXT_CHARS} (got {chars!r})."
        )
    memory = settings.max_memory_percent
    if type(memory) is not int or not MIN_MEMORY_PERCENT <= memory <= MAX_MEMORY_PERCENT:
        raise ValueError(
            f"max_memory_percent must be a whole number from {MIN_MEMORY_PERCENT} to {MAX_MEMORY_PERCENT} (got {memory!r})."
        )
    megabytes = settings.max_memory_mb
    if type(megabytes) is not int or (megabytes != NO_MEMORY_MB and megabytes < MIN_MEMORY_MB):
        raise ValueError(
            f"max_memory_mb must be 0 (use max_memory_percent) or a whole number of at least {MIN_MEMORY_MB} (got {megabytes!r})."
        )
    depth = settings.archive_depth
    if depth != UNLIMITED_DEPTH and (type(depth) is not int or not 1 <= depth <= MAX_ARCHIVE_DEPTH):
        raise ValueError(f"archive_depth must be 'unlimited' or a whole number from 1 to {MAX_ARCHIVE_DEPTH} (got {depth!r}).")
    # Each of these would otherwise be accepted and then silently do nothing (or export nothing).
    if not settings.include_extensions:
        raise ValueError("include_extensions is empty, so nothing would be exported. Add at least one extension such as .py.")
    for name in ("include_extensions", "exclude_suffixes"):
        for item in sorted(getattr(settings, name)):
            if not item.startswith(".") or item == ".":
                raise ValueError(f"{name} entry {item!r} must start with a dot (for example '.py') and name a suffix after it.")
    for name in ("exclude_dirs", "exclude_files"):
        for item in sorted(getattr(settings, name)):
            if "/" in item or "\\" in item:
                raise ValueError(
                    f"{name} entry {item!r} must be a single name, not a path: the scanner compares one "
                    "folder or file name at a time, so a path would never match."
                )
    if not isinstance(settings.output_dir_name, str) or not settings.output_dir_name.strip():
        raise ValueError("Output folder name cannot be empty.")
    settings.output_dir_name = settings.output_dir_name.strip()
    return settings


def normalize_extension(value: str) -> str:
    value = value.strip().lower()
    if value and not value.startswith("."):
        return f".{value}"
    return value


def detect_cpu_cores() -> int:
    # process_cpu_count (3.13+) and sched_getaffinity (Linux) respect CPU affinity;
    # cpu_count is machine-wide and is the fallback elsewhere, including Windows.
    counter = getattr(os, "process_cpu_count", None)
    if counter is not None:
        count = counter()
    elif hasattr(os, "sched_getaffinity"):
        try:
            count = len(os.sched_getaffinity(0))
        except OSError:
            count = os.cpu_count()
    else:
        count = os.cpu_count()
    return max(1, count or 1)


def worker_limit(cores: int | None = None) -> int:
    return min(cores if cores is not None else detect_cpu_cores(), MAX_WORKERS)


def resolve_workers(requested: int | str, cores: int | None = None) -> int:
    limit = worker_limit(cores)
    if requested == AUTO_WORKERS:
        return limit
    return max(1, min(int(requested), limit))
