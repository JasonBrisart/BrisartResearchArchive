<!-- Draft written by ReadmeBuilder v3.0.0 on 2026-12-20 05:55:47 PM Eastern Standard Time. Review it, fill in any To do, then save it as README.md. -->

# ReadmeBuilder

Version 3.0.0 · Jason Brisart · Brisart Research Archive

**Contents:** [Overview](#overview) · [Quick Start](#quick-start) · [Features](#features) · [Requirements](#requirements) · [Installation](#installation) · [Usage](#usage) · [Configuration](#configuration) · [Project Structure](#project-structure) · [How It Works](#how-it-works) · [Testing](#testing) · [Known Limitations](#known-limitations) · [Version History](#version-history) · [Author](#author) · [License](#license)

## Overview

ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. It reads the code the way Python does, takes the project's name, version, author, purpose, options, examples, tests, and limitations from what the files already say, and lays them out in the Brisart README Standard: the same fourteen sections every time, from Overview and Quick Start to How It Works and License. Several projects can be described in one collection README. It also checks the README files a project already has and can draft one for every folder. Start it with run.py: with project folders it runs from the command line, and without them it opens the desktop window.

| At a glance |  |
|---|---|
| Version | 3.0.0 |
| Python | 3.10 or newer |
| Dependencies | standard library only |
| Project type | Desktop application, Command-line tool, Documentation generator |
| Interface | desktop window and command line |
| Network | none imported by name in non-test code |
| Tests | 118 tests in 14 files |
| License | ../../LICENSE.md |

## Quick Start

1. Install Python 3.10 or newer.
2. Get the code from https://github.com/JasonBrisart/BrisartResearchArchive and open the `ReadmeBuilder` folder.
3. No packages to install: every import in non-test code resolves to sys.stdlib_module_names or the project itself.
4. Run `python run.py`: argv empty opens the Tk window; otherwise the arguments are parsed and it runs headless (see Usage).
5. Run the test suite: `python -m unittest discover -s tests` (exit status 0 on success).

## Features

- A desktop window (tkinter)
- A command line with 20 options
- Pure Python: every non-test import is standard library or internal
- No network module (socket, ssl, http, urllib, requests, and similar) is imported by name in non-test code
- **documents/**: The writing half of ReadmeBuilder.
- **gui/**: The desktop window.
- **project/**: The scanning half of ReadmeBuilder.
- Automated tests: 118 tests in 14 files

## Requirements

- Python 3.10 or newer
- No third-party packages
- tkinter, for the desktop window; the command line works without it

## Installation

No installation step: no requirements file, no pyproject.toml, and no third-party imports were found. Run it in place.

## Usage

```bash
python run.py
```

Opens the window when run without arguments.

Command-line options:

| Option | What it does |
|---|---|
| `folders` | Project folders. One writes its README; several write one collection README. None opens the window. |
| `--output-dir` | Write the files here instead of into the project folder. |
| `--folders` | Also write a README_DRAFT.md for every folder, describing only that folder. |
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
| `--save-settings` | (help text built when the program runs; see --help) |
| `--no-settings` | (help text built when the program runs; see --help) |
| `--standard` | Print the Brisart README Standard and exit. |
| `--version` | Print the name and version, then exit. |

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

<!-- readmebuilder:keep ci -->
For CI, run `python run.py . --check`. It checks existing READMEs without writing anything and exits 1 when a root README is missing or any README is stale, including facts the code no longer matches (test counts, the options table, the required Python version). Add `--json` for one machine-readable object, or `--discover` to check every project inside a monorepo. Before regenerating, `python run.py . --diff` shows what would change.

Hand-written text survives regeneration when it is wrapped in `<!-- readmebuilder:keep -->` and `<!-- readmebuilder:end -->` lines, as this paragraph is. Settings saved with `--save-settings` live in `.readmebuilder.json` and are used on every run until `--no-settings` or an explicit flag overrides them.
<!-- readmebuilder:end -->

## Configuration

No environment variables or configuration files were found; the program is configured through the command-line options under Usage.

## Project Structure

| Path | What it is |
|---|---|
| `docs/` | The documents about ReadmeBuilder that are not tied to a single source file. |
| `documents/` | The writing half of ReadmeBuilder. |
| `gui/` | The desktop window. |
| `project/` | The scanning half of ReadmeBuilder. |
| `tests/` | The automated test suite. |
| `cli.py` | Run ReadmeBuilder from the command line. |
| `README.md` | ReadmeBuilder |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files… |
| `version.py` | Be the one place where ReadmeBuilder's identity and version are written. |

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
│   └── wording.py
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
│   ├── test_purpose.py
│   ├── test_python_code.py
│   ├── test_template.py
│   ├── test_window.py
│   └── test_wording.py
├── cli.py
├── README.md
├── run.py
└── version.py
```

## How It Works

The program starts in `run.py`, which imports `cli.py`. The modules below do the work; each one's role comes from its own header.

| Module | Role |
|---|---|
| `documents/analysis.py` | Write README_ANALYSIS.md, the record behind the draft. |
| `documents/build.py` | Produce a run's files the way both the command line and the window do. |
| `documents/check.py` | Check every README.md already in the project against the project as it is now… |
| `documents/collection.py` | Describe several projects in one document. |
| `documents/folders.py` | Write a README draft for each folder of a project, describing only that folder. |
| `documents/guide.py` | Write the README's "Where to look in the code" guide at one of 200 detail levels. |
| `documents/keep.py` | Carry hand-written text from an existing README.md into the next draft. |
| `documents/manifest.py` | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/markdown.py` | Write text taken from a scanned project into Markdown safely and consistently. |
| `documents/preferences.py` | Hold the choices a person makes for one draft. |
| `documents/purpose.py` | Infer what kind of project a scan describes (desktop app, command-line tool, web service, data analysis, compiler… |
| `documents/readme.py` | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/standard.py` | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/template.py` | Lay a project README draft out in a template the author supplies… |
| `documents/wording.py` | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms… |
| `gui/window.py` | The desktop window. |
| `project/bcc_code.py` | Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `project/files.py` | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `project/git.py` | Answer the two questions ReadmeBuilder asks about Git without running Git. |
| `project/kinds.py` | Name what a file is from its name and extension alone… |
| `project/metadata.py` | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `project/python_code.py` | Read a project's Python files the way Python itself does, through the ast module… |
| `project/scan.py` | Scan a project once and hold everything the documents describe (ProjectScan). |
| `cli.py` | Run ReadmeBuilder from the command line. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files… |
| `version.py` | Be the one place where ReadmeBuilder's identity and version are written. |

Standard-library modules used: `argparse`, `ast`, `collections`, `dataclasses`, `datetime`, `difflib`, `json`, `os`, `pathlib`, `queue`, `re`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `tkinter`, `tomllib`, `unicodedata`.

### Where to go next

| Where | Why |
|---|---|
| `run.py` | Start here to run the program; see Usage for arguments. |
| `docs/CHANGELOG.md` | Release history and changes. |
| `docs/README.md` | Project documentation or guidance. |
| `docs/README_STANDARD.md` | Project documentation or guidance. |
| `python -m unittest discover -s tests` | Run the project's automated checks. |

### Where to look in the code

**Reference:** Every public symbol with its signature, for someone working in the code.

| File | Line | Kind | Signature | Description |
|---|---|---|---|---|
| `run.py` |  | Module |  | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. |
| `cli.py` |  | Module |  | Run ReadmeBuilder from the command line: read the arguments and saved settings, then write the README draft, its analysis, and its manifest for the given project folder (or one collection draft for s… |
| `version.py` |  | Module |  | Be the one place where ReadmeBuilder's identity and version are written: its name, version, author, affiliation, and the repository that holds it, followed by the names of the files it writes. |
| `documents/analysis.py` |  | Module |  | Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from, which sections still need a person, what the check of the existing READMEs found, and the full de… |
| `documents/build.py` |  | Module |  | Produce a run's files the way both the command line and the window do: check the folders, scan each project once, check its existing READMEs, build README_DRAFT.md, README_ANALYSIS.md, README_BUILDER… |
| `documents/check.py` |  | Module |  | Check every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks, which files an… |
| `documents/collection.py` |  | Module |  | Describe several projects in one document. |
| `documents/folders.py` |  | Module |  | Write a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project (what its code uses, what uses it, and… |
| `documents/guide.py` |  | Module |  | Write the README's "Where to look in the code" guide at one of 200 detail levels. |
| `documents/keep.py` |  | Module |  | Carry hand-written text from an existing README.md into the next draft. |
| `documents/manifest.py` |  | Module |  | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run: what was scanned, the project's facts and where they came from, what the draft still needs, what the README check found, and th… |
| `documents/markdown.py` |  | Module |  | Write text taken from a scanned project into Markdown safely and consistently: code spans and fenced blocks the text itself cannot close, table cells a pipe cannot split, the To do marker every docum… |
| `documents/preferences.py` |  | Module |  | Hold the choices a person makes for one draft: which standard sections it contains, the order they appear in, how much code detail the guide shows (0-200), how technical the wording is (0-200), wheth… |
| `documents/purpose.py` |  | Module |  | Infer what kind of project a scan describes (desktop app, command-line tool, web service, data analysis, compiler, archiver, security tool, game, simulation, library, documentation generator, test su… |
| `documents/readme.py` |  | Module |  | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py): the fourteen standard sections, filled from the project's own files so the draft reads as a finished READ… |
| `documents/standard.py` |  | Module |  | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents: the fourteen project sections in order, what belongs in each and where ReadmeBuilder finds it, t… |
| `documents/template.py` |  | Module |  | Lay a project README draft out in a template the author supplies, for a project that must match a house layout (a journal's software-availability page, a department's README format) while keeping Rea… |
| `documents/wording.py` |  | Module |  | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |
| `gui/window.py` |  | Module |  | The desktop window. |
| `project/bcc_code.py` |  | Module |  | Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain: the "##" comment header at the top of each file, with its six-section layout (P… |
| `project/files.py` |  | Module |  | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder: excluded folders are never entered, secret and generated files are never listed,… |
| `project/git.py` |  | Module |  | Answer the two questions ReadmeBuilder asks about Git without running Git: which folder at or above a project is the repository root, and which files the project's .gitignore rules leave out. |
| `project/kinds.py` |  | Module |  | Name what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `project/metadata.py` |  | Module |  | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description; the Python version it needs; how… |
| `project/python_code.py` |  | Module |  | Read a project's Python files the way Python itself does, through the ast module, and report what a README needs from each one: its documented purpose and the other sections of its header, its top-le… |
| `project/scan.py` |  | Module |  | Scan a project once and hold everything the documents describe (ProjectScan): the files and tree from project/files.py, the Python analysis from project/python_code.py, the project's own facts from p… |
| `cli.py` | 112 | Function | `build_parser()` |  |
| `cli.py` | 173 | Function | `resolve_options(args, folders: list[Path])` | The options for this run: saved settings first, then whatever the command line gives explicitly. |
| `cli.py` | 211 | Function | `run_check(folders: list[Path], options: ReadmeOptions, as_json: bool)` |  |
| `cli.py` | 245 | Function | `run_diff(folders: list[Path], output: Path \| None, folder_drafts: bool, title: str \| None, options: ReadmeOptions)` |  |
| `cli.py` | 256 | Function | `main(argv: list[str] \| None=None)` |  |
| `documents/analysis.py` | 87 | Function | `build_analysis(scan: ProjectScan, draft: DraftReadme, checks: tuple[ReadmeCheck, ...], folder_drafts: tuple[str, ...], options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 90 | Function | `atomic_write(path: Path, text: str)` |  |
| `documents/build.py` | 144 | Function | `create_readme_draft(root: Path, output_dir: Path \| None=None, folders: bool=False, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 191 | Function | `create_collection_draft(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 196 | Function | `plan_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 206 | Function | `create_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 211 | Function | `target_folder(roots, output_dir: Path \| None=None)` | Where the three main files will go, without scanning; raises as a build would. |
| `documents/build.py` | 227 | Function | `save_settings(folder: Path, options: ReadmeOptions, folders: bool=False)` | Write options to folder/SETTINGS_FILENAME atomically and return its path. |
| `documents/check.py` | 107 | Class | `ReadmeCheck()` |  |
| `documents/check.py` | 118 | Method | `ReadmeCheck.clean(self)` |  |
| `documents/check.py` | 122 | Method | `ReadmeCheck.as_dict(self)` |  |
| `documents/check.py` | 197 | Function | `drifted_facts(scan: ProjectScan, text: str)` | Facts a root README states that the project no longer matches: test counts, the test table, options, Python. |
| `documents/check.py` | 225 | Function | `draft_diff(existing: str, draft: str, name: str='README.md')` | A unified diff from existing to draft, leaving out the draft's first-line comment; "" when they match. |
| `documents/check.py` | 236 | Function | `check_readmes(scan: ProjectScan)` |  |
| `documents/collection.py` | 77 | Class | `ProjectPart()` |  |
| `documents/collection.py` | 84 | Function | `demote(text: str)` |  |
| `documents/collection.py` | 99 | Function | `collection_title(common_folder: str)` |  |
| `documents/collection.py` | 103 | Function | `build_collection(parts: list[ProjectPart], title: str, created: str, root: str \| None, options: ReadmeOptions \| None=None)` |  |
| `documents/folders.py` | 87 | Function | `file_summary(scan: ProjectScan, path: PurePosixPath)` | A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py). |
| `documents/folders.py` | 98 | Function | `folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool=True)` |  |
| `documents/folders.py` | 130 | Function | `module_links(scan: ProjectScan)` | File path to the set of project files it imports. |
| `documents/folders.py` | 138 | Function | `folder_readmes(scan: ProjectScan)` |  |
| `documents/guide.py` | 77 | Class | `Finding()` |  |
| `documents/guide.py` | 114 | Function | `findings(scan: ProjectScan)` |  |
| `documents/guide.py` | 141 | Function | `reading_guide(scan: ProjectScan, level: int)` |  |
| `documents/guide.py` | 188 | Function | `describe_level(level: int)` | The line under the detail slider: which voice the level uses and what it adds. |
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
| `documents/readme.py` | 131 | Class | `DraftReadme()` |  |
| `documents/readme.py` | 139 | Function | `brief(text: str)` | A summary short enough for a table cell: cut at its first colon, else at a comma, under BRIEF_CHARS. |
| `documents/readme.py` | 150 | Function | `plural(count: int, word: str)` |  |
| `documents/readme.py` | 159 | Function | `command(path: str)` |  |
| `documents/readme.py` | 455 | Function | `build_readme(scan: ProjectScan, options: ReadmeOptions \| None=None)` |  |
| `documents/standard.py` | 64 | Class | `Section()` |  |
| `documents/standard.py` | 156 | Function | `slug(title: str)` |  |
| `documents/standard.py` | 160 | Function | `render_standard()` |  |
| `documents/template.py` | 62 | Function | `load_template(path: str \| Path)` |  |
| `documents/template.py` | 88 | Function | `placeholders(text: str)` |  |
| `documents/template.py` | 92 | Function | `named_sections(text: str)` | The standard sections a template places by name, in template order. |
| `documents/template.py` | 97 | Function | `placed_sections(text: str, selected)` | The included sections that appear in the rendered draft, in the order they appear. |
| `documents/template.py` | 112 | Function | `render(text: str, title: str, byline: str, contents: str, sections: dict[str, str])` |  |
| `documents/wording.py` | 233 | Function | `band_of(level: int)` |  |
| `documents/wording.py` | 238 | Function | `say(key: str, level: int=DEFAULT, **values)` |  |
| `documents/wording.py` | 242 | Function | `glossary(text: str, level: int)` |  |
| `documents/wording.py` | 315 | Function | `technical_notes(scan: ProjectScan, level: int)` |  |
| `documents/wording.py` | 323 | Function | `describe_level(level: int)` | The line under the wording slider: the voice and what the position adds. |
| `gui/window.py` | 110 | Function | `moved(order, index: int, position: int)` | order with the item at index moved to position (1-based, clamped to the list). |
| `gui/window.py` | 120 | Function | `section_rows(order, included)` |  |
| `gui/window.py` | 124 | Function | `confirm_text(target: Path, folders: bool, options: ReadmeOptions, existing: list[str])` |  |
| `gui/window.py` | 137 | Function | `audience_text(detail: int, wording: int)` | The line above the sliders: the audience the two levels make, or Custom. |
| `gui/window.py` | 144 | Function | `template_text(template: str \| None)` | The line naming the template a draft is laid out in. |
| `gui/window.py` | 151 | Function | `diff_text(readme: Path, difference: str, exists: bool)` | The Preview page comparing the draft with the README.md it would replace. |
| `gui/window.py` | 160 | Function | `finished_text(paths)` |  |
| `gui/window.py` | 168 | Function | `open_folder(folder: Path)` |  |
| `gui/window.py` | 204 | Function | `run_gui()` |  |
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
| `project/python_code.py` | 110 | Class | `Option()` |  |
| `project/python_code.py` | 116 | Method | `Option.positional(self)` |  |
| `project/python_code.py` | 121 | Class | `ModuleInfo()` |  |
| `project/python_code.py` | 145 | Class | `PythonSummary()` |  |
| `project/python_code.py` | 157 | Method | `PythonSummary.app_imports(self)` |  |
| `project/python_code.py` | 161 | Method | `PythonSummary.uses_tkinter(self)` |  |
| `project/python_code.py` | 165 | Method | `PythonSummary.uses_command_line(self)` |  |
| `project/python_code.py` | 169 | Method | `PythonSummary.options(self)` |  |
| `project/python_code.py` | 177 | Method | `PythonSummary.env_vars(self)` |  |
| `project/python_code.py` | 181 | Method | `PythonSummary.python_requires(self)` |  |
| `project/python_code.py` | 185 | Function | `is_test_path(path: str)` |  |
| `project/python_code.py` | 195 | Function | `header_sections(docstring: str)` | Every 'Title' over a line of dashes, with its text: line breaks and indentation kept, blank edges trimmed. |
| `project/python_code.py` | 214 | Function | `as_paragraph(text: str)` | Section text joined into one line, for a summary or a table cell. |
| `project/python_code.py` | 219 | Function | `statements(text: str)` | Separate statements of six-section header text: a line at the margin starts one, lines indented less than four spaces continue it, and a blank line or a code line (four or more spaces) ends it. |
| `project/python_code.py` | 240 | Function | `paragraphs(text: str)` | Blank-line-separated paragraphs of section text, each joined into one line. |
| `project/python_code.py` | 277 | Function | `first_sentence(text: str)` |  |
| `project/python_code.py` | 286 | Function | `describe_docstring(docstring: str)` | (summary, purpose, sections) from a module docstring; see Settings / parameters above. |
| `project/python_code.py` | 325 | Function | `static_text(node: ast.AST \| None, names: dict[str, str] \| None=None)` | The text an expression always produces, without running it, or None when that needs the program to run. Handled: string literals, + between texts, f-strings whose parts are all texts, "sep".join of… |
| `project/python_code.py` | 384 | Function | `analyze_module(root: Path, relative: PurePosixPath)` |  |
| `project/python_code.py` | 462 | Function | `analyze_python(root: Path, files: list[PurePosixPath] \| tuple[PurePosixPath, ...])` |  |
| `project/scan.py` | 90 | Class | `Component()` |  |
| `project/scan.py` | 98 | Class | `ProjectScan()` |  |
| `project/scan.py` | 115 | Method | `ProjectScan.has_window(self)` |  |
| `project/scan.py` | 119 | Method | `ProjectScan.has_command_line(self)` |  |
| `project/scan.py` | 123 | Method | `ProjectScan.entry_point(self)` |  |
| `project/scan.py` | 127 | Method | `ProjectScan.has_readme(self)` |  |
| `project/scan.py` | 130 | Method | `ProjectScan.module(self, path: str)` |  |
| `project/scan.py` | 133 | Method | `ProjectScan.bcc_module(self, path: str)` |  |
| `project/scan.py` | 137 | Method | `ProjectScan.project_type(self)` |  |
| `project/scan.py` | 155 | Method | `ProjectScan.description_and_source(self)` |  |
| `project/scan.py` | 167 | Method | `ProjectScan.description(self)` |  |
| `project/scan.py` | 171 | Function | `validate_root(root: Path)` |  |
| `project/scan.py` | 180 | Function | `readable_name(folder: str)` |  |
| `project/scan.py` | 223 | Function | `scan_project(root: Path, gitignore: bool=False)` |  |
| `docs/CHANGELOG.md` |  | File |  | Release history |
| `docs/README.md` |  | File |  | Documentation for this folder |
| `docs/README_STANDARD.md` |  | File |  | Markdown document |
| `documents/README.md` |  | File |  | Documentation for this folder |
| `gui/README.md` |  | File |  | Documentation for this folder |
| `project/README.md` |  | File |  | Documentation for this folder |
| `README.md` |  | File |  | Documentation for this folder |

### Technical notes

- Nothing was run: every statement here comes from reading the project's files.
- The overview comes from `README.md`.
- Entry point: `run.py`, chosen because it has a main block; other candidates: `cli.py`.
- The window is detected from a tkinter import in non-test code, the command line from argparse or sys.argv; a main block alone does not count.
- The Python requirement (3.10) comes from a sys.version_info check.
- 49 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 41 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `argparse`, `ast`, `collections`, `dataclasses`, `datetime`, `difflib`, `json`, `os`, `pathlib`, `queue`, `re`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `tkinter`, `tomllib`, `unicodedata`.
- Internal imports (the project's own modules and folders): `cli`, `documents`, `gui`, `project`, `support`, `version`.
- Third-party imports are a guess: anything neither standard library nor internal; none were found.
- Tests are functions whose names start with test in test files: 118 in 14 files.
- Identity: affiliation from `version.py`, author from `version.py`, name from `version.py`, repository_url from `version.py`, version from `version.py`.
- Version history is read from the level-2 headings of `docs/CHANGELOG.md` (5 shown).
- 20 command-line options were read from literal add_argument calls in `cli.py`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Desktop application (imports tkinter); Command-line tool (parses command-line arguments); Documentation generator (file documents/markdown.py).
- Scanned 2026-12-20 05:55:47 PM Eastern Standard Time by ReadmeBuilder 3.0.0.

## Testing

```bash
python -m unittest discover -s tests
```

Runs 118 tests in 14 test files.

| Test file | Tests |
|---|---|
| `tests/test_bcc_code.py` | 2 |
| `tests/test_cli.py` | 14 |
| `tests/test_documents.py` | 31 |
| `tests/test_files.py` | 9 |
| `tests/test_git.py` | 5 |
| `tests/test_guide.py` | 8 |
| `tests/test_keep.py` | 4 |
| `tests/test_kinds.py` | 4 |
| `tests/test_metadata.py` | 7 |
| `tests/test_purpose.py` | 4 |
| `tests/test_python_code.py` | 15 |
| `tests/test_template.py` | 2 |
| `tests/test_window.py` | 7 |
| `tests/test_wording.py` | 6 |

## Known Limitations

- Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).
- Python is read in depth and BCC for its headers and jobs; other languages appear in the file counts and folder tree only.
- What a program does for its user is partly inferred from its structure and module headers, so the Features and How It Works sections should be read before publishing, and a project without module documentation gets a thinner draft.
- Nothing runs the scanned project's code and nothing goes over the network.

## Version History

Current version: `3.0.0`. Changes are recorded in `docs/CHANGELOG.md`, newest first.

Recent releases:

- [3.0.0] - 2026-12-20 - Kept text, templates, saved settings, drift checks, diffs, .gitignore, BCC, and monorepo discovery
- [2.7.0] - 2026-12-20 - Read-only README checks for CI
- [2.6.0] - 2026-12-20 - Audience setting for the two sliders
- [2.5.0] - 2026-12-20 - Wording slider, section order, preview, and confirmations
- [2.4.0] - 2026-12-20 - Detail slider changes how the code guide is written

## Author

Jason Brisart, Brisart Research Archive.

Repository: https://github.com/JasonBrisart/BrisartResearchArchive

## License

See `../../LICENSE.md`: no license in the project folder, so the repository root's license applies.
