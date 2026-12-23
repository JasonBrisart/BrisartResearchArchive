"""
File: gui/window.py

Purpose
-------
The desktop window. Three tabs and a menu bar: Projects (the folders to describe, added one by
  one, found as projects inside a folder and picked from a list, or every folder inside one; an output folder, a collection
  title, what to write, README.md or drafts to review, and whether every folder gets one too), Sections (which of the fourteen standard
  sections the draft includes and the order they appear in), and Detail & Wording (an Audience
  choice that sets both 0-200 sliders at once, with Advanced to move them separately). The
  Settings menu adds the .gitignore filter, a template, and saving or loading the settings kept
  in the first project. Preview shows exactly what would be written before anything is written: a
  Summary page listing every file as new or replacing one, with its To do markers, each main file,
  a page comparing the draft to the README.md it would replace, and the folder files, and Write These Files
  writes exactly what was previewed. Write asks for confirmation first, always asks before an
  existing README.md is replaced, warns before a run would drop text marked to keep, and says when
  it has finished. Preview, Write, Cancel, the progress of a run, and the status line sit in a
  footer under the tabs, so they work from every tab. Searches and scans run on a background
  thread, so the window never freezes: a progress bar and a line such as "Scanning 12/29 ·
  tool_12, tool_13 · 0:14" show how far the run has got, Cancel (or Escape) stops it with nothing
  written, and the projects that failed are selected in the list so they can be removed.

Communication / relationships
-----------------------------
Imports version.py (title, attribution, repository, output names, PUBLISHED_FILENAME, and
  SETTINGS_FILENAME), documents/markdown.py (TODO_MARKER, for the Preview summary),
  documents/build.py (plan_drafts for Preview and Write, existing_readmes and write_plan for
  writing, lost_blocks_text for the kept-text warning, target_folder for the Changes page,
  save_settings, ProjectsFailed), project/parallel.py (Cancelled, cancel, clock, reset, for
  Cancel and the elapsed time), project/cache.py (enabled, set_enabled, clear, for the remembered
  scans), documents/check.py (draft_diff), documents/preferences.py
  (AUDIENCES, CUSTOM, ReadmeOptions, TITLES, DEFAULT_LEVEL, MAX_LEVEL, audience_levels,
  audience_of, read_settings), documents/template.py (load_template), documents/guide.py and
  documents/wording.py (describe_level, the lines under the sliders), documents/standard.py
  (render_standard, for Help), project/files.py (subfolders, find_projects, found_row), and
  project/metadata.py (read_text). Imported only by cli.py, and only when no project folder is
  given; tests/test_window.py imports it with a stand-in tkinter to check the helpers below and to
  build the whole window.

Settings / parameters
---------------------
run_gui() builds the window and blocks until it closes. open_folder(folder) opens a folder in the
  system file manager (Explorer on Windows, open on macOS, xdg-open elsewhere). The helpers the
  window is built on, kept free of widgets so they can be tested:
  - moved(order, index, position): the order with the section at index moved to a 1-based position.
  - section_rows(order, included): the Sections list lines, such as "[x]  1. Overview".
  - confirm_text(plan, options): the question asked before writing: the folder, the files
    written there, how many go into folders inside it, and the settings.
  - replace_text(paths): the question asked before existing README.md files are replaced, naming
    up to MAX_LISTED (8) of them.
  - choice_text(publishing, folders, artifacts): the line under the Write choice saying exactly
    what Write produces and that an existing README.md is replaced only after a Yes.
  - plan_summary(plan): the Preview's Summary page, ending with the kept-text warning when the
    plan would drop a keep block.
  - project_choices(base, found): the rows of the project chooser and the ones selected at first:
    every top-level project, but not the searched folder itself when other projects were found
    (its README would describe them all) and not a project inside another one.
  - projects_intro(base, found): the line above the chooser, saying what is selected and why.
  - no_projects_text(base): the message when a search finds nothing, naming the marker files.
  - progress_line(kind, progress, elapsed): the line beside the progress bar; before the first
    Progress arrives, what the run is doing (STAGES) and for how long.
  - bar_value(progress): how full the bar is, or None while the total is unknown (the bar then
    only shows that something is happening).
  - ready_text(plan, seconds): the status after a preview, with the time taken and the Python
    files reused from earlier scans. stopped_text(seconds): the status after Cancel.
  - failed_text(exc): the message after ProjectsFailed, saying the failed folders are selected.
  - count_text(count): the heading above the folder list, saying whether the run gives one README
    or one collection README.
  - error_text(kind, exc): the message after a failure; a failed write says nothing was changed,
    because documents/write.py undoes it, and a failed scan says nothing was written.
  - finished_text(paths): the message shown after writing.
  - audience_text(detail, wording): the line above the sliders, naming the audience or Custom.
  - template_text(template): the status line naming the template, or the standard layout.
  - diff_text(readme, difference, exists): the Preview's "Changes vs README.md" page.
  Menus: File (Add Folder, Find Projects Inside, Add Every Folder Inside, Choose Output
  Folder, Quit), Build (Preview, Write, Cancel, Open Output Folder), Settings (Ask before
  building, Tell me when finished, Also write a README for every folder, Audience, Advanced
  sliders, Respect .gitignore, Remember scans between runs, Forget Remembered Scans, Choose
  Template, Clear Template, Load Settings From First Project, Save Settings To First Project,
  Restore defaults), and Help (The README Standard, About).
  Keys: Ctrl+O adds a folder, Ctrl+F finds projects inside a folder, Ctrl+P previews, Ctrl+Enter
  writes, Delete removes the selected folders from the list, Escape in the main window cancels a
  run, and Escape closes a Preview or Help window. Every folder dialog opens where the last one
  was used.
  Projects tab, top to bottom: the folder list and its buttons; a "What to write" box, where Write
  chooses "README.md, ready to publish" (the default; one file, or one per
  folder with the folder choice) or "Drafts to review first" (README_DRAFT.md, README_ANALYSIS.md,
  and README_BUILDER_MANIFEST.json). The button reads Write README.md or Build README Drafts to
  match. "Keep the draft, analysis, and manifest beside every README.md" is available only when
  publishing with a README for every folder; a grey line under the box says what Write will do
  with the current choices. A "Where (optional)" box holds the output folder and collection title.
  Sections tab: double-click or Include / Leave Out toggles the selected section; Move Up, Move
  Down, To Top, and To Bottom move it; the Position slider moves it straight to a place from 1 to
  14; Standard Order resets the order. Detail & Wording tab: the five AUDIENCES
  (documents/preferences.py) as buttons; the sliders are greyed out and follow the audience until
  Advanced is ticked; a combination that matches no audience shows as Custom, and unticking
  Advanced from Custom goes back to Standard. Load Settings sets every control from the first
  project's SETTINGS_FILENAME, ticking Advanced when the saved levels are a Custom pair. The
  window opens at 880x780 (at least 700x620). POLL_MS (100 ms) is how often the Tk thread, the
  only thread that touches a widget, collects a worker's messages: every Progress the worker put
  on the queue, then its result. The window title shows "done/total" while a run has a total.

Edge cases
----------
An empty folder list shows a warning instead of building. A folder already listed is not added
  twice, even when written another way (case, slashes, or ..). Cancel is greyed out during a
  write, which documents/write.py finishes or undoes as one step. Preview, Build, and Find Projects Inside are refused while a search or scan is running.
  Turning off Ask before building skips the question, except the one before an existing README.md
  is replaced and the warning before kept text would be dropped, which are always asked; No to any
  of them writes nothing. A search that finds no project says which files make a folder a project
  and adds nothing; Cancel in the chooser adds nothing. Turning off Tell me when finished skips the closing message,
  and the status line still names what was written. Leaving every section out is allowed: the draft then has a
  title, byline, and nothing else. A template that cannot be used is refused when chosen, and a
  settings file that is not valid is reported without changing any control. Errors from a scan or
  a write appear in a dialog and the status line, and the window stays usable. Open Output
  Folder opens only an existing folder.

Known limitations
-----------------
tests/test_window.py checks the helpers, builds the whole window with a stand-in tkinter, and
  drives a preview, a Cancel, and a failed run through the real worker thread and queue, but no
  real widget is drawn or clicked; check the window by eye after changing it. Settings last until the window closes unless they are saved to a
  project; the Write choice is not saved with them. Write from the main window scans again, so a
  file changed since a preview shows up there; Write These Files in the preview writes what was
  previewed. Closing the window during a write ends the program part way; the next write into
  the same folder finishes or undoes that run (documents/write.py), and its hidden
  .readmebuilder-* files are ignored by scans until then.

Examples
--------
From the folder containing run.py:
    python run.py
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from documents.build import (ProjectsFailed, existing_readmes, lost_blocks_text, plan_drafts, save_settings,
                             target_folder, write_plan)
from documents.check import draft_diff
from documents.guide import describe_level as detail_line
from documents.preferences import AUDIENCES, CUSTOM, DEFAULT_LEVEL, MAX_LEVEL, ReadmeOptions, TITLES, audience_levels, \
    audience_of, read_settings
from documents.template import load_template
from documents.standard import render_standard
from documents.wording import describe_level as wording_line
from project import cache
from project.files import find_projects, found_row, subfolders
from project.parallel import Cancelled, cancel as cancel_run, clock, reset
from project.metadata import read_text
from documents.markdown import TODO_MARKER
from version import AFFILIATION, ANALYSIS_FILENAME, APP_NAME, APP_VERSION, AUTHOR, MANIFEST_FILENAME, \
    PUBLISHED_FILENAME, README_FILENAME, REPOSITORY_URL, SETTINGS_FILENAME

POLL_MS = 100
MAX_LISTED = 8


def moved(order, index: int, position: int) -> tuple[str, ...]:
    """order with the item at index moved to position (1-based, clamped to the list)."""
    items = list(order)
    if not 0 <= index < len(items):
        return tuple(items)
    item = items.pop(index)
    items.insert(max(0, min(len(items), position - 1)), item)
    return tuple(items)


def section_rows(order, included) -> list[str]:
    return [f"[{'x' if title in included else ' '}] {number:2}. {title}" for number, title in enumerate(order, 1)]


def confirm_text(plan, options: ReadmeOptions) -> str:
    """The question asked before writing a plan: where, which files, and with what settings."""
    target = plan[0][0].parent
    main = [path.name for path, _text in plan if path.parent == target]
    elsewhere = len(plan) - len(main)
    lines = [f"Write these files into {target}?", ""] + [f"  {name}" for name in main]
    if elsewhere:
        lines.append(f"  and {elsewhere} file{'s' if elsewhere != 1 else ''} in the folders inside it")
    left_out = len(TITLES) - len(options.selected)
    lines += ["", f"{len(options.selected)} sections" + (f" ({left_out} left out)" if left_out else "")
              + f", {options.audience} audience (detail {options.detail}, wording {options.wording})."]
    return "\n".join(lines)


def replace_text(paths) -> str:
    """The question asked before an existing README.md is replaced; Yes replaces, No writes nothing."""
    paths = list(paths)
    shown = paths[:MAX_LISTED]
    more = len(paths) - len(shown)
    one = len(paths) == 1
    return "\n".join([f"{'This README.md already exists' if one else f'These {len(paths)} README.md files already exist'}:", ""]
                     + [f"  {path}" for path in shown] + ([f"  and {more} more"] if more else [])
                     + ["", f"Replace {'it' if one else 'them'} with the new version? "
                        "Yes replaces; No cancels and writes nothing."])


def project_choices(base: Path, found) -> tuple[list[str], list[int]]:
    """The rows of the project chooser (project/files.py found_row) and the indices selected at first: every project
    that is not inside another one, and the searched folder itself only when it is the only project found."""
    first = [index for index, project in enumerate(found)
             if project.inside is None and (project.path != base or len(found) == 1)]
    return [found_row(base, project) for project in found], first


def projects_intro(base: Path, found) -> str:
    """The line above the project chooser: how many were found, what is selected first and why, and how to change it."""
    nested = sum(1 for project in found if project.inside is not None)
    itself = len(found) > 1 and any(project.path == base for project in found)
    top = len(found) - nested - itself
    text = (f"Found {len(found)} project{'s' if len(found) != 1 else ''}. "
            f"{top} top-level project{'s are' if top != 1 else ' is'} selected.")
    if itself:
        text += " The folder you searched (.) is a project too; it is not selected, because its README would describe all the others."
    if nested:
        text += (f" {nested} {'sits' if nested == 1 else 'sit'} inside another project and "
                 f"{'is' if nested == 1 else 'are'} not selected, because the outer project's README covers "
                 f"{'it' if nested == 1 else 'them'}.")
    return (text + " Each row says which file makes the folder a project. Click, Ctrl+click, or Shift+click to "
            "change the selection, then Add Selected.")


def no_projects_text(base: Path) -> str:
    return (f"No projects were found inside {base}.\n\nA project folder holds version.py, pyproject.toml, setup.py, "
            "setup.cfg, package.json, run.py, main.py, app.py, __main__.py, or .bcc sources. Use Add Folder to add "
            "one that has none of these.")


STAGES = {"preview": "Preparing the preview", "planned": "Scanning", "found": "Looking for projects", "done": "Writing"}


def progress_line(kind: str, progress, elapsed: float) -> str:
    """The line beside the progress bar: the latest Progress (project/parallel.py), or, before the first one
    arrives, what the run is doing and for how long."""
    if progress is not None:
        return progress.text()
    return f"{STAGES.get(kind, 'Working')} · {clock(elapsed)}"


def bar_value(progress) -> float | None:
    """How full the progress bar is, 0-100, or None when the total is not known yet (the bar then just moves)."""
    if progress is None or not progress.total:
        return None
    return 100.0 * min(progress.done, progress.total) / progress.total


def ready_text(plan, seconds: float) -> str:
    """The status after a preview: how many files, how long, and how much of the scan was reused."""
    files = len(plan)
    text = f"Preview ready in {clock(seconds)}: {files} file{'s' if files != 1 else ''} would be written"
    if getattr(plan, "modules", 0):
        text += f" ({plan.reused:,} of {plan.modules:,} Python files reused from the last scan)"
    return text + ". Nothing has been written."


def stopped_text(seconds: float) -> str:
    return f"Stopped after {clock(seconds)}. Nothing was written."


def failed_text(exc) -> str:
    """The message after some projects of a run could not be read (documents/build.py ProjectsFailed)."""
    count = len(exc.failures)
    return (f"{exc}\n\nThe {count} folder{'s' if count != 1 else ''} that failed "
            f"{'are' if count != 1 else 'is'} selected in the Projects list. Press Delete to remove "
            f"{'them' if count != 1 else 'it'}, or fix {'them' if count != 1 else 'it'}, then try again.")


def count_text(count: int) -> str:
    """The heading above the folder list."""
    if not count:
        return "Project folders: none yet. Add one, or use Find Projects Inside for a monorepo."
    return f"Project folders ({count}): " + ("one README for this project." if count == 1
                                            else f"one collection README covering all {count}.")


def audience_text(detail: int, wording: int) -> str:
    """The line above the sliders: the audience the two levels make, or Custom."""
    name = audience_of(detail, wording)
    who = next((who for audience, _d, _w, who in AUDIENCES if audience == name), "a combination set by hand.")
    return f"{name} (detail {detail}, wording {wording}): {who}"


def template_text(template: str | None) -> str:
    """The line naming the template a draft is laid out in."""
    if not template:
        return "Template: none (the standard layout)."
    return f"Template: {Path(template).name} ({template})."


def diff_text(readme: Path, difference: str, exists: bool) -> str:
    """The Preview page comparing the draft with the README.md it would replace."""
    if not exists:
        return f"There is no README.md at {readme}; the whole draft is new."
    if not difference:
        return f"The draft matches {readme} (apart from its first-line comment)."
    return difference


def choice_text(publishing: bool, folders: bool, artifacts: bool) -> str:
    """The line under the Write choice: exactly what Write will produce, and whether a README.md can be replaced."""
    if not publishing:
        text = (f"Writes {README_FILENAME}, {ANALYSIS_FILENAME}, and {MANIFEST_FILENAME} for you to review; "
                f"your {PUBLISHED_FILENAME} is not touched.")
        return text + (f" Every folder also gets its own {README_FILENAME}." if folders else "")
    text = (f"Writes {PUBLISHED_FILENAME} into the project folder and every folder inside it"
            if folders else f"Writes {PUBLISHED_FILENAME} into the project folder")
    if folders and artifacts:
        text += f", with {README_FILENAME}, {ANALYSIS_FILENAME}, and {MANIFEST_FILENAME} beside each one"
    return text + f". You are asked before any existing {PUBLISHED_FILENAME} is replaced."


def plan_summary(plan) -> str:
    """The Preview's first page: every file the plan writes, whether it is new or replaces one, and To do markers left."""
    if not plan:
        return "Nothing would be written."
    target = plan[0][0].parent
    rows, new, replaced, todos = [], 0, 0, 0
    for path, text in plan:
        try:
            name = path.relative_to(target).as_posix()
        except ValueError:
            name = str(path)
        if not path.exists():
            status, new = "new", new + 1
        elif path.name == PUBLISHED_FILENAME:
            status, replaced = "replaces your README.md (you are asked first)", replaced + 1
        else:
            status, replaced = "replaces the earlier file", replaced + 1
        count = text.count(TODO_MARKER)
        todos += count
        lines = text.count("\n") + (0 if text.endswith("\n") else 1)
        rows.append((name, status, f"{lines} line{'s' if lines != 1 else ''}" + (f", {count} To do" if count else "")))
    width = max(len(name) for name, _status, _size in rows)
    out = [f"Nothing has been written yet. Write These Files writes exactly what is listed here, into {target}.", ""]
    out += [f"  {name.ljust(width)}   {status}; {size}" for name, status, size in rows]
    out += ["", f"{len(plan)} file{'s' if len(plan) != 1 else ''}: {new} new, {replaced} replacing an existing file."]
    warning = lost_blocks_text(plan)
    if warning:
        out += ["", warning]
    out.append(f"{todos} To do marker{'s' if todos != 1 else ''} left to fill in." if todos
               else "No To do markers: nothing is left to fill in.")
    return "\n".join(out)


