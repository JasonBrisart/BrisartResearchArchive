"""
File: gui/exports_tab.py

Purpose
-------
Build the scrollable Exports tab: the list of exports made on this computer (Recent Exports), with
  buttons to open the selected export's folder, refresh the list, and clear it, and a line under the
  list that says where the selected export is and what it holds. Until v4.7.0 this list was a section
  of the Extras tab; it is the one thing a person comes back to after every build, so it has its own
  tab beside Build.

Communication / relationships
-----------------------------
Imports gui/state.py (GuiState, optional_section), gui/widgets.py (create_scrollable_area, MUTED,
  open_folder, wrapping_label), and application/storage.py (history). Imported by gui/window.py.
  Registers its refresh function as state.history_refresh, so the Build tab updates the list after
  every successful export, whichever tab is showing.

Settings / parameters
---------------------
The list is one optional section, exports_history, which the View tab can hide; when it is hidden
  gui/window.py hides this whole tab (the tab has nothing else on it) and shows it again as soon as the
  section is. It shows the newest 20 history entries (storage.recent_entries). Columns can be narrower
  than their text: each has a minimum width, the Project Folder column stretches, and a horizontal scroll
  bar appears when the window is narrower than the columns, so no value is cut off without a way to see it.

Edge cases
----------
With no history the list shows one row saying so. Opening an export whose folder was deleted, or whose
  recorded path is not a folder at all (the history file is plain JSON and can be edited), shows an
  error and opens nothing. Clearing history asks first and never deletes export folders. A busy or
  unwritable settings folder while clearing shows an error and leaves the list as it was.

Known limitations
-----------------
The list does not refresh by itself when another window or the command line records an export; use
  Refresh. Only the newest 20 entries are shown (the history file keeps 50). The tab shows what was
  recorded, not what is on disk now, except for the folder check when opening.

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
import tkinter as tk
from tkinter import messagebox, ttk

from gui.state import GuiState, optional_section
from gui.widgets import MUTED, create_scrollable_area, open_folder, wrapping_label
from application import storage

HISTORY_LIMIT = 20


def create_exports_tab(parent: tk.Frame, state: GuiState) -> None:
    content = create_scrollable_area(parent)
    wrapping_label(
        content, fg=MUTED, anchor="w", justify="left",
        text=(
            "Every export made on this computer, newest first, whether it came from this window or the "
            "command line. Select one to see where it is. Use the View tab to hide this list."
        ),
    ).pack(fill="x", padx=16, pady=(16, 8))
    create_history_section(optional_section(state, "exports_history", content, padx=16, pady=(0, 16)), state)


def git_cell(entry: storage.HistoryEntry) -> str:
    if not entry.git_branch and not entry.git_commit_short:
        return ""
    branch = entry.git_branch or "(detached)"
    return f"{branch}@{entry.git_commit_short}" if entry.git_commit_short else branch


def details_text(entry: storage.HistoryEntry) -> str:
    return (
        f"{entry.export_dir}\n"
        f"{entry.included_count} files included, {entry.skipped_count} skipped, {entry.total_included_bytes} bytes."
    )


def create_history_section(parent: tk.Frame, state: GuiState) -> None:
    frame = tk.LabelFrame(parent, text="Recent Exports", padx=8, pady=8)
    frame.pack(fill="x")
    tree_container = tk.Frame(frame)
    tree_container.pack(fill="both", expand=True)
    tree_container.columnconfigure(0, weight=1)
    vertical = tk.Scrollbar(tree_container)
    horizontal = tk.Scrollbar(tree_container, orient="horizontal")

    columns = ("created", "profile", "included", "skipped", "git", "root")
    tree = ttk.Treeview(
        tree_container, columns=columns, show="headings", height=8,
        yscrollcommand=vertical.set, xscrollcommand=horizontal.set,
    )
    for column, title, width, anchor in (
        ("created", "Created", 145, "w"), ("profile", "Profile", 65, "center"), ("included", "Included", 65, "center"),
        ("skipped", "Skipped", 65, "center"), ("git", "Git", 140, "center"), ("root", "Project Folder", 230, "w"),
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

    def show_selected(*_args) -> None:
        entry = selected_entry()
        details.set(details_text(entry) if entry is not None else "")

    def refresh_history() -> None:
        tree.delete(*tree.get_children())
        entry_lookup.clear()
        details.set("")
        entries = storage.recent_entries(limit=HISTORY_LIMIT)
        if not entries:
            tree.insert("", "end", values=("No exports yet.", "", "", "", "", "Build a project context export to see it here."))
            return
        for entry in entries:
            item_id = tree.insert("", "end", values=(entry.created, entry.profile, entry.included_count, entry.skipped_count, git_cell(entry), entry.root))
            entry_lookup[item_id] = entry

    tree.bind("<<TreeviewSelect>>", show_selected)
    refresh_history()
    state.history_refresh = refresh_history

    def open_selected_export() -> None:
        if not tree.selection():
            messagebox.showinfo("No Selection", "Select a recent export first.")
            return
        entry = selected_entry()
        if entry is None:
            return
        export_dir = Path(entry.export_dir)
        if not export_dir.is_dir():
            messagebox.showerror("Folder Not Found", f"This export folder no longer exists:\n{export_dir}")
            return
        open_folder(export_dir)

    def clear_export_history() -> None:
        if not messagebox.askyesno("Clear History", "Remove all recorded export history?\n\nThis only clears this list. It does not delete any actual export files or folders."):
            return
        try:
            storage.clear_history()
        except Exception as exc:
            messagebox.showerror("Clear History Failed", str(exc))
            return
        refresh_history()

    buttons = tk.Frame(frame)
    buttons.pack(fill="x", pady=(8, 0))
    tk.Button(buttons, text="Open Selected Export Folder", command=open_selected_export).pack(side="left")
    tk.Button(buttons, text="Refresh", command=refresh_history).pack(side="left", padx=(8, 0))
    tk.Button(buttons, text="Clear History", command=clear_export_history).pack(side="left", padx=(8, 0))
