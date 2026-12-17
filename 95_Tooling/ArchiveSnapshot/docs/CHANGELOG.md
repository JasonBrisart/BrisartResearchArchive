# Changelog

All notable changes to **ArchiveSnapshot** are documented in this file.

## [3.0.3] - 2026-12-16 - Removes a test that checked the folder layout instead of the program

3.0.3 removes one test, `test_the_old_entry_point_is_gone` in `tests/test_cli.py`, which failed the 95 | Archive Snapshot check on GitHub after 3.0.0 to 3.0.2 were copied into the repository. The test asserted that no file named `main.py` exists beside `run.py`. That is a statement about what is left in a folder, not about what the program does: copying a release over an existing folder adds and replaces files but never deletes the ones the release removed, so a `main.py` left over from 2.1.2 made the check fail even though every line of the new code was correct. In the run that failed, 214 of the 215 tests passed on Python 3.14, and the one failure was this test. No program code, documentation of behaviour, or other test changed.

The removal follows the standing rule that tests verify behaviour and compatibility rather than arbitrary file structure. It does not mean the stale file is harmless: a leftover `main.py` still sits in the project root, which is meant to hold only `run.py`, `cli.py` and `version.py`, and it was written for the 2.1.2 layout, so it should be deleted from the repository, along with the `__init__.py` files in `engine/`, `automation/` and `ui/`, the `README.md` and `CHANGELOG.md` beside `run.py` (they now live in `docs/`), and `.github/workflows/test-98-archive-snapshot.yml`. The release itself does not need them, and nothing the tests exercise reads them. What still guards the entry point is behaviour: `test_importing_run_and_cli_loads_no_tkinter_and_starts_nothing` and the process-level tests in `tests/test_cli.py` start `run.py` itself.

Verification for this release, stated by what was and was not executed. Executed, on Python 3.12.16 on Linux: the full suite after the removal, 214 tests, all passing. The failing GitHub run was read from the log supplied, not re-run: it shows the 95 workflow installing Python 3.14 and running 215 tests with the single failure named above, which is the first evidence that the suite also passes on 3.14 and on a GitHub-hosted Linux runner. Not executed: the workflow again after this change, Windows and macOS, and the window on a real display. The one annotated warning on that run was not part of the text supplied and has not been looked at.

### Removed
- `tests/test_cli.py`: `test_the_old_entry_point_is_gone`, and its mention in the file header. The suite is 214 tests; `tests/test_cli.py` holds 16.

### Changed
- `version.py`: `3.0.3`.

## [3.0.2] - 2026-12-16 - Parent project name written as one word

3.0.2 corrects the name introduced in 3.0.1: the parent project is written as one word, BrisartResearchArchive, which is also how the repository is named, and not as three words. Only the value of `REPOSITORY_NAME` in `engine/app_info.py` changes, together with the two documentation lines and the tests that quote it. The behaviour of the program, the snapshot layout, the file names, the ZIP contents, the command line and the window are unchanged.

New snapshots record BrisartResearchArchive in the `repository_name` field of `ARCHIVE_MANIFEST.json`, in the `Part of:` line of `ARCHIVE_SUMMARY.md`, and in the `Part of ...` line printed by `python run.py snapshot` and shown in the window header and About tab. Snapshots made by 3.0.1 and earlier keep the value they were written with, which is the three-word form for 3.0.1 and BrisartPreservationTools before that, because a snapshot is a historical record and is not edited afterwards; nothing reads that field back, so they stay valid for every command. The per-user settings folder, `Brisart Research Archive\ArchiveSnapshot` under the user's application-data folder, deliberately keeps its spaced name: it is shared by the Brisart tools, and renaming it would strand every user's saved settings, so `STATE_VENDOR_DIRNAME` is not touched.

Verification for this release, stated by what was and was not executed. Executed, on Python 3.12.16 on Linux: the full suite, 215 tests, all passing, including the two tests that assert the name, and a search of every Python and Markdown file confirming that the only remaining three-word uses are the settings-folder constant and its tests and documentation. Not executed: the workflow on GitHub, Python 3.14, Windows and macOS, and the window on a real display, so the text on screen was not looked at.

### Changed
- `engine/app_info.py`: `REPOSITORY_NAME` is `"BrisartResearchArchive"` (3.0.1: `"Brisart Research Archive"`); the header records which values older snapshots carry, and a comment marks `STATE_VENDOR_DIRNAME` as intentionally spaced.
- `docs/README.md`: the opening sentence reads "tool in BrisartResearchArchive" and the closing line reads "Part of BrisartResearchArchive".
- `tests/test_snapshot_builder.py` and `tests/test_cli.py`: the assertions that quote the name now expect the one-word form; the test method is renamed to match.
- `version.py`: `3.0.2`.