def error_text(kind: str, exc: BaseException) -> str:
    """What went wrong, and what it changed: a failed write is undone (documents/write.py), a failed scan wrote nothing."""
    if kind == "done":
        return f"Could not write the files: {exc}\n\nNothing was changed; every file is as it was before."
    if kind == "found":
        return f"Could not search the folder for projects: {exc}\n\nNo folder was added."
    return f"Could not read the project: {exc}\n\nNothing was written."


def finished_text(paths) -> str:
    paths = list(paths)
    folder = paths[0].parent if paths else ""
    elsewhere = sum(1 for path in paths if path.parent != folder)
    return (f"Wrote {len(paths)} file{'s' if len(paths) != 1 else ''} into {folder}"
            + (f", including {elsewhere} in the folders inside it" if elsewhere else "") + ".")


def open_folder(folder: Path) -> None:
    if not folder.is_dir():
        messagebox.showwarning("Folder Not Found", f"{folder} is not a folder.")
        return
    if sys.platform == "win32":
        os.startfile(folder)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(folder)])
    else:
        subprocess.Popen(["xdg-open", str(folder)])


def _text_window(parent, title: str, pages: list[tuple[str, str]], buttons=()) -> tk.Toplevel:
    """A read-only window with one tab per (name, text) page and optional (label, action) buttons."""
    top = tk.Toplevel(parent)
    top.title(title)
    top.geometry("900x700")
    book = ttk.Notebook(top)
    book.pack(fill="both", expand=True, padx=8, pady=8)
    for name, text in pages:
        frame = ttk.Frame(book)
        view = tk.Text(frame, wrap="word", font=("Consolas", 10))
        bar = tk.Scrollbar(frame, command=view.yview)
        view.config(yscrollcommand=bar.set)
        view.insert("1.0", text)
        view.config(state="disabled")
        bar.pack(side="right", fill="y")
        view.pack(side="left", fill="both", expand=True)
        book.add(frame, text=name)
    row = tk.Frame(top)
    row.pack(pady=(0, 10))
    for label, action in tuple(buttons) + (("Close", top.destroy),):
        tk.Button(row, text=label, command=action, width=22).pack(side="left", padx=4)
    top.bind("<Escape>", lambda _event: top.destroy())
    return top


