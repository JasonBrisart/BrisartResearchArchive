"""
File: gui/exports_tab.py

Purpose
-------
Build the scrollable Exports tab: every export recorded on this computer (Recent Exports), newest
  first, with a filter box, a details line that says what the selected export's folder holds now, and
  the actions a person takes on an export afterwards: open its folder (also by double-clicking the
  row), open its PROJECT_CONTEXT.md, copy the folder path, put its project folder back on the Build
  tab, remove it from the list, refresh, and clear the list.

Communication / relationships
-----------------------------
Imports application/identity.py (the output file names, to describe a folder), gui/state.py (GuiState,
  optional_section), gui/widgets.py (create_scrollable_area, MUTED, open_folder, open_output_file,
  wrapping_label), and application/storage.py (history, remove_history_entry). Imported by
  gui/window.py. Registers its refresh function as state.history_refresh, so the Build tab updates
  the list after every successful export, whichever tab is showing. Use This Project Folder sets
  state.selected_folder, which the Build tab's folder box shows.

Settings / parameters
---------------------
The list is one optional section, exports_history, which the View tab can hide; when it is hidden
  gui/window.py hides this whole tab (the tab has nothing else on it) and shows it again as soon as the
  section is. It shows every entry the history keeps (HISTORY_LIMIT, storage.MAX_HISTORY_ENTRIES, 50).
  Columns: Created, Profile, Included, Skipped, Size (included bytes, in KB below 1 MB), Git, and Project
  Folder; each has a minimum width, the Project Folder column stretches, and a horizontal scroll bar
  appears when the window is narrower than the columns. The filter keeps the rows whose date, profile,
  project folder, export folder, or Git cell contains every word typed (matches), and the line beside it
  counts them. The details line (details_text) gives the export folder, the recorded counts, the
  project folder, and folder_contents: which of the context file (with its part count), manifest,
  summary, settings file, and ZIP (with its size) are in the folder now, or that the folder is gone.

Edge cases
----------
With no history the list shows one row saying so, and with a filter that matches nothing, one row
  saying that; neither row is an export, so every action on it says to select an export first.
  Opening an export whose folder was deleted, or whose recorded path is not a folder at all (the
  history file is plain JSON and can be edited), shows an error and opens nothing; Open Context File
  opens only the export's own PROJECT_CONTEXT.md (open_output_file). Use This Project Folder refuses a
  project folder that no longer exists. Remove From List and Clear History ask first and never delete
  export folders; a busy or unwritable settings folder shows an error and leaves the list as it was.

Known limitations
-----------------
The list does not refresh by itself when another window or the command line records an export; use
  Refresh. The counts and sizes are what was recorded; only the details line looks at the disk. Copy
  Folder Path uses Tk's clipboard, which on some Linux desktops empties when the program closes.

Examples
--------
Usage from the directory containing run.py:

    import tkinter as tk
    from gui.exports_tab import create_exports_tab
    from gui.state import make_gui_state

    window = tk.Tk()
    frame = tk.Frame(window)
    frame.pack(fill="both", expand=True)
    create_exports_tab(frame, make_gui_state())
    window.mainloop()
"""

from pathlib import Path
import os
import tkinter as tk
from tkinter import messagebox, ttk

from application.identity import (
    CONTEXT_FILENAME, MANIFEST_FILENAME, SETTINGS_FILENAME, SNAPSHOT_FILENAME, SUMMARY_FILENAME, is_context_part_filename,
)
from gui.state import GuiState, optional_section
from gui.widgets import MUTED, create_scrollable_area, open_folder, open_output_file, wrapping_label
from application import storage

HISTORY_LIMIT = storage.MAX_HISTORY_ENTRIES
EMPTY_ROW = ("No exports yet.", "", "", "", "", "", "Build a project context export to see it here.")
NO_MATCH_ROW = ("No export matches the filter.", "", "", "", "", "", "")


def create_exports_tab(parent: tk.Frame, state: GuiState) -> None:
    content = create_scrollable_area(parent)
    wrapping_label(
        content, fg=MUTED, anchor="w", justify="left",
        text=(
            "Every export made on this computer, newest first, whether it came from this window or the "
            "command line. Select one to see what its folder holds now; double-click it to open the folder. "
            "Use the View tab to hide this list."
        ),
    ).pack(fill="x", padx=16, pady=(16, 8))
    create_history_section(optional_section(state, "exports_history", content, padx=16, pady=(0, 16)), state)


