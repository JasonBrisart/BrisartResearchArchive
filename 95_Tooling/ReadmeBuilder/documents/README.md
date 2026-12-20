# documents/

The writing half of ReadmeBuilder. Each module turns one `ProjectScan` from `project/` into one kind of output, and `build.py` runs them all for a single scan and writes the results. Keeping every output here means the command line and the window produce exactly the same files through one call.

## Contents

| Path | What it is |
|---|---|
| `build.py` | `create_readme_draft`: checks the folders, scans once, builds every document, and writes each file atomically. The one entry point for the command line and the window. |
| `readme.py` | Writes the project draft in the twelve-section standard layout and defines `README_SECTIONS`, the layout the check also uses. |
| `folders.py` | Writes one draft per folder (Contents, How It Connects, Tests) and provides the file and folder summaries used in the project draft's structure table. |
| `check.py` | Checks every existing README.md for missing standard sections, paths that no longer exist, other version numbers, and leftover To do markers. |
| `analysis.py` | Writes the analysis file: the source of each fact, the sections still marked To do, the check results, and the full scan detail. |
| `manifest.py` | Builds the JSON manifest, the machine-readable form of the same results. |
| `markdown.py` | Markdown helpers every writer shares: code spans and fences that cannot be broken, safe table cells, the To do marker, and Examples sections turned into prose and code. |

## How It Connects

- Uses: `project/scan.py`, `project/files.py`, `project/metadata.py`, `project/python_code.py`, `version.py`
- Used by: `cli.py`, `gui/window.py`

## Tests

Exercised by `tests/test_documents.py`, and end to end by `tests/test_cli.py` through `run.py`.
