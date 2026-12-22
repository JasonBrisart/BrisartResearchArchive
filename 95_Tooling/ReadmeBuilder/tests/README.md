<!-- Draft written by ReadmeBuilder v3.2.0 on 2026-12-22 06:09:00 PM Eastern Standard Time. Fill in every To do, then save it as README.md in this folder. -->

# tests/

The automated test suite. Every test builds its own small project in a temporary folder, runs ReadmeBuilder's code against it, and removes it afterwards, so the suite never depends on or changes files outside that folder. It uses only the standard library's `unittest`.

## Contents

| Path | What it is |
|---|---|
| `support.py` | Hold the setup the test files share: put the application folder on sys.path so tests import project/, documents/, cli.py, and version.py the way run.py does, and build small throwaway projects. |
| `test_bcc_code.py` | Verify project/bcc_code.py and where its results appear. |
| `test_cli.py` | Verify the command line end to end by running run.py as a separate process. |
| `test_documents.py` | Verify the files a run writes (documents/) from the scan (project/scan.py): readable project names. |
| `test_files.py` | Verify which files a scan describes and how the tree is drawn (project/files.py). |
| `test_git.py` | Verify project/git.py and the optional .gitignore filter in project/files.py: each pattern rule of gitignore(5) that project/git.py implements. |
| `test_guide.py` | Verify documents/guide.py, the 200-level reading guide. |
| `test_keep.py` | Verify documents/keep.py and the drafts that use it: named and unnamed keep blocks are found with their section. |
| `test_kinds.py` | Verify project/kinds.py names every file type it lists. |
| `test_metadata.py` | Verify what project/metadata.py finds a project saying about itself: identity constants, including affiliation and repository, with a root version.py first. |
| `test_publication.py` | Publication safety and output layout. |
| `test_purpose.py` | Verify documents/purpose.py: every rule in RULES is detected from an import, a file name, or a file type. |
| `test_python_code.py` | Verify the Python analysis (project/python_code.py). |
| `test_template.py` | Verify documents/template.py and templated drafts: placeholders are filled in the template's order with the template's own text kept. |
| `test_window.py` | Verify the window in gui/window.py without a display. |
| `test_wording.py` | Verify documents/wording.py, the 0-200 wording slider: position 100 writes the standard wording with nothing added. |

## How It Connects

- Uses: `cli.py`, `documents/build.py`, `documents/check.py`, `documents/folders.py`, `documents/guide.py`, `documents/keep.py`, `documents/manifest.py`, `documents/preferences.py`, `documents/purpose.py`, `documents/readme.py`, `documents/standard.py`, `documents/template.py`, `documents/wording.py`, `gui/window.py`, `project/bcc_code.py`, `project/files.py`, `project/git.py`, `project/kinds.py`, `project/metadata.py`, `project/python_code.py`, `project/scan.py`, `version.py`
- Used by: no other project modules
