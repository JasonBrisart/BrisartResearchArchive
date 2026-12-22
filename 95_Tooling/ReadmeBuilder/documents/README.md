<!-- Draft written by ReadmeBuilder v3.2.0 on 2026-12-22 06:09:00 PM Eastern Standard Time. Fill in every To do, then save it as README.md in this folder. -->

# documents/

The writing half of ReadmeBuilder. Each module turns the `ProjectScan` from `project/` into one kind of output, and `build.py` runs them for one project or a collection and writes the results. Keeping every output here means the command line and the window produce exactly the same files through one call.

## Contents

| Path | What it is |
|---|---|
| `analysis.py` | Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `build.py` | Produce a run's files the way both the command line and the window do. |
| `check.py` | Check every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks. |
| `collection.py` | Describe several projects in one document. |
| `folders.py` | Write a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project. |
| `guide.py` | Write the README's "Where to look in the code" guide at one of 200 detail levels. |
| `keep.py` | Carry hand-written text from an existing README.md into the next draft. |
| `manifest.py` | Build README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `markdown.py` | Write text taken from a scanned project into Markdown safely and consistently. |
| `preferences.py` | Hold the choices a person makes for one draft. |
| `purpose.py` | Infer what kind of project a scan describes. |
| `readme.py` | Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `standard.py` | Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `template.py` | Lay a project README draft out in a template the author supplies, for a project that must match a house layout (a journal's software-availability page, a department's README format) while keeping… |
| `wording.py` | Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |

## How It Connects

- Uses: `project/files.py`, `project/kinds.py`, `project/metadata.py`, `project/python_code.py`, `project/scan.py`, `version.py`
- Used by: `cli.py`, `gui/window.py`

## Tests

Exercised by `tests/test_bcc_code.py`, `tests/test_cli.py`, `tests/test_documents.py`, `tests/test_guide.py`, `tests/test_keep.py`, `tests/test_metadata.py`, `tests/test_publication.py`, `tests/test_purpose.py`, `tests/test_template.py`, `tests/test_window.py`, `tests/test_wording.py`.
