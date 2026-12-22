<!-- Draft written by ReadmeBuilder v3.2.0 on 2026-12-22 06:09:00 PM Eastern Standard Time. Review it, fill in any To do, then save it as README.md. -->

# ReadmeBuilder

Version 3.2.0 · Jason Brisart · Brisart Research Archive

**Contents:** [Overview](#overview) · [Quick Start](#quick-start) · [Features](#features) · [Requirements](#requirements) · [Installation](#installation) · [Usage](#usage) · [Configuration](#configuration) · [Project Structure](#project-structure) · [How It Works](#how-it-works) · [Testing](#testing) · [Known Limitations](#known-limitations) · [Version History](#version-history) · [Author](#author) · [License](#license)

## Overview

ReadmeBuilder writes a finished-looking README for a Python project from the project's own files, offline and with the standard library only. It reads the code the way Python does, takes the project's name, version, author, purpose, options, examples, tests, and limitations from what the files already say, and lays them out in the Brisart README Standard: the same fourteen sections every time, from Overview and Quick Start to How It Works and License. Several projects can be described in one collection README. It also checks the README files a project already has and can draft one for every folder. Start it with run.py: with project folders it runs from the command line, and without them it opens the desktop window.

| At a glance |  |
|---|---|
| Version | 3.2.0 |
| Python | 3.10 or newer |
| Dependencies | standard library only |
| Project type | Desktop application, Command-line tool, Documentation generator |
| Interface | desktop window and command line |
| Network | none: no network module is imported |
| Tests | 134 tests in 15 files |
| License | ../../LICENSE.md |

## Quick Start

1. Install Python 3.10 or newer.
2. Get the code from https://github.com/JasonBrisart/BrisartResearchArchive and open the `95_Tooling/ReadmeBuilder` folder.
3. Nothing else to install: the code uses only the standard library.
4. Run `python run.py` to open the window, or give it arguments to use the command line (see Usage).
5. Check that everything works: `python -m unittest discover -s tests`.

## Features

- `--folders`: Also write a README_DRAFT.md for every folder, describing only that folder
- `--publish`: Publish a single README.md instead of three draft artifacts
- `--overwrite-readme`: Allow replacing existing README.md files when publishing
- `--folder-artifacts`: With --publish --folders, include draft artifacts too
- `--gitignore`: Leave out files and folders the project's .gitignore rules ignore
- `--discover`: Treat each FOLDER as a place to search: use every project found inside it
- `--check`: Check existing README.md files without writing; exit 1 if missing or stale
- `--json`: With --check, print the results as one JSON object instead of text
- `--diff`: Print how the draft differs from the existing README.md and write nothing; exit 1 if they differ
- `--preview`: Print the README draft and the paths it would write, and write nothing
- `--save-settings`: Save these settings to .readmebuilder.json in the first project folder, then exit
- `--no-settings`: Ignore a saved .readmebuilder.json
- A desktop window (tkinter)
- A command line with 23 options
- Written in Python with the standard library only; nothing to install
- Works offline: none of its code imports a network module
- Automated tests: 134 tests in 15 files

## Requirements

- Python 3.10 or newer
- No third-party packages
- tkinter, for the desktop window; the command line works without it

## Installation

Nothing to install beyond Python. Copy the project folder and run it from there.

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
| `--folders` | Also write a README_DRAFT.md for every folder, describing only that folder. |
| `--publish` | Publish a single README.md instead of three draft artifacts. |
| `--overwrite-readme` | Allow replacing existing README.md files when publishing. |
| `--folder-artifacts` | With --publish --folders, include draft artifacts too. |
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

<!-- readmebuilder:keep ci -->
For CI, run `python run.py . --check`. It checks existing READMEs without writing anything and exits 1 when a root README is missing or any README is stale, including facts the code no longer matches (test counts, the options table, the required Python version). Add `--json` for one machine-readable object, or `--discover` to check every project inside a monorepo. Before regenerating, `python run.py . --diff` shows what would change.

Hand-written text survives regeneration when it is wrapped in `<!-- readmebuilder:keep -->` and `<!-- readmebuilder:end -->` lines, as this paragraph is. Settings saved with `--save-settings` live in `.readmebuilder.json` and are used on every run until `--no-settings` or an explicit flag overrides them.
<!-- readmebuilder:end -->

## Configuration

Settings files the code names: `.readmebuilder.json` (`SETTINGS_FILENAME` in `version.py`). The file is in the project folder only once it has been written.

## Project Structure

| Path | What it is |
|---|---|
| `docs/` | The documents about ReadmeBuilder that are not tied to a single source file. |
| `documents/` | The writing half of ReadmeBuilder. |
| `gui/` | The desktop window. |
| `project/` | The scanning half of ReadmeBuilder. |
| `tests/` | The automated test suite. |
| `cli.py` | Run ReadmeBuilder from the command line. |
| `README.md` | This README. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files. |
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
│   ├── test_publication.py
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
| `documents/analysis.py` | Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `documents/build.py` | Produce a run's files the way both the command line and the window do. |
| `documents/check.py` | Check every README.md already in the project against the project as it is now. |
| `documents/collection.py` | Describe several projects in one document. |
| `documents/folders.py` | Write a README draft for each folder of a project, describing only that folder. |
| `documents/guide.py` | Write the README's "Where to look in the code" guide at one of 200 detail levels. |
| `documents/keep.py` | Carry hand-written text from an existing README.md into the next draft. |
| `documents/manifest.py` | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `documents/markdown.py` | Write text taken from a scanned project into Markdown safely and consistently. |
| `documents/preferences.py` | Hold the choices a person makes for one draft. |
| `documents/purpose.py` | Infer what kind of project a scan describes. |
| `documents/readme.py` | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `documents/standard.py` | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `documents/template.py` | Lay a project README draft out in a template the author supplies, for a project that must match a house layout. |
| `documents/wording.py` | Set how technical a README draft sounds, at one of 201 positions from 0. |
| `gui/window.py` | The desktop window. |
| `project/bcc_code.py` | Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `project/files.py` | Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `project/git.py` | Answer the two questions ReadmeBuilder asks about Git without running Git. |
| `project/kinds.py` | Name what a file is from its name and extension alone. |
| `project/metadata.py` | Find what a project already says about itself, so the README repeats the project's own facts instead of guessing. |
| `project/python_code.py` | Read a project's Python files the way Python itself does, through the ast module, and report what a README needs from… |
| `project/scan.py` | Scan a project once and hold everything the documents describe (ProjectScan). |
| `cli.py` | Run ReadmeBuilder from the command line. |
| `run.py` | ReadmeBuilder writes a finished-looking README for a Python project from the project's own files. |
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

**Task map:** Each responsibility and the file that owns it, so a change starts in the right place.

| To work on | Open | Main parts |
|---|---|---|
| ReadmeBuilder writes a finished-looking README for a Python project from the project's own files | `run.py` |  |
| Run ReadmeBuilder from the command line | `cli.py` | `build_parser`, `resolve_options`, `run_check`, `run_diff`, `main` |
| Be the one place where ReadmeBuilder's identity and version are written | `version.py` |  |
| Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from | `documents/analysis.py` | `build_analysis` |
| Produce a run's files the way both the command line and the window do | `documents/build.py` | `atomic_write`, `create_readme_draft`, `create_collection_draft`, `plan_drafts`, `create_drafts`, `publication_plan`, `publish_readmes`, `target_folder`, `save_settings` |
| Check every README.md already in the project against the project as it is now | `documents/check.py` | `ReadmeCheck`, `ReadmeCheck.clean`, `ReadmeCheck.as_dict`, `drifted_facts`, `draft_diff`, `check_readmes` |
| Describe several projects in one document | `documents/collection.py` | `ProjectPart`, `demote`, `collection_title`, `build_collection` |
| Write a README draft for each folder of a project, describing only that folder | `documents/folders.py` | `file_summary`, `folder_summary`, `folder_role`, `module_links`, `folder_readmes` |
| Write the README's "Where to look in the code" guide at one of 200 detail levels | `documents/guide.py` | `Finding`, `findings`, `reading_guide`, `describe_level` |
| Carry hand-written text from an existing README.md into the next draft | `documents/keep.py` | `KeptBlock`, `kept_blocks`, `place` |
| Build README_BUILDER_MANIFEST.json, the machine-readable form of a run | `documents/manifest.py` | `build_manifest` |
| Write text taken from a scanned project into Markdown safely and consistently | `documents/markdown.py` | `code`, `fenced`, `cell`, `table`, `todo`, `section_blocks` |
| Hold the choices a person makes for one draft | `documents/preferences.py` | `audience_levels`, `audience_of`, `arrange`, `ReadmeOptions`, `ReadmeOptions.ordered`, `ReadmeOptions.audience`, `ReadmeOptions.selected`, `SavedSettings`, `settings_data`, `parse_settings`, `read_settings`, `with_levels` |
| Infer what kind of project a scan describes | `documents/purpose.py` | `Purpose`, `detect_purposes` |
| Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py) | `documents/readme.py` | `DraftReadme`, `brief`, `plural`, `command`, `build_readme` |
| Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents | `documents/standard.py` | `Section`, `slug`, `render_standard` |
| Lay a project README draft out in a template the author supplies, for a project that must match a house layout | `documents/template.py` | `load_template`, `placeholders`, `named_sections`, `placed_sections`, `render` |
| Set how technical a README draft sounds, at one of 201 positions from 0 | `documents/wording.py` | `band_of`, `say`, `glossary` |
| The desktop window | `gui/window.py` |  |
| Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain | `project/bcc_code.py` |  |
| Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder | `project/files.py` |  |
| Answer the two questions ReadmeBuilder asks about Git without running Git | `project/git.py` |  |
| Name what a file is from its name and extension alone | `project/kinds.py` |  |
| Find what a project already says about itself, so the README repeats the project's own facts instead of guessing | `project/metadata.py` |  |
| Read a project's Python files the way Python itself does, through the ast module, and report what a README needs from… | `project/python_code.py` |  |
| Scan a project once and hold everything the documents describe (ProjectScan) | `project/scan.py` |  |

