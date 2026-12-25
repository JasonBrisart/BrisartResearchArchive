<!-- Written by ReadmeBuilder v3.10.0 on 2026-12-24 11:53:24 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# project/

<!-- readmebuilder:guessed-lead -->
Holds the code that scans a project once, decides which files of a project ReadmeBuilder looks at, and more.

## Contents

| Path | What it is |
|---|---|
| `bcc_code.py` | Reads Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC files are known to contain. |
| `behaviour.py` | Reads what a project's Python code does when it runs, from the syntax tree and without running it. |
| `cache.py` | Remember what ReadmeBuilder learned from each Python file, so a file that has not changed since the last scan is not read and parsed again. |
| `files.py` | Decides which files of a project ReadmeBuilder looks at, and draws the project's folder tree, in one walk of the folder. |
| `git.py` | Answers the two questions ReadmeBuilder asks about Git without running Git: which folder at or above a project is the repository root, and which files the project's .gitignore rules leave out. |
| `kinds.py` | Names what a file is from its name and extension alone, so README tables can describe files that have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources). |
| `metadata.py` | Finds what a project already says about itself, so the README repeats the project's own facts instead of guessing: its name, version, author, and one-line description. |
| `parallel.py` | Runs independent parts of a run on several threads and hands back their results in the order given, so one thread and many give the same output. |
| `python_code.py` | Reads a project's Python files the way Python itself does, through the ast module, and reports what a README needs from each one. |
| `scan.py` | Scans a project once and holds everything the documents describe (ProjectScan). |

## How It Connects

- Uses: `version.py`
- Used by: `cli.py`, `documents/analysis.py`, `documents/build.py`, `documents/check.py`, `documents/claims.py`, `documents/collection.py`, `documents/folders.py`, `documents/guide.py`, `documents/manifest.py`, `documents/narrative.py`, `documents/purpose.py`, `documents/readme.py`, `documents/wording.py`, `documents/write.py`, `gui/window.py`

## Tests

Exercised by `tests/test_bcc_code.py`, `tests/test_behaviour.py`, `tests/test_cache.py`, `tests/test_documents.py`, `tests/test_files.py`, `tests/test_git.py`, `tests/test_guide.py`, `tests/test_kinds.py`, `tests/test_metadata.py`, `tests/test_narrative.py`, `tests/test_parallel.py`, `tests/test_publication.py`, `tests/test_purpose.py`, `tests/test_python_code.py`, `tests/test_window.py`, `tests/test_wording.py`.
