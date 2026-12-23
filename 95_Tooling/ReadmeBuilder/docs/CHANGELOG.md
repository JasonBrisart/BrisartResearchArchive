# ReadmeBuilder Changelog

## [3.6.0] - 2026-12-22 - Writes that finish or undo, a clearer window, and descriptions that read naturally

ReadmeBuilder 3.6.0 brings together several passes on reliability, the desktop window, and the wording of generated READMEs.

A run now changes every file it planned or none of them. Every file is staged beside its target before any is moved into place. Each file it replaces is backed up. A journal records the run, so a failure undoes it immediately, and a crash or power cut is finished or undone the next time ReadmeBuilder writes into the same folder.

In the window, the publishing choices sit in their own box. A line under that box says exactly what **Write** will do. Preview opens on a Summary page that lists every file as new or replacing an existing one, with any To do markers still left in it. Error messages now say whether anything was changed.

Generated READMEs describe files instead of giving instructions. For example, "Run ReadmeBuilder from the command line" now reads "Runs ReadmeBuilder from the command line". Features lists only what the program does. It no longer repeats the at-a-glance table, and it leaves out options that only modify another option.

The Brisart README Standard keeps its fourteen sections. Output file names, publishing, keep markers, settings files, the manifest and analysis keys, and every command-line option are unchanged. Drafts change in Features and in every table that describes files, and folder READMEs change in their Contents and overviews, so `--diff` against a README written by 3.5.0 reports those lines. `--check` results are unaffected. There are still no dependencies, no network access, and no code execution; Python 3.10 or newer is still required.

### Added
- **All-or-nothing writing** — new `documents/write.py`, which owns putting a plan on disk. `commit(plan)` stages every file as a hidden `.readmebuilder-*.tmp` beside its target, flushed and synced to disk. It copies each file it will replace to a `.readmebuilder-*.bak`, writes the journal `JOURNAL_NAME` (`.readmebuilder-journal.json`, phase `staged`), moves the files into place with `os.replace`, marks the journal `committed`, then removes the backups and the journal. Any error or interruption while staging or moving, including Ctrl+C, restores every replaced file from its backup and removes files that did not exist before. It also deletes every temporary file and backup, then re-raises. `recover(root)` runs at the start of every commit and finishes a committed run or undoes a staged one. An unreadable journal is renamed `….unreadable` rather than trusted. `atomic_write(path, text)` now syncs to disk before moving the file into place.
- **Checks before writing** — `documents/write.py`: `preflight(plan)` refuses an empty plan, two entries for one path, text that is not a string, a symbolic link, a target that is a folder, and a parent path that is a file, before anything is written.
- **Window: what Write will do** — `gui/window.py`: `choice_text(publishing, folders, artifacts)` is the grey line under the new **What to write** box. It names the files Write produces, and says that an existing README.md is replaced only after a Yes.
- **Window: Preview summary** — `gui/window.py`: `plan_summary(plan)` is Preview's first page. It lists every file relative to the output folder as new, replacing your README.md (asked first), or replacing an earlier file, with its line count and To do markers, then the totals.
- **Window: honest errors** — `gui/window.py`: `error_text(kind, exc)` says a failed write changed nothing, because it was undone, and a failed scan wrote nothing.
- **Window: keys** — Ctrl+O adds a folder, Ctrl+P previews, Ctrl+Enter writes, Delete removes the selected folders, and Escape closes a Preview or Help window. The File and Build menus show the shortcuts.
- **Descriptions instead of instructions** — `documents/wording.py`: `described(text)` turns a summary that starts with an instruction verb from `IMPERATIVES` (or be, have, do, go; `IRREGULAR`) into a description ("Be the one place…" reads "Is the one place…"). A noun phrase such as "Set of helpers" or "Python source" is left alone. Project Structure, the Orientation guide, the module table, folder READMEs' Contents and overviews, and the Tour's **What it is** use it. The Task map keeps the instruction form, because its column is "To work on".
- Tests: new `tests/test_write.py` (6): a clean write, a failure part way (disk error and Ctrl+C) undone completely, an interrupted run undone or finished by the next write, an unreadable journal set aside, the checks before writing, and symbolic links. `tests/test_window.py` adds the Write line, the Preview summary, and the error messages (11, up from 8). `tests/test_wording.py` adds instructions turned into descriptions (10, up from 9). `tests/test_documents.py` adds modifiers, off switches, and exit statuses kept out of Features, and Features not repeating the at-a-glance table.

### Changed
- `documents/build.py`: `write_plan` runs `preflight`, then the README.md permission check, then `commit`. Every other write goes through `commit` too. `atomic_write` moves to `documents/write.py`.
- `documents/readme.py`: Features drops options whose help starts "With --" (a modifier of another option) or "Ignore", "Do not", or "Disable" (an off switch) (`NOT_A_FEATURE`). It removes a leading "Also", a closing bracketed note, and an exit status from the rest (`TRAILING_DETAIL`). When the Overview's at-a-glance table is included and at least three such lines remain, Features leaves out the interface, standard-library, offline, and test lines the table already gives. "Where to go next" ends every description with a full stop.
- `gui/window.py`: the Projects tab is grouped into the folder list, a **What to write** box, and a **Where (optional)** box for the output folder and collection title. Preview's "Changes vs README.md" page compares the draft with README.md in the folder the files will be written to, which is the output folder when one is chosen.
- `cli.py`: a write that fails says that nothing was changed.
- Documentation: the root README's `publish` block explains what happens when writing fails or is interrupted. The root `README.md` and folder READMEs are republished at the Newcomer audience (20/20). The six-section headers of `cli.py`, `gui/window.py`, `documents/build.py`, `documents/folders.py`, `documents/guide.py`, `documents/readme.py`, `documents/wording.py`, `project/files.py`, `tests/test_window.py`, and `tests/test_wording.py` are updated. `version.py` says 3.6.0.

### Fixed
- A write that failed part way no longer left some files new and others old.
- The window's Preview compared the draft with the project's README.md even when an output folder was chosen.
- Features listed "With --check, print the results as one JSON object…" and "Ignore a saved .readmebuilder.json" as things the program does, and repeated facts already in the at-a-glance table.

### Removed
- `documents/build.py`: `_write_all`, replaced by `documents/write.py` `commit`.
- `tests/test_publication.py`: the checks before writing, which moved to `tests/test_write.py`.

## [3.5.0] - 2026-12-22 - The Tour comes first, says what to keep in mind, and no longer repeats the Overview

ReadmeBuilder 3.5.0 makes three changes to the Tour, the "In short" guide that drafts use at detail 1-40. It now opens How It Works instead of following the entry-point sentence and "Where to go next". It adds a fourth line, **Keep in mind**, taken from the project's own Known limitations. It no longer repeats the Overview's first sentence as **What it is** when the README already has an Overview.

Detail 41 and above is unchanged. The Brisart README Standard keeps its fourteen sections. Output files, publishing, keep markers, settings files, the manifest and analysis keys, and every command-line option are unchanged. Drafts at detail 1-40 change in How It Works, so `--diff` against a README written by 3.4.0 at those levels reports it. `--check` results are unaffected.

There are still no dependencies, no network access, and no code execution; Python 3.10 or newer is still required.

### Added
- **Keep in mind** — `documents/guide.py`: `_keep_in_mind(scan)` takes the entry point's first Known limitations statement that is not a Python version requirement (`VERSION_REQUIREMENT`; Requirements already states the version), cut to a whole clause under `KEEP_IN_MIND_CHARS` (160). The Tour adds it as its last line and leaves it out when the project records no limitation. For ReadmeBuilder it says that Python is read in depth and other languages appear only in file counts and the folder tree.
- Tests: `tests/test_guide.py` checks the exact four-line Tour, including a version requirement being skipped, and a Tour without **What it is**. `tests/test_documents.py` checks that the Tour opens How It Works and that a README without an Overview keeps **What it is**. The suite still has 141 tests in 15 files.

### Changed
- `documents/guide.py`: `tour(scan, describe=True)` and `reading_guide(scan, level, describe=True)`. `describe=False` leaves out **What it is**; the other voices ignore it. The Tour's `VOICES` intent and `describe_level` name the fourth line.
- `documents/readme.py`: `build_readme` passes `describe=False` when the Overview is among the selected sections. At detail 1-40 How It Works is the Tour, then "Where to go next" and any technical notes, and nothing else. The "program starts in run.py" sentence is left out, because **How to use it** already says how to start the program. Detail 0, which has no Tour, keeps that sentence.
- `documents/preferences.py`: the Newcomer audience is described with the fourth line.
- Documentation: the root `README.md` and the folder READMEs are republished at the Newcomer audience (20/20). The six-section headers of `documents/guide.py`, `documents/readme.py`, and `tests/test_guide.py` are updated. `version.py` says 3.5.0.

## [3.4.0] - 2026-12-22 - The Tour says what the program is, how to use it, and what it is for

ReadmeBuilder 3.4.0 rewrites the Tour, the code-guide voice that Newcomer drafts and every detail level from 1 to 40 use. The Tour used to open with a paragraph on how the folders split the work, followed by one bullet per source file. That is a walk through the code, and a reader deciding whether the program is what they need cannot use it. The Tour now has three lines under the heading "In short": what the program is, how to use it, and what it is for.

The Tour is now the same at every level from 1 to 40, so moving the detail slider within that range no longer changes the guide. From 41 up, every level still gives a different guide, and Orientation, Task map, Walkthrough, and Reference are unchanged. The Brisart README Standard keeps its fourteen sections. Output files, publishing, keep markers, settings files, the manifest and analysis keys, and every command-line option are unchanged. Drafts at detail 1-40 change in How It Works, so `--diff` against a README written by 3.3.0 at those levels reports the guide. `--check` results are unaffected.

There are still no dependencies, no network access, and no code execution; Python 3.10 or newer is still required.

### Added
- **The new Tour** — `documents/guide.py`: `tour(scan)` writes `### In short` and up to three lines. **What it is:** the first sentence of the project's description, else its project type. **How to use it:** the run command, whether it opens a window, takes arguments, or both, and, for a command line, the first example from the entry point's Examples; a project with modules but no entry point is to be imported. **What it is for:** the `documents/purpose.py` labels that describe a purpose (`MEANT_FOR`), joined into one sentence and left out when none is found. Window and command line are not repeated there, because How to use it already says them.
- `project/scan.py`: `ProjectScan.run_command` (how the entry point is started, quoted when its path has a space) and `ProjectScan.example_command` (the first example command that adds something to it). The Tour, Quick Start, Usage, and a collection's **Start with** column all read them.
- Tests: `tests/test_guide.py` checks the exact Tour of a program with a window, a command line, and an example, and the Tour of a library with no entry point (11, up from 10). The suite has 141 tests in 15 files.

### Changed
- `documents/guide.py`: `reading_guide` returns the Tour for levels 1-40 before any findings are gathered. The Tour's `VOICES` intent and `describe_level` now say what the Tour gives and that it is the same at every level from 1 to 40. Orientation and later voices are unchanged.
- `documents/readme.py`: the "How it fits together" paragraph moves here from `documents/guide.py` as `_fits_together`, with `FITS_CHARS` (90) and `TEST_FOLDERS`, because How It Works between detail 41 and 120 is its only reader. Its text is unchanged.
- `documents/preferences.py`: the Newcomer audience is described as "what it is, how to use it, and what it is for, in plain words, with a word list".
- Documentation: the root `README.md` and the folder READMEs are republished at the Newcomer audience (20/20), the audience the 3.3.0 README was published at. The six-section headers of `documents/guide.py`, `documents/readme.py`, `documents/folders.py`, `documents/collection.py`, `project/scan.py`, and `tests/test_guide.py` are updated. `version.py` says 3.4.0.