def git_cell(entry: storage.HistoryEntry) -> str:
    if not entry.git_branch and not entry.git_commit_short:
        return ""
    branch = entry.git_branch or "(detached)"
    return f"{branch}@{entry.git_commit_short}" if entry.git_commit_short else branch


def size_cell(size: int) -> str:
    return f"{size / 1_000_000:.1f} MB" if size >= 1_000_000 else f"{size / 1000:.1f} KB"


def matches(entry: storage.HistoryEntry, text: str) -> bool:
    """True when every word of the filter appears in the entry's date, profile, project folder, export folder, or Git cell."""
    haystack = " ".join((entry.created, entry.profile, entry.root, entry.export_dir, git_cell(entry))).lower()
    return all(word in haystack for word in text.lower().split())


def folder_contents(export_dir: Path) -> str:
    """What the export folder holds now: the context file and its parts, the other outputs, and the ZIP's size."""
    if not export_dir.is_dir():
        return "The folder no longer exists (it was moved or deleted)."
    try:
        names = {entry.name: entry for entry in os.scandir(export_dir) if entry.is_file(follow_symlinks=False)}
    except OSError as exc:
        return f"The folder could not be read ({exc})."
    held = []
    parts = sum(1 for name in names if is_context_part_filename(name))
    if CONTEXT_FILENAME in names:
        held.append(CONTEXT_FILENAME + (f" in {parts + 1} parts" if parts else ""))
    held.extend(name for name in (MANIFEST_FILENAME, SUMMARY_FILENAME, SETTINGS_FILENAME) if name in names)
    if SNAPSHOT_FILENAME in names:
        try:
            held.append(f"{SNAPSHOT_FILENAME} ({size_cell(names[SNAPSHOT_FILENAME].stat(follow_symlinks=False).st_size)})")
        except OSError:
            held.append(SNAPSHOT_FILENAME)
    return "Holds " + ", ".join(held) + "." if held else "The folder holds none of the export's files."


def details_text(entry: storage.HistoryEntry) -> str:
    return (
        f"{entry.export_dir}\n"
        f"{entry.included_count} files included, {entry.skipped_count} skipped, {entry.total_included_bytes} bytes.\n"
        f"Project folder: {entry.root}\n"
        f"{folder_contents(Path(entry.export_dir))}"
    )


