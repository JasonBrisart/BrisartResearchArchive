<!-- Written by ReadmeBuilder v3.10.0 on 2026-12-24 11:53:24 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# tests/

<!-- readmebuilder:guessed-lead -->
Holds the code that holds the setup the test files share and more.

## Contents

| Path | What it is |
|---|---|
| `support.py` | Holds the setup the test files share. |
| `test_bcc_code.py` | Verifies project/bcc_code.py and where its results appear. |
| `test_behaviour.py` | Verifies project/behaviour.py, the reader of what code does: that it finds files read, listed, and written, SQLite databases and their tables, network requests, servers and web routes, and code notes. |
| `test_cache.py` | Verifies project/cache.py: a remembered module comes back exactly as it was parsed. |
| `test_cli.py` | Verifies the command line end to end by running run.py as a separate process. |
| `test_documents.py` | Verifies the files a run writes (documents/) from the scan (project/scan.py): readable project names. |
| `test_files.py` | Verifies which files a scan describes and how the tree is drawn (project/files.py). |
| `test_git.py` | Verifies project/git.py and the optional .gitignore filter in project/files.py: each pattern rule of gitignore(5) that project/git.py implements. |
| `test_guide.py` | Verifies documents/guide.py, the 200-level reading guide. |
| `test_keep.py` | Verifies documents/keep.py and the drafts that use it: named and unnamed keep blocks are found with their section. |
| `test_kinds.py` | Verifies project/kinds.py names every file type it lists. |
| `test_metadata.py` | Verifies what project/metadata.py finds a project saying about itself: identity constants, including affiliation and repository, with a root version.py first. |
| `test_narrative.py` | Verifies that a README written for a thinly documented project says what its code does, in plain sentences, and never repeats or lets stand a claim the code contradicts: documents/narrative.py. |
| `test_parallel.py` | Verifies project/parallel.py and the promise it makes to every caller. |
| `test_publication.py` | Verifies publishing in documents/build.py: by default one README.md and nothing else. |
| `test_purpose.py` | Verifies documents/purpose.py: every rule in RULES is detected from an import, a file name, or a file type. |
| `test_python_code.py` | Verifies the Python analysis (project/python_code.py). |
| `test_template.py` | Verifies documents/template.py and templated drafts: placeholders are filled in the template's order with the template's own text kept. |
| `test_window.py` | Verifies the window in gui/window.py without a display. |
| `test_wording.py` | Verifies documents/wording.py, the 0-200 wording slider: position 100 writes the standard wording with nothing added. |
| `test_write.py` | Verifies documents/write.py: a plan is written all-or-nothing. |

## How It Connects

- Uses: `cli.py`, `documents/build.py`, `documents/check.py`, `documents/claims.py`, `documents/folders.py`, `documents/guide.py`, `documents/keep.py`, `documents/manifest.py`, `documents/narrative.py`, `documents/preferences.py`, `documents/purpose.py`, `documents/readme.py`, `documents/standard.py`, `documents/template.py`, `documents/wording.py`, `documents/write.py`, `gui/window.py`, `project/bcc_code.py`, `project/cache.py`, `project/files.py`, `project/git.py`, `project/kinds.py`, `project/metadata.py`, `project/parallel.py`, `project/python_code.py`, `project/scan.py`, `version.py`
- Used by: no other project modules
