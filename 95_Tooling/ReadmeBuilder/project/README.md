<!-- Written by ReadmeBuilder v3.6.0 on 2026-12-22 08:09:32 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# project/

The scanning half of ReadmeBuilder. These modules read a project and hold the facts every document is written from: which files exist, what each Python module declares, and what the project already says about itself. Nothing here writes a file, so the scan can be reused and tested without producing output, and `documents/` never reads the project directly.

## Contents

| Path | What it is |
|---|---|
| `bcc_code.py` | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `files.py` | Decides which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in one walk of the folder. |
| `git.py` | Answers the two questions ReadmeBuilder asks about Git without running Git: which folder at or above a project is the repository root, and which files the project's .gitignore rules leave out. |
| `kinds.py` | Names what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `metadata.py` | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description. |
| `python_code.py` | Reads a project's Python files the way Python itself does, through the ast module, and report what a README needs from each one. |
| `scan.py` | Scans a project once and hold everything the documents describe (ProjectScan). |

## How It Connects

- Uses: `version.py`
- Used by: `cli.py`, `documents/analysis.py`, `documents/build.py`, `documents/check.py`, `documents/collection.py`, `documents/folders.py`, `documents/guide.py`, `documents/manifest.py`, `documents/purpose.py`, `documents/readme.py`, `documents/wording.py`, `documents/write.py`, `gui/window.py`

## Tests

Exercised by `tests/test_bcc_code.py`, `tests/test_documents.py`, `tests/test_files.py`, `tests/test_git.py`, `tests/test_guide.py`, `tests/test_kinds.py`, `tests/test_metadata.py`, `tests/test_publication.py`, `tests/test_purpose.py`, `tests/test_python_code.py`, `tests/test_wording.py`.
