<!-- Written by ReadmeBuilder v3.6.0 on 2026-12-22 08:09:32 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# ReadmeBuilder

6 projects

**Contents:** [Overview](#overview) · [ReadmeBuilder](#readmebuilder) · [docs/](#docs) · [documents/](#documents) · [gui/](#gui) · [project/](#project) · [tests/](#tests)

## Overview

This collection holds 6 projects: ReadmeBuilder, docs/, documents/, gui/, project/, tests/. Each one is described below in the same sections, in the same order, so they can be read and compared side by side.

| Project | Version | What it is | Start with |
|---|---|---|---|
| [ReadmeBuilder](#readmebuilder) | `3.6.0` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. | `python run.py` |
| [docs/](#docs) |  | The documents about ReadmeBuilder that are not tied to a single source file. | none |
| [documents/](#documents) |  | The writing half of ReadmeBuilder. | none |
| [gui/](#gui) |  | The desktop window. | none |
| [project/](#project) |  | The scanning half of ReadmeBuilder. | none |
| [tests/](#tests) |  | The automated test suite. | none |

## ReadmeBuilder

Version 3.6.0 · Jason Brisart · Brisart Research Archive

### Overview

ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. It reads the code the way Python does, takes the project's name, version, author, purpose, options, examples, tests, and limitations from what the files already say, and lays them out in the Brisart README Standard: the same fourteen sections every time, from Overview and Quick Start to How It Works and License. Several projects can be described in one collection README. It also checks the README files a project already has and can draft one for every folder. Start it with run.py: with project folders it runs from the command line, and without them it opens the desktop window.

| At a glance |  |
|---|---|
| Version | 3.6.0 |
| Python | 3.10 or newer |
| Dependencies | standard library only |
| Project type | Desktop application, Command-line tool, Archiving, backup, or packaging, Documentation generator |
| Interface | desktop window and command line |
| Network | none imported by name in non-test code |
| Tests | 152 tests in 16 files |
| License | ../../LICENSE.md |

### Quick Start

1. Install Python 3.10 or newer.
2. Get the code from https://github.com/JasonBrisart/BrisartResearchArchive and open the `95_Tooling/ReadmeBuilder` folder.
3. No packages to install: every import in non-test code resolves to sys.stdlib_module_names or the project itself.
4. Run `python run.py`: argv empty opens the Tk window; otherwise the arguments are parsed and it runs headless (see Usage).
5. Run the test suite: `python -m unittest discover -s tests` (exit status 0 on success).

### Features

- Write a README for every folder, describing only that folder (`--folders`)
- Write README.md, ready to publish, instead of the draft, analysis, and manifest (`--publish`)
- Leave out files and folders the project's .gitignore rules ignore (`--gitignore`)
- Treat each FOLDER as a place to search: use every project found inside it (`--discover`)
- Check existing README.md files without writing (`--check`)
- Print how the draft differs from the existing README.md and write nothing (`--diff`)
- Print the README draft and the paths it would write, and write nothing (`--preview`)
- Save these settings to .readmebuilder.json in the first project folder (`--save-settings`)
- Print the Brisart README Standard (`--standard`)

### Requirements

- Python 3.10 or newer
- No third-party packages
- tkinter, for the desktop window; the command line works without it

### Installation

No installation step: no requirements file, no pyproject.toml, and no third-party imports were found. Run it in place.

### Usage

```bash
python run.py
```

Opens the window when run without arguments.

Examples:

From the folder containing run.py:

```bash
python run.py
python run.py "C:\Path\To\Project"
python run.py "/path/to/project" --output-dir "/path/to/drafts"
python run.py "/path/to/project" --folders
python run.py "/path/to/project" --diff
python run.py "/path/to/archive" --discover --check --json
python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"
```

Command-line options:

| Option | What it does |
|---|---|
| `folders` | Project folders. One writes its README; several write one collection README. None opens the window. |
| `--output-dir` | Write the files here instead of into the project folder. |
| `--folders` | Also write a README for every folder, describing only that folder (README_DRAFT.md, or README.md with --publish). |
| `--publish` | Write README.md, ready to publish, instead of the draft, analysis, and manifest. |
| `--overwrite-readme` | With --publish, replace README.md files that already exist without asking. |
| `--folder-artifacts` | With --publish --folders, also write the draft, analysis, and manifest beside every README.md. |
| `--title` | Heading of a collection README. Default: the shared folder's name. |
| `--audience` | Set detail and wording together for a reader: newcomer (20/20), user (60/60), standard (100/100), contributor (140/140), or maintainer (200/200). Default standard. |
| `--detail` | How specific the code guide is, 0 broad to 200 specific; overrides --audience. |
| `--wording` | How technical the wording is, 0 plain to 200 technical; overrides --audience. |
| `--exclude-section` | Omit a standard section (repeatable). |
| `--section-order` | Comma-separated sections to put first, in this order; the rest follow in standard order. |
| `--template` | Lay the README draft out in this Markdown template ({{title}}, {{section: Usage}}, {{sections}}, ...). |
| `--gitignore` | Leave out files and folders the project's .gitignore rules ignore. |
| `--discover` | Treat each FOLDER as a place to search: use every project found inside it. |
| `--check` | Check existing README.md files without writing; exit 1 if missing or stale. |
| `--json` | With --check, print the results as one JSON object instead of text. |
| `--diff` | Print how the draft differs from the existing README.md and write nothing; exit 1 if they differ. |
| `--preview` | Print the README draft and the paths it would write, and write nothing. |
| `--save-settings` | Save these settings to .readmebuilder.json in the first project folder, then exit. |
| `--no-settings` | Ignore a saved .readmebuilder.json. |
| `--standard` | Print the Brisart README Standard and exit. |
| `--version` | Print the name and version, then exit. |

<!-- readmebuilder:keep publish -->
**Drafts or README.md.** From the command line, ReadmeBuilder writes three files for you to review: `README_DRAFT.md`, `README_ANALYSIS.md` (where each part came from), and `README_BUILDER_MANIFEST.json`. Add `--publish` to write `README.md` itself instead, and nothing else. The window writes `README.md` unless you choose **Drafts to review first**.

Add `--folders` (in the window, **Also write a README for every folder**) to give every folder its own README as well, and `--folder-artifacts` (**Keep the draft, analysis, and manifest beside every README.md**) to keep the three review files next to each one.

An existing `README.md` is never replaced without a Yes. The window always asks; the command line asks when you run it yourself, and in a script it stops and writes nothing unless you add `--overwrite-readme`. Run `--preview` first to see exactly what would be written.

If writing fails or is interrupted, every file is put back as it was: a failure is undone straight away, and a run cut off by a crash or power loss is finished or undone the next time ReadmeBuilder writes into the same folder.
<!-- readmebuilder:end -->

<!-- readmebuilder:keep ci -->
**Keeping it current.** `python run.py . --check` checks existing READMEs without writing anything and exits 1 when a root README is missing or any README is stale, including facts the code no longer matches (test counts, the options table, the required Python version), so it can run in CI. Add `--json` for one machine-readable object, or `--discover` to check every project inside a monorepo. Before regenerating, `python run.py . --diff` shows what would change.

Hand-written text survives regeneration when it is wrapped in `<!-- readmebuilder:keep -->` and `<!-- readmebuilder:end -->` lines, as this paragraph is. Settings saved with `--save-settings` live in `.readmebuilder.json` and are used on every run until `--no-settings` or an explicit flag overrides them.
<!-- readmebuilder:end -->

### Configuration

Settings files the code names: `.readmebuilder.json` (`SETTINGS_FILENAME` in `version.py`). The file is in the project folder only once it has been written.

### Project Structure

| Path | What it is |
|---|---|
| `docs/` | The documents about ReadmeBuilder that are not tied to a single source file. |
| `documents/` | The writing half of ReadmeBuilder. |
| `gui/` | The desktop window. |
| `project/` | The scanning half of ReadmeBuilder. |
| `tests/` | The automated test suite. |
| `cli.py` | Runs ReadmeBuilder from the command line. |
| `README.md` | This README. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files. |
| `version.py` | Is the one place where ReadmeBuilder's identity and version are written. |

```text
ReadmeBuilder/
├── docs/
│   ├── CHANGELOG.md
│   ├── README.md
│   └── README_STANDARD.md
├── documents/
│   ├── analysis.py
│   ├── build.py
│   ├── check.py
│   ├── collection.py
│   ├── folders.py
│   ├── guide.py
│   ├── keep.py
│   ├── manifest.py
│   ├── markdown.py
│   ├── preferences.py
│   ├── purpose.py
│   ├── README.md
│   ├── readme.py
│   ├── standard.py
│   ├── template.py
│   ├── wording.py
│   └── write.py
├── gui/
│   ├── README.md
│   └── window.py
├── project/
│   ├── bcc_code.py
│   ├── files.py
│   ├── git.py
│   ├── kinds.py
│   ├── metadata.py
│   ├── python_code.py
│   ├── README.md
│   └── scan.py
├── tests/
│   ├── README.md
│   ├── support.py
│   ├── test_bcc_code.py
│   ├── test_cli.py
│   ├── test_documents.py
│   ├── test_files.py
│   ├── test_git.py
│   ├── test_guide.py
│   ├── test_keep.py
│   ├── test_kinds.py
│   ├── test_metadata.py
│   ├── test_publication.py
│   ├── test_purpose.py
│   ├── test_python_code.py
│   ├── test_template.py
│   ├── test_window.py
│   ├── test_wording.py
│   └── test_write.py
├── cli.py
├── README.md
├── run.py
└── version.py
```

### How It Works

The program starts in `run.py`, which imports `cli.py`. The modules below do the work; each one's role comes from its own header.

| Module | Role |
|---|---|
| `documents/analysis.py` | Writes README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `documents/build.py` | Produces a run's files the way both the command line and the window do. |
| `documents/check.py` | Checks every README.md already in the project against the project as it is now. |
| `documents/collection.py` | Describes several projects in one document. |
| `documents/folders.py` | Writes a README draft for each folder of a project, describing only that folder. |
| `documents/guide.py` | Writes the README's code guide at one of 200 detail levels. |
| `documents/keep.py` | Carries hand-written text from an existing README.md into the next draft. |
| `documents/manifest.py` | Builds README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/markdown.py` | Writes text taken from a scanned project into Markdown safely and consistently. |
| `documents/preferences.py` | Holds the choices a person makes for one draft. |
| `documents/purpose.py` | Infers what kind of project a scan describes. |
| `documents/readme.py` | Writes README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/standard.py` | Defines the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/template.py` | Lays a project README draft out in a template the author supplies, for a project that must match a house layout. |
| `documents/wording.py` | Sets how technical a README draft sounds, at one of 201 positions from 0. |
| `documents/write.py` | Puts a planned set of files on disk so that a run either changes every file it planned or none of them. |
| `gui/window.py` | The desktop window. |
| `project/bcc_code.py` | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `project/files.py` | Decides which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `project/git.py` | Answers the two questions ReadmeBuilder asks about Git without running Git. |
| `project/kinds.py` | Names what a file is from its name and extension alone. |
| `project/metadata.py` | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `project/python_code.py` | Reads a project's Python files the way Python itself does, through the ast module, and report what a README needs from… |
| `project/scan.py` | Scans a project once and hold everything the documents describe (ProjectScan). |
| `cli.py` | Runs ReadmeBuilder from the command line. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files. |
| `version.py` | Is the one place where ReadmeBuilder's identity and version are written. |

Standard-library modules used: `argparse`, `ast`, `collections`, `dataclasses`, `datetime`, `difflib`, `json`, `os`, `pathlib`, `queue`, `re`, `shutil`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `tkinter`, `tomllib`, `unicodedata`.

#### Where to go next

| Where | Why |
|---|---|
| `run.py` | Start here to run the program; see Usage for arguments. |
| `docs/CHANGELOG.md` | Release history and changes. |
| `docs/README.md` | The documents about ReadmeBuilder that are not tied to a single source file. |
| `docs/README_STANDARD.md` | The Brisart README Standard. |
| `python -m unittest discover -s tests` | Run the project's automated checks. |

#### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `run.py` |  | Module |  | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. |
| `cli.py` |  | Module |  | Run ReadmeBuilder from the command line: read the arguments and saved settings, then write the README draft, its analysis, and its manifest for the given project folder. |
| `version.py` |  | Module |  | Be the one place where ReadmeBuilder's identity and version are written: its name, version, author, affiliation, and the repository that holds it, followed by the names of the files it writes. |
| `documents/analysis.py` |  | Module |  | Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `documents/build.py` |  | Module |  | Produce a run's files the way both the command line and the window do. |
| `documents/check.py` |  | Module |  | Check every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks. |
| `documents/collection.py` |  | Module |  | Describe several projects in one document. |
| `documents/folders.py` |  | Module |  | Write a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project. |
| `documents/guide.py` |  | Module |  | Write the README's code guide at one of 200 detail levels. |
| `documents/keep.py` |  | Module |  | Carry hand-written text from an existing README.md into the next draft. |
| `documents/manifest.py` |  | Module |  | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/markdown.py` |  | Module |  | Write text taken from a scanned project into Markdown safely and consistently. |
| `documents/preferences.py` |  | Module |  | Hold the choices a person makes for one draft. |
| `documents/purpose.py` |  | Module |  | Infer what kind of project a scan describes. |
| `documents/readme.py` |  | Module |  | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/standard.py` |  | Module |  | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/template.py` |  | Module |  | Lay a project README draft out in a template the author supplies, for a project that must match a house layout (a journal's software-availability page, a department's README format) while keeping… |
| `documents/wording.py` |  | Module |  | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |
| `documents/write.py` |  | Module |  | Put a planned set of files on disk so that a run either changes every file it planned or none of them, even when a write fails part way or the program is stopped in the middle. |
| `gui/window.py` |  | Module |  | The desktop window. |
| `project/bcc_code.py` |  | Module |  | Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `project/files.py` |  | Module |  | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `project/git.py` |  | Module |  | Answer the two questions ReadmeBuilder asks about Git without running Git: which folder at or above a project is the repository root, and which files the project's .gitignore rules leave out. |
| `project/kinds.py` |  | Module |  | Name what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `project/metadata.py` |  | Module |  | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description. |
| `project/python_code.py` |  | Module |  | Read a project's Python files the way Python itself does, through the ast module, and report what a README needs from each one. |
| `project/scan.py` |  | Module |  | Scan a project once and hold everything the documents describe (ProjectScan). |
| `cli.py` | 124 | Function | `build_parser()` |  |
| `cli.py` | 195 | Function | `resolve_options(args, folders: list[Path])` | The options for this run: saved settings first, then whatever the command line gives explicitly. |
| `cli.py` | 233 | Function | `run_check(folders: list[Path], options: ReadmeOptions, as_json: bool)` |  |
| `cli.py` | 267 | Function | `run_diff(folders: list[Path], output: Path \| None, folder_drafts: bool, title: str \| None, options: ReadmeOptions)` |  |
| `cli.py` | 290 | Function | `main(argv: list[str] \| None=None)` |  |
| `documents/analysis.py` | 87 | Function | `build_analysis(scan: ProjectScan, draft: DraftReadme, checks: tuple[ReadmeCheck, ...], folder_drafts: tuple[str, ...], options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 130 | Class | `ExistingReadme(FileExistsError)` | Publishing would replace README.md files that already exist; paths lists them. |
| `documents/build.py` | 139 | Function | `published(text: str)` | A draft as README.md: its first-line comment says it was written, not that it waits to be saved. |
| `documents/build.py` | 186 | Function | `create_readme_draft(root: Path, output_dir: Path \| None=None, folders: bool=False, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 232 | Function | `create_collection_draft(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 237 | Function | `plan_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None, publish: bool=False, artifacts: bool=False)` |  |
| `documents/build.py` | 247 | Function | `existing_readmes(plan: Plan)` | The README.md files a plan would replace. |
| `documents/build.py` | 252 | Function | `write_plan(plan: Plan, overwrite: bool=False)` | Write a plan all-or-nothing (documents/write.py); raise ExistingReadme, writing nothing, when it would replace a README.md without overwrite. |
| `documents/build.py` | 262 | Function | `create_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None, publish: bool=False, artifacts: bool=False, overwrite: bool=False)` |  |
| `documents/build.py` | 268 | Function | `target_folder(roots, output_dir: Path \| None=None)` | Where the three main files will go, without scanning; raises as a build would. |
| `documents/build.py` | 284 | Function | `save_settings(folder: Path, options: ReadmeOptions, folders: bool=False)` | Write options to folder/SETTINGS_FILENAME atomically and return its path. |
| `documents/check.py` | 112 | Class | `ReadmeCheck()` |  |
| `documents/check.py` | 123 | Method | `ReadmeCheck.clean(self)` |  |
| `documents/check.py` | 127 | Method | `ReadmeCheck.as_dict(self)` |  |
| `documents/check.py` | 205 | Function | `drifted_facts(scan: ProjectScan, text: str)` | Facts a root README states that the project no longer matches: test counts, the test table, options, Python. |
| `documents/check.py` | 240 | Function | `draft_diff(existing: str, draft: str, name: str='README.md')` | A unified diff from existing to draft, leaving out either one's ReadmeBuilder first-line comment; "" when they match. |
| `documents/check.py` | 249 | Function | `check_readmes(scan: ProjectScan)` |  |
| `documents/collection.py` | 77 | Class | `ProjectPart()` |  |
| `documents/collection.py` | 84 | Function | `demote(text: str)` |  |
| `documents/collection.py` | 99 | Function | `collection_title(common_folder: str)` |  |
| `documents/collection.py` | 103 | Function | `build_collection(parts: list[ProjectPart], title: str, created: str, root: str \| None, options: ReadmeOptions \| None=None)` |  |
| `documents/folders.py` | 100 | Function | `file_summary(scan: ProjectScan, path: PurePosixPath)` | A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py). |
| `documents/folders.py` | 113 | Function | `folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool=True)` |  |
| `documents/folders.py` | 126 | Function | `folder_role(scan: ProjectScan, folder: str)` | What a top-level folder is for: its README lead, else the summary of its first documented module; "" when neither exists. |
| `documents/folders.py` | 155 | Function | `module_links(scan: ProjectScan)` | File path to the set of project files it imports. |
| `documents/folders.py` | 164 | Class | `FolderDraft()` | One folder's draft and the facts it was written from, for the folder's analysis and manifest. |
| `documents/folders.py` | 176 | Function | `folder_drafts(scan: ProjectScan)` |  |
| `documents/folders.py` | 223 | Function | `folder_analysis(scan: ProjectScan, draft: FolderDraft)` | README_ANALYSIS.md for one folder: where each part of that folder's README came from. |
| `documents/folders.py` | 253 | Function | `folder_manifest(scan: ProjectScan, draft: FolderDraft)` | README_BUILDER_MANIFEST.json for one folder: the same facts as data. |
| `documents/guide.py` | 108 | Class | `Finding()` |  |
| `documents/guide.py` | 145 | Function | `findings(scan: ProjectScan)` |  |
| `documents/guide.py` | 232 | Function | `tour(scan: ProjectScan, describe: bool=True)` | The Tour: what the program is, how to use it, what it is for, and what to keep in mind; nothing else. describe=False leaves out "What it is" when the README's Overview already says it. |
| `documents/guide.py` | 252 | Function | `reading_guide(scan: ProjectScan, level: int, describe: bool=True)` |  |
| `documents/guide.py` | 291 | Function | `describe_level(level: int)` | The line under the detail slider: which voice the level uses and what it adds. |
| `documents/keep.py` | 63 | Class | `KeptBlock()` |  |
| `documents/keep.py` | 70 | Function | `kept_blocks(text: str)` |  |
| `documents/keep.py` | 110 | Function | `place(sections: list[tuple[str, list[str]]], blocks)` | Append each block to its section's body in place; return the blocks that could not be placed. |
| `documents/manifest.py` | 86 | Function | `build_manifest(scan: ProjectScan, draft: DraftReadme, checks, folder_drafts, options: ReadmeOptions \| None=None)` |  |
| `documents/markdown.py` | 61 | Function | `code(text: str)` |  |
| `documents/markdown.py` | 68 | Function | `fenced(text: str, language: str='')` |  |
| `documents/markdown.py` | 73 | Function | `cell(text: str)` |  |
| `documents/markdown.py` | 77 | Function | `table(header: tuple[str, ...], rows: list[tuple[str, ...]])` |  |
| `documents/markdown.py` | 85 | Function | `todo(text: str)` |  |
| `documents/markdown.py` | 89 | Function | `section_blocks(text: str)` |  |
| `documents/preferences.py` | 101 | Function | `audience_levels(name: str)` |  |
| `documents/preferences.py` | 108 | Function | `audience_of(detail: int, wording: int)` |  |
| `documents/preferences.py` | 122 | Function | `arrange(names)` | A full section order: the given titles first, as given, then the rest in standard order. |
| `documents/preferences.py` | 130 | Class | `ReadmeOptions()` |  |
| `documents/preferences.py` | 153 | Method | `ReadmeOptions.ordered(self)` |  |
| `documents/preferences.py` | 157 | Method | `ReadmeOptions.audience(self)` |  |
| `documents/preferences.py` | 161 | Method | `ReadmeOptions.selected(self)` |  |
| `documents/preferences.py` | 171 | Class | `SavedSettings()` |  |
| `documents/preferences.py` | 177 | Function | `settings_data(options: ReadmeOptions, folders: bool, folder: Path)` | The JSON object SETTINGS_FILENAME holds; a template inside folder is stored relative to it. |
| `documents/preferences.py` | 192 | Function | `parse_settings(data, folder: Path)` | Validate a settings object read from folder/SETTINGS_FILENAME; raise ValueError naming the problem. |
| `documents/preferences.py` | 226 | Function | `read_settings(folder: Path)` | The settings saved in folder, or None when it has no settings file. |
| `documents/preferences.py` | 240 | Function | `with_levels(options: ReadmeOptions, detail: int \| None, wording: int \| None)` | options with either level replaced when it is given. |
| `documents/purpose.py` | 65 | Class | `Purpose()` |  |
| `documents/purpose.py` | 70 | Function | `detect_purposes(scan: ProjectScan)` |  |
| `documents/readme.py` | 168 | Class | `DraftReadme()` |  |
| `documents/readme.py` | 176 | Function | `brief(text: str)` | A summary short enough for a table cell: its longest whole leading clause under BRIEF_CHARS (shorten). |
| `documents/readme.py` | 181 | Function | `plural(count: int, word: str)` |  |
| `documents/readme.py` | 559 | Function | `build_readme(scan: ProjectScan, options: ReadmeOptions \| None=None)` |  |
| `documents/standard.py` | 64 | Class | `Section()` |  |
| `documents/standard.py` | 162 | Function | `slug(title: str)` |  |
| `documents/standard.py` | 166 | Function | `render_standard()` |  |
| `documents/template.py` | 62 | Function | `load_template(path: str \| Path)` |  |
| `documents/template.py` | 88 | Function | `placeholders(text: str)` |  |
| `documents/template.py` | 92 | Function | `named_sections(text: str)` | The standard sections a template places by name, in template order. |
| `documents/template.py` | 97 | Function | `placed_sections(text: str, selected)` | The included sections that appear in the rendered draft, in the order they appear. |
| `documents/template.py` | 112 | Function | `render(text: str, title: str, byline: str, contents: str, sections: dict[str, str])` |  |
| `documents/wording.py` | 271 | Function | `band_of(level: int)` |  |
| `documents/wording.py` | 276 | Function | `say(key: str, level: int=DEFAULT, **values)` |  |
| `documents/wording.py` | 280 | Function | `glossary(text: str, level: int)` |  |
| `documents/wording.py` | 355 | Function | `technical_notes(scan: ProjectScan, level: int)` |  |
| `documents/wording.py` | 363 | Function | `describe_level(level: int)` | The line under the wording slider: the voice and what the position adds. |
| `documents/wording.py` | 398 | Function | `described(text: str)` | A summary written as an instruction ("Run the tool.") turned into a description ("Runs the tool."). Only a first word in IMPERATIVES (or be, have, do, go) followed by something other than "of"… |
| `documents/write.py` | 93 | Function | `atomic_write(path: Path, text: str)` |  |
| `documents/write.py` | 103 | Function | `preflight(plan)` | Refuse a plan that cannot be written as a whole, before anything is written. |
| `documents/write.py` | 160 | Function | `recover(root: Path)` |  |
| `documents/write.py` | 182 | Function | `commit(plan)` |  |
| `gui/window.py` | 135 | Function | `moved(order, index: int, position: int)` | order with the item at index moved to position (1-based, clamped to the list). |
| `gui/window.py` | 145 | Function | `section_rows(order, included)` |  |
| `gui/window.py` | 149 | Function | `confirm_text(plan, options: ReadmeOptions)` | The question asked before writing a plan: where, which files, and with what settings. |
| `gui/window.py` | 163 | Function | `replace_text(paths)` | The question asked before an existing README.md is replaced; Yes replaces, No writes nothing. |
| `gui/window.py` | 175 | Function | `audience_text(detail: int, wording: int)` | The line above the sliders: the audience the two levels make, or Custom. |
| `gui/window.py` | 182 | Function | `template_text(template: str \| None)` | The line naming the template a draft is laid out in. |
| `gui/window.py` | 189 | Function | `diff_text(readme: Path, difference: str, exists: bool)` | The Preview page comparing the draft with the README.md it would replace. |
| `gui/window.py` | 198 | Function | `choice_text(publishing: bool, folders: bool, artifacts: bool)` | The line under the Write choice: exactly what Write will produce, and whether a README.md can be replaced. |
| `gui/window.py` | 211 | Function | `plan_summary(plan)` | The Preview's first page: every file the plan writes, whether it is new or replaces one, and To do markers left. |
| `gui/window.py` | 241 | Function | `error_text(kind: str, exc: BaseException)` | What went wrong, and what it changed: a failed write is undone (documents/write.py), a failed scan wrote nothing. |
| `gui/window.py` | 248 | Function | `finished_text(paths)` |  |
| `gui/window.py` | 256 | Function | `open_folder(folder: Path)` |  |
| `gui/window.py` | 293 | Function | `run_gui()` |  |
| `project/bcc_code.py` | 70 | Class | `BccJob()` |  |
| `project/bcc_code.py` | 77 | Class | `BccModule()` |  |
| `project/bcc_code.py` | 108 | Function | `analyze_bcc_file(root: Path, relative: PurePosixPath)` |  |
| `project/bcc_code.py` | 125 | Function | `analyze_bcc(root: Path, files)` |  |
| `project/files.py` | 105 | Class | `ProjectFiles()` |  |
| `project/files.py` | 114 | Function | `visible(name: str)` | name with control and bidirectional characters written as \uXXXX. |
| `project/files.py` | 127 | Function | `is_excluded_file(name: str)` |  |
| `project/files.py` | 133 | Function | `subfolders(folder: Path)` | The folders directly inside folder that a scan would enter, sorted by name; hidden ones left out. |
| `project/files.py` | 144 | Function | `list_project(root: Path, gitignore: bool=False)` | Walk root once: the files to describe, and the tree to draw; with gitignore, .gitignore rules apply. |
| `project/files.py` | 210 | Function | `is_project_folder(folder: Path)` | True when folder directly holds one of PROJECT_MARKERS. |
| `project/files.py` | 220 | Function | `discover_projects(folder: Path)` | Every project at or below folder: a project's own subfolders are not searched for more projects. |
| `project/git.py` | 69 | Function | `repository_root(root: Path)` | The nearest folder at or above root that holds .git (a folder, or a file for a worktree), or None. |
| `project/git.py` | 82 | Class | `Rule()` |  |
| `project/git.py` | 132 | Function | `parse_rule(line: str, base: tuple[str, ...])` | One gitignore line as a Rule, or None for a blank line or comment. |
| `project/git.py` | 167 | Class | `IgnoreRules()` | The .gitignore rules that apply to one project, added folder by folder as a walk reaches them. |
| `project/git.py` | 175 | Method | `IgnoreRules.for_project(cls, root: Path)` |  |
| `project/git.py` | 189 | Method | `IgnoreRules.add_text(self, text: str, base: tuple[str, ...])` |  |
| `project/git.py` | 195 | Method | `IgnoreRules.add_folder(self, folder: tuple[str, ...], root: Path)` | Read root/folder/.gitignore, if it exists, as rules for that folder. |
| `project/git.py` | 199 | Method | `IgnoreRules.ignored(self, parts: tuple[str, ...], is_dir: bool)` |  |
| `project/kinds.py` | 82 | Function | `file_role(path: PurePosixPath)` |  |
| `project/metadata.py` | 108 | Class | `ProjectMetadata()` |  |
| `project/metadata.py` | 128 | Function | `read_text(path: Path)` |  |
| `project/metadata.py` | 157 | Function | `readme_lead(text: str)` | The first ordinary paragraph after a README's title, past the standard byline (version, author, affiliation). |
| `project/metadata.py` | 179 | Function | `readme_title(text: str)` |  |
| `project/metadata.py` | 184 | Function | `changelog_entries(text: str, limit: int=MAX_RECENT)` | The first limit level-2 headings outside code fences, without the ##. |
| `project/metadata.py` | 198 | Function | `changelog_latest(text: str)` |  |
| `project/metadata.py` | 203 | Function | `read_metadata(root: Path, files: tuple[PurePosixPath, ...], python: PythonSummary)` |  |
| `project/python_code.py` | 131 | Class | `Option()` |  |
| `project/python_code.py` | 138 | Method | `Option.switch(self)` | An on/off option (store_true or store_false): something the program can do, not a value it takes. |
| `project/python_code.py` | 143 | Method | `Option.positional(self)` |  |
| `project/python_code.py` | 148 | Class | `ModuleInfo()` |  |
| `project/python_code.py` | 175 | Class | `PythonSummary()` |  |
| `project/python_code.py` | 187 | Method | `PythonSummary.app_imports(self)` |  |
| `project/python_code.py` | 191 | Method | `PythonSummary.uses_tkinter(self)` |  |
| `project/python_code.py` | 195 | Method | `PythonSummary.uses_command_line(self)` |  |
| `project/python_code.py` | 199 | Method | `PythonSummary.options(self)` |  |
| `project/python_code.py` | 207 | Method | `PythonSummary.env_vars(self)` |  |
| `project/python_code.py` | 211 | Method | `PythonSummary.settings_files(self)` | (file name, constant, module path) for every settings file a non-test module names, by file name. |
| `project/python_code.py` | 220 | Method | `PythonSummary.python_requires(self)` |  |
| `project/python_code.py` | 224 | Function | `is_test_path(path: str)` |  |
| `project/python_code.py` | 234 | Function | `header_sections(docstring: str)` | Every 'Title' over a line of dashes, with its text: line breaks and indentation kept, blank edges trimmed. |
| `project/python_code.py` | 253 | Function | `as_paragraph(text: str)` | Section text joined into one line, for a summary or a table cell. |
| `project/python_code.py` | 258 | Function | `statements(text: str)` | Separate statements of six-section header text: a line at the margin starts one, lines indented less than four spaces continue it, and a blank line or a code line (four or more spaces) ends it. |
| `project/python_code.py` | 279 | Function | `paragraphs(text: str)` | Blank-line-separated paragraphs of section text, each joined into one line. |
| `project/python_code.py` | 316 | Function | `shorten(text: str, limit: int)` | text, or its longest leading clause that fits in limit and closes its brackets; else cut at a word with an ellipsis. |
| `project/python_code.py` | 340 | Function | `first_sentence(text: str)` |  |
| `project/python_code.py` | 347 | Function | `describe_docstring(docstring: str)` | (summary, purpose, sections) from a module docstring; see Settings / parameters above. |
| `project/python_code.py` | 392 | Function | `static_text(node: ast.AST \| None, names: dict[str, str] \| None=None)` | The text an expression always produces, without running it, or None when that needs the program to run. Handled. |
| `project/python_code.py` | 459 | Function | `analyze_module(root: Path, relative: PurePosixPath, imported: dict[str, str] \| None=None)` |  |
| `project/python_code.py` | 556 | Function | `analyze_python(root: Path, files: list[PurePosixPath] \| tuple[PurePosixPath, ...])` |  |
| `project/scan.py` | 96 | Class | `Component()` |  |
| `project/scan.py` | 104 | Class | `ProjectScan()` |  |
| `project/scan.py` | 122 | Method | `ProjectScan.has_window(self)` |  |
| `project/scan.py` | 126 | Method | `ProjectScan.has_command_line(self)` |  |
| `project/scan.py` | 130 | Method | `ProjectScan.entry_point(self)` |  |
| `project/scan.py` | 134 | Method | `ProjectScan.has_readme(self)` |  |
| `project/scan.py` | 137 | Method | `ProjectScan.module(self, path: str)` |  |
| `project/scan.py` | 140 | Method | `ProjectScan.bcc_module(self, path: str)` |  |
| `project/scan.py` | 144 | Method | `ProjectScan.project_type(self)` |  |
| `project/scan.py` | 162 | Method | `ProjectScan.run_command(self)` | How the entry point is started: python PATH, quoted when the path has a space; "" without one. |
| `project/scan.py` | 170 | Method | `ProjectScan.example_command(self)` | The first python command in the entry point's Examples that adds something to run_command; else "". |
| `project/scan.py` | 180 | Method | `ProjectScan.description_and_source(self)` |  |
| `project/scan.py` | 192 | Method | `ProjectScan.description(self)` |  |
| `project/scan.py` | 196 | Function | `validate_root(root: Path)` |  |
| `project/scan.py` | 205 | Function | `readable_name(folder: str)` |  |
| `project/scan.py` | 256 | Function | `scan_project(root: Path, gitignore: bool=False)` |  |
| `docs/CHANGELOG.md` |  | File |  | Release history |
| `docs/README.md` |  | File |  | Documentation for this folder |
| `docs/README_STANDARD.md` |  | File |  | Markdown document |
| `documents/README.md` |  | File |  | Documentation for this folder |
| `gui/README.md` |  | File |  | Documentation for this folder |
| `project/README.md` |  | File |  | Documentation for this folder |
| `README.md` |  | File |  | Documentation for this folder |

#### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- Entry point: `run.py`, chosen because it has a main block; other candidates: `cli.py`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- The Python requirement (3.10) comes from a sys.version_info check.
- 52 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 44 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `argparse`, `ast`, `collections`, `dataclasses`, `datetime`, `difflib`, `json`, `os`, `pathlib`, `queue`, `re`, `shutil`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `tkinter`, `tomllib`, `unicodedata`.
- Internal imports (the project's own modules and folders): `cli`, `documents`, `gui`, `project`, `support`, `version`.
- Third-party imports are a guess: anything neither standard library nor internal; none were found.
- Tests are functions whose names start with test in test files: 152 in 16 files.
- Identity: affiliation from `version.py`, author from `version.py`, name from `version.py`, repository_url from `version.py`, version from `version.py`.
- Version history is read from the level-2 headings of `docs/CHANGELOG.md` (5 shown).
- 23 command-line options were read from literal add_argument calls in `cli.py`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Desktop application (imports tkinter); Command-line tool (parses command-line arguments); Archiving, backup, or packaging (documents/write.py imports shutil); Documentation generator (file documents/markdown.py).
- Scanned 2026-12-22 08:09:32 PM Eastern Standard Time by ReadmeBuilder 3.6.0.

### Testing

```bash
python -m unittest discover -s tests
```

152 tests in 16 test files (functions named test* in test files, counted from the syntax tree; no run is recorded).

| Test file | Tests |
|---|---|
| `tests/test_bcc_code.py` | 2 |
| `tests/test_cli.py` | 15 |
| `tests/test_documents.py` | 38 |
| `tests/test_files.py` | 9 |
| `tests/test_git.py` | 5 |
| `tests/test_guide.py` | 11 |
| `tests/test_keep.py` | 4 |
| `tests/test_kinds.py` | 4 |
| `tests/test_metadata.py` | 7 |
| `tests/test_publication.py` | 6 |
| `tests/test_purpose.py` | 4 |
| `tests/test_python_code.py` | 18 |
| `tests/test_template.py` | 2 |
| `tests/test_window.py` | 11 |
| `tests/test_wording.py` | 10 |
| `tests/test_write.py` | 6 |

### Known Limitations

- Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).
- Python is read in depth and BCC for its headers and jobs; other languages appear in the file counts and folder tree only.
- What a program does for its user is partly inferred from its structure and module headers, so the Features and How It Works sections should be read before publishing, and a project without module documentation gets a thinner draft.
- Nothing runs the scanned project's code and nothing goes over the network.

### Version History

Current version: `3.6.0`. Changes are recorded in `docs/CHANGELOG.md`, newest first.

Recent releases:

- [3.6.0] - 2026-12-22 - Writes that finish or undo, a clearer window, and descriptions that read naturally
- [3.5.0] - 2026-12-22 - The Tour comes first, says what to keep in mind, and no longer repeats the Overview
- [3.4.0] - 2026-12-22 - The Tour says what the program is, how to use it, and what it is for
- [3.3.0] - 2026-12-22 - Publishing README.md safely, folder READMEs that stand on their own, and user-level drafts without repeated tables
- [3.2.0] - 2026-12-22 - Readable defaults: features from what the program does, one row per file, and drafts that know where they belong

### Author

Jason Brisart, Brisart Research Archive.

Repository: https://github.com/JasonBrisart/BrisartResearchArchive

### License

See `../../LICENSE.md`: no license in the project folder, so the repository root's license applies.

## docs/

### Overview

The documents about ReadmeBuilder that are not tied to a single source file. Each Python module documents itself in its own header; this folder holds the release history and the README standard that ReadmeBuilder writes and checks.

| At a glance |  |
|---|---|
| Tests | none found |
| License | ../../../LICENSE.md |

### Quick Start

> **To do:** List the steps from a fresh copy to a running program.

### Features

> **To do:** List what the project does for its user.

### Requirements

> **To do:** List what is needed to run the project.

### Installation

> **To do:** Explain how to install the project.

### Usage

> **To do:** Show how to run or use the project.

### Configuration

No environment variables or configuration files were found.

### Project Structure

| Path | What it is |
|---|---|
| `CHANGELOG.md` | ReadmeBuilder Changelog |
| `README.md` | This README. |
| `README_STANDARD.md` | The Brisart README Standard |

```text
docs/
├── CHANGELOG.md
├── README.md
└── README_STANDARD.md
```

### How It Works

The project has no Python modules to describe; see Project Structure for its files.

#### Where to go next

| Where | Why |
|---|---|
| `CHANGELOG.md` | Release history and changes. |

#### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `CHANGELOG.md` |  | File |  | Release history |
| `README.md` |  | File |  | Documentation for this folder |
| `README_STANDARD.md` |  | File |  | Markdown document |

#### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- 3 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- Identity: name from `README.md`.
- Version history is read from the level-2 headings of `CHANGELOG.md` (5 shown).
- Scanned 2026-12-22 08:09:33 PM Eastern Standard Time by ReadmeBuilder 3.6.0.

### Testing

No test modules found: no file under tests/ or test/ and none named test_*.py or *_test.py.

### Known Limitations

> **To do:** Record what the project does not do or does not handle.

### Version History

Changes are recorded in `CHANGELOG.md`, newest first.

Recent releases:

- [3.6.0] - 2026-12-22 - Writes that finish or undo, a clearer window, and descriptions that read naturally
- [3.5.0] - 2026-12-22 - The Tour comes first, says what to keep in mind, and no longer repeats the Overview
- [3.4.0] - 2026-12-22 - The Tour says what the program is, how to use it, and what it is for
- [3.3.0] - 2026-12-22 - Publishing README.md safely, folder READMEs that stand on their own, and user-level drafts without repeated tables
- [3.2.0] - 2026-12-22 - Readable defaults: features from what the program does, one row per file, and drafts that know where they belong

### Author

> **To do:** Name the author or maintainer.

### License

See `../../../LICENSE.md`: no license in the project folder, so the repository root's license applies.

## documents/

### Overview

The writing half of ReadmeBuilder. Each module turns the `ProjectScan` from `project/` into one kind of output, `build.py` runs them for one project or a collection, and `write.py` puts the results on disk all-or-nothing. Keeping every output here means the command line and the window produce exactly the same files through one call.

| At a glance |  |
|---|---|
| Python | 3 |
| Dependencies | third-party: documents, project, version |
| Project type | Archiving, backup, or packaging, Documentation generator, Reusable library |
| Interface | Python library |
| Network | none imported by name in non-test code |
| Tests | none found |
| License | ../../../LICENSE.md |

### Quick Start

> **To do:** List the steps from a fresh copy to a running program.

### Features

- Written in Python
- No network module (socket, ssl, http, urllib, requests, and similar) is imported by name in non-test code

> **To do:** List what the project does for its user.

### Requirements

- Python 3
- Third-party packages imported: `documents`, `project`, `version`

### Installation

> **To do:** Explain how to install the project.

### Usage

> **To do:** Show how to run or use the project.

### Configuration

No environment variables or configuration files were found.

### Project Structure

| Path | What it is |
|---|---|
| `analysis.py` | Writes README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `build.py` | Produces a run's files the way both the command line and the window do. |
| `check.py` | Checks every README.md already in the project against the project as it is now. |
| `collection.py` | Describes several projects in one document. |
| `folders.py` | Writes a README draft for each folder of a project, describing only that folder. |
| `guide.py` | Writes the README's code guide at one of 200 detail levels. |
| `keep.py` | Carries hand-written text from an existing README.md into the next draft. |
| `manifest.py` | Builds README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `markdown.py` | Writes text taken from a scanned project into Markdown safely and consistently. |
| `preferences.py` | Holds the choices a person makes for one draft. |
| `purpose.py` | Infers what kind of project a scan describes. |
| `README.md` | This README. |
| `readme.py` | Writes README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `standard.py` | Defines the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `template.py` | Lays a project README draft out in a template the author supplies, for a project that must match a house layout. |
| `wording.py` | Sets how technical a README draft sounds, at one of 201 positions from 0. |
| `write.py` | Puts a planned set of files on disk so that a run either changes every file it planned or none of them. |

```text
documents/
├── analysis.py
├── build.py
├── check.py
├── collection.py
├── folders.py
├── guide.py
├── keep.py
├── manifest.py
├── markdown.py
├── preferences.py
├── purpose.py
├── README.md
├── readme.py
├── standard.py
├── template.py
├── wording.py
└── write.py
```

### How It Works

| Module | Role |
|---|---|
| `analysis.py` | Writes README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `build.py` | Produces a run's files the way both the command line and the window do. |
| `check.py` | Checks every README.md already in the project against the project as it is now. |
| `collection.py` | Describes several projects in one document. |
| `folders.py` | Writes a README draft for each folder of a project, describing only that folder. |
| `guide.py` | Writes the README's code guide at one of 200 detail levels. |
| `keep.py` | Carries hand-written text from an existing README.md into the next draft. |
| `manifest.py` | Builds README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `markdown.py` | Writes text taken from a scanned project into Markdown safely and consistently. |
| `preferences.py` | Holds the choices a person makes for one draft. |
| `purpose.py` | Infers what kind of project a scan describes. |
| `readme.py` | Writes README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `standard.py` | Defines the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `template.py` | Lays a project README draft out in a template the author supplies, for a project that must match a house layout. |
| `wording.py` | Sets how technical a README draft sounds, at one of 201 positions from 0. |
| `write.py` | Puts a planned set of files on disk so that a run either changes every file it planned or none of them. |

Standard-library modules used: `ast`, `dataclasses`, `difflib`, `json`, `os`, `pathlib`, `re`, `shutil`, `tempfile`, `textwrap`.

Third-party modules imported: `documents`, `project`, `version`.

#### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `analysis.py` |  | Module |  | Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `build.py` |  | Module |  | Produce a run's files the way both the command line and the window do. |
| `check.py` |  | Module |  | Check every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks. |
| `collection.py` |  | Module |  | Describe several projects in one document. |
| `folders.py` |  | Module |  | Write a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project. |
| `guide.py` |  | Module |  | Write the README's code guide at one of 200 detail levels. |
| `keep.py` |  | Module |  | Carry hand-written text from an existing README.md into the next draft. |
| `manifest.py` |  | Module |  | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `markdown.py` |  | Module |  | Write text taken from a scanned project into Markdown safely and consistently. |
| `preferences.py` |  | Module |  | Hold the choices a person makes for one draft. |
| `purpose.py` |  | Module |  | Infer what kind of project a scan describes. |
| `readme.py` |  | Module |  | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `standard.py` |  | Module |  | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `template.py` |  | Module |  | Lay a project README draft out in a template the author supplies, for a project that must match a house layout (a journal's software-availability page, a department's README format) while keeping… |
| `wording.py` |  | Module |  | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |
| `write.py` |  | Module |  | Put a planned set of files on disk so that a run either changes every file it planned or none of them, even when a write fails part way or the program is stopped in the middle. |
| `analysis.py` | 87 | Function | `build_analysis(scan: ProjectScan, draft: DraftReadme, checks: tuple[ReadmeCheck, ...], folder_drafts: tuple[str, ...], options: ReadmeOptions \| None=None)` |  |
| `build.py` | 130 | Class | `ExistingReadme(FileExistsError)` | Publishing would replace README.md files that already exist; paths lists them. |
| `build.py` | 139 | Function | `published(text: str)` | A draft as README.md: its first-line comment says it was written, not that it waits to be saved. |
| `build.py` | 186 | Function | `create_readme_draft(root: Path, output_dir: Path \| None=None, folders: bool=False, options: ReadmeOptions \| None=None)` |  |
| `build.py` | 232 | Function | `create_collection_draft(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `build.py` | 237 | Function | `plan_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None, publish: bool=False, artifacts: bool=False)` |  |
| `build.py` | 247 | Function | `existing_readmes(plan: Plan)` | The README.md files a plan would replace. |
| `build.py` | 252 | Function | `write_plan(plan: Plan, overwrite: bool=False)` | Write a plan all-or-nothing (documents/write.py); raise ExistingReadme, writing nothing, when it would replace a README.md without overwrite. |
| `build.py` | 262 | Function | `create_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None, publish: bool=False, artifacts: bool=False, overwrite: bool=False)` |  |
| `build.py` | 268 | Function | `target_folder(roots, output_dir: Path \| None=None)` | Where the three main files will go, without scanning; raises as a build would. |
| `build.py` | 284 | Function | `save_settings(folder: Path, options: ReadmeOptions, folders: bool=False)` | Write options to folder/SETTINGS_FILENAME atomically and return its path. |
| `check.py` | 112 | Class | `ReadmeCheck()` |  |
| `check.py` | 123 | Method | `ReadmeCheck.clean(self)` |  |
| `check.py` | 127 | Method | `ReadmeCheck.as_dict(self)` |  |
| `check.py` | 205 | Function | `drifted_facts(scan: ProjectScan, text: str)` | Facts a root README states that the project no longer matches: test counts, the test table, options, Python. |
| `check.py` | 240 | Function | `draft_diff(existing: str, draft: str, name: str='README.md')` | A unified diff from existing to draft, leaving out either one's ReadmeBuilder first-line comment; "" when they match. |
| `check.py` | 249 | Function | `check_readmes(scan: ProjectScan)` |  |
| `collection.py` | 77 | Class | `ProjectPart()` |  |
| `collection.py` | 84 | Function | `demote(text: str)` |  |
| `collection.py` | 99 | Function | `collection_title(common_folder: str)` |  |
| `collection.py` | 103 | Function | `build_collection(parts: list[ProjectPart], title: str, created: str, root: str \| None, options: ReadmeOptions \| None=None)` |  |
| `folders.py` | 100 | Function | `file_summary(scan: ProjectScan, path: PurePosixPath)` | A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py). |
| `folders.py` | 113 | Function | `folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool=True)` |  |
| `folders.py` | 126 | Function | `folder_role(scan: ProjectScan, folder: str)` | What a top-level folder is for: its README lead, else the summary of its first documented module; "" when neither exists. |
| `folders.py` | 155 | Function | `module_links(scan: ProjectScan)` | File path to the set of project files it imports. |
| `folders.py` | 164 | Class | `FolderDraft()` | One folder's draft and the facts it was written from, for the folder's analysis and manifest. |
| `folders.py` | 176 | Function | `folder_drafts(scan: ProjectScan)` |  |
| `folders.py` | 223 | Function | `folder_analysis(scan: ProjectScan, draft: FolderDraft)` | README_ANALYSIS.md for one folder: where each part of that folder's README came from. |
| `folders.py` | 253 | Function | `folder_manifest(scan: ProjectScan, draft: FolderDraft)` | README_BUILDER_MANIFEST.json for one folder: the same facts as data. |
| `guide.py` | 108 | Class | `Finding()` |  |
| `guide.py` | 145 | Function | `findings(scan: ProjectScan)` |  |
| `guide.py` | 232 | Function | `tour(scan: ProjectScan, describe: bool=True)` | The Tour: what the program is, how to use it, what it is for, and what to keep in mind; nothing else. describe=False leaves out "What it is" when the README's Overview already says it. |
| `guide.py` | 252 | Function | `reading_guide(scan: ProjectScan, level: int, describe: bool=True)` |  |
| `guide.py` | 291 | Function | `describe_level(level: int)` | The line under the detail slider: which voice the level uses and what it adds. |
| `keep.py` | 63 | Class | `KeptBlock()` |  |
| `keep.py` | 70 | Function | `kept_blocks(text: str)` |  |
| `keep.py` | 110 | Function | `place(sections: list[tuple[str, list[str]]], blocks)` | Append each block to its section's body in place; return the blocks that could not be placed. |
| `manifest.py` | 86 | Function | `build_manifest(scan: ProjectScan, draft: DraftReadme, checks, folder_drafts, options: ReadmeOptions \| None=None)` |  |
| `markdown.py` | 61 | Function | `code(text: str)` |  |
| `markdown.py` | 68 | Function | `fenced(text: str, language: str='')` |  |
| `markdown.py` | 73 | Function | `cell(text: str)` |  |
| `markdown.py` | 77 | Function | `table(header: tuple[str, ...], rows: list[tuple[str, ...]])` |  |
| `markdown.py` | 85 | Function | `todo(text: str)` |  |
| `markdown.py` | 89 | Function | `section_blocks(text: str)` |  |
| `preferences.py` | 101 | Function | `audience_levels(name: str)` |  |
| `preferences.py` | 108 | Function | `audience_of(detail: int, wording: int)` |  |
| `preferences.py` | 122 | Function | `arrange(names)` | A full section order: the given titles first, as given, then the rest in standard order. |
| `preferences.py` | 130 | Class | `ReadmeOptions()` |  |
| `preferences.py` | 153 | Method | `ReadmeOptions.ordered(self)` |  |
| `preferences.py` | 157 | Method | `ReadmeOptions.audience(self)` |  |
| `preferences.py` | 161 | Method | `ReadmeOptions.selected(self)` |  |
| `preferences.py` | 171 | Class | `SavedSettings()` |  |
| `preferences.py` | 177 | Function | `settings_data(options: ReadmeOptions, folders: bool, folder: Path)` | The JSON object SETTINGS_FILENAME holds; a template inside folder is stored relative to it. |
| `preferences.py` | 192 | Function | `parse_settings(data, folder: Path)` | Validate a settings object read from folder/SETTINGS_FILENAME; raise ValueError naming the problem. |
| `preferences.py` | 226 | Function | `read_settings(folder: Path)` | The settings saved in folder, or None when it has no settings file. |
| `preferences.py` | 240 | Function | `with_levels(options: ReadmeOptions, detail: int \| None, wording: int \| None)` | options with either level replaced when it is given. |
| `purpose.py` | 65 | Class | `Purpose()` |  |
| `purpose.py` | 70 | Function | `detect_purposes(scan: ProjectScan)` |  |
| `readme.py` | 168 | Class | `DraftReadme()` |  |
| `readme.py` | 176 | Function | `brief(text: str)` | A summary short enough for a table cell: its longest whole leading clause under BRIEF_CHARS (shorten). |
| `readme.py` | 181 | Function | `plural(count: int, word: str)` |  |
| `readme.py` | 559 | Function | `build_readme(scan: ProjectScan, options: ReadmeOptions \| None=None)` |  |
| `standard.py` | 64 | Class | `Section()` |  |
| `standard.py` | 162 | Function | `slug(title: str)` |  |
| `standard.py` | 166 | Function | `render_standard()` |  |
| `template.py` | 62 | Function | `load_template(path: str \| Path)` |  |
| `template.py` | 88 | Function | `placeholders(text: str)` |  |
| `template.py` | 92 | Function | `named_sections(text: str)` | The standard sections a template places by name, in template order. |
| `template.py` | 97 | Function | `placed_sections(text: str, selected)` | The included sections that appear in the rendered draft, in the order they appear. |
| `template.py` | 112 | Function | `render(text: str, title: str, byline: str, contents: str, sections: dict[str, str])` |  |
| `wording.py` | 271 | Function | `band_of(level: int)` |  |
| `wording.py` | 276 | Function | `say(key: str, level: int=DEFAULT, **values)` |  |
| `wording.py` | 280 | Function | `glossary(text: str, level: int)` |  |
| `wording.py` | 355 | Function | `technical_notes(scan: ProjectScan, level: int)` |  |
| `wording.py` | 363 | Function | `describe_level(level: int)` | The line under the wording slider: the voice and what the position adds. |
| `wording.py` | 398 | Function | `described(text: str)` | A summary written as an instruction ("Run the tool.") turned into a description ("Runs the tool."). Only a first word in IMPERATIVES (or be, have, do, go) followed by something other than "of"… |
| `write.py` | 93 | Function | `atomic_write(path: Path, text: str)` |  |
| `write.py` | 103 | Function | `preflight(plan)` | Refuse a plan that cannot be written as a whole, before anything is written. |
| `write.py` | 160 | Function | `recover(root: Path)` |  |
| `write.py` | 182 | Function | `commit(plan)` |  |
| `README.md` |  | File |  | Documentation for this folder |

#### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- 17 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 16 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `ast`, `dataclasses`, `difflib`, `json`, `os`, `pathlib`, `re`, `shutil`, `tempfile`, `textwrap`.
- Third-party imports are a guess: anything neither standard library nor internal (`documents`, `project`, `version`).
- Identity: name from `README.md`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Archiving, backup, or packaging (write.py imports shutil); Documentation generator (file markdown.py); Reusable library (Python modules with no entry point).
- Scanned 2026-12-22 08:09:33 PM Eastern Standard Time by ReadmeBuilder 3.6.0.

### Testing

No test modules found: no file under tests/ or test/ and none named test_*.py or *_test.py.

### Known Limitations

> **To do:** Record what the project does not do or does not handle.

### Version History

No changelog was found.

### Author

> **To do:** Name the author or maintainer.

### License

See `../../../LICENSE.md`: no license in the project folder, so the repository root's license applies.

## gui/

### Overview

The desktop window. It is a folder of its own so that tkinter is imported only when the window is actually opened: `cli.py` imports this folder only when `run.py` is started without a project folder, and a command-line run never loads it.

| At a glance |  |
|---|---|
| Python | 3 |
| Dependencies | third-party: documents, project, version |
| Project type | Desktop application, Reusable library |
| Interface | desktop window |
| Network | none imported by name in non-test code |
| Tests | none found |
| License | ../../../LICENSE.md |

### Quick Start

> **To do:** List the steps from a fresh copy to a running program.

### Features

- A desktop window (tkinter)
- Written in Python
- No network module (socket, ssl, http, urllib, requests, and similar) is imported by name in non-test code

### Requirements

- Python 3
- Third-party packages imported: `documents`, `project`, `version`
- tkinter, for the desktop window

### Installation

> **To do:** Explain how to install the project.

### Usage

> **To do:** Show how to run or use the project.

### Configuration

No environment variables or configuration files were found.

### Project Structure

| Path | What it is |
|---|---|
| `README.md` | This README. |
| `window.py` | The desktop window. |

```text
gui/
├── README.md
└── window.py
```

### How It Works

| Module | Role |
|---|---|
| `window.py` | The desktop window. |

Standard-library modules used: `os`, `pathlib`, `queue`, `subprocess`, `sys`, `threading`, `tkinter`.

Third-party modules imported: `documents`, `project`, `version`.

#### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `window.py` |  | Module |  | The desktop window. |
| `window.py` | 135 | Function | `moved(order, index: int, position: int)` | order with the item at index moved to position (1-based, clamped to the list). |
| `window.py` | 145 | Function | `section_rows(order, included)` |  |
| `window.py` | 149 | Function | `confirm_text(plan, options: ReadmeOptions)` | The question asked before writing a plan: where, which files, and with what settings. |
| `window.py` | 163 | Function | `replace_text(paths)` | The question asked before an existing README.md is replaced; Yes replaces, No writes nothing. |
| `window.py` | 175 | Function | `audience_text(detail: int, wording: int)` | The line above the sliders: the audience the two levels make, or Custom. |
| `window.py` | 182 | Function | `template_text(template: str \| None)` | The line naming the template a draft is laid out in. |
| `window.py` | 189 | Function | `diff_text(readme: Path, difference: str, exists: bool)` | The Preview page comparing the draft with the README.md it would replace. |
| `window.py` | 198 | Function | `choice_text(publishing: bool, folders: bool, artifacts: bool)` | The line under the Write choice: exactly what Write will produce, and whether a README.md can be replaced. |
| `window.py` | 211 | Function | `plan_summary(plan)` | The Preview's first page: every file the plan writes, whether it is new or replaces one, and To do markers left. |
| `window.py` | 241 | Function | `error_text(kind: str, exc: BaseException)` | What went wrong, and what it changed: a failed write is undone (documents/write.py), a failed scan wrote nothing. |
| `window.py` | 248 | Function | `finished_text(paths)` |  |
| `window.py` | 256 | Function | `open_folder(folder: Path)` |  |
| `window.py` | 293 | Function | `run_gui()` |  |
| `README.md` |  | File |  | Documentation for this folder |

#### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- 2 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 1 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `os`, `pathlib`, `queue`, `subprocess`, `sys`, `threading`, `tkinter`.
- Third-party imports are a guess: anything neither standard library nor internal (`documents`, `project`, `version`).
- Identity: name from `README.md`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Desktop application (imports tkinter); Reusable library (Python modules with no entry point).
- Scanned 2026-12-22 08:09:33 PM Eastern Standard Time by ReadmeBuilder 3.6.0.

### Testing

No test modules found: no file under tests/ or test/ and none named test_*.py or *_test.py.

### Known Limitations

> **To do:** Record what the project does not do or does not handle.

### Version History

No changelog was found.

### Author

> **To do:** Name the author or maintainer.

### License

See `../../../LICENSE.md`: no license in the project folder, so the repository root's license applies.

## project/

### Overview

The scanning half of ReadmeBuilder. These modules read a project and hold the facts every document is written from: which files exist, what each Python module declares, and what the project already says about itself. Nothing here writes a file, so the scan can be reused and tested without producing output, and `documents/` never reads the project directly.

| At a glance |  |
|---|---|
| Python | 3 |
| Dependencies | third-party: project, version |
| Project type | Reusable library |
| Interface | Python library |
| Network | none imported by name in non-test code |
| Tests | none found |
| License | ../../../LICENSE.md |

### Quick Start

> **To do:** List the steps from a fresh copy to a running program.

### Features

- Written in Python
- No network module (socket, ssl, http, urllib, requests, and similar) is imported by name in non-test code

> **To do:** List what the project does for its user.

### Requirements

- Python 3
- Third-party packages imported: `project`, `version`

### Installation

> **To do:** Explain how to install the project.

### Usage

> **To do:** Show how to run or use the project.

### Configuration

No environment variables or configuration files were found.

### Project Structure

| Path | What it is |
|---|---|
| `bcc_code.py` | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `files.py` | Decides which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `git.py` | Answers the two questions ReadmeBuilder asks about Git without running Git. |
| `kinds.py` | Names what a file is from its name and extension alone. |
| `metadata.py` | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `python_code.py` | Reads a project's Python files the way Python itself does, through the ast module, and report what a README needs from… |
| `README.md` | This README. |
| `scan.py` | Scans a project once and hold everything the documents describe (ProjectScan). |

```text
project/
├── bcc_code.py
├── files.py
├── git.py
├── kinds.py
├── metadata.py
├── python_code.py
├── README.md
└── scan.py
```

### How It Works

| Module | Role |
|---|---|
| `bcc_code.py` | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `files.py` | Decides which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `git.py` | Answers the two questions ReadmeBuilder asks about Git without running Git. |
| `kinds.py` | Names what a file is from its name and extension alone. |
| `metadata.py` | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `python_code.py` | Reads a project's Python files the way Python itself does, through the ast module, and report what a README needs from… |
| `scan.py` | Scans a project once and hold everything the documents describe (ProjectScan). |

Standard-library modules used: `ast`, `collections`, `dataclasses`, `datetime`, `json`, `os`, `pathlib`, `re`, `sys`, `tomllib`, `unicodedata`.

Third-party modules imported: `project`, `version`.

#### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `bcc_code.py` |  | Module |  | Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `files.py` |  | Module |  | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `git.py` |  | Module |  | Answer the two questions ReadmeBuilder asks about Git without running Git: which folder at or above a project is the repository root, and which files the project's .gitignore rules leave out. |
| `kinds.py` |  | Module |  | Name what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `metadata.py` |  | Module |  | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description. |
| `python_code.py` |  | Module |  | Read a project's Python files the way Python itself does, through the ast module, and report what a README needs from each one. |
| `scan.py` |  | Module |  | Scan a project once and hold everything the documents describe (ProjectScan). |
| `bcc_code.py` | 70 | Class | `BccJob()` |  |
| `bcc_code.py` | 77 | Class | `BccModule()` |  |
| `bcc_code.py` | 108 | Function | `analyze_bcc_file(root: Path, relative: PurePosixPath)` |  |
| `bcc_code.py` | 125 | Function | `analyze_bcc(root: Path, files)` |  |
| `files.py` | 105 | Class | `ProjectFiles()` |  |
| `files.py` | 114 | Function | `visible(name: str)` | name with control and bidirectional characters written as \uXXXX. |
| `files.py` | 127 | Function | `is_excluded_file(name: str)` |  |
| `files.py` | 133 | Function | `subfolders(folder: Path)` | The folders directly inside folder that a scan would enter, sorted by name; hidden ones left out. |
| `files.py` | 144 | Function | `list_project(root: Path, gitignore: bool=False)` | Walk root once: the files to describe, and the tree to draw; with gitignore, .gitignore rules apply. |
| `files.py` | 210 | Function | `is_project_folder(folder: Path)` | True when folder directly holds one of PROJECT_MARKERS. |
| `files.py` | 220 | Function | `discover_projects(folder: Path)` | Every project at or below folder: a project's own subfolders are not searched for more projects. |
| `git.py` | 69 | Function | `repository_root(root: Path)` | The nearest folder at or above root that holds .git (a folder, or a file for a worktree), or None. |
| `git.py` | 82 | Class | `Rule()` |  |
| `git.py` | 132 | Function | `parse_rule(line: str, base: tuple[str, ...])` | One gitignore line as a Rule, or None for a blank line or comment. |
| `git.py` | 167 | Class | `IgnoreRules()` | The .gitignore rules that apply to one project, added folder by folder as a walk reaches them. |
| `git.py` | 175 | Method | `IgnoreRules.for_project(cls, root: Path)` |  |
| `git.py` | 189 | Method | `IgnoreRules.add_text(self, text: str, base: tuple[str, ...])` |  |
| `git.py` | 195 | Method | `IgnoreRules.add_folder(self, folder: tuple[str, ...], root: Path)` | Read root/folder/.gitignore, if it exists, as rules for that folder. |
| `git.py` | 199 | Method | `IgnoreRules.ignored(self, parts: tuple[str, ...], is_dir: bool)` |  |
| `kinds.py` | 82 | Function | `file_role(path: PurePosixPath)` |  |
| `metadata.py` | 108 | Class | `ProjectMetadata()` |  |
| `metadata.py` | 128 | Function | `read_text(path: Path)` |  |
| `metadata.py` | 157 | Function | `readme_lead(text: str)` | The first ordinary paragraph after a README's title, past the standard byline (version, author, affiliation). |
| `metadata.py` | 179 | Function | `readme_title(text: str)` |  |
| `metadata.py` | 184 | Function | `changelog_entries(text: str, limit: int=MAX_RECENT)` | The first limit level-2 headings outside code fences, without the ##. |
| `metadata.py` | 198 | Function | `changelog_latest(text: str)` |  |
| `metadata.py` | 203 | Function | `read_metadata(root: Path, files: tuple[PurePosixPath, ...], python: PythonSummary)` |  |
| `python_code.py` | 131 | Class | `Option()` |  |
| `python_code.py` | 138 | Method | `Option.switch(self)` | An on/off option (store_true or store_false): something the program can do, not a value it takes. |
| `python_code.py` | 143 | Method | `Option.positional(self)` |  |
| `python_code.py` | 148 | Class | `ModuleInfo()` |  |
| `python_code.py` | 175 | Class | `PythonSummary()` |  |
| `python_code.py` | 187 | Method | `PythonSummary.app_imports(self)` |  |
| `python_code.py` | 191 | Method | `PythonSummary.uses_tkinter(self)` |  |
| `python_code.py` | 195 | Method | `PythonSummary.uses_command_line(self)` |  |
| `python_code.py` | 199 | Method | `PythonSummary.options(self)` |  |
| `python_code.py` | 207 | Method | `PythonSummary.env_vars(self)` |  |
| `python_code.py` | 211 | Method | `PythonSummary.settings_files(self)` | (file name, constant, module path) for every settings file a non-test module names, by file name. |
| `python_code.py` | 220 | Method | `PythonSummary.python_requires(self)` |  |
| `python_code.py` | 224 | Function | `is_test_path(path: str)` |  |
| `python_code.py` | 234 | Function | `header_sections(docstring: str)` | Every 'Title' over a line of dashes, with its text: line breaks and indentation kept, blank edges trimmed. |
| `python_code.py` | 253 | Function | `as_paragraph(text: str)` | Section text joined into one line, for a summary or a table cell. |
| `python_code.py` | 258 | Function | `statements(text: str)` | Separate statements of six-section header text: a line at the margin starts one, lines indented less than four spaces continue it, and a blank line or a code line (four or more spaces) ends it. |
| `python_code.py` | 279 | Function | `paragraphs(text: str)` | Blank-line-separated paragraphs of section text, each joined into one line. |
| `python_code.py` | 316 | Function | `shorten(text: str, limit: int)` | text, or its longest leading clause that fits in limit and closes its brackets; else cut at a word with an ellipsis. |
| `python_code.py` | 340 | Function | `first_sentence(text: str)` |  |
| `python_code.py` | 347 | Function | `describe_docstring(docstring: str)` | (summary, purpose, sections) from a module docstring; see Settings / parameters above. |
| `python_code.py` | 392 | Function | `static_text(node: ast.AST \| None, names: dict[str, str] \| None=None)` | The text an expression always produces, without running it, or None when that needs the program to run. Handled. |
| `python_code.py` | 459 | Function | `analyze_module(root: Path, relative: PurePosixPath, imported: dict[str, str] \| None=None)` |  |
| `python_code.py` | 556 | Function | `analyze_python(root: Path, files: list[PurePosixPath] \| tuple[PurePosixPath, ...])` |  |
| `scan.py` | 96 | Class | `Component()` |  |
| `scan.py` | 104 | Class | `ProjectScan()` |  |
| `scan.py` | 122 | Method | `ProjectScan.has_window(self)` |  |
| `scan.py` | 126 | Method | `ProjectScan.has_command_line(self)` |  |
| `scan.py` | 130 | Method | `ProjectScan.entry_point(self)` |  |
| `scan.py` | 134 | Method | `ProjectScan.has_readme(self)` |  |
| `scan.py` | 137 | Method | `ProjectScan.module(self, path: str)` |  |
| `scan.py` | 140 | Method | `ProjectScan.bcc_module(self, path: str)` |  |
| `scan.py` | 144 | Method | `ProjectScan.project_type(self)` |  |
| `scan.py` | 162 | Method | `ProjectScan.run_command(self)` | How the entry point is started: python PATH, quoted when the path has a space; "" without one. |
| `scan.py` | 170 | Method | `ProjectScan.example_command(self)` | The first python command in the entry point's Examples that adds something to run_command; else "". |
| `scan.py` | 180 | Method | `ProjectScan.description_and_source(self)` |  |
| `scan.py` | 192 | Method | `ProjectScan.description(self)` |  |
| `scan.py` | 196 | Function | `validate_root(root: Path)` |  |
| `scan.py` | 205 | Function | `readable_name(folder: str)` |  |
| `scan.py` | 256 | Function | `scan_project(root: Path, gitignore: bool=False)` |  |
| `README.md` |  | File |  | Documentation for this folder |

#### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- 8 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 7 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `ast`, `collections`, `dataclasses`, `datetime`, `json`, `os`, `pathlib`, `re`, `sys`, `tomllib`, `unicodedata`.
- Third-party imports are a guess: anything neither standard library nor internal (`project`, `version`).
- Identity: name from `README.md`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Reusable library (Python modules with no entry point).
- Scanned 2026-12-22 08:09:33 PM Eastern Standard Time by ReadmeBuilder 3.6.0.

### Testing

No test modules found: no file under tests/ or test/ and none named test_*.py or *_test.py.

### Known Limitations

> **To do:** Record what the project does not do or does not handle.

### Version History

No changelog was found.

### Author

> **To do:** Name the author or maintainer.

### License

See `../../../LICENSE.md`: no license in the project folder, so the repository root's license applies.

## tests/

### Overview

The automated test suite. Every test builds its own small project in a temporary folder, runs ReadmeBuilder's code against it, and removes it afterwards, so the suite never depends on or changes files outside that folder. It uses only the standard library's `unittest`.

| At a glance |  |
|---|---|
| Python | 3 |
| Dependencies | third-party: cli, documents, gui, project, version |
| Project type | Reusable library, Test-heavy project |
| Interface | Python library |
| Network | none imported by name in non-test code |
| Tests | 152 tests in 16 files |
| License | ../../../LICENSE.md |

### Quick Start

1. Install Python 3.
2. Copy the `95_Tooling/ReadmeBuilder/tests` folder anywhere and open a terminal in it.
3. Run the test suite: `python -m unittest` (exit status 0 on success).

### Features

- Written in Python
- No network module (socket, ssl, http, urllib, requests, and similar) is imported by name in non-test code
- Automated tests: 152 tests in 16 files

### Requirements

- Python 3
- Third-party packages imported: `cli`, `documents`, `gui`, `project`, `version`

### Installation

> **To do:** Explain how to install the project.

### Usage

> **To do:** Show how to run or use the project.

### Configuration

No environment variables or configuration files were found.

### Project Structure

| Path | What it is |
|---|---|
| `README.md` | This README. |
| `support.py` | Holds the setup the test files share. |
| `test_bcc_code.py` | Verifies project/bcc_code.py and where its results appear. |
| `test_cli.py` | Verifies the command line end to end by running run.py as a separate process. |
| `test_documents.py` | Verifies the files a run writes (documents/) from the scan (project/scan.py): readable project names. |
| `test_files.py` | Verifies which files a scan describes and how the tree is drawn (project/files.py). |
| `test_git.py` | Verifies project/git.py and the optional .gitignore filter in project/files.py. |
| `test_guide.py` | Verifies documents/guide.py, the 200-level reading guide. |
| `test_keep.py` | Verifies documents/keep.py and the drafts that use it: named and unnamed keep blocks are found with their section. |
| `test_kinds.py` | Verifies project/kinds.py names every file type it lists. |
| `test_metadata.py` | Verifies what project/metadata.py finds a project saying about itself. |
| `test_publication.py` | Verifies publishing in documents/build.py: by default one README.md and nothing else. |
| `test_purpose.py` | Verifies documents/purpose.py: every rule in RULES is detected from an import, a file name, or a file type. |
| `test_python_code.py` | Verifies the Python analysis (project/python_code.py). |
| `test_template.py` | Verifies documents/template.py and templated drafts. |
| `test_window.py` | Verifies the window in gui/window.py without a display. |
| `test_wording.py` | Verifies documents/wording.py, the 0-200 wording slider: position 100 writes the standard wording with nothing added. |
| `test_write.py` | Verifies documents/write.py: a plan is written all-or-nothing. |

```text
tests/
├── README.md
├── support.py
├── test_bcc_code.py
├── test_cli.py
├── test_documents.py
├── test_files.py
├── test_git.py
├── test_guide.py
├── test_keep.py
├── test_kinds.py
├── test_metadata.py
├── test_publication.py
├── test_purpose.py
├── test_python_code.py
├── test_template.py
├── test_window.py
├── test_wording.py
└── test_write.py
```

### How It Works

| Module | Role |
|---|---|
| `support.py` | Holds the setup the test files share. |

Standard-library modules used: `pathlib`, `sys`, `tempfile`, `unittest`.

Third-party modules imported: `cli`, `documents`, `gui`, `project`, `version`.

#### Where to go next

| Where | Why |
|---|---|
| `python -m unittest` | Run the project's automated checks. |

#### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `support.py` |  | Module |  | Hold the setup the test files share: put the application folder on sys.path so tests import project/, documents/, cli.py, and version.py the way run.py does, and build small throwaway projects. |
| `support.py` | 55 | Class | `ProjectCase(unittest.TestCase)` |  |
| `support.py` | 56 | Method | `ProjectCase.setUp(self)` |  |
| `support.py` | 63 | Method | `ProjectCase.write(self, files: dict)` |  |
| `README.md` |  | File |  | Documentation for this folder |

#### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- 18 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 17 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `pathlib`, `sys`, `tempfile`, `unittest`.
- Internal imports (the project's own modules and folders): `support`.
- Third-party imports are a guess: anything neither standard library nor internal (`cli`, `documents`, `gui`, `project`, `version`).
- Tests are functions whose names start with test in test files: 152 in 16 files.
- Identity: name from `README.md`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Reusable library (Python modules with no entry point); Test-heavy project (16 test files for 1 source modules).
- Scanned 2026-12-22 08:09:33 PM Eastern Standard Time by ReadmeBuilder 3.6.0.

### Testing

```bash
python -m unittest
```

152 tests in 16 test files (functions named test* in test files, counted from the syntax tree; no run is recorded).

| Test file | Tests |
|---|---|
| `test_bcc_code.py` | 2 |
| `test_cli.py` | 15 |
| `test_documents.py` | 38 |
| `test_files.py` | 9 |
| `test_git.py` | 5 |
| `test_guide.py` | 11 |
| `test_keep.py` | 4 |
| `test_kinds.py` | 4 |
| `test_metadata.py` | 7 |
| `test_publication.py` | 6 |
| `test_purpose.py` | 4 |
| `test_python_code.py` | 18 |
| `test_template.py` | 2 |
| `test_window.py` | 11 |
| `test_wording.py` | 10 |
| `test_write.py` | 6 |

### Known Limitations

> **To do:** Record what the project does not do or does not handle.

### Version History

No changelog was found.

### Author

> **To do:** Name the author or maintainer.

### License

See `../../../LICENSE.md`: no license in the project folder, so the repository root's license applies.
