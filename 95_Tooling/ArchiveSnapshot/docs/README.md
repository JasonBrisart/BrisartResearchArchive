# ArchiveSnapshot

ArchiveSnapshot is a local-first, calendar-based archival snapshot tool in BrisartResearchArchive. It makes dated preservation snapshots of important digital folders so that future users can understand:

- what existed
- when it existed
- how it was organized
- what changed over time
- whether preserved files can be verified

It is pure Python with no third-party packages, never connects to the network, and runs from a desktop window, from the command line, or unattended on a schedule, so it suits offline and air-gapped machines. It is not generic backup software.

## Core idea

A backup answers: *Can I restore the files?* ArchiveSnapshot answers: *What existed here on this date, and is the record still intact?*

## Before you rely on a snapshot

- **A snapshot is not frozen in time.** Files are read one at a time while the folder may still be changing. A file that changes between being scanned and being written to the ZIP is detected and reported as a warning (the manifest and ZIP then agree with each other), but different files are still read at slightly different moments.
- **Verification detects damage, not forgery.** `check` compares a snapshot with itself. Someone who can edit the manifest, the hash list and the ZIP together can make them agree. Keep the manifest SHA-256 that `snapshot` prints somewhere outside the snapshot and pass it back with `--expect-manifest-sha256` to detect that.
- **Links are never followed.** A symbolic link or Windows junction is recorded as skipped (`symlink`, `symlink_directory`) so a link cannot pull a file from outside the folder into the archive.
- **Pruning deletes permanently.** `prune` is a dry run until `--apply` is given, never removes the newest snapshot, and only deletes folders that match the snapshot layout, but there is no recycle bin.

## Requirements

- Python 3 with the standard library. tkinter and a display are needed only for the window; every command-line command and the daily automation run without them.
- Read access to the folder being archived, and write access to it (snapshots are stored inside it, in `ARCHIVE_SNAPSHOT/`).

## Quick start

Run from the folder that contains `run.py`:

```bash
python run.py                                   # open the calendar window
python run.py snapshot "C:\Lab\Notebooks" --name "Notebooks"
python run.py list "C:\Lab\Notebooks"
python run.py verify "C:\Lab\Notebooks"         # how has the folder drifted since the latest snapshot?
python run.py check "C:\Lab\Notebooks"          # is the latest snapshot itself still intact?
python run.py --help
```

Before 3.0.0 the entry point was `main.py`; scheduled tasks and shortcuts that still call it must be changed to `run.py`.

## Architecture

```text
ArchiveSnapshot/
|-- run.py              entry point: starts cli.py
|-- cli.py              the command line: snapshot, list, compare, verify, check, prune, daily
|-- version.py          the one place the version is written
|-- docs/               README.md (this file) and CHANGELOG.md
|-- engine/             core logic; imports nothing from ui/ or automation/
|-- automation/         headless daily snapshot runner
|-- ui/                 the calendar window, one module per tab
`-- tests/              unit, command-line and window tests
```

There are no `__init__.py` files; modules are imported by name, for example `from engine.snapshot_builder import create_snapshot`.

**Design rule:** `engine/` never imports from `ui/` or `automation/`. Both call into `engine/` and never duplicate its logic, which is what makes a snapshot created from the window, the command line or an unattended daily job identical on disk.

### File reference

| File | Responsibility |
| --- | --- |
| [run.py](../run.py) | Entry point |
| [cli.py](../cli.py) | Commands, exit statuses, report output |
| [version.py](../version.py) | The version number |
| [engine/app_info.py](../engine/app_info.py) | Names of every file and folder the program writes; default exclusions |
| [engine/files.py](../engine/files.py) | Hashing, atomic writes, link detection, the safe-path rule, timestamps |
| [engine/settings.py](../engine/settings.py) | Settings and result dataclasses; the megabytes-to-bytes conversion |
| [engine/folder_scanner.py](../engine/folder_scanner.py) | Folder walk, exclusions, hashing, folder tree |
| [engine/snapshot_writer.py](../engine/snapshot_writer.py) | Summary, manifest, hash list, ZIP (streamed and checked) |
| [engine/snapshot_builder.py](../engine/snapshot_builder.py) | Builds one snapshot atomically |
| [engine/snapshot_index.py](../engine/snapshot_index.py) | Finds and orders snapshots; writes the store index |
| [engine/manifest.py](../engine/manifest.py) | Reads a manifest |
| [engine/change_report.py](../engine/change_report.py) | Snapshot-to-snapshot comparison |
| [engine/integrity_check.py](../engine/integrity_check.py) | Snapshot-versus-live-folder verification |
| [engine/snapshot_check.py](../engine/snapshot_check.py) | Snapshot-versus-itself integrity check |
| [engine/retention.py](../engine/retention.py) | Retention policy: the plan, the safeguards, the deletion |
| [engine/schedule.py](../engine/schedule.py) | When a daily snapshot is due |
| [engine/project_context_import.py](../engine/project_context_import.py) | Project Context Helper bundle import |
| [automation/daily_snapshot_runner.py](../automation/daily_snapshot_runner.py) | Config-driven daily jobs, state, log, lock |
| [ui/app.py](../ui/app.py) | Main window; runs slow work in the background |
| [ui/background.py](../ui/background.py) | Worker-thread helper (no tkinter) |
| [ui/app_settings.py](../ui/app_settings.py) | Where the window's settings and daily state live |
| [ui/path_actions.py](../ui/path_actions.py) | Folder picker, opening folders and files |
| [ui/calendar_tab.py](../ui/calendar_tab.py), [ui/snapshot_tab.py](../ui/snapshot_tab.py), [ui/comparison_tab.py](../ui/comparison_tab.py), [ui/verification_tab.py](../ui/verification_tab.py), [ui/settings_tab.py](../ui/settings_tab.py), [ui/about_tab.py](../ui/about_tab.py) | One tab each |

## What a snapshot contains

Each dated snapshot may contain:

- `ARCHIVE_SUMMARY.md` — human-readable overview, with a Warnings section when something needed attention
- `ARCHIVE_MANIFEST.json` — machine-readable file index, hashes and settings (`manifest_version` 2)
- `HASHES.sha256` — SHA-256 for every included file
- `FOLDER_TREE.txt` — a readable tree of what was captured
- `ARCHIVE_SETTINGS.json` — the exact settings used
- `ARCHIVE_FILES.zip` — the generated records at the top, and every included file under `archive_files/`
- `CHANGES_SINCE_PREVIOUS.md` — comparison with the previous snapshot, if one exists
- `PROJECT_CONTEXT_HELPER/` — an attached Project Context Helper bundle, if one was provided

### Store layout

Snapshots live inside the archived folder, under a store named after the program:

```text
<Archived Folder>/
`-- ARCHIVE_SNAPSHOT/
    |-- 2026/
    |   `-- 12/
    |       |-- 2026-12-16_021500/
    |       |-- 2026-12-16_021500_2/        a second snapshot in the same second
    |       `-- 2026-12-17_021500/
    |-- ARCHIVE_SNAPSHOT_INDEX.json
    `-- ARCHIVE_SNAPSHOT_LOG.md
