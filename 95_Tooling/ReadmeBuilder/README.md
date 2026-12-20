<!-- Draft written by ReadmeBuilder v2.5.0 on 2026-12-20 04:07:48 PM Eastern Standard Time. Review it, fill in any To do, then save it as README.md. -->

# ReadmeBuilder

Version 2.5.0 · Jason Brisart · Brisart Research Archive

**Contents:** [Overview](#overview) · [Quick Start](#quick-start) · [Features](#features) · [Requirements](#requirements) · [Installation](#installation) · [Usage](#usage) · [Configuration](#configuration) · [Project Structure](#project-structure) · [How It Works](#how-it-works) · [Testing](#testing) · [Known Limitations](#known-limitations) · [Version History](#version-history) · [Author](#author) · [License](#license)

## Overview

ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. It reads the code the way Python does, takes the project's name, version, author, purpose, options, examples, tests, and limitations from what the files already say, and lays them out in the Brisart README Standard: the same fourteen sections every time, from Overview and Quick Start to How It Works and License. Several projects can be described in one collection README. It also checks the README files a project already has and can draft one for every folder. Start it with run.py: with project folders it runs from the command line, and without them it opens the desktop window.

| At a glance |  |
|---|---|
| Version | 2.5.0 |
| Python | 3.10 or newer |
| Dependencies | standard library only |
| Project type | Desktop application, Command-line tool, Documentation generator |
| Interface | desktop window and command line |
| Network | none imported by name in non-test code |
| Tests | 89 tests in 10 files |
| License | ../../LICENSE.md |

## Quick Start

1. Install Python 3.10 or newer.
2. Get the code from https://github.com/JasonBrisart/BrisartResearchArchive and open the `ReadmeBuilder` folder.
3. No packages to install: every import in non-test code resolves to sys.stdlib_module_names or the project itself.
4. Run `python run.py`: argv empty opens the Tk window; otherwise the arguments are parsed and it runs headless (see Usage).
5. Run the test suite: `python -m unittest discover -s tests` (exit status 0 on success).

## Features

- A desktop window (tkinter)
- A command line with 11 options
- Pure Python: every non-test import is standard library or internal
- No network module (socket, ssl, http, urllib, requests, and similar) is imported by name in non-test code
- **documents/**: The writing half of ReadmeBuilder.
- **gui/**: The desktop window.
- **project/**: The scanning half of ReadmeBuilder.
- Automated tests: 89 tests in 10 files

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
| `--detail` | How specific the code guide is, 0 broad to 200 specific. Default 100. |
| `--wording` | How technical the wording is, 0 plain terms to 200 technical terms. Default 100. |
| `--exclude-section` | Omit a standard section (repeatable). |
| `--section-order` | Comma-separated sections to put first, in this order; the rest follow in standard order. |
| `--preview` | Print the README draft and the paths it would write, and write nothing. |
| `--standard` | Print the Brisart README Standard and exit. |
| `--version` | Print the name and version, then exit. |

Examples:

From the folder containing run.py:

```bash
python run.py
python run.py "C:\Path\To\Project"
python run.py "/path/to/project" --output-dir "/path/to/drafts"
python run.py "/path/to/project" --folders
python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"
```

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
│   ├── manifest.py
│   ├── markdown.py
│   ├── preferences.py
│   ├── purpose.py
│   ├── README.md
│   ├── readme.py
│   ├── standard.py
│   └── wording.py
├── gui/
│   ├── README.md
│   └── window.py
├── project/
│   ├── files.py
│   ├── kinds.py
│   ├── metadata.py
│   ├── python_code.py
│   ├── README.md
│   └── scan.py
├── tests/
│   ├── README.md
│   ├── support.py
│   ├── test_cli.py
│   ├── test_documents.py
│   ├── test_files.py
│   ├── test_guide.py
│   ├── test_kinds.py
│   ├── test_metadata.py
│   ├── test_purpose.py
│   ├── test_python_code.py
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
| `documents/manifest.py` | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/markdown.py` | Write text taken from a scanned project into Markdown safely and consistently. |
| `documents/preferences.py` | Hold the choices a person makes for one draft. |
| `documents/purpose.py` | Infer what kind of project a scan describes (desktop app, command-line tool, web service, data analysis, compiler… |
| `documents/readme.py` | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/standard.py` | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/wording.py` | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms… |
| `gui/window.py` | The desktop window. |
| `project/files.py` | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `project/kinds.py` | Name what a file is from its name and extension alone… |
| `project/metadata.py` | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `project/python_code.py` | Read a project's Python files the way Python itself does, through the ast module… |
| `project/scan.py` | Scan a project once and hold everything the documents describe (ProjectScan). |
| `cli.py` | Run ReadmeBuilder from the command line. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files… |
| `version.py` | Be the one place where ReadmeBuilder's identity and version are written. |

Standard-library modules used: `argparse`, `ast`, `collections`, `dataclasses`, `datetime`, `json`, `os`, `pathlib`, `queue`, `re`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `tkinter`, `tomllib`, `unicodedata`.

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
| `cli.py` |  | Module |  | Run ReadmeBuilder from the command line: read the arguments, write the README draft, its analysis, and its manifest for the given project folder (or one collection draft for several folders, and with… |
| `version.py` |  | Module |  | Be the one place where ReadmeBuilder's identity and version are written: its name, version, author, affiliation, and the repository that holds it, followed by the names of the files it writes. |
| `documents/analysis.py` |  | Module |  | Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from, which sections still need a person, what the check of the existing READMEs found, and the full de… |
| `documents/build.py` |  | Module |  | Produce a run's files the way both the command line and the window do: check the folders, scan each project once, check its existing READMEs, build README_DRAFT.md, README_ANALYSIS.md, README_BUILDER… |
| `documents/check.py` |  | Module |  | Check every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks, which files an… |
| `documents/collection.py` |  | Module |  | Describe several projects in one document. |
| `documents/folders.py` |  | Module |  | Write a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project (what its code uses, what uses it, and… |
| `documents/guide.py` |  | Module |  | Write the README's "Where to look in the code" guide at one of 200 detail levels. |
| `documents/manifest.py` |  | Module |  | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run: what was scanned, the project's facts and where they came from, what the draft still needs, what the README check found, and th… |
| `documents/markdown.py` |  | Module |  | Write text taken from a scanned project into Markdown safely and consistently: code spans and fenced blocks the text itself cannot close, table cells a pipe cannot split, the To do marker every docum… |
| `documents/preferences.py` |  | Module |  | Hold the choices a person makes for one draft: which standard sections it contains, the order they appear in, how much code detail the guide shows (0-200), and how technical the wording is (0-200). |
| `documents/purpose.py` |  | Module |  | Infer what kind of project a scan describes (desktop app, command-line tool, web service, data analysis, compiler, archiver, security tool, game, simulation, library, documentation generator, test su… |
| `documents/readme.py` |  | Module |  | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py): the fourteen standard sections, filled from the project's own files so the draft reads as a finished READ… |
| `documents/standard.py` |  | Module |  | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents: the fourteen project sections in order, what belongs in each and where ReadmeBuilder finds it, t… |
| `documents/wording.py` |  | Module |  | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |
| `gui/window.py` |  | Module |  | The desktop window. |
| `project/files.py` |  | Module |  | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder: excluded folders are never entered, secret and generated files are never listed,… |
| `project/kinds.py` |  | Module |  | Name what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `project/metadata.py` |  | Module |  | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description; the Python version it needs; how… |
| `project/python_code.py` |  | Module |  | Read a project's Python files the way Python itself does, through the ast module, and report what a README needs from each one: its documented purpose and the other sections of its header, its top-le… |
| `project/scan.py` |  | Module |  | Scan a project once and hold everything the documents describe (ProjectScan): the files and tree from project/files.py, the Python analysis from project/python_code.py, the project's own facts from p… |
| `cli.py` | 85 | Function | `build_parser()` |  |
| `cli.py` | 112 | Function | `main(argv: list[str] \| None=None)` |  |
| `documents/analysis.py` | 82 | Function | `build_analysis(scan: ProjectScan, draft: DraftReadme, checks: tuple[ReadmeCheck, ...], folder_drafts: tuple[str, ...], options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 86 | Function | `atomic_write(path: Path, text: str)` |  |
| `documents/build.py` | 140 | Function | `create_readme_draft(root: Path, output_dir: Path \| None=None, folders: bool=False, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 187 | Function | `create_collection_draft(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 192 | Function | `plan_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 202 | Function | `create_drafts(roots, output_dir: Path \| None=None, folders: bool=False, title: str \| None=None, options: ReadmeOptions \| None=None)` |  |
| `documents/build.py` | 207 | Function | `target_folder(roots, output_dir: Path \| None=None)` | Where the three main files will go, without scanning; raises as a build would. |
| `documents/check.py` | 81 | Class | `ReadmeCheck()` |  |
| `documents/check.py` | 90 | Method | `ReadmeCheck.clean(self)` |  |
| `documents/check.py` | 139 | Function | `check_readmes(scan: ProjectScan)` |  |
| `documents/collection.py` | 77 | Class | `ProjectPart()` |  |
| `documents/collection.py` | 84 | Function | `demote(text: str)` |  |
| `documents/collection.py` | 99 | Function | `collection_title(common_folder: str)` |  |
| `documents/collection.py` | 103 | Function | `build_collection(parts: list[ProjectPart], title: str, created: str, root: str \| None, options: ReadmeOptions \| None=None)` |  |
| `documents/folders.py` | 82 | Function | `file_summary(scan: ProjectScan, path: PurePosixPath)` | A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py). |
| `documents/folders.py` | 93 | Function | `folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool=True)` |  |
| `documents/folders.py` | 125 | Function | `module_links(scan: ProjectScan)` | File path to the set of project files it imports. |
| `documents/folders.py` | 133 | Function | `folder_readmes(scan: ProjectScan)` |  |
| `documents/guide.py` | 75 | Class | `Finding()` |  |
| `documents/guide.py` | 112 | Function | `findings(scan: ProjectScan)` |  |
| `documents/guide.py` | 135 | Function | `reading_guide(scan: ProjectScan, level: int)` |  |
| `documents/guide.py` | 182 | Function | `describe_level(level: int)` | The line under the detail slider: which voice the level uses and what it adds. |
| `documents/manifest.py` | 83 | Function | `build_manifest(scan: ProjectScan, draft: DraftReadme, checks, folder_drafts, options: ReadmeOptions \| None=None)` |  |
| `documents/markdown.py` | 61 | Function | `code(text: str)` |  |
| `documents/markdown.py` | 68 | Function | `fenced(text: str, language: str='')` |  |
| `documents/markdown.py` | 73 | Function | `cell(text: str)` |  |
| `documents/markdown.py` | 77 | Function | `table(header: tuple[str, ...], rows: list[tuple[str, ...]])` |  |
| `documents/markdown.py` | 85 | Function | `todo(text: str)` |  |
| `documents/markdown.py` | 89 | Function | `section_blocks(text: str)` |  |
| `documents/preferences.py` | 73 | Function | `arrange(names)` | A full section order: the given titles first, as given, then the rest in standard order. |
| `documents/preferences.py` | 81 | Class | `ReadmeOptions()` |  |
| `documents/preferences.py` | 98 | Method | `ReadmeOptions.ordered(self)` |  |
| `documents/preferences.py` | 102 | Method | `ReadmeOptions.selected(self)` |  |
| `documents/purpose.py` | 65 | Class | `Purpose()` |  |
| `documents/purpose.py` | 70 | Function | `detect_purposes(scan: ProjectScan)` |  |
| `documents/readme.py` | 115 | Class | `DraftReadme()` |  |
| `documents/readme.py` | 121 | Function | `brief(text: str)` | A summary short enough for a table cell: cut at its first colon, else at a comma, under BRIEF_CHARS. |
| `documents/readme.py` | 132 | Function | `plural(count: int, word: str)` |  |
| `documents/readme.py` | 141 | Function | `command(path: str)` |  |
| `documents/readme.py` | 436 | Function | `build_readme(scan: ProjectScan, options: ReadmeOptions \| None=None)` |  |
| `documents/standard.py` | 62 | Class | `Section()` |  |
| `documents/standard.py` | 154 | Function | `slug(title: str)` |  |
| `documents/standard.py` | 158 | Function | `render_standard()` |  |
| `documents/wording.py` | 233 | Function | `band_of(level: int)` |  |
| `documents/wording.py` | 238 | Function | `say(key: str, level: int=DEFAULT, **values)` |  |
| `documents/wording.py` | 242 | Function | `glossary(text: str, level: int)` |  |
| `documents/wording.py` | 315 | Function | `technical_notes(scan: ProjectScan, level: int)` |  |
| `documents/wording.py` | 323 | Function | `describe_level(level: int)` | The line under the wording slider: the voice and what the position adds. |
| `gui/window.py` | 90 | Function | `moved(order, index: int, position: int)` | order with the item at index moved to position (1-based, clamped to the list). |
| `gui/window.py` | 100 | Function | `section_rows(order, included)` |  |
| `gui/window.py` | 104 | Function | `confirm_text(target: Path, folders: bool, options: ReadmeOptions, existing: list[str])` |  |
| `gui/window.py` | 117 | Function | `finished_text(paths)` |  |
| `gui/window.py` | 125 | Function | `open_folder(folder: Path)` |  |
| `gui/window.py` | 161 | Function | `run_gui()` |  |
| `project/files.py` | 87 | Class | `ProjectFiles()` |  |
| `project/files.py` | 95 | Function | `visible(name: str)` | name with control and bidirectional characters written as \uXXXX. |
| `project/files.py` | 108 | Function | `is_excluded_file(name: str)` |  |
| `project/files.py` | 114 | Function | `subfolders(folder: Path)` | The folders directly inside folder that a scan would enter, sorted by name; hidden ones left out. |
| `project/files.py` | 125 | Function | `list_project(root: Path)` | Walk root once: the files to describe, and the tree to draw. |
| `project/kinds.py` | 82 | Function | `file_role(path: PurePosixPath)` |  |
| `project/metadata.py` | 104 | Class | `ProjectMetadata()` |  |
| `project/metadata.py` | 124 | Function | `read_text(path: Path)` |  |
| `project/metadata.py` | 153 | Function | `readme_lead(text: str)` | The first ordinary paragraph after a README's title, past the standard byline (version, author, affiliation). |
| `project/metadata.py` | 172 | Function | `readme_title(text: str)` |  |
| `project/metadata.py` | 177 | Function | `changelog_entries(text: str, limit: int=MAX_RECENT)` | The first limit level-2 headings outside code fences, without the ##. |
| `project/metadata.py` | 191 | Function | `changelog_latest(text: str)` |  |
| `project/metadata.py` | 196 | Function | `read_metadata(root: Path, files: tuple[PurePosixPath, ...], python: PythonSummary)` |  |
| `project/python_code.py` | 104 | Class | `Option()` |  |
| `project/python_code.py` | 109 | Method | `Option.positional(self)` |  |
| `project/python_code.py` | 114 | Class | `ModuleInfo()` |  |
| `project/python_code.py` | 138 | Class | `PythonSummary()` |  |
| `project/python_code.py` | 150 | Method | `PythonSummary.app_imports(self)` |  |
| `project/python_code.py` | 154 | Method | `PythonSummary.uses_tkinter(self)` |  |
| `project/python_code.py` | 158 | Method | `PythonSummary.uses_command_line(self)` |  |
| `project/python_code.py` | 162 | Method | `PythonSummary.options(self)` |  |
| `project/python_code.py` | 170 | Method | `PythonSummary.env_vars(self)` |  |
| `project/python_code.py` | 174 | Method | `PythonSummary.python_requires(self)` |  |
| `project/python_code.py` | 178 | Function | `is_test_path(path: str)` |  |
| `project/python_code.py` | 188 | Function | `header_sections(docstring: str)` | Every 'Title' over a line of dashes, with its text: line breaks and indentation kept, blank edges trimmed. |
| `project/python_code.py` | 207 | Function | `as_paragraph(text: str)` | Section text joined into one line, for a summary or a table cell. |
| `project/python_code.py` | 212 | Function | `statements(text: str)` | Separate statements of six-section header text: a line at the margin starts one, lines indented less than four spaces continue it, and a blank line or a code line (four or more spaces) ends it. |
| `project/python_code.py` | 233 | Function | `paragraphs(text: str)` | Blank-line-separated paragraphs of section text, each joined into one line. |
| `project/python_code.py` | 270 | Function | `first_sentence(text: str)` |  |
| `project/python_code.py` | 279 | Function | `describe_docstring(docstring: str)` | (summary, purpose, sections) from a module docstring; see Settings / parameters above. |
| `project/python_code.py` | 326 | Function | `analyze_module(root: Path, relative: PurePosixPath)` |  |
| `project/python_code.py` | 403 | Function | `analyze_python(root: Path, files: list[PurePosixPath] \| tuple[PurePosixPath, ...])` |  |
| `project/scan.py` | 87 | Class | `Component()` |  |
| `project/scan.py` | 95 | Class | `ProjectScan()` |  |
| `project/scan.py` | 110 | Method | `ProjectScan.has_window(self)` |  |
| `project/scan.py` | 114 | Method | `ProjectScan.has_command_line(self)` |  |
| `project/scan.py` | 118 | Method | `ProjectScan.entry_point(self)` |  |
| `project/scan.py` | 122 | Method | `ProjectScan.has_readme(self)` |  |
| `project/scan.py` | 125 | Method | `ProjectScan.module(self, path: str)` |  |
| `project/scan.py` | 129 | Method | `ProjectScan.project_type(self)` |  |
| `project/scan.py` | 147 | Method | `ProjectScan.description_and_source(self)` |  |
| `project/scan.py` | 159 | Method | `ProjectScan.description(self)` |  |
| `project/scan.py` | 163 | Function | `validate_root(root: Path)` |  |
| `project/scan.py` | 172 | Function | `readable_name(folder: str)` |  |
| `project/scan.py` | 201 | Function | `repository_root(root: Path)` | The nearest folder at or above root that holds .git (a folder, or a file for a worktree), or None. |
| `project/scan.py` | 227 | Function | `scan_project(root: Path)` |  |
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
- 41 files were described; folders named `.git`, `.hg`, `.idea`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache` and similar were not entered.
- 33 Python modules were parsed; none were past the limit.
- Standard-library modules imported by non-test code: `argparse`, `ast`, `collections`, `dataclasses`, `datetime`, `json`, `os`, `pathlib`, `queue`, `re`, `subprocess`, `sys`, `tempfile`, `textwrap`, `threading`, `tkinter`, `tomllib`, `unicodedata`.
- Internal imports (the project's own modules and folders): `cli`, `documents`, `gui`, `project`, `support`, `version`.
- Third-party imports are a guess: anything neither standard library nor internal; none were found.
- Tests are functions whose names start with test in test files: 89 in 10 files.
- Identity: affiliation from `version.py`, author from `version.py`, name from `version.py`, repository_url from `version.py`, version from `version.py`.
- Version history is read from the level-2 headings of `docs/CHANGELOG.md` (5 shown).
- 11 command-line options were read from literal add_argument calls in `cli.py`.
- The offline statement is based on imports written by name; a module loaded with `__import__` or `importlib`, or code run through `exec`, is not seen.
- Module roles come from the Purpose section of each module's header, else its docstring's first paragraph.
- Limits: files over 2,000,000 bytes are not parsed, at most 400 modules are analyzed, and files are read as UTF-8 with invalid bytes replaced.
- Project type evidence: Desktop application (imports tkinter); Command-line tool (parses command-line arguments); Documentation generator (file documents/markdown.py).
- Scanned 2026-12-20 04:07:48 PM Eastern Standard Time by ReadmeBuilder 2.5.0.

## Testing

```bash
python -m unittest discover -s tests
```

Runs 89 tests in 10 test files.

| Test file | Tests |
|---|---|
| `tests/test_cli.py` | 8 |
| `tests/test_documents.py` | 26 |
| `tests/test_files.py` | 8 |
| `tests/test_guide.py` | 8 |
| `tests/test_kinds.py` | 4 |
| `tests/test_metadata.py` | 7 |
| `tests/test_purpose.py` | 4 |
| `tests/test_python_code.py` | 14 |
| `tests/test_window.py` | 4 |
| `tests/test_wording.py` | 6 |

## Known Limitations

- Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).
- Python is read in depth; other languages appear in the file counts and folder tree only.
- What a program does for its user is partly inferred from its structure and module headers, so the Features and How It Works sections should be read before publishing, and a project without module documentation gets a thinner draft.
- Nothing runs the scanned project's code and nothing goes over the network.

## Version History

Current version: `2.5.0`. Changes are recorded in `docs/CHANGELOG.md`, newest first.

Recent releases:

- [2.5.0] - 2026-12-20 - Wording slider, section order, preview, and confirmations
- [2.4.0] - 2026-12-20 - Detail slider changes how the code guide is written
- [2.3.0] - 2026-12-20 - Configurable README sections and evidence detail
- [2.2.0] - 2026-12-20 - The Brisart README Standard, finished drafts, and collection READMEs for several projects
- [2.1.2] - 2026-12-20 - Root README restored and every module header reviewed

## Author

Jason Brisart, Brisart Research Archive.

Repository: https://github.com/JasonBrisart/BrisartResearchArchive

## License

See `../../LICENSE.md`: no license in the project folder, so the repository root's license applies.
