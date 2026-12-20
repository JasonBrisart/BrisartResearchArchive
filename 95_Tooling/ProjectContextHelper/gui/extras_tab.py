"""
File: gui/extras_tab.py

Purpose
-------
Build the scrollable Extras tab, which holds everything a built-in profile never turns on or that
  most exports do not need to touch: the opt-in Include Git State checkbox with its Git History
  Limit, the Performance section (CPU Cores selector, core meter, and readout), Custom Profiles
  (save everything under a name, then load, delete, or refresh the list), and Automatic Exports and
  Activity Log (export one project folder again every few hours while the window is open, and read
  the last lines of the activity log). Each section can be hidden from the View tab; when all four
  are hidden, gui/window.py hides this whole tab. Recent Exports,
  which used to be a fourth section here, is the Exports tab (gui/exports_tab.py) since v4.7.0.

Communication / relationships
-----------------------------
Imports export/settings.py (built-in profile names, MAX_WORKERS, resolve_workers, worker_limit),
  gui/state.py (GuiState, optional_section, the settings conversions and CPU Cores labels),
  gui/widgets.py (scrollable area, MUTED, wrapping_label, open_folder), application/storage.py
  (profiles), application/schedule.py (the automatic export plan), and application/activity.py (the
  log). Imported by gui/window.py. Starts automatic exports through state.start_automatic
  (gui/build_tab.py) and registers state.activity_refresh and state.automatic_tick.

Settings / parameters
---------------------
Section visibility keys: extras_git, extras_performance, extras_profiles, extras_automatic.
  Automatic exports: Export Automatically, Every (hours) (0.25 to 720, decimals allowed), and a
  project folder that must be an existing full path; Save Automatic Exports stores them
  (automatic_exports.json) and Run Automatic Export Now starts one at once. The window checks
  FIRST_CHECK_MS (5 s) after opening and then every CHECK_EVERY_MS (60 s); an export is due when
  application/schedule.next_due says so, and uses the export settings the window shows at that
  moment. The Activity Log box shows the last LOG_LINES lines, newest at the top, in local time with
  AM/PM and the time zone's letters (EST, CST, ...), refreshed after every build.
  The Git History Limit entry (git_limit_var) sits under Include Git State and is a plain
  non-negative whole number; it is validated when a build or profile save starts, like every size
  field, and it is part of a saved profile. The CPU Cores selector is read-only and lists Auto plus
  only the counts this machine can run (a 4-core machine gets Auto and 1-4). Meter cells are 14 px,
  or 11 px above 16 cores so 32 still fit the minimum window width; used cells are ACCENT and idle
  cells IDLE. The meter uses the same resolve_workers rule as the scanner, so it always matches the
  count the export reports. A saved profile holds every ScanSettings field (including the output
  sections, the Advanced Filters lists, the archive scan and its depth, the Git History Limit, and the
  CPU Cores choice) and the window half: Open Export Folder After Build, which View sections are
  hidden, whether Expert Mode is on, and, when Include the project folder is ticked (the default),
  the project folder. Loading applies all of it. Names are trimmed, and standard and archive are
  reserved in any case. Saving, loading, and deleting a profile each put a line in the status bar.
  Every description wraps to the width the window gives it.

Edge cases
----------
This tab never shows an empty page: with every section hidden, gui/window.py removes the tab from
  the window until one is shown again. The meter and readout redraw whenever workers_var changes,
  including when a profile is applied. A machine reporting more than 32 cores gets a note that only
  32 are used. An empty name, a reserved name, or invalid size fields or Advanced Filters entries
  show a warning before saving; saving over a name asks first; a busy settings folder or an
  unreadable custom_profiles.json shows an error and changes nothing. An automatic export that comes
  due while a build is running waits for the next check; one whose folder has gone missing waits and
  says so; one whose window settings are invalid is skipped, logged, and counted as run. An interval
  outside 0.25 to 720 hours, or an empty or relative folder (which would export the folder the
  program was started from), is refused with a warning.

Known limitations
-----------------
Hiding a section never changes its setting: Git State hidden while checked still adds Git State to
  exports. Profile names are case-sensitive after trimming. Loading a profile is not remembered as
  last-used until a build succeeds (its View choices and Open Export Folder After Build are, at once,
  because those autosave). A profile saved by the command line or by v4.2.0 has no window half;
  loading it leaves those choices as they are and says so. A stored project folder that does not
  exist on this computer is skipped with a note. The meter shows threads requested, not live CPU
  load. The Build tab's profile drop-down keeps showing the built-in profile a loaded custom profile
  was based on; the status bar names the custom profile that was loaded. Automatic exports run only
  while this window is open (use python run.py FOLDER --every-hours H otherwise), never delete old
  exports, and can start up to one minute late.

Examples
--------
Usage from the directory containing run.py:

    import tkinter as tk
    from gui.extras_tab import create_extras_tab
    from gui.state import make_gui_state

    window = tk.Tk()
    frame = tk.Frame(window)
    frame.pack(fill="both", expand=True)
    create_extras_tab(frame, make_gui_state())
    window.mainloop()
"""

