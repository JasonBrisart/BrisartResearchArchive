"""
File: ui/verification_tab.py

Purpose
-------
The Verify tab. Two checks on the newest snapshot, each shown as a report in a text box: Verify
  Latest Snapshot compares it with the folder as it is now (what changed, went missing, or is
  new), and Check Snapshot Integrity checks the snapshot against itself (its hash list, its ZIP, its
  attached bundle) so damage to the preserved copy is found even when the source is gone.

Communication / relationships
-----------------------------
Built by ui/app.py. Uses engine/snapshot_index.discover_snapshots, engine/integrity_check
  (verify_snapshot_against_source, build_verify_report) and engine/snapshot_check (check_snapshot,
  build_check_report). Both checks read every file in full, so they run through
  app.run_background and the window stays responsive.

Settings / parameters
---------------------
None; both act on the newest snapshot. To choose another one, or to check them all, use
  python run.py verify / check with --snapshot or --all.

Edge cases
----------
No snapshots shows a message. A task already running shows a status-bar note and starts nothing. A
  check that cannot even read the manifest still produces a report listing that as the problem.
  Errors from the engine are shown in a message and the status bar.

Known limitations
-----------------
Only the newest snapshot can be chosen in the window. The integrity check cannot prove a snapshot is
  authentic (see engine/snapshot_check.py).

Examples
--------
    Open the tab, pick the archive folder, press Verify Latest Snapshot or Check Snapshot Integrity.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import messagebox
from typing import Any

from engine.integrity_check import build_verify_report, verify_snapshot_against_source
from engine.snapshot_check import build_check_report, check_snapshot
from engine.snapshot_index import discover_snapshots

from .path_actions import build_folder_picker


class VerificationTab:
    """
    The Verify tab.
    """

    def __init__(self, app, notebook) -> None:
        self.app = app
        self.frame = tk.Frame(notebook)
        notebook.add(self.frame, text="Verify")

        self.verify_text: tk.Text | None = None
        self.verify_button: tk.Button | None = None
        self.check_button: tk.Button | None = None

        self.build()

    def build(self) -> None:
        """
        Build all widgets for the Verify tab.
        """
        build_folder_picker(self.frame, self.app)

        tk.Label(
            self.frame,
            text=(
                "Verify compares the latest snapshot with the folder as it is now. "
                "Check Integrity tests the snapshot itself, with no need for the original folder."
            ),
            justify="left",
        ).pack(anchor="w", padx=18, pady=12)

        buttons = tk.Frame(self.frame)
        buttons.pack(anchor="w", padx=18, pady=8)

        self.verify_button = tk.Button(
            buttons,
            text="Verify Latest Snapshot",
            command=self.verify_latest_snapshot,
            height=2,
            width=32,
            font=("Segoe UI", 11, "bold"),
        )
        self.verify_button.pack(side="left")

        self.check_button = tk.Button(
            buttons,
            text="Check Snapshot Integrity",
            command=self.check_latest_snapshot,
            height=2,
            width=32,
            font=("Segoe UI", 11, "bold"),
        )
        self.check_button.pack(side="left", padx=(12, 0))

        self.verify_text = tk.Text(self.frame, wrap="word")
        self.verify_text.pack(fill="both", expand=True, padx=18, pady=12)

    def _latest(self):
        """Return (root, newest snapshot) or None after telling the user why not."""
        folder = self.app.selected_folder.get().strip()
        if not folder:
            messagebox.showerror("Missing Folder", "Select an archive folder first.")
            return None

        root = Path(folder).expanduser().resolve()
        snapshots = discover_snapshots(root)

        if not snapshots:
            messagebox.showinfo("No Snapshots", "No snapshots found.")
            return None
        return root, snapshots[-1]

    def _run(
        self,
        label: str,
        work: Callable[[Callable[[str], None]], str],
        failure_title: str,
    ) -> None:
        def done(result: Any, error: BaseException | None) -> None:
            if error is not None:
                self.app.status.set(f"{failure_title}: {error}")
                messagebox.showerror(failure_title, str(error))
                return
            self.verify_text.delete("1.0", tk.END)
            self.verify_text.insert("1.0", result)
            self.app.status.set(f"{label.rstrip('.')} finished.")

        buttons = [b for b in (self.verify_button, self.check_button) if b is not None]
        self.app.run_background(label, work, done, buttons=buttons)

    def verify_latest_snapshot(self) -> None:
        """
        Verify the newest discovered snapshot against its source folder.
        """
        found = self._latest()
        if found is None:
            return
        root, latest = found

        def work(_progress: Callable[[str], None]) -> str:
            return build_verify_report(verify_snapshot_against_source(latest.snapshot_dir, root))

        self._run("Verifying the latest snapshot...", work, "Verify Failed")

    def check_latest_snapshot(self) -> None:
        """
        Check the newest discovered snapshot against itself.
        """
        found = self._latest()
        if found is None:
            return
        _root, latest = found

        def work(_progress: Callable[[str], None]) -> str:
            return build_check_report(check_snapshot(latest.snapshot_dir))

        self._run("Checking snapshot integrity...", work, "Check Failed")
