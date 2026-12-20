"""
File: application/identity.py

Purpose
-------
Hold Project Context Helper's identity (name, version, author, affiliation within Brisart
  Research Archive) and the name of every file and folder the application itself writes:
  export outputs, persisted state files, and the internal .pch- prefix. These names live in
  one leaf module because three owners need the same list: the export pipeline writes the
  outputs, application/storage.py writes the state files, and the scanner must recognise all
  of them so the tool never exports its own files.

Communication / relationships
-----------------------------
Imports nothing, from the application or the standard library. Imported by cli.py (version
  banner), export/settings.py (default exclusions), export/render.py (attribution and
  output names), export/pipeline.py (output names), export/scan.py (internal prefix),
  application/storage.py (state file names), gui/state.py (default output folder), and
  gui/window.py and gui/about_tab.py (attribution), export/context_parts.py (part names),
  gui/exports_tab.py (which output files an export folder holds), and application/activity.py and
  application/schedule.py (ACTIVITY_LOG_FILENAME, SCHEDULE_FILENAME). It is a leaf so the engine can import
  it without loading application/storage.py.

Settings / parameters
---------------------
APP_VERSION is 4.9.0. STATE_VENDOR_DIRNAME and STATE_APP_DIRNAME name the per-user folder
  where the state files live (for example %APPDATA%\\Brisart Research Archive\\Project Context Helper); the vendor
  folder is shared with other Brisart Research Archive tools. AUTHOR and AFFILIATION are written into every export and shown in the
  GUI. EXPORTS_DIRNAME is the default output folder inside the selected project, and each
  timestamped export inside it is named EXPORT_FOLDER_PREFIX plus the time. Any file or
  folder whose name starts with INTERNAL_NAME_PREFIX is skipped by the scanner. With a
  character limit the context is written as PROJECT_CONTEXT.md, PROJECT_CONTEXT_2.md,
  PROJECT_CONTEXT_3.md, ... (context_part_filename); is_context_part_filename recognises
  the continuation names so the scanner and flat-output publishing can tell them apart.
  SCHEDULE_FILENAME (automatic_exports.json) and ACTIVITY_LOG_FILENAME (pch_activity.log) are state
  files like the others, so they are in STATE_FILENAMES and therefore excluded from every export.

Edge cases
----------
Renaming an output or state file, or either state folder name, here changes where existing
  users' data is looked for; state written under an old name would be silently ignored. The
  current file names are unchanged since v3.x for that reason. The state file names stay in
  the scanner's default exclusions even though the files no longer sit beside run.py,
  because copies left there by an older release must still never be exported.

Known limitations
-----------------
INTERNAL_NAME_PREFIX is a naming convention, not a security boundary: a project file that
  happens to start with .pch- is never exported. The same holds for the continuation names
  of a split context (is_context_part_filename): while PROJECT_CONTEXT.md is an excluded file,
  a project file named PROJECT_CONTEXT_2.md is excluded with it.

Examples
--------
Usage from the directory containing run.py:

    from application.identity import APP_NAME, APP_VERSION, CONTEXT_FILENAME, context_part_filename
    print(f"{APP_NAME} v{APP_VERSION} writes {CONTEXT_FILENAME}")
    assert context_part_filename(2) == "PROJECT_CONTEXT_2.md"
"""

APP_NAME = "Project Context Helper"
APP_VERSION = "4.9.0"
AUTHOR = "Jason Brisart"
AFFILIATION = "Brisart Research Archive"

# Export outputs, written into <project>/<EXPORTS_DIRNAME>/project_context_<timestamp>/.
EXPORTS_DIRNAME = "PROJECT_CONTEXT_EXPORTS"
CONTEXT_FILENAME = "PROJECT_CONTEXT.md"
MANIFEST_FILENAME = "PROJECT_MANIFEST.json"
SUMMARY_FILENAME = "PROJECT_SUMMARY.txt"
SETTINGS_FILENAME = "PROJECT_CONTEXT_SETTINGS.json"
SNAPSHOT_FILENAME = "PROJECT_SNAPSHOT.zip"
OUTPUT_FILENAMES = (CONTEXT_FILENAME, MANIFEST_FILENAME, SUMMARY_FILENAME, SETTINGS_FILENAME, SNAPSHOT_FILENAME)
# With a character limit, PROJECT_CONTEXT.md continues in PROJECT_CONTEXT_2.md, PROJECT_CONTEXT_3.md, ...
CONTEXT_STEM, CONTEXT_SUFFIX = CONTEXT_FILENAME.rsplit(".", 1)[0], "." + CONTEXT_FILENAME.rsplit(".", 1)[1]
# Export folders the pipeline creates inside the output folder are named <EXPORT_FOLDER_PREFIX><timestamp>.
EXPORT_FOLDER_PREFIX = "project_context_"


def context_part_filename(number: int) -> str:
    """The file that holds part number of the context: 1 is PROJECT_CONTEXT.md, 2 is PROJECT_CONTEXT_2.md, and so on."""
    return CONTEXT_FILENAME if number <= 1 else f"{CONTEXT_STEM}_{number}{CONTEXT_SUFFIX}"


def is_export_output_name(name: str) -> bool:
    """
    True for what this tool writes directly inside an output folder: export folders (project_context_*),
    the output files and context parts of a flat export, and .pch- staging entries. Only entries of the
    output folder itself are checked against this; anything else there is a project file like any other.
    """
    return (
        name.startswith(INTERNAL_NAME_PREFIX) or name.startswith(EXPORT_FOLDER_PREFIX)
        or name in OUTPUT_FILENAMES or is_context_part_filename(name)
    )


def is_context_part_filename(name: str) -> bool:
    """True for PROJECT_CONTEXT_<n>.md with n of 2 or more (any case), the continuation files of a split context."""
    lowered, stem, suffix = name.lower(), CONTEXT_STEM.lower() + "_", CONTEXT_SUFFIX.lower()
    if not (lowered.startswith(stem) and lowered.endswith(suffix)):
        return False
    number = lowered[len(stem):-len(suffix)]
    return number.isascii() and number.isdigit() and not number.startswith("0") and int(number) >= 2

# Persisted state, written beside run.py (or the executable, or PCH_STATE_DIR).
# Per-user folder for the state files: <config root>/<vendor>/<app>. The vendor folder is
# shared with other Brisart Research Archive tools, so it must not change.
STATE_VENDOR_DIRNAME = "Brisart Research Archive"
STATE_APP_DIRNAME = "Project Context Helper"
APP_SETTINGS_FILENAME = "app_settings.json"
LAST_SETTINGS_FILENAME = "last_export_settings.json"
CUSTOM_PROFILES_FILENAME = "custom_profiles.json"
BUILD_HISTORY_FILENAME = "build_history.json"
SCHEDULE_FILENAME = "automatic_exports.json"
ACTIVITY_LOG_FILENAME = "pch_activity.log"
STATE_FILENAMES = (
    APP_SETTINGS_FILENAME, LAST_SETTINGS_FILENAME, CUSTOM_PROFILES_FILENAME, BUILD_HISTORY_FILENAME,
    SCHEDULE_FILENAME, ACTIVITY_LOG_FILENAME,
)

# Prefix for this tool's staging folders, temp files, and lock file.
INTERNAL_NAME_PREFIX = ".pch-"
