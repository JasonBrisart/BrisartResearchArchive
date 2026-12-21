# docs/

The documents about ReadmeBuilder that are not tied to a single source file. Each Python module documents itself in its own header; this folder holds the release history and the README standard that ReadmeBuilder writes and checks.

## Contents

| Path | What it is |
|---|---|
| `CHANGELOG.md` | Every release, newest first, with what changed, what did not, and how it was tested. |
| `README_STANDARD.md` | The Brisart README Standard: the fourteen project sections and where each comes from, the folder and collection layouts, the `version.py` identity block, the To do convention, kept text, templates, and the check rules including drift. |

## How It Connects

ReadmeBuilder reads `CHANGELOG.md` when it describes itself: its level-2 headings become the latest and recent entries under Version History. `README_STANDARD.md` is written by the program itself with `python run.py --standard`, from `documents/standard.py`; edit the standard there and regenerate this file. `tests/test_documents.py` fails when the two differ.
