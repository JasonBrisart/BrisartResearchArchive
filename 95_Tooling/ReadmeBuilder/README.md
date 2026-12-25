<!-- Written by ReadmeBuilder v3.10.0 on 2026-12-24 11:53:24 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# ReadmeBuilder

Version 3.10.0 · Jason Brisart · Brisart Research Archive

**Contents:** [Overview](#overview) · [Quick Start](#quick-start) · [Features](#features) · [Requirements](#requirements) · [Installation](#installation) · [Usage](#usage) · [Configuration](#configuration) · [Project Structure](#project-structure) · [How It Works](#how-it-works) · [Testing](#testing) · [Known Limitations](#known-limitations) · [Version History](#version-history) · [Author](#author) · [License](#license)

## Overview

ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. It reads the code the way Python does, takes the project's name, version, author, purpose, options, examples, tests, and limitations from what the files already say, reads what the code itself does (the files it reads and writes, the databases, web addresses, and programs it uses, the steps it takes and the options that turn them on) to fill the gaps the documentation leaves, and lays them out in the Brisart README Standard: the same fourteen sections every time, from Overview and Quick Start to How It Works and License, or in a template of your own. Text you mark to keep survives every regeneration. It checks the READMEs a project already has, including facts that have drifted from the code and claims the code contradicts, can run that check in CI across every project in a monorepo, shows how a new draft differs from the current README, and can draft a README for every folder or one collection README for several projects. Start it with run.py: with project folders it runs from the command line, and without them it opens the desktop window.

| At a glance |  |
|---|---|
| Version | 3.10.0 |
| Python | 3.10 or newer |
| Dependencies | standard library only |
| Kind of project | Documentation generator |
| Interface | desktop window and command line |
| Network | works offline (imports no network module) |
| Tests | 202 tests in 20 files |
| License | ../../LICENSE.md |

## Quick Start

1. Install Python 3.10 or newer.
2. Get the code from https://github.com/JasonBrisart/BrisartResearchArchive and open the `95_Tooling/ReadmeBuilder` folder.
3. Nothing else to install: it uses only the Python standard library, with no third-party packages.
4. Run `python run.py` with no arguments to open the window, or pass arguments to use it from the command line (see Usage).
5. Run the test suite with `python -m unittest discover -s tests`; it exits with status 0 when every test passes.

## Features

- Writes a README for every folder, describing only that folder (`--folders`)
- Writes README.md, ready to publish, instead of the draft, analysis, and manifest (`--publish`)
- Leaves out files and folders the project's .gitignore rules ignore (`--gitignore`)
- Treats each folder as a place to search: uses every project found inside it (`--discover`)
- Checks existing README.md files without writing (`--check`)
- Prints how the draft differs from the existing README.md and writes nothing (`--diff`)
- Prints the README draft and the paths it would write, and writes nothing (`--preview`)
- Saves these settings to .readmebuilder.json in the first project folder (`--save-settings`)
- Reads and parses every file again instead of reusing what earlier scans remembered (`--no-cache`)
- Prints the Brisart README Standard (`--standard`)

## Requirements

- Python 3.10 or newer
- No third-party packages
- tkinter, for the desktop window; the command line works without it

## Installation

There is no install step and nothing to pip install. It uses only the standard library, so it runs from wherever the folder is.

## Usage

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
| `--nested` | With --discover, also use projects that sit inside another project found. |
| `--check` | Check existing README.md files without writing; exit 1 if missing or stale. |
| `--json` | With --check, print the results as one JSON object instead of text. |
| `--diff` | Print how the draft differs from the existing README.md and write nothing; exit 1 if they differ. |
| `--preview` | Print the README draft and the paths it would write, and write nothing. |
| `--save-settings` | Save these settings to .readmebuilder.json in the first project folder, then exit. |
| `--no-settings` | Ignore a saved .readmebuilder.json. |
| `--workers` | Threads used to read files and scan projects: 1 for one at a time; default automatic. |
| `--no-cache` | Read and parse every file again instead of reusing what earlier scans remembered. |
| `--standard` | Print the Brisart README Standard and exit. |
| `--version` | Print the name and version, then exit. |

## Configuration

It reads these environment variables: `APPDATA`, `LOCALAPPDATA`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`.

Saved settings go in `.readmebuilder.json` (`SETTINGS_FILENAME` in `version.py`) in the project folder. The file appears only once settings have been saved.

## Project Structure

| Path | What it is |
|---|---|
| `docs/` | Holds `docs/CHANGELOG.md` (readmeBuilder Changelog) and `docs/README_STANDARD.md` (the Brisart README Standard). |
| `documents/` | Holds the code that holds the choices a person makes for one draft and more. |
| `gui/` | The desktop window. |
| `project/` | Holds the code that scans a project once, decides which files of a project ReadmeBuilder looks at, and more. |
| `tests/` | Holds the code that holds the setup the test files share and more. |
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
│   ├── claims.py
│   ├── collection.py
│   ├── folders.py
│   ├── guide.py
│   ├── keep.py
│   ├── manifest.py
│   ├── markdown.py
│   ├── narrative.py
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
│   ├── behaviour.py
│   ├── cache.py
│   ├── files.py
│   ├── git.py
│   ├── kinds.py
│   ├── metadata.py
│   ├── parallel.py
│   ├── python_code.py
│   ├── README.md
│   └── scan.py
├── tests/
│   ├── README.md
│   ├── support.py
│   ├── test_bcc_code.py
│   ├── test_behaviour.py
│   ├── test_cache.py
│   ├── test_cli.py
│   ├── test_documents.py
│   ├── test_files.py
│   ├── test_git.py
│   ├── test_guide.py
│   ├── test_keep.py
│   ├── test_kinds.py
│   ├── test_metadata.py
│   ├── test_narrative.py
│   ├── test_parallel.py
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

## How It Works

The program starts in `run.py`, which imports `cli.py`. The modules below do the rest of the work.

### What happens when you run it

1. With `--standard`, it prints the Brisart README Standard — `render_standard` in `documents/standard.py`.
2. Resolves options from `.readmebuilder.json` — `resolve_options` in `cli.py`.
3. With `--save-settings`, it saves these settings to .readmebuilder.json in the first project folder — `save_settings` in `documents/build.py`.
4. With `--check`, it checks existing README.md files without writing — `run_check` in `cli.py`.
5. With `--diff`, it prints how the draft differs from the existing README.md and writes nothing — `run_diff` in `cli.py`.
6. Writes a plan — `write_plan` in `documents/build.py`.

### What it reads, writes, and connects to

| What it does | Where in the code |
|---|---|
| Reads `.readmebuilder.json` | `documents/preferences.py:234` |
| Reads files | `documents/template.py:67`, `documents/write.py:165`, `project/bcc_code.py:116`, and 3 more |
| Deletes files | `documents/write.py:88`, `project/cache.py:136`, `project/cache.py:284` |
| Copies files | `documents/write.py:201` |
| Runs other programs | `gui/window.py:378` |
| Runs `open` | `gui/window.py:380` |
| Runs `xdg-open` | `gui/window.py:382` |
| Reads the `*.json` files in `scans` | `project/cache.py:134` |
| Deletes files and folders | `project/cache.py:141`, `project/cache.py:348` |
| Lists files in folders | `project/files.py:157`, `project/files.py:176`, `project/files.py:246`, and 1 more |
| Reads `README.md` | `project/metadata.py:149` |

| Module | Role |
|---|---|
| `documents/analysis.py` | Writes README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `documents/build.py` | Produces a run's files the way both the command line and the window do. |
| `documents/check.py` | Checks every README.md already in the project against the project as it is now. |
| `documents/claims.py` | Holds what a README says about the code up against what the code does. |
| `documents/collection.py` | Describes several projects in one document. |
| `documents/folders.py` | Writes a README draft for each folder of a project, describing only that folder. |
| `documents/guide.py` | Writes the README's code guide at one of 200 detail levels. |
| `documents/keep.py` | Carries hand-written text from an existing README.md into the next draft. |
| `documents/manifest.py` | Builds README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/markdown.py` | Writes text taken from a scanned project into Markdown safely and consistently. |
| `documents/narrative.py` | Turns what the code does (project/behaviour.py) into sentences a person would write. |
| `documents/preferences.py` | Holds the choices a person makes for one draft. |
| `documents/purpose.py` | Infers what kind of project a scan describes. |
| `documents/readme.py` | Writes README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/standard.py` | Defines the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/template.py` | Lays a project README draft out in a template the author supplies, for a project that must match a house layout. |
| `documents/wording.py` | Sets how technical a README draft sounds, at one of 201 positions from 0. |
| `documents/write.py` | Puts a planned set of files on disk so that a run either changes every file it planned or none of them. |
| `gui/window.py` | The desktop window. |
| `project/bcc_code.py` | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `project/behaviour.py` | Reads what a project's Python code does when it runs, from the syntax tree and without running it. |
| `project/cache.py` | Remember what ReadmeBuilder learned from each Python file. |
| `project/files.py` | Decides which files of a project ReadmeBuilder looks at, and draws the project's folder tree, in one walk of the folder. |
| `project/git.py` | Answers the two questions ReadmeBuilder asks about Git without running Git. |
| `project/kinds.py` | Names what a file is from its name and extension alone. |
| `project/metadata.py` | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `project/parallel.py` | Runs independent parts of a run on several threads and hands back their results in the order given. |
| `project/python_code.py` | Reads a project's Python files the way Python itself does, through the ast module, and reports what a README needs… |
| `project/scan.py` | Scans a project once and holds everything the documents describe (ProjectScan). |
| `cli.py` | Runs ReadmeBuilder from the command line. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files. |
| `version.py` | Is the one place where ReadmeBuilder's identity and version are written. |

From the standard library it uses `argparse`, `ast`, `bisect`, `collections`, `concurrent`, `dataclasses`, `datetime`, `difflib`, `functools`, `hashlib`, `io`, `json`, `os`, `pathlib`, `posixpath`, `queue`, `re`, `shutil`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `time`, `tkinter`, `tokenize`, `tomllib`, and `unicodedata`.

### Where to go next

| Where | Why |
|---|---|
| `run.py` | Start here to run the program; see Usage for arguments. |
| `docs/CHANGELOG.md` | Release history and changes. |
| `docs/README.md` | Project documentation or guidance. |
| `docs/README_STANDARD.md` | The Brisart README Standard. |
| `python -m unittest discover -s tests` | Run the project's automated checks. |

### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `run.py` |  | Module |  | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. |
| `cli.py` |  | Module |  | Runs ReadmeBuilder from the command line: reads the arguments and saved settings, then writes the README draft, its analysis, and its manifest for the given project folder. |
| `cli.py` | 164 | Function | `build_parser()` |  |
| `cli.py` | 243 | Function | `resolve_options(args, folders: list[Path])` | The options for this run: saved settings first, then whatever the command line gives explicitly. |
| `cli.py` | 288 | Class | `ProgressLine()` | Shows a run's progress (project/parallel.py Progress) as one line on stderr that rewrites itself. Only on an interactive terminal. |
| `cli.py` | 317 | Method | `ProgressLine.clear(self)` |  |
| `cli.py` | 325 | Function | `summary_text(projects: int, seconds: float, plan=None)` | The closing line: how many projects, how long, how many threads, and how many files were reused. |
| `cli.py` | 334 | Function | `run_check(folders: list[Path], options: ReadmeOptions, as_json: bool, progress=None)` |  |
| `cli.py` | 400 | Function | `run_diff(folders: list[Path], output: Path \| None, folder_drafts: bool, title: str \| None, options: ReadmeOptions, progress=None)` |  |
| `cli.py` | 425 | Function | `main(argv: list[str] \| None=None)` |  |
| `version.py` |  | Module |  | Is the one place where ReadmeBuilder's identity and version are written: its name, version, author, affiliation, and the repository that holds it, followed by the names of the files it writes. |
| `documents/analysis.py` |  | Module |  | Writes README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `documents/analysis.py` | 129 | Function | `build_analysis(scan: ProjectScan, draft: DraftReadme, checks: tuple[ReadmeCheck, ...], folder_drafts: tuple[str, ...], options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` |  | Module |  | Produces a run's files the way both the command line and the window do. |
| `documents/build.py` | 149 | Class | `Plan(list)` | [(path, text), ...] a run would write, in order, and dropped: [(README.md, block names), ...], the kept blocks of existing README.md files that the new text does not carry. |
| `documents/build.py` | 165 | Method | `Plan.count(self, scan)` | Adds one scan's module and cache counts; returns the plan. |
| `documents/build.py` | 180 | Function | `lost_blocks_text(plan)` | The warning for kept blocks a plan would drop, one line per README.md; "" when it drops none. |
| `documents/build.py` | 194 | Class | `ExistingReadme(FileExistsError)` | Publishing would replace README.md files that already exist; paths lists them. |
| `documents/build.py` | 203 | Function | `published(text: str)` | A draft as README.md: its first-line comment says it was written, not that it waits to be saved. |
| `documents/build.py` | 251 | Class | `ProjectsFailed(ValueError)` | Some projects of a run could not be read; failures lists (folder, reason) for each, and nothing was written. |
| `documents/build.py` | 284 | Function | `create_readme_draft(root: Path, output_dir: Path \| None=None, folders: bool=False, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 302 | Function | `display_name(root: Path, common: Path \| None)` | How a project is named in progress and failure lines: its path inside the folder the projects share. |
| `documents/build.py` | 370 | Function | `create_collection_draft(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 375 | Function | `plan_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None, publish: bool=False, artifacts: bool=False, progress=None)` |  |
| `documents/build.py` | 386 | Function | `existing_readmes(plan: Plan)` | The README.md files a plan would replace. |
| `documents/check.py` |  | Module |  | Checks every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks. |
| `documents/check.py` | 127 | Class | `ReadmeCheck()` |  |
| `documents/check.py` | 138 | Method | `ReadmeCheck.clean(self)` |  |
| `documents/check.py` | 142 | Method | `ReadmeCheck.as_dict(self)` |  |
| `documents/check.py` | 254 | Function | `drifted_facts(scan: ProjectScan, text: str)` | Facts a root README states that the project no longer matches: test counts, the test table, options, Python. |
| `documents/check.py` | 290 | Function | `draft_diff(existing: str, draft: str, name: str='README.md')` | A unified diff from existing to draft, leaving out either one's ReadmeBuilder first-line comment; "" when they match. |
| `documents/check.py` | 299 | Function | `check_readmes(scan: ProjectScan)` |  |
| `documents/claims.py` |  | Module |  | Holds what a README says about the code up against what the code does, so a draft never repeats a claim the code contradicts and a check of an existing README reports it. |
| `documents/claims.py` | 83 | Function | `code_claims(scan: ProjectScan, prose: str)` | What a README says about the code that the code itself contradicts. |
| `documents/claims.py` | 120 | Function | `uncontradicted(scan: ProjectScan, text: str)` | text without the sentences that claim something the code contradicts; "" when none is left. |
| `documents/collection.py` |  | Module |  | Describes several projects in one document. |
| `documents/collection.py` | 79 | Class | `ProjectPart()` |  |
| `documents/collection.py` | 86 | Function | `demote(text: str)` |  |
| `documents/collection.py` | 101 | Function | `collection_title(common_folder: str)` |  |
| `documents/collection.py` | 105 | Function | `build_collection(parts: list[ProjectPart], title: str, created: str, root: str \| None, options: ReadmeOptions \| None=None)` |  |
| `documents/folders.py` |  | Module |  | Writes a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project. |
| `documents/folders.py` | 155 | Function | `composed_lead(scan: ProjectScan, folder: PurePosixPath)` | A one-sentence lead for a folder with no README of its own to quote: its one documented module's summary; else how many modules it holds and the ones the rest of the project imports most. |
| `documents/folders.py` | 189 | Function | `file_summary(scan: ProjectScan, path: PurePosixPath)` | A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py). |
| `documents/folders.py` | 206 | Function | `folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool=True)` |  |
| `documents/folders.py` | 222 | Function | `folder_role(scan: ProjectScan, folder: str)` | What a top-level folder is for: its README lead, else the summary of its first documented module; "" when neither exists. |
| `documents/folders.py` | 247 | Function | `module_links(scan: ProjectScan)` | File path to the set of project files it imports. |
| `documents/folders.py` | 256 | Class | `FolderDraft()` | One folder's draft and the facts it was written from, for the folder's analysis and manifest. |
| `documents/folders.py` | 268 | Function | `folder_drafts(scan: ProjectScan)` |  |
| `documents/folders.py` | 318 | Function | `folder_analysis(scan: ProjectScan, draft: FolderDraft)` | README_ANALYSIS.md for one folder: where each part of that folder's README came from. |
| `documents/folders.py` | 349 | Function | `folder_manifest(scan: ProjectScan, draft: FolderDraft)` | README_BUILDER_MANIFEST.json for one folder: the same facts as data. |
| `documents/guide.py` |  | Module |  | Writes the README's code guide at one of 200 detail levels. |
| `documents/guide.py` | 118 | Class | `Finding()` |  |
| `documents/guide.py` | 127 | Function | `findings(scan: ProjectScan)` |  |
| `documents/guide.py` | 244 | Function | `tour(scan: ProjectScan, describe: bool=True)` | The Tour: what the program is, how to use it, what it is for, and what to keep in mind; nothing else. describe=False leaves out "What it is" when the README's Overview already says it. |
| `documents/guide.py` | 268 | Function | `reading_guide(scan: ProjectScan, level: int, describe: bool=True)` |  |
| `documents/guide.py` | 313 | Function | `describe_level(level: int)` | The line under the detail slider: which voice the level uses and what it adds. |
| `documents/keep.py` |  | Module |  | Carries hand-written text from an existing README.md into the next draft. |
| `documents/keep.py` | 66 | Class | `KeptBlock()` |  |
| `documents/keep.py` | 73 | Function | `kept_blocks(text: str)` |  |
| `documents/keep.py` | 113 | Function | `place(sections: list[tuple[str, list[str]]], blocks)` | Append each block to its section's body in place; return the blocks that could not be placed. |
| `documents/keep.py` | 128 | Function | `dropped(old_text: str, new_text: str)` | The names of the closed keep blocks in old_text whose text new_text does not carry unchanged. |
| `documents/manifest.py` |  | Module |  | Builds README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/manifest.py` | 95 | Function | `build_manifest(scan: ProjectScan, draft: DraftReadme, checks, folder_drafts, options: ReadmeOptions \| None=None)` |  |
| `documents/markdown.py` |  | Module |  | Writes text taken from a scanned project into Markdown safely and consistently. |
| `documents/markdown.py` | 61 | Function | `code(text: str)` |  |
| `documents/markdown.py` | 68 | Function | `fenced(text: str, language: str='')` |  |
| `documents/markdown.py` | 73 | Function | `cell(text: str)` |  |
| `documents/markdown.py` | 77 | Function | `table(header: tuple[str, ...], rows: list[tuple[str, ...]])` |  |
| `documents/markdown.py` | 85 | Function | `todo(text: str)` |  |
| `documents/markdown.py` | 89 | Function | `section_blocks(text: str)` |  |
| `documents/narrative.py` |  | Module |  | Turns what the code does (project/behaviour.py) into sentences a person would write. |
| `documents/narrative.py` | 243 | Class | `Phrase()` |  |
| `documents/narrative.py` | 248 | Method | `Phrase.third(self)` | The phrase after "it": the first verb and any verb joined on by "and", "or", or "then" take an -s. |
| `documents/narrative.py` | 254 | Method | `Phrase.base(self)` |  |
| `documents/narrative.py` | 258 | Function | `verb_led(text: str)` | True when text starts with a verb in the form that follows "it": "Saves readings ...", "Runs ...". |
| `documents/narrative.py` | 263 | Function | `first_clause(text: str)` | A verb-led summary up to its second verb, without the full stop: "Saves X and exports Y." gives "saves X". |
| `documents/narrative.py` | 274 | Function | `as_description(text: str)` | An instruction turned into a description, for any verb in VERBS: "upload the report" reads "Uploads the report". |
| `documents/narrative.py` | 362 | Function | `phrase(scan: ProjectScan, name: str, actions, plain: bool=False)` | What one function does, from its name and its effects; None when neither says anything. |
| `documents/narrative.py` | 393 | Function | `plural_word(count: int, word: str)` |  |
| `documents/narrative.py` | 429 | Function | `code_summary(scan: ProjectScan, module: ModuleInfo)` | What the code of module does, in one sentence; "" when the code does not say. |
| `documents/narrative.py` | 465 | Function | `is_vague(text: str)` | True for a description of one word ("Helpers.", "Utilities."): it names a topic without saying what the code does, so it gives way to what the code shows, and stays only when the code shows nothing. |
| `documents/narrative.py` | 475 | Function | `module_summary(scan: ProjectScan, module: ModuleInfo)` | The author's summary when there is one, else what the code shows. |
| `documents/preferences.py` |  | Module |  | Holds the choices a person makes for one draft. |
| `documents/preferences.py` | 101 | Function | `audience_levels(name: str)` |  |
| `documents/preferences.py` | 108 | Function | `audience_of(detail: int, wording: int)` |  |
| `documents/preferences.py` | 122 | Function | `arrange(names)` | A full section order: the given titles first, as given, then the rest in standard order. |
| `documents/preferences.py` | 130 | Class | `ReadmeOptions()` |  |
| `documents/preferences.py` | 153 | Method | `ReadmeOptions.ordered(self)` |  |
| `documents/preferences.py` | 157 | Method | `ReadmeOptions.audience(self)` |  |
| `documents/preferences.py` | 161 | Method | `ReadmeOptions.selected(self)` |  |
| `documents/preferences.py` | 171 | Class | `SavedSettings()` |  |
| `documents/preferences.py` | 177 | Function | `settings_data(options: ReadmeOptions, folders: bool, folder: Path)` | The JSON object SETTINGS_FILENAME holds; a template inside folder is stored relative to it. |
| `documents/preferences.py` | 192 | Function | `parse_settings(data, folder: Path)` | Validates a settings object read from folder/SETTINGS_FILENAME; raise ValueError naming the problem. |
| `documents/preferences.py` | 226 | Function | `read_settings(folder: Path)` | The settings saved in folder, or None when it has no settings file. |
| `documents/purpose.py` |  | Module |  | Infers what kind of project a scan describes. |
| `documents/purpose.py` | 81 | Class | `Purpose()` |  |
| `documents/purpose.py` | 86 | Function | `detect_purposes(scan: ProjectScan)` |  |
| `documents/purpose.py` | 139 | Function | `kind_of_project(scan: ProjectScan)` | What the project is, as one phrase for the at-a-glance table: what it does, without the interfaces the Interface row already names; the interfaces only when nothing else was found. |
| `documents/readme.py` |  | Module |  | Writes README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/readme.py` | 207 | Class | `DraftReadme()` |  |
| `documents/readme.py` | 215 | Function | `brief(text: str)` | A summary short enough for a table cell: its longest whole leading clause under BRIEF_CHARS (shorten). |
| `documents/readme.py` | 220 | Function | `plural(count: int, word: str)` |  |
| `documents/readme.py` | 655 | Function | `build_readme(scan: ProjectScan, options: ReadmeOptions \| None=None)` |  |
| `documents/standard.py` |  | Module |  | Defines the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/standard.py` | 65 | Class | `Section()` |  |
| `documents/standard.py` | 172 | Function | `slug(title: str)` |  |
| `documents/standard.py` | 176 | Function | `render_standard()` |  |
| `documents/template.py` |  | Module |  | Lays a project README draft out in a template the author supplies, for a project that must match a house layout (a journal's software-availability page, a department's README format). |
| `documents/template.py` | 62 | Function | `load_template(path: str \| Path)` |  |
| `documents/template.py` | 88 | Function | `placeholders(text: str)` |  |
| `documents/template.py` | 92 | Function | `named_sections(text: str)` | The standard sections a template places by name, in template order. |
| `documents/template.py` | 97 | Function | `placed_sections(text: str, selected)` | The included sections that appear in the rendered draft, in the order they appear. |
| `documents/template.py` | 112 | Function | `render(text: str, title: str, byline: str, contents: str, sections: dict[str, str])` |  |
| `documents/wording.py` |  | Module |  | Sets how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |
| `documents/wording.py` | 282 | Function | `band_of(level: int)` |  |
| `documents/wording.py` | 287 | Function | `say(key: str, level: int=DEFAULT, **values)` |  |
| `documents/wording.py` | 291 | Function | `glossary(text: str, level: int)` |  |
| `documents/wording.py` | 368 | Function | `technical_notes(scan: ProjectScan, level: int)` |  |
| `documents/wording.py` | 376 | Function | `describe_level(level: int)` | The line under the wording slider: the voice and what the position adds. |
| `documents/wording.py` | 401 | Function | `third_person(verb: str)` | verb as it reads after "it": run -> runs, do -> does, copy -> copies; capitalised when verb was. |
| `documents/wording.py` | 418 | Function | `described(text: str)` | A summary written as an instruction ("Run the tool.") turned into a description ("Runs the tool."). Only a first word in IMPERATIVES (or be, have, do, go). |
| `documents/write.py` |  | Module |  | Puts a planned set of files on disk so that a run either changes every file it planned or none of them, even when a write fails part way or the program is stopped in the middle. |
| `documents/write.py` | 93 | Function | `atomic_write(path: Path, text: str)` |  |
| `documents/write.py` | 103 | Function | `preflight(plan)` | Refuses a plan that cannot be written as a whole, before anything is written. |
| `documents/write.py` | 160 | Function | `recover(root: Path)` |  |
| `documents/write.py` | 182 | Function | `commit(plan)` |  |
| `gui/window.py` |  | Module |  | The desktop window. |
| `gui/window.py` | 169 | Function | `moved(order, index: int, position: int)` | order with the item at index moved to position (1-based, clamped to the list). |
| `gui/window.py` | 179 | Function | `section_rows(order, included)` |  |
| `gui/window.py` | 183 | Function | `confirm_text(plan, options: ReadmeOptions)` | The question asked before writing a plan: where, which files, and with what settings. |
| `gui/window.py` | 197 | Function | `replace_text(paths)` | The question asked before an existing README.md is replaced; Yes replaces, No writes nothing. |
| `gui/window.py` | 209 | Function | `project_choices(base: Path, found)` | The rows of the project chooser (project/files.py found_row) and the indices selected at first. |
| `gui/window.py` | 217 | Function | `projects_intro(base: Path, found)` | The line above the project chooser: how many were found, what is selected first and why, and how to change it. |
| `gui/window.py` | 234 | Function | `no_projects_text(base: Path)` |  |
| `gui/window.py` | 243 | Function | `progress_line(kind: str, progress, elapsed: float)` | The line beside the progress bar: the latest Progress (project/parallel.py), or, before the first one arrives, what the run is doing and for how long. |
| `gui/window.py` | 251 | Function | `bar_value(progress)` | How full the progress bar is, 0-100, or None when the total is not known yet (the bar then just moves). |
| `gui/window.py` | 258 | Function | `ready_text(plan, seconds: float)` | The status after a preview: how many files, how long, and how much of the scan was reused. |
| `gui/window.py` | 267 | Function | `stopped_text(seconds: float)` |  |
| `project/bcc_code.py` |  | Module |  | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `project/bcc_code.py` | 72 | Class | `BccJob()` |  |
| `project/bcc_code.py` | 79 | Class | `BccModule()` |  |
| `project/bcc_code.py` | 110 | Function | `analyze_bcc_file(root: Path, relative: PurePosixPath)` |  |
| `project/bcc_code.py` | 127 | Function | `analyze_bcc(root: Path, files)` |  |
| `project/behaviour.py` |  | Module |  | Reads what a project's Python code does when it runs, from the syntax tree and without running it. |
| `project/behaviour.py` | 180 | Class | `Action()` |  |
| `project/behaviour.py` | 189 | Class | `Call()` |  |
| `project/behaviour.py` | 199 | Class | `Behaviour()` |  |
| `project/behaviour.py` | 289 | Method | `_Reader.define(self, node, name: str)` |  |
| `project/behaviour.py` | 307 | Method | `_Reader.where(self, line: int)` |  |
| `project/behaviour.py` | 315 | Method | `_Reader.local(self, name: str)` |  |
| `project/behaviour.py` | 327 | Method | `_Reader.value(self, node: ast.AST \| None)` | A call argument written as a target: a literal, @param, @args.dest, $CONSTANT, or "" when unknown. |
| `project/behaviour.py` | 377 | Method | `_Reader.mode(self, node: ast.Call, position: int)` | The mode text of an open()-style call, from its position or mode= keyword. |
| `project/behaviour.py` | 383 | Method | `_Reader.add(self, kind: str, target: str='', detail: str='', line: int=0)` |  |
| `project/behaviour.py` | 387 | Method | `_Reader.wanted(self, node: ast.Call)` | False for a call that can be neither an action nor a call to remember: most calls are methods of local objects (items.append, text.split), and are skipped before any other work. |
| `project/behaviour.py` | 402 | Method | `_Reader.call(self, node: ast.Call, when: tuple[str, ...])` |  |
| `project/cache.py` |  | Module |  | Remember what ReadmeBuilder learned from each Python file, so a file that has not changed since the last scan is not read and parsed again. |
| `project/cache.py` | 95 | Function | `set_enabled(enabled: bool)` |  |
| `project/cache.py` | 99 | Function | `enabled()` |  |
| `project/cache.py` | 103 | Function | `data_folder()` | ReadmeBuilder's own folder in the shared Brisart Research Archive folder of this user's profile: %APPDATA%\Brisart Research Archive\ReadmeBuilder on Windows. |
| `project/cache.py` | 114 | Function | `folder()` | Where the scan files are kept on this computer. |
| `project/cache.py` | 119 | Function | `legacy_folders()` | Where 3.8.0 and 3.8.1 kept scan files; tidy_legacy() removes them. |
| `project/cache.py` | 128 | Function | `tidy_legacy()` | Delete the scan files earlier versions left in the old cache folders, then those folders if they are empty. |
| `project/cache.py` | 150 | Function | `encode(module: ModuleInfo)` |  |
| `project/cache.py` | 192 | Function | `decode(data: dict)` | A ModuleInfo from encode's form; raises (KeyError, TypeError, ValueError) when data is not one. |
| `project/cache.py` | 235 | Class | `ScanCache()` | The remembered modules of one project folder, for one scan. |
| `project/cache.py` | 244 | Method | `ScanCache.get(self, relative: str, size: int, mtime_ns: int)` |  |
| `project/cache.py` | 255 | Method | `ScanCache.put(self, relative: str, size: int, mtime_ns: int, module: ModuleInfo)` |  |
| `project/files.py` |  | Module |  | Decides which files of a project ReadmeBuilder looks at, and draws the project's folder tree, in one walk of the folder. |
| `project/files.py` | 126 | Class | `ProjectFiles()` |  |
| `project/files.py` | 135 | Function | `visible(name: str)` | name with control and bidirectional characters written as \uXXXX. |
| `project/files.py` | 148 | Function | `is_excluded_file(name: str)` |  |
| `project/files.py` | 154 | Function | `subfolders(folder: Path)` | The folders directly inside folder that a scan would enter, sorted by name; hidden ones left out. |
| `project/files.py` | 165 | Function | `list_project(root: Path, gitignore: bool=False)` | Walk root once: the files to describe, and the tree to draw; with gitignore, .gitignore rules apply. |
| `project/files.py` | 233 | Class | `FoundProject()` |  |
| `project/files.py` | 239 | Method | `FoundProject.why(self)` |  |
| `project/files.py` | 243 | Function | `project_markers(folder: Path)` | The PROJECT_MARKERS folder directly holds, with "*.bcc sources" for BCC files; () when it is not a project. |
| `project/files.py` | 256 | Function | `is_project_folder(folder: Path)` | True when folder directly holds one of PROJECT_MARKERS or BCC sources. |
| `project/files.py` | 266 | Function | `find_projects(folder: Path, nested: bool=False, progress=None)` | Every project at or below folder, with the markers that make each one a project, sorted by path. folder is the area searched. |
| `project/files.py` | 309 | Function | `found_row(base: Path, project: FoundProject)` | One found project as a line: its path relative to base, then why it counts and the project it sits in. |
| `project/git.py` |  | Module |  | Answers the two questions ReadmeBuilder asks about Git without running Git: which folder at or above a project is the repository root, and which files the project's .gitignore rules leave out. |
| `project/git.py` | 69 | Function | `repository_root(root: Path)` | The nearest folder at or above root that holds .git (a folder, or a file for a worktree), or None. |
| `project/git.py` | 82 | Class | `Rule()` |  |
| `project/git.py` | 132 | Function | `parse_rule(line: str, base: tuple[str, ...])` | One gitignore line as a Rule, or None for a blank line or comment. |
| `project/git.py` | 167 | Class | `IgnoreRules()` | The .gitignore rules that apply to one project, added folder by folder as a walk reaches them. |
| `project/git.py` | 175 | Method | `IgnoreRules.for_project(cls, root: Path)` |  |
| `project/git.py` | 189 | Method | `IgnoreRules.add_text(self, text: str, base: tuple[str, ...])` |  |
| `project/git.py` | 195 | Method | `IgnoreRules.add_folder(self, folder: tuple[str, ...], root: Path)` | Reads root/folder/.gitignore, if it exists, as rules for that folder. |
| `project/git.py` | 199 | Method | `IgnoreRules.ignored(self, parts: tuple[str, ...], is_dir: bool)` |  |
| `project/kinds.py` |  | Module |  | Names what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `project/kinds.py` | 82 | Function | `file_role(path: PurePosixPath)` |  |
| `project/metadata.py` |  | Module |  | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description. |
| `project/metadata.py` | 125 | Class | `ProjectMetadata()` |  |
| `project/metadata.py` | 145 | Function | `read_text(path: Path)` |  |
| `project/metadata.py` | 174 | Function | `readme_lead(text: str)` | The first ordinary paragraph after a README's title, past the standard byline (version, author, affiliation). |
| `project/metadata.py` | 196 | Function | `is_placeholder(text: str)` | True for text that stands in for a description without being one: "TODO: write docs", "Description goes here", "TBD", "...", or nothing but punctuation. |
| `project/metadata.py` | 203 | Function | `readme_title(text: str)` |  |
| `project/metadata.py` | 208 | Function | `changelog_entries(text: str, limit: int=MAX_RECENT)` | The first limit level-2 headings outside code fences, without the ##. |
| `project/metadata.py` | 222 | Function | `changelog_latest(text: str)` |  |
| `project/metadata.py` | 227 | Function | `read_metadata(root: Path, files: tuple[PurePosixPath, ...], python: PythonSummary)` |  |
| `project/parallel.py` |  | Module |  | Runs independent parts of a run on several threads and hands back their results in the order given, so one thread and many give the same output. |
| `project/parallel.py` | 85 | Class | `Cancelled(Exception)` | The run was stopped (cancel(), Ctrl+C, or the window's Cancel) before it finished; nothing was written. |
| `project/parallel.py` | 92 | Function | `cancel()` | Asks the running work to stop: every item not yet started, and every loop that checks, raises Cancelled. |
| `project/parallel.py` | 97 | Function | `reset()` | Starts a new run: forget an earlier cancel(). |
| `project/parallel.py` | 102 | Function | `cancelled()` |  |
| `project/parallel.py` | 106 | Function | `check_cancelled()` |  |
| `project/parallel.py` | 111 | Function | `set_workers(count: int \| None)` | Uses count threads from now on; 0 or None returns to AUTO_WORKERS, 1 runs on the calling thread. |
| `project/parallel.py` | 118 | Function | `workers()` |  |
| `project/parallel.py` | 133 | Function | `ordered_map(function, items)` | [function(item) for item in items], in order, on up to workers() threads; Cancelled once cancel() is called. |
| `project/parallel.py` | 166 | Class | `Progress()` | One moment of a run, for a progress line or bar. |
| `project/parallel.py` | 175 | Method | `Progress.text(self)` | The progress as one line, such as "Scanning 12/29 projects · tool_12, tool_13 · 0:14 · 1 failed". |
| `project/python_code.py` |  | Module |  | Reads a project's Python files the way Python itself does, through the ast module, and reports what a README needs from each one. |
| `project/python_code.py` | 160 | Class | `Option()` |  |
| `project/python_code.py` | 169 | Method | `Option.dest(self)` | The attribute argparse stores the value under: dest=, else the first long flag (or the positional's name) with dashes turned into underscores. |
| `project/python_code.py` | 178 | Method | `Option.switch(self)` | An on/off option (store_true or store_false): something the program can do, not a value it takes. |
| `project/python_code.py` | 183 | Method | `Option.positional(self)` |  |
| `project/python_code.py` | 188 | Class | `Symbol()` |  |
| `project/python_code.py` | 197 | Class | `ModuleInfo()` |  |
| `project/python_code.py` | 229 | Class | `PythonSummary()` |  |
| `project/python_code.py` | 241 | Method | `PythonSummary.app_imports(self)` |  |
| `project/python_code.py` | 245 | Method | `PythonSummary.uses_tkinter(self)` |  |
| `project/python_code.py` | 249 | Method | `PythonSummary.uses_command_line(self)` |  |
| `project/scan.py` |  | Module |  | Scans a project once and holds everything the documents describe (ProjectScan). |
| `project/scan.py` | 108 | Class | `Component()` |  |
| `project/scan.py` | 116 | Class | `ProjectScan()` |  |
| `project/scan.py` | 135 | Method | `ProjectScan.steps(self)` | The steps the program takes from its entry point (project/behaviour.py trace), worked out once per scan. |
| `project/scan.py` | 140 | Method | `ProjectScan.touches(self)` | Everything the non-test code reads, writes, and connects to (project/behaviour.py touches), once per scan. |
| `project/scan.py` | 145 | Method | `ProjectScan.has_window(self)` |  |
| `project/scan.py` | 149 | Method | `ProjectScan.has_command_line(self)` |  |
| `project/scan.py` | 153 | Method | `ProjectScan.entry_point(self)` |  |
| `project/scan.py` | 157 | Method | `ProjectScan.has_readme(self)` |  |
| `project/scan.py` | 160 | Method | `ProjectScan.module(self, path: str)` |  |
| `project/scan.py` | 163 | Method | `ProjectScan.bcc_module(self, path: str)` |  |
| `docs/CHANGELOG.md` |  | File |  | Release history |
| `docs/README.md` |  | File |  | Documentation for this folder |
| `docs/README_STANDARD.md` |  | File |  | Markdown document |
| `documents/README.md` |  | File |  | Documentation for this folder |
| `gui/README.md` |  | File |  | Documentation for this folder |
| `project/README.md` |  | File |  | Documentation for this folder |
| `README.md` |  | File |  | Documentation for this folder |

92 more public names are not listed at this level.

### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- Entry point: `run.py`, chosen because it has a main block; other candidates: `cli.py`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- The Python requirement (3.10) comes from a sys.version_info check.
- 61 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 53 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `argparse`, `ast`, `bisect`, `collections`, `concurrent`, `dataclasses`, `datetime`, `difflib`, `functools`, `hashlib`, `io`, `json`, `os`, `pathlib`, `posixpath`, `queue`, `re`, `shutil`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `time`, `tkinter`, `tokenize`, `tomllib`, `unicodedata`.
- Internal imports (the project's own modules and folders): `cli`, `documents`, `gui`, `project`, `support`, `test_behaviour`, `version`.
- Third-party imports are a guess: anything neither standard library nor internal; none were found.
- Tests are functions whose names start with test in test files: 202 in 20 files.
- Identity: affiliation from `version.py`, author from `version.py`, name from `version.py`, repository_url from `version.py`, version from `version.py`.
- Version history is read from the level-2 headings of `docs/CHANGELOG.md` (5 shown).
- 26 command-line options were read from literal add_argument calls in `cli.py`.
- Environment variables read by literal name: `APPDATA`, `LOCALAPPDATA`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Desktop application (imports tkinter); Command-line tool (parses command-line arguments); Documentation generator (file documents/markdown.py).
- Scanned 2026-12-24 11:53:24 PM Eastern Standard Time by ReadmeBuilder 3.10.0.

## Testing

```bash
python -m unittest discover -s tests
```

202 tests in 20 test files. This README counts them but does not record a run; the command above runs them.

| Test file | Tests |
|---|---|
| `tests/test_bcc_code.py` | 2 |
| `tests/test_behaviour.py` | 5 |
| `tests/test_cache.py` | 8 |
| `tests/test_cli.py` | 18 |
| `tests/test_documents.py` | 38 |
| `tests/test_files.py` | 10 |
| `tests/test_git.py` | 5 |
| `tests/test_guide.py` | 13 |
| `tests/test_keep.py` | 5 |
| `tests/test_kinds.py` | 4 |
| `tests/test_metadata.py` | 7 |
| `tests/test_narrative.py` | 12 |
| `tests/test_parallel.py` | 9 |
| `tests/test_publication.py` | 7 |
| `tests/test_purpose.py` | 6 |
| `tests/test_python_code.py` | 18 |
| `tests/test_template.py` | 2 |
| `tests/test_window.py` | 17 |
| `tests/test_wording.py` | 10 |
| `tests/test_write.py` | 6 |

## Known Limitations

- Only Python and BCC (.bcc) files are read for their content; files in other languages appear in the file counts and folder tree but are not described.
- Features and How It Works are partly inferred from the code's structure, its function names, and its module headers, so read them before publishing. Calls through self, callbacks, and plug-in registries are not followed, so a program built that way gets fewer steps.
- Facts that exist only when a program runs are not seen, because the scanned code is never run: options added in a loop, file names built from user input, and values it reads from the network.
- Projects are recognised by marker files (version.py, pyproject.toml, run.py, and similar); a project with none of them must be added by its own folder.

## Version History

This is version `3.10.0`. Every release is described in `docs/CHANGELOG.md`, newest first.

Recent releases:

- [3.10.0] - 2026-12-24 - READMEs written from what the code does, not only from what its documentation says
- [3.9.0] - 2026-12-22 - READMEs that read like writing, an accurate kind of project, and one shared Brisart folder
- [3.8.1] - 2026-12-22 - Nested projects no longer collide on folder READMEs
- [3.8.0] - 2026-12-22 - Faster scans, remembered results, progress you can see, and Cancel
- [3.7.0] - 2026-12-22 - Every file in the code guide, kept text that cannot vanish silently, accurate monorepo discovery, and threads

## Author

Written by Jason Brisart at Brisart Research Archive. The source is at https://github.com/JasonBrisart/BrisartResearchArchive.

## License

The project has no license file of its own; the repository's license, `../../LICENSE.md`, covers it.
