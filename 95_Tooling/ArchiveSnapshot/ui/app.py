"""
File: ui/app.py

Purpose
-------
The main window of ArchiveSnapshot: it creates the Tk window, the shared state every tab reads
  (the selected folder, the snapshot options, daily mode), builds the six tabs, and runs slow work
  in the background so the window stays responsive.

Communication / relationships
-----------------------------
Started by cli.py (run_gui) when no command is given. Builds the tabs in ui/calendar_tab.py,
  snapshot_tab.py, comparison_tab.py, verification_tab.py, settings_tab.py and about_tab.py, loads
  the saved settings from ui/app_settings.py, and uses ui/background.py to run work on a thread.
  Every tab reaches the others through the app object (app.calendar_tab, app.snapshot_tab, ...).
  Imports tkinter; no other part of the program does except the tabs and path_actions.py.

Settings / parameters
---------------------
Window size 1040x760, minimum 920x680. The Tk variables (selected_folder, archive_name,
  include_zip, ...) start from the saved AppSettings. app.busy is True while background work runs.

Edge cases
----------
run_background refuses to start a second piece of work while one is running and says so in the
  status bar. When the work ends, the buttons it disabled are enabled again even if it failed. The
  calendar tab is built first because every other tab's folder picker refreshes it. The daily-mode
  check loop starts a minute after the window opens.

Known limitations
-----------------
There is no cancel for background work and closing the window does not wait for it. The window is
  not resizable below its minimum size and has not been tested at high-DPI scaling beyond what Tk
  provides.

Examples
--------
    from ui.app import run_gui

    run_gui()
"""

from __future__ import annotations

import datetime
import tkinter as tk
from collections.abc import Callable, Iterable
from tkinter import ttk
from typing import Any

from engine.app_info import (
    APP_NAME,
    APP_TAGLINE,
    APP_VERSION,
    AUTHOR,
    REPOSITORY_NAME,
)
from engine.settings import StoredSnapshot

from .about_tab import AboutTab
from .app_settings import load_app_settings
from .background import run_in_background
from .calendar_tab import CalendarTab
from .comparison_tab import ComparisonTab
from .path_actions import PathActions
from .settings_tab import SettingsTab
from .snapshot_tab import SnapshotTab
from .verification_tab import VerificationTab


class ArchiveSnapshotApp:
    """
    ArchiveSnapshot's main Tkinter application.
    """

    def __init__(self) -> None:
        self.window = tk.Tk()
        self.window.title(f"{APP_NAME} v{APP_VERSION}")
        self.window.geometry("1040x760")
        self.window.minsize(920, 680)

        loaded = load_app_settings()

        self.selected_folder = tk.StringVar(value=loaded.selected_archive_folder)
        self.archive_name = tk.StringVar(value=loaded.archive_name)
        self.archive_description = tk.StringVar(value=loaded.archive_description)

        self.include_zip = tk.BooleanVar(value=loaded.include_zip_snapshot)
        self.include_hashes = tk.BooleanVar(value=loaded.include_hashes)
        self.include_tree = tk.BooleanVar(value=loaded.include_folder_tree)
        self.include_diff = tk.BooleanVar(value=loaded.include_diff_report)
        self.include_project_context = tk.BooleanVar(
            value=loaded.include_project_context_bundle
        )

        self.max_file_mb = tk.StringVar(value=str(loaded.max_file_mb))
        self.max_total_mb = tk.StringVar(value=str(loaded.max_total_mb))

        self.daily_enabled = tk.BooleanVar(value=loaded.daily_mode_enabled)
        self.daily_hour = tk.StringVar(value=str(loaded.daily_run_hour))
        self.daily_minute = tk.StringVar(value=str(loaded.daily_run_minute))

        self.status = tk.StringVar(value="Select an archive folder.")
        self.selected_snapshot: StoredSnapshot | None = None
        self.busy = False

        today = datetime.datetime.now()
        self.current_year = today.year
        self.current_month = today.month

        self.path_actions = PathActions(self)

        self.build_ui()
        self.calendar_tab.refresh()
        self.window.after(60000, self.settings_tab.daily_check_loop)

    def build_ui(self) -> None:
        """
        Build the window header, notebook, tabs, and status bar.
        """
        header = tk.Label(
            self.window,
            text=f"{APP_NAME} v{APP_VERSION}",
            font=("Segoe UI", 20, "bold"),
        )
        header.pack(pady=(14, 2))

        subtitle = tk.Label(
            self.window,
            text=(
                f"{APP_TAGLINE}\n"
                f"Created by {AUTHOR} \u2022 Part of {REPOSITORY_NAME}"
            ),
            justify="center",
            fg="#555555",
        )
        subtitle.pack(pady=(0, 10))

        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True, padx=18, pady=(0, 8))

        # The Calendar tab is built first: build_folder_picker() on every
        # other tab defers its "Refresh" button to self.calendar_tab, so
        # this attribute must exist before the remaining tabs are built.
        self.calendar_tab = CalendarTab(self, notebook)
        self.snapshot_tab = SnapshotTab(self, notebook)
        self.comparison_tab = ComparisonTab(self, notebook)
        self.verification_tab = VerificationTab(self, notebook)
        self.settings_tab = SettingsTab(self, notebook)
        self.about_tab = AboutTab(self, notebook)

        status_bar = tk.Label(
            self.window,
            textvariable=self.status,
            anchor="w",
            relief="sunken",
            padx=8,
        )
        status_bar.pack(side="bottom", fill="x")

    def run_background(
        self,
        label: str,
        work: Callable[[Callable[[str], None]], Any],
        on_done: Callable[[Any, BaseException | None], None],
        buttons: Iterable[Any] = (),
        announce: bool = True,
    ) -> bool:
        """
        Run work(progress) on a thread and call on_done(result, error) on the window's thread.

        Returns False, starting nothing, when other work is already running. While the work runs
        the status bar shows label and then each progress sentence, and the given buttons are
        disabled.
        """
        if self.busy:
            if announce:
                self.status.set("Another task is still running; wait for it to finish.")
            return False
        self.busy = True
        held = list(buttons)
        for button in held:
            button.config(state="disabled")
        self.status.set(label)

        def finished(result: Any, error: BaseException | None) -> None:
            self.busy = False
            for button in held:
                button.config(state="normal")
            on_done(result, error)

        run_in_background(
            self.window,
            work,
            on_progress=lambda text: self.status.set(f"{label} {text}"),
            on_done=finished,
        )
        return True

    def run(self) -> None:
        """
        Start the Tkinter main loop.
        """
        self.window.mainloop()


def run_gui() -> None:
    """
    Launch the ArchiveSnapshot GUI.
    """
    app = ArchiveSnapshotApp()
    app.run()