from pathlib import Path
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from export.settings import MAX_WORKERS, PROFILE_ARCHIVE, PROFILE_STANDARD, resolve_workers, worker_limit
from gui.state import (
    GuiState,
    apply_custom_profile_to_state,
    apply_profile_window,
    build_settings_from_state,
    core_label,
    current_profile_window,
    label_to_workers,
    optional_section,
    worker_choices,
)
from gui.widgets import MUTED, create_scrollable_area, open_folder, wrapping_label
from application import activity, schedule, storage

ACCENT = "#2f6fde"
IDLE = "#dde3ec"
CHECK_EVERY_MS = 60_000
FIRST_CHECK_MS = 5_000
LOG_LINES = 12


def create_extras_tab(parent: tk.Frame, state: GuiState) -> None:
    content = create_scrollable_area(parent)
    wrapping_label(
        content, fg=MUTED, anchor="w", justify="left",
        text=(
            "Nothing on this tab is turned on by a built-in profile. Export settings are always "
            "remembered between sessions; to start fresh, pick 'standard' or 'archive' on the Build tab. "
            "Use the View tab to hide sections you do not need."
        ),
    ).pack(fill="x", padx=16, pady=(16, 8))

    create_git_section(optional_section(state, "extras_git", content, padx=16, pady=(0, 8)), state)
    create_performance_section(optional_section(state, "extras_performance", content, padx=16, pady=(0, 8)), state)
    create_profiles_section(optional_section(state, "extras_profiles", content, padx=16, pady=(0, 8)), state)
    create_automatic_section(optional_section(state, "extras_automatic", content, padx=16, pady=(0, 16)), state)


