# docs/

The documents about ReadmeBuilder that are not tied to a single source file. Each Python module documents itself in its own header; this folder holds the release history and the README layout that ReadmeBuilder writes and checks.

## Contents

| Path | What it is |
|---|---|
| `CHANGELOG.md` | Every release, newest first, with what changed, what did not, and how it was tested. |
| `README_STANDARD.md` | The standard README layout: the twelve project sections and where each comes from, the folder layout, the `version.py` identity block shared across Brisart Research Archive, the To do convention, and the check rules. Written so a README can also follow it by hand. |

## How It Connects

ReadmeBuilder reads `CHANGELOG.md` when it describes itself: its newest level-2 heading becomes the latest entry under Version History. The layout in `README_STANDARD.md` matches `README_SECTIONS` in `documents/readme.py` and the rules in `documents/check.py`; change them together.