## Testing

```bash
python -m unittest discover -s tests
```

134 tests in 15 test files, counted from the source, not run here.

| Test file | Tests |
|---|---|
| `tests/test_bcc_code.py` | 2 |
| `tests/test_cli.py` | 14 |
| `tests/test_documents.py` | 37 |
| `tests/test_files.py` | 9 |
| `tests/test_git.py` | 5 |
| `tests/test_guide.py` | 10 |
| `tests/test_keep.py` | 4 |
| `tests/test_kinds.py` | 4 |
| `tests/test_metadata.py` | 7 |
| `tests/test_publication.py` | 2 |
| `tests/test_purpose.py` | 4 |
| `tests/test_python_code.py` | 18 |
| `tests/test_template.py` | 2 |
| `tests/test_window.py` | 7 |
| `tests/test_wording.py` | 9 |

## Known Limitations

- Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).
- Python is read in depth and BCC for its headers and jobs; other languages appear in the file counts and folder tree only.
- What a program does for its user is partly inferred from its structure and module headers, so the Features and How It Works sections should be read before publishing, and a project without module documentation gets a thinner draft.
- Nothing runs the scanned project's code and nothing goes over the network.

## Version History

Current version: `3.2.0`. Changes are recorded in `docs/CHANGELOG.md`, newest first.

Recent releases:

- [3.2.0] - 2026-12-22 - Readable defaults: features from what the program does, one row per file, and drafts that know where they belong
- [3.1.0] - 2026-12-22 - Accurate audience modes: a readable Tour, settings files under Configuration, and whole-clause summaries
- [3.0.0] - 2026-12-20 - Kept text, templates, saved settings, drift checks, diffs, .gitignore, BCC, and monorepo discovery
- [2.7.0] - 2026-12-20 - Read-only README checks for CI
- [2.6.0] - 2026-12-20 - Audience setting for the two sliders

## Author

Jason Brisart, Brisart Research Archive.

Repository: https://github.com/JasonBrisart/BrisartResearchArchive

## License

See `../../LICENSE.md`, the license of the repository this project is part of.
