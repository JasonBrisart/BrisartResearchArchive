# project/

The scanning half of ReadmeBuilder. These modules read a project and hold the facts every document is written from: which files exist, what each Python module declares, and what the project already says about itself. Nothing here writes a file, so the scan can be reused and tested without producing output, and `documents/` never reads the project directly.

## Contents

| Path | What it is |
|---|---|
| `files.py` | Walks the project once: lists the files to describe and draws the folder tree, skipping excluded folders, secret and generated files, and symbolic links. |
| `python_code.py` | Reads each Python module through the `ast` module: its header sections, classes and functions, imports, argparse options, environment variables, required Python version, identity constants, and test count. |
| `metadata.py` | Finds the project's own name, version, author, description, Python requirement, install file, test command, changelog, and existing README lead, recording where each came from. |
| `scan.py` | Runs the three modules above once and holds the result as `ProjectScan`, adding file-type counts, components, the project kind, and the description the README opens with. |

The modules depend on each other in one direction: `scan.py` uses `files.py`, `python_code.py`, and `metadata.py`; `metadata.py` uses `python_code.py`; `files.py` and `python_code.py` use no other module in this folder.

## How It Connects

- Uses: `version.py` (the output file names, so ReadmeBuilder's own drafts are never scanned)
- Used by: `documents/build.py`, `documents/readme.py`, `documents/folders.py`, `documents/check.py`, `documents/analysis.py`, `documents/manifest.py`

## Tests

Exercised by `tests/test_files.py`, `tests/test_python_code.py`, `tests/test_metadata.py`, and `tests/test_documents.py`.