def create_automatic_section(parent: tk.Frame, state: GuiState) -> None:
    """Automatic exports every few hours while the window is open, and the activity log."""
    frame = tk.LabelFrame(parent, text="Automatic Exports", padx=12, pady=12)
    frame.pack(fill="x")
    frame.columnconfigure(1, weight=1)
    plan = schedule.load()
    enabled_var = tk.BooleanVar(value=plan.enabled)
    hours_var = tk.StringVar(value=f"{plan.every_hours:g}")
    folder_var = tk.StringVar(value=plan.project_folder)
    status_var = tk.StringVar(value=schedule.describe_next(plan))
    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text=(
            "Export one project again every few hours, with the export settings this window shows when each export "
            "starts, while this window is open. Each export is a new timestamped folder and appears under Exports. "
            "For exports with the window closed, run: python run.py \"<folder>\" --every-hours 6"
        ),
    ).grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 8))
    tk.Checkbutton(frame, text="Export Automatically", variable=enabled_var).grid(row=1, column=0, columnspan=3, sticky="w")
    tk.Label(frame, text="Every (hours):").grid(row=2, column=0, sticky="w", pady=4)
    tk.Entry(frame, textvariable=hours_var, width=8).grid(row=2, column=1, sticky="w", pady=4)
    tk.Label(frame, text="Project Folder:").grid(row=3, column=0, sticky="w", pady=4)
    tk.Entry(frame, textvariable=folder_var).grid(row=3, column=1, sticky="ew", pady=4)
    folder_buttons = tk.Frame(frame)
    folder_buttons.grid(row=4, column=1, sticky="w")

    def browse() -> None:
        chosen = filedialog.askdirectory(title="Project folder for automatic exports")
        if chosen:
            folder_var.set(chosen)

    tk.Button(folder_buttons, text="Browse", command=browse).pack(side="left")
    tk.Button(folder_buttons, text="Use Build Tab Folder", command=lambda: folder_var.set(state.selected_folder.get().strip())).pack(side="left", padx=(8, 0))
    wrapping_label(frame, textvariable=status_var, fg=MUTED, anchor="w", justify="left").grid(row=5, column=0, columnspan=3, sticky="ew", pady=(8, 0))

    def save_schedule() -> None:
        try:
            hours = schedule.parse_hours(hours_var.get())
        except ValueError as exc:
            messagebox.showwarning("Invalid Interval", str(exc))
            return
        folder = folder_var.get().strip()
        # Path("") is the current folder, so an empty or relative entry would export wherever the app was started.
        if enabled_var.get() and not (folder and Path(folder).is_absolute() and Path(folder).is_dir()):
            messagebox.showwarning("Folder Not Found", "Choose an existing project folder (a full path) for automatic exports.")
            return
        current = schedule.load()
        current.enabled, current.every_hours, current.project_folder = enabled_var.get(), hours, folder
        try:
            schedule.save(current)
        except (OSError, TimeoutError) as exc:
            messagebox.showerror("Could Not Save", str(exc))
            return
        activity.log("AUTO_SCHEDULE", source="window", enabled=current.enabled, every_hours=f"{hours:g}", project=folder or "-")
        status_var.set(schedule.describe_next(current))
        state.status_text.set("Automatic exports saved." if current.enabled else "Automatic exports are off.")
        refresh_log()

    def tick(reschedule: bool = True) -> None:
        current = schedule.load()
        now = time.time()
        if current.enabled and current.project_folder and now >= schedule.next_due(current, now) and state.start_automatic is not None:
            if not (Path(current.project_folder).is_absolute() and Path(current.project_folder).is_dir()):
                status_var.set(f"Automatic exports are waiting: the folder is missing ({current.project_folder}).")
            elif not state.jobs.busy:
                try:
                    settings = build_settings_from_state(state)
                except ValueError as exc:
                    activity.log("EXPORT_STOPPED", source="automatic", project=current.project_folder, reason=str(exc))
                    state.status_text.set(f"Automatic export skipped: {exc}")
                    schedule.mark_ran(current, now)
                else:
                    if state.start_automatic(Path(current.project_folder), settings):
                        schedule.mark_ran(current, now)
                status_var.set(schedule.describe_next(current, now))
        if reschedule and not state.closing:
            frame.after(CHECK_EVERY_MS, tick)

    def run_now() -> None:
        current = schedule.load()
        if not (current.project_folder and Path(current.project_folder).is_absolute() and Path(current.project_folder).is_dir()):
            messagebox.showwarning("No Folder", "Save a project folder for automatic exports first.")
            return
        current.last_run = 0
        current.enabled = True
        try:
            schedule.save(current)
        except (OSError, TimeoutError) as exc:
            messagebox.showerror("Could Not Save", str(exc))
            return
        enabled_var.set(True)
        tick(reschedule=False)

    buttons = tk.Frame(frame)
    buttons.grid(row=6, column=0, columnspan=3, sticky="w", pady=(10, 0))
    tk.Button(buttons, text="Save Automatic Exports", command=save_schedule).pack(side="left")
    tk.Button(buttons, text="Run Automatic Export Now", command=run_now).pack(side="left", padx=(8, 0))

    log_frame = tk.LabelFrame(parent, text="Activity Log", padx=12, pady=12)
    log_frame.pack(fill="x", pady=(8, 0))
    tk.Label(log_frame, text="Newest first, in this computer's local time.", fg=MUTED, anchor="w").pack(fill="x", pady=(0, 4))
    log_var = tk.StringVar(value="")
    wrapping_label(log_frame, textvariable=log_var, anchor="w", justify="left", font=("Consolas", 9)).pack(fill="x")

    def refresh_log() -> None:
        lines = activity.read_log(LOG_LINES)
        log_var.set("\n".join(lines) if lines else "Nothing logged yet. Every export, from the window, automatically, or the command line, is logged here.")

    log_buttons = tk.Frame(log_frame)
    log_buttons.pack(fill="x", pady=(8, 0))
    tk.Button(log_buttons, text="Refresh Log", command=refresh_log).pack(side="left")
    tk.Button(log_buttons, text="Open Log Folder", command=lambda: open_folder(activity.log_path().parent)).pack(side="left", padx=(8, 0))
    refresh_log()
    state.activity_refresh = refresh_log
    state.automatic_tick = lambda: tick(reschedule=False)
    frame.after(FIRST_CHECK_MS, tick)