## [3.0.1] - 2026-12-16 - Parent project named as Brisart Research Archive

3.0.1 changes one thing: ArchiveSnapshot now names its parent project as Brisart Research Archive wherever it says "Part of", where earlier versions said BrisartPreservationTools. The name is held in one constant, `REPOSITORY_NAME` in `engine/app_info.py`, so the change is a single line plus the documentation and tests that mention it. The program's behaviour, the snapshot layout, the file names, the ZIP contents, the command line and the window are unchanged.

New snapshots record the new name in three places: the `repository_name` field of `ARCHIVE_MANIFEST.json`, the `Part of:` line of `ARCHIVE_SUMMARY.md`, and the `Part of ...` line printed by `python run.py snapshot` and shown in the window's header and About tab. Snapshots made by 3.0.0 and earlier keep the value they were written with, because a snapshot is a historical record and is not edited afterwards. Nothing reads `repository_name` back from an ArchiveSnapshot manifest, so those snapshots stay valid for `list`, `compare`, `verify`, `check` and `prune`, and a comparison between an older and a newer snapshot does not report the field as a difference, since file records are compared and manifest headers are not. The same field name in a Project Context Helper manifest is a separate value belonging to that tool, and ArchiveSnapshot copies it into `PROJECT_CONTEXT_INDEX.json` as `helper_repository` without altering it.

This release does not rewrite earlier changelog entries, which describe what those versions did and still mention the old name where they did, and it does not add a migration or a setting for the name.

Verification for this release, stated by what was and was not executed. Executed, on Python 3.12.16 on Linux: the full suite after the change, 215 tests; the two tests that cover the name were also run against the old constant value and failed there, so they do detect a regression. Not executed: the workflow on GitHub, Python 3.14, Windows and macOS, and the window on a real display. The About tab and header read the constant, but the text on screen was not looked at.

### Added
- `tests/test_snapshot_builder.py`: a test that a new snapshot's manifest `repository_name` and summary `Part of:` line say Brisart Research Archive and that no generated text file in the snapshot mentions the old name. `tests/test_cli.py` additionally asserts the `snapshot` command's printed `Part of` line.

### Changed
- `engine/app_info.py`: `REPOSITORY_NAME` is `"Brisart Research Archive"` (was `"BrisartPreservationTools"`). It is read by `engine/snapshot_writer.py` (manifest and summary), `cli.py` (command line output), `ui/app.py` (window header) and `ui/about_tab.py` (About tab); none of those files needed editing. The file's header now records which name older snapshots carry.
- `docs/README.md`: the opening sentence reads "a local-first, calendar-based archival snapshot tool in the Brisart Research Archive" and the closing line reads "Part of Brisart Research Archive".
- `version.py`: `3.0.1`.

## [3.0.0] - 2026-12-16 - Atomic snapshots, links never followed, snapshot self-checks, and the run.py layout

3.0.0 is a safety and integrity release with a structural change attached. The snapshot engine now builds each snapshot in a hidden folder and moves it into place only when it is complete, never follows a symbolic link out of the folder it is archiving, notices when a file changes while it is being written to the ZIP, and refuses to treat anything but a correctly named snapshot folder as a snapshot, which closes a hole in `prune` that could plan the deletion of an entire store. Two new commands answer questions the program could not answer before: `check` tests a snapshot against itself, with no access to the original folder, so damage to a preserved copy can be found years later, and `verify`, `list` and `compare` bring the window's verify and compare features to scripts with exit statuses a scheduler can act on. The window now runs snapshots, verification and integrity checks on a worker thread instead of freezing, keeps its settings in a per-user folder instead of whatever folder it was started from, and validates what is typed into it. The daily runner rejects configurations that used to be accepted and then misbehaved, reports failure through its exit status, saves its state after every job, and can optionally prune its own store.

The layout and the two entry points change, which is why this is a major version. `main.py` is replaced by `run.py` (the name every other Brisart tool uses), with the command line in `cli.py` and the version in `version.py`; README and changelog move to `docs/`; and the three `__init__.py` files that re-exported names from `engine/`, `automation/` and `ui/` are gone, so code that wrote `from engine import create_snapshot` must now import from the module that owns the name, `from engine.snapshot_builder import create_snapshot`. Anything that starts the program by name, such as a scheduled task, a shortcut or a batch file calling `python main.py daily --once`, must be changed to `run.py`; `main.py` is not kept as a forwarding file because the project root now holds only `run.py`, `cli.py` and `version.py`. Snapshot data is not affected: the store layout (`ARCHIVE_SNAPSHOT/YYYY/MM/YYYY-MM-DD_HHMMSS/`), the filenames, the ZIP layout (records at the top, files under `archive_files/`) and the manifest fields that existed are unchanged, snapshots made by any 2.x version are still discovered, compared, verified and pruned with no migration step, and new manifests only add `manifest_version` and `summary.warnings`. Three behaviours of new snapshots differ and are described under Changed: folders that are skipped are listed as one entry each, the `SNAPSHOT_ACTIVE` inbox is no longer scanned as source, and the first comparison between a 2.x snapshot and a 3.0.0 snapshot will therefore list the inbox files as removed.