### Fixed
- `documents/check.py`: a Windows path with a drive letter, such as the `C:\Path\To\Project` in an example command, is no longer reported as a missing path (`DRIVE_PATH`). The new Tour quotes the first example command outside a code fence, and `--check` flagged ReadmeBuilder's own README for it. `tests/test_documents.py` covers it.

### Removed
- `documents/readme.py`: `command` and `_first_example`, replaced by `ProjectScan.run_command` and `ProjectScan.example_command`.
- `documents/guide.py`: the Tour's per-file bullets, `fits_together` (now `_fits_together` in `documents/readme.py`), `TOUR_CHARS`, and `TEST_FOLDERS`.

## [3.3.0] - 2026-12-22 - Publishing README.md safely, folder READMEs that stand on their own, and user-level drafts without repeated tables

ReadmeBuilder 3.3.0 finishes publishing. The 3.2.0 code already accepted `--publish`, `--overwrite-readme`, and `--folder-artifacts`, but they had no changelog entry, the folder analysis and manifest they wrote were placeholders, the overwrite check also refused to replace ReadmeBuilder's own draft files, and the window offered publishing as three loose checkboxes. This release makes publishing one documented path in the command line and the window: one `README.md` by default, a `README.md` in every folder when asked, the review files beside each one only when asked, and never a replaced `README.md` without a Yes.

It is also a readability release for the User and Standard audiences. Their How It Works section listed every module twice, once in a module table and again in the code guide, while the "How it fits together" paragraph that explains the project in plain words appeared only in Newcomer drafts.

Drafts are unchanged as a format: the Brisart README Standard keeps its fourteen sections, their order, and their names, and `README_DRAFT.md`, `README_ANALYSIS.md`, `README_BUILDER_MANIFEST.json`, `.readmebuilder.json`, templates, and keep markers work as before. The command line still writes drafts unless `--publish` is given, so scripts and CI jobs see no change. The window now writes `README.md` by default; choosing **Drafts to review first** gives the 3.2.0 behaviour. Manifest and analysis keys are unchanged. Drafts at detail 41-120 change in How It Works, every draft's Features lines are reworded, and folder drafts gain an overview where a module header supplies one, so `--diff` against a README written by 3.2.0 reports those lines. `--check` still passes a 3.2.0 README unless its facts have drifted.

There are still no dependencies, no network access, and no code execution; Python 3.10 or newer is still required.

### Added
- **Publishing in the plan itself** — `documents/build.py`: `plan_drafts(..., publish=False, artifacts=False)` plans drafts, a published `README.md`, or both, for one project or a collection, through `_main_documents` and `_folder_documents`. `write_plan(plan, overwrite=False)` writes a plan and raises `ExistingReadme`, a `FileExistsError` whose `paths` lists the README.md files concerned, before writing anything when it would replace one without permission. `existing_readmes(plan)` lists them for the window's question. `published(text)` turns the draft's first-line comment into "Written by ReadmeBuilder v… on …", saying to regenerate rather than edit by hand. `create_drafts` takes the same `publish`, `artifacts`, and `overwrite` arguments.
- **Folder analysis and manifest with real content** — `documents/folders.py`: `FolderDraft` holds a folder's draft with the facts it was written from (`lead_source`, `contents`, `uses`, `used_by`, `tests`, `kept`). `folder_analysis(scan, draft)` writes that folder's `README_ANALYSIS.md`: where the overview came from, the contents as scanned, connections, To do markers left, and files with no description. `folder_manifest(scan, draft)` gives the same facts as JSON. Both are written only with `--publish --folders --folder-artifacts`.
- **Replacing a README asks first** — `cli.py`: `_confirm_replace` asks "Replace them? [y/N]" on an interactive terminal; a script or CI job is never asked and gets exit 1, nothing written, and a hint to add `--overwrite-readme`. After publishing, To do markers left in the README.md files written are counted on stderr. `gui/window.py`: `replace_text(paths)` is the question asked before an existing README.md is replaced, naming up to `MAX_LISTED` (8) of them. It is asked even with **Ask before building** turned off, and No writes nothing.
- `version.py`: `PUBLISHED_FILENAME` (`README.md`), kept out of `OUTPUT_FILENAMES` because a published README is part of the project and is scanned like any other file.
- `documents/check.py`: `WRITTEN_BY` recognises both first-line comments, `Draft written by ReadmeBuilder` and `Written by ReadmeBuilder`.
- Tests: `tests/test_publication.py` covers one README.md by default, permission before replacing with nothing written on refusal, folder READMEs and their review files, a folder described from its code, a published README recognised by the check with a clean `--diff`, and a collection (6, up from 2). `tests/test_cli.py` adds `--publish`, the refusal in a script, `--folder-artifacts`, and the four invalid combinations (15, up from 14). `tests/test_window.py` adds the replace question (8, up from 7). The suite has 140 tests in 15 files.

### Changed
- `gui/window.py`: the Projects tab asks **Write**: "README.md, ready to publish" (the default) or "Drafts to review first". **Also write a README for every folder** follows it, and **Keep the draft, analysis, and manifest beside every README.md** is available only when publishing with folder READMEs. The button reads **Write README.md** or **Build README Drafts** to match, and the Build menu item is **Write…**. Write plans on the worker thread, then asks one question (`confirm_text(plan, options)`, which now names the files from the plan) or, when a README.md would be replaced, `replace_text` instead. **Write These Files…** in Preview writes exactly the previewed plan instead of scanning again. `finished_text` counts files written into folders below the output folder rather than assuming three main files.
- `cli.py`: `--publish`, `--overwrite-readme`, and `--folder-artifacts` have plain help texts. `--folders` help says it writes `README_DRAFT.md`, or `README.md` with `--publish`. `--overwrite-readme` or `--folder-artifacts` without `--publish`, `--folder-artifacts` without folder READMEs, and `--publish` with `--check`, `--diff`, or `--save-settings` return 2. The module's Examples add two publishing commands.
- `documents/check.py`: `draft_diff` leaves out ReadmeBuilder's first-line comment in the existing README as well as in the draft (`_without_comment`), so a published README that has not changed diffs as empty.
- `documents/readme.py`: from detail 41 to `MODULE_TABLE_FROM` (120) How It Works opens with the "How it fits together" paragraph (`documents/guide.py` `fits_together`, renamed from `_fits_together`) and leaves out the module table, because the Orientation and Task map guides already give one row per file. Above 120 the table is kept. Features lines put what the option does first and the option after it in brackets ("Check existing README.md files without writing… (`--check`)"). Where to go next describes `docs/README.md` and other documents by their own lead or title instead of "Project documentation or guidance."
- `documents/folders.py`: a folder whose README.md has no lead is described by the summary of the first documented module inside it (`folder_role`) before a To do is written.
- Documentation: the root `README.md` is published at the User audience (60/60) with `--publish --folders` and keeps a new `publish` block on drafts, publishing, and overwriting next to the `ci` block. The folder READMEs are republished from the same run. The six-section headers of `version.py`, `cli.py`, `gui/window.py`, `documents/build.py`, `documents/check.py`, `documents/folders.py`, `documents/guide.py`, `documents/readme.py`, `tests/test_publication.py`, and `tests/test_window.py` are updated. `version.py` says 3.3.0.

### Fixed
- `--publish --folders --folder-artifacts` no longer writes placeholder `README_ANALYSIS.md` and manifest files into each folder; each folder gets its own analysis and manifest.
- Publishing no longer refuses to run because `README_DRAFT.md`, `README_ANALYSIS.md`, or the manifest already exist; only README.md files need permission.
- `--folder-artifacts` without `--folders` no longer writes the root review files silently; it is a usage error.
- A published README.md no longer begins with "Draft written by … save it as README.md", and `--diff` no longer reports that first line as a change.
- The window no longer says "Existing README.md files are never changed" in a confirmation that is about to replace one.

### Removed
- `documents/build.py`: `publication_plan` and `publish_readmes`, replaced by `plan_drafts(..., publish, artifacts)` and `write_plan`.
- `documents/folders.py`: `folder_readmes`, replaced by `folder_drafts`.
- `gui/window.py`: the **Publish README.md** and **Overwrite your previous README?** checkboxes, replaced by the Write choice and the question asked before replacing.

## [3.2.0] - 2026-12-22 - Readable defaults: features from what the program does, one row per file, and drafts that know where they belong

ReadmeBuilder 3.2.0 is a readability release. Reviewing the Newcomer, Standard, and Maintainer drafts of ReadmeBuilder's own README showed that every audience got correct facts in a shape that made them hard to use. Features listed source folders instead of what the program does. At the default detail the code guide gave every function its own row, about a hundred in all. Newcomer drafts put a 25-word glossary and a 20-row options table in front of the examples. Two options showed "help text built when the program runs" although their help is a fixed sentence. A draft written from a copy of the project, such as an extracted export, told readers to open a folder named after the copy and said the project had no license. Each of these is fixed where it starts, so every project's drafts change, not only ReadmeBuilder's.

The Brisart README Standard keeps its fourteen sections, their order, and their names. Output file names, the folder and collection layouts, the `version.py` identity block, saved-settings files, templates, keep markers, and every command-line option are unchanged. Manifest and analysis keys are unchanged. `--check` still passes a README written by 3.1.0 unless its facts have drifted, and it reads an options table folded into a `<details>` block like any other. Drafts do change in Features, Usage, the code guide below Walkthrough, the word list, Quick Start, and License, so `--diff` against a 3.1.0 README reports those parts. Review the first regeneration before publishing it.

There are still no dependencies, no network access, and no code execution; Python 3.10 or newer is still required.

### Added
- **Features from what the program does** — `project/python_code.py`: `Option.action` keeps a literal `action=`, and `Option.switch` is true for `store_true` and `store_false` options. `documents/readme.py`: `_capabilities(scan)` turns each on/off option into one Features line, the option followed by its own help text, cut to `CAPABILITY_CHARS` (110), at most `MAX_CAPABILITIES` (12). These lines come before what the scan can see (window, command line, standard library only, offline, tests). A project with fewer than three on/off options still gets one line per top-level folder (`folder_role`). Options that take a value, `version`, and `help` are not listed.
- **Help text built from the project's own constants** — `project/python_code.py`: `ModuleInfo.constants` (module-level names bound to a static text) and `ModuleInfo.imported_names` (top-level `from module import name [as local]`). `_resolve_imported_help` reads a module a second time, with the texts it imports from other project modules, whenever one of its options was left dynamic. ReadmeBuilder's own `--save-settings` and `--no-settings` now show their help ("Ignore a saved .readmebuilder.json.") instead of `DYNAMIC_HELP`. A name no project module defines still leaves the help marked as built at run time.
- **The project's place in its repository** — `project/scan.py`: `ProjectScan.repository_path`, the project folder relative to the Git repository holding it (`95_Tooling/ReadmeBuilder`; `""` at the repository root; `None` outside a repository). Quick Start names that folder after `REPOSITORY_URL` and leaves the folder out when the project is the repository root.
- **License that cannot be checked from a copy** — `documents/readme.py`: `_license_unverified(scan)` is true when no license file is found, the project names a `REPOSITORY_URL`, and the copy scanned is not inside a Git repository. The License section then uses the new `license_unverified` phrase, which says the license could not be checked from this copy and names the repository. The at-a-glance row reads "not found in this copy" instead of "no license file".
- `documents/guide.py`: `_by_file` and `_parts`, which group findings under their file; `ROW_CHARS` (120).
- `documents/wording.py`: the `license_unverified`, `options_summary`, and `glossary_summary` phrases in all five voices, and `FENCE`.
- Tests: `tests/test_python_code.py` adds help resolved from an imported constant, a name that stays dynamic, on/off switches, and phrase-ending commas versus list commas in `shorten` (18, up from 17). `tests/test_documents.py` adds Features from on/off options, examples before a folded options table that the check still reads, the repository folder in Quick Start with an inherited license and a copy whose license cannot be checked, and the root README described as "This README." (37, up from 33). `tests/test_guide.py` adds one row per file in the first three voices, with line numbers in the parts cell (10, up from 9). `tests/test_wording.py` adds the folded word list leaving out words found only in code (9, up from 8). The suite has 132 tests in 14 files, up from 125.

