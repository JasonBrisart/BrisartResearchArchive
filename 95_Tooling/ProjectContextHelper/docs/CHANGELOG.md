# Changelog

All notable changes to Project Context Helper are documented here.

---

## [4.7.0] - 2026-12-16 - Text wraps instead of being cut off, Recent Exports gets its own tab, four overview sections join the export, and a round of bug and security fixes

A feature and fix release. The window no longer cuts text off when it is made narrow: every note on every tab now wraps to the width it is given and the page grows taller instead. Recent Exports has its own **Exports** tab, the Git History Limit sits under **Include Git State** on the Extras tab, and the output-section checkboxes on the Options tab are nested in four labelled groups. The export gains four overview sections (a table of contents, the settings the export ran with, a file type summary, and the ten largest files), the archive profile now includes every file type Brisart Custom Code writes, and the code was audited for defects: two crashes, one runaway decompression, a redaction gap, and three places where text from outside the project could reach the export or launch a file are fixed and held by tests.

Nothing that existed was removed from any output. `PROJECT_CONTEXT.md` gains the new sections and a bullet-list header, `PROJECT_MANIFEST.json` gains a `sections` list, `PROJECT_SUMMARY.txt` gains four lines, and `PROJECT_CONTEXT_SETTINGS.json` gains four keys; the Folder Tree, File Index, Included File Contents, Archive Contents, snapshot ZIP, and Git State sections keep their format. Settings saved by earlier releases load unchanged: the four new keys are absent from them and take the raw default (on), and last-used settings and custom profiles saved from the archive profile gain the four BCC record extensions once, automatically, as they gained `.out` and `.err` in v4.5.0. The Folder Tree and every other part of the saved-state format are as they were. The one call signature that changed is `scan_archives`, which now requires the folder it writes its spool to.

The release makes no network connection and adds no dependency. Window behaviour was exercised through the tkinter stand-in on Linux, not a real display, so how the wrapping, the new tab, and the grouped options look on Windows needs one manual look. The BCC run log (`.bcc-runlog`) and revision history (`.bcc-revisions`) folders are still excluded by default and compiled `.bccbin` files are still not included, for the reasons given below.

