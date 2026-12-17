"""
File: ui/settings_tab.py

Purpose
-------
The Settings tab: daily snapshot mode (a snapshot made automatically once a day while the window is
  open), the Project Context Helper import switch and inbox shortcut, and saving the window's
  settings. It also owns the check that runs once a minute to decide whether a daily snapshot is due.

Communication / relationships
-----------------------------
Built by ui/app.py. Saves through ui/app_settings.py (settings and the per-folder daily state), decides
  with engine/schedule (daily_due, parse_run_time), and makes the snapshot through
  snapshot_tab.start_snapshot, which runs it in the background. For unattended daily snapshots with
  no window use python run.py daily (automation/daily_snapshot_runner.py).

Settings / parameters
---------------------
Run Hour 0-23 and Run Minute 0-59, plus the enable checkbox. Daily state is remembered per archived
  folder in the state folder, not in the current folder.

Edge cases
----------
Saving with an hour or minute out of range, or a size limit that is not a number above zero, shows
  which setting is wrong and saves nothing; before 3.0.0 an hour of 25 was saved and daily mode simply
  never ran. A daily snapshot that fails is not retried for an hour, and the status bar says it failed;
  a success is recorded so it is not repeated that day. A missed time (the window was closed at 02:00)
  runs when the window is next open after that time. The check does nothing while another task
  is running and tries again a minute later. Daily mode does not need the Settings tab to be open.

Known limitations
-----------------
Only works while the window is open. It does not install a service or hide itself. The check runs
  every 60 seconds, so a snapshot may start up to a minute after the chosen time.

Examples
--------
    Tick "Enable daily archival snapshot", set the hour and minute, and press Save Settings.
"""

from __future__ import annotations

import datetime
import tkinter as tk
from tkinter import messagebox

from engine.app_info import (
    PROJECT_CONTEXT_ACTIVE_DIRNAME,
    PROJECT_CONTEXT_ACTIVE_SUBDIRNAME,
)
from engine.schedule import daily_due, parse_run_time
from engine.settings import AppSettings, megabytes_to_bytes

from .app_settings import (
    daily_state_view,
    load_daily_state,
    record_daily_failure,
    record_daily_success,
    save_app_settings,
    save_daily_state,
)
from .path_actions import build_folder_picker

CHECK_INTERVAL_MS = 60000


