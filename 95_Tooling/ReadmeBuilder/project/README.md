# project/

The scanning half of ReadmeBuilder. These modules read a project and hold the facts every document is written from: which files exist, what each Python module declares, and what the project already says about itself. Nothing here writes a file, so the scan can be reused and tested without producing output, and `documents/` never reads the project directly.

## Contents

| Path | What it is |
|---|---|
| `files.py` | Walks the project once: lists the files to describe and draws the folder tree, skipping excluded folders, secret and generated files, symbolic links, and, when asked, what `.gitignore` ignores. Also lists the folders inside a folder and discovers every project inside a monorepo. |
| `git.py` | Reads Git's files as text, without running Git: finds the repository root and applies `.gitignore` rules (the repository's, each folder's, and `.git/info/exclude`) as gitignore(5) describes. |
| `bcc_code.py` | Reads Brisart Custom Code (`.bcc`) files for their `##` header (Purpose and the other sections) and their `job` declarations, so BCC sources get summaries and appear in the code guide. |
| `kinds.py` | Names what a file is from its name or extension (about 100 entries: build files, configuration, data, scripts, sources in other languages, BCC test files, assets, archives), so files without headers still get a description. |
| `python_code.py` | Reads each Python module through the `ast` module: its header sections, classes and functions, imports, argparse options with help text worked out without running the code, environment variables, settings files named in `SETTINGS`/`CONFIG` constants, required Python version, identity constants, and test count. `shorten` fits a summary to a length on a whole clause, so tables do not end mid-list. |
| `metadata.py` | Finds the project's own name, version, author, affiliation, repository, description, Python requirement, install file, test command, changelog and its recent entries, and existing README lead, recording where each came from. A root README whose opening paragraph repeats a folder README's is not used as the overview, and neither is kept text or a paragraph from a later section. |
| `scan.py` | Runs `files.py`, `python_code.py`, `bcc_code.py`, and `metadata.py` once and holds the result as `ProjectScan`, adding file-type counts, components, the project kind, and the description the README opens with. A project with no license file of its own, inside a Git repository, uses the repository root's license. |

The modules depend on each other in one direction: `scan.py` uses `files.py`, `git.py`, `python_code.py`, `bcc_code.py`, and `metadata.py`; `files.py` uses `git.py`; `metadata.py` and `bcc_code.py` use `python_code.py`; `git.py`, `kinds.py`, and `python_code.py` use no other module in this folder.

## How It Connects

- Uses: `version.py` (the output and settings file names, so ReadmeBuilder's own files are never scanned)
- Used by: `cli.py`, `documents/build.py`, `documents/readme.py`, `documents/collection.py`, `documents/folders.py`, `documents/check.py`, `documents/analysis.py`, `documents/manifest.py`, `gui/window.py`

## Tests

Exercised by `tests/test_files.py`, `tests/test_git.py`, `tests/test_kinds.py`, `tests/test_python_code.py`, `tests/test_bcc_code.py`, `tests/test_metadata.py`, and `tests/test_documents.py`.