def create_git_section(parent: tk.Frame, state: GuiState) -> None:
    frame = tk.LabelFrame(parent, text="Git State", padx=12, pady=12)
    frame.pack(fill="x")
    frame.columnconfigure(1, weight=1)
    tk.Checkbutton(frame, text="Include Git State", variable=state.include_git_state_var).grid(row=0, column=0, sticky="nw", pady=2)
    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text=(
            "Adds the branch, HEAD commit, clean or dirty working tree, and recent commits, read "
            "directly from .git (no git program is run). Projects without a .git folder just "
            "report that they are not tracked."
        ),
    ).grid(row=0, column=1, sticky="ew", padx=(12, 0), pady=2)
    tk.Label(frame, text="Git History Limit:").grid(row=1, column=0, sticky="w", padx=(24, 0), pady=2)
    limit_row = tk.Frame(frame)
    limit_row.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=2)
    tk.Entry(limit_row, textvariable=state.git_limit_var, width=8).pack(side="left")
    wrapping_label(
        limit_row, fg=MUTED, anchor="w", justify="left",
        text="How many recent commits are listed. Used only when Include Git State is on.",
    ).pack(side="left", fill="x", expand=True, padx=(12, 0))


def core_usage_text(used: int, limit: int) -> str:
    if limit == 1:
        return "Using 1 core"
    if used == limit:
        return f"Using all {limit} cores"
    return f"Using {used} of {limit} cores"


def create_performance_section(parent: tk.Frame, state: GuiState) -> None:
    limit = worker_limit(state.cpu_cores)
    frame = tk.LabelFrame(parent, text="Performance", padx=12, pady=12)
    frame.pack(fill="x")
    frame.columnconfigure(2, weight=1)

    tk.Label(frame, text="CPU Cores:").grid(row=0, column=0, sticky="w", pady=4)
    ttk.Combobox(
        frame, textvariable=state.workers_var, values=worker_choices(state.cpu_cores),
        state="readonly", width=16,
    ).grid(row=0, column=1, sticky="w", pady=4)
    usage = tk.StringVar()
    tk.Label(frame, textvariable=usage, fg=ACCENT, font=("Segoe UI", 9, "bold")).grid(
        row=0, column=2, sticky="w", padx=(12, 0), pady=4,
    )

    cell = 14 if limit <= 16 else 11
    gap = 4
    meter = tk.Canvas(
        frame, width=limit * (cell + gap) - gap + 2, height=cell + 2, highlightthickness=0, borderwidth=0,
    )
    meter.grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 8))

    detected = f"This computer reports {core_label(state.cpu_cores)}."
    if state.cpu_cores > MAX_WORKERS:
        detected += f" Project Context Helper uses up to {MAX_WORKERS}."
    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text=(
            f"{detected} Cores read and hash project files and compress the ZIP in parallel, "
            "so more cores finish large exports faster. Auto always uses every available core "
            "on the computer it runs on. The core count never changes which files are included."
        ),
    ).grid(row=2, column=0, columnspan=3, sticky="ew")

    def redraw(*_args) -> None:
        used = resolve_workers(label_to_workers(state.workers_var.get()), state.cpu_cores)
        meter.delete("all")
        for index in range(limit):
            x = 1 + index * (cell + gap)
            fill = ACCENT if index < used else IDLE
            meter.create_rectangle(x, 1, x + cell, 1 + cell, fill=fill, outline=fill)
        usage.set(core_usage_text(used, limit))

    state.workers_var.trace_add("write", redraw)
    redraw()