```

A snapshot is assembled in a hidden `.build-*` folder inside the store and moved into its dated place only when every file is written. A failed or interrupted snapshot therefore leaves nothing behind, and a leftover `.build-*` folder from a crash is removed by the next snapshot once it is a day old. Only folders that match the dated layout and hold a readable manifest count as snapshots; a stray `ARCHIVE_MANIFEST.json` anywhere else is ignored.

### What is left out

`.git`, `.svn`, `.hg`, `__pycache__`, tool caches, `node_modules`, `build`, `dist`, the `ARCHIVE_SNAPSHOT` store and the `SNAPSHOT_ACTIVE` inbox are skipped as folders (one entry each, with a path ending in a separator, such as `node_modules/`), at any depth. Files ending `.tmp`, `.temp`, `.lock`, `.pyc` or `.pyo`, and ArchiveSnapshot's own records, are skipped. Folder names are matched against folders only: a file that happens to be called `build` is archived. The lists used are recorded in every snapshot.

Files over `--max-file-mb`, files that would take the snapshot over `--max-total-mb`, links, and files that cannot be read are skipped with a reason in the manifest (`file_too_large`, `total_size_limit`, `symlink`, `unreadable:PermissionError`, `vanished_during_snapshot`, ...). A file that cannot be hashed is never listed without a hash in a snapshot that promises hashes.

## Commands

| Command | What it does | Exit status |
| --- | --- | --- |
| `snapshot <folder>` | Make one snapshot. `--name`, `--description`, `--no-zip`, `--no-hashes`, `--no-diff`, `--no-project-context`, `--max-file-mb`, `--max-total-mb` (both above zero). Prints the manifest SHA-256. | 0, or 1 on error |
| `list <folder>` | List the snapshots; `--json` for scripts. Reports folders that look like snapshots but cannot be read. | 0 |
| `compare <folder>` | Compare two snapshots (`--old` default `previous`, `--new` default `latest`; a name like `2026-12-16_021500`, a date, `latest` or `previous`). `--output FILE` also writes the report. | 0, or 1 on error |
| `verify <folder>` | Compare a snapshot (`--snapshot`, default `latest`) with the folder as it is now: changed, missing, unreadable, refused, and new files. `--strict` also fails on new files. | 0 matches; 1 differences or error |
| `check <folder>` | Check a snapshot against itself: the hash list, every ZIP member's hash and size, the records, and the attached bundle. `--snapshot`, `--all`, `--no-zip`, `--expect-manifest-sha256 HEX`, `--output FILE`. | 0 all OK; 1 any problem or error |
| `prune <folder>` | Show, and with `--apply` carry out, a retention policy (`--keep-last N`, default 10; `--keep-within-days N`). | 0, or 1 if a snapshot could not be removed |
| `daily ...` | Unattended daily snapshots (below). | see below |

Argument errors exit with status 2. Errors are printed as one line, not a traceback.

### verify versus check

`verify` asks how the folder has drifted since the snapshot, and needs the folder. `check` asks whether the preserved snapshot is still intact, and needs only the snapshot, so it still works after the original folder is gone. Run `check` on old snapshots periodically; reading the whole ZIP takes as long as hashing the files it holds, and `--no-zip` skips that.

### Retention

`prune` is a dry run unless `--apply` is given. A snapshot is kept if either rule keeps it (`--keep-last` keeps the newest N; `--keep-within-days` keeps everything newer than N days); with both rules at 0 nothing is removed. **The newest snapshot is always kept**, even if the rules would remove it. A snapshot is deleted only if it is a real folder inside the store, not a link and not the store itself. A snapshot that cannot be deleted is reported and left in place.

## Daily automation

No window needs to be open. Run it under a scheduled task, cron job or process manager that you set up yourself; it does not install itself or hide itself.

```bash
# 1. Create an example config
python run.py daily --init-config --config DAILY_SNAPSHOT_CONFIG.json