def run_gui() -> None:
    window = tk.Tk()
    window.title(f"{APP_NAME} v{APP_VERSION}")
    window.geometry("880x780")
    window.minsize(700, 620)

    output_var = tk.StringVar(value="")
    title_var = tk.StringVar(value="")
    folders_var = tk.BooleanVar(value=False)
    mode_var = tk.StringVar(value="publish")
    choice_var = tk.StringVar(value="")
    artifacts_var = tk.BooleanVar(value=False)
    ask_var = tk.BooleanVar(value=True)
    tell_var = tk.BooleanVar(value=True)
    detail_var = tk.IntVar(value=DEFAULT_LEVEL)
    wording_var = tk.IntVar(value=DEFAULT_LEVEL)
    audience_var = tk.StringVar(value="Standard")
    advanced_var = tk.BooleanVar(value=False)
    gitignore_var = tk.BooleanVar(value=False)
    template_var = tk.StringVar(value="")
    status_var = tk.StringVar(value="Add one project folder for its README, or several for one collection README. "
                                    "Preview shows the result before anything is written.")
    cache_var = tk.BooleanVar(value=cache.enabled())
    progress_var = tk.StringVar(value="")
    count_var = tk.StringVar(value=count_text(0))
    results: queue.Queue = queue.Queue()
    last_output: list[Path] = []
    last_folder: list[str] = []
    run = {"kind": "", "started": 0.0, "progress": None, "stopping": False}
    busy = [False]
    preview_roots: list[Path] = []
    pending_options: list[ReadmeOptions] = []
    state = {"order": TITLES, "included": set(TITLES)}

    header = tk.Frame(window)
    header.pack(fill="x", padx=16, pady=(10, 0))
    tk.Label(header, text=APP_NAME, font=("Segoe UI", 15, "bold")).pack(side="left")
    tk.Label(header, text=f"v{APP_VERSION} · {AUTHOR} · {AFFILIATION}", fg="gray").pack(side="left", padx=10, pady=(4, 0))

    # Footer: the actions, the progress of a run, and the status line, the same on every tab -----------
    footer = tk.Frame(window)
    footer.pack(side="bottom", fill="x", padx=16, pady=(0, 10))
    actions = tk.Frame(footer)
    actions.pack(fill="x")
    preview_button = tk.Button(actions, text="Preview", width=14, height=2)
    preview_button.pack(side="left")
    build_button = tk.Button(actions, text="Write README.md", width=20, height=2)
    build_button.pack(side="left", padx=8)
    open_button = tk.Button(actions, text="Open Output Folder", state="disabled",
                            command=lambda: open_folder(last_output[0]) if last_output else None)
    open_button.pack(side="left")
    cancel_button = tk.Button(actions, text="Cancel", width=10, state="disabled")
    cancel_button.pack(side="right")
    progress_row = tk.Frame(footer)       # shown only while a run is going
    bar = ttk.Progressbar(progress_row, mode="determinate", maximum=100)
    bar.pack(fill="x")
    tk.Label(progress_row, textvariable=progress_var, anchor="w", fg="gray25").pack(fill="x")
    status = tk.Label(footer, textvariable=status_var, justify="left", anchor="w")
    status.pack(fill="x", pady=(6, 0))

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=12, pady=8)
    projects_tab, sections_tab, levels_tab = ttk.Frame(notebook), ttk.Frame(notebook), ttk.Frame(notebook)
    notebook.add(projects_tab, text="Projects")
    notebook.add(sections_tab, text="Sections")
    notebook.add(levels_tab, text="Detail & Wording")

    # Projects tab ---------------------------------------------------------------------------
    info = tk.Label(projects_tab, justify="left", anchor="w", fg="gray25",
                    text="Add folders, choose what to write, then Preview or Write. Nothing is written before you "
                         "say so, and an existing README.md is replaced only after a Yes.")
    info.pack(fill="x", padx=20, pady=(10, 6))
    tk.Label(projects_tab, textvariable=count_var, anchor="w", font=("Segoe UI", 10, "bold")).pack(fill="x", padx=20)
    listing = tk.Frame(projects_tab)
    listing.pack(fill="both", expand=True, padx=20)
    folder_list = tk.Listbox(listing, selectmode="extended", height=8)
    scroll = tk.Scrollbar(listing, command=folder_list.yview)
    folder_list.config(yscrollcommand=scroll.set)
    folder_list.pack(side="left", fill="both", expand=True)
    scroll.pack(side="left", fill="y")

    def recount() -> None:
        count_var.set(count_text(folder_list.size()))

    def add(paths) -> None:
        """Add folders not listed yet; the same folder written another way (case, slashes, ..) counts as listed."""
        same = lambda text: os.path.normcase(os.path.abspath(text))
        present = {same(text) for text in folder_list.get(0, "end")}
        for path in paths:
            if same(str(path)) not in present:
                folder_list.insert("end", str(path))
                present.add(same(str(path)))
        recount()

    def ask_folder(title: str) -> str:
        """A folder chosen in the system dialog, starting where the last one was chosen; "" when cancelled."""
        chosen = filedialog.askdirectory(title=title, initialdir=last_folder[0] if last_folder else None)
        if chosen:
            last_folder[:] = [chosen]
        return chosen or ""

    def add_folder() -> None:
        chosen = ask_folder("Add a project folder")
        if chosen:
            add([Path(chosen)])

    def add_inside() -> None:
        chosen = ask_folder("Add every folder inside this folder")
        if chosen:
            found = subfolders(Path(chosen))
            if not found:
                messagebox.showinfo("No Folders", f"{chosen} has no folders inside it to add.")
            add(found)

    def add_projects() -> None:
        """Search a folder for projects on a worker thread; choose_projects then lets the person pick."""
        if busy[0]:
            return
        chosen = ask_folder("Find every project inside this folder")
        if chosen:
            base = Path(chosen)
            status_var.set(f"Looking for projects inside {base}...")
            start("found", lambda report: (base, find_projects(base, nested=True, progress=report)))

    def choose_projects(base: Path, found) -> None:
        """The list of projects found, top-level ones selected; Add Selected adds exactly the selection."""
        if not found:
            status_var.set(f"No projects were found inside {base}.")
            messagebox.showinfo("No Projects", no_projects_text(base))
            return
        rows, selected = project_choices(base, found)
        top = tk.Toplevel(window)
        top.title(f"Projects inside {base}")
        top.geometry("760x520")
        tk.Label(top, text=projects_intro(base, found), justify="left", anchor="w", wraplength=720).pack(
            fill="x", padx=12, pady=(12, 6))
        frame = tk.Frame(top)
        frame.pack(fill="both", expand=True, padx=12)
        choices = tk.Listbox(frame, selectmode="extended", font=("Consolas", 10), exportselection=False)
        bar = tk.Scrollbar(frame, command=choices.yview)
        choices.config(yscrollcommand=bar.set)
        for row in rows:
            choices.insert("end", row)
        bar.pack(side="right", fill="y")
        choices.pack(side="left", fill="both", expand=True)

        def select(indices) -> None:
            choices.selection_clear(0, "end")
            for index in indices:
                choices.selection_set(index)

        def add_selected() -> None:
            picked = [found[index].path for index in choices.curselection()]
            top.destroy()
            add(picked)
            status_var.set(f"Added {len(picked)} project{'s' if len(picked) != 1 else ''} from {base}.")

        select(selected)
        row = tk.Frame(top)
        row.pack(pady=10)
        for label, action in (("Select All", lambda: select(range(len(found)))),
                              ("Top-Level Only", lambda: select(selected)), ("Select None", lambda: select(())),
                              ("Add Selected", add_selected), ("Cancel", top.destroy)):
            tk.Button(row, text=label, width=14, command=action).pack(side="left", padx=4)
        top.bind("<Escape>", lambda _event: top.destroy())

    def remove() -> None:
        for index in reversed(folder_list.curselection()):
            folder_list.delete(index)
        recount()

    def clear_list() -> None:
        folder_list.delete(0, "end")
        recount()

    def browse_output() -> None:
        chosen = ask_folder("Write the files here")
        if chosen:
            output_var.set(chosen)

    controls = tk.Frame(projects_tab)
    controls.pack(fill="x", padx=20, pady=(6, 4))
    for text, action in (("Add Folder", add_folder), ("Find Projects Inside", add_projects),
                         ("Add Every Folder Inside", add_inside), ("Remove", remove),
                         ("Clear", clear_list)):
        tk.Button(controls, text=text, command=action).pack(side="left", padx=(0, 6))
    choice = tk.LabelFrame(projects_tab, text="What to write", padx=10, pady=6)
    choice.pack(fill="x", padx=20, pady=(8, 0))
    tk.Radiobutton(choice, text="README.md, ready to publish", value="publish", variable=mode_var).pack(anchor="w")
    tk.Radiobutton(choice, text="Drafts to review first (README_DRAFT.md, its analysis, and a manifest)",
                   value="drafts", variable=mode_var).pack(anchor="w")
    tk.Checkbutton(choice, text="Also write a README for every folder", variable=folders_var).pack(anchor="w", pady=(4, 0))
    artifacts_box = tk.Checkbutton(choice, text="Keep the draft, analysis, and manifest beside every README.md",
                                   variable=artifacts_var)
    artifacts_box.pack(anchor="w", padx=(20, 0))
    choice_line = tk.Label(choice, textvariable=choice_var, justify="left", anchor="w", fg="gray25")
    choice_line.pack(fill="x", pady=(4, 0))
    fields = tk.LabelFrame(projects_tab, text="Where (optional)", padx=10, pady=6)
    fields.pack(fill="x", padx=20, pady=(8, 0))
    tk.Label(fields, text="Output folder").grid(row=0, column=0, sticky="w")
    tk.Entry(fields, textvariable=output_var).grid(row=0, column=1, sticky="ew", padx=6)
    tk.Button(fields, text="Browse", command=browse_output).grid(row=0, column=2)
    tk.Label(fields, text="Collection title").grid(row=1, column=0, sticky="w", pady=(6, 0))
    tk.Entry(fields, textvariable=title_var).grid(row=1, column=1, columnspan=2, sticky="ew", padx=6, pady=(6, 0))
    fields.columnconfigure(1, weight=1)
    fields.pack_configure(pady=(8, 10))

    # Sections tab ---------------------------------------------------------------------------
    tk.Label(sections_tab, text="Choose the sections and their order", font=("Segoe UI", 12, "bold")).pack(
        anchor="w", padx=20, pady=(12, 2))
    tk.Label(sections_tab, justify="left", wraplength=780,
             text="[x] means the section is included. Double-click a section to include or leave it out, and use the "
                  "buttons or the Position slider to move it. This changes only this draft; the Brisart README "
                  "Standard and the README check keep the standard order.").pack(anchor="w", padx=20)
    body = tk.Frame(sections_tab)
    body.pack(fill="both", expand=True, padx=20, pady=10)
    section_list = tk.Listbox(body, height=len(TITLES), exportselection=False, font=("Consolas", 11), activestyle="none")
    section_list.pack(side="left", fill="both", expand=True)
    side = tk.Frame(body)
    side.pack(side="left", fill="y", padx=(12, 0))
    position_var = tk.IntVar(value=1)
    syncing = [False]

    def selected_index() -> int | None:
        chosen = section_list.curselection()
        return chosen[0] if chosen else None

    def refresh(select: int | None = None) -> None:
        section_list.delete(0, "end")
        for row in section_rows(state["order"], state["included"]):
            section_list.insert("end", row)
        if select is not None:
            section_list.selection_set(select)
            section_list.see(select)
            syncing[0] = True
            position_var.set(select + 1)
            syncing[0] = False

    def move_to(position: int) -> None:
        index = selected_index()
        if index is None:
            return
        state["order"] = moved(state["order"], index, position)
        refresh(max(0, min(len(TITLES) - 1, position - 1)))

    def toggle(_event=None) -> None:
        index = selected_index()
        if index is None:
            return
        title = state["order"][index]
        state["included"].symmetric_difference_update({title})
        refresh(index)

    def on_select(_event=None) -> None:
        index = selected_index()
        if index is not None:
            syncing[0] = True
            position_var.set(index + 1)
            syncing[0] = False

    def on_position(_value=None) -> None:
        if not syncing[0]:
            move_to(position_var.get())

    def standard_order() -> None:
        state["order"] = TITLES
        refresh()

    section_list.bind("<<ListboxSelect>>", on_select)
    section_list.bind("<Double-Button-1>", toggle)
    for text, action in (("Include / Leave Out", toggle),
                         ("Move Up", lambda: move_to((selected_index() or 0))),
                         ("Move Down", lambda: move_to((selected_index() or 0) + 2)),
                         ("To Top", lambda: move_to(1)), ("To Bottom", lambda: move_to(len(TITLES))),
                         ("Include All", lambda: (state["included"].update(TITLES), refresh(selected_index()))),
                         ("Standard Order", standard_order)):
        tk.Button(side, text=text, width=18, command=action).pack(pady=2)
    tk.Label(side, text="Position").pack(pady=(10, 0))
    tk.Scale(side, from_=1, to=len(TITLES), orient="horizontal", resolution=1, variable=position_var,
             command=on_position, length=160).pack()
    refresh()

    # Detail & Wording tab -------------------------------------------------------------------
    tk.Label(levels_tab, text="Audience", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(12, 0))
    tk.Label(levels_tab, wraplength=780, justify="left",
             text="Pick who the README is for; it sets both sliders below. Tick Advanced to move the sliders "
                  "separately for any combination.").pack(anchor="w", padx=20)
    audience_row = tk.Frame(levels_tab)
    audience_row.pack(fill="x", padx=20, pady=(4, 0))
    audience_line = tk.StringVar(value=audience_text(DEFAULT_LEVEL, DEFAULT_LEVEL))
    scales: list = []

    def choose_audience() -> None:
        if audience_var.get() == CUSTOM:
            audience_var.set("Standard")
        detail, wording = audience_levels(audience_var.get())
        detail_var.set(detail)
        wording_var.set(wording)

    def set_advanced() -> None:
        for scale in scales:
            scale.config(state="normal" if advanced_var.get() else "disabled")
        if not advanced_var.get():
            choose_audience()       # leaving Advanced snaps back to the chosen audience

    for name, _detail, _wording, _who in AUDIENCES:
        tk.Radiobutton(audience_row, text=name, value=name, variable=audience_var,
                       command=choose_audience).pack(side="left", padx=(0, 10))
    tk.Checkbutton(levels_tab, text="Advanced: set Detail and Wording separately", variable=advanced_var,
                   command=set_advanced).pack(anchor="w", padx=20, pady=(4, 0))
    tk.Label(levels_tab, textvariable=audience_line, wraplength=780, justify="left").pack(anchor="w", padx=20)

    def follow_levels(*_args) -> None:
        detail, wording = detail_var.get(), wording_var.get()
        audience_line.set(audience_text(detail, wording))
        audience_var.set(audience_of(detail, wording))      # Custom selects no audience button

    def slider(title: str, left: str, right: str, variable: tk.IntVar, describe) -> None:
        tk.Label(levels_tab, text=title, font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(14, 0))
        ends = tk.Frame(levels_tab)
        ends.pack(fill="x", padx=20)
        tk.Label(ends, text=left).pack(side="left")
        tk.Label(ends, text=right).pack(side="right")
        scale = tk.Scale(levels_tab, from_=0, to=MAX_LEVEL, resolution=1, orient="horizontal", variable=variable,
                         tickinterval=20, length=600, showvalue=True, state="disabled")
        scale.pack(fill="x", padx=20)
        scales.append(scale)
        line = tk.StringVar()
        variable.trace_add("write", lambda *_args: line.set(describe(variable.get())))
        variable.trace_add("write", follow_levels)
        line.set(describe(variable.get()))
        tk.Label(levels_tab, textvariable=line, wraplength=780, justify="left").pack(anchor="w", padx=20)

    slider("Detail", "broad / general", "narrow / specific", detail_var, detail_line)
    slider("Wording", "basic terms", "technical terms", wording_var, wording_line)

    def restore_defaults() -> None:
        state["order"], state["included"] = TITLES, set(TITLES)
        refresh()
        advanced_var.set(False)
        audience_var.set("Standard")
        set_advanced()
        gitignore_var.set(False)
        template_var.set("")

    tk.Button(levels_tab, text="Restore defaults", command=restore_defaults).pack(anchor="w", padx=20, pady=16)

    # Running ---------------------------------------------------------------------------------
    def follow_mode(*_args) -> None:
        publishing = mode_var.get() == "publish"
        build_button.config(text="Write README.md" if publishing else "Build README Drafts")
        artifacts_box.config(state="normal" if publishing and folders_var.get() else "disabled")
        choice_var.set(choice_text(publishing, folders_var.get(), publishing and folders_var.get() and artifacts_var.get()))

    mode_var.trace_add("write", follow_mode)
    folders_var.trace_add("write", follow_mode)
    artifacts_var.trace_add("write", follow_mode)
    follow_mode()

    def wrap(_event=None) -> None:
        width = max(200, window.winfo_width() - 80)
        info.config(wraplength=width)
        choice_line.config(wraplength=width - 40)
        status.config(wraplength=width + 40)

    window.bind("<Configure>", wrap)

    def current() -> tuple[list[Path], Path | None, str | None, bool, ReadmeOptions] | None:
        """The folders, output folder, title, folder-README choice, and options set in the window; None if no folder."""
        roots = [Path(text) for text in folder_list.get(0, "end")]
        if not roots:
            notebook.select(projects_tab)
            messagebox.showwarning("No Folder", "Add at least one project folder first.")
            return None
        output = output_var.get().strip()
        options = ReadmeOptions(tuple(title for title in TITLES if title in state["included"]),
                                detail_var.get(), wording_var.get(), tuple(state["order"]), gitignore_var.get(),
                                template_var.get() or None)
        return roots, Path(output) if output else None, title_var.get().strip() or None, folders_var.get(), options

    def start(kind: str, work) -> None:
        """Run work(report) on a worker thread; report puts each Progress on the queue collect() reads."""
        busy[0] = True
        reset()
        run.update(kind=kind, started=time.monotonic(), progress=None, stopping=False)
        preview_button.config(state="disabled")
        build_button.config(state="disabled")
        cancel_button.config(state="disabled" if kind == "done" else "normal")   # a write finishes or is undone
        progress_var.set(progress_line(kind, None, 0.0))
        bar.config(mode="indeterminate")
        bar.start(15)
        progress_row.pack(fill="x", pady=(8, 0), before=status)

        def worker() -> None:
            try:
                results.put((kind, work(lambda progress: results.put(("progress", progress)))))
            except Cancelled:
                results.put(("cancelled", kind))
            except Exception as exc:  # reported in the window; the worker must never die silently
                results.put(("error", (kind, exc)))
        threading.Thread(target=worker, daemon=True).start()
        window.after(POLL_MS, collect)

    def stop() -> None:
        """Cancel: the scan stops at its next file or folder and nothing is written."""
        if busy[0] and run["kind"] != "done":
            cancel_run()
            run["stopping"] = True
            cancel_button.config(state="disabled")
            progress_var.set("Stopping after the files being read now...")

    def finish() -> float:
        """Put the window back after a run; returns how long the run took."""
        busy[0] = False
        bar.stop()
        progress_row.pack_forget()
        preview_button.config(state="normal")
        build_button.config(state="normal")
        cancel_button.config(state="disabled")
        window.title(f"{APP_NAME} v{APP_VERSION}")
        return time.monotonic() - run["started"]

    def show_progress(progress) -> None:
        run["progress"] = progress
        value = bar_value(progress)
        if value is None:
            if str(bar.cget("mode")) != "indeterminate":
                bar.config(mode="indeterminate")
                bar.start(15)
        else:
            if str(bar.cget("mode")) != "determinate":
                bar.stop()
                bar.config(mode="determinate")
            bar.config(value=value)
            window.title(f"{APP_NAME}: {progress.done}/{progress.total}")

    def plan_work(roots, output, title, folders, options):
        publishing = mode_var.get() == "publish"
        artifacts = publishing and folders and artifacts_var.get()
        return lambda report: plan_drafts(roots, output, folders, title, options, publishing, artifacts, progress=report)

    def preview() -> None:
        if busy[0]:
            return
        chosen = current()
        if chosen:
            roots, output, title, folders, options = chosen
            status_var.set(f"Preparing a preview of {len(roots)} project{'s' if len(roots) != 1 else ''}; nothing is written...")
            preview_roots[:] = roots
            pending_options[:] = [options]
            start("preview", plan_work(roots, output, title, folders, options))

    def build() -> None:
        if busy[0]:
            return
        chosen = current()
        if not chosen:
            return
        roots, output, title, folders, options = chosen
        status_var.set(f"Scanning {len(roots)} project{'s' if len(roots) != 1 else ''}...")
        pending_options[:] = [options]
        start("planned", plan_work(roots, output, title, folders, options))

    def write(plan, options: ReadmeOptions) -> None:
        """Ask what must be asked, then write exactly this plan on the worker thread."""
        existing = existing_readmes(plan)
        warning = lost_blocks_text(plan)
        if warning and not messagebox.askyesno("Kept Text Would Be Lost", warning + "\n\nWrite anyway?", icon="warning"):
            status_var.set("Cancelled; nothing was written.")
            return
        if existing:      # replacing a README.md is always asked, even with Ask before building turned off
            if not messagebox.askyesno("Replace Your README?", replace_text(existing)):
                status_var.set("Cancelled; nothing was written.")
                return
        elif ask_var.get() and not messagebox.askyesno("Write These Files?", confirm_text(plan, options)):
            status_var.set("Cancelled; nothing was written.")
            return
        status_var.set(f"Writing {len(plan)} file{'s' if len(plan) != 1 else ''}...")
        start("done", lambda _report: write_plan(plan, overwrite=True))

    def show_preview(plan, roots, options: ReadmeOptions) -> None:
        target = plan[0][0].parent
        main = [(path, text) for path, text in plan if path.parent == target]
        elsewhere = [(path, text) for path, text in plan if path.parent != target]
        pages = [("Summary", plan_summary(plan))] + [(path.name, text) for path, text in main]
        try:
            readme = target / PUBLISHED_FILENAME
            exists = readme.is_file()
            pages.append(("Changes vs README.md", diff_text(readme, draft_diff(read_text(readme) if exists else "",
                                                                              plan[0][1], str(readme)), exists)))
        except (OSError, ValueError):
            pass
        if elsewhere:
            joined = "\n\n".join(f"===== {path} =====\n\n{text}" for path, text in elsewhere)
            pages.append((f"Folder files ({len(elsewhere)})", joined))

        top = None

        def write_from_preview() -> None:
            top.destroy()
            write(plan, options)
        top = _text_window(window, f"Preview: nothing written yet ({len(plan)} files into {target})",
                           pages, (("Write These Files...", write_from_preview),))

    def collect() -> None:
        """Take every message the worker left: progress updates the footer, a result ends the run."""
        while True:
            try:
                kind, payload = results.get_nowait()
            except queue.Empty:
                if busy[0]:
                    if not run["stopping"]:     # the clock keeps moving between progress messages
                        elapsed = time.monotonic() - run["started"]
                        latest = run["progress"]
                        progress_var.set(progress_line(run["kind"], replace(latest, elapsed=elapsed) if latest else None,
                                                       elapsed))
                    window.after(POLL_MS, collect)
                return
            if kind == "progress":
                show_progress(payload)
                continue
            break
        seconds = finish()
        if kind == "found":
            status_var.set(f"Searched in {clock(seconds)}.")
            choose_projects(*payload)
        elif kind == "preview":
            status_var.set(ready_text(payload, seconds))
            show_preview(payload, list(preview_roots), pending_options[0])
        elif kind == "planned":
            status_var.set(f"Scanned in {clock(seconds)}.")
            write(payload, pending_options[0])
        elif kind == "done":
            last_output[:] = [payload[0].parent]
            open_button.config(state="normal")
            status_var.set(finished_text(payload))
            if tell_var.get() and messagebox.askyesno("Finished", finished_text(payload) + "\n\nOpen the folder now?"):
                open_folder(last_output[0])
        elif kind == "cancelled":
            status_var.set(stopped_text(seconds))
        else:
            failed, exc = payload
            if isinstance(exc, ProjectsFailed):
                listed = [os.path.normcase(os.path.abspath(text)) for text in folder_list.get(0, "end")]
                folder_list.selection_clear(0, "end")
                for folder, _reason in exc.failures:
                    key = os.path.normcase(os.path.abspath(str(folder)))
                    if key in listed:
                        folder_list.selection_set(listed.index(key))
                notebook.select(projects_tab)
                message = failed_text(exc)
            else:
                message = error_text(failed, exc)
            status_var.set(message.split("\n", 1)[0])
            messagebox.showerror("Could Not Write" if failed == "done" else "Could Not Read the Folder" if failed == "found"
                                 else "Could Not Read the Project", message)

    preview_button.config(command=preview)
    build_button.config(command=build)
    cancel_button.config(command=stop)

    # Menus ------------------------------------------------------------------------------------
    def choose_output() -> None:
        notebook.select(projects_tab)
        browse_output()

    def choose_template() -> None:
        chosen = filedialog.askopenfilename(title="Choose a README template", filetypes=[("Markdown", "*.md"), ("All files", "*")])
        if not chosen:
            return
        try:
            load_template(chosen)
        except ValueError as exc:
            messagebox.showerror("Template Not Used", str(exc))
            return
        template_var.set(chosen)
        status_var.set(template_text(chosen))

    def first_project() -> Path | None:
        listed = folder_list.get(0, "end")
        if not listed:
            notebook.select(projects_tab)
            messagebox.showwarning("No Folder", "Add a project folder first; settings are kept in the first one.")
            return None
        return Path(listed[0])

    def load_saved() -> None:
        folder = first_project()
        if folder is None:
            return
        try:
            saved = read_settings(folder)
        except ValueError as exc:
            messagebox.showerror("Settings Not Loaded", str(exc))
            return
        if saved is None:
            messagebox.showinfo("No Settings", f"{folder} has no {SETTINGS_FILENAME}.")
            return
        chosen = saved.options
        state["order"] = chosen.ordered
        state["included"] = set(chosen.selected)
        refresh()
        advanced_var.set(audience_of(chosen.detail, chosen.wording) == CUSTOM)
        set_advanced()
        detail_var.set(chosen.detail)
        wording_var.set(chosen.wording)
        gitignore_var.set(chosen.gitignore)
        template_var.set(chosen.template or "")
        folders_var.set(saved.folders)
        status_var.set(f"Loaded settings from {saved.path}. " + template_text(chosen.template))

    def save_current() -> None:
        folder = first_project()
        chosen = current()
        if folder is None or chosen is None:
            return
        try:
            path = save_settings(folder, chosen[4], chosen[3])
        except (OSError, ValueError) as exc:
            messagebox.showerror("Settings Not Saved", str(exc))
            return
        status_var.set(f"Saved settings to {path}.")

    menubar = tk.Menu(window)
    file_menu = tk.Menu(menubar, tearoff=False)
    file_menu.add_command(label="Add Folder...", command=add_folder, accelerator="Ctrl+O")
    file_menu.add_command(label="Find Projects Inside...", command=add_projects, accelerator="Ctrl+F")
    file_menu.add_command(label="Add Every Folder Inside...", command=add_inside)
    file_menu.add_command(label="Choose Output Folder...", command=choose_output)
    file_menu.add_separator()
    file_menu.add_command(label="Quit", command=window.destroy)
    menubar.add_cascade(label="File", menu=file_menu)
    build_menu = tk.Menu(menubar, tearoff=False)
    build_menu.add_command(label="Preview...", command=preview, accelerator="Ctrl+P")
    build_menu.add_command(label="Write...", command=build, accelerator="Ctrl+Enter")
    build_menu.add_command(label="Cancel", command=stop, accelerator="Esc")
    build_menu.add_command(label="Open Output Folder", command=lambda: open_folder(last_output[0]) if last_output else None)
    menubar.add_cascade(label="Build", menu=build_menu)
    settings_menu = tk.Menu(menubar, tearoff=False)
    settings_menu.add_checkbutton(label="Ask before building", variable=ask_var)
    settings_menu.add_checkbutton(label="Tell me when finished", variable=tell_var)
    settings_menu.add_checkbutton(label="Also write a README for every folder", variable=folders_var)
    settings_menu.add_separator()
    audience_menu = tk.Menu(settings_menu, tearoff=False)
    for name, detail, wording, _who in AUDIENCES:
        audience_menu.add_radiobutton(label=f"{name} ({detail}/{wording})", value=name, variable=audience_var,
                                      command=choose_audience)
    settings_menu.add_cascade(label="Audience", menu=audience_menu)
    settings_menu.add_checkbutton(label="Advanced sliders", variable=advanced_var, command=set_advanced)
    settings_menu.add_checkbutton(label="Respect .gitignore", variable=gitignore_var)
    settings_menu.add_checkbutton(label="Remember scans between runs", variable=cache_var,
                                  command=lambda: cache.set_enabled(cache_var.get()))

    def forget_scans() -> None:
        cache.clear()
        status_var.set(f"Forgot every remembered scan in {cache.folder()}; the next scan reads every file again.")
    settings_menu.add_command(label="Forget Remembered Scans", command=forget_scans)
    settings_menu.add_separator()
    settings_menu.add_command(label="Choose Template...", command=choose_template)
    settings_menu.add_command(label="Clear Template", command=lambda: (template_var.set(""), status_var.set(template_text(None))))
    settings_menu.add_separator()
    settings_menu.add_command(label=f"Load Settings From First Project ({SETTINGS_FILENAME})", command=load_saved)
    settings_menu.add_command(label="Save Settings To First Project", command=save_current)
    settings_menu.add_separator()
    settings_menu.add_command(label="Restore defaults", command=restore_defaults)
    menubar.add_cascade(label="Settings", menu=settings_menu)
    help_menu = tk.Menu(menubar, tearoff=False)
    help_menu.add_command(label="The README Standard", command=lambda: _text_window(
        window, "The Brisart README Standard", [("README_STANDARD.md", render_standard())]))
    help_menu.add_command(label=f"About {APP_NAME}", command=lambda: messagebox.showinfo(
        f"About {APP_NAME}", f"{APP_NAME} v{APP_VERSION}\n{AUTHOR} · {AFFILIATION}\n{REPOSITORY_URL}\n\n"
        "Works offline and never runs the code it describes."))
    menubar.add_cascade(label="Help", menu=help_menu)
    window.config(menu=menubar)
    for keys, action in (("<Control-o>", add_folder), ("<Control-f>", add_projects), ("<Control-p>", preview),
                         ("<Control-Return>", build)):
        window.bind(keys, lambda _event, action=action: action())
    folder_list.bind("<Delete>", lambda _event: remove())
    window.bind("<Escape>", lambda _event: stop())

    window.mainloop()