class SettingsTab:
    """
    The Settings tab.
    """

    def __init__(self, app, notebook) -> None:
        self.app = app
        self.frame = tk.Frame(notebook)
        notebook.add(self.frame, text="Settings")

        self.build()

    def build(self) -> None:
        """
        Build all widgets for the Settings tab.
        """
        build_folder_picker(self.frame, self.app)

        daily = tk.LabelFrame(
            self.frame, text="Daily Snapshot Mode", padx=10, pady=10
        )
        daily.pack(fill="x", padx=14, pady=12)

        tk.Checkbutton(
            daily,
            text="Enable daily archival snapshot while ArchiveSnapshot is open",
            variable=self.app.daily_enabled,
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=4)

        tk.Label(daily, text="Run Hour 0-23").grid(row=1, column=0, sticky="w", pady=4)
        tk.Entry(daily, textvariable=self.app.daily_hour, width=8).grid(
            row=1, column=1, sticky="w", pady=4
        )

        tk.Label(daily, text="Run Minute 0-59").grid(
            row=1, column=2, sticky="w", padx=(18, 0), pady=4
        )
        tk.Entry(daily, textvariable=self.app.daily_minute, width=8).grid(
            row=1, column=3, sticky="w", pady=4
        )

        tk.Label(
            daily,
            text=(
                "For unattended (no GUI open) daily automation, use:\n"
                "python run.py daily --init-config, then --watch or --once"
            ),
            fg="#555555",
            justify="left",
        ).grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))

        project_context_frame = tk.LabelFrame(
            self.frame,
            text="Project Context Helper Import",
            padx=10,
            pady=10,
        )
        project_context_frame.pack(fill="x", padx=14, pady=12)

        tk.Checkbutton(
            project_context_frame,
            text=(
                "Attach Project Context Helper files from SNAPSHOT_ACTIVE "
                "when creating snapshots"
            ),
            variable=self.app.include_project_context,
        ).pack(anchor="w")

        tk.Label(
            project_context_frame,
            text=(
                "Inbox folder: "
                f"{PROJECT_CONTEXT_ACTIVE_DIRNAME}/{PROJECT_CONTEXT_ACTIVE_SUBDIRNAME}"
            ),
            fg="#555555",
        ).pack(anchor="w", pady=(6, 0))

        tk.Button(
            project_context_frame,
            text="Create or Open Project Context Inbox",
            command=self.app.path_actions.open_project_context_inbox,
        ).pack(anchor="w", pady=(8, 0))

        tk.Button(
            self.frame,
            text="Save Settings",
            command=self.save_settings_from_gui,
            height=2,
            width=26,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", padx=18, pady=10)

    def settings_from_gui(self) -> AppSettings:
        """
        Build AppSettings from the current GUI values.

        Raises ValueError, naming the setting, for an hour or minute out of range or a size limit
        that is not a number above zero.
        """
        hour, minute = parse_run_time(self.app.daily_hour.get(), self.app.daily_minute.get())
        megabytes_to_bytes(self.app.max_file_mb.get(), "Max File MB")
        megabytes_to_bytes(self.app.max_total_mb.get(), "Max Total MB")
        return AppSettings(
            selected_archive_folder=self.app.selected_folder.get().strip(),
            archive_name=self.app.archive_name.get().strip(),
            archive_description=self.app.archive_description.get().strip(),
            daily_mode_enabled=self.app.daily_enabled.get(),
            daily_run_hour=hour,
            daily_run_minute=minute,
            include_zip_snapshot=self.app.include_zip.get(),
            include_hashes=self.app.include_hashes.get(),
            include_folder_tree=self.app.include_tree.get(),
            include_diff_report=self.app.include_diff.get(),
            include_project_context_bundle=self.app.include_project_context.get(),
            max_file_mb=float(self.app.max_file_mb.get()),
            max_total_mb=float(self.app.max_total_mb.get()),
        )

    def save_settings_from_gui(self, show_message: bool = True) -> None:
        """
        Persist the current GUI settings to disk.
        """
        try:
            settings = self.settings_from_gui()
        except ValueError as exc:
            self.app.status.set(f"Settings not saved: {exc}")
            messagebox.showerror("Invalid Setting", str(exc))
            return

        try:
            save_app_settings(settings)
        except OSError as exc:
            messagebox.showerror("Save Failed", str(exc))
            return

        self.app.status.set("Settings saved.")
        if show_message:
            messagebox.showinfo("Settings Saved", "ArchiveSnapshot settings saved.")

    def _daily_finished(self, folder: str, date_key: str, error: BaseException | None) -> None:
        """Record the outcome of a daily snapshot and tell the status bar."""
        try:
            state = load_daily_state()
            if error is None:
                record_daily_success(state, folder, date_key)
                self.app.status.set(f"Daily archive snapshot created for {date_key}.")
            else:
                record_daily_failure(state, folder, datetime.datetime.now().astimezone())
                self.app.status.set(
                    f"Daily archive snapshot failed ({error}); it will be retried in an hour."
                )
            save_daily_state(state)
        except OSError as exc:
            self.app.status.set(f"Daily mode could not save its state: {exc}")

    def daily_check_loop(self) -> None:
        """
        Visible daily mode.

        This only works while the GUI is open. It does not install a
        hidden service. For unattended automation, use:
        python run.py daily --watch
        """
        try:
            self._daily_check()
        except Exception as exc:
            self.app.status.set(f"Daily archive check failed: {exc}")

        self.app.window.after(CHECK_INTERVAL_MS, self.daily_check_loop)

    def _daily_check(self) -> None:
        if not self.app.daily_enabled.get() or self.app.busy:
            return
        folder = self.app.selected_folder.get().strip()
        if not folder:
            return
        try:
            hour, minute = parse_run_time(self.app.daily_hour.get(), self.app.daily_minute.get())
        except ValueError as exc:
            self.app.status.set(f"Daily mode is on but the time is invalid: {exc}")
            return

        now = datetime.datetime.now().astimezone()
        last_run, last_failure = daily_state_view(load_daily_state(), folder)
        if not daily_due(now, hour, minute, last_run, last_failure):
            return

        try:
            settings = self.app.snapshot_tab.settings_from_gui()
        except ValueError as exc:
            self.app.status.set(f"Daily snapshot not started: {exc}")
            return

        date_key = now.strftime("%Y-%m-%d")
        self.app.snapshot_tab.start_snapshot(
            folder,
            settings,
            announce=False,
            on_finish=lambda _result, error: self._daily_finished(folder, date_key, error),
        )