### Added
- `gui/widgets.py`: `wrapping_label` and `fit_wraplength`. A label created with `wrapping_label` starts at `INITIAL_WRAP` (400 px) and, on every `<Configure>`, sets its `wraplength` to the width it was given less `WRAP_MARGIN` (8), never below `MIN_WRAP` (60); a width of 1 (a label Tk has not placed yet) is ignored. Narrowing the window therefore makes each note wrap sooner and pushes everything below it down, which is the behaviour asked for, and a page that becomes taller than the window gets the scrollbar the scrollable area already provides. `create_text_field` now asks for `width=20` so a text box's requested width is small and its `sticky="ew"` grid column stretches it, instead of the default 80 characters forcing the page wider.
- `gui/exports_tab.py`: the **Exports** tab (`create_exports_tab`, `create_history_section`). Recent Exports moved here from the Extras tab, with the same three buttons (Open Selected Export Folder, Refresh, Clear History) and a new line under the list, filled when a row is selected, that gives the export's folder and its counts. Columns have a minimum width, the Project Folder column stretches, and a horizontal scroll bar appears when the window is narrower than the columns. `gui/window.py` places the tab second, after Build.
- `gui/state.py`: `FULLY_OPTIONAL_TABS` (Extras, Exports) and `LEGACY_SECTION_KEYS`. A tab whose entire content is optional is hidden when all of its View sections are hidden and shown when one is, now for both tabs through one `sync_tab` in `gui/window.py`. The View key for Recent Exports is `exports_history`; `current_section_key` maps the `extras_history` key that v4.6.0 saved (in `app_settings.json` and in a profile's window half) to it, so a hidden Recent Exports stays hidden.
- `export/render.py`: four overview sections, each a `ScanSettings` field and a checkbox: Table of Contents (`include_table_of_contents`; `append_table_of_contents_markdown`, with GitHub-style anchors from `heading_anchor`), Export Settings (`include_export_settings`; `append_export_settings_markdown`, a table of every setting plus the four extension and exclusion lists), File Type Summary (`include_type_summary`; `append_type_summary_markdown`, files, bytes, optional lines, and share of bytes per type with a total row), and Largest Files (`include_largest_files`; `append_largest_files_markdown`, the `LARGEST_FILES_LIMIT` (10) biggest included files by size then path). They are computed from the records the scan already holds, so no file is read again. `planned_sections` is the one function that decides which sections exist; the table of contents and the manifest's new `sections` list both come from it. The archive profile turns all four on; standard turns on only the type summary. `PROJECT_SUMMARY.txt` lists the four switches.
- `cli.py`: `--toc`, `--export-settings`, `--type-summary`, and `--largest-files`, each with a `--no-` form (argparse's `BooleanOptionalAction`); without either, the profile decides.
- `gui/options_tab.py`: `OUTPUT_GROUPS`, the one table of output-section checkboxes, drawn as four labelled groups inside **Included Output Sections**: Overview, Listings, File Contents, and Export Files. A new section is one row there plus its `ScanSettings` field. `create_archive_depth_row` puts **Unpack Nested Archives Down To** under **Scan Inside Archives** in the File Contents group.
- `export/settings.py`: `BCC_RECORD_EXTENSIONS` (`.led`, `.chain`, `.code`, `.history`), included by the archive profile. The ledger (`.led`, one file per process in `.bcc-ledger-<version>`) is exported straight away because that folder is not an excluded folder. `SAVED_LISTS_VERSION` is 3, and `upgrade_saved_lists` adds the four extensions once to archive entries saved at version 2 or earlier, never removing a name.
- `export/git_state.py`: `is_valid_branch`, Git's own rules for a ref name (no control characters, spaces, `~ ^ : ? * [ \`, `..`, `@{`, leading or trailing `/`, trailing `.`, or a component beginning `.` or ending `.lock`).
- `gui/extras_tab.py`: saving, loading, and deleting a custom profile each put a line in the status bar, and loading names the built-in profile it was based on.
- 44 net new tests, 197 in total: `tests/test_export.py` (20 new, 72), `tests/test_archives.py` (9 new, 41), `tests/test_gui.py` (9 new, 38), `tests/test_storage.py` (5 new, 34), and `tests/test_cli.py` (1 new, 12). They cover the table of contents and the manifest's `sections` equalling the real headings for six combinations of switches; the type summary adding up to the manifest and ordering by size; Largest Files ranking and capping; the Export Settings section; the bullet header; the BCC record extensions in archive and not in standard, with the run log and revision history folders staying excluded until removed from the list; redaction of quoted keys, `SECRET_KEY`, and `Authorization` without hiding lines that merely mention a key word; Git branch rules and five crafted `HEAD` files; a corrupt member; a file and folder sharing a name; decompression bounded for ZIP members, for a `.gz` of unknown size, and for a header that overstates; a hand-built cpio naming `../escape.txt`; the containment check; every long label following its width and being placed to stretch; the Git limit under Git State; the nested groups reaching the settings; the Exports tab and the old hidden key; folders-only opening; the status-bar messages; and 120 random settings surviving the window's controls and a saved profile in both directions, with 150 more surviving storage. All 197 pass on Python 3.12 on Linux. Twenty-one deliberate breakages, each re-introducing one of the defects below or removing one of the new behaviours, were applied one at a time to a copy and each was caught by a test.

### Changed
- `gui/options_tab.py`, `gui/state.py`: the **Git History Limit** moved out of the Advanced Filters to the Extras tab, under **Include Git State** (`create_git_section`). `ADVANCED_FILTER_VARS` holds five settings, not six; `advanced_filters_differ` and `reset_advanced_filters` no longer touch the limit, so **Reset to Default Settings** leaves it alone. Picking a built-in profile or loading a custom one still sets it (`apply_settings_to_state`), and a non-numeric value is still rejected when a build or profile save starts.
- `gui/options_tab.py`, `gui/extras_tab.py`, `gui/view_tab.py`, `gui/about_tab.py`, `gui/build_tab.py`: every label that had a fixed `wraplength` (13 of them, 440 to 760 px) is now a `wrapping_label`, and each is placed to stretch (`fill="x"` or `sticky="ew"` in a column with weight). The depth drop-down left the Export Settings frame for the File Content group and is disabled while Scan Inside Archives is off, since it does nothing then.
- `gui/window.py`: the tab order is Build, Exports, Options, Extras, View, About, and the minimum window size is 620x560 (it was 780x680), which the wrapping makes workable.
- `export/pipeline.py`, `export/archives.py`: `scan_archives(root, settings, spool_dir, output_dir=None, ...)` takes the spool folder as a required argument. It used to make a temporary folder of its own when none was given and never removed it.
- `export/archives.py`: one `READ_ERRORS` tuple replaces three copies of the list of exceptions a damaged or unsupported archive can raise. `export/render.py` uses `UNLIMITED_DEPTH` instead of the literal `"unlimited"`. `gui/widgets.py`: `open_folder` looks `os.startfile` up with `getattr` instead of catching every `AttributeError` raised inside it. `application/storage.py`: `list_profiles` skips an entry that is not a JSON object, since it could never be loaded. Unused imports were removed from `export/render.py` and the tests.
- Documentation was updated against the new behaviour: the headers of `export/archives.py`, `export/settings.py`, `export/render.py`, `export/git_state.py`, `cli.py`, `application/storage.py`, `gui/state.py`, `gui/widgets.py`, `gui/options_tab.py`, `gui/extras_tab.py`, `gui/view_tab.py`, `gui/about_tab.py`, `gui/build_tab.py`, `gui/window.py`, and the five test files, and the Output, Profiles, Brisart Custom Code, Desktop window, Custom profiles, Tests, and Troubleshooting parts of `docs/README.md`, which also gains a table of every section of `PROJECT_CONTEXT.md` with its switch and each profile's default. `docs/CHANGELOG.md` has its title and introduction line again; an earlier edit had dropped them. `APP_VERSION` is now `4.7.0`.

### Fixed
- **Text was cut off in a narrow window** (`gui/widgets.py` and the five tabs above). Each note had a fixed `wraplength` wider than the window once it was made narrow, and Tk clips a label at the edge of its container, so the end of every line disappeared. The Options notes beside their checkboxes (560 px next to a column of checkbox labels) were wider than the old 780 px minimum window.
- **One corrupt member ended the whole archive scan** (`export/archives.py`). A damaged deflate stream raises `zlib.error`, which was not among the exceptions caught, so the export stopped with "Error -3 while decompressing data". It is now in `READ_ERRORS`: the member is listed as unreadable and the rest of the archive and the export carry on. `BuildCancelled` is deliberately not in the list, so cancelling still works.
- **A name that is both a file and a folder crashed the archive tree** (`export/archives.py`, `archive_tree`). A ZIP may hold `docs` and `docs/readme.txt`; building the tree called `setdefault` on a file entry and raised `AttributeError`. The tree now draws the name as a folder with the file's size beside it ("also a file").
- **The context file's header ran together into one paragraph** (`export/render.py`). Six consecutive plain lines (created, author, affiliation, root, profile, redaction) are one paragraph in every Markdown renderer. They are a bullet list now.
- **The File Type Summary mentioned Archive Contents when no archive scan was on** (`export/render.py`). The note is written only when the scan is on, so a file without that section never refers to it.
- **Decompression was not bounded by the budget** (`export/archives.py`). A text member was decompressed up to the per-file limit before the total budget was checked, so a ZIP of many large members cost far more than **Max Total MB** of work (10.4 MB were decompressed against a 0.6 MB budget in a reproduction), and a `.gz`, whose size is in no header, was read up to the per-file limit every time. Reading now stops at what is left of the budget, and a member whose header already says it is larger than what is left is not opened (520,000 bytes in the same reproduction).
- **Redaction missed quoted keys and `SECRET_KEY`** (`export/render.py`). The pattern required `:` or `=` straight after the key, so `{"password": "x"}`, `'api_key': 'x'`, and `SECRET_KEY = 'x'` went into the context file in the clear. The pattern allows a closing quote between the key and the separator, adds `secret_key`, and adds `authorization`; the fast ASCII path and the full pattern are built from one string and are tested against each other. Lines that merely mention a key word (`token_count: 5`, `password_hash = x`) are still left alone.
- **A crafted `.git/HEAD` could put text into the export** (`export/git_state.py`, `export/render.py`). The branch was whatever followed `ref:` in the whole file, so a newline and a Markdown heading became part of `PROJECT_CONTEXT.md`; a detached value was shown without being checked as a commit id. Only the first line of `HEAD` is read, a branch must pass `is_valid_branch`, a detached value must be hexadecimal, anything else is treated as unreadable, and the branch, commit, and every warning pass through `escape_table_cell`.
- **The Exports tab and the history could launch a program** (`gui/widgets.py`, `gui/exports_tab.py`). `open_folder` handed any path to `os.startfile`, which runs whatever it is given, and a history entry is plain JSON in a roaming profile. A path that is not a folder is reported and never opened, and the tab checks `is_dir()`, not `exists()`.
- **Extraction was checked by string prefix** (`export/archives.py`, `_inside`). Whether an extracted path stayed inside the scratch folder was decided with `startswith`, which accepts `/tmp/xyz` as inside `/tmp/x`. It compares paths with `os.path.commonpath`. `bsdtar` itself refuses entries that climb out of the folder, and a hand-built cpio naming `../escape.txt` is held by a test.

### Removed
- `create_history_section` from `gui/extras_tab.py` (it is in `gui/exports_tab.py`), the `extras_history` View key (replaced by `exports_history`, with the old key migrated), and the `Git History Limit` row from the Advanced Filters box.

---

## [4.6.0] - 2026-12-16 - Exports can now open archives, including archives inside archives, and write every file inside them at the bottom of PROJECT_CONTEXT.md

A feature release. Project Context Helper can now look inside the ZIP, TAR, 7z, RAR and other archives in a project, read every file in them, and keep going into archives inside archives. The result is an **Archive Contents** section at the very bottom of `PROJECT_CONTEXT.md`, after every embedded project file: a folder tree for each archive, then the full text of every file inside it. How many layers of nested archives are opened is a setting, from 1 to 99 or Unlimited, with 10 as the default.

The scan is off by default in both profiles, and nothing about an export changes unless it is turned on. With it off, the context file, manifest and summary contain no archive section, key or block, and the 120 tests that existed before this release pass unchanged. What does change is small: the version written into every output is now 4.6.0, and `PROJECT_CONTEXT_SETTINGS.json` records the two new settings. Settings saved by earlier versions have neither setting and load with scanning off and a depth of 10, so there is no migration. The Folder Tree, file index, skipped-file details, snapshot ZIP and Git state sections are untouched, and no extension was added to or removed from either profile; every Brisart Custom Code text type was already exported, while compiled `.bccbin` and the ledger `.led` files stay out.

Archive scanning reads archives and writes nothing to the project. It adds no network access and installs nothing, and it does not apply the excluded-folder, excluded-file or extension lists inside an archive, because turning the scan on is the request to see everything. It was run on Linux only: reading 7z through Windows' own `tar.exe`, reading RAR, and the look of the new drop-down on a real display have not been verified.

### Added
- `export/archives.py`: `scan_archives`, `ArchiveReport`, `ArchiveEntry` and `archive_tree`, one implementation of the archive scan. The pipeline opens each archive after capture and before rendering. Files are read one at a time and their text is written to a spool folder in the export's staging area, the same way project files are captured, so memory stays flat however large an archive is. The renderer streams the spool into `PROJECT_CONTEXT.md`, and the spool is removed before the export is published. Whether a file is text is decided from its content, not its extension: a NUL byte in the first 8,192 bytes, or mostly undecodable bytes, makes a file binary, so a `Makefile` or a `.weird` file inside a ZIP is shown and an image is not. Entries inside each archive are processed in name order so the output is stable from run to run.
- `ScanSettings.archive_depth` and the nested-archive rule in `export/archives.py`. An archive found in the project is layer 1, an archive inside it is layer 2, and so on. `archive_depth` is a whole number from 1 to 99 or `unlimited`, default 10 in both profiles. An archive past the limit is not opened: it stays in the tree and in a table of entries listed without contents, with a note naming the limit ("nesting limit of 10 layers"). A nested archive is copied to a scratch file, opened and deleted, and every byte copied counts against **Max Total MB**, so a very deep nest ends at the budget. That was tested with 60 layers and a small budget; an archive that truly contains itself was not constructed. With an unlimited depth, Python's recursion limit is a second stop, and it leaves a note instead of failing.
- ZIP, TAR and single-file readers in `export/archives.py`. ZIP (including `.jar`, `.whl`, `.nupkg`, `.vsix` and `.apk`), TAR (plain, gzip, bzip2, xz) and single compressed files (`.gz`, `.bz2`, `.xz`, which hold one file named without the suffix) are read with the standard library. Archives are recognised by extension only, so `.docx` and `.xlsx`, which are ZIP files, remain single files.
- `find_bsdtar` and the libarchive reader in `export/archives.py`. 7z, RAR, CAB, ISO, zstd, cpio and the other formats libarchive reads are extracted to a scratch folder with `bsdtar` and read from there. `tar.exe`, which ships with Windows 10 and later, is bsdtar; GNU tar is detected and not used, and where no bsdtar exists those archives are listed with a note saying so. The archive's own listing is read first, and one whose files total more than **Max Total MB** is not extracted. Links left behind by an extraction are skipped and never followed.
- `write_archives_markdown`, `archive_manifest` and `depth_text` in `export/render.py`. The section opens with a summary line (archives found, archives opened including nested ones, files captured in full, files listed without contents, the depth in effect). Each archive then gets its kind and size, a folder tree in the style of the project's Folder Tree with opened nested archives drawn as folders, a table of every entry listed without contents and the reason (binary, over **Max File MB**, over **Max Total MB**, link, nesting limit reached, unreadable), and each captured file under a `####` heading whose path joins layers with `!/`, such as `data/release.zip!/release/inner.zip!/config/app.ini`. Archive headings are written as `### Archive: ...`, so a script that splits the context file on ``### ` `` still sees only the project's own files. With **Include File Contents** off the trees and tables remain and the bodies do not.
- `PROJECT_MANIFEST.json` gains an `archives` list with one record per entry: `path`, `kind`, `bytes`, `status`, `note`, and `sha256` and `lines` when **Include SHA256 Hashes** and **Include Line Counts** are on. `PROJECT_SUMMARY.txt` gains an Archive Contents block. Both appear only when the scan is on.
- `ScanSettings.scan_archives` (default false) and `ScanSettings.archive_depth` (default 10), saved in last-used settings and custom profiles and restored by loading one. Picking a built-in profile resets both, like every other setting. `parse_archive_depth` in `export/settings.py` accepts 1 to 99 or `unlimited`, and a saved depth that is neither loads as 10; `validate_settings` and `--archive-depth` refuse one with a message.
- `--scan-archives`, `--no-scan-archives` and `--archive-depth N|unlimited` in `cli.py`, and an `archives` progress phase in `export/events.py` with one step per archive found in the project, visible with `--progress`.
- The **Scan Inside Archives** checkbox and the **Unpack Nested Archives Down To** drop-down in `gui/options_tab.py`, with `archive_depth_var`, `depth_choices`, `depth_to_label` and `label_to_depth` in `gui/state.py`. The drop-down offers "1 layer" through "99 layers" and "Unlimited", sits beside the size limits and is read-only, so no unusable value can be entered.
- 33 net new tests, 153 in total. New file: `tests/test_archives.py` (32), covering off by default and no change to any output when off; every file written in full after the last project file; nothing left in the export folder and nothing added to the project; contents off; a `.zip` read despite the excluded suffix; four-layer nesting; depth 1, depth 2 stopping with the right entry and note, the default of 10 reaching layer 10 and not 11, 40 layers with Unlimited, 99 layers allowed with the hundredth not opened, and the byte budget ending a 60-layer nest under Unlimited; tar.gz, a single `.gz` file and a zip inside a tar inside a gzip stream; real 7z archives read through bsdtar, alone and inside a ZIP; a RAR that cannot be read; a damaged archive inside an archive leaving its siblings readable; binary, oversized and over-budget entries; text detected by content, not extension; redaction on and off; links not followed; `../` and absolute names that stay only names; excluded folders, the output folder and symlinks; the tree shape; cancellation; validation and round-trip of the depth in every accepted and refused form; settings saved before this release; and the real command line with and without each flag, including refusal of 0, 100 and `deep`. Addition to an existing file: 1 in `tests/test_gui.py`, covering the checkbox and the drop-down (100 choices, read-only, "10 layers" by default), their link to the built settings, saving in and loading from a custom profile, and the reset by a built-in profile. All 153 pass on Python 3.12 on Linux. A manual run over a 7z, a zip nested three deep with a binary file and a 20,000-file zip took about 11 seconds and wrote a 1.9 MB context file. The window was run through the tkinter stand-in, not a real display, and nothing was run on Windows.

### Changed
- `export/render.py`: `redact_text` was split out of `safe_read`, so archive text and project files are redacted by one rule. What `safe_read` returns is unchanged.
- Archive text is held to the existing **Max File MB** (per file) and **Max Total MB** (across all archive text and nested archives together), and **Redact Secret Lines**, **Include SHA256 Hashes** and **Include Line Counts** apply to it as they do to project files. No new limit was added.
- `exclude_suffixes` does not stop an archive from being opened, so the default exclusion of `.zip` and `.rar` still keeps those files out of the source contents while the scan lists what is inside them. Folders in the excluded list, the export output folder, the tool's own `.pch-` files and symlinks are still not entered when the project is searched for archives.
- `export/pipeline.py` opens archives after capture and before rendering, and removes the archive spool before publishing, so a published export folder holds only the usual files.
- Documentation was updated against the new behavior: the headers of `export/archives.py`, `export/settings.py`, `export/render.py`, `export/pipeline.py`, `export/events.py`, `cli.py` and `gui/options_tab.py`, and the archive section, the Options description and the Tests table of `docs/README.md`.
- `application/identity.py`: `APP_VERSION` is now `4.6.0`.

---

## [4.6.0] - 2026-12-16 - Exports can now open archives, including archives inside archives, and write every file inside them at the bottom of PROJECT_CONTEXT.md

A feature release. Project Context Helper can now look inside the ZIP, TAR, 7z, RAR and other archives in a project, read every file in them, and keep going into archives inside archives. The result is an **Archive Contents** section at the very bottom of `PROJECT_CONTEXT.md`, after every embedded project file: a folder tree for each archive, then the full text of every file inside it. How many layers of nested archives are opened is a setting, from 1 to 99 or Unlimited, with 10 as the default.

The scan is off by default in both profiles, and nothing about an export changes unless it is turned on. With it off, the context file, manifest and summary contain no archive section, key or block, and the 120 tests that existed before this release pass unchanged. What does change is small: the version written into every output is now 4.6.0, and `PROJECT_CONTEXT_SETTINGS.json` records the two new settings. Settings saved by earlier versions have neither setting and load with scanning off and a depth of 10, so there is no migration. The Folder Tree, file index, skipped-file details, snapshot ZIP and Git state sections are untouched, and no extension was added to or removed from either profile; every Brisart Custom Code text type was already exported, while compiled `.bccbin` and the ledger `.led` files stay out.

Archive scanning reads archives and writes nothing to the project. It adds no network access and installs nothing, and it does not apply the excluded-folder, excluded-file or extension lists inside an archive, because turning the scan on is the request to see everything. It was run on Linux only: reading 7z through Windows' own `tar.exe`, reading RAR, and the look of the new drop-down on a real display have not been verified.

### Added
- `export/archives.py`: `scan_archives`, `ArchiveReport`, `ArchiveEntry` and `archive_tree`, one implementation of the archive scan. The pipeline opens each archive after capture and before rendering. Files are read one at a time and their text is written to a spool folder in the export's staging area, the same way project files are captured, so memory stays flat however large an archive is. The renderer streams the spool into `PROJECT_CONTEXT.md`, and the spool is removed before the export is published. Whether a file is text is decided from its content, not its extension: a NUL byte in the first 8,192 bytes, or mostly undecodable bytes, makes a file binary, so a `Makefile` or a `.weird` file inside a ZIP is shown and an image is not. Entries inside each archive are processed in name order so the output is stable from run to run.
- `ScanSettings.archive_depth` and the nested-archive rule in `export/archives.py`. An archive found in the project is layer 1, an archive inside it is layer 2, and so on. `archive_depth` is a whole number from 1 to 99 or `unlimited`, default 10 in both profiles. An archive past the limit is not opened: it stays in the tree and in a table of entries listed without contents, with a note naming the limit ("nesting limit of 10 layers"). A nested archive is copied to a scratch file, opened and deleted, and every byte copied counts against **Max Total MB**, so a very deep nest ends at the budget. That was tested with 60 layers and a small budget; an archive that truly contains itself was not constructed. With an unlimited depth, Python's recursion limit is a second stop, and it leaves a note instead of failing.
- ZIP, TAR and single-file readers in `export/archives.py`. ZIP (including `.jar`, `.whl`, `.nupkg`, `.vsix` and `.apk`), TAR (plain, gzip, bzip2, xz) and single compressed files (`.gz`, `.bz2`, `.xz`, which hold one file named without the suffix) are read with the standard library. Archives are recognised by extension only, so `.docx` and `.xlsx`, which are ZIP files, remain single files.
- `find_bsdtar` and the libarchive reader in `export/archives.py`. 7z, RAR, CAB, ISO, zstd, cpio and the other formats libarchive reads are extracted to a scratch folder with `bsdtar` and read from there. `tar.exe`, which ships with Windows 10 and later, is bsdtar; GNU tar is detected and not used, and where no bsdtar exists those archives are listed with a note saying so. The archive's own listing is read first, and one whose files total more than **Max Total MB** is not extracted. Links left behind by an extraction are skipped and never followed.
- `write_archives_markdown`, `archive_manifest` and `depth_text` in `export/render.py`. The section opens with a summary line (archives found, archives opened including nested ones, files captured in full, files listed without contents, the depth in effect). Each archive then gets its kind and size, a folder tree in the style of the project's Folder Tree with opened nested archives drawn as folders, a table of every entry listed without contents and the reason (binary, over **Max File MB**, over **Max Total MB**, link, nesting limit reached, unreadable), and each captured file under a `####` heading whose path joins layers with `!/`, such as `data/release.zip!/release/inner.zip!/config/app.ini`. Archive headings are written as `### Archive: ...`, so a script that splits the context file on ``### ` `` still sees only the project's own files. With **Include File Contents** off the trees and tables remain and the bodies do not.
- `PROJECT_MANIFEST.json` gains an `archives` list with one record per entry: `path`, `kind`, `bytes`, `status`, `note`, and `sha256` and `lines` when **Include SHA256 Hashes** and **Include Line Counts** are on. `PROJECT_SUMMARY.txt` gains an Archive Contents block. Both appear only when the scan is on.
- `ScanSettings.scan_archives` (default false) and `ScanSettings.archive_depth` (default 10), saved in last-used settings and custom profiles and restored by loading one. Picking a built-in profile resets both, like every other setting. `parse_archive_depth` in `export/settings.py` accepts 1 to 99 or `unlimited`, and a saved depth that is neither loads as 10; `validate_settings` and `--archive-depth` refuse one with a message.
- `--scan-archives`, `--no-scan-archives` and `--archive-depth N|unlimited` in `cli.py`, and an `archives` progress phase in `export/events.py` with one step per archive found in the project, visible with `--progress`.
- The **Scan Inside Archives** checkbox and the **Unpack Nested Archives Down To** drop-down in `gui/options_tab.py`, with `archive_depth_var`, `depth_choices`, `depth_to_label` and `label_to_depth` in `gui/state.py`. The drop-down offers "1 layer" through "99 layers" and "Unlimited", sits beside the size limits and is read-only, so no unusable value can be entered.
- 33 net new tests, 153 in total. New file: `tests/test_archives.py` (32), covering off by default and no change to any output when off; every file written in full after the last project file; nothing left in the export folder and nothing added to the project; contents off; a `.zip` read despite the excluded suffix; four-layer nesting; depth 1, depth 2 stopping with the right entry and note, the default of 10 reaching layer 10 and not 11, 40 layers with Unlimited, 99 layers allowed with the hundredth not opened, and the byte budget ending a 60-layer nest under Unlimited; tar.gz, a single `.gz` file and a zip inside a tar inside a gzip stream; real 7z archives read through bsdtar, alone and inside a ZIP; a RAR that cannot be read; a damaged archive inside an archive leaving its siblings readable; binary, oversized and over-budget entries; text detected by content, not extension; redaction on and off; links not followed; `../` and absolute names that stay only names; excluded folders, the output folder and symlinks; the tree shape; cancellation; validation and round-trip of the depth in every accepted and refused form; settings saved before this release; and the real command line with and without each flag, including refusal of 0, 100 and `deep`. Addition to an existing file: 1 in `tests/test_gui.py`, covering the checkbox and the drop-down (100 choices, read-only, "10 layers" by default), their link to the built settings, saving in and loading from a custom profile, and the reset by a built-in profile. All 153 pass on Python 3.12 on Linux. A manual run over a 7z, a zip nested three deep with a binary file and a 20,000-file zip took about 11 seconds and wrote a 1.9 MB context file. The window was run through the tkinter stand-in, not a real display, and nothing was run on Windows.

### Changed
- `export/render.py`: `redact_text` was split out of `safe_read`, so archive text and project files are redacted by one rule. What `safe_read` returns is unchanged.
- Archive text is held to the existing **Max File MB** (per file) and **Max Total MB** (across all archive text and nested archives together), and **Redact Secret Lines**, **Include SHA256 Hashes** and **Include Line Counts** apply to it as they do to project files. No new limit was added.
- `exclude_suffixes` does not stop an archive from being opened, so the default exclusion of `.zip` and `.rar` still keeps those files out of the source contents while the scan lists what is inside them. Folders in the excluded list, the export output folder, the tool's own `.pch-` files and symlinks are still not entered when the project is searched for archives.
- `export/pipeline.py` opens archives after capture and before rendering, and removes the archive spool before publishing, so a published export folder holds only the usual files.
- Documentation was updated against the new behavior: the headers of `export/archives.py`, `export/settings.py`, `export/render.py`, `export/pipeline.py`, `export/events.py`, `cli.py` and `gui/options_tab.py`, and the archive section, the Options description and the Tests table of `docs/README.md`.
- `application/identity.py`: `APP_VERSION` is now `4.6.0`.


---

## [4.5.1] - 2026-12-03

The mouse wheel now scrolls the Options and Extras tabs wherever the pointer is inside them. Before this release it scrolled a tab only after the pointer had been on the scrollbar itself.

All 120 tests pass on Python 3.12 (Linux): the 119 from v4.5.0 plus 1 new. The new test fails against the v4.5.0 `gui/widgets.py`, and it also caught two deliberate breakages, applied one at a time and reverted: a text box with more to show losing the wheel to the page, and a small trackpad delta rounding to no movement. The tests drive the window through a recording stand-in for tkinter, so how the wheel feels on a real display still needs a manual check on Windows.

### Fixed
- **The wheel scrolled a tab only from its scrollbar** (`gui/widgets.py`). Each scrollable area bound the wheel when the pointer entered its canvas and unbound it on the canvas's Leave. Tk also sends that Leave when the pointer moves from the canvas onto one of its children, and a tab's content (its labels, frames, and fields) covers the canvas, so the binding was dropped almost at once. Now one application-wide handler, `on_wheel`, finds the widget under the pointer from the event's screen position (`winfo_containing`), walks up its masters to the nearest scrollable area (`area_under`), and scrolls that area. There are no Enter or Leave bindings left. Only the tab under the pointer moves, never a hidden one, and on Windows it no longer matters which widget Tk delivered the event to.
- **Small wheel deltas did nothing** (`gui/widgets.py`). `wheel_units` turns any nonzero delta smaller than one notch (macOS, precision trackpads) into one unit instead of rounding it to zero, which removes the old known limitation.

### Changed
- **A text box keeps the wheel only while it has more to show** (`gui/widgets.py`). `scrolls_itself` treats a Text, Listbox, or Treeview (`SELF_SCROLLING_CLASSES`) whose own view is not its whole content as the wheel's owner; one that shows everything passes the wheel to the page.
- **The Build Complete message lives with the Build tab** (`gui/build_tab.py`, `gui/widgets.py`). `show_build_complete` and `format_git_line` were only ever used by the Build tab, and `gui/widgets.py` says it holds what the tabs share; moving them also removes its import of `export/pipeline.py`, so `gui/widgets.py` now imports only tkinter. The message is unchanged.
- **Documentation**: the headers of `gui/widgets.py` (rewritten for the new wheel handling, with its Enter/Leave pitfall under Edge cases), `gui/build_tab.py`, `export/pipeline.py`, `tests/test_gui.py`, and `tests/fake_tk.py`, and the View and Tests parts of `docs/README.md`. `APP_VERSION` is now `4.5.1`.

### Tests
- `tests/test_gui.py` (one new, one updated): with no Enter or Leave bindings, the wheel over a label deep in the Options tab scrolls the Options tab only; over the Extras tab it scrolls Extras even though the event was delivered to the Options canvas; Linux Button-4 and Button-5 and a small trackpad delta each move one unit; a text box with more to show keeps the wheel and one that shows everything passes it on; and with the pointer over no widget, the widget the event arrived at decides. The scrollbar test drives the wheel the same way.
- `tests/fake_tk.py`: `winfo_containing` reports `POINTER[0]`, the widget a test puts under the pointer, and `winfo_class` reports the stand-in's class name.

---

## [4.5.0] - 2026-12-03

Archive exports of a Brisart Custom Code repository now include the results of `bcc verify`. BCC's own file types were already all exported (language files in both profiles, recorded files in archive), but `build/` is an excluded folder, so the files that say why a test failed (`build/NAME-tests.out`, `build/command.out` and `.err`, `build/studio-launch.txt`) never reached an export, and neither did the run folders `BCC Studio.bat` keeps under `build/output/runs/`. `build/` stays excluded; only those results are read from it.

All 119 tests pass on Python 3.12 (Linux): the 114 from v4.4.0 plus 5 new. Five deliberate breakages were applied one at a time and reverted, and each was caught: only `build/` read and not the newest run, the oldest run read instead of the newest, results read when `.out` is not included, results read outside a BCC repository, and `build/` read twice when it is not excluded. Not yet run against the real repository on Windows.

### Added
- **BCC test results in the archive profile** (`export/settings.py`, `export/scan.py`). `BCC_RESULT_EXTENSIONS` is `.out` and `.err`, archive only, since those names turn up in projects that are not BCC. When the export root is a BCC repository (`is_bcc_repository`: a `cli.bcc` file and a `seed` folder), `build/` is an excluded folder, and `.out` or `.err` is included, `discover_candidates` also reads the regular files directly in `build/` and in the newest `build/output/runs/<run>/` (`bcc_result_folders`; run folders are named by time) whose extension is in `BCC_RESULT_FILE_EXTENSIONS` (`.out`, `.err`, `.txt`, `.bccdoc`) and is included. Executables, `build/cache`, every other subfolder, and older runs are still left out, and `.exe` is still an excluded suffix. A result over the per-file limit is skipped as `file_too_large` and fails a required completeness check like any eligible file.
- **The folder tree lists them** (`export/scan.py`). `build_tree` applies exclusions only, so it would have hidden files that are in the index; the results read from `build/` are listed after the tree under "BCC results read from the excluded build/ folder".

### Changed
- **Saved settings are upgraded once more** (`export/settings.py`). `SAVED_LISTS_VERSION` is 2. `upgrade_saved_lists` now applies each version's additions from the version an entry was saved with: an entry from v4.3.0 or earlier gets everything at once, and an entry saved by v4.4.0 (version 1) gets only `.out` and `.err`, and only if it was saved from the archive profile. A name removed under v4.4.0 stays removed.
- **Documentation** (`docs/README.md`, and the headers of `export/settings.py` and `export/scan.py`). The Profiles table has a BCC test results row, the Brisart Custom Code section says what is read from `build/`, and the Troubleshooting table covers missing results. `APP_VERSION` is now `4.5.0`.

### Tests
- `tests/test_export.py` (four new): archive exports the five results in `build/` and the newest run and nothing else (not the older run, the cache, the executables, or `notes.md`), with completeness PASS, the content and the tree showing them, and no `.exe` in the ZIP; nothing is read from `build/` outside a BCC repository or by the standard profile (which includes `.txt` and `.bccdoc` but not `.out`); with `build` not excluded every file is captured once and every run is walked normally; a result over the file limit fails required completeness. The miniature repository's generated `.bccdoc` moved to `build/cache/`, which is still never read.
- `tests/test_storage.py` (one new, three updated): settings saved by v4.4.0 gain only `.out` and `.err` in archive and nothing in standard, and a name removed under v4.4.0 stays removed; the v4.3.0 fixtures and markers use version 2.

---

## [4.4.0] - 2026-11-30

Project Context Helper now exports a whole Brisart Custom Code (BCC) repository. Before this release only `.bcc` was an included extension, so an export of a BCC repository left out its documents, value files, packages, the recorded command-test files, and the seed's hash and seal, and the Source Completeness Check still said PASS because those files were intentional exclusions, not failures. The language's own files are now in both profiles; the files a BCC repository records beside its source are in the archive profile; and the folders `bcc` generates beside a repository are never exported. Settings saved by earlier releases are brought up to date automatically the first time 4.4.0 starts, so nobody has to reset anything by hand. Every other output format is unchanged.

All 114 tests pass on Python 3.12 (Linux): the 106 from v4.3.0 plus 8 new. The export tests build a miniature BCC repository (source, a document, a value file, a package, five kinds of recorded test file with an uppercase extension among them, the seed and its hash and seal, `build/`, a compiled `.bccbin`, and the four generated folders) and export it with both profiles; the settings tests start from files written the way v4.3.0 wrote them, and one runs the real `run.py`. Eighteen deliberate breakages were applied to the finished tree one at a time and reverted, and each was caught: the recorded files missing from archive or leaking into standard, the generated folders not excluded, `.bccdoc` or `.sha256` dropped from the lists, the fence hint missing, `.exe` no longer excluded, and, for the upgrade of saved settings, archive entries missing the recorded extensions, standard entries getting them, the folders not added, the version marker ignored, not written by a profile save or a last-used save, a boolean accepted as a version, a list that is not a list overwritten, profiles not written back, the command line never upgrading, and the upgrade running without the settings lock.

It was also run on the real repository: v4.4.0 exported `95_Brisart_Custom_Code` (162 `.bcc` files, the two `.md` files in `docs/`) plus `tests/commands/help-unknown.expected`, which v4.2.0 skipped. Nothing in that folder was skipped for its extension, so the `.bccdoc`, `.bccv`, `.bccpkg`, `.args`, `.exit`, `.input`, `.seal`, and `.sha256` files and the `seed` folder that BCC's own tests expect are not in that folder on disk; the lists were not what hid them.

### Added
- **BCC language files in both profiles** (`export/settings.py`, `export/render.py`). `BCC_LANGUAGE_EXTENSIONS` is `.bcc`, `.bccdoc` (documents), `.bccv` (value files), and `.bccpkg` (packages, which are plain text). They are part of `STANDARD_EXTENSIONS`, so archive inherits them, as it did `.bcc` in v4.2.0. `.bccdoc`, `.bccv`, and `.bccpkg` are fenced as `bccdoc`, `bccv`, and `bccpkg` in `PROJECT_CONTEXT.md`.
- **BCC recorded files in the archive profile** (`export/settings.py`). `BCC_RECORDED_EXTENSIONS` is `.args`, `.input` (what a recorded command test runs and reads), `.expected`, `.exit` (what it must print and return), `.seal`, and `.sha256` (the seed's seal and hash, `seed/bcc.exe.seal` and `seed/bcc.exe.sha256`). They are archive only on purpose: `.input`, `.exit`, and `.sha256` also name files in projects that are not BCC, and the standard profile is the quick overview. They render as plain text.
- **The folders `bcc` generates are excluded by default** (`export/settings.py`). `BCC_GENERATED_DIRS` is `.bcc-runlog` (the run log), `.bcc-revisions` (the revision history), `.bcc-lease`, and `.bcc-tmp`, added to `DEFAULT_EXCLUDE_DIRS`. They are one machine's records and scratch files, not source, and `bcc` itself treats a folder that starts with a dot as generated. Each is skipped as one folder record, and none appears in the folder tree or Git State.

- **Saved settings are upgraded automatically, once** (`export/settings.py`, `application/storage.py`, `cli.py`). Last-used settings and custom profiles hold their own lists, so a window or command line that restored them would never have seen the new names. Each saved entry now carries `lists_version` (the version of the built-in lists it was saved with). At start-up, right after the v4.2.0 move of settings into the per-user folder, `upgrade_saved_lists_once()` adds the BCC names to every entry that has no version, under the settings lock, and a line on stderr says what was upgraded (for example `Added the Brisart Custom Code file types to saved settings (last-used settings, 2 custom profiles).`).
  - **Only names are added.** An entry saved from the archive profile gets the language and the recorded extensions, an entry saved from the standard profile only the language ones, and every entry the four generated folders. Nothing is removed, sizes, switches, the window half of a profile, and every other field stay as they were, and a list that is missing or is not a list of text is left alone.
  - **Once per entry.** After the upgrade the entry is marked, and so is every entry the app saves from now on (`save_last_settings`, `save_profile`), so a name the person later removes stays removed. The marker lives only in the saved files; `PROJECT_CONTEXT_SETTINGS.json`, which is the exported record of an export, has none.
  - **Failures are quiet and safe.** A file that is missing or is not valid JSON (a corrupted `custom_profiles.json` is never rewritten) is skipped and tried again at the next start. If the settings folder is busy or cannot be written, a warning names it, the files are unchanged, and the program carries on.

### Changed
- **Presets are built from the new constants** (`export/settings.py`). `STANDARD_EXTENSIONS` and `ARCHIVE_EXTENSIONS` no longer list `.bcc` by hand; they include `BCC_LANGUAGE_EXTENSIONS` and `BCC_RECORDED_EXTENSIONS`.
- **Documentation** (`docs/README.md`, and the headers of `export/settings.py`, `export/render.py`, and `tests/test_export.py`). The Profiles table has the two new rows, a Brisart Custom Code section says what is and is not exported and that saved settings are upgraded on their own, and the Troubleshooting table covers missing BCC files. The headers of `application/storage.py`, `cli.py`, `tests/test_storage.py`, and `tests/test_cli.py` describe the upgrade. `APP_VERSION` is now `4.4.0`.

### Tests
- `tests/test_storage.py` (new, five tests): archive entries (last-used settings and a profile) gain exactly the archive lists plus the person's own extra name, nothing else in the file changes, the window half of a profile is kept, the second run changes no byte; standard entries gain only the language extensions and the folders while a profile saved from archive in the same file gains all of them; a name removed after the upgrade is not added back, even after another save; a corrupted `custom_profiles.json` is left byte for byte while last-used settings are still upgraded, and entries that are text, a number, a list with a non-text item, already marked, or marked with `true` are each handled as described; a busy settings folder raises and every file is unchanged.
- `tests/test_cli.py` (new): the real `run.py`, started on v4.3.0-style files, announces the upgrade on stderr, and an export that uses last-used settings then includes a `.bccdoc` and a `.expected` and skips `.bcc-runlog`; a second start prints nothing.
- `tests/test_export.py` (new):
  - **Archive** exports all thirteen language and recorded files of the miniature repository, including `Hello2.EXPECTED` (extensions compare case-insensitively), with completeness PASS; skips `seed/bcc.exe` as `excluded_suffix:.exe`, `build/`, and `app.bccbin`; skips each generated folder as `excluded_directory:<name>` with nothing from inside it in the context, the tree, or the ZIP; fences the new types as `bccdoc`, `bccv`, `bccpkg`, and `text`; and the ZIP holds `hello.expected` byte for byte and no `bcc.exe`.
  - **Standard** exports only the six language files and skips the six recorded files as `extension_not_included`.

### Compatibility limits
- **Exports of a BCC repository are larger.** Archive now includes the recorded test files and the seed's hash and seal. Nothing is removed from any export.
- **Settings saved by v4.3.0 or earlier are changed once, by adding names.** `last_export_settings.json` and `custom_profiles.json` are rewritten at the first start of 4.4.0 with the BCC extensions and folders added and a `lists_version` key. An entry whose BCC names you had removed by hand before then (not possible before this release, because they did not exist) would get them back. Older releases ignore `lists_version`, so going back to 4.3.0 keeps working.
- **`seed/bcc.exe` is never exported.** `.exe` is an excluded suffix, so a snapshot of the repository carries the seed's hash and seal but not the program; keep the seed where you already keep it.
- **BCC signing keys are not exported.** They are `.key` files in a keyring outside the repository (`BCC_KEYRING`, else `%USERPROFILE%\.bcc-keys`), and `.key` is an excluded suffix. A key copied into a repository under another name would be exported like any other file with an included extension; keep keys out of it.
- **BCC's own repository check will object to the export folder.** `PROJECT_CONTEXT_EXPORTS` is not a folder that starts with a dot, so `bcc verify` counts it as a file of the repository; move it out first, as `tests/repository.bcc` says.
- **Redaction is unchanged.** In the archive preset it hides lines in `PROJECT_CONTEXT.md` that look like a `key:` or `token=` assignment, which can also hide harmless BCC lines; the ZIP and the hashes hold the original bytes. `PROJECT_CONTEXT_SETTINGS.json` in an earlier export shows redaction off, so that export was not affected.
- **No setting, command-line flag, manifest field, or other output changed.** The only new key is `lists_version` in the two saved settings files.

---

## [4.3.0] - 2026-11-30

The Advanced Filters now sit behind an **Expert Mode** button on the Options tab, and they have a **Reset to Default Settings** button. Before this release the six settings that can silently change what an export contains (included extensions, excluded folders, files, and suffixes, required completeness, and the Git history limit) were always on screen, and the only way back from a bad edit was to pick a built-in profile again on the Build tab, which also reset every other setting. Expert Mode is off by default, so a new window shows the everyday options only. The Reset button restores just those six settings to the defaults of the profile selected on the Build tab, after asking.

All 106 tests pass on Python 3.12 (Linux): the 101 from v4.2.0 (four of them updated for the new contract, see Tests) plus 5 new. The GUI was checked through the tkinter stand-in, not a real display, so the button's size, spacing, and the way the section appears need one manual look on Windows. Nine deliberate breakages were applied to the finished tree one at a time and reverted, and each was caught by at least one test: Reset also resetting every other setting, Expert Mode on by default, Expert Mode not saved, the difference check always answering "same", Reset not asking first, a profile dropping Expert Mode, the Advanced Filters ignoring Expert Mode, a string such as `"true"` accepted as the flag, and the difference check comparing with the archive defaults whatever profile is selected.

### Added
- **Expert Mode button** (`gui/options_tab.py`, `gui/state.py`, `application/storage.py`). One button under the output-section checkboxes reads `Expert Mode: Off` or `Expert Mode: On` and toggles `GuiState.expert_mode_var`. While it is on, the Advanced Filters box is shown under it; while it is off, the box is hidden and its space is given back. Expert Mode is a view choice: it never changes a setting, and the filters keep applying to every build while hidden (the same rule the View tab already follows).
  - **Remembered.** `AppPreferences` gains `expert_mode` (default off), saved to `app_settings.json` on every change like the other window preferences. Only a real JSON boolean counts, so `"true"` is read as off.
  - **Saved in profiles.** The window half of a custom profile (`ProfileWindow.preferences`) now carries it, so loading a profile that was saved with Expert Mode on turns it on and updates the button.
  - **A note beside the button** says what it does. While Expert Mode is off and the six settings are not the selected profile's defaults, it says instead that custom filters are active and still apply, so a hidden edit (for example `.env` removed from Excluded files) is not forgotten. The note follows every filter control and the profile dropdown, so a loaded profile or a reset updates it.
- **Reset to Default Settings button** (`gui/options_tab.py`, `gui/state.py`). It sits at the bottom of the Advanced Filters box.
  - It restores the six settings (the four lists, required completeness, and the Git history limit) to the defaults of the profile selected on the Build tab: picking `standard` first gives the standard lists, `archive` the archive lists. Nothing else changes: sizes, output sections, the profile, CPU Cores, Git State, and the output folder stay as they were.
  - It asks first ("Your changes to them will be lost"), and answers "already the defaults" instead of asking when nothing differs. After a reset the status bar says which profile's defaults were restored.
  - Text that cannot be read as filters (a path in a folder name, a non-numeric Git limit) counts as different from the defaults, so a reset is offered for exactly the states that would fail validation.
  - `advanced_filters_differ()` and `reset_advanced_filters()` live in `gui/state.py`, which already owns the conversion between the window and `ScanSettings`. `apply_advanced_filters()` is the one place that writes the six settings into their controls; `apply_settings_to_state()` now calls it instead of repeating those lines, so a preset and a reset cannot drift apart.

### Changed
- **The Advanced Filters are no longer a View-tab section** (`gui/state.py`, `gui/view_tab.py`). `options_advanced` is removed from `SECTIONS`: with Expert Mode controlling the same box, a second checkbox could only disagree with it. The View tab lists seven sections instead of eight.
- **The hide-and-restore holder is shared** (`gui/state.py`). `optional_section()`'s holder logic (the permanent holder frame and the 1-pixel placeholder that stop Tk from leaving a gap or a scrollbar behind) moved to `hideable_frame(variable, ...)`, which `optional_section()` calls with a View checkbox's variable and the new `expert_section()` calls with `expert_mode_var`. `follow_variable()` is the one show-or-hide-on-change helper; `bind_visibility()` calls it. Behavior of every existing section is unchanged, and the existing space-giving-back test now covers the Expert Mode section too.
- **Documentation** (`docs/README.md`, and the headers of `gui/options_tab.py`, `gui/state.py`, `gui/view_tab.py`, `gui/extras_tab.py`, `application/storage.py`, `tests/test_gui.py`, `tests/test_storage.py`). The Options, View, Custom profiles, Tests, and Troubleshooting sections describe Expert Mode and the Reset button; the Custom Profiles text in the window says a profile also saves Expert Mode. `APP_VERSION` is now `4.3.0`.

### Tests
- `tests/test_gui.py` (new):
  - The Expert Mode button is on the Options tab, starts off, shows and hides the Advanced Filters, changes its own text, saves to `app_settings.json`, and a new window restores it. A `hidden_sections` list written by v4.2.0 that names `options_advanced` is ignored and dropped on the next save, and the View tab has no Advanced filters checkbox.
  - The note beside the button is the plain one, the custom-filters one when a filter differs (including text that is not valid filters, and filters that equal the archive defaults while `standard` is selected), and the one for Expert Mode on.
  - Reset to Default Settings says "already default" when nothing differs, does nothing when the question is declined, and when accepted restores exactly the selected profile's six settings (checked against `settings_for_profile` for both profiles, including the text boxes) while a changed size limit, ZIP option, CPU Cores choice, Git State, and output folder stay as they were.
- `tests/test_storage.py` (new): `expert_mode` is read only from a real boolean, is off when missing (a file written by v4.2.0) or mistyped, is written as a JSON boolean, and travels in the window half of a profile (a v4.2.0 window half without it loads with Expert Mode off, and its settings are unchanged).
- Four existing tests changed because their contract changed, not to make them pass: the Advanced Filters edit test and the space-giving-back test turn Expert Mode on instead of using a View checkbox (the Advanced Filters are now hidden at startup), the View tab test expects seven sections, and the profile round trip expects `expert_mode` in the stored window half and restores it.

### Compatibility limits
- **The Advanced Filters are hidden until Expert Mode is turned on.** A window that showed them in v4.2.0 shows the Expert Mode button instead. Nothing was lost: the filters, their values, and their effect on exports are unchanged, and the note beside the button says when they are not the defaults.
- **Nothing an export reads or writes changed.** `ScanSettings`, the presets, the command line, the manifest, and every generated file are as in v4.2.0 apart from the version string. Expert Mode is not an export setting and is not in `PROJECT_CONTEXT_SETTINGS.json`.
- **`app_settings.json` gains an `expert_mode` key.** v4.2.0 ignores it. A `hidden_sections` entry for the removed View section is ignored here and dropped on the next save.
- **Profiles.** A profile saved by this release with Expert Mode on turns it on when loaded; a profile saved by v4.2.0 (a window half with no `expert_mode`) loads with it off, which is the default. A profile saved without a window half (the command line) leaves Expert Mode as it is.
- **Reset restores the selected profile's defaults, not an earlier value.** It does not restore what a loaded custom profile or the last build held before the edit, and it cannot be undone; load the profile again for that.
- **Not verified on a real display:** the button's width, the spacing of the Reset row, and how the box appears and disappears in a real Tk window (the stand-in measures space, not appearance).

---

## [4.2.0] - 2026-11-21

Exports are much faster, and the window is reorganized. On a 1,000-file, 21 MB test project the same archive export dropped from 17.6 s to 7.6 s on a machine with one usable CPU core. Producing the files ("rendering") went from 11.6 s to 1.5 s and folder discovery from 0.55 s to 0.07 s. Every output file is byte-for-byte identical to v4.1.0 apart from the version string, and every ZIP member has identical contents (member modification times are now the files' real ones, see Fixed). **Performance** and **Recent Exports** moved to the Extras tab, and a new **View** tab ("What do you want to see?") hides any optional section with a checkbox.

All 101 tests pass on Python 3.12 (Linux): the 60 from v4.1.0 plus 41 new. The GUI was checked through the tkinter stand-in, not a real display. Parallel ZIP compression could not be timed on multiple cores here, because the build machine had one usable core (two threads or two processes took twice as long as one). On that machine the ZIP step is unchanged (4.7 s against zipfile's 4.1 s, about 2% slower when isolated). On a multi-core computer it should scale with the cores, but that is not yet measured.

### Added
- **Brisart Custom Code (`.bcc`) is exported by both profiles** (`export/settings.py`, `export/render.py`). `.bcc` joins the standard extensions, so archive inherits it, and embedded `.bcc` files are fenced as ```` ```bcc ```` instead of plain text. Compiled `.bccbin` artifacts are still skipped as `extension_not_included`, and a project's `build/` folder is still excluded, so only source is captured.

- **Custom profiles save everything** (`application/storage.py`, `gui/state.py`, `gui/extras_tab.py`). A profile used to hold only the export settings. It now also holds the window half: Open Export Folder After Build, which View sections are hidden, and, if *Include the project folder when saving* is ticked (the default), the project folder. Loading a profile sets the whole window, so a shared computer can keep one profile per person or purpose and a person loads theirs instead of changing everything each time.
  - The window half is stored as a `window` block inside the profile's entry. The command line and releases up to v4.2.0 read only the settings and ignore the block, so a profile saved by the window still works with `--load-profile`.
  - Saving from the command line replaces the settings and keeps the window half the window stored (`save_profile(..., window=None)`). The window always writes both halves.
  - A profile without a window half (saved by the command line or v4.2.0) loads its settings and leaves the View choices and Open Export Folder After Build alone, and the confirmation says so. A stored project folder that does not exist on this computer is skipped with a note instead of being half-applied.
- **Advanced Filters on the Options tab** (`gui/options_tab.py`, `gui/widgets.py`). The settings that had no control now do: included extensions, excluded folders, excluded files, excluded suffixes, *Stop the export if an eligible file cannot be captured* (required completeness), and the Git history limit. Together with the existing controls, every `ScanSettings` field can be seen and edited in the window, which is what makes a profile able to hold all of them. The four lists are word-wrapped text boxes (`create_text_field()`) that stay in step with their variable on typing, paste, cut, and undo; items are separated by commas or new lines. The section is hideable from the View tab like the others.
  - Validation happens when a build or profile save starts: an empty extension list is rejected (nothing would be exported), and a folder or file name containing a path separator is rejected because the scanner compares one entry name at a time.
  - Extensions and suffixes are lowercased with a leading dot, like `--extensions`.
  - Removing an entry removes its protection: clearing `.env` from Excluded files exports it. The section says so.

### Changed — speed
- **Rendering PROJECT_CONTEXT.md was the bottleneck, not file gathering** (`export/render.py`). Two hot spots took 18 of 20 profiled seconds:
  - `source_fence()` walked every character of every embedded file in Python to find the longest backtick run (12.9 s). It now uses one regex.
  - Redaction ran the case-insensitive secret pattern on every line (4.8 s). It now searches the whole text once, and only files with a possible match are checked line by line. ASCII text is searched lowercased with a case-sensitive copy of the pattern (`has_secret()`), about nine times faster and exactly equivalent for ASCII. Non-ASCII text still uses the original pattern, so characters such as `ſ` and the Kelvin sign match as before.
  - The result of `safe_read()` is unchanged in every case.
- **PROJECT_CONTEXT.md is streamed to disk** (`write_context_markdown()` replaces `build_context_markdown()`), one embedded file at a time, instead of being built as one string. Peak memory no longer grows with the size of the export.
- **Discovery and the folder tree use `os.scandir`** (`export/scan.py`). There is one stat per entry, which Windows returns with the directory listing at no extra cost, and the exclusion sets are lowercased once per scan (`Exclusions`) instead of once per file. Pathlib objects are created only for included files. The tree tracks real paths incrementally, so only symlinks call `realpath()`; v4.1.0 resolved every entry.
- **Capture threads do more of the work** (`export/scan.py`). Each thread now writes its own spool file, so disk writes run in parallel. Batches are four times the thread count instead of twice.
  - Line counts use `count_lines()`, which counts `\n` bytes and decodes only when the file contains another kind of line break. A 20,000-case test checks it against `len(decode().splitlines())`.
- **The ZIP uses every core** (new `export/snapshot.py`, which takes over `create_snapshot_zip` from `export/render.py`).
  - Each member is split into 1 MiB blocks that the capture threads deflate in parallel (zlib releases the GIL). Each block is primed with the previous 32 KiB and sync-flushed, the pigz technique, so they join into one valid DEFLATE stream.
  - A small standard-library writer then writes the blocks in order, with ZIP64 records when sizes, offsets, or member counts need them, and patches each local header with its CRC and sizes.
  - Python's `zipfile` compressed one member at a time on one core, and the 20+ MB `PROJECT_CONTEXT.md` alone kept one core busy for two seconds; its blocks now spread across cores too.
  - Compression level is still 6. The archive is about 0.003% larger (7,802,393 against 7,802,146 bytes on the test project).
  - Raw bytes in flight are capped at 256 MB.
- **Git State no longer walks excluded folders** (`export/git_state.py`). The working-tree comparison used `rglob("*")` and filtered afterwards, entering every file under `node_modules` and similar folders. It now uses `os.walk` and prunes `.git` and excluded folders.

### Changed — window
- **Performance (CPU Cores) moved from Options to Extras**, and **Recent Exports moved from About to Extras** (`gui/extras_tab.py`). Extras now holds Git State, Performance, Custom Profiles, and Recent Exports. The Performance note now says cores also compress the ZIP.
- **New View tab** (`gui/view_tab.py`) titled *What do you want to see?*. Each optional section has a checkbox, grouped by tab, and unselecting one hides it at once:
  - **Build:** Profile description, List of generated files.
  - **Options:** Option descriptions.
  - **Extras:** Git State, Performance, Custom Profiles, Recent Exports.
  
  A hidden section comes back in its original place, and **Show Everything** restores all of them. Hiding never changes a setting: Git State hidden while checked still adds Git State to every export.
  - **Everything below a hidden section moves up.** The View tab's intro says so. (This did not work in the first build of this release; see Fixed.)
  - **A tab with nothing left disappears.** If all four Extras sections are hidden, the Extras tab itself is hidden (`gui/window.py`, through the notebook's `hidden` tab state, which keeps its place between Options and View) and returns the moment one section is shown. This replaces the "every section is hidden" note an empty Extras tab used to show. It is applied at startup from the remembered choice, and it cannot lock anyone out because the View tab is never hidden.
  - **Scrollbars appear only when needed** (`gui/widgets.py`). Options and Extras used to pack their scrollbar unconditionally, so it stayed visible even when nothing could scroll. `create_scrollable_area()` now sizes the scroll region to the content's requested height and packs the scrollbar only while that exceeds the visible height (`scrollbar_needed()`); when it goes away the view returns to the top, and the mouse wheel does nothing while it is hidden. The layout is recomputed when the content resizes, when the area resizes, and when a tab is mapped, so a tab that was hidden while sections changed is right the moment it is shown. An area Tk has not sized yet never shows a scrollbar.
  - The window is never resized to fit its content.
- **The choice is remembered** in `app_settings.json` as `hidden_sections` (`storage.py`). Only strings from a JSON list are accepted, and the file is saved on every change.
- **About** shows attribution only (`gui/about_tab.py`). `create_about_tab()` no longer takes a state argument.
- `gui/state.py` owns the section list (`SECTIONS`) and the helpers tabs use (`bind_visibility`, `optional_section`, and `has_visible_sections`, which `gui/window.py` asks whether Extras has anything left to show). Each optional section sits in a permanent holder frame, so it returns to the same position when shown again, and the holder keeps a 1-pixel placeholder while the section is hidden so it shrinks (see Fixed).
- Tab order: Build, Options, Extras, View, About.
- **View tab has an eighth section, Advanced filters** (Options tab), listed after Option descriptions. Hiding it never changes a setting.

### Changed — layout
- **Only `run.py` and `cli.py` remain in the project root.** `app.py` is now `application/identity.py` and `storage.py` is now `application/storage.py`. Both were support modules, not entry points, and a root listing made `app.py` look like a second way to start the program.
  - The folder is named `application` rather than `app` on purpose. A leftover `app.py` next to an `app/` folder would win the import and fail with "app is not a package"; no other file now has that name.
  - `import storage` became `from application import storage`, so every `storage.save_profile(...)`-style call is unchanged. `from app import X` became `from application.identity import X`.
  - **Saved state no longer sits next to the program.** See the next item.
  - `application/identity.py` imports nothing and is a leaf, so the engine can read the shared file names without loading `application/storage.py`; `tests/test_export.py` checks both directions.
  - The layout map in `run.py` was rewritten to say so: `application/` holds both ends, with `storage.py` above the engine and `identity.py` below it.

- **State files moved out of the install folder into a per-user folder** (`application/storage.py`, `application/identity.py`, `cli.py`). `app_settings.json`, `last_export_settings.json`, `custom_profiles.json`, and `build_history.json` now live in `%APPDATA%\Brisart Research Archive\Project Context Helper` on Windows (`~/Library/Application Support/...` on macOS, `$XDG_CONFIG_HOME` or `~/.config/...` elsewhere). The `Brisart Research Archive` folder is shared with the author's other tools; its name and the app folder's name are `STATE_VENDOR_DIRNAME` and `STATE_APP_DIRNAME` in `application/identity.py`, and renaming either would orphan saved data. The root now stays clean after the program runs, and replacing the application folder to update can no longer touch saved settings. `PCH_STATE_DIR` still overrides the folder, for example to keep everything beside the program on a USB drive.
  - **Existing files are moved automatically, once** (`migrate_legacy_state()`, called from `cli.main` so every launch path covers it). Each file is copied through a temporary file, fsynced, size-checked, and only then removed from beside `run.py`. Nothing is overwritten: if the new folder already has a file of that name, the old copy stays for you to delete. A failed copy keeps the original and prints a warning naming both folders. If the install folder is read-only the copy still succeeds, the original stays, and the next run skips it. The move takes the same lock as every other save, so several windows starting together move each file exactly once. It never runs when `PCH_STATE_DIR` is set.
  - `application_dir()` no longer special-cases a frozen executable. Settings of an executable build used to sit beside the `.exe` and now move to the per-user folder like everything else.
  - **%APPDATA% is the roaming profile**, which a domain can sync between computers, and `build_history.json` holds this computer's paths. Set `PCH_STATE_DIR` if that matters.
  - The state file names stay in the scanner's default exclusions so a copy left beside `run.py` is still never exported.

### Fixed
- **Hiding a section on the View tab left an empty gap, and the scrollbar never went away** (`gui/state.py`). Tk stops managing a frame's size the moment its last child is removed: the frame keeps its old height. Every optional section (List of generated files, Advanced Filters, and all four Extras sections) sat alone in a holder frame, so hiding the section emptied the holder, the holder kept the section's height, and nothing below it moved up. Because the tab's content therefore never got shorter, the scrollbar could not disappear either. The earlier collapse and scrollbar work only held where Tk shrank the content. `optional_section()` now keeps one child in the holder at all times: a 1-pixel placeholder while the section is hidden, added before the section is removed and removed after it is shown again, so the holder is never empty and adds no pixels while the section is visible. The other hide and show paths (the profile description and the option descriptions on the Build and Options tabs) were checked and are safe, because their frames keep other children.
  - The test stand-in (`tests/fake_tk.py`) now has a small layout model that copies this one Tk rule, and a test that hides each of the six sections measures the holder and the tab and fails on the earlier build ("an empty 30px gap is left where the section was"; Extras content still 832px tall after hiding Recent Exports). The previous reflow test computed the expected heights itself, so it could not have caught this.
  - This is verified in the stand-in, and the cause is documented Tk behavior, but it has not been run in a real Tk window: please hide each section once on Windows and confirm.
- **ZIP members recorded the export time instead of the file's real modification time** (`export/scan.py`, `export/snapshot.py`). The ZIP is built from the staged copies, and a copy's time is when it was made, so every `project_files/` member showed the minute of the export. A preservation snapshot must keep when a file was last changed. Each staged copy now gets the original's modification time, and a time ZIP cannot hold (before 1980) becomes 1980-01-01. The four generated files still carry the export time.
- **A time the operating system cannot convert aborted the whole ZIP** (`export/snapshot.py`). Windows rejects file times before 1970 (extracted archives sometimes carry 1601 dates), and absurd values overflow; either raised an `OSError` out of the export. Such a time now becomes 1980-01-01.
- **Compound exclude-suffixes such as `.min.js` never matched** (`export/scan.py`). A file's last suffix (`.js`) can never equal a two-dot entry, so the rule silently excluded nothing and minified files were exported. Compound exclude-suffixes now match by filename ending, the same rule compound include-extensions already used. Include-extensions and exclude-suffixes also compare case-insensitively now, so `.PY` or `.TMP` in a saved profile or hand-edited file takes effect; folder and file exclusions already did.
- **Settings that silently did nothing were accepted** (`export/settings.py`). The window already rejected an empty extension list, but the command line and saved profiles did not: `--extensions ","` produced an export of 0 files with no error. Also accepted and ignored: an extension or suffix without a leading dot (`py`), and a folder or file exclusion containing a path separator (`--exclude-dir src/generated` never matched, so the folder was exported). `validate_settings()` now rejects all three with a message naming the entry. Both presets and the window's lists are unaffected.
- **One file that could not be staged aborted the whole export with a bare OS error** (`export/scan.py`). Copying a file into the staging folder can fail where reading it did not, notably a path too long for Windows once the staging prefix is added. The error escaped from a capture thread and named no file. That file is now skipped as `read_unavailable`, which archive mode lists by name and stops on, and standard mode records and continues.
- **`gui/window.py` was a second entry point that skipped the settings move** (`gui/window.py`). Its `__main__` guard let `python -m gui.window` open the window without passing through `cli.main`, so settings saved by v4.2.0 or earlier were not moved and the window started empty. The guard is removed; `run.py` is the only entry point, and a test checks that no other module can start the program.
- **A saved size limit could change by a few bytes when it passed through the window.** The Max File MB and Max Total MB fields converted with `int(megabytes * 1_000_000)`, which truncates (0.489 MB came out as 488999.99999999994 bytes, so 488999). 419 of 23,000 tested byte counts changed, for example 489 bytes, so a profile or last-used settings saved with `--max-file-bytes 489`, loaded in the window, and saved again drifted. The conversion now rounds, and a test round-trips every byte count from 1 to 5,000 plus large values.
- **Picking a built-in profile silently wiped settings that had no control.** The window kept extensions, exclusion lists, required completeness, and the Git history limit in a hidden copy of the last loaded settings (`base_settings`), which a preset overwrote and a restart lost unless a profile had been loaded. With a control for each, that hidden copy is gone (see Changed - window), and the last-used settings file restores them too.

### Removed
- `GuiState.base_settings` and the logic that rebuilt settings from it. `build_settings_from_state()` now builds `ScanSettings` from the window alone.
- `app.py` and `storage.py" from the project root (moved, not deleted: see Changed - layout).
- `build_context_markdown()` (replaced by the streaming `write_context_markdown()`), `create_snapshot_zip()` in `export/render.py` (now in `export/snapshot.py`), and the per-call helpers `exclusion_reason()`, `is_configured_source_file()`, `build_file_meta()`, `relative_string()`, `safe_size()`, and the unused `SKIP_OUTSIDE_ROOT` in `export/scan.py`, all replaced by `Exclusions` and the scandir walk.
- `create_performance_section()` in `gui/options_tab.py`, now in `gui/extras_tab.py`.

### Tests
- `tests/test_export.py`:
  - `.bcc` files are included and fenced as `bcc` by both profiles, and `.bccbin` is skipped.
  - The parallel ZIP is valid, keeps the generated files first, and round-trips multi-block, empty, and non-ASCII members.
  - Forced ZIP64 records (patched limits) read back with `zipfile`.
  - Git State built from real loose objects ignores a `Node_Modules` folder and still detects untracked and modified files.
  - `count_lines()` matches `splitlines()` on 20,000 random byte strings.
  - `safe_read()` matches the line-by-line reference, including `ſ`, the Kelvin sign, CRLF, and a key split across lines.
- `tests/test_gui.py`:
  - Performance and Recent Exports are built inside the Extras tab and nothing interactive remains on About.
  - The View tab lists the seven sections in order, hides and restores them, saves and reloads the choice, and **Show Everything** turns everything back on.
  - A scrollbar exists only while content is taller than the view: shown at 900 against 600, gone at 400 (with the view returned to the top and the scroll region never smaller than the view), gone again at exactly 600, never shown for a tab Tk has not sized yet, and the mouse wheel scrolls only while it is shown. The scrollbar logic itself is tested with sizes the test sets; whether hiding a section really changes those sizes is covered under Fixed.
  - The Extras tab goes `hidden` only when the last of its four sections is hidden, returns when one is shown, keeps its slot between Options and View, and is already hidden at the next launch when all four were hidden before.
  - Hidden Git State and CPU Cores still reach the build settings.
- `tests/test_storage.py`: `hidden_sections` parsing and saving. The per-user folder on Windows, macOS, and Linux (with and without `APPDATA` / `XDG_CONFIG_HOME`), and that the default is not beside `run.py`. Migration moves all four files byte-for-byte exactly once, never overwrites a newer file, is skipped for `PCH_STATE_DIR` and when both folders are the same, keeps the original when the copy fails, and, with four processes released together (each pausing inside the copy so they overlap unless the lock serializes them), moves each file exactly once with nothing lost.
- `tests/test_export.py` (bug fixes):
  - ZIP members keep a file's real time (2020-01-02 03:04:06), a pre-1980 file becomes 1980-01-01, and generated files carry the export year.
  - A time the OS cannot convert becomes 1980 instead of failing.
  - `.min.js` excludes `app.min.js` and `deep/lib.MIN.JS` and shows the reason `excluded_suffix:.min.js`; an uppercase configured `.TMP` and `.TOML` take effect; the folder tree hides what the index skips.
  - The five invalid settings are rejected by `validate_settings()` and by a build, both presets stay valid, and nothing is written.
  - A file that cannot be staged is `read_unavailable` and the standard export continues; the archive export raises a `ValueError` naming it; no staging folder is left.
- `tests/test_cli.py` (bug fixes): `--extensions ","`, `--exclude-dir a/b`, and `--exclude-file a\b` each exit 1 with a clear message and write nothing; no module in `application/`, `export/`, `gui/`, or `cli.py` has a `__main__` guard.
- `tests/test_cli.py`: a copy of the application with state saved beside `run.py` and a clean home. The first run lists the migrated profile, moves the files and reports it, a second run is silent, and a later export writes to the new folder only. When the new folder cannot be created, the run warns, still works, and leaves the originals.
- `tests/test_export.py`: `application/identity.py` loads no storage, engine, or GUI module.
- `tests/test_gui.py` (profiles and settings):
  - Every setting comes from a control: extensions, the three exclusion lists, required completeness, the Git limit, and CPU Cores all reach the built settings, and picking `standard` restores every default.
  - A profile saves and restores everything. All settings plus Open Export Folder After Build, the hidden View sections, and the project folder are saved, the next "person" changes all of it, and loading the profile makes the built settings equal what was saved. The stored JSON is checked too.
  - The project folder is optional (unticking stores none and loading leaves the folder alone) and a missing stored folder is skipped with a note.
  - A profile with no window half leaves the View choices and Open Export Folder After Build alone and says so.
  - The Advanced Filters boxes edit, validate (empty extensions, a path in a folder name, a non-numeric Git limit all show Invalid Settings and save nothing), keep their values while hidden, and are restored from last-used settings after a build.
  - Size fields round-trip every byte count from 1 to 5,000 and a profile with 489 and 251,001 bytes survives load and rebuild.
- `tests/test_storage.py`: the window half round-trips, is kept by a settings-only save, tolerates wrong types, is ignored by settings-only readers, and is absent (not an error) in v4.2.0 profiles.
- `tests/test_cli.py`: a profile saved by the window loads from the command line (its excluded folder and no-ZIP setting apply, its stored folder is ignored), and a command-line save keeps the window half.
- `tests/test_gui.py` (layout):
  - Hiding each of the six sections (generated files, Advanced Filters, Git State, Performance, Custom Profiles, Recent Exports) leaves a holder of at most 2 px, shrinks the tab by at least the section's height, and showing it again restores the tab's height exactly; the profile description gives its space back too.
  - Hiding Recent Exports makes the Extras content shorter, the scrollbar appears and disappears with it, hiding all four collapses the content to its intro note, and showing them restores it.
  - Mutations caught: the original behaviour, a placeholder left in place (one stray pixel), and a taller placeholder.
- `tests/fake_tk.py` has a `Text` widget that holds content, tracks the modified flag, and plays a person typing with `user_edit()`.
- `tests/fake_tk.py` records `pack`, `grid`, `pack_forget`, and `grid_remove` as `Widget.visible`, records every other method call (for example `Notebook.tab(frame, state="hidden")` and `Canvas.yview_moveto(0)`) in `Widget.calls`, reports sizes a test sets through `winfo_width`, `winfo_height`, and `winfo_reqheight`, and can run a stored binding with `Widget.fire`.

### Notes
- **Compatibility:**
  - `PROJECT_CONTEXT.md`, `PROJECT_MANIFEST.json`, `PROJECT_SUMMARY.txt`, and `PROJECT_CONTEXT_SETTINGS.json` are byte-identical to v4.1.0 except for the version.
  - The ZIP has the same member names, order, contents, CRCs, and permission bits, but different compressed bytes, so a hash of the ZIP file itself differs from v4.1.0's. Project-file modification times differ on purpose: v4.1.0 recorded when the staged copy was made, this version records the original file's time (see Fixed).
  - Pre-1980 file times are clamped to 1980 instead of raising, as `zipfile` did.
  - `app_settings.json` from v4.1.0 loads with everything shown. v4.1.0 ignores the new `hidden_sections` key.
- **Internal API:** scripts that called `build_context_markdown()` or `export.render.create_snapshot_zip()` must use `write_context_markdown(handle, ...)` and `export.snapshot.create_snapshot_zip(zip_path, generated, scan, root, workers)`.
- **Saved settings that were silently ineffective now fail with a message.** A profile or last-used file with an empty extension list, a dotless extension, or a path in a folder or file exclusion used to export without applying it; it now stops with a message naming the entry. Fix it in the Advanced Filters boxes (the window shows the same message) or by editing the entry.
- **Existing custom profiles keep working.** A v4.2.0 profile has no window half, so loading it changes only the export settings (see Added). To give it one, load it, set the window as wanted, and save it under the same name. Profiles saved by this version load in v4.2.0 and the command line, which ignore the window half.
- **Existing remembered settings will not pick up `.bcc` on their own.** The window restores your last-used settings, and those (like custom profiles and the settings file of any earlier export) store the full extension list from before. After upgrading, pick **standard** and then **archive** (or the reverse) in the Build tab's Profile dropdown to reset to the new list, then build. Custom profiles need to be re-saved. The command line uses the preset unless you pass `--use-last-settings` or `--load-profile`, so `python run.py "/path/to/project"` includes `.bcc` immediately.
- **Upgrading:** replace the application folder as usual. `gui/view_tab.py`, `export/snapshot.py`, and the `application/` folder are new, and `app.py` and `storage.py` in the root are gone. If you copy this release over an existing folder instead, delete the old `app.py` and `storage.py`: nothing imports them any more, but they would still show up in exports of the tool's own folder. **Your settings, profiles, and history move to the per-user folder on the first run**, and the four `.json` state files disappear from beside `run.py`; check the stderr line `Moved saved settings (...)`. If any other tool or script of yours reads those files from beside `run.py`, point it at the new folder.
- The View tab, the moved sections, the Performance meter, and the scrollbar and collapse behavior need a manual look on Windows. The build environment had no real Tk, so these were exercised only through the stand-in. The stand-in now measures layout with a simple model that copies Tk's rule for emptied frames (see Fixed), which is how it caught the bug below, but it checks space, not appearance.
- No new external dependencies were introduced.

---

## [4.1.0] - 2026-11-10

Capture threads now match the computer. By default an export uses one thread per logical CPU core the operating system reports (up to 32), and the Options tab has a new **Performance** section where the count can be set from Auto down to 1. The selector lists only counts the current machine can run: a 4-core laptop offers Auto and 1–4, while a 32-core workstation offers Auto and 1–32. The fixed default of 4 threads from v4.0.x is gone. Which files are included never depends on the thread count, only how quickly they are read.

All 60 tests pass on Python 3.12 (Linux). Five deliberate breakages were applied to the finished tree and reverted, and each was caught by its test: removing the worker-count cap, importing `urllib.request` into the engine, importing the pipeline into `storage` at runtime, importing a network module into `cli.py`, and removing history recording from the window's build path. A real command-line export of this project completed with source completeness PASS. Before the final cleanup, a Windows export of the same layout auto-detected 12 cores and passed completeness on every file. The GUI was checked through the tkinter stand-in, not a real display.

### Added
- **CPU core detection** (`export/settings.py`). `detect_cpu_cores()` returns the logical cores available to this process. It uses `os.process_cpu_count()` on Python 3.13+, which respects CPU affinity, then `os.sched_getaffinity()` on Linux, then the machine-wide `os.cpu_count()`. It always returns at least 1, including on platforms that report no count. `worker_limit()` caps that at `MAX_WORKERS` (32), and `resolve_workers()` turns a setting into the thread count to run: `auto` becomes the limit, and an explicit count is clamped to 1 through the limit. The scanner, which runs the threads, and the GUI, which lists the choices, both call these, so the selector, the build, and the export report always agree.
- **Performance section on the Options tab** (`gui/options_tab.py`). It has a read-only **CPU Cores** selector (Auto first, then `1 core`, `2 cores`, … up to this machine's limit) and a row of core cells that fill in to show how many cores the next build will use. A bold readout shows *Using all 8 cores* or *Using 3 of 8 cores*, and a short note gives the detected count and what the setting does. On a machine reporting more than 32 cores, the note says only 32 are used. The meter and readout redraw whenever the selection changes, including when a built-in or custom profile is applied.
- **Selector state** (`gui/state.py`). `GuiState` gains `workers_var` (the visible selector text) and `cpu_cores` (detected once when the window opens). `worker_choices()`, `workers_to_label()`, `label_to_workers()`, and `core_label()` convert between selector text and `ScanSettings.workers`. Applying settings or a profile updates the selector, and building settings reads it.
- **`--workers auto`** (`cli.py`). `--workers` now accepts `auto` in any case, or a whole number. New `parse_workers_arg()` turns any other value (for example `--workers fast`) into the same one-line `Build failed: …` message and exit status 1 that other bad input already uses.
- **Reported thread count.** `ScanResult.workers_used` (`export/scan.py`) and `BuildResult.capture_workers` (`export/pipeline.py`) carry the count the scanner actually ran with. `export/render.py` writes it to the manifest as `summary.capture_workers`, and to `PROJECT_CONTEXT.md` and `PROJECT_SUMMARY.txt` through a new `describe_workers()`, as `8 (auto)`, `4 (requested 4)`, or `4 (requested 16, limited to available CPU cores)`. `PROJECT_SUMMARY.txt` had no thread line before. The command line ends its output with `Capture Workers: N`.

### Changed
- **The default is `auto` instead of 4** (`export/settings.py`). `ScanSettings.workers` is `int | str`, defaulting to `AUTO_WORKERS`, and both presets set it.
- **Validation accepts `auto`** (`export/settings.py`). `validate_settings()` accepts `"auto"` or a whole number from 1 to 32. It still rejects `0`, `33`, booleans, floats, and number-like strings, which keeps type problems out of the scanner.
- **Explicit counts are limited to the detected cores** (`export/scan.py`). The scanner previously ran exactly the requested count, so `--workers 16` started 16 threads on a 4-core machine. It now calls `resolve_workers()`, so a profile saved on a large machine runs at the smaller machine's core count. The requested value stays in the settings file unchanged, and the count actually used is reported separately.
- **Settings loading** (`export/settings.py`). `workers` is parsed by `_parse_workers()`, which accepts `auto` (any case, surrounding spaces ignored), integers, integral floats, and integer strings, and discards anything else, which then falls back to `auto`. Settings saved before v4.0.0, which have no `workers` key, now load as `auto` instead of 4.
- **`workers` is no longer a hidden GUI setting.** Selecting a built-in profile resets CPU Cores to Auto, just as it resets every other preset value.
- **Tests** (`tests/test_export.py`, `tests/test_cli.py`, `tests/test_gui.py`). New coverage: core detection never reports 0; `auto`, explicit, clamped, and capped resolution; auto with a simulated 6-core count end to end (manifest, context, summary); 16 requested on a simulated 4-core machine running 4 and labelled as limited; settings validation and loading for `auto`; `--workers AUTO` succeeding and `--workers fast` exiting 1; and the GUI selector on simulated 1-, 4-, and 64-core machines (exact choice lists, readout text, reset to Auto on a built-in profile, custom-profile round trip, the selection reaching the exported manifest, and a 48-core profile shown as 32 on a 64-core machine). The parallel-parity test simulates 8 cores so it still runs 8 threads on a single-core test host.
- `APP_VERSION` is now `4.1.0`.

### Notes
- **Saved settings and profiles.** `last_export_settings.json` and custom profiles written by v4.0.x contain `"workers": 4`, the old default. That number is kept as an explicit choice, because it cannot be told apart from a deliberate `--workers 4`. After upgrading, the selector shows **4 cores** until **Auto** or a built-in profile is selected once. Files written by v4.1.0 store `"workers": "auto"` or a number. v4.0.x reads a number normally, but it discards `"auto"` (not an integer) and falls back to 4.
- **Manifest consumers.** `PROJECT_MANIFEST.json` gains `summary.capture_workers`, and `settings.workers` can now be the string `"auto"`. Nothing else in its shape changed.
- **Core counts are logical processors** as reported by the operating system, so hyper-threads count individually. On Windows and macOS before Python 3.13, the count is machine-wide and ignores CPU affinity.
- **The Performance section's layout, colors, and meter need a manual look on Windows**; the GUI tests check behavior, not appearance.
- No new external dependencies were introduced.

---

## [4.0.1] - 2026-10-15

Every GitHub tie is gone. Everything the application shows or exports now credits Jason Brisart and Brisart Research Archive, and the built-in updater, which could only check the BrisartDevTools GitHub releases that are no longer published, has been removed. The program now makes no network connections at all, which is what offline and air-gapped research machines need. Export contents are unchanged apart from the attribution fields.

### Changed
- **Attribution.** The window subheader reads `v4.0.1 • Jason Brisart • Brisart Research Archive`, and the About tab shows `Author: Jason Brisart` followed by `Brisart Research Archive` (`gui/window.py`, `gui/about_tab.py`). `PROJECT_CONTEXT.md` writes `Affiliation: **Brisart Research Archive**` and `PROJECT_SUMMARY.txt` writes `Affiliation: Brisart Research Archive`, where both previously wrote the GitHub repository location (`export/render.py`).
- **Manifest attribution field.** `PROJECT_MANIFEST.json` writes `"affiliation": "Brisart Research Archive"` instead of `repository_name` and `repository_url`. `author` is unchanged.
- **`app.py`** replaces `REPOSITORY_NAME` and `REPOSITORY_URL` with `AFFILIATION`.
- **One preference remains** (`storage.py`, `gui/state.py`). `AppPreferences` holds only `open_after_build`. `check_updates_startup` and `auto_install_updates`, along with their `GuiState` variables and autosave traces, are removed. Older `app_settings.json` files load normally; those two keys are ignored and dropped on the next save.
- **The About tab** (`gui/about_tab.py`) shows attribution and Recent Exports only. `create_about_tab()` no longer takes the window or returns a startup callback, and `gui/window.py` no longer schedules a startup update check.
- **Tests.** `tests/test_cli.py` checks that importing `run.py` (and with it `cli.py`) loads no tkinter and no network module (`urllib.request`, `http.client`, `webbrowser`), and that the removed update flags are rejected. `tests/test_gui.py` checks that the About tab has no update controls. `tests/test_storage.py` checks that a preferences file containing the old update keys still loads.
- `APP_VERSION` is now `4.0.1`.

### Removed
- **`updater.py`** and everything that used it: release checking against the BrisartDevTools GitHub releases list, source ZIP download, backup, and overwrite, `.exe` staging and the Windows batch-script swap, and opening the releases page.
- **Command-line flags `--check-updates`, `--install-updates`, and `--open-releases`** (`cli.py`), and `run_update_check()`.
- **The About tab's Updates section**: the run-mode note, "Automatically check for and download updates on startup", "Automatically install downloaded updates", and the **Open Releases Page** button.

### Notes
- **Updating now means replacing the application folder.** Settings, profiles, and history can stay beside `run.py`, or live in `PCH_STATE_DIR`.
- **`updates` stays in the default excluded folders** (`export/settings.py`). Earlier installs kept downloads and full application backups there, and exporting this tool's own folder must not pick them up. Delete an old `updates/` folder if you no longer need those backups.
- **Scripts** that pass the removed flags now get argparse's usage error (exit status 2) instead of an update check.
- **Manifest consumers:** anything that reads `repository_name` or `repository_url` from `PROJECT_MANIFEST.json` should read `affiliation` instead. No other output or state format changed.

---

## [4.0.0] - 2026-10-15

A rebuild of the export engine and the codebase around it. Exports now run in the background, read each file exactly once on a thread pool, are assembled in a hidden staging folder, and are published only when complete. The code is organized around what the program does: `export/` is the engine, `storage.py` is everything remembered between runs, `cli.py` is the command line, `gui/` is the window, `run.py` beside them is the entry point, and `app.py` holds the app's identity and the name of every file it writes. Dependencies point one way: the engine never imports storage, the GUI, or a network module, and storage loads only the engine's settings module, never scanning, rendering, or the pipeline. A set of persistence and output-safety problems found while reworking those paths is fixed as well.

The four tabs, their controls and dialogs, both presets, and the names of every output and state file are unchanged from v3.1.4. Major version because existing setups can behave differently: symlinked files are no longer followed, output folder names that are absolute or contain `..` are rejected, excluded folders produce one skip record instead of one per file, `create_context(root)` without settings uses the archive preset, and every internal import path changed.

### Added
- **Background builds in the GUI.** `gui/jobs.py` runs each export on a worker thread. The window stays responsive, the status bar shows the current phase and file count, and **Build Project Context** is disabled until the build finishes. The worker never touches tkinter; it reports through a queue that the Build tab polls every 80 ms.
- **Safe close during a build.** Closing the window while a build runs asks for confirmation, cancels the build, and closes once the staging folder has been cleaned up (`gui/window.py`).
- **Parallel single-read capture** (`export/scan.py`). Every included file is read exactly once on a thread pool (`workers`, default 4, 1–32) in bounded batches. Its SHA256, line count, embedded Markdown text, and ZIP member all come from those same bytes. In v3.1.4 a file was read up to four separate times, so a file edited mid-export could have a hash that matched neither the Markdown nor the ZIP.
- **Staged publication** (`export/pipeline.py`). Everything is written into a hidden `.pch-build-*` folder inside the output folder and renamed into place only when finished. A completeness stop, cancellation, or error leaves no partial export behind.
- **Cancellation and progress** (`export/events.py`: `Progress`, `BuildCancelled`, `checkpoint`). `create_context()` accepts an optional cancellation `Event` and progress callback.
- **`workers` setting.** `ScanSettings.workers`, saved in profiles and last-used settings. Files saved by v3.x load with the default of 4. Not shown in the GUI.
- **Command-line `--workers N` and `--progress`.** `--progress` prints phases to stderr so stdout output is unchanged.
- **`PCH_STATE_DIR` environment variable** to keep the four state files in another folder.
- **New skip reasons.** `source_changed` and `directory_unavailable` (both completeness failures); `symlink_not_followed`, `not_a_regular_file`, `export_output_directory`, and `internal_tool_file` (intentional exclusions).
- **`storage.record_export()`**, called by `cli.py` and the Build tab after a successful export. It records history and never fails a finished export. The engine itself no longer writes history, so `create_context()` has no knowledge of app state.
- **Tests grouped by subject.** `tests/test_export.py` (the engine end to end, settings rules, the engine's dependency boundary), `tests/test_storage.py` (concurrent saves, corruption protection, locks, history, and that storage loads only the engine's settings module), `tests/test_cli.py` (real `run.py` processes running `cli.py`), and `tests/test_gui.py` (the real GUI modules against the recording tkinter stand-in `tests/fake_tk.py`, plus the job runner). `tests/support.py` holds the setup they share.

### Changed
- **Code layout.** v3.1.4's generic buckets are replaced by modules named for their job:
  - `export/settings.py` is the single owner of export settings: `ScanSettings` and its JSON loading, both presets (one table holding only the values that differ), default exclusions, `validate_settings()`, and `normalize_extension()`. These were spread across `core/models.py`, `core/constants.py`, `core/builder.py`, and `core/utils.py`.
  - `export/scan.py` (was `core/scanner.py`) also owns `FileRecord`, `SkipRecord`, and `ScanResult`.
  - `export/render.py` (was `core/exporters.py`) also owns `safe_read()`, `language_hint()`, and the redaction pattern, since rendering is their only user.
  - `export/pipeline.py` (was `core/builder.py`) also owns `BuildResult`, the timestamp helpers, and `validate_root()`.
  - `export/events.py` is new, and `export/git_state.py` was `core/git_state.py`.
  - `app.py` holds what was left of `core/constants.py` once each constant moved to its owner: the app's identity and every output and state file name, kept together because the pipeline, storage, and the default exclusions all need the same list.
  - `cli.py` sits next to `run.py` and is the command line; it was `cli/cli.py`, a one-file package. `run.py` is now only the entry point (and holds the module map). `storage.py` was `services/storage.py`.
  - In the GUI, `gui/state.py` (was `gui/builders.py`) holds window state and settings conversion; running a build lives in `gui/build_tab.py`, the only place that starts one; `gui/window.py` was `gui/main_gui.py`; the Custom Profiles section is part of `gui/extras_tab.py`, its only user; and `gui/widgets.py` holds the scrollable area, the shared muted text color, folder opening, and the Build Complete message (formerly `gui/scroll_frame.py` and `gui/dialogs.py`).
- **Source headers.** Every file opens with the six-section header (Purpose; Communication / relationships; Settings / parameters; Edge cases; Known limitations; Examples) describing what it owns, who uses it, and its real limits, checked against the actual imports. Version-history notes inside functions became short notes on why the code works the way it does; the history lives in this changelog. The module map is in `run.py`'s header, which replaces `docs/ARCHITECTURE.md`.
- **Excluded folders are pruned instead of walked.** v3.1.4's `root.rglob("*")` visited every file under `node_modules`, `.venv`, `PROJECT_CONTEXT_EXPORTS`, and so on, then rejected each one. The new walk records the folder once and never enters it. On this project's own 2026-10-15 snapshot, 59 per-file skip records for `__pycache__` and `PROJECT_CONTEXT_EXPORTS` became 5 folder-level records.
- **The GUI keeps settings it does not display.** v3.1.4 rebuilt settings from the built-in preset on every build and profile save, silently dropping custom extension and exclusion sets, the Git history limit, and anything else loaded from a command-line profile. The window now starts from the last fully loaded settings while their profile matches the dropdown. Picking a different built-in profile still resets everything.
- **Recent Exports refreshes after each successful build.**
- **Export folder names are unique.** A second export in the same second gets `_2`, `_3`, … instead of writing into the first one's folder.
- **The command line never imports tkinter.** The GUI is imported only when no project folder is given.
- **Command-line errors.** Any `OSError` during a build prints `Build failed: …` and exits 1 instead of a traceback. Ctrl+C exits 130 with no partial export. A failed `--save-profile` is reported without failing the finished export.
- **`create_context(root)` without settings uses the archive preset.** v3.1.4 used raw `ScanSettings()`, whose empty extension list produced an empty export.
- **State temp files use a `.pch-` prefix,** which the scanner always skips.
- `APP_VERSION` is now `4.0.0`.

### Fixed
- **Output folder names could point outside the project.** `output_dir_name` was joined onto the root without checks, so an absolute path or `..\elsewhere` (from the Options tab, `--output-dir`, or a hand-edited profile) wrote exports anywhere on disk. Names must now be relative paths that resolve inside the project.
- **Custom output folders were swept into later exports.** Only the default `PROJECT_CONTEXT_EXPORTS` name was excluded, so with a custom name every later archive export re-included all earlier exports. The configured output folder is now always excluded from the scan, the folder tree, and Git State, whatever it is called.
- **Embedded Markdown fences broke `PROJECT_CONTEXT.md`.** Contents used a fixed ```` ``` ```` fence, so any embedded file containing ```` ``` ```` closed the block early and corrupted rendering for the rest of the document. Fences are now longer than the longest backtick run in the file, and file headings in that section are escaped like table cells.
- **Concurrent profile and history saves lost updates.** Two saves at once (two windows, GUI plus command line, or the worker plus a profile save) could each read the old file, and the second write discarded the first one's change. Those read-modify-write operations now run under `state_lock()`: an in-process lock plus an `O_EXCL` lock file, a 5 s wait, and a lock older than 30 s treated as abandoned.
- **Temp file names could collide.** `_atomic_write()` used `.<name>.tmp<PID>`, identical for two threads in one process. It now uses `tempfile.mkstemp`.
- **A corrupted `custom_profiles.json` was overwritten.** It loaded as empty, so the next save replaced the file with only the new profile, losing every other profile. Saves and deletes now refuse to touch an unreadable file and report the problem.
- **`app_settings.json` parsing.** A JSON list or `null` raised instead of falling back to defaults, and a string such as `"false"` counted as on. Only real JSON booleans are accepted now.
- **`build_history.json` with the wrong shape** (an object, or non-object items) could raise; it now loads as empty or skips the bad items.
- **`"--5"` in a saved integer field crashed settings loading** with `ValueError` from `int()`. Malformed values are now discarded like other invalid fields.
- **Clearing history, saving a profile, or deleting a profile could raise an unhandled error in the GUI** on a filesystem or lock failure. Each now shows an error dialog.

### Removed
- **Unused code:** `run_project_build()`, `count_lines()`, `sha256_file()`, `clear_last_settings()`, `profile_exists()`, and the `show_error`/`show_warning`/`show_info`/`ask_yes_no` wrappers that only forwarded to `tkinter.messagebox`.
- **`docs/ARCHITECTURE.md`,** which repeated what the source headers say.
- **The `sys.path` edit in `run.py`.** Python already puts the script's folder on the import path, so `python path/to/run.py` works from any working folder without it.

### Notes
- **Output and state formats are compatible.** Output and state file names are unchanged. The manifest keeps the v3.1.4 shape, gains a `workers` setting and two more `failure_reasons` entries, and lists one folder-level record for each excluded folder.
- **Internal import paths changed.** Scripts that imported modules directly must use the new paths (for example `from export.pipeline import create_context` instead of `from core.builder import create_context`), and call `storage.record_export(result, settings)` after `create_context()` if they relied on it writing history.
- **Upgrading a v3.x source install leaves the old folders behind.** The built-in updater overwrote files but never deleted them, so `core/`, `services/`, `cli/`, `docs/ARCHITECTURE.md`, and the old `gui/` and `tests/` files remained. Nothing imports them, but they are exported if you export the tool's own folder, so delete them, or start from a fresh copy.
- **Symlinks are no longer followed.** v3.1.4 included symlinked files; they are now skipped as an intentional exclusion. Copy the real files into the project if they need to be exported.
- **Flat output** still overwrites the generated files in the output folder. With the ZIP off, an older `PROJECT_SNAPSHOT.zip` there is left untouched.
- **There is no Cancel button,** to keep the layout; closing the window cancels a running build.
- **Not an atomic snapshot.** Each file is read once, but different files are read at slightly different moments. A hard kill or power loss can leave a `.pch-build-*` folder; later scans skip it and it can be deleted.
- **Not changed:** Git State detection logic, redaction behavior, and both presets.
- No new external dependencies were introduced.

---

## [3.1.4] - 2026-09-03

A single, targeted edge-case fix in Git State detection, found while
auditing the codebase for the same class of bug already caught and
fixed elsewhere in v3.1.2. No CLI flag, GUI control, file format, or
public function signature changed.

### Fixed

- **Directory and file exclusion matching inside Git State's dirty-tree comparison was case-sensitive, independently of the identical bug already fixed in `core/scanner.py` back in v3.1.2.** `core/git_state.py`'s `compute_working_tree_status()` compared directory names (`part in exclude_dirs`) and file names (`relative_parts[-1] in exclude_files`) with exact, case-sensitive matching. This function is a separate, independent implementation from `core/scanner.py`'s `exclusion_reason()` — it has to be, since it's comparing the working tree against git's tracked blob shas rather than deciding what belongs in an export — so the v3.1.2 fix to `exclusion_reason()` never touched this one. On a case-preserving-but-case-insensitive filesystem (the Windows default, and optionally macOS), a folder actually named `Build`, `Node_Modules`, or `Venv` was not recognized as excluded here, even though `core/scanner.py` already correctly excludes such a folder from the export itself. Every file inside a mismatched-case folder like this — frequently hundreds or thousands of build artifacts or dependency files — was walked anyway, and since such files are normally gitignored (absent from `tracked_blobs`), each one was reported as **"untracked"** in the Git State section, while the same folder's contents were correctly absent from the File Index and Included File Contents sections earlier in the same document.

### Changed

- `compute_working_tree_status()` now compares directory-name and file-name exclusions case-insensitively, using the same `.lower()` normalization already applied to suffix/extension matching in `core/scanner.py`.

### Notes

- Backward compatible: no change to any JSON file's schema, any CLI flag's name or meaning, or any function's public signature.
- Verified with a real `Node_Modules/` folder (populated with several files) alongside a genuinely modified tracked file in the same repository: before the fix, every file under `Node_Modules/` appeared in the "Untracked" list; after the fix, they're correctly excluded from the walk entirely, while the real modified tracked file still correctly appears in "Modified or deleted since HEAD."
- No new external dependencies were introduced.

---

## [3.1.3] - 2026-08-26

### Fixed
- Removed unused imports left behind in several Project Context Helper modules.
- Eliminated dead code references that were no longer used by the application.

### Code Cleanup
The following unused imports were removed:

- `ProjectContextHelper/core/exporters.py`
  - Removed: `SkipRecord`

- `ProjectContextHelper/gui/build_tab.py`
  - Removed: `from pathlib import Path`

- `ProjectContextHelper/gui/dialogs.py`
  - Removed: `import tkinter as tk`

### Maintenance
- Reduced lint warnings caused by unused imports.
- Improved overall code cleanliness and maintainability.
- No functional changes were made to export generation, GUI behavior, scanning workflows, archive creation, or project analysis features.

### Notes
- This is a hotfix maintenance release focused exclusively on dead code removal and housekeeping.
- No user-facing behavior changes are expected.
- Existing exports, manifests, snapshots, and GUI workflows remain unchanged.
``

---

## [3.1.2] - 2026-08-22

A second dedicated edge-case bug-fixing pass — seven more issues
found and fixed in one cycle, each verified with a concrete
reproduction before and after the fix. No CLI flag, GUI control,
file format, or public function signature changed; every fix is
either purely internal or adds a new, previously-missing validation
error message.

### Fixed
- **Git branch names containing a slash were silently truncated, breaking HEAD-commit resolution entirely.** `core/git_state.py`'s `read_head_ref()` previously extracted the branch name by taking only the last path segment of the ref (`ref_path.rsplit("/", 1)[-1]`) — wrong for any branch following the extremely common `type/name` convention (`feature/login-page`, `bugfix/null-check`, `release/1.0`, `users/name/experiment`). For a HEAD pointing at `refs/heads/feature/test`, this previously returned `"test"` instead of `"feature/test"` — not just a cosmetically wrong branch name shown to the user, but a value that `resolve_branch_sha()` then used to look up a ref file that doesn't exist (`refs/heads/test` instead of the real `refs/heads/feature/test`), causing Git State detection to silently fail to resolve a HEAD commit, dirty status, or commit history at all for any such branch, with no error or warning anywhere. The branch name is now derived by stripping the known `refs/heads/` prefix instead of guessing at path segments, so the full branch name — slashes and all — is preserved correctly. Verified end-to-end against a real repository checked out on `feature/login-page`: branch name, HEAD commit, dirty status, and recent commit history all now resolve correctly, where every one of them previously silently failed; a plain single-segment branch name (`master`/`main`) was re-confirmed to still work exactly as before.
- **Markdown backtick-escaping was missing, and the existing pipe/newline escaping was never applied to Git State's file paths or commit messages at all.** `core/exporters.py`'s `escape_table_cell()` already escaped `|` and collapsed embedded newlines, but every call site wraps its result in a single pair of backticks to render it as inline code — so a value containing a literal backtick (a valid filename character on Linux/macOS, e.g. `weird`file.py`, and an extremely ordinary thing to find in a real git commit message, e.g. `` Fix `foo()` bug ``) prematurely closed the intended code span, corrupting the rendered line and undoing the protection already in place against pipe characters. Separately, the modified/untracked file paths and recent commit summaries rendered in the Git State markdown section were never passed through `escape_table_cell()` at all — not even for pipes or newlines — despite being wrapped in backticks the same way every table cell is. Backticks are now replaced with a single quote (consistent with this function's existing philosophy of prioritizing rendered output correctness over exact character fidelity for values that were always adversarial edge cases), and `escape_table_cell()` is now applied to Git State's modified/untracked file paths and commit lines as well. Verified with a real file named with an embedded backtick (File Index table renders correctly, no corrupted columns) and a simulated commit message containing backticks (`` Fix `foo()` bug `` renders as `Fix 'foo()' bug`, correctly neutralized instead of breaking the bullet list).
- **A corrupted or maliciously crafted `packed-refs` file could cause a filesystem path to be built from unvalidated, attacker-influenced text.** `core/git_state.py`'s `read_loose_object()` builds a path directly from whatever sha-like string it's given (`git_dir / "objects" / sha[:2] / sha[2:]`), with no check that the string is actually a plausible hex object id. Since `packed-refs` is a plain, hand-editable text file, a corrupted or crafted entry could supply something like `../../../../etc/passwd` as the "sha," which `Path`'s join semantics would happily follow outside the repository's `objects/` directory. New `is_valid_sha()` validates that any value is a plausible-length, pure-hex string before it's ever used to construct a path, applied both in `read_loose_object()` directly and in `resolve_branch_sha()` before a value read from a loose ref or `packed-refs` is trusted. Verified with a simulated `packed-refs` entry containing a `../../../../etc/passwd`-style payload in place of a real sha: confirmed it's now rejected outright rather than used to build a path, while real repositories with legitimate 40-character hex shas continue to resolve exactly as before.
- **Directory and file exclusion matching was case-sensitive, inconsistent with suffix and extension matching in the very same function, which already normalized case.** `core/scanner.py`'s `exclusion_reason()` compared directory names (`part in settings.exclude_dirs`) and file names (`path.name in settings.exclude_files`) with exact, case-sensitive matching, while two lines later it already lowercases the suffix before comparing it against `exclude_suffixes` — and `is_configured_source_file()` elsewhere in the same file already matches include-extensions case-insensitively by construction. On a case-preserving-but-case-insensitive filesystem (the Windows default, and optionally macOS), a folder actually named `Build`, `Node_Modules`, or `Venv` would silently not be excluded by the default lowercase `"build"` / `"node_modules"` / `"venv"` entries, even though the OS itself treats those names as identical to their default-cased counterparts. Directory-name and file-name exclusion now compare case-insensitively too. Verified with real folders named `Build/` and `Node_Modules/` in a test project: both are now correctly excluded, where the prior case-sensitive comparison demonstrably would have let them through.
- **A crash or power loss partway through an atomic settings write left its own temporary file behind permanently.** `services/storage.py`'s `_atomic_write()` (introduced in v3.1.1 specifically to prevent partially-written state files) writes to a sibling temp file before swapping it into place — but if anything failed between creating that temp file and the swap completing (disk full, a permissions error, an interrupted `fsync`), the temp file itself was left sitting in the application folder forever, with no cleanup attempted. This is more than clutter: this folder is the same folder this tool is commonly pointed at to export itself, and a dynamically-named leftover like `.custom_profiles.json.tmp12345` doesn't match any exact entry in the static `DEFAULT_EXCLUDE_FILES` list, so it could silently appear in a later export's skip list, or worse, get swept in as an included file. The write is now wrapped so any failure removes its own temp file before the original exception is re-raised. Verified by simulating an `os.replace()` failure directly: confirmed the exception still propagates as expected, and confirmed zero temp files are left behind afterward, where they previously would have been.
- **A corrupted or truncated update download was silently treated as a successful no-op instead of a failure.** `services/updater.py`'s `download_update()` caught `zipfile.BadZipFile` during extraction and simply ignored it (`except zipfile.BadZipFile: pass`), then returned the destination folder as if extraction had succeeded. Downstream, `apply_staged_update()` would find nothing in that folder but the raw, invalid `download.zip` itself — which is explicitly skipped by name during the apply step — meaning the entire update flow would complete "successfully" having applied exactly zero files, with both the CLI and GUI reporting a normal-looking "Files updated: 0" instead of any indication that the download itself had failed. `download_update()` now raises a clear, descriptive error when the downloaded data isn't a valid zip archive. Verified with simulated corrupted download bytes: confirmed a clear `ValueError` is now raised instead of silently returning a directory containing nothing usable.
- **The CLI's update-check flow had no exception handling at all around downloading and applying an update, unlike the equivalent GUI flow and unlike this file's own main build flow.** `cli/cli.py`'s `run_update_check()` called `download_update()`/`apply_staged_update()`/`stage_exe_update()`/`apply_exe_update()` directly with no surrounding try/except, so any failure from those functions (including the newly-raised `BadZipFile` error above, or a checksum mismatch, or a filesystem error while backing up files) would crash the command with a raw Python traceback — inconsistent with every other error path in this file, all of which print a clean one-line message. The download/apply portion of the update-check flow is now wrapped identically to the main build flow, printing `Update failed: ...` and exiting with status 1 instead of crashing. Verified with a simulated `download_update()` failure: confirmed the CLI now prints a clean error message and exits 1, instead of an unhandled traceback.

### Notes
- All seven fixes are backward compatible: no change to any JSON file's schema, any CLI flag's name or meaning, or any function's public signature.
- The branch-name fix (first item above) is the highest-impact fix in this round: it silently broke Git State detection for any branch following an extremely common, everyday naming convention, with zero indication anything was wrong — a build would simply show no branch, no HEAD commit, and no dirty status, which could easily be mistaken for "this isn't a git repository" rather than "the branch name was parsed incorrectly."
- Every fix above was verified with an actual reproduction of the bug both before and after the change, not merely inferred from reading the code, including a real git repository checked out on a slash-containing branch, a real file with an embedded backtick, a simulated malicious `packed-refs` entry, real differently-cased folders, a simulated failed atomic write, and simulated corrupted update-download bytes.
- No new external dependencies were introduced.

---

## [3.1.1] - 2026-08-22

A dedicated edge-case bug-fixing pass across the whole codebase — ten
issues found and fixed in one cycle, each verified with a concrete
reproduction before and after the fix (not just read-through). No
CLI flag, GUI control, file format, or public function signature
changed; every fix is either purely internal or adds a new,
previously-missing validation error message.

### Fixed
- **Markdown tables broke on filenames containing a pipe character.** `core/exporters.py`'s File Index, Skipped File Details, and Source Completeness Failures tables placed raw file paths and skip-reason strings directly between `|` delimiters with no escaping. A filename containing a literal `|` — perfectly valid on Linux/macOS (e.g. `notes|draft.txt`) — silently corrupted the rendered table (columns shifted or a row split in two), with no error anywhere. New `escape_table_cell()` escapes `|` to `\|` and collapses embedded newlines/carriage-returns to a single space before any value is placed in a table cell. Verified with a real file named `weird|file.py`: confirmed the File Index row now renders as `` | `weird\|file.py` | 12 | `` — three real column delimiters, the embedded pipe correctly neutralized.
- **The folder-tree renderer could produce corrupted output — or, on some filesystems, crash — on a cyclical symlink.** `core/scanner.py`'s `build_tree()` walks directories manually via `iterdir()` with no protection against a symlinked directory that loops back to one of its own ancestors (e.g. a stray `ln -s .. loop`). `collect_included_files()` is unaffected (`Path.rglob()` doesn't descend into symlinked directories), but the tree renderer had no equivalent guard. Verified directly against a real cyclical symlink: the unfixed code produced a nonsensically duplicated tree (the same subdirectory nested inside itself dozens of times, 124 lines for a 2-file project) that only stopped because the accumulating path eventually exceeded the OS path-length limit and `iterdir()` raised an `OSError` — already caught elsewhere in the function, so the corrupted output was returned with no warning at all. On a filesystem/OS combination with a more generous path-length allowance, the same cycle would instead exhaust Python's call-stack limit and crash with a `RecursionError`. Each directory's resolved real path is now tracked during the walk; revisiting one already on the current path is reported directly in the tree as `(symlink loop, not expanded)` instead of being descended into again.
- **The CLI crashed with a raw Python traceback instead of a clean error message on several expected failure conditions.** `run_cli()` in `cli/cli.py` had no error handling around building settings or running the export at all. A nonexistent project folder (`validate_root()` raises `FileNotFoundError`/`NotADirectoryError`), an archive-mode source-completeness failure (`collect_included_files()` raises `ValueError`), or an invalid size-limit flag (see below) would previously exit with a full traceback — inconsistent with every other error path in the file, which prints a one-line message. These three exception types are now caught, printed cleanly, and the process exits with status 1 — the behavior a shell script or CI pipeline invoking this tool would expect from a real, reportable failure. Verified against a nonexistent folder and a real archive-mode "file too large" failure: both now print a clean `Build failed: ...` line and exit 1, no traceback.
- **`--max-file-bytes` / `--max-total-bytes` (CLI) and the Max File MB / Max Total MB fields (GUI) silently accepted zero or negative values.** A non-positive size limit makes every real file look "too large" during scanning, silently producing an empty export in `standard` profile or a wall of source-completeness failures in `archive` profile — with nothing anywhere indicating that an unusable size limit was the actual root cause. Both interfaces now reject non-positive values immediately with a clear message (`--max-file-bytes must be a positive integer (got -100).` / `Max File MB must be greater than zero.`). Verified with `--max-file-bytes -100` and `--max-total-bytes 0` on the CLI, and directly against `gui/builders.py`'s `parse_mb_to_bytes()`.
- **The GUI's Max File MB / Max Total MB fields could crash with an uncaught `OverflowError` on an absurdly large input.** `parse_mb_to_bytes()` only caught `ValueError` around `int(float(value) * 1_000_000)`. Typing something like `1e400` makes `float(value)` return `inf` (a valid float, no exception), and `int(inf)` then raises `OverflowError` — a different exception class the original code never caught, crashing the GUI instead of showing "must be numeric." Also affected: `nan` was previously accepted as a "valid" float before failing later in an uncontrolled way. Both `inf`/`-inf` and `nan` are now explicitly rejected up front with a clear message, and the final `int()` conversion catches both `ValueError` and `OverflowError`. Verified with `"1e400"` and `"nan"` as input: both now raise a clean `ValueError` with a friendly message instead of an uncaught `OverflowError`; a normal valid value (`"2.5"` → `2500000`) still works exactly as before.
- **A crash or power loss mid-write to any persisted state file could silently and permanently destroy it.** Every write in `services/storage.py` (`app_settings.json`, `last_export_settings.json`, `custom_profiles.json`, `build_history.json`) previously used a plain `path.write_text(...)`, which is not atomic. If the process was killed at exactly the wrong moment, the file was left truncated — and since every loader in this module already treats "file exists but isn't valid JSON" identically to "no file was ever saved," a truncated `custom_profiles.json` would silently and permanently look like every saved Custom Profile had simply never existed, with no error or warning anywhere. New `_atomic_write()` helper writes to a sibling temp file, flushes and `fsync`s it, then swaps it into place with `os.replace()` — atomic on both POSIX and Windows, so a reader can never observe a partially-written file. Verified by simulating a truncated write directly (confirmed it fails to parse, reproducing the exact silent-data-loss scenario) and then stress-testing 20 rapid `save_profile()` calls through the new atomic path: zero leftover temp files, all 21 profiles present and correct afterward.
- **A settings file with a field of the wrong type (e.g. `max_file_bytes` saved as the string `"350000"` instead of the integer `350000`) crashed the build with an unhandled `TypeError` far from the actual cause.** `ScanSettings.from_jsonable()` previously accepted any dict shape without checking field types, so a hand-edited or corrupted `custom_profiles.json`/`last_export_settings.json` could produce a `ScanSettings` that looked fine at load time but crashed deep inside `core/scanner.py` the first time that field was compared against a real file's integer size (`'>' not supported between instances of 'int' and 'str'`). Numeric fields are now coerced from compatible strings/floats or discarded (falling back to the field's normal default) if they can't be coerced; boolean fields, `profile`, and `output_dir_name` are validated similarly; set-like fields (`include_extensions`, etc.) now filter out any non-string entries instead of accepting them as-is. Verified end-to-end: a settings dict with `max_file_bytes` as the string `"350000"` now loads as the integer `350000` and a real scan using it completes successfully — confirmed this exact input would have raised an uncaught `TypeError` inside `collect_included_files()` prior to the fix.
- **A malformed/truncated git tree object could raise an unhandled `ValueError` inside Git State detection.** `core/git_state.py`'s `parse_tree_object()` used `content.index(b" ", i)` / `content.index(b"\x00", ...)` with no bounds checking; a corrupted or truncated tree object (e.g. from a partially copied `.git` folder) previously crashed with a `ValueError` that only avoided taking down the whole build because `build_git_state()`'s outer wrapper happens to catch bare `Exception` — meaning a single malformed tree turned off Git State entirely with a vague "detection failed unexpectedly" message instead of degrading gracefully for just that one sub-tree, the way this module already does for packed/missing objects elsewhere. Malformed entries are now skipped and the walk stops cleanly for that tree instead of raising. Verified directly against a deliberately truncated tree object (missing bytes in the trailing sha): confirmed it now returns an empty entry list instead of raising.
- **A corrupted git repository with a cyclical commit parent chain could cause the recent-commits walk to behave unpredictably.** `core/git_state.py`'s `collect_recent_commits()` had no protection against a commit graph corruption where a parent pointer loops back to an earlier commit already visited in the same walk. Bounded by the `limit` parameter so this could never be a true infinite loop, but it could silently repeat commits in the output with no indication anything was wrong. A set of seen commit shas is now tracked; a repeat is detected and reported as a warning, and the walk stops at that point instead of continuing to cycle. Verified with a synthetic two-commit cycle (`A`'s parent is `B`, `B`'s parent is `A`): confirmed the walk correctly stops after 2 commits with a `"detected a repeated commit sha"` warning, instead of only being saved by the unrelated `limit` parameter.
- **A literal `%` character in an installation path could corrupt the Windows self-update batch script.** `services/updater.py`'s `build_apply_batch_script()` interpolated raw file paths directly into `set "VAR=..."` lines. Windows batch files treat `%` as the start of a variable reference even inside quotes, so an install path containing a percent sign (a valid Windows filename character — e.g. a folder someone named "50% Done") would have part of the path silently substituted by `cmd.exe` at update time, potentially corrupting the exe-swap step of a self-update. New `_escape_batch_path()` doubles every `%` (the standard batch-escaping rule) before a path is embedded in the script. Verified with a path containing `50% Done`: confirmed the generated script now contains `50%% Done` (correctly escaped) instead of the raw, exploitable `50% Done`.

### Notes
- All ten fixes are backward compatible: no change to any JSON file's schema, any CLI flag's name or meaning, or any function's public signature. A `last_export_settings.json` or `custom_profiles.json` written by v3.1.0 loads identically under v3.1.1.
- Every fix above was verified with an actual reproduction of the bug (a real cyclical symlink, a real truncated write, a real oversized/negative CLI flag, a real corrupted git object, etc.) both before and after the change, not merely inferred from reading the code.
- No new external dependencies were introduced; `_atomic_write()` uses only `os.replace()` and `os.fsync()` from the standard library, both already available on every platform this tool targets.

---

## [3.1.0] - 2026-08-22

### Changed — Consolidated All Settings/Profile/History Persistence Into One File
- **All saving and loading logic for App Preferences, Last Used Settings, Custom Profiles, and Build History is now in a single module: `services/storage.py`.** Previously this same functionality was spread across four separate files:
  - `services/app_settings.py` → App Preferences (`app_settings.json`)
  - `services/settings_memory.py` → Last Used Settings (`last_export_settings.json`)
  - `services/profile_manager.py` → Custom Profiles (`custom_profiles.json`)
  - `services/history.py` → Build History (`build_history.json`)
  
  All four of these files have been **removed**. Every function they exposed (`AppPreferences`, `load_preferences()`, `save_preferences()`, `save_last_settings()`, `load_last_settings()`, `clear_last_settings()`, `is_reserved_name()`, `save_profile()`, `load_profile()`, `delete_profile()`, `profile_exists()`, `list_profiles()`, `HistoryEntry`, `append_history_entry()`, `recent_entries()`, `clear_history()`) now lives in `services/storage.py`, organized into four clearly-labeled sections behind one shared `application_dir()` helper.
- **Every other module that reads or writes any of this state now imports exclusively from `services.storage`.** No other file in the codebase performs direct file I/O against any of the four state files. Updated importers:
  - `core/builder.py` — imports `HistoryEntry`, `append_history_entry`
  - `cli/cli.py` — imports the module as `storage` and calls `storage.load_last_settings()`, `storage.save_profile()`, `storage.list_profiles()`, `storage.delete_profile()`, etc.
  - `gui/builders.py` — imports `AppPreferences`, `load_preferences`, `save_preferences`, `load_last_settings`, `save_last_settings`
  - `gui/profiles_section.py` — imports the module as `storage` and calls `storage.save_profile()`, `storage.load_profile()`, `storage.delete_profile()`, `storage.list_profiles()`, `storage.is_reserved_name()`
  - `gui/about_tab.py` — imports `HistoryEntry`, `application_dir`, `clear_history`, `recent_entries`
- **`services/updater.py` now also imports `application_dir()` from `services.storage`** instead of maintaining its own separate copy of the same resolution logic. Updater-specific concerns (checking for releases, staging downloads, backing up and swapping application files) remain in `updater.py`, since those are a genuinely different responsibility (updating the application itself, not persisting user settings) — but the one piece of logic the two modules had been duplicating (where does this app's data live) is now shared from a single source.
- **Root motivation:** four modules each independently re-implementing the same `application_dir()` frozen-vs-source resolution helper is exactly the kind of duplication that lets small inconsistencies creep in silently — a fix or behavior change applied to one copy has no guarantee of reaching the other three. Consolidating into one file removes that entire class of risk going forward, and makes "where does saving happen" a single, findable answer instead of a four-way guessing game.

### Notes
- **This is a pure internal refactor with zero behavior change.** Every file format, every JSON key, every CLI flag, every GUI control, and every function's signature and return value are identical to before. `custom_profiles.json`, `last_export_settings.json`, `app_settings.json`, and `build_history.json` are read and written in the exact same shape as previously; a file saved by the pre-refactor version loads correctly under this version and vice versa.
- The whitespace-stripping fix for Custom Profile names (`v3.0.0`) carried over unchanged into the consolidated `save_profile()` / `load_profile()` / `delete_profile()` / `profile_exists()` in `storage.py` — re-verified as part of this refactor, not silently dropped.
- Verified end-to-end after the consolidation: a full CLI build with `--git-state` completed correctly (confirming `core/builder.py`'s new import path for `HistoryEntry`/`append_history_entry` works); the complete Custom Profiles lifecycle (save → list → load-with-trailing-whitespace → delete → confirm gone) was re-run against the consolidated module with identical results to before; and a full two-launch GUI cycle confirmed both the always-on Last Used Settings memory and the App Preferences autosave (`open_after_build`, etc.) persist correctly across a simulated restart, all now flowing through the single `services/storage.py` module.
- Searched the entire codebase after the refactor for any remaining reference to the four removed module names (`app_settings`, `settings_memory`, `profile_manager`, a standalone `services.history` import) — none found outside of comments/docstrings explaining the change and the filename constants themselves (which still live in `core/constants.py`, unchanged).

---

## [3.0.0] - 2026-08-22

This release consolidated a full architecture overhaul plus every
feature and fix built on top of it in the same development cycle: a
complete project restructure, opt-in Git State detection, an
Extras/Custom Profiles system, a GUI tab split with scroll support,
always-on settings memory, and two bug fixes. It replaced the prior
flat-file-layout version (v2.3.5) in one step.

### Added — Project Restructure (Architecture Foundation)
- Reorganized the entire codebase from a flat file layout into purpose-built subfolders (`core/`, `services/`, `cli/`, `gui/`, `docs/`), with a single entry point (`run.py`).
- Every internal import updated to fully package-qualified paths.
- Removed the old root-level `__init__.py`.

### Fixed — Project Restructure
- Fixed an `application_dir()` regression introduced by the move itself, so app-data files continued landing next to `run.py` rather than nested inside `services/`.

### Added — Git State Detection (Extras, opt-in)
- New `core/git_state.py` module: reads a project's `.git` directory directly (HEAD, refs, loose commit/tree objects), pure Python, no external `git` binary invoked.
- New "Git State" section in `PROJECT_CONTEXT.md`, `PROJECT_MANIFEST.json`, and `PROJECT_SUMMARY.txt`.
- Recent Exports history records branch + short commit. Build Complete dialog and CLI output show a one-line git summary.
- CLI `--git-state` / `--no-git-state` / `--git-state-commit-limit` flags.
- Off by default in both `standard` and `archive` profiles, including archive/maximum-preservation mode — lives in the Extras (Optional) category, never enabled by a profile preset.

### Added — Extras (Optional) Category
- New "Extras (Optional)" section (later split onto its own tab): a dedicated category for niche add-ons never enabled by a profile preset.

### Added — Custom Profiles
- Named, user-managed settings snapshots with explicit Save / Load / Delete actions, distinct from both built-in presets and the automatic Last Used Settings.
- CLI: `--save-profile NAME`, `--load-profile NAME`, `--delete-profile NAME`, `--list-profiles`.
- `ScanSettings.from_jsonable()` classmethod added, the counterpart to the existing `to_jsonable()`.
- `apply_settings_to_state()` fixed to also set the Output Folder field (a pre-existing gap).
- New `apply_custom_profile_to_state()` helper, ensuring loaded profile values correctly win over base-profile defaults.

### Changed — GUI Restructure (3 tabs → 4 tabs; Options split into Options + Extras)
- Options tab no longer requires maximizing the window to see everything — split into "Options" and "Extras" tabs.
- Both tabs made scrollable via new `gui/scroll_frame.py`.

### Changed — Settings Are Always Remembered (GUI)
- "Remember Last Used Settings" made always-on, unconditional GUI behavior — no toggle, no way to disable.
- The profile dropdown became the explicit "reset to defaults" path.
- Scoped to the GUI only, by design: the CLI's `--remember-settings` / `--use-last-settings` flags remain separate and explicit opt-in.

### Fixed — Bug Fixes
- Update messages displayed the full internal release tag instead of a clean version number — fixed with `strip_release_tag_prefix()`.
- Custom Profile names with leading/trailing whitespace could silently fail to be found via the CLI's `--load-profile` flag — fixed by stripping names before lookup in all relevant functions.

### Notes
- This release established the folder architecture as the permanent foundation the project builds on going forward.

---

## [2.3.5] - 2026-08-17

### Fixed
- **A source file could be silently skipped if it matched a compound extension by name only, not by suffix.** `is_configured_source_file()` in `scanner.py` matched files against `settings.include_extensions` using `Path.suffix` (the file's last dot-segment) plus an exact `name_lower` match. This works for ordinary single-dot extensions, but `Path.suffix` only ever returns the *last* dot-segment of a filename — so for a genuinely compound profile extension like `.env.example` (present in the archive profile by default), only a file literally named `.env.example` (nothing before the leading dot) was ever matched. A file named `config.env.example` or `backend/api.env.example` — an extremely common real-world naming pattern for example-env files — resolved to a suffix of `.example` (not in the list) and a `name_lower` of `config.env.example` (also not in the list), and was silently dropped from every export.
- **This went undetected by the archive-mode source completeness check**, for the same reason as the v2.3.3 fix: the resulting skip reason, `extension_not_included`, is an intentional-exclusion reason and was never part of `SOURCE_COMPLETENESS_FAILURE_REASONS`, so a build hitting this exact naming pattern still reported `Status: PASS` in `PROJECT_MANIFEST.json` while quietly missing a real, eligible source file.

### Changed
- **`is_configured_source_file()` now also matches by filename ending, for compound extensions only.** After the existing suffix and exact-name checks, it additionally matches when a filename ends with any configured extension that itself contains more than one dot (currently just `.env.example`). Ordinary single-dot extensions (`.py`, `.md`, `.sample`, `.template`, `.lock`, etc.) are untouched and continue to be matched exactly as before — this only changes behavior for genuinely compound extension entries.

### Notes
- Scope is narrow by design: only extension entries containing more than one dot are eligible for the new ending-match check, so there is no risk of a single-dot extension like `.m` or `.r` unexpectedly matching an unrelated file.
- No manifest, settings, or export format changes. No migration step required.
- Verified with a fixture project containing `.env.example` at the root and `backend/config.env.example` nested one level down, using the real `collect_included_files()` scan path: before the fix, only the root `.env.example` was included and `backend/config.env.example` was skipped as `extension_not_included` with the archive build still reporting `PASS`; after the fix, both files are included and correctly hashed/line-counted like any other source file.

---

## [2.3.4] - 2026-08-11

### Fixed
- **The updater could fall back to downloading the entire BrisartDevTools monorepo instead of just this tool.** `resolve_asset()` in `updater.py` previously fell back to `payload.get("zipball_url")` whenever no matching `.exe` or `.zip` release asset was found on a release. GitHub's `zipball_url` (and `tarball_url`) always packages the full repository source at that commit — every tool in the monorepo, not just Project Context Helper — so a release published without the expected asset attached would cause the updater to silently download, and (if auto-install was enabled) extract the whole repository over the application's own files.

### Changed
- **`resolve_asset()` no longer falls back to a repository-wide source archive.** It now only returns a `.exe` asset (when running as a frozen executable) or a `.zip` asset (when running from source). If neither is attached to the matched release, it returns a new `asset_kind` of `"none"` with an empty download URL, so nothing is ever downloaded.
- **`check_for_updates()` reports `asset_kind == "none"` explicitly.** `update_available` can still be `True` in this case (so the UI can tell the user a newer release exists), but `download_url` is empty and the message states plainly that no compatible asset was found for the current run mode.
- **CLI and GUI update flows both stop cleanly on `asset_kind == "none"`.** `run_update_check()` in `cli.py` prints the release page and returns without downloading. `perform_auto_update()` in `gui/about_tab.py` shows an info dialog and returns without downloading.

### Notes
- A correctly packaged release (with a `.zip` or `.exe` asset attached, per the project's normal release process) is unaffected by this change and updates exactly as before.
- No manifest, settings, or export format changes. No migration step required.
- Verified with a simulated release payload containing no `.exe` or `.zip` assets: before the fix, `resolve_asset()` returned the repository `zipball_url`; after the fix, it returns `("", "none", "")` and both the CLI and GUI update paths stop without downloading anything.

---

## [2.3.3] - 2026-08-11

### Fixed
- **A source file could be silently and incorrectly skipped if its filename matched an excluded directory name.** `exclusion_reason()` in `scanner.py` checked every component of a file's relative path against `exclude_dirs`, including the file's own filename. A file literally named `build`, `dist`, `env`, `venv`, or `updates` (all default excluded directory names, per `DEFAULT_EXCLUDE_DIRS` in `constants.py`) anywhere in the project — most commonly an extensionless build/config script at the project root — was reported as `excluded_directory:<name>` and dropped from the export, even though it was a file, not a directory.
- **This went undetected by the archive-mode source completeness check.** `excluded_directory:*` is an intentional-exclusion reason and was never part of `SOURCE_COMPLETENESS_FAILURE_REASONS`, so a build hitting this bug still reported `Status: PASS` in `PROJECT_MANIFEST.json` and claimed every eligible source file was captured, while actually missing a real file with no warning anywhere in the output.

### Changed
- `exclusion_reason()` now only checks directory-name exclusions against a path's actual directory components. When the candidate path is a file, its own final path segment (the filename) is excluded from that check; when it is a directory, the full path is checked as before. File-name and suffix exclusion checks (`exclude_files`, `exclude_suffixes`) are unaffected.

### Notes
- Genuine excluded directories (e.g. an actual `build/` or `dist/` folder and everything inside it) continue to be excluded exactly as before — this fix only stops same-named *files* from being misclassified as directories.
- No manifest, settings, or export format changes. No migration step required.
- Verified by adding a zero-byte file named `build` (no extension) at a project root that also contains a genuine `dist/` directory: before the fix, the file was skipped with `excluded_directory:build` and the archive-mode build still reported `PASS`; after the fix, the file is scanned normally against the configured extension list, while the real `dist/` directory is still fully excluded.

---

## [2.3.2] - 2026-08-11

### Fixed
- **App-level preference toggles did not persist across restarts.** "Automatically check for and download updates on startup," "Automatically install downloaded updates," and "Open export folder after build" all reset to unchecked every time the application was reopened, including the compiled `.exe`, regardless of what the user had previously selected. Root cause: `make_gui_state()` hardcoded all three toggles to `False` on every call — there was no save or load step for them at all.

### Added
- **`app_settings.py`.** New module that persists the three app-level preference toggles to `app_settings.json`, written next to the application itself (using the same frozen-aware `application_dir()` pattern as `updater.py` and `history.py`, so it resolves correctly whether running from source or as a compiled `.exe`).
- **Write-through autosave for preference toggles.** `gui/builders.py` gained `wire_preference_autosave()`, which attaches a `trace_add("write", ...)` callback to each of the three toggles so a change is written to disk immediately when the checkbox is clicked — no explicit "save" action or clean shutdown required.
- **`APP_SETTINGS_FILENAME` constant.** Added to `constants.py` and included in `DEFAULT_EXCLUDE_FILES`, so `app_settings.json` is never accidentally swept into a project export.

### Notes
- Per-export scan settings (profile, extensions, size limits, etc.) are unrelated to this fix and continue to reset to the selected profile's defaults on every launch, as before. Only the three app-level preference toggles are persisted.
- Verified with a full save/reload roundtrip test: fresh install defaults to unchecked, toggling a checkbox writes to `app_settings.json` immediately, and a simulated restart correctly restores the prior checkbox states — including confirming `app_settings.py` resolves to the identical folder as `updater.py`/`history.py` when running as a compiled exe.

---

## [2.2.1] - 2026-08-11

### Fixed
- **Update check could select another tool's release in the BrisartDevTools monorepo.** `check_for_updates()` previously queried GitHub's `/releases/latest` endpoint, which returns the newest release for the entire `BrisartDevTools` repository rather than the newest Project Context Helper release specifically. Since the repo also contains independently versioned tools (CanonSync, AutoExeBuilder, ReadmeBuilder, ReleaseNoteBuilder), publishing a release for any other tool after the latest Project Context Helper release would cause the updater to detect, download, and apply that other tool's release instead.
- **Update checks now filter the full releases list by tag prefix.** `constants.py` replaces `UPDATE_CHECK_URL` with `RELEASES_LIST_URL` (the full `/releases` list) and a new `RELEASE_TAG_PREFIX = "project-context-helper-v"`. `updater.py` gained `find_latest_release_payload()`, which walks the list and returns the first release whose tag actually starts with that prefix, ignoring newer releases belonging to other tools in the repo.
### Notes
- If no release matching the tag prefix is found (e.g. the prefix convention changes, or no Project Context Helper release exists yet), `check_for_updates()` now reports this explicitly instead of silently falling back to an unrelated release.
- Verified with a simulated monorepo releases list (`canonsync-v1.2.0` listed as newest, `project-context-helper-v2.2.0` and `-v2.1.5` behind it): confirmed the old `/releases/latest`-style logic would have selected the CanonSync release, and confirmed the fixed filtering logic correctly selects the matching Project Context Helper release instead.

---

## [2.2.0] - 2026-08-11

### Added
- **Real in-place auto-updater.** `updater.py` gained `find_release_root()`, `backup_application()`, `apply_extracted_update()`, `apply_staged_update()`, and `install_update()`. Together these extract a downloaded release and overwrite the running application's own files, rather than only staging the download as before.
- **Every in-place update is backed up first.** `backup_application()` copies the current application files into `updates/backups/v<version>_<timestamp>/` before `apply_extracted_update()` overwrites anything, so a bad update can be reversed manually.
- **CLI `--install-updates` flag.** Downloads, backs up, and applies an available update from the command line in one step (implies `--check-updates`).

### Changed
- **Auto-install is a separate, opt-in toggle.** Added `GuiState.auto_install_var`, defaulting to off. The existing "check for updates on startup" toggle still only downloads and stages by default; auto-install must be enabled separately before a staged update is applied over the running files.
- **Updater never touches its own staging or export folders.** Introduced a shared `PROTECTED_NAMES` set (`updates/`, `PROJECT_CONTEXT_EXPORTS/`, `__pycache__`, `.git`, `download.zip`) that both the backup step and the apply step exclude.

### Notes
- In-place updates are overwrite-only: files present in the application directory but absent from the release are left untouched, never deleted.
- Verified functionally before shipping: GitHub zipball wrapper unwrapping, flat packaged-release layout, backup content correctness, and `PROTECTED_NAMES` exclusion were each tested directly.

---

## [2.1.5] - 2026-07-26

### Added
- **Automatic update check and download on startup.** `updater.py` gained `resolve_download_url()` and `download_update()`; the About tab runs the check ~500ms after launch when the startup toggle is enabled.

### Changed
- **Combined the About and Updates tabs into one.** Removed `gui/updates_tab.py` and moved its controls into `gui/about_tab.py`; `main_gui.py` no longer creates a separate Updates tab.
- **Updates are staged, not silently applied.** `download_update()` extracts the release into `updates/v<version>/` (an excluded directory) and prompts for a restart instead of overwriting the running process.
- **Reduced updates settings to a single startup toggle.** Removed the manual "Check for Updates" and "Open Releases Page" buttons; only "check on startup" remains.

---

## [2.1.4] - 2026-07-26

### Changed
- **Made 'archive' the default profile.** Added `DEFAULT_PROFILE = PROFILE_ARCHIVE` in `constants.py`; the GUI Quick Export and the CLI `--profile` default now resolve to archive.
- **Folded expanded-only extensions into archive.** The extra extensions (.rst, .log, .env.example, .sample, .template, .lock) were merged into `ARCHIVE_EXTENSIONS` so no coverage was lost.

### Removed
- **Removed the 'expanded' profile.** Dropped `PROFILE_EXPANDED`, `apply_expanded_preset()`, and the `EXPANDED_*` constants; `VALID_PROFILES` is now `{standard, archive}`.

---

## [2.1.3] - 2026-07-26

### Changed
- **Centralized profile settings.** The GUI now reads per-profile values from `settings_for_profile()` instead of duplicating them, removing drift between `constants.py` and `gui/builders.py`.
- **Cleaned up the File Index table.** `build_context_markdown()` now builds columns dynamically so 'Lines' and 'SHA256' only appear when their settings are enabled.
- **Hardened scan records and metadata.** Made `FileRecord`, `SkipRecord`, `ScanResult`, and `BuildResult` frozen; added a cached `FileMeta` and skip-reason constants in `scanner.py`.