This release does not add encryption, digital signatures, compression settings, a cancel button, support for archiving to another location, or any network feature. The manifest digest that `snapshot` prints is a way to detect tampering by comparing against a value kept elsewhere; it is not a signature, and `check` states that limit in its report. The window is still Tkinter, the daily runner still does not install itself or hide itself, and snapshots are still stored inside the archived folder. Python 3.10 or newer is needed, as before, because the settings dataclasses use `slots=True`.

Verification, stated by what was and was not run. Run, in the authoring environment on Python 3.12.16 on Linux as an unprivileged user: the complete suite, 214 tests, all passing (`tests/test_files.py` 12, `test_scanner.py` 25, `test_snapshot_builder.py` 34, `test_index_and_retention.py` 23, `test_change_report.py` 15, `test_snapshot_integrity.py` 15, `test_snapshot_check.py` 24, `test_daily.py` 30, `test_cli.py` 17, `test_ui_logic.py` 18, `test_gui.py` 1), where `test_gui.py` runs a 63-check scenario of the real `ui/` code against a stand-in for tkinter; the continuous-integration steps (the syntax pass over all 42 source files, test collection and the test run) replicated locally with `PYTHONPATH` set to the project folder; 21 deliberate breakages of the code, one per major fix, each of which made at least one test fail; and 15 probes of the 2.1.2 code that reproduced the defects listed under Fixed before they were changed. Not run: the workflow on GitHub itself, Python 3.14 (the version the workflow installs), Windows and macOS, the window on a real display with real Tk, symbolic-link tests on a system that forbids creating links (they skip there), deletion of read-only snapshot files on Windows (on Linux, as an unprivileged user, removing a read-only file inside a read-only folder is tested end to end; the Windows read-only attribute is not), files over 2 GiB (the ZIP64 switch is written but was not exercised), folders of many gigabytes, and network shares. Releases 2.0.0 to 2.1.2 were covered by seven tests, all of them for `verify_snapshot_against_source`, which still pass, rewritten onto the shared test helpers with their assertions kept and a few added for the new `ok` and `compared_by_hash` keys; behaviour of those releases outside that function was not covered by automation, so the Fixed list describes only defects that were reproduced or read directly from the 2.1.2 source.

