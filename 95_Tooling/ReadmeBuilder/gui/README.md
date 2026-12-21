# gui/

The desktop window. It is a folder of its own so that tkinter is imported only when the window is actually opened: `cli.py` imports this folder only when `run.py` is started without a project folder, and a command-line run never loads it.

## Contents

| Path | What it is |
|---|---|
| `window.py` | `run_gui`: three tabs (Projects, Sections, Detail & Wording), a menu bar (File, Build, Settings, Help), Preview before anything is written, a confirmation before a build and a message when it finishes, and scans on a background thread so the window stays responsive. Preview includes a **Changes vs README.md** page. Also the widget-free helpers `moved`, `section_rows`, `confirm_text`, `finished_text`, `audience_text`, `template_text`, and `diff_text`. |

The **Projects** tab holds the folder list (one folder for a project README, several for a collection), an optional output folder and collection title, the folder-drafts box, the **Add Every Project Inside** button (which finds the projects in a monorepo without entering them), and the **Preview**, **Build README Draft**, and **Open Output Folder** buttons. Preview shows each file and a **Changes vs README.md** page: a unified diff between the draft and the README.md it would replace. The **Sections** tab lists the fourteen standard sections with `[x]` for included; double-click to include or leave one out, and move it with Move Up, Move Down, To Top, To Bottom, or the **Position** slider (1 to 14). The **Detail & Wording** tab starts with **Audience**: Newcomer (20/20), User (60/60), Standard (100/100), Contributor (140/140), or Maintainer (200/200), which sets both sliders at once. The two 0–200 sliders below it are greyed out until **Advanced** is ticked; then they move separately, and any combination that matches no audience shows as Custom. Detail runs from broad to specific (the code guide), Wording from basic terms to technical terms, each with a line naming the current voice. The **Settings** menu turns the confirmation and the finished message on or off and has the Audience choices, the Advanced switch, **Respect .gitignore**, **Choose Template...** and **Clear Template**, and **Load Settings From First Project** and **Save Settings To First Project**, which read and write `.readmebuilder.json` in the first listed folder. None of this changes the Brisart README Standard itself, only the draft being written.

## How It Connects

- Uses: `documents/build.py` (`plan_drafts` for Preview, `create_drafts` for Build, `target_folder` for the confirmation), `documents/preferences.py` (`ReadmeOptions`), `documents/guide.py` and `documents/wording.py` (the lines under the sliders), `documents/standard.py` (Help), `documents/check.py` (`draft_diff`, for the Changes page), `project/files.py` (`subfolders` and `discover_projects`, for the two Add Every buttons), `project/metadata.py` (`read_text`), `version.py` (title and attribution)
- Used by: `cli.py`

## Tests

`tests/test_window.py` checks the helpers above and builds the whole window with a stand-in tkinter, checking that every control is wired, so it runs without a display. Drawing and clicking in a real window are not covered by automated tests; `tests/test_cli.py` checks that a command-line run does not load tkinter and that a Python without tkinter gets a clear message. Check the window by eye after changing it.
