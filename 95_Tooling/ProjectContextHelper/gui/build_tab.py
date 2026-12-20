"""
File: gui/build_tab.py

Purpose
-------
Build the Build tab and run builds from the window: project folder selection, the built-in
  profile dropdown with its description, the Build Project Context button, and Open Last
  Export Folder. prepare_build validates on the Tk thread; execute_build runs the export on
  the background worker through application/activity.run_export, which also saves last-used
  settings, records history, and writes the activity log; the outcome becomes status bar text and
  dialogs, including the Build Complete message
  (show_build_complete, with its Git line from format_git_line, a Context Files line naming
  the last part when a character limit split the context, and the memory peak against the limit
  from format_memory_line).

Communication / relationships
-----------------------------
Imports export/pipeline.py (BuildResult), export/settings.py (profile names, ScanSettings),
  gui/state.py (GuiState, apply_profile_defaults, build_settings_from_state), gui/widgets.py
  (open_folder, MUTED, wrapping_label), and application/activity.py (run_export). Imported by
  gui/window.py. Calls state.history_refresh, registered by gui/exports_tab.py, after each successful
  build, and state.activity_refresh, registered by gui/extras_tab.py, after every build. Registers
  start_automatic as state.start_automatic, which gui/extras_tab.py calls when an automatic export is
  due, so this tab stays the only place a build starts. The profile description and the list of
  generated files are optional sections (build_profile_help, build_outputs) the View tab
  can hide.

Settings / parameters
---------------------
Changing the profile applies that preset to every control. The worker queue is polled every
  80 ms. An automatic export (start_automatic) uses the settings it is given, is logged with
  source=automatic, and reports only in the status bar: it never opens a dialog or the export folder,
  because nobody started it by hand. Open Export Folder After Build is read when the build starts.

Edge cases
----------
Validation errors (no folder, bad sizes) appear before any thread starts. During a build the
  button is disabled and the status bar shows the phase and file count. A ValueError from the
  build (such as a completeness stop) shows Build Stopped, cancellation only updates the
  status bar, and other errors show Build Failed. No dialogs appear while the window is
  closing. A failed build keeps the previous last-export folder and saves nothing. The Build
  Complete message omits the Git line when there is no branch or commit and the ZIP line when
  no ZIP was made, and shows an unknown dirty state as "unverified", never "clean".
  start_automatic returns False and starts nothing while another build is running; the schedule
  tries again at its next check.

Known limitations
-----------------
There is no Cancel button; closing the window cancels. The last export folder is remembered
  only for this session (Recent Exports on the Exports tab persists). Edits made during a build apply
  to the next one. execute_build runs on the worker thread and must never touch Tk.

Examples
--------
Usage from the directory containing run.py:

    import tkinter as tk
    from gui.build_tab import create_build_tab
    from gui.state import make_gui_state

    window = tk.Tk()
    frame = tk.Frame(window)
    frame.pack(fill="both", expand=True)
    create_build_tab(frame, window, make_gui_state())
    window.mainloop()
"""

from pathlib import Path
from threading import Event
import time
from typing import Callable
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from export.pipeline import BuildResult
from export.settings import PROFILE_ARCHIVE, PROFILE_STANDARD, VALID_PROFILES, ScanSettings
from gui.state import GuiState, apply_profile_defaults, bind_visibility, build_settings_from_state, optional_section
from gui.widgets import MUTED, open_folder, wrapping_label
from application import activity


def profile_description(profile: str) -> str:
    if profile == PROFILE_STANDARD:
        return (
            "standard: quick everyday backup and project overview. "
            "Creates a ZIP snapshot, folder tree, and file index "
            "without hashes, line counts, full file contents, or "
            "skipped-file details."
        )
    if profile == PROFILE_ARCHIVE:
        return (
            "archive (default): maximum preservation mode. Includes "
            "all available export information with larger limits and "
            "enforced source completeness. Best for backups, long-term "
            "preservation, research archives, and full project records."
        )
    return "Unknown profile."