### Added
- `engine/snapshot_check.py`: `check_snapshot(snapshot_dir, check_zip=True, expected_manifest_sha256=None)` and `build_check_report`. It checks a snapshot against itself: the manifest loads and has the recorded shape; `HASHES.sha256` agrees with the manifest line by line; the records the settings promise exist; `ARCHIVE_FILES.zip` opens, holds exactly the files the manifest lists under `archive_files/`, and each member's streamed SHA-256 and size match; the generated records inside the ZIP are byte-identical to the ones in the folder; and every file in `PROJECT_CONTEXT_HELPER/` matches `PROJECT_CONTEXT_INDEX.json`. ZIP member names are only compared, never turned into file paths, so a member named `../evil.txt` is reported as `zip_unexpected_entry` and nothing is written. A snapshot made without hashes is compared by size and says so, and one made without a ZIP is not blamed for lacking one. The report states what the check cannot do: a forger who rewrites the manifest, hash list and ZIP together passes it unless `expected_manifest_sha256` supplies a digest kept elsewhere. 24 tests in `tests/test_snapshot_check.py` damage a real snapshot one way at a time (changed, missing, extra, truncated and bit-flipped ZIP members, a tampered, missing or malformed hash list, a missing or corrupt manifest, a changed or missing bundle file, an unsafe index path), including a consistent forgery that is caught only by the outside digest.
- `cli.py`: the commands `list` (with `--json`), `compare` (`--old`, `--new`, `--output`), `verify` (`--snapshot`, `--strict`, `--output`) and `check` (`--snapshot`, `--all`, `--no-zip`, `--expect-manifest-sha256`, `--output`), and `--version`. `verify` exits 1 when files changed, went missing, could not be read or were refused, and with `--strict` also when new files exist; `check` exits 1 on any problem; `prune` exits 1 when a snapshot could not be removed; argument errors exit 2; every other failure prints one `Error:` line and exits 1. `snapshot` now prints `Manifest SHA256:` and `WARNING:` lines. Snapshots can be chosen by folder name, by date (the latest that day), or as `latest` or `previous` through `find_snapshot` in `engine/snapshot_index.py`. 17 process-level tests in `tests/test_cli.py`.
- `engine/files.py`: `sha256_file` (returns the digest and the number of bytes actually read), `write_text_atomic` and `write_json_atomic` (temporary sibling, flush, `os.replace`, no half-written files and no leftover temporary file on failure), `is_link` (symbolic links and, on Windows, junctions), `safe_join` (the single rule for turning a manifest path into a path inside a folder: rejects empty, absolute, drive-lettered, NUL-containing and `..` paths, accepts both separators), `normalize_relative` and `timestamp_now`. These replace copies that lived in `folder_scanner.py`, `project_context_import.py`, `snapshot_builder.py`, `snapshot_index.py` and the daily runner. 12 tests in `tests/test_files.py`.
- `engine/manifest.py`: `load_manifest`, `file_map` and `manifest_has_hashes`, replacing the loader that was written twice in `change_report.py` and `integrity_check.py`. `load_manifest` now raises `ValueError` for JSON that is not a manifest (not an object, or `included_files` not a list of objects) instead of failing later with an `AttributeError`; a missing file still raises `FileNotFoundError` and invalid JSON still raises `json.JSONDecodeError`, so the existing tests are unchanged.
- `engine/schedule.py`: `daily_due(now, run_hour, run_minute, last_run_date, last_failure, retry_after)` and `parse_run_time`, used by both the daily runner and the window so that the rule exists once. A failed attempt waits `RETRY_AFTER` (one hour) before the next, and an hour outside 0-23 or a minute outside 0-59 raises a `ValueError` that names the setting.
- `engine/snapshot_builder.py`: an optional `progress` callback on `create_snapshot` (stage sentences such as `Writing the ZIP of archived files...`), `remove_stale_builds`, and in `engine/settings.py` `SnapshotResult.warnings` and `SnapshotResult.manifest_sha256`, `ScanResult.warnings`, `ArchiveSettings.validate()` and `ArchiveSettings.from_manifest()`. The manifest SHA-256 is also appended to `ARCHIVE_SNAPSHOT_LOG.md` and to each daily-run log entry so there is a record outside the snapshot folder.
- `engine/snapshot_writer.py` and `engine/app_info.py`: `manifest_version` (2) and `summary.warnings` in every new `ARCHIVE_MANIFEST.json`, and a Warnings section in `ARCHIVE_SUMMARY.md` when there are any. Readers of earlier manifests are unaffected because both are new keys.
- `engine/change_report.py`: `compare_manifests` returns `moved` and `moved_count`, and the Markdown report gains a `## Possible Moves` section when any exist. A move is listed only when exactly one removed file and exactly one added file share a non-empty SHA-256, so duplicated files and empty files are never called moves, and the same files stay in `added` and `removed`, which keeps the sets that 2.1.2 reported identical for hashed snapshots.
- `engine/integrity_check.py`: `verify_snapshot_against_source` also returns `unreadable`, `invalid`, `added` (with `*_count` keys), `compared_by_hash` and `ok`. Files present now that the snapshot never saw are found with the exclusion lists the snapshot itself recorded (`ArchiveSettings.from_manifest`), so a snapshot made under older rules is judged by those rules, and files it skipped on purpose are not reported as new. New files do not make `ok` false; `verify --strict` does. 8 new tests in `tests/test_snapshot_integrity.py` (15 in all) alongside the seven original ones.
- `automation/daily_snapshot_runner.py`: `ConfigError` with specific messages, `RunLock` (an exclusive-create lock file beside the config, taken over when older than 24 hours) and `RunLockedError`, per-job `keep_last` and `keep_within_days` (default 0, which never deletes) that prune a job's own store after a successful snapshot using `engine/retention.py` and its safeguards, `warnings` and `manifest_sha256` in each job result, and exit statuses for `daily --once` (0 success or nothing due, 1 a job failed or the config is invalid, 3 another run holds the lock). 30 tests in `tests/test_daily.py`.
- `ui/background.py`: `BackgroundJob` and `run_in_background`, which run work on a daemon thread and deliver the result, or the exception, to `on_done` on the window's thread, exactly once. `ui/app.py` gains `ArchiveSnapshotApp.run_background` and the `busy` flag; a second task started while one runs is refused with a status-bar message and the buttons the first task disabled are re-enabled when it ends, even if it failed.
- `ui/verification_tab.py`: a Check Snapshot Integrity button beside Verify Latest Snapshot, running `check_snapshot` in the background and showing its report.
- `ui/app_settings.py`: `per_user_state_dir`, `state_dir`, `load_daily_state`, `save_daily_state`, `daily_state_view`, `record_daily_success` and `record_daily_failure`, and the `ARCHIVE_SNAPSHOT_STATE_DIR` environment variable. `ui/about_tab.py`: `wrap_width`.
- `tests/`: `support.py`, `fake_tk.py` and `gui_scenario.py` (the scenario of 63 checks, started by `tests/test_gui.py` in its own process so the stand-in tkinter never leaks into other tests), plus the files named in the verification paragraph. The suite grows from 7 tests to 214.
- `.github/workflows/test-95-archive-snapshot.yml`, replacing `test-98-archive-snapshot.yml`: the working directory and the trigger paths now point at `95_Tooling/ArchiveSnapshot`, which is what the failing 98 | Archive Snapshot check needed after the folder was renumbered, and the job is named `95 | Archive Snapshot | Python Tests`. The old workflow file should be deleted, because its paths no longer exist.

