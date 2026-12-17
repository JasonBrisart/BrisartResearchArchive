"""
File: ui/snapshot_tab.py

Purpose
-------
The Create Snapshot tab: the archive name and description, the snapshot options, the size limits,
  and the button that makes a snapshot. The snapshot runs on a background thread, so the window
  stays usable while a large folder is read.

Communication / relationships
-----------------------------
Built by ui/app.py. Calls engine/snapshot_builder.create_snapshot through app.run_background,
  converts the typed megabyte limits with engine/settings.megabytes_to_bytes, saves the window's
  settings through settings_tab.save_settings_from_gui, and refreshes the Calendar tab when a
  snapshot finishes. The daily-mode check in settings_tab.py reuses start_snapshot.

Settings / parameters
---------------------
Max File MB and Max Total MB are decimal megabytes (1 MB = 1,000,000 bytes) and must be numbers above
  zero. The checkboxes map to the include_* options of ArchiveSettings.

Edge cases
----------
settings_from_gui raises ValueError naming the field for text that is not a number, NaN, infinity,
  zero or a negative number; before 3.0.0 a negative limit was accepted and made every file look too
  large. Pressing the button (or the Calendar tab's Create Snapshot Today) while a task is running
  does nothing but say so in the status bar. A failure is shown in a message and the status bar;
  the half-built snapshot is discarded by the engine. Warnings from the engine (a file that changed
  while it was archived) are appended to the completion message.

Known limitations
-----------------
No progress bar or cancel; the status bar shows the stage the engine reports.

Examples
--------
    tab = app.snapshot_tab
    tab.start_snapshot("C:/Lab/Notebooks", tab.settings_from_gui(), announce=True)
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox
from typing import Any

from engine.settings import ArchiveSettings, SnapshotResult, megabytes_to_bytes
from engine.snapshot_builder import create_snapshot
from engine.snapshot_writer import human_bytes

from .path_actions import build_folder_picker


class SnapshotTab:
    """
    The Create Snapshot tab.
    """

    def __init__(self, app, notebook) -> None:
        self.app = app
        self.frame = tk.Frame(notebook)
        notebook.add(self.frame, text="Create Snapshot")
        self.create_button: tk.Button | None = None

        self.build()

    def build(self) -> None:
        """
        Build all widgets for the Create Snapshot tab.
        """
        build_folder_picker(self.frame, self.app)

        meta = tk.LabelFrame(self.frame, text="Snapshot Metadata", padx=10, pady=10)
        meta.pack(fill="x", padx=14, pady=8)

        tk.Label(meta, text="Archive Name").grid(row=0, column=0, sticky="w", pady=4)
        tk.Entry(meta, textvariable=self.app.archive_name, width=80).grid(
            row=0, column=1, sticky="ew", pady=4
        )

        tk.Label(meta, text="Description").grid(row=1, column=0, sticky="w", pady=4)
        tk.Entry(meta, textvariable=self.app.archive_description, width=80).grid(
            row=1, column=1, sticky="ew", pady=4
        )

        meta.columnconfigure(1, weight=1)

        options = tk.LabelFrame(self.frame, text="Snapshot Options", padx=10, pady=10)
        options.pack(fill="x", padx=14, pady=8)

        tk.Checkbutton(
            options, text="Create ZIP Snapshot", variable=self.app.include_zip
        ).pack(anchor="w")

        tk.Checkbutton(
            options, text="Generate SHA256 Hashes", variable=self.app.include_hashes
        ).pack(anchor="w")

        tk.Checkbutton(
            options, text="Generate Folder Tree", variable=self.app.include_tree
        ).pack(anchor="w")

        tk.Checkbutton(
            options,
            text="Generate Change Report Since Previous Snapshot",
            variable=self.app.include_diff,
        ).pack(anchor="w")

        tk.Checkbutton(
            options,
            text="Attach Project Context Helper bundle from SNAPSHOT_ACTIVE",
            variable=self.app.include_project_context,
        ).pack(anchor="w")

        limits = tk.LabelFrame(self.frame, text="Size Limits", padx=10, pady=10)
        limits.pack(fill="x", padx=14, pady=8)

        tk.Label(limits, text="Max File MB").grid(row=0, column=0, sticky="w")
        tk.Entry(limits, textvariable=self.app.max_file_mb, width=14).grid(
            row=0, column=1, sticky="w", padx=8
        )

        tk.Label(limits, text="Max Total MB").grid(row=1, column=0, sticky="w")
        tk.Entry(limits, textvariable=self.app.max_total_mb, width=14).grid(
            row=1, column=1, sticky="w", padx=8
        )

        self.create_button = tk.Button(
            self.frame,
            text="Create Archive Snapshot",
            command=self.create_snapshot_from_gui,
            height=2,
            width=32,
            font=("Segoe UI", 12, "bold"),
        )
        self.create_button.pack(pady=18)

    def settings_from_gui(self) -> ArchiveSettings:
        """
        Build ArchiveSettings from the current GUI values.

        Raises ValueError, naming the field, when a size limit is not a number above zero.
        """
        return ArchiveSettings(
            archive_name=self.app.archive_name.get().strip(),
            archive_description=self.app.archive_description.get().strip(),
            include_zip_snapshot=self.app.include_zip.get(),
            include_hashes=self.app.include_hashes.get(),
            include_folder_tree=self.app.include_tree.get(),
            include_diff_report=self.app.include_diff.get(),
            include_project_context_bundle=self.app.include_project_context.get(),
            max_file_bytes=megabytes_to_bytes(self.app.max_file_mb.get(), "Max File MB"),
            max_total_bytes=megabytes_to_bytes(self.app.max_total_mb.get(), "Max Total MB"),
        )

    def start_snapshot(
        self,
        folder: str,
        settings: ArchiveSettings,
        announce: bool = True,
        on_finish: Callable[[SnapshotResult | None, BaseException | None], None] | None = None,
    ) -> bool:
        """
        Make a snapshot on a background thread.

        announce=True shows a message when it ends (manual use); daily mode passes False and
        reports through the status bar only. on_finish(result, error) is called either way.
        Returns False when other work is already running.
        """

        def work(progress: Callable[[str], None]) -> SnapshotResult:
            return create_snapshot(folder, settings=settings, progress=progress)

        def done(result: Any, error: BaseException | None) -> None:
            if error is not None:
                self.app.status.set(f"Snapshot failed: {error}")
                if announce:
                    messagebox.showerror("Snapshot Failed", str(error))
            else:
                self.app.status.set(
                    f"Snapshot complete: {result.export_dir} "
                    f"({result.included_count} files, "
                    f"{human_bytes(result.total_included_bytes)})"
                )
                if announce:
                    text = (
                        f"Snapshot folder:\n{result.export_dir}\n\n"
                        f"Included files: {result.included_count}\n"
                        f"Skipped files: {result.skipped_count}\n"
                        f"Included size: {human_bytes(result.total_included_bytes)}"
                    )
                    if result.warnings:
                        text += "\n\nWarnings:\n" + "\n".join(f"- {w}" for w in result.warnings)
                    messagebox.showinfo("Snapshot Complete", text)
                self.app.calendar_tab.refresh()
            if on_finish is not None:
                on_finish(result if error is None else None, error)

        buttons = [self.create_button] if self.create_button is not None else []
        return self.app.run_background(
            "Creating archive snapshot...", work, done, buttons=buttons, announce=announce
        )

    def create_snapshot_from_gui(self) -> None:
        """
        Create a snapshot using the currently selected folder and
        options.
        """
        folder = self.app.selected_folder.get().strip()
        if not folder:
            messagebox.showerror("Missing Folder", "Select an archive folder first.")
            return

        if self.app.busy:
            self.app.status.set("Another task is still running; wait for it to finish.")
            return

        try:
            settings = self.settings_from_gui()
        except ValueError as exc:
            messagebox.showerror("Invalid Setting", str(exc))
            return

        self.app.settings_tab.save_settings_from_gui(show_message=False)
        self.start_snapshot(folder, settings, announce=True)