def prepare_build(state: GuiState) -> tuple[Path, ScanSettings]:
    folder = state.selected_folder.get().strip()
    if not folder:
        raise ValueError("Please select a project folder first.")
    return Path(folder), build_settings_from_state(state)


def execute_build(
    folder: Path,
    settings: ScanSettings,
    cancel: Event | None = None,
    progress: Callable | None = None,
    source: str = "window",
) -> BuildResult:
    # Records history and the activity log, and remembers the settings, exactly as the command line does.
    return activity.run_export(folder, settings, source=source, cancel=cancel, progress=progress, remember=True)


def create_build_tab(
    parent: tk.Frame,
    window: tk.Tk,
    state: GuiState,
) -> None:
    folder_frame = tk.LabelFrame(parent, text="Project Folder", padx=12, pady=12)
    folder_frame.pack(fill="x", padx=16, pady=(16, 8))
    folder_entry = tk.Entry(folder_frame, textvariable=state.selected_folder)
    folder_entry.pack(side="left", fill="x", expand=True)

    def browse() -> None:
        folder = filedialog.askdirectory(title="Select project folder")
        if folder:
            state.selected_folder.set(folder)
            state.status_text.set("Folder selected.")
    tk.Button(folder_frame, text="Browse", command=browse).pack(side="left", padx=(8, 0))

    quick_frame = tk.LabelFrame(parent, text="Quick Export", padx=12, pady=12)
    quick_frame.pack(fill="x", padx=16, pady=(8, 8))
    tk.Label(quick_frame, text="Profile:").grid(row=0, column=0, sticky="w", pady=4)
    profile_menu = ttk.Combobox(
        quick_frame, textvariable=state.profile_var, values=sorted(VALID_PROFILES), state="readonly", width=18,
    )
    profile_menu.grid(row=0, column=1, sticky="w", pady=4)
    profile_description_var = tk.StringVar(value=profile_description(state.profile_var.get()))
    quick_frame.columnconfigure(2, weight=1)
    description = wrapping_label(
        quick_frame, textvariable=profile_description_var, justify="left", anchor="w", fg=MUTED,
    )
    bind_visibility(
        state, "build_profile_help",
        lambda: description.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(6, 0)), description.grid_remove,
    )

    def refresh_profile_description(*_args) -> None:
        apply_profile_defaults(state)
        profile_description_var.set(profile_description(state.profile_var.get()))
    state.profile_var.trace_add("write", refresh_profile_description)

    outputs = optional_section(state, "build_outputs", parent, padx=18, pady=(10, 0))
    tk.Label(
        outputs, justify="left", anchor="w", font=("Segoe UI", 10),
        text=(
            "Generated outputs:\n"
            "\u2022 PROJECT_CONTEXT.md (and PROJECT_CONTEXT_2.md, ... with a character limit)\n"
            "\u2022 PROJECT_MANIFEST.json\n"
            "\u2022 PROJECT_SUMMARY.txt\n"
            "\u2022 PROJECT_CONTEXT_SETTINGS.json\n"
            "\u2022 PROJECT_SNAPSHOT.zip (optional)"
        ),
    ).pack(fill="x")

    build_button = tk.Button(
        parent, text="Build Project Context", height=2, font=("Segoe UI", 12, "bold"),
    )
    build_button.pack(pady=18)

    def finish(kind: str, payload: object, open_after: bool, automatic: bool = False) -> None:
        build_button.config(state="normal")
        if state.closing:
            return
        if state.activity_refresh is not None:
            state.activity_refresh()
        if automatic:
            # No dialog for an export nobody started by hand: the status bar and the activity log say what happened.
            when = time.strftime("%H:%M")
            if kind == "done":
                state.last_export_dir = payload.export_dir
                state.status_text.set(f"Automatic export finished at {when}: {payload.included_count} files.")
                if state.history_refresh is not None:
                    state.history_refresh()
            else:
                reason = str(payload).splitlines()[0] if str(payload) else kind
                state.status_text.set(f"Automatic export at {when} did not finish: {reason}")
            return
        if kind == "done":
            result = payload
            state.last_export_dir = result.export_dir
            state.status_text.set(f"Done. Included {result.included_count} files.")
            if state.history_refresh is not None:
                state.history_refresh()
            show_build_complete(result)
            if open_after:
                open_folder(result.export_dir)
        elif kind == "cancelled":
            state.status_text.set("Build cancelled.")
        elif isinstance(payload, ValueError):
            state.status_text.set("Build stopped.")
            messagebox.showwarning("Build Stopped", str(payload))
        else:
            state.status_text.set("Build failed.")
            messagebox.showerror("Build Failed", str(payload))

    def poll(open_after: bool, automatic: bool = False) -> None:
        for kind, payload in state.jobs.drain():
            if kind == "progress":
                count = f" {payload.completed}/{payload.total}" if payload.total else ""
                label = "Automatic export" if automatic else "Building project context"
                state.status_text.set(f"{label}... {payload.phase}{count}")
            else:
                finish(kind, payload, open_after, automatic)
                return
        window.after(80, lambda: poll(open_after, automatic))

    def start_automatic(folder: Path, settings: ScanSettings) -> bool:
        """Start an automatic export with the given settings; False when a build is already running."""
        if state.jobs.busy:
            return False
        state.status_text.set("Automatic export starting...")
        build_button.config(state="disabled")
        state.jobs.start(lambda cancel, emit: execute_build(folder, settings, cancel, emit, source="automatic"))
        window.after(80, lambda: poll(False, True))
        return True

    state.start_automatic = start_automatic

    def build() -> None:
        if state.jobs.busy:
            return
        try:
            folder, settings = prepare_build(state)
        except ValueError as exc:
            state.status_text.set("Build stopped.")
            messagebox.showwarning("Build Stopped", str(exc))
            return
        except Exception as exc:
            state.status_text.set("Build failed.")
            messagebox.showerror("Build Failed", str(exc))
            return
        open_after = state.open_after_build_var.get()
        state.status_text.set("Building project context...")
        build_button.config(state="disabled")
        state.jobs.start(lambda cancel, emit: execute_build(folder, settings, cancel, emit))
        window.after(80, lambda: poll(open_after))

    build_button.config(command=build)

    def open_last_export() -> None:
        if state.last_export_dir is None:
            messagebox.showinfo("No Export Yet", "Build a project context export first.")
            return
        open_folder(state.last_export_dir)
    tk.Button(parent, text="Open Last Export Folder", command=open_last_export).pack(pady=(0, 8))