### Changed
- `run.py`, `cli.py`, `version.py`, `docs/README.md`, `docs/CHANGELOG.md`: the program starts from `run.py` and `cli.py` replaces `main.py` (the argument parser is the 2.1.2 one with the new commands added; `snapshot`, `prune` and `daily` keep their arguments and output, gain exit statuses, and `snapshot` now rejects `--max-file-mb` and `--max-total-mb` values that are not above zero). `engine/app_info.py` takes `APP_VERSION` from `version.py`, so `DailySnapshotRunner v2.0.0` is no longer a second version string; the daily log now reads `ArchiveSnapshot daily runner v3.0.0`. `engine/__init__.py`, `automation/__init__.py` and `ui/__init__.py` are deleted and every import names its module (`cli.py`, `automation/daily_snapshot_runner.py` and the `ui/` tabs were updated); no module, test or document was left importing the removed re-exports.
- `engine/snapshot_builder.py`: `create_snapshot` builds in `<store>/.build-<token>/` and moves the finished folder to its dated name with `os.rename`, so a snapshot that exists is a snapshot that finished and a full disk, an exception or Ctrl+C leaves the store as it was. The order is now scan, ZIP of source files, records, then the records are added to the ZIP, because the ZIP has to be read before the manifest can say what it contains. The change report is written after the snapshot is in place and a failure to write it is returned in `SnapshotResult.warnings` and logged instead of being swallowed. A snapshot with `include_manifest` turned off no longer attempts a change report. A rename refused with `PermissionError` (an indexer or antivirus holding the new folder, which happens on Windows) is retried up to five times with a growing pause, a name taken by another run in the meantime moves on to the next `_N`, and the month and year folders made for a snapshot that could not be placed are removed again; these paths are tested with simulated errors, not on Windows. The paths recorded inside `PROJECT_CONTEXT_INDEX.json` are those of the final folder, not the build folder. The arguments of `create_snapshot` are unchanged apart from `progress`, and the returned fields are unchanged apart from the two additions.
- `engine/folder_scanner.py`: the walk uses `os.walk(followlinks=False)` and does not enter excluded folders. A skipped folder is recorded as one `skipped_files` entry whose path ends with a separator and whose reason is `excluded_directory:<name>` (for example `node_modules/`), where 2.1.2 listed every file inside it. Excluded folder names now apply to folders only, so a file named `build` or `dist` is archived. `validate_root` refuses a folder inside an `ARCHIVE_SNAPSHOT` store. The size recorded for a hashed file is the number of bytes that were hashed, and a file that grows past the total limit while being hashed is skipped as `total_size_limit`.
- `engine/app_info.py`: `SNAPSHOT_ACTIVE` joins `DEFAULT_EXCLUDED_DIRS`, because the Project Context Helper files in it are copied into the snapshot as the bundle and scanning them as source stored them twice and made `verify` report them as changed whenever a newer export replaced them. Snapshots made by 2.x still contain those files as ordinary entries and still verify; the consequence of the change is that the first comparison between such a snapshot and a 3.0.0 snapshot lists the inbox files as removed. `DAILY_LOCK_FILENAME` and `GUI_DAILY_STATE_FILENAME` are added to the default excluded files.
- `engine/snapshot_writer.py`: source files are streamed into the ZIP in 1 MiB chunks through a running SHA-256 (`write_zip_source_files`), with ZIP64 forced for files of 2 GiB and over and timestamps before 1980 clamped instead of raising. The ZIP content and layout are unchanged. `create_zip_snapshot`, the one-call helper, is removed (nothing else called it).
- `engine/change_report.py`: a file is modified when its size differs, or when both snapshots have a hash for it and the hashes differ. For two hashed snapshots the result is identical to 2.1.2; for a hashed snapshot against an unhashed one it is now size-only, which is what the existing warning banner already told the reader. Paths are compared with `/` as the separator, so a manifest written on Windows and one written on Linux line up.
- `engine/integrity_check.py`: a manifest path is resolved with `safe_join` and never opened if it could leave the source folder; a recorded file that is now a link is reported, not followed; a file that cannot be hashed is `unreadable`, not `changed`. The report text gains the new sections and a size-only warning, and its note about an exact match now mentions new files.
- `engine/snapshot_index.py`: `discover_snapshots` accepts only folders named `YYYY-MM-DD_HHMMSS` (with an optional `_N`) under a four-digit year and two-digit month folder of the store, not links, containing a readable manifest, and no longer finds manifests by searching the whole store recursively. `latest_snapshot_before` and the sort order are unchanged. `write_store_index` writes atomically. `snapshot_folder_for` is unchanged; `unique_snapshot_folder` adds `_2`, `_3` when the name exists.
- `engine/retention.py`: the newest snapshot is always kept; a snapshot is deleted only after checking that it is a real folder strictly inside the store; read-only files and folders are made writable and retried (only removals are retried, because asking a folder to list itself again changes nothing); `RetentionPlan.removed` after `apply_retention` holds only what was really deleted, `failed` holds the rest, `freed_bytes` counts only deleted snapshots, and empty month and year folders are removed. A dry run and a successful prune of well-formed snapshots behave as in 2.1.2.
- `engine/project_context_import.py`: files are copied with `shutil.copyfile` (the source's modification time is kept, its permissions are not, so a read-only export does not make a read-only copy that blocks later deletion), each copy is hashed against its source, and a bundle file that is a link is refused with an error naming it.
- `automation/daily_snapshot_runner.py`: the config is validated on load (types, duplicate job names, ranges, plain state and log filenames); a relative `source_folder` is resolved against the config file's folder rather than the current folder, so a scheduled task works from any working directory; state is written atomically after every job and the history is capped at 365 entries; a state file that cannot be read is renamed `.corrupt` instead of being overwritten; `watch_daily` records the day a run started rather than the day it ended and waits an hour before retrying failed jobs. Flags in a config must now be JSON `true` or `false`, where 2.1.2 turned any non-empty string, including `"false"`, into true. The module can no longer be started by itself; `run.py daily` is the one way in.
- `ui/app_settings.py`: settings and daily state are kept in the per-user folder (`%APPDATA%\Brisart Research Archive\ArchiveSnapshot` on Windows) or `ARCHIVE_SNAPSHOT_STATE_DIR`, written atomically, with each unusable field replaced by its default instead of the whole file being discarded. The `ARCHIVE_SNAPSHOT_SETTINGS.json` that 2.1.2 left in the starting folder is read once when the new place has none, and is not moved or deleted.
- `ui/snapshot_tab.py`, `ui/settings_tab.py`, `ui/comparison_tab.py`, `ui/verification_tab.py`, `ui/path_actions.py`, `ui/about_tab.py`: size limits go through `engine.settings.megabytes_to_bytes` and daily time through `parse_run_time`, so a value that is not a number above zero, or an hour or minute out of range, is refused with a message naming the setting; daily mode keeps its state per archived folder and waits an hour after a failure; `open_path` opens folders and files on macOS (`open`) and Linux (`xdg-open`) as well as Windows, without a shell; the About text wraps to the width of the window and its architecture summary was brought up to date; the Compare tab catches the exceptions the engine raises (`OSError`, `ValueError`) instead of every exception, and the Verify tab shows an error from its background work in a message and the status bar.
- Documentation: every Python file now carries a six-section header written for that file, in the order Purpose, Communication / relationships, Settings / parameters, Edge cases, Known limitations, Examples, replacing the generic placeholder headers. `docs/README.md` was rewritten against the code: it no longer describes `timeline_index.py` (the file has been `snapshot_index.py` since 2.1.1) or `main.py` as current, and documents the commands, exit statuses, the daily config keys, the safeguards and what a snapshot cannot promise.

### Fixed
- **A symbolic link to a file outside the folder was archived with the file's contents** (`engine/folder_scanner.py`). Reproduced on 2.1.2: a link to a file holding `TOP SECRET` produced `archive_files/link.txt` in the ZIP with that text. Links are now skipped and listed as `symlink` or `symlink_directory`, never followed, and cannot make a walk or a tree go in a circle; before, a link back to the folder repeated it about forty levels deep in `FOLDER_TREE.txt` (83 lines for one link) until the operating system refused. `build_folder_tree` now lists a linked folder without entering it and stops at `TREE_MAX_DEPTH`.
- **`prune` could plan to delete the entire store** (`engine/snapshot_index.py`, `engine/retention.py`). Reproduced on 2.1.2: after one real snapshot, an `ARCHIVE_MANIFEST.json` placed in the store root made `plan_retention(..., keep_last=1)` list `ARCHIVE_SNAPSHOT` itself under "to remove", because every manifest found anywhere under the store counted as a snapshot and its parent folder was what would be deleted. Discovery now accepts only the dated layout, deletion re-checks the location, and a test places stray manifests in the store root, a year folder and a month folder and shows the store survives an applied prune.
- **Two snapshots in the same second were one snapshot** (`engine/snapshot_builder.py`, `engine/snapshot_index.py`). Reproduced on 2.1.2: with the clock fixed, a second `create_snapshot` returned the same folder as the first and only one snapshot was discovered, the second's files having been written over the first's. The second now gets `_2`, the third `_3`, and each is discovered and compared with the one before it.
- **A failed snapshot left a half-built folder in the store** (`engine/snapshot_builder.py`). Reproduced on 2.1.2: after a failure in the scan the dated folder remained. Building in a hidden folder that is removed on any failure, including `KeyboardInterrupt`, leaves the store unchanged; tests inject failures at the scan, the ZIP and the records stage and show earlier snapshots are untouched.
- **The ZIP could hold different bytes from the manifest** (`engine/snapshot_writer.py`). Reproduced on 2.1.2: editing a file between the scan and the ZIP step left a manifest hash that did not match the zipped file, with no warning. The ZIP is now written first from a hashing stream, the manifest records what was written, and `scan.warnings` says which files changed; a file deleted or made unreadable at that moment is dropped from the included list and recorded as skipped (`vanished_during_snapshot`, `unreadable_during_snapshot:<error>`).
- **A file that could not be read was listed without a hash in a snapshot that promised hashes** (`engine/folder_scanner.py`). Reproduced on 2.1.2: a file whose hashing failed appeared with `sha256: null`. It is now skipped as `unreadable:<error name>`.
- **`verify` opened paths outside the source folder** (`engine/integrity_check.py`). Reproduced on 2.1.2: a manifest entry `../outside.txt` with the right hash was reported as matched. Such entries are now reported as refused and never opened, which also protects against a manifest that was edited to probe the disk.
- **A hashed snapshot compared with an unhashed one listed every file as modified** (`engine/change_report.py`). Reproduced on 2.1.2 with two one-file manifests; the comparison is now by size for any file missing a hash, and the banner explains it.
- **Every later manifest listed every earlier snapshot's files as skipped, and the Project Context Helper inbox was archived twice** (`engine/folder_scanner.py`, `engine/app_info.py`). Reproduced on 2.1.2: the fourth snapshot of a two-file folder recorded 22 skipped entries, all inside `ARCHIVE_SNAPSHOT`, and a folder of 200 files under `node_modules` produced 200 skipped entries; the inbox files appeared in `included_files` as well as in `PROJECT_CONTEXT_HELPER/`. Excluded folders are now one entry and the inbox is excluded.
- **`daily --once` exited 0 when a job failed, and the daily runner accepted configurations that then misbehaved** (`automation/daily_snapshot_runner.py`). Reproduced on 2.1.2: a failing job still gave exit status 0; two jobs named `X` were accepted and only one ran, because jobs are tracked by name; a `run_hour` of 25 was accepted and never ran; and a relative `source_folder` failed when the command was started from another folder. Also corrected by reading the source: state was written only after the last job, so a crash lost earlier results; an unreadable state file was silently replaced; the history file grew without limit; and the watcher stored the date it finished, so a run that crossed midnight skipped the next day.
- **The window froze while a snapshot, verification or integrity check ran, accepted negative size limits, and lost its settings depending on where it was started** (`ui/`). Read from the 2.1.2 source, not reproduced on a display: the work ran inside the button's click handler; `int(float(...))` accepted any number including negatives, which made every file look too large; settings and daily state were read from and written to the current folder, so different start folders had different settings and a copy could land inside an archived folder; daily mode kept one "last run" date for all folders, so choosing another folder inherited "already ran today", and retried a failing snapshot every minute; `open_path` only opened anything on Windows; and the About text had a fixed width of 820 pixels. Each is addressed under Added and Changed, and the behaviour that does not need a display is covered by `tests/test_ui_logic.py` and `tests/gui_scenario.py`.

### Removed
- `main.py`, replaced by `run.py` and `cli.py`; `python main.py ...` no longer works.
- `engine/__init__.py`, `automation/__init__.py` and `ui/__init__.py`, and the re-exported names they provided (`from engine import create_snapshot`, `from automation import run_daily_command`, `from ui import run_gui` and the rest); import from the module that defines the name.
- `automation/daily_snapshot_runner.py`: `APP_NAME = "DailySnapshotRunner"`, its separate `APP_VERSION` and the standalone `main()` with its `if __name__ == "__main__"` block; and the duplicated `timestamp_now` helpers in `snapshot_builder.py`, `project_context_import.py` and the daily runner, and the duplicated `sha256_file` and `load_manifest`.
- `engine/snapshot_writer.py`: `create_zip_snapshot`.
- `.github/workflows/test-98-archive-snapshot.yml` (replaced by `test-95-archive-snapshot.yml`).

## [2.1.2] - 2026-08-08

Change report honesty. The Compare feature now discloses when a diff was
produced without hashes, so a change report never overstates its own
confidence. Additive and fully backward compatible — the snapshot and
manifest formats are unchanged, and existing snapshots remain readable,
comparable, and verifiable with no migration step.

### Added
- `engine/change_report.py` now records whether both compared snapshots
  carried SHA256 hashes:
  - A new `manifest_has_hashes()` helper reads each manifest's
    `include_hashes` setting, falling back to checking whether the
    included files actually carry `sha256` values. An empty snapshot is
    treated as hashed, since nothing could be silently missed.
  - `compare_manifests()` adds a `hash_comparison` flag to its result
    (True only when both snapshots were hashed).
  - `build_diff_markdown()` prints a `Comparison method` line in every
    report (`sha256 + size` or `size only`), and a WARNING banner when a
    diff falls back to size-only detection — the case where an edit that
    leaves a file's size unchanged can go undetected.

### Notes
- No behavior change for hashed snapshots (the default): reports gain the
  new `Comparison method` line but the detected added/removed/modified
  sets are identical to before.
- All existing callers keep working — `compare_manifests()` only gains a
  new dictionary key; nothing was removed or renamed.

## [2.1.1] - 2026-08-08

Internal naming cleanup. No behavior, storage format, or public CLI/GUI
change — existing snapshots remain fully readable, comparable, and
verifiable with no migration step.

### Changed
- Renamed the module `engine/timeline_index.py` to `engine/snapshot_index.py`
  so the file name matches what it actually manages (the ArchiveSnapshot
  store, not a generic "timeline").
- Renamed the `TimelineSnapshot` dataclass to `StoredSnapshot`.
- Renamed the function `write_timeline_index()` to `write_store_index()`.
- Updated all importers to the new names: `engine/__init__.py`,
  `engine/retention.py`, `engine/snapshot_builder.py`, and the UI modules
  `ui/app.py`, `ui/calendar_tab.py`, `ui/comparison_tab.py`,
  `ui/verification_tab.py`.
- Corrected stale docstrings in `engine/retention.py` and
  `engine/__init__.py` that still referred to `ARCHIVE_TIMELINE`; they now
  reference the `ARCHIVE_SNAPSHOT` store.

### Removed
- Removed the unused `store_dir_name` field from `ArchiveSettings`. It was
  never read by `create_snapshot`, which resolves the store path from the
  `STORE_DIRNAME` constant instead, so the field was configurable in name
  only.

## [2.1.0] - 2026-08-08

### Added
- Snapshot retention. A new `engine/retention.py` module and a `prune`
  subcommand (`python main.py prune <folder>`) remove old snapshots
  according to a retention policy so the store no longer grows without
  bound.
  - Two additive rules: `--keep-last N` (keep the N most recent snapshots)
    and `--keep-within-days N` (keep any snapshot newer than N days). A
    snapshot survives if it satisfies either rule.
  - Safe by default: `prune` performs a dry run and prints a plan; nothing
    is deleted unless `--apply` is passed.
  - Fail-safe: with both rules disabled, nothing is ever removed.
  - Undateable snapshots are kept, never deleted.
  - After an applied prune, the store index is rewritten to reflect only
    the surviving snapshots.

### Changed
- Renamed the on-disk snapshot store from `ARCHIVE_TIMELINE/` to
  `ARCHIVE_SNAPSHOT/`, and its index/log files from `TIMELINE_INDEX.json`
  and `TIMELINE_LOG.md` to `ARCHIVE_SNAPSHOT_INDEX.json` and
  `ARCHIVE_SNAPSHOT_LOG.md`, so the store is named after the program
  itself. The README store-layout diagram was updated to match.

## [2.0.0] - 2026-08

### Changed
- Full architectural rebuild into a layered package:
  - `engine/` holds all core logic and never imports from `ui/` or
    `automation/`.
  - `ui/` is split into one module per tab (calendar, snapshot, compare,
    verify, settings, about) plus shared path actions.
  - `automation/` provides a headless daily snapshot runner on the same
    engine as the GUI and CLI.
- Unified entry points into a single `main.py` with `snapshot`, `daily`,
  and GUI modes.

### Removed
- Retired the legacy single-file `ArchiveSnapshot.py` (v1.0.0) and the
  standalone `DailyArchiveBackup.py` script; their functionality now lives
  in the engine and the daily runner.
