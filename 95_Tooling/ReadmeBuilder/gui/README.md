# gui/

The desktop window. It is a folder of its own so that tkinter is imported only when the window is actually opened: `cli.py` imports this folder only when `run.py` is started without a project folder, and a command-line run never loads it.

## Contents

| Path | What it is |
|---|---|
| `window.py` | `run_gui`: build a list of project folders (one for a project README, several for a collection), choose an output folder, a collection title, and folder drafts, build on a background thread so the window stays responsive, and open the output folder afterwards. |

## How It Connects

- Uses: `documents/build.py` (the same `create_drafts` the command line calls), `project/files.py` (`subfolders`, for Add Every Folder Inside), `version.py` (title and attribution)
- Used by: `cli.py`

## Tests

The window is not covered by automated tests. `tests/test_cli.py` checks that a command-line run does not load tkinter and that a Python without tkinter gets a clear message. Check the window by eye after changing it.

The **README Settings** tab has a checkbox for each of the fourteen sections, a 0–200 detail slider (left general, right specific; tick labels every 20) with a live line naming the current voice and what it adds, and **Restore defaults**. It changes only the generated draft, not the shared standard.