def format_git_line(result: BuildResult) -> str:
    if not result.git_branch and not result.git_commit_short:
        return ""
    branch_display = result.git_branch or "(detached HEAD)"
    commit_display = result.git_commit_short or "unknown"
    if result.git_is_dirty is None:
        dirty_display = "unverified"
    elif result.git_is_dirty:
        dirty_display = "dirty"
    else:
        dirty_display = "clean"
    return f"Git: {branch_display} @ {commit_display} ({dirty_display})\n\n"


def format_memory_line(result: BuildResult) -> str:
    peak = f"{result.memory_peak / 1e6:.0f} MB"
    if result.memory_budget is None:
        return f"\nMemory peak: {peak} (the {result.memory_percent}% limit could not be applied)"
    return f"\nMemory peak: {peak} of a {result.memory_budget / 1e6:.0f} MB limit ({result.memory_percent}%)"


def show_build_complete(result: BuildResult) -> None:
    snapshot_line = f"\n- {result.snapshot_path}" if result.snapshot_path else ""
    parts = len(result.context_paths)
    parts_line = f"\nContext Files: {parts} (PROJECT_CONTEXT.md to {result.context_paths[-1].name})" if parts > 1 else ""
    messagebox.showinfo(
        "Build Complete",
        (
            f"Export Folder:\n{result.export_dir}\n\n"
            f"{format_git_line(result)}"
            f"Included Files: {result.included_count}\n"
            f"Skipped Files: {result.skipped_count}"
            f"{parts_line}"
            f"{format_memory_line(result)}"
            f"{snapshot_line}"
        ),
    )
