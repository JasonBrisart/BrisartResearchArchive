"""
File: engine/app_info.py

Purpose
-------
Name everything ArchiveSnapshot shares by name: the application identity, the store folder and
  every file a snapshot, the daily runner, the Project Context Helper inbox, and the saved
  window settings are called, and the default scan exclusions. Other files import these
  constants instead of repeating the strings, so a file name is spelled in exactly one place.

Communication / relationships
-----------------------------
Imports APP_VERSION from version.py (the single place the version is written). Imported by every
  other engine/ module, by automation/daily_snapshot_runner.py, by ui/, and by cli.py. It has
  no other dependencies.

Settings / parameters
---------------------
STORE_DIRNAME, the *_FILENAME values, and BUILD_DIR_PREFIX name what is written on disk.
  DEFAULT_EXCLUDED_DIRS, DEFAULT_EXCLUDED_FILES and DEFAULT_EXCLUDED_SUFFIXES are the starting
  point for ArchiveSettings; each snapshot records the lists it actually used in
  ARCHIVE_SETTINGS.json and the manifest. STATE_ENV_VAR names the environment variable that
  moves the window's saved state (ui/app_settings.py).

Edge cases
----------
Changing a *_FILENAME value changes where new files are written but not how old snapshots are
  read: discovery looks for MANIFEST_FILENAME inside folders that match the dated layout.
  SNAPSHOT_ACTIVE (PROJECT_CONTEXT_ACTIVE_DIRNAME) is excluded from the scan since 3.0.0
  because its files are copied into the snapshot as the Project Context Helper bundle;
  snapshots made by earlier versions still contain those files as ordinary source files.
  REPOSITORY_NAME ("BrisartResearchArchive", one word, as the repository is named) is written into every new manifest as
  repository_name and into the summary, the command line output and the About tab as "Part of
  ..."; snapshots made before 3.0.2 hold an earlier value (BrisartPreservationTools, or Brisart Research
  Archive in 3.0.1), and nothing
  reads that field back, so they stay valid.

Known limitations
-----------------
Exclusions match a folder or file name anywhere in the tree, not a path, so a folder named
  build is skipped at every depth. They can be changed per snapshot in the settings, not
  per folder.

Examples
--------
    from engine.app_info import APP_NAME, APP_VERSION, STORE_DIRNAME

    print(f"{APP_NAME} {APP_VERSION} writes snapshots under <folder>/{STORE_DIRNAME}/")
"""

from __future__ import annotations

from version import __version__ as APP_VERSION  # re-exported: other modules import APP_VERSION from here

APP_NAME = "ArchiveSnapshot"
AUTHOR = "Jason Brisart"
REPOSITORY_NAME = "BrisartResearchArchive"

APP_TAGLINE = (
    "Local-first calendar-based archival snapshot tool for preserving "
    "digital collections over time."
)

# ---------------------------------------------------------------------------
# Snapshot storage
# ---------------------------------------------------------------------------
# The on-disk store where every dated snapshot lives. Named after the
# program itself (ArchiveSnapshot) rather than a generic "timeline".
STORE_DIRNAME = "ARCHIVE_SNAPSHOT"
STORE_INDEX_FILENAME = "ARCHIVE_SNAPSHOT_INDEX.json"
STORE_LOG_FILENAME = "ARCHIVE_SNAPSHOT_LOG.md"
# A snapshot is assembled in a hidden folder with this prefix inside the store and moved
# into its dated place only when it is complete. Snapshot discovery ignores these folders.
BUILD_DIR_PREFIX = ".build-"
# A build folder this old (in seconds) is treated as left behind by a crashed run.
STALE_BUILD_SECONDS = 24 * 60 * 60

# ---------------------------------------------------------------------------
# Snapshot outputs
# ---------------------------------------------------------------------------
SUMMARY_FILENAME = "ARCHIVE_SUMMARY.md"
MANIFEST_FILENAME = "ARCHIVE_MANIFEST.json"
HASHES_FILENAME = "HASHES.sha256"
TREE_FILENAME = "FOLDER_TREE.txt"
SETTINGS_FILENAME = "ARCHIVE_SETTINGS.json"
ZIP_FILENAME = "ARCHIVE_FILES.zip"
DIFF_FILENAME = "CHANGES_SINCE_PREVIOUS.md"
# Folder inside ARCHIVE_FILES.zip that holds the archived source files.
ZIP_FILES_PREFIX = "archive_files/"
# Written into every new manifest so a future reader can tell which layout it is reading.
MANIFEST_VERSION = 2

