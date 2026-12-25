<!-- Written by ReadmeBuilder v3.10.0 on 2026-12-24 11:45:00 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# documents/

The writing half of ReadmeBuilder: everything that turns a scan into README files, checks, and the files that record how they were made.

## Contents

| Path | What it is |
|---|---|
| `analysis.py` | Writes README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came from. |
| `build.py` | Produces a run's files the way both the command line and the window do. |
| `check.py` | Checks every README.md already in the project against the project as it is now, so stale documentation is found before it misleads anyone: which standard sections the root README lacks. |
| `claims.py` | Holds what a README says about the code up against what the code does, so a draft never repeats a claim the code contradicts and a check of an existing README reports it. |
| `collection.py` | Describes several projects in one document. |
| `folders.py` | Writes a README draft for each folder of a project, describing only that folder: what it holds, one line per file, and how it connects to the rest of the project. |
| `guide.py` | Writes the README's code guide at one of 200 detail levels. |
| `keep.py` | Carries hand-written text from an existing README.md into the next draft. |
| `manifest.py` | Builds README_BUILDER_MANIFEST.json, the machine-readable form of a run. |
| `markdown.py` | Writes text taken from a scanned project into Markdown safely and consistently. |
| `narrative.py` | Turns what the code does (project/behaviour.py) into sentences a person would write. |
| `preferences.py` | Holds the choices a person makes for one draft. |
| `purpose.py` | Infers what kind of project a scan describes. |
| `readme.py` | Writes README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py). |
| `standard.py` | Defines the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and documents. |
| `template.py` | Lays a project README draft out in a template the author supplies, for a project that must match a house layout (a journal's software-availability page, a department's README format). |
| `wording.py` | Sets how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone who has never used a terminal) to 200 (technical terms, for a developer). |
| `write.py` | Puts a planned set of files on disk so that a run either changes every file it planned or none of them, even when a write fails part way or the program is stopped in the middle. |

## How It Connects

- Uses: `project/behaviour.py`, `project/files.py`, `project/kinds.py`, `project/metadata.py`, `project/parallel.py`, `project/python_code.py`, `project/scan.py`, `version.py`
- Used by: `cli.py`, `gui/window.py`

## Tests

Exercised by `tests/test_bcc_code.py`, `tests/test_cache.py`, `tests/test_cli.py`, `tests/test_documents.py`, `tests/test_guide.py`, `tests/test_keep.py`, `tests/test_metadata.py`, `tests/test_narrative.py`, `tests/test_parallel.py`, `tests/test_publication.py`, `tests/test_purpose.py`, `tests/test_template.py`, `tests/test_window.py`, `tests/test_wording.py`, `tests/test_write.py`.
