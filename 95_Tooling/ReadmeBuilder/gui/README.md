<!-- Written by ReadmeBuilder v3.6.0 on 2026-12-22 08:09:32 PM Eastern Standard Time. Regenerate it with ReadmeBuilder instead of editing it by hand; text inside readmebuilder:keep blocks is carried into the next version. -->

# gui/

The desktop window. It is a folder of its own so that tkinter is imported only when the window is actually opened: `cli.py` imports this folder only when `run.py` is started without a project folder, and a command-line run never loads it.

## Contents

| Path | What it is |
|---|---|
| `window.py` | The desktop window. |

## How It Connects

- Uses: `documents/build.py`, `documents/check.py`, `documents/guide.py`, `documents/markdown.py`, `documents/preferences.py`, `documents/standard.py`, `documents/template.py`, `documents/wording.py`, `project/files.py`, `project/metadata.py`, `version.py`
- Used by: `cli.py`

## Tests

Exercised by `tests/test_window.py`.