# ---------------------------------------------------------------------------
# GUI settings
# ---------------------------------------------------------------------------
APP_SETTINGS_FILENAME = "ARCHIVE_SNAPSHOT_SETTINGS.json"
GUI_DAILY_STATE_FILENAME = "ARCHIVE_SNAPSHOT_GUI_DAILY_STATE.json"
STATE_ENV_VAR = "ARCHIVE_SNAPSHOT_STATE_DIR"
# The per-user settings folder is shared by the Brisart tools and keeps its spaced name on purpose.
STATE_VENDOR_DIRNAME = "Brisart Research Archive"
STATE_APP_DIRNAME = "ArchiveSnapshot"

# ---------------------------------------------------------------------------
# Daily automation
# ---------------------------------------------------------------------------
DAILY_CONFIG_FILENAME = "DAILY_SNAPSHOT_CONFIG.json"
DAILY_LOG_FILENAME = "DAILY_SNAPSHOT_LOG.md"
DAILY_STATE_FILENAME = "DAILY_SNAPSHOT_STATE.json"
DAILY_LOCK_FILENAME = "DAILY_SNAPSHOT.lock"

# ---------------------------------------------------------------------------
# Project Context Helper import
# ---------------------------------------------------------------------------
PROJECT_CONTEXT_ACTIVE_DIRNAME = "SNAPSHOT_ACTIVE"
PROJECT_CONTEXT_ACTIVE_SUBDIRNAME = "PROJECT_CONTEXT_HELPER"
PROJECT_CONTEXT_DEST_DIRNAME = "PROJECT_CONTEXT_HELPER"
PROJECT_CONTEXT_INDEX_FILENAME = "PROJECT_CONTEXT_INDEX.json"
PROJECT_CONTEXT_MD_FILENAME = "PROJECT_CONTEXT.md"
PROJECT_CONTEXT_SUMMARY_FILENAME = "PROJECT_SUMMARY.txt"
PROJECT_CONTEXT_SETTINGS_FILENAME = "PROJECT_CONTEXT_SETTINGS.json"
PROJECT_CONTEXT_MANIFEST_FILENAME = "PROJECT_MANIFEST.json"
PROJECT_CONTEXT_ZIP_FILENAME = "PROJECT_SNAPSHOT.zip"

PROJECT_CONTEXT_KNOWN_FILES = {
    PROJECT_CONTEXT_MD_FILENAME,
    PROJECT_CONTEXT_SUMMARY_FILENAME,
    PROJECT_CONTEXT_SETTINGS_FILENAME,
    PROJECT_CONTEXT_MANIFEST_FILENAME,
    PROJECT_CONTEXT_ZIP_FILENAME,
}

# ---------------------------------------------------------------------------
# Default scan exclusions
# ---------------------------------------------------------------------------
DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".svn",
    ".hg",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    "node_modules",
    "build",
    "dist",
    STORE_DIRNAME,
    PROJECT_CONTEXT_ACTIVE_DIRNAME,
}

DEFAULT_EXCLUDED_FILES = {
    SUMMARY_FILENAME,
    MANIFEST_FILENAME,
    HASHES_FILENAME,
    TREE_FILENAME,
    SETTINGS_FILENAME,
    ZIP_FILENAME,
    DIFF_FILENAME,
    STORE_INDEX_FILENAME,
    STORE_LOG_FILENAME,
    DAILY_STATE_FILENAME,
    DAILY_CONFIG_FILENAME,
    DAILY_LOG_FILENAME,
    DAILY_LOCK_FILENAME,
    APP_SETTINGS_FILENAME,
    GUI_DAILY_STATE_FILENAME,
}

DEFAULT_EXCLUDED_SUFFIXES = {
    ".tmp",
    ".temp",
    ".lock",
    ".pyc",
    ".pyo",
}