def create_profiles_section(parent: tk.Frame, state: GuiState) -> None:
    frame = tk.LabelFrame(parent, text="Custom Profiles", padx=12, pady=12)
    frame.pack(fill="x")
    frame.columnconfigure(3, weight=1)

    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text=(
            "A profile saves everything: every export setting on the Build, Options, and Extras "
            "tabs, the Advanced Filters lists, Open Export Folder After Build, which sections the "
            "View tab shows, whether Expert Mode is on, and (if ticked below) the project folder. Give each person or purpose "
            "its own name; loading one sets the whole window. Separate from the built-in 'standard' "
            "and 'archive' profiles, and from your automatically remembered last-used settings."
        ),
    ).grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 8))

    tk.Label(frame, text="Profile Name:").grid(row=1, column=0, sticky="w", pady=4)
    name_combo = ttk.Combobox(frame, textvariable=state.custom_profile_var, width=30)
    name_combo.grid(row=1, column=1, columnspan=3, sticky="w", pady=4)
    tk.Checkbutton(
        frame, text="Include the project folder when saving", variable=state.profile_folder_var,
    ).grid(row=2, column=1, columnspan=3, sticky="w", pady=(0, 4))

    def refresh_names() -> None:
        name_combo["values"] = storage.list_profiles()

    refresh_names()

    def save_current() -> None:
        name = state.custom_profile_var.get().strip()
        if not name:
            messagebox.showwarning("Name Required", "Type a name for this custom profile first.")
            return
        if storage.is_reserved_name(name):
            messagebox.showwarning(
                "Reserved Name",
                f"'{name}' is a built-in profile name ('{PROFILE_STANDARD}' / '{PROFILE_ARCHIVE}') "
                "and can't be used for a custom profile. Choose a different name.",
            )
            return
        try:
            settings = build_settings_from_state(state)
        except ValueError as exc:
            messagebox.showwarning("Invalid Settings", str(exc))
            return
        if name in storage.list_profiles():
            if not messagebox.askyesno("Overwrite Profile", f"A custom profile named '{name}' already exists. Overwrite it with the current settings?"):
                return
        try:
            storage.save_profile(name, settings, window=current_profile_window(state, state.profile_folder_var.get()))
        except (ValueError, OSError) as exc:
            messagebox.showerror("Could Not Save Profile", str(exc))
            return
        refresh_names()
        state.status_text.set(f"Saved custom profile '{name}'.")
        messagebox.showinfo("Profile Saved", f"Custom profile '{name}' saved with every setting and your window choices.")

    def load_selected() -> None:
        name = state.custom_profile_var.get().strip()
        if not name:
            messagebox.showwarning("No Profile Selected", "Choose a custom profile to load first.")
            return
        loaded = storage.load_profile(name)
        if loaded is None:
            messagebox.showerror("Profile Not Found", f"No custom profile named '{name}' was found.")
            refresh_names()
            return
        apply_custom_profile_to_state(state, loaded)
        window = storage.load_profile_window(name)
        if window is None:
            notes = ["It was saved without window choices (by the command line or an older version), so the View tab and Open Export Folder After Build were left as they are."]
        else:
            notes = apply_profile_window(state, window)
        state.status_text.set(f"Loaded custom profile '{name}' (based on '{loaded.profile}').")
        messagebox.showinfo("Profile Loaded", "\n\n".join([f"Custom profile '{name}' loaded.", *notes]))

    def delete_selected() -> None:
        name = state.custom_profile_var.get().strip()
        if not name:
            messagebox.showwarning("No Profile Selected", "Choose a custom profile to delete first.")
            return
        if not messagebox.askyesno("Delete Profile", f"Delete custom profile '{name}'? This cannot be undone."):
            return
        try:
            deleted = storage.delete_profile(name)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Could Not Delete Profile", str(exc))
            return
        refresh_names()
        if deleted:
            state.custom_profile_var.set("")
            state.status_text.set(f"Deleted custom profile '{name}'.")
            messagebox.showinfo("Profile Deleted", f"Custom profile '{name}' deleted.")
        else:
            messagebox.showerror("Profile Not Found", f"No custom profile named '{name}' was found.")

    button_row = tk.Frame(frame)
    button_row.grid(row=3, column=0, columnspan=4, sticky="w", pady=(10, 0))
    tk.Button(button_row, text="Save Current As", command=save_current).pack(side="left")
    tk.Button(button_row, text="Load Selected", command=load_selected).pack(side="left", padx=(8, 0))
    tk.Button(button_row, text="Delete Selected", command=delete_selected).pack(side="left", padx=(8, 0))
    tk.Button(button_row, text="Refresh List", command=refresh_names).pack(side="left", padx=(8, 0))