### Changed
- `documents/guide.py`: the Tour, Orientation, and Task map (detail 1-120) give one bullet or table row per file. The classes, functions, methods, and BCC jobs found are named inside that bullet or row ("Includes ...", **Inside**, **Main parts**), with line numbers once that step is on. A Standard README of ReadmeBuilder now has 26 Task-map rows instead of about 100. Each step of the slider still adds one name, so every level from 1 to 200 still gives a different guide. Orientation's columns are **Open**, **What it is**, and **Inside**; Task map's are **To work on**, **Open**, and **Main parts**. Task-map descriptions are cut to whole clauses without a trailing full stop. Walkthrough and Reference are unchanged, and `describe_level` mentions docstrings only for the voices that show them.
- `documents/readme.py`: Usage shows the entry point's Examples before the options table. Below wording 100 the table is folded into a `<details>` block ("All 20 options (click to show)" in the Plain voice).
- `documents/wording.py`: `glossary` explains only words found outside fenced code blocks, because a word that appears only in a command or the folder tree is not one the reader has to understand. The word list sits folded in a `<details>` block under its heading, so it no longer pushes Quick Start down the page.
- `project/python_code.py`: `shorten` falls back to a comma that ends a phrase before cutting with an ellipsis. The text before the comma must be at least half the limit, the phrase before the comma and the one after it must each have at least three words, and the one after must not start with "and" or "or". A list such as "writes, checks, and documents" is never split. "…from the project's own files, offline and with the…" now reads "…from the project's own files."
- `documents/check.py`: the project's own folder inside its repository, as Quick Start now names it (`95_Tooling/ReadmeBuilder`), is not reported as a missing path, including when the copy checked is outside its repository.
- `documents/folders.py`: `file_summary` describes the root README.md as "This README." and a folder's README.md by its role, rather than by a title that only repeats a name.
- `documents/standard.py` and `docs/README_STANDARD.md`: Quick Start, Features, Usage, and License describe the new sources.
- Documentation: the root README is regenerated at the Standard audience from the project's place in the repository and keeps its CI block. `documents/README.md`, `project/README.md`, and `tests/README.md` describe the changes and the new test counts. The six-section headers of `project/python_code.py`, `project/scan.py`, `documents/check.py`, `documents/readme.py`, `documents/guide.py`, `documents/wording.py`, `documents/folders.py`, and the four touched test files are updated. `version.py` says 3.2.0.

### Fixed
- `--save-settings` and `--no-settings` no longer appear in Usage as "(help text built when the program runs; see --help)".
- A draft written from a copy outside its repository no longer tells readers to open the copy's folder name or says the project has no license.
- Standard drafts no longer list every public function as a separate row of "Where to look in the code".

## [3.1.0] - 2026-12-22 - Accurate audience modes: a readable Tour, settings files under Configuration, and whole-clause summaries

ReadmeBuilder 3.1.0 is an accuracy release for the README drafts themselves. Comparing the Newcomer (20/20) and Maintainer (200/200) drafts of ReadmeBuilder's own README showed four faults that no test caught: the Tour, the voice Newcomer and User drafts use for "Where to look in the code", ran every module summary together into one paragraph; the plainer wording voices stated facts more strongly than the scan found them ("does not use the internet" for "no network module is imported by name"); Configuration said no configuration files exist while Usage documented `.readmebuilder.json`; and table cells and summaries were cut mid-list with an ellipsis. Each is fixed where it starts, so every project's drafts improve, not only ReadmeBuilder's.

The Brisart README Standard keeps its fourteen sections, their order, and their names. Output file names, the folder and collection layouts, the `version.py` identity block, saved-settings files, templates, keep markers, and every command-line option are unchanged. Manifest and analysis keys are only added. Drafts do change: the Testing sentence, the Tour, Configuration for projects that name a settings file, the Plain and Everyday offline sentences, and long summaries all read differently, so `--diff` against a README written by 3.0.0 reports those lines, and the first regeneration should be reviewed before it is published. `--check` results are unaffected, because the "N tests in M files" wording it compares is kept.

There are still no dependencies, no network access, and no code execution; Python 3.10 or newer is still required.

