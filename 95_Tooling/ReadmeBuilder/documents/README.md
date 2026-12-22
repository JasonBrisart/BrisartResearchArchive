# documents/

The writing half of ReadmeBuilder. Each module turns the `ProjectScan` from `project/` into one kind of output, and `build.py` runs them for one project or a collection and writes the results. Keeping every output here means the command line and the window produce exactly the same files through one call.

## Contents

| Path | What it is |
|---|---|
| `preferences.py` | `ReadmeOptions`: the sections chosen for a draft, their order, the 0-200 detail level, the 0-200 wording level, the .gitignore filter, and the template, validated once for the window and the command line; `read_settings` and `settings_data` keep them in a project's `.readmebuilder.json`; `arrange` builds a full order from a partial one. `AUDIENCES` pairs the two levels for a reader (Newcomer 20/20, User 60/60, Standard 100/100, Contributor 140/140, Maintainer 200/200). |
| `guide.py` | The "Where to look in the code" guide, covering Python symbols and BCC jobs: five voices (Tour, Orientation, Task map, Walkthrough, Reference) across the 200 detail levels; the Tour opens with a "How it fits together" paragraph and lists each finding as one short bullet; with file roles, line numbers, and docstrings switching on inside each band. |
| `wording.py` | The wording slider: five voices (Plain, Everyday, Balanced, Technical, Specialist) for the draft's fixed sentences, each stating facts with the same certainty (plainer words never make a stronger claim), a "Words used in this README" list below 100 that grows as the slider moves left, and technical notes above 100 that grow as it moves right. 100 is the standard wording. |
| `purpose.py` | Detects the project type (desktop app, command-line tool, web, data analysis, compiler, archiver, security, database, game or simulation, documentation, low-level, library, test-heavy) with the evidence for each. |
| `standard.py` | The Brisart README Standard: the fourteen project sections with what belongs in each, the folder and collection layouts, and the `version.py` identity block. The writer, the check, and `docs/README_STANDARD.md` all come from it. |
| `build.py` | `plan_drafts` scans each project once and builds every document without writing (the preview); `create_drafts` writes that plan atomically. One folder gives a project README; several give a collection. The one entry point for the command line and the window. |
| `readme.py` | Writes one project's README in the standard, in the chosen section order, detail, wording, and layout, filling every section from the scan, carrying kept text over, and marking To do only what the files cannot answer. |
| `collection.py` | Joins several projects into one README: an overview table, then each project's README one heading level down. Combines the analysis and the manifest the same way. |
| `folders.py` | Writes one draft per folder (Contents, How It Connects, Tests) and provides the file and folder summaries (falling back to `project/kinds.py` roles), `folder_role` for the Features list and the Tour, and import links the project README uses. |
| `check.py` | Checks every existing README.md for missing standard sections, paths that no longer exist, other version numbers, facts the code no longer matches (test counts, the options table, the Python version), broken keep markers, and leftover To do markers. Also diffs a draft against the README.md it would replace. |
| `keep.py` | Finds the text an author wrapped in `<!-- readmebuilder:keep -->` ... `<!-- readmebuilder:end -->` and places it back in the same section of the next draft, so hand-written text survives regeneration. |
| `template.py` | Lays a draft out in an author's Markdown template (`{{title}}`, `{{byline}}`, `{{contents}}`, `{{section: NAME}}`, `{{sections}}`) while the content and the standard stay ReadmeBuilder's. |
| `analysis.py` | Writes the analysis file: the source of each fact, the sections marked To do or written from the scan, the check results, and the full scan detail. |
| `manifest.py` | Builds the JSON manifest, the machine-readable form of the same results. |
| `markdown.py` | Markdown helpers every writer shares: code spans and fences that cannot be broken, safe table cells, the To do marker, and Examples sections turned into prose and code. |

## How It Connects

- Uses: `project/scan.py`, `project/files.py`, `project/kinds.py`, `project/metadata.py`, `project/python_code.py`, `version.py`
- Used by: `cli.py`, `gui/window.py`

## Tests

Exercised by `tests/test_documents.py`, `tests/test_keep.py`, `tests/test_template.py`, `tests/test_guide.py`, `tests/test_wording.py`, `tests/test_purpose.py`, and `tests/test_bcc_code.py`, and end to end by `tests/test_cli.py` through `run.py`.
