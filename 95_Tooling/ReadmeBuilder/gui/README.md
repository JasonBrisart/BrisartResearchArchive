# gui/

The desktop window. It is a folder of its own so that tkinter is imported only when the window is actually opened: `cli.py` imports this folder only when `run.py` is started without a project folder, and a command-line run never loads it.

## Contents

| Path | What it is |
|---|---|
| `window.py` | `run_gui`: choose a project folder, choose whether every folder also gets a draft, build on a background thread so the window stays responsive, and open the output folder afterwards. |

## How It Connects

- Uses: `documents/build.py` (the same `create_readme_draft` the command line calls), `version.py` (title and attribution)
- Used by: `cli.py`

## Tests

The window is not covered by automated tests. `tests/test_cli.py` checks that a command-line run does not load tkinter and that a Python without tkinter gets a clear message. Check the window by eye after changing it.