### Added
- **"How it fits together" in the Tour** — `documents/guide.py`: `_fits_together(scan)` opens the Tour (detail 1-40) with one paragraph built from the scan: the start file and how it is used (window, command line, or both), each top-level folder with its role, and where the tests are. It is the same at every Tour level, so the slider still changes only the findings below it. `TOUR_CHARS` (90) and `TEST_FOLDERS`.
- **Settings files named in the code** — `project/python_code.py`: `ModuleInfo.settings_files` records every module-level `NAME = "file"` whose name contains `SETTINGS` or `CONFIG` and whose value is a bare file name ending in one of `SETTINGS_SUFFIXES` (`.json`, `.toml`, `.ini`, `.cfg`, `.yaml`, `.yml`, `.conf`, `.rc`); paths, other names, and test modules do not count (`_is_settings_file`). `PythonSummary.settings_files` lists each file once as (file, constant, module). This is how ReadmeBuilder learns about `.readmebuilder.json`, which the scan deliberately never lists as a file.
- **Whole-clause shortening** — `project/python_code.py`: `shorten(text, limit)` returns the longest leading clause that fits (ended by one of `CLAUSE_BREAKS`: a colon, semicolon, opening bracket, dash, ", so", or ", which"), has at least three words, and closes every bracket it opens, ending in a full stop. An opening bracket counts only when its aside runs past the limit, so "Brisart Custom Code (.bcc) source files" is never cut to "Brisart Custom Code.", and commas between list items are never breaks. Only when no clause fits is the text cut at a word and marked with an ellipsis.
- `documents/folders.py`: `folder_role(scan, folder)`, what a top-level folder is for (its README lead, else its first documented module's summary). It replaces `documents/readme.py`'s private `_part_summary`, so Features and the Tour share one owner.
- `documents/wording.py`: the `test_count` phrase in all five voices.
- Manifest key `python_analysis.settings_files` (objects with `file`, `constant`, `module`). The analysis gains "Settings files named in the code" under Detected.
- Tests: `tests/test_python_code.py` adds `shorten` and settings-file detection (17, up from 15). `tests/test_documents.py` adds a project whose settings file is described under Configuration and in the manifest instead of denied, and table cells ending on a whole clause (33, up from 31). `tests/test_guide.py` adds the Tour's opening paragraph and short bullets (9, up from 8). `tests/test_wording.py` adds that no offline or test-count phrase in any voice claims more than the scan found, and the test-count sentence in the Plain and Balanced voices (8, up from 6). The suite has 125 tests in 14 files, up from 118.

### Changed
- `documents/guide.py`: the Tour lists findings as one bullet each, every description cut to a whole clause under `TOUR_CHARS`, instead of one run-on paragraph of full module summaries. Every detail level from 1 to 200 still gives a different guide.
- `documents/readme.py`: Configuration lists settings files the code names, with the constant and module naming each, and notes that the file exists only once written. "No environment variables or configuration files were found" is written only when there are no environment variables, no root configuration files, and no named settings files. `brief(text)` now uses `shorten`.
- `documents/readme.py` and `documents/wording.py`: the Testing sentence states that tests were counted from the source and not run ("2 tests in 1 test file, counted from the source, not run here." at Balanced), replacing "Runs N tests in M test files.", which read as a test result.
- `project/python_code.py`: `first_sentence` shortens a summary over `MAX_SUMMARY_CHARS` with `shorten` instead of cutting at character 199, so module summaries in Orientation, Reference, the analysis, and the manifest end on a whole clause.
- `documents/standard.py` and `docs/README_STANDARD.md`: Configuration's sources include settings files the code names in a `SETTINGS` or `CONFIG` constant.
- Documentation: the root README is regenerated at Maintainer (200/200) with 3.1.0 and keeps its CI block; `documents/README.md`, `project/README.md`, and `tests/README.md` describe the changes and the new test counts; the six-section headers of `project/python_code.py`, `documents/readme.py`, `documents/guide.py`, `documents/wording.py`, `documents/folders.py`, `documents/manifest.py`, and the four touched test files are updated. `version.py` says 3.1.0.

### Fixed
- `documents/wording.py`: `offline_feature` and `network_glance` in the Plain and Everyday voices said the program "does not use the internet" and "works without an internet connection", a stronger claim than the evidence (no network module imported by name in non-test code). They now say it is made to work offline and that no network module is imported by name. The header now requires every voice to state each fact with the same certainty.
- `documents/readme.py`: Configuration no longer contradicts Usage for a project that saves settings to a file it names in code, such as ReadmeBuilder's own `.readmebuilder.json`.
- `documents/readme.py` and `project/python_code.py`: table cells such as "Infer what kind of project a scan describes (desktop app, … compiler…" now end on a whole clause ("Infer what kind of project a scan describes.").
- Root `README.md`: no longer begins with the draft comment, which made `tests/test_documents.py`'s self-description test fail on the 3.0.0 tree.

## [3.0.0] - 2026-12-20 - Kept text, templates, saved settings, drift checks, diffs, .gitignore, BCC, and monorepo discovery

ReadmeBuilder 3.0.0 is the largest release since 2.0.0. It adds ten features in one release. Each addresses a reason a project might stop regenerating its README. Hand-written text can now be marked to keep, so regeneration no longer discards it. A project can keep its own layout in a Markdown template and its settings in `.readmebuilder.json`. `--check` now catches READMEs whose stated facts the code no longer matches, not only READMEs with missing sections or dead paths, and `--diff` shows what a regeneration would change before anything is written. Scans can follow `.gitignore`, monorepos can be searched for projects, Brisart Custom Code (`.bcc`) sources are read for their headers and jobs, and argparse help text that is built from constants is worked out instead of being left blank.

The Brisart README Standard keeps its fourteen sections, their order, and their names. Output file names, the folder and collection layouts, and the `version.py` identity block are unchanged. Manifest keys are only added. At default settings, a Python-only project with no keep markers, no template, no `.readmebuilder.json`, and only literal help strings gets the same draft as in 2.7.0.

The major version marks three behaviour changes that can affect an existing pipeline. First, `--check` can now fail a README that passed under 2.7.0, because drifted facts and broken keep markers count as stale. Second, a `.readmebuilder.json` in the first project folder is now read on every run unless `--no-settings` is given. Third, drafts for projects that contain `.bcc` files or computed argparse help now include more detail. Python 3.10 or newer is still required. There are still no dependencies, no network access, and no code execution. ReadmeBuilder reads Git's files as text and never runs Git.

### Added
- **Kept text** — `documents/keep.py`: `kept_blocks(text)` finds `<!-- readmebuilder:keep [NAME] -->` ... `<!-- readmebuilder:end -->` blocks in an existing README.md, together with the section each block was in, and reports unclosed, nested, and stray markers. Markers inside fenced code are ignored, so a README can show the syntax. `place(sections, blocks)` appends each block to the end of its original section in the new draft, with its markers, so the block survives every later regeneration exactly once. A block whose section was left out of the draft is reported in the analysis, not silently dropped. A block under a heading outside the standard is appended at the end. Folder drafts keep blocks from their folder's README.md in the same way.
- **README drift checks** — `documents/check.py`: `drifted_facts(scan, text)` compares the root README with the scan and reports, in one sentence per mismatch, what the README says and what is true. It covers every "N tests in M files" sentence, every table row naming a test file and its count, the flags in any table headed Option against the argparse options the code declares, and every "Python X.Y or newer" against the required version. `ReadmeCheck` gains `drifted_facts` and `keep_problems`, and both count toward `clean`. Text in fenced code is not compared. Bare file types such as `.bcc`, paths inside machine-local folders such as `.git/`, and ReadmeBuilder's own outputs and `.readmebuilder.json` are no longer reported as missing paths (`NOT_PROJECT_FILES`), so a README can name them without failing the check.
- **Diff before writing** — `documents/check.py`: `draft_diff(existing, draft, name)` returns a unified diff from a README's text to a draft, leaving out the draft's first-line comment, and returns `""` when they match. `cli.py`: `--diff` prints that diff for the main README draft and writes nothing; it exits 0 when the two match and 1 when they differ. `gui/window.py`: Preview gains a **Changes vs README.md** page with the same diff; new helper `diff_text`.
- **Machine-readable checks** — `cli.py`: `--json` with `--check` prints one JSON object with `passed` and one entry per project, each holding `ReadmeCheck.as_dict()` for every README.md. Exit statuses are the same as for text output.
- **Saved settings** — `documents/preferences.py`: `settings_data`, `parse_settings`, `read_settings`, `SavedSettings`, `SETTINGS_FORMAT` (1), `MAX_SETTINGS_BYTES` (64 KB), and `SETTINGS_KEYS`. They store the detail and wording levels, included sections, section order, folder drafts, `.gitignore` filter, and template in `.readmebuilder.json` (`SETTINGS_FILENAME` in `version.py`). Files are refused when they are oversized, not UTF-8, not a JSON object, in an unknown format, or have unknown keys or invalid values. A saved template must resolve inside the project folder, so a settings file cannot cause an arbitrary local file to be copied into a draft. `documents/build.py`: `save_settings` writes the file atomically. `cli.py`: `--save-settings` saves the given options to the first project and exits, and `--no-settings` ignores the file; any flag given on the command line overrides the saved value for that run. `gui/window.py`: **Load Settings From First Project** and **Save Settings To First Project** in the Settings menu. The settings file is never scanned or described.
- **Templates** — `documents/template.py`: `load_template`, `placeholders`, `named_sections`, `placed_sections`, and `render`. A Markdown template lays out the draft with `{{title}}`, `{{byline}}`, `{{contents}}`, `{{section: NAME}}` (any standard section, case-insensitive), and `{{sections}}` (every selected section not placed by name, in the chosen order). Unknown placeholders, a section placed twice, templates over 256 KB (`MAX_TEMPLATE_BYTES`), and non-UTF-8 templates are refused with a message. Content still comes only from the scan, and the README check still measures the result against the standard. `cli.py`: `--template FILE`; `gui/window.py`: **Choose Template...** and **Clear Template**, with helper `template_text`.
- **`.gitignore`-aware scans** — `project/git.py`: `repository_root(root)` and `IgnoreRules`, which read the repository's `.gitignore`, every nested `.gitignore` as the walk enters its folder, and `.git/info/exclude`. Rules are applied as gitignore(5) describes: anchored and unanchored patterns, bare names, directory-only rules, `*`, `?`, character classes, `**`, negation, escaped leading `#` and `!`, and last match wins. A file inside an ignored folder cannot be re-included. Rules from the repository root reach a project nested inside it. `project/files.py`: `list_project(root, gitignore=False)` applies the rules only when asked, and records `ProjectFiles.gitignored`. `cli.py`: `--gitignore`; `gui/window.py`: **Respect .gitignore**. The analysis and the manifest (`skipped.gitignored`) state how many files the rules left out.
- **Monorepo project discovery** — `project/files.py`: `discover_projects(folder)` and `PROJECT_MARKERS`. It finds every folder holding `version.py`, `pyproject.toml`, `package.json`, `setup.py`, `run.py`, `main.py`, or `app.py`, and does not descend into a project once it has found one. It skips excluded folders and symbolic links and stops at depth 12 or 500 projects. `cli.py`: `--discover` treats each FOLDER as a place to search and uses every project found; with `--check` it checks the README of every project in a monorepo. `gui/window.py`: an **Add Every Project Inside** button and File menu item.
- **Brisart Custom Code analysis** — `project/bcc_code.py`: `analyze_bcc`, `analyze_bcc_file`, and `BccModule`. These read each `.bcc` file's leading `##` header (Purpose and the other six-section headings, using the same section parser as Python headers) and its `job name(parameters):` declarations with their line numbers. Reading is line-based, because BCC has no Python parser. The limits are 400 files (`MAX_BCC_FILES`) and 2 MB per file (`MAX_BCC_BYTES`). `project/scan.py`: `ProjectScan.bcc`. BCC jobs appear in the code guide (`documents/guide.py`), folder summaries and the Contents tables (`documents/folders.py`), the analysis, and the manifest under `bcc_analysis`.
- **Help text worked out without running the code** — `project/python_code.py` resolves argparse `help=` values built from string literals, `+` concatenation, f-strings with static parts, `"sep".join(...)` over a literal list or tuple of strings, and module-level string constants. Help that still depends on runtime values sets `OptionInfo.help_dynamic`, and the Options table shows `DYNAMIC_HELP` (`documents/readme.py`) instead of an empty cell. The manifest's options gain `help_dynamic`.
- Manifest keys: `readme_draft.gitignore`, `readme_draft.template`, `readme_draft.kept`, `readme_draft.keep_problems`, `readme_check[].drifted_facts`, `readme_check[].keep_problems`, `python_analysis.options[].help_dynamic`, `skipped.gitignored`, and `bcc_analysis`.
- Tests: four new files. `tests/test_git.py` has 5 tests, `tests/test_keep.py` 4, `tests/test_template.py` 2, and `tests/test_bcc_code.py` 2. Existing files gain tests: `tests/test_cli.py` adds 4 tests for `--check --json`, `--discover`, `--diff`, and saved settings with overrides (14, up from 10). `tests/test_documents.py` adds 4 tests for drift appearing only after the project changes (in the check and in the analysis), file types, machine-local folders, and ReadmeBuilder's own files not being reported as missing paths, the diff leaving out the draft comment, and settings round trips and refusals (31, up from 27). `tests/test_files.py` adds discovery (9, up from 8). `tests/test_python_code.py` adds resolved and dynamic help (15, up from 14). `tests/test_window.py` adds the template and diff lines and builds the whole window on a stand-in tkinter with every control wired (7, up from 5). The suite has 118 tests in 14 files, up from 93 in 10.

### Changed
- `project/metadata.py`: the README lead used for the overview ignores kept blocks and stops at the end of the Overview section (`OVERVIEW_HEADINGS`). Previously, kept text or a paragraph from a later section could become the project's description.
- `project/scan.py`: `scan_project(root, gitignore=False)` and the repository-root lookup now come from `project/git.py`; the license inherited from the repository root works as before.
- `documents/readme.py`: drafts merge kept blocks, render through a template when one is chosen, and use `DYNAMIC_HELP` for computed help.
- `documents/standard.py` and `docs/README_STANDARD.md`: the standard describes kept text, templates, and the drift rules. The fourteen sections are unchanged.
- `documents/analysis.py`: names the template and the blocks kept unchanged from README.md, lists keep markers that were not used, reports drifted facts and keep problems with each README's check, adds a BCC Files part (only when the project has `.bcc` files), and counts files and folders left out by `.gitignore` rules under Not Analyzed.
- `documents/build.py`: `plan_drafts` and `create_drafts` pass the `.gitignore` option to every scan.
- `cli.py`: `CONFLICTS` refuses any two of `--check`, `--diff`, `--preview`, and `--save-settings` together, and `--json` without `--check`; refused combinations exit 2, as `--check --preview` already did.
- Documentation: the root README, `documents/README.md`, `project/README.md`, `gui/README.md`, `tests/README.md`, and `docs/README.md` describe the new features and test counts. Every touched module's six-section header is updated. The root README keeps its CI paragraph in a keep block. `version.py` says 3.0.0.

### Compatibility
Drafts, the analysis, and the manifest remain readable by anything that read 2.7.0's, because keys are only added. A CI job running `--check` may start failing on an older README whose test counts, options table, or Python line have drifted. That failure reports a real mismatch; regenerate the README, or correct the stated fact. Drift detection covers only facts written in the shapes ReadmeBuilder writes them, so "ninety-three tests" or a hand-made options list is not compared. `.gitignore` support covers the rule files ReadmeBuilder can read as text; it does not consult Git's index, global excludes, or `core.ignoreCase`, so files that are tracked but ignored are still left out. BCC reading recognises headers and `job` declarations by line shape and does not parse BCC. `--diff` compares only the main README draft, not folder drafts. Because a published README.md becomes part of the next scan's file tree, the first regeneration after publishing can differ from the published text.

## [2.7.0] - 2026-12-20 - Read-only README checks for CI
ReadmeBuilder 2.7.0 adds a command-line check mode for existing project and folder READMEs. It reuses the established README validator, reports problems by path, and returns a failing exit status for missing root documentation or detected stale content. Generation, preview, GUI behavior, output filenames, and manifest structure are unchanged. No new dependencies or network access are introduced.

### Added
- `cli.py`: `--check` scans each selected project once, checks existing `README.md` files, and writes no output. Exit 0 means all checked READMEs passed; exit 1 means a missing root README, stale README, or scanning error; exit 2 means incompatible `--check --preview` or no project folder.
- `tests/test_cli.py`: subprocess coverage of missing, stale, and clean READMEs, no-write behavior, and invalid flag combinations. The suite now has 93 tests.

### Changed
- `version.py`: `APP_VERSION` is 2.7.0.
- `README.md`, `tests/README.md`, and `cli.py` documentation explain CI check mode.

## [2.6.0] - 2026-12-20 - Audience setting for the two sliders

ReadmeBuilder 2.6.0 ties the detail and wording sliders together. Choosing an audience sets both at once: Newcomer (20/20), User (60/60), Standard (100/100), Contributor (140/140), or Maintainer (200/200). Each pair is a combination that reads well together, so a beginner's word list never sits above a full symbol table unless someone asks for it. The sliders stay available behind an Advanced switch in the window and as explicit `--detail` and `--wording` values on the command line. Any pair that is not one of the five is reported as Custom.

Drafts, file names, the Brisart README Standard, and the README check are unchanged, and the default audience, Standard, writes the same draft as 2.5.0 did at 100/100. Existing commands behave as before: `--detail` and `--wording` given alone still set those levels, and the other one stays at 100. Manifest keys are only added. One wording change: the Settings line in `README_ANALYSIS.md` now names the audience, as in `Settings: Standard audience (detail 100, wording 100); ...`.

This release adds no dependency, no network access, and no saved settings; the window's audience resets to Standard when it is closed.

### Added
- `documents/preferences.py`: `AUDIENCES` (name, detail, wording, and who it is for), `CUSTOM`, `audience_levels(name)` (case-insensitive; an unknown name raises `ValueError`), `audience_of(detail, wording)`, and the `ReadmeOptions.audience` property.
- `cli.py`: `--audience {newcomer,user,standard,contributor,maintainer}`. An explicit `--detail` or `--wording` overrides that half of the audience, which is how the unusual combinations are reached.
- `gui/window.py`: an Audience row of five buttons at the top of the Detail & Wording tab, an **Advanced: set Detail and Wording separately** switch, and a line naming the current audience or Custom. Until Advanced is ticked the sliders are greyed out and follow the audience; unticking it from a Custom pair goes back to Standard. The Settings menu has an Audience submenu and an Advanced sliders switch. New helper: `audience_text`.
- Manifest key `readme_draft.audience`.
- Tests: `tests/test_documents.py` gains a test of the five audiences, their levels, and the recorded audience (27, up from 26); `tests/test_cli.py` gains a test of `--audience` and the levels that override it (9, up from 8); `tests/test_window.py` gains a test of the audience line (5, up from 4). The suite has 92 tests, up from 89.

### Changed
- `documents/analysis.py`: the Settings line names the audience before the two levels.
- `gui/window.py`: the confirmation before a build names the audience; the sliders start greyed out.
- `cli.py`: `--detail` and `--wording` have no default of their own; when they are left out, the levels come from `--audience`, or from Standard (100/100).
- Documentation: `gui/README.md`, `documents/README.md`, and `tests/README.md` describe the audience setting and the new test counts; the headers of `cli.py`, `gui/window.py`, `documents/preferences.py`, `documents/analysis.py`, and `documents/manifest.py` are updated. `version.py` says 2.6.0.

### Removed
- `gui/window.py`: `DETAIL_PRESETS`, `WORDING_PRESETS`, and the separate Detail and Wording preset menus, replaced by the Audience submenu.

## [2.5.0] - 2026-12-20 - Wording slider, section order, preview, and confirmations

ReadmeBuilder 2.5.0 adds more ways to shape a draft and lets you see it before anything is written. A second 0–200 slider sets the wording, from basic terms to technical terms. It is built like the detail slider: five 40-position voices (Plain, Everyday, Balanced, Technical, Specialist) for ReadmeBuilder's own sentences. Below 100 the draft also gets a "Words used in this README" list, which grows as the slider moves left and only explains words the draft actually uses. Above 100 it gets technical notes on how each fact was found, which grow as the slider moves right. The fourteen sections can now be put in any order as well as left out. Preview builds every file in memory and shows it without writing, and the window asks before a build and says when it has finished.

At the default settings (detail 100, wording 100, every section, standard order) a draft has the same content as in 2.4.0. The Brisart README Standard, the README check, output file names, and existing command-line options are unchanged, and manifest keys are only added. Two behaviours change for existing users: a `--detail` value outside 0–200 or not a whole number now exits with code 2 from argparse instead of 1; and a project with no license of its own inside a Git repository now names the repository root's license instead of saying there is none. Code that imported `detail_text` from `gui/window.py` must use `describe_level` from `documents/guide.py`.

This release adds no dependency, no network access, and no saved settings file: the window's choices last until it is closed. Wording changes only ReadmeBuilder's own sentences; text quoted from a project's files is shown as written.

### Added
- `documents/wording.py`: `VOICES`, `BAND`, `band_of`, `PHRASES` (13 fixed sentences in five voices; each Balanced text is the 2.4.0 wording), `say`, `TERMS` (45 terms, one per rank from 10 to 98), `glossary`, `technical_notes` (21 notes at positions 101, 105, 110, … 200, each written only when the project gives it something to say), `NOTE_THRESHOLDS`, and `describe_level`.
- `documents/preferences.py`: `ReadmeOptions.wording` and `ReadmeOptions.order`, the `ordered` property, `arrange(names)` (the given sections first, the rest in standard order), `MAX_LEVEL`, and `DEFAULT_LEVEL`. `selected` now follows the chosen order.
- `documents/build.py`: `plan_drafts`, which builds every file a run would write and returns `[(path, text), ...]` without writing, and `target_folder`, which says where the main files will go without scanning. `create_drafts` now writes the result of `plan_drafts`.
- `documents/guide.py`: `describe_level`, the line under the detail slider (moved from `gui/window.py`).
- `cli.py`: `--wording 0..200`, `--section-order "A,B,..."`, and `--preview`, which prints the README draft to standard output and the paths it would write to standard error.
- `gui/window.py`: a menu bar (File, Build, Settings, Help); a Sections tab with the section list, Include / Leave Out, Move Up, Move Down, To Top, To Bottom, Include All, Standard Order, and a Position slider; a Detail & Wording tab with both sliders and the line under each; a Preview button and window with one tab per file and **Build These Files…**; a confirmation before a build listing the files and any that will be replaced; a finished message offering to open the folder; Settings options to turn both prompts off and presets for both sliders; Help windows for the README Standard and About. New helpers: `moved`, `section_rows`, `confirm_text`, and `finished_text`.
- `project/scan.py`: `repository_root`, `MAX_PARENT_LEVELS`, and `ProjectScan.license_inherited`. A project with no license file in its own folder uses `LICENSE`, `LICENSE.md`, `LICENSE.txt`, `COPYING`, or `COPYING.txt` from the nearest folder above it that holds `.git`, written as a relative path such as `../../LICENSE.md`.
- Manifest keys: `readme_draft.wording`, `readme_draft.order`, and `traits.license_inherited`. `README_ANALYSIS.md` names the detail and wording levels and the section order, marks an inherited license, and says when the root README's opening was ignored.
- Tests: `tests/test_wording.py` (6) and `tests/test_window.py` (4, using a stand-in tkinter); `tests/test_documents.py` gains section order, preview, and inherited-license tests (26, up from 23); `tests/test_cli.py` gains a test of `--preview`, `--wording`, and `--section-order` (8, up from 7); `tests/test_metadata.py` gains the copied-README test (7, up from 6); `tests/test_guide.py` gains a `describe_level` test (8, up from 7). The suite has 89 tests, up from 73.

### Changed
- `documents/readme.py`: `build_readme` writes the included sections in `options.selected` order, and the contents line follows it. The fixed sentences in Quick Start, Features, Installation, Usage, Project Structure, Testing, License, and the Network row come from `say`. The word list goes at the end of Overview, or before the first section when Overview is left out. The technical notes go at the end of How It Works.
- `documents/analysis.py`: `build_analysis` takes `options`; `documents/collection.py` passes them to every project's analysis.
- `cli.py`: `--detail` is checked by argparse (exit code 2 for a bad value).
- `gui/window.py`: the window opens at 880x780 (at least 700x620); the former README Settings tab is now the Sections and Detail & Wording tabs.
- `run.py`: its Purpose says "Start it with run.py" instead of "This file starts it", because that paragraph becomes the README's Overview.
- Documentation: the root `README.md` is regenerated; `documents/README.md`, `gui/README.md`, `project/README.md`, and `tests/README.md` describe the new files, options, and test counts; the headers of every changed module are updated. `version.py` says 2.5.0.

### Fixed
- `project/metadata.py`: a root `README.md` whose opening paragraph is the same as a folder README's was taken as the project's overview. That is how ReadmeBuilder's own README came to open with the test suite's description. Such an opening is now ignored, `sources["readme_lead"]` names the folder README it matched, and the overview falls back to the package description or the entry point's Purpose.
- `README.md`: it opened with `tests/README.md`'s paragraph, kept the draft comment on its first line, and described itself as "tests/" under Project Structure, so `test_readmebuilder_describes_itself` failed. It is regenerated from the fixed scan.
- `documents/check.py`: in a table, a code span such as `` `Path \| None` `` (a type hint in the code guide, from detail 121 up) was split at the escaped pipe and reported as the missing path `/|`. Escaped pipes are no longer read as paths, and a token containing `|` is never a path. `project/metadata.py`: `readme_lead`'s docstring no longer uses a sample version number, which the check reported as an outdated version once the code guide quoted it.
- Module headers that had drifted: `documents/folders.py` and `documents/guide.py` now name `project/kinds.py`; `project/kinds.py` names its real importers (`documents/folders.py` and `documents/guide.py`, not `documents/purpose.py`); `documents/purpose.py` says only the at-a-glance table and the technical notes use it; `documents/collection.py` names `documents/preferences.py`; and lines over 100 characters are rewrapped.

### Removed
- `gui/window.py`: `detail_text`, replaced by `documents/guide.py`'s `describe_level`.
- `README_ANALYSIS.md` and `README_BUILDER_MANIFEST.json` from the project root: output of an earlier run on this folder, describing 2.4.0.

## [2.4.0] - 2026-12-20 - Detail slider changes how the code guide is written

The detail slider now changes how the code guide is written, as well as how much it shows. Positions 1–200 fall into five 40-position bands. Each band uses its own voice: Tour, Orientation, Task map, Walkthrough, or Reference. Within each band, file roles, line numbers, and docstring summaries are added at fixed positions. The guide shows up to as many findings as the position number. On a project with at least 200 findings, every one of the 201 positions gives a different guide. ReadmeBuilder also identifies file types and the project's purpose more accurately.

The 14-section Brisart README Standard, output file names, manifest layout, the `--detail` and `--exclude-section` options, and the requirement for only Python and its standard library are unchanged. Existing commands still work. The default position is still 100, which now produces a Task map instead of a list of the first 100 findings.

This release does not change the explanation style of sections other than How It Works. It does not read the code of languages other than Python, and it does not inspect a file's contents to identify its type.

### Added

- `documents/guide.py`: `reading_guide(scan, level)`, `findings(scan)`, `VOICES`, and `BAND`. Uses `ast` to list each module's public classes, functions, and methods with their signatures, line numbers, and first docstring sentences. Names that start with an underscore are skipped, and files larger than `MAX_PARSE_BYTES` (400 KB) are not parsed.
- `documents/purpose.py`: `detect_purposes(scan)` returns `Purpose(label, evidence)` items. It can detect a desktop app, command-line tool, web service or HTTP client, data analysis, compiler or language tool, archiver, security tool, database application, game or simulation, documentation generator, low-level tool, library, or test-heavy project. Evidence comes from code outside the tests: imports, words in file names, and file extensions. The README's at-a-glance table now has a **Project type** row.
- `project/kinds.py`: `file_role(path)` identifies a file from its exact name (for example `Dockerfile`, `pyproject.toml`, `conftest.py`, or `__main__.py`), a name prefix, or about 70 extensions. These include BCC source code (`.bcc`), package manifests (`.bccpkg`), test files (`.args`, `.input`, `.expected`, and `.exit`), and `.sha256` checksums.
- `gui/window.py`: `detail_text(level)` and a line under the slider that updates as it moves, showing the current voice and the details it adds.
- Tests: `tests/test_guide.py` (7), `tests/test_kinds.py` (4, covering every table entry through subtests), and `tests/test_purpose.py` (4, covering every rule). The suite now has 73 tests.

### Changed

- `documents/readme.py`: How It Works uses `reading_guide` instead of the former `_evidence`. At positions 40 and below, it leaves out the module table and library lists so the README stays general.
- `documents/folders.py`: `file_summary` falls back to `project/kinds.py` for files without a header or heading, including Python files without a docstring. `FILE_ROLES` has moved to `project/kinds.py`.
- Documentation: the root README's Configuration section includes a table of the voices; README files in `documents/`, `project/`, `tests/`, and `gui/` and the affected Python file headers have been updated. `version.py` now says 2.4.0.

### Removed

- `documents/readme.py`: `_evidence`, replaced by `documents/guide.py`.
- The guide no longer shows the position number, so differences between positions come from the content.

## [2.3.0] - 2026-12-20 - Configurable README sections and evidence detail

- Added a dedicated **README Settings** tab. All fourteen standard sections start enabled, and each can be unchecked; **Restore defaults** resets the selections and detail level. The **Projects** tab retains single- and multi-project selection.
- Added a stepped **0–200** detail slider with major marks every 20, broad to specific. Each integer step allows one more verified code finding in the How It Works section, up to the evidence actually present. Small projects can reach a plateau; no fabricated distinctions.
- Added `documents/preferences.py` with validated `ReadmeOptions`; the CLI exposes `--detail` and repeatable `--exclude-section`. Single and collection builds use the same options, and the manifest records them.
- Improved file-role detection for common data, configuration, scripts, image assets, notebooks, and license/dependency files, based on names and extensions. Added **Where to go next** with discovered entry points, documentation, changelogs, and test commands, and **Where to look in the code** with real modules, classes, functions, imports, and environment variables.
- The Brisart README Standard remains the canonical section list. Customization affects only generated drafts. No internet or third-party dependencies were added. `APP_VERSION` is 2.3.0 in `version.py`.
- Verification: 58 unit tests on Linux/Python 3.12; the real Tk desktop window remains untested here because `_tkinter` is unavailable. New tests exercise settings validation, progressive detail, section omission, manifest metadata, and collection propagation.

## [2.2.0] - 2026-12-20 - The Brisart README Standard, finished drafts, and collection READMEs for several projects

ReadmeBuilder 2.2.0 turns the draft into a README that can be published after a read-through. The layout is now the Brisart README Standard, defined once in the new `documents/standard.py`: fourteen sections instead of twelve, with Quick Start and How It Works added. Every draft opens with a byline that includes the affiliation, a contents line linking every section, and an at-a-glance table, and it fills Quick Start, Features, and How It Works from the scan. For a project whose files document themselves, such as ReadmeBuilder, the draft now has no To do left at all.

Several projects can now be described in one document. Give two or more folders, on the command line or in the window's new folder list, and ReadmeBuilder writes one collection README: an overview table of every project, then each project's full README one heading level down, with the analysis and the manifest combined the same way. The standard itself is printed by `python run.py --standard`, and `docs/README_STANDARD.md` is that output, so the document and the program cannot disagree.

Single-project runs keep their output file names, their `--output-dir` and `--folders` behaviour, and their exit codes. What changes for existing users: the root README check now expects Quick Start and How It Works, so a README that passed in 2.1.2 is reported as missing those two sections; the headings Getting Started, Quick Start, and Quickstart now count for Quick Start instead of Installation, and Architecture for How It Works instead of Project Structure. Code that imported `README_SECTIONS` from `documents/readme.py` must import it from `documents/standard.py`. Manifest keys are only added. This release adds no dependency, no configuration file, and no network access, and Python 3.10 remains the minimum.

### Added

- `documents/standard.py`: `Section`, `PROJECT_SECTIONS` (the fourteen sections with their accepted alternative headings, what belongs in each, and where ReadmeBuilder finds it), `README_SECTIONS`, `FOLDER_SECTIONS`, `COLLECTION_PARTS`, `IDENTITY_BLOCK`, `slug`, and `render_standard`. `documents/readme.py`, `documents/check.py`, and `documents/manifest.py` read the layout from here.
- `documents/collection.py`: `ProjectPart`, `build_collection`, `demote`, and `collection_title`, which join several projects into one README, one analysis, and one manifest of kind `collection` with a `projects` list.
- `documents/build.py`: `create_drafts(roots, output_dir=None, folders=False, title=None)`, the one entry point for the command line and the window, and `create_collection_draft`. A collection is written into the folder the projects share unless an output folder is given; folders with no shared parent and no output folder raise `ValueError`. With `--folders`, each project's folder drafts go into the project, or under `<output folder>/<project folder name>/`, with `-2`, `-3` added to repeated names.
- `cli.py`: several `FOLDER` arguments for a collection, `--title TEXT` for its heading, and `--standard` to print the standard.
- `gui/window.py`: a folder list with **Add Folder**, **Add Every Folder Inside**, **Remove**, and **Clear**, an optional output folder with **Browse**, and an optional collection title. The window now has the command line's `--output-dir`.
- `project/files.py`: `subfolders(folder)`, the folders directly inside one that a scan would enter, for **Add Every Folder Inside**.
- `documents/readme.py`: the Quick Start and How It Works sections, the at-a-glance table, the contents line, `brief` (summaries short enough for a table cell), `plural`, `NETWORK_MODULES` for the offline line, and `DraftReadme.derived`, the sections written from the scan.
- `project/metadata.py`: `affiliation`, `repository_url`, and `changelog_recent` on `ProjectMetadata`, read from `AFFILIATION` and `REPOSITORY_URL` in `version.py`, the Repository, Source, or Homepage URL in pyproject.toml, and `repository` in package.json; `changelog_entries(text, limit)`. `project/python_code.py`: `AFFILIATION`, `REPOSITORY_NAME`, and `REPOSITORY_URL` in `IDENTITY_NAMES`, and `PythonSummary.app_imports`.
- Manifest keys: `kind` (`project`), `metadata.affiliation`, `metadata.repository_url`, `metadata.changelog_recent`, and `readme_draft.derived`. `README_ANALYSIS.md` lists affiliation and repository under Project Facts and names the sections written from the scan.
- `docs/README_STANDARD.md`, regenerated from `render_standard()`.
- Tests: 54, up from 45. `tests/test_documents.py` has 19 (up from 13): the standard document matching the program, a fully documented project getting a draft with no To do, a missing license stated rather than marked, and three collection tests. `tests/test_cli.py` has 7 (up from 5): a collection with `--title`, and `--standard`. `tests/test_files.py` has 8 (up from 7): `subfolders`. `tests/test_metadata.py` (6) and `tests/test_python_code.py` (14) are unchanged in number; the metadata tests now also cover affiliation, repository, and recent changelog entries.

### Changed

- `documents/readme.py`: `build_readme` writes the fourteen sections. Features lists what the scan can see, an offline line when no non-test module imports a network module, and one line per top-level folder from its README or its first module, and is marked To do only when fewer than three lines were found. Requirements names tkinter when the project has a window. Testing adds a table of test files. Version History lists up to five recent changelog entries. Author adds the affiliation and repository. A project without a license file is told so instead of getting a To do. Long summaries in tables are shortened with `brief`.
- The draft's opening comment says to review the draft, fill in any To do, and save it as README.md.
- `documents/folders.py`: `folder_summary` takes `counts=False` to return nothing when a folder has no README lead, and `_links` is now the public `module_links`, used by How It Works.
- `documents/check.py` and `documents/manifest.py`: `README_SECTIONS` comes from `documents/standard.py`.
- `README.md`: rewritten in the fourteen-section standard, with the window's controls, the collection command line, and how the modules fit together. `docs/README.md`, `documents/README.md`, `gui/README.md`, `project/README.md`, and `tests/README.md` describe the new files, functions, and test counts.
- Module headers: `run.py`, `cli.py`, `version.py`, `documents/analysis.py`, `documents/build.py`, `documents/check.py`, `documents/folders.py`, `documents/manifest.py`, `documents/markdown.py`, `documents/readme.py`, `gui/window.py`, `project/files.py`, `project/metadata.py`, `project/python_code.py`, `project/scan.py`, and every test file describe the new behaviour and list their new importers. `run.py`'s Known limitations no longer says that Features always needs a person.
- `version.py`: `APP_VERSION` is `2.2.0`.

### Fixed

- `project/metadata.py`: `test_files` counted every file under `tests/`, so a shared helper such as `tests/support.py` made ReadmeBuilder report 45 tests in 6 files. It now counts the files that hold at least one test.
- `README.md` was again a copy of a folder README (`project/README.md`), and `docs/README_STANDARD.md` was missing. Both are restored; the standard is now written by the program.

### Removed

- `README_SECTIONS` from `documents/readme.py`; it is in `documents/standard.py`.
- The To do under License when a project has no license file, and the To do under Features when the scan finds at least three features.

### Verification

Run on Linux with Python 3.12: `python -m unittest discover -s tests` ran 54 tests, OK, and `python -m pytest` passed the same 54. ReadmeBuilder run on itself reported no problems in any of its six README.md files and no To do in its draft. The window's wiring was exercised with a stand-in tkinter module: **Add Every Folder Inside** on a folder of two projects followed by **Build README Draft** wrote a collection README into that folder. Every module named in a Communication / relationships section matches the imports in the code. Not run: Windows, macOS, Python 3.10 and 3.11, and the real desktop window, which has no automated test and was not opened, because this machine's Python has no tkinter.

## [2.1.2] - 2026-12-20 - Root README restored and every module header reviewed

ReadmeBuilder 2.1.2 is a documentation release. The root `README.md` had been replaced by a copy of `tests/README.md`, so the first file a reader opens described the test folder instead of the program. It is the project README again, in the twelve-section standard layout, and now opens its Usage section with a quick start for the window. Every Python file's six-section header was reviewed once more: the public functions each module offers are named with what they return, behaviour the headers left unstated is described, and paragraphs that had been wrapped unevenly are rewrapped to 100 characters.

Program behaviour is unchanged. Output file names, command-line options, the window, manifest keys and values other than `version`, and the draft's layout are the same as in 2.1.1, and nothing needs to be migrated. Python 3.10 remains the minimum, and this release adds no dependency, no configuration file, and no network access.

### Added

- `tests/test_documents.py`: `test_readmebuilder_describes_itself` now also requires the root `README.md` to start with `# ReadmeBuilder` and to have every standard section, so a folder README copied over the project README fails the suite. Still 45 tests; no test was added or removed.
- `README.md`: a Quick start under Usage (open `run.py`, choose the folder, build, finish the draft), a note that `--output-dir` keeps drafts out of the project being described, and a Known Limitations entry that the window always writes into the project folder.

### Changed

- `README.md`: restored as the project README, written for someone opening the program for the first time. The overview says what the program does in plain terms and points to `run.py`; Usage has a numbered quick start for the window and a table of the files a run writes; Requirements says where tkinter comes from; Known Limitations says what closing the window during a build leaves behind. The Project Structure section says every folder has its own README and every Python file a six-section header, and the Configuration section names `project/files.py` for the exclusions and `version.py` for the output names.
- Module headers now name each module's entry points and their results: `build_analysis` (`documents/analysis.py`), `check_readmes` and `ReadmeCheck.clean` (`documents/check.py`), `build_manifest` and how `documents/build.py` serialises it (`documents/manifest.py`), `build_readme`, `DraftReadme`, and `command` (`documents/readme.py`), `list_project` and `ProjectFiles` (`project/files.py`), `read_metadata` (`project/metadata.py`), `analyze_python` and `analyze_module` (`project/python_code.py`), `scan_project` (`project/scan.py`), and `run_tool` (`tests/test_cli.py`).
- `run.py`: the header names `sys` among its imports, states that nothing imports it, says that opening it from a file manager without arguments opens the window, and introduces its Examples with the folder they run from, like every other header.
- `cli.py`: Known limitations says nothing is printed until every file has been written.
- `documents/analysis.py`: the header describes the attribution line at the end of the page.
- `documents/readme.py`: Edge cases says the draft's byline gives the version number found, even for a project whose own README links to `version.py`.
- `gui/window.py`: Edge cases says the window always writes into the project folder; its wrapping is evened out.
- `tests/test_python_code.py`: Purpose is rewritten as separate sentences instead of one run-on list.
- `tests/test_documents.py`: Purpose describes the new root README checks.
- `version.py`: `APP_VERSION` is `2.1.2`.

### Fixed

- `README.md` described `tests/` instead of ReadmeBuilder. The self-description test failed on it (`support.py`, `test_cli.py`, and the other test file names were reported as paths that do not exist from the root), and now passes.

### Removed

- `README_DRAFT.md`, `README_ANALYSIS.md`, and `README_BUILDER_MANIFEST.json` from the project root, again. They were written by a run of 2.1.0 on this folder and still described that version.

### Verification

Run on Linux with Python 3.12: `python -m unittest discover -s tests` ran 45 tests, OK, and `python -m pytest` passed the same 45. Every non-test header still has its six sections in order with no line over 100 characters, and every module named in a Communication / relationships section matches the imports in the code. A run of ReadmeBuilder on itself with `--folders` and `--output-dir` reported no problems in any of the six README.md files. Not run: Windows, macOS, Python 3.10 and 3.11, and the desktop window, which has no automated test and was not opened.

## [2.1.1] - 2026-12-20 - Documentation pass, a README for every folder, one source for the version, and the byline no longer read as the overview

ReadmeBuilder 2.1.1 is a documentation release with one correction. Every Python file's six-section header was checked against the code beneath it and corrected where it had drifted: import and imported-by lists now match the real imports, constants and functions the headers left out are named, a test-counting rule that described the wrong behaviour is restated, and history that belonged in this changelog is gone from the headers. Every test file's example now runs the suite with the standard library's unittest, which needs nothing installed. ReadmeBuilder now has its own README.md in the standard layout, and docs/, documents/, gui/, project/, and tests/ each have a README.md that describes only that folder.

`version.py` is now the only place the version is written. Code and tests import `APP_VERSION`, and README.md links to `version.py` in its byline and under Version History instead of repeating the number. The identity block of `version.py` (`APP_NAME`, `APP_VERSION`, `AUTHOR`, `AFFILIATION`, `REPOSITORY_NAME`, `REPOSITORY_URL`) is the Brisart Research Archive baseline, documented in `docs/README_STANDARD.md`, and the repository constants now name the archive's repository, github.com/JasonBrisart/BrisartResearchArchive.

Writing the root README in the standard layout exposed a defect: the line under the title that the standard layout prescribes, such as `Version 1.4.0 · Jane Doe`, was read as the README's opening paragraph. A README that followed ReadmeBuilder's own layout therefore had its byline taken as the project's overview in the next draft. The byline is now skipped.

Output file names, command-line options, manifest keys, and the draft's layout are unchanged. Two manifest values change: `repository_name` is now `github.com/JasonBrisart/BrisartResearchArchive` instead of `BrisartDevTools`, and `repository_url` is now `https://github.com/JasonBrisart/BrisartResearchArchive`. A tool that compares those values with the old repository must be updated; nothing else needs to be migrated. Python 3.10 remains the minimum, and this release adds no dependency, no configuration file, and no network access.

### Added

- `README.md` in the project root, in the twelve-section standard layout: what ReadmeBuilder does, its requirements, every command-line option, the project structure, how to run the tests, and its known limitations.
- `README.md` in `docs/`, `documents/`, `gui/`, `project/`, and `tests/`, each in the folder layout from `docs/README_STANDARD.md`: what the folder holds and why, one row per file, what it uses and what uses it, and the tests that exercise it.
- `tests/test_documents.py`: the self-description test now also requires every README.md ReadmeBuilder ships to mention no path that does not exist, no version other than the current one, and no To do marker, so the folder READMEs cannot go stale unnoticed.
- `docs/README_STANDARD.md`: a section on the identity file, listing the six constants every Brisart Research Archive `version.py` starts with, in order, and the values of `AFFILIATION`, `REPOSITORY_NAME`, and `REPOSITORY_URL`. The byline description now allows a link to the version file in place of the number.
- `tests/test_metadata.py`: `test_readme_title_and_lead` checks that a standard byline is skipped, whether it gives a version number or links to `version.py`, and that an opening sentence beginning with the word Version is not. Still 45 tests; no test was added or removed.

### Changed

- Module headers. `project/files.py`, `project/scan.py`, `project/metadata.py`, `project/python_code.py`, `documents/readme.py`, `documents/folders.py`, `documents/build.py`, `documents/markdown.py`, `documents/check.py`, `documents/analysis.py`, `cli.py`, `gui/window.py`, and `version.py` list their real importers, including `documents/manifest.py` for the exclusion lists and the test files. The headers now name `is_excluded_file`, `read_text`, `readme_title`, `changelog_latest`, `cell`, `atomic_write`, `build_parser`, `run_gui`, and `open_folder`. `project/scan.py` lists the five modules in `documents/` that use `ProjectScan` instead of saying every module there does (`documents/markdown.py` does not), and says a missing description becomes a To do. `documents/readme.py` says Usage shows one Examples section, the entry point's or else that of the first module declaring options. `documents/folders.py` says a folder's own README.md is left out of its Contents. `project/metadata.py` points to `ProjectScan.description_and_source` in `project/scan.py` for the overview's sources. `project/files.py` gives the tree limit as 500 entries below the root line.
- `run.py`: its Windows example shows single backslashes, as a reader would type them, and the header states that an old Python stops with a message before anything else is imported.
- `documents/manifest.py`: Edge cases states the compatibility rule (keys are only added, a key keeps its meaning, a value not found is null) instead of listing which release added which key; this changelog keeps that history.
- `tests/test_python_code.py`: its Purpose describes the strings-are-not-signals rule without the history of the defect behind it.
- Test file examples use `python -m unittest discover -s tests -p <file> -v`, and each header says the file runs under unittest, or under pytest when it is installed. `tests/support.py` shows how a test uses `ProjectCase`.
- `tests/test_cli.py` and `tests/test_documents.py` compare the reported version with `version.APP_VERSION` instead of a written-out version number, so a release changes the version in one place. `tests/test_documents.py` compares the manifest's `repository_name` and `repository_url` with `version.py` the same way. Sample version numbers in test data and in the `project/metadata.py` header no longer use ReadmeBuilder's own version.
- `README.md`: the byline is ``Version [`version.py`](version.py) · Jason Brisart``, Version History names `APP_VERSION` in `version.py` and `python run.py --version`, and Author names the repository constants. The `version.py` row of Project Structure says it is the only place the identity is written.
- `documents/manifest.py`: the header says `repository_name` and `repository_url` come from `version.py` and name the archive's repository.
- Header lines are wrapped to 100 characters.
- `version.py`: `APP_VERSION` is `2.1.1`. `REPOSITORY_NAME` is `github.com/JasonBrisart/BrisartResearchArchive` (was `BrisartDevTools`) and `REPOSITORY_URL` is `https://github.com/JasonBrisart/BrisartResearchArchive` (was `https://github.com/JasonBrisart/BrisartDevTools`). The header describes the archive-wide identity block, names every importer, and explains why each value must stay a plain string literal.

### Fixed

- `project/metadata.py`: `readme_lead()` skipped headings, quotes, badges, lists, and tables, but not the byline the standard layout puts under the title, so an existing README in that layout gave its byline as the overview. A new `BYLINE` pattern (`Version` and one word, alone or followed by ` · ` and more) is skipped. `documents/check.py` uses the same function, so a root README whose only text before the first section is a byline is now reported as missing its Overview. A byline that gives only the author, with no version, still cannot be told from an opening sentence; this is recorded under the module's Known limitations.
- `tests/support.py`: the example in its header wrote `\n` inside an ordinary docstring, so the example showed a line break in the middle of a string literal. It now shows `\n` as written.
- `project/python_code.py`: the header said tests are functions named `test_*` at the top level or in a class. The code counts every function whose name starts with `test`, at any depth and async included, and only in test files (`is_test_path`). The header now says so; the behaviour is unchanged.

### Removed

- `README_DRAFT.md`, `README_ANALYSIS.md`, and `README_BUILDER_MANIFEST.json` from the project root. They were output of an earlier run of ReadmeBuilder on itself, described version 2.1.0, and are written again by `python run.py . --output-dir <folder>`.

### Verification

Run on Linux with Python 3.12: `python -m unittest discover -s tests` ran 45 tests, OK, and `python -m pytest` passed the same 45. Every Examples section in a non-test header that is Python code was run against a copy of this folder and completed. A run of ReadmeBuilder on itself with `--folders` reported no problems in any of the six README.md files, took the overview from README.md past the linked byline, reported the repository constants above in its manifest, and left only Features and License marked To do in its draft. No `.py` or README.md file other than `version.py` contains `2.1.1`. Not run: Windows, macOS, Python 3.10 and 3.11, and the desktop window, which has no automated test and was not opened.

## [2.1.0] - 2026-12-20 - Standard README layout, folder drafts, and README checks

ReadmeBuilder 2.1.0 turns the draft into a standard README. Every project draft now has the same twelve sections in the same order: Overview, Features, Requirements, Installation, Usage, Configuration, Project Structure, Testing, Known Limitations, Version History, Author, and License. Each section is filled from what the project's files already say: the name, version, and author constants; the module headers' Purpose, Examples, and Known limitations sections; the argparse options and their help text; the environment variables read; the required Python version; the test suite; and the changelog. A section the scan cannot fill is marked `> **To do:**` with a note on what belongs there. A fact that is genuinely absent, such as having no tests, is stated instead of marked.

Two capabilities are new. `--folders` (or the matching check box in the window) writes a `README_DRAFT.md` into every folder. Each folder draft describes only that folder: its contents, what its code uses, what uses it, and which tests exercise it. Every run also checks the README.md files the project already has, and reports missing standard sections, paths that no longer exist, version numbers that differ from the current version, and To do markers left unfilled. The layout and the check rules are documented in `docs/README_STANDARD.md`.

Output file names, the command-line arguments from 2.0.0, and every manifest key from 2.0.0 are unchanged; the manifest only gains keys. The draft no longer describes itself as GitHub-facing or assumes a hosting service, and nothing is fetched or run from the scanned project. Python 3.10 remains the minimum. On 3.10, pyproject.toml counts as an install file but its fields are not read, because `tomllib` arrived in 3.11. This release adds no configuration file and no network access.

### Added

- `project/metadata.py`: `read_metadata` and `ProjectMetadata`, covering the project's own name, version, author, and description, from identity constants (with a root `version.py` first), then `pyproject.toml`, then `package.json`; the name can also come from the existing README's title. It also finds the required Python version, the install file, the test command (`python -m pytest` when any test imports pytest, otherwise `python -m unittest discover -s tests`), the changelog in the root or `docs/` with its latest entry, the existing README's opening paragraph, and npm scripts. Each fact records its source in `sources`.
- `documents/folders.py`: `folder_readmes`, which writes one draft per folder with Contents, How It Connects, and Tests sections. Connections are read from import statements and matched to the project's own `.py` files by dotted name. `file_summary` and `folder_summary` are shared with the project draft's structure table.
- `documents/check.py`: `check_readmes` and `ReadmeCheck`, which check every README.md for missing sections (root README only, with accepted alternative headings), code-span and link paths that do not exist, `v1.2.3` and `version 1.2.3` mentions that differ from the current version, and leftover To do markers. Fenced code, URLs, placeholders, options, and paths outside the project are ignored.
- `project/python_code.py`: each `ModuleInfo` now carries `sections` (every header section with its line breaks and indentation), `options` (`Option` objects from literal `add_argument` calls, with help text), `env_vars`, `python_requires`, `identity`, `test_count`, `imported_modules` (dotted names), `uses_pytest`, and `uses_unittest`. New helpers: `statements`, `paragraphs`, `as_paragraph`, and `first_sentence`.
- `documents/markdown.py`: `table` (pipe-escaped cells), `todo` and `TODO_MARKER`, and `section_blocks`, which turns a header's Examples section into prose and fenced code labelled `bash` or `python`.
- `cli.py`: the `--folders` option, and help text for `--version`. `gui/window.py`: an **Also write a README draft for every folder** check box.
- `README_ANALYSIS.md`: Project Facts (each fact with its source), README Draft (the sections still marked To do and the folder drafts written), README Check (one subsection per README.md), and Command-Line Options sections, plus environment variables and per-module test counts.
- `README_BUILDER_MANIFEST.json`: new keys `description_source`, `metadata`, `readme_draft`, `readme_check`, and `folder_drafts`, plus `options`, `env_vars`, and each module's `test_count` under `python_analysis`.
- `docs/README_STANDARD.md`: the standard layout, the folder layout, the To do convention, and the check rules, written for anyone who writes a README by hand.
- Tests: 45 tests, up from 30. `tests/test_metadata.py` is new (6 tests), `tests/test_python_code.py` has 14 (up from 11), `tests/test_documents.py` 13 (up from 8), `tests/test_cli.py` 5 (up from 4), and `tests/test_files.py` 7 (unchanged). The self-description test now runs with folder drafts and checks the name, version, and To do sections that ReadmeBuilder reports for itself.

### Changed

- `documents/readme.py`: `build_readme` returns `DraftReadme` (the text and the To do sections) and writes the twelve standard sections listed in `README_SECTIONS`. Requirements gives the detected Python version (such as Python 3.10 or newer) instead of always saying Python 3. Usage adds the options table and the entry point's examples. Project Structure adds a table of root files and top-level folders above the tree. Testing gives the command and the test count. Features counts test functions instead of test files.
- `project/scan.py`: `ProjectScan` holds `metadata`. The project name prefers the project's own name over the folder name. The description now comes first from the existing README.md's opening paragraph, then from the package description, then from the entry point's Purpose; `description_and_source` reports which.
- `project/python_code.py`: `describe_docstring` returns `(summary, purpose, sections)`. A summary may end with a colon without gaining a period.
- `documents/build.py`: `create_readme_draft(root, output_dir=None, folders=False)` returns every path written: the three main files first, then the folder drafts. With `--output-dir`, folder drafts recreate the project's layout under the output folder, so the project itself is not touched. The existing README files are checked before anything is written.
- `documents/analysis.py` and `documents/manifest.py`: take the draft, the check results, and the folder-draft paths along with the scan.
- `run.py`: its Purpose, Known limitations, and Examples now describe the product, because the draft's Overview, Known Limitations, and Usage sections are taken from the entry point.
- The draft's opening comment says to fill in every To do and then save the draft as README.md.

### Fixed

- `documents/manifest.py`: the module documentation said `repository_name` and `repository_url` were no longer written, but 2.0.0 writes them. The documentation now says what they are: where ReadmeBuilder itself is kept, shown only in the manifest.
- `documents/readme.py`: the module documentation described the draft as GitHub-facing and said GitHub hides its opening comment. It now describes a README for any destination.

### Removed

- The `features` and `requirements` functions in `documents/readme.py`, replaced by the section builders behind `build_readme`.
- The sentence "Run from the project folder; ..." under Usage, replaced by the run command, the window note, the options table, and the examples.
- The 1.0.0 comparisons in the documentation of `cli.py` and `gui/window.py`. The changelog keeps that history.

## [2.0.0] - 2026-12-19 - Rebuilt around one scan and the Python syntax tree

ReadmeBuilder 2.0.0 is a rebuild of 1.0.0. It still writes the same three files under the same names, `README_DRAFT.md`, `README_ANALYSIS.md`, and `README_BUILDER_MANIFEST.json`, into the project folder, and it still never changes a project's own `README.md`. Everything behind those files was rewritten: the project is scanned once instead of once per document, every Python signal now comes from the syntax tree rather than from searching the text, and each file is written atomically.

The visible effect is a more accurate draft. Version 1.0.0 reported its own `analysis.py` as the project's entry point because that file contains the words `sys.argv`, `tkinter`, and `__main__` in strings. Version 2.0.0 reports `readme_builder.py` for the same project, and takes the README description from the entry point's own module documentation instead of generic wording.

The source layout changed from six flat modules to `run.py`, `cli.py`, and `version.py` at the root, with `project/` for scanning and Python analysis, `documents/` for the three generated files, `gui/` for the window, and `tests/` for the test suite. Start the tool with `python run.py` instead of `python readme_builder.py`. The command line and the window behave as before: a folder argument writes the files, and no argument opens the window.

The manifest format changed. The top-level keys from 1.0.0 remain, but the `traits` object and the `python_analysis` object use new keys, listed under Changed. Tools that read those two objects from 1.0.0 manifests need updating. Python 3.10 or newer is now required. This release adds no configurable settings, no new output files, and no network access.

### Added

- `cli.py`: `--output-dir DIR` writes the three files to another existing folder instead of the project folder; `--version` prints `ReadmeBuilder v2.0.0`; `--help` lists the options.
- `gui/window.py`: an **Open Output Folder** button after a successful build, and text that rewraps when the window is resized.
- `README_BUILDER_MANIFEST.json`: new top-level keys `affiliation`, `entry_point`, `description`, and `skipped` (symbolic links, unreadable folders, and whether the tree was truncated). `python_analysis.modules_not_analyzed` counts Python files beyond the 400-file analysis limit.
- `README_ANALYSIS.md`: a **Not Analyzed** section listing each Python file that was too large, unreadable, unparsable, or nested too deeply, with the reason.
- `README_DRAFT.md`: a `python run.py --help` hint when the entry point has a command line, and a License section that names the license file or says that none was found.
- Tests: 30 tests in `tests/test_files.py`, `tests/test_python_code.py`, `tests/test_documents.py`, and `tests/test_cli.py`, covering the scanner, the syntax-tree analysis, all three documents, atomic writes, and the command line run as a separate process. One test runs ReadmeBuilder on its own folder and checks that it reports `run.py` as the entry point, a window, a command line, and no third-party imports.

### Changed

- `project/python_code.py`: classes, functions, imports, `if __name__ == "__main__":` blocks (in either operand order), `sys.argv`, `argparse`, and `tkinter` are read from the syntax tree. Words in strings and comments no longer count. Only top-level classes and functions are listed, now including `async def` functions.
- `project/python_code.py`: entry points exclude test files and are ranked by main block, conventional name (`run.py`, `main.py`, `app.py`, and similar), and folder depth. A main block alone no longer makes a project count as having a command line; that requires `argparse` or `sys.argv`.
- `project/python_code.py`: standard-library imports are recognized with Python's own `sys.stdlib_module_names` instead of the approximate list `PYTHON_STDLIB_APPROX`. Relative imports and the project's own modules are counted as internal.
- `project/python_code.py`: module summaries come from the Purpose section of six-section headers, or the first paragraph of other docstrings. A Purpose shorter than five words falls back to the first substantive paragraph outside the other header sections.
- `project/scan.py`: one `ProjectScan` is built per run and shared by all three documents. Version 1.0.0 repeated the analysis for each document.
- `project/files.py`: the walk uses an explicit stack instead of recursion and does not follow symbolic links; a test walks 1,100 nested folders. Unreadable folders are marked in the tree and counted in the manifest's `skipped` object.
- `project/files.py`: exclusions now also cover `.hg`, `.svn`, `.ruff_cache`, `.tox`, and `PROJECT_CONTEXT_EXPORTS` folders; `.netrc`, `_netrc`, `.npmrc`, `.pypirc`, `.pgpass`, `.git-credentials`, and `.htpasswd` files; and `.ppk`, `.kdbx`, `.pyc`, and `.pyo` files. Exclusions from 1.0.0 are unchanged.
- `documents/markdown.py`: code spans and code fences are made longer than any run of backticks in the text, so a file name containing backticks can no longer break the project tree in `README_DRAFT.md`.
- `documents/build.py`: each file is written to a hidden `.readmebuilder-*.tmp` file in the same folder and moved into place with `os.replace`, so an interrupted write never leaves half a file. All three documents are built before the first one is written, so a failed scan writes nothing. The three replacements are still sequential, so a write failure can leave earlier files from the same run updated.
- `gui/window.py`: the build runs on a background thread, so the window stays responsive while a large project is scanned. Errors are shown in the window and a dialog.
- The `created` timestamp is local time on a 12-hour clock with the zone name, such as `2026-12-19 08:06:11 PM EST`. On Windows the zone usually appears as its full name, such as `Eastern Standard Time`.
- Manifest `traits`: `has_window`, `has_command_line`, `has_readme`, `has_requirements_file`, `has_pyproject`, `has_package_json`, `license_file`, `version_file`, and `project_type`. The 1.0.0 keys `uses_python`, `uses_json`, `uses_csv`, `uses_markdown`, `uses_web_files`, `has_gui_signals`, `has_cli_signals`, and `has_license` are no longer written; `extension_counts` carries the file-type information.
- Manifest `python_analysis`: `modules_analyzed`, `modules_not_analyzed`, `standard_library_imports`, `internal_imports`, `possible_external_imports`, `entry_points`, and `modules`. Each module records `path`, `summary`, `classes`, `functions`, `has_main_block`, `uses_argparse`, `uses_sys_argv`, `uses_tkinter`, and `error`. The 1.0.0 keys `python_files_scanned`, `all_imports`, `entrypoints`, `module_summaries`, and the project-wide `uses_*` and `has_main_guard` flags are no longer written.

### Fixed

- The entry point was chosen by searching source text, so a file that mentions `__main__` or `sys.argv` in a string could be reported as the entry point. In ReadmeBuilder's own folder, 1.0.0 reported `analysis.py`.
- A missing project folder, or a file given in place of one, printed a Python traceback on the command line. It now prints `Error: ...` to standard error and exits with code 1.
- The window froze while a build ran because the scan ran on the window's own thread.
- A file name containing backticks could close the Markdown fence around the project tree early.

### Removed

- `readme_builder.py`, `constants.py`, `filesystem.py`, `analysis.py`, `generators.py`, and `gui.py`. Their responsibilities moved to `run.py`, `cli.py`, `version.py`, `project/`, `documents/`, and `gui/window.py`.
- `tests/test_project_scan_boundaries.py`, replaced by the four test files listed under Added.
- `PYTHON_STDLIB_APPROX`, replaced by `sys.stdlib_module_names`.