def create_history_section(parent: tk.Frame, state: GuiState) -> None:
    frame = tk.LabelFrame(parent, text="Recent Exports", padx=8, pady=8)
    frame.pack(fill="x")

    filter_row = tk.Frame(frame)
    filter_row.pack(fill="x", pady=(0, 6))
    tk.Label(filter_row, text="Filter:").pack(side="left")
    filter_var = tk.StringVar(value="")
    tk.Entry(filter_row, textvariable=filter_var, width=30).pack(side="left", padx=(6, 0))
    count_var = tk.StringVar(value="")
    tk.Label(filter_row, textvariable=count_var, fg=MUTED, anchor="w").pack(side="left", fill="x", expand=True, padx=(12, 0))

    tree_container = tk.Frame(frame)
    tree_container.pack(fill="both", expand=True)
    tree_container.columnconfigure(0, weight=1)
    vertical = tk.Scrollbar(tree_container)
    horizontal = tk.Scrollbar(tree_container, orient="horizontal")

    columns = ("created", "profile", "included", "skipped", "size", "git", "root")
    tree = ttk.Treeview(
        tree_container, columns=columns, show="headings", height=10,
        yscrollcommand=vertical.set, xscrollcommand=horizontal.set,
    )
    for column, title, width, anchor in (
        ("created", "Created", 145, "w"), ("profile", "Profile", 65, "center"), ("included", "Included", 65, "center"),
        ("skipped", "Skipped", 65, "center"), ("size", "Size", 75, "e"), ("git", "Git", 140, "center"),
        ("root", "Project Folder", 230, "w"),
    ):
        tree.heading(column, text=title)
        tree.column(column, width=width, minwidth=min(width, 60), anchor=anchor, stretch=column == "root")
    tree.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    vertical.config(command=tree.yview)
    horizontal.config(command=tree.xview)

    details = tk.StringVar(value="")
    wrapping_label(
        frame, textvariable=details, fg=MUTED, anchor="w", justify="left",
    ).pack(fill="x", pady=(6, 0))

    entry_lookup: dict[str, storage.HistoryEntry] = {}

    def selected_entry() -> storage.HistoryEntry | None:
        selection = tree.selection()
        return entry_lookup.get(selection[0]) if selection else None

    def require_entry() -> storage.HistoryEntry | None:
        entry = selected_entry()
        if entry is None:
            # Nothing selected, or the "No exports yet" row, which stands for no export.
            messagebox.showinfo("No Selection", "Select a recent export first.")
        return entry

    def show_selected(*_args) -> None:
        entry = selected_entry()
        details.set(details_text(entry) if entry is not None else "")

    def refresh_history(*_args) -> None:
        tree.delete(*tree.get_children())
        entry_lookup.clear()
        details.set("")
        entries = storage.recent_entries(limit=HISTORY_LIMIT)
        if not entries:
            count_var.set("")
            tree.insert("", "end", values=EMPTY_ROW)
            return
        shown = [entry for entry in entries if matches(entry, filter_var.get())]
        count_var.set(f"Showing {len(shown)} of {len(entries)} exports." if filter_var.get().strip() else f"{len(entries)} exports.")
        if not shown:
            tree.insert("", "end", values=NO_MATCH_ROW)
            return
        for entry in shown:
            item_id = tree.insert("", "end", values=(
                entry.created, entry.profile, entry.included_count, entry.skipped_count,
                size_cell(entry.total_included_bytes), git_cell(entry), entry.root,
            ))
            entry_lookup[item_id] = entry

    def open_selected_export(*_args) -> None:
        entry = require_entry()
        if entry is None:
            return
        export_dir = Path(entry.export_dir)
        if not export_dir.is_dir():
            messagebox.showerror("Folder Not Found", f"This export folder no longer exists:\n{export_dir}")
            return
        open_folder(export_dir)

    def open_context_file() -> None:
        entry = require_entry()
        if entry is None:
            return
        path = Path(entry.export_dir) / CONTEXT_FILENAME
        if not path.is_file():
            messagebox.showerror("File Not Found", f"This export has no {CONTEXT_FILENAME} any more:\n{path}")
            return
        open_output_file(path)

    def copy_folder_path() -> None:
        entry = require_entry()
        if entry is None:
            return
        tree.clipboard_clear()
        tree.clipboard_append(entry.export_dir)
        state.status_text.set("Export folder path copied.")

    def use_project_folder() -> None:
        entry = require_entry()
        if entry is None:
            return
        if not Path(entry.root).is_dir():
            messagebox.showerror("Folder Not Found", f"This project folder no longer exists:\n{entry.root}")
            return
        state.selected_folder.set(entry.root)
        state.status_text.set("Project folder set from the selected export. Build it from the Build tab.")

    def remove_selected() -> None:
        entry = require_entry()
        if entry is None:
            return
        if not messagebox.askyesno("Remove From List", "Remove this export from the list?\n\nIts folder and files are not deleted."):
            return
        try:
            storage.remove_history_entry(entry)
        except Exception as exc:
            messagebox.showerror("Remove Failed", str(exc))
            return
        refresh_history()
        state.status_text.set("Export removed from the list.")

    def clear_export_history() -> None:
        if not messagebox.askyesno("Clear History", "Remove all recorded export history?\n\nThis only clears this list. It does not delete any actual export files or folders."):
            return
        try:
            storage.clear_history()
        except Exception as exc:
            messagebox.showerror("Clear History Failed", str(exc))
            return
        refresh_history()

    tree.bind("<<TreeviewSelect>>", show_selected)
    tree.bind("<Double-1>", open_selected_export)
    filter_var.trace_add("write", refresh_history)
    refresh_history()
    state.history_refresh = refresh_history

    open_row = tk.Frame(frame)
    open_row.pack(fill="x", pady=(8, 0))
    tk.Button(open_row, text="Open Selected Export Folder", command=open_selected_export).pack(side="left")
    tk.Button(open_row, text="Open Context File", command=open_context_file).pack(side="left", padx=(8, 0))
    tk.Button(open_row, text="Copy Folder Path", command=copy_folder_path).pack(side="left", padx=(8, 0))
    tk.Button(open_row, text="Use This Project Folder", command=use_project_folder).pack(side="left", padx=(8, 0))
    list_row = tk.Frame(frame)
    list_row.pack(fill="x", pady=(6, 0))
    tk.Button(list_row, text="Remove From List", command=remove_selected).pack(side="left")
    tk.Button(list_row, text="Refresh", command=refresh_history).pack(side="left", padx=(8, 0))
    tk.Button(list_row, text="Clear History", command=clear_export_history).pack(side="left", padx=(8, 0))
