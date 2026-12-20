# documents/

The writing half of ReadmeBuilder. Each module turns the `ProjectScan` from `project/` into one kind of output, and `build.py` runs them for one project or a collection and writes the results. Keeping every output here means the command line and the window produce exactly the same files through one call.

## Contents

| Path | What it is |
|---|---|
| `preferences.py` | `ReadmeOptions`: the sections chosen for a draft and the 0-200 detail level, validated once for the window and the command line. |
| `guide.py` | The "Where to look in the code" guide: five voices (Tour, Orientation, Task map, Walkthrough, Reference) across the 200 levels, with file roles, line numbers, and docstrings switching on inside each band. |
| `purpose.py` | Detects the project type (desktop app, command-line tool, web, data analysis, compiler, archiver, security, database, game or simulation, documentation, low-level, library, test-heavy) with the evidence for each. |
| `standard.py` | The Brisart README Standard: the fourteen project sections with what belongs in each, the folder and collection layouts, and the `version.py` identity block. The writer, the check, and `docs/README_STANDARD.md` all come from it. |
| `build.py` | `create_drafts`: checks the folders, scans each project once, builds every document, and writes each file atomically. One folder gives a project README; several give a collection. The one entry point for the command line and the window. |
| `readme.py` | Writes one project's README in the standard, filling every section from the scan and marking To do only what the files cannot answer. |
| `collection.py` | Joins several projects into one README: an overview table, then each project's README one heading level down. Combines the analysis and the manifest the same way. |
| `folders.py` | Writes one draft per folder (Contents, How It Connects, Tests) and provides the file and folder summaries (falling back to `project/kinds.py` roles) and import links the project README uses. |
| `check.py` | Checks every existing README.md for missing standard sections, paths that no longer exist, other version numbers, and leftover To do markers. |
| `analysis.py` | Writes the analysis file: the source of each fact, the sections marked To do or written from the scan, the check results, and the full scan detail. |
| `manifest.py` | Builds the JSON manifest, the machine-readable form of the same results. |
| `markdown.py` | Markdown helpers every writer shares: code spans and fences that cannot be broken, safe table cells, the To do marker, and Examples sections turned into prose and code. |

## How It Connects

- Uses: `project/scan.py`, `project/files.py`, `project/kinds.py`, `project/metadata.py`, `project/python_code.py`, `version.py`
- Used by: `cli.py`, `gui/window.py`

## Tests

Exercised by `tests/test_documents.py`, and end to end by `tests/test_cli.py` through `run.py`.