# 2. Edit it: set source_folder, enabled: true, and any options per job

# 3a. Run any due jobs once and exit (for a scheduled task or cron entry)
python run.py daily --once --config DAILY_SNAPSHOT_CONFIG.json

# 3b. Or stay running and do the same once a day at run_hour:run_minute
python run.py daily --watch --config DAILY_SNAPSHOT_CONFIG.json
```

Add `--force` to `--once` to run jobs that already ran today.

| Config key | Meaning |
| --- | --- |
| `run_hour`, `run_minute` | When the watcher starts a day's run (0-23, 0-59) |
| `jobs[].name` | Unique name; the last-run date is kept per name |
| `jobs[].source_folder` | Folder to archive; a relative path is resolved against the config file's folder |
| `jobs[].enabled`, `include_zip_snapshot`, `include_hashes`, `include_folder_tree`, `include_diff_report`, `include_project_context_bundle` | `true` or `false` |
| `jobs[].max_file_mb`, `max_total_mb` | Size limits, above zero |
| `jobs[].keep_last`, `keep_within_days` | Optional pruning after a successful snapshot; `0` (the default) never deletes anything |
| `state_filename`, `log_filename` | Plain file names written next to the config |

A config that cannot be used is rejected with a message naming the problem (duplicate job names, an hour of 25, a size of zero, text where `true` or `false` belongs). State is saved after every job, so a crash keeps earlier results; a job that fails is not marked as run and is tried again on the next pass. A lock file stops two runs overlapping. Exit status of `--once`: 0 every job succeeded or nothing was due; 1 a job failed or the config is invalid; 3 another run holds the lock.

## Project Context Helper import

ArchiveSnapshot does not generate Project Context Helper exports; it imports an already-made bundle. To attach one to a snapshot:

1. Run Project Context Helper on the project you want documented.
2. Copy `PROJECT_CONTEXT.md`, `PROJECT_SUMMARY.txt`, `PROJECT_CONTEXT_SETTINGS.json` and `PROJECT_MANIFEST.json` into `<Archived Folder>/SNAPSHOT_ACTIVE/PROJECT_CONTEXT_HELPER/` (the window's Open Project Context Inbox button creates and opens it).
3. Create a snapshot as usual. The bundle is copied into the dated snapshot, each copy is hashed and compared with its source, and the files are indexed in `PROJECT_CONTEXT_INDEX.json`.

The inbox itself is not scanned as source files, so the bundle is stored once. A bundle file that is a symbolic link is refused.

## The window

`python run.py` opens the calendar window: browse months, see which days have snapshots, create a snapshot, compare the two latest snapshots, verify the latest snapshot against the folder, check the latest snapshot's integrity, and manage settings, including daily mode while the window stays open.

Snapshots, verification and integrity checks run in the background and the window stays responsive; only one such task runs at a time. Settings and daily-mode state are kept per user, in `%APPDATA%\Brisart Research Archive\ArchiveSnapshot` on Windows (or `~/Library/Application Support/...` on macOS, `$XDG_CONFIG_HOME` or `~/.config` elsewhere), not in whatever folder the program was started from. Set `ARCHIVE_SNAPSHOT_STATE_DIR` to keep them somewhere else. A settings file found in the current folder by an older version is read once if the new place has none.

## Tests

```bash
python -m pytest            # or: python -m unittest discover -s tests
```

Run from the folder that contains `run.py`. The suite needs no display and no tkinter: the window is exercised against a stand-in (`tests/fake_tk.py`, driven by `tests/gui_scenario.py`), which proves the window builds, wires and updates its widgets, not how it looks. Open the window by hand on a real display after changing `ui/`.

Created by Jason Brisart
Part of BrisartResearchArchive
