"""
File: ui/path_actions.py

Purpose
-------
Shared folder and file actions for the tabs: choosing the archive folder, opening a folder or file
  in the system's file browser or default application, creating and opening the Project Context
  Helper inbox, and the "Archive Folder" picker widget every tab starts with.

Communication / relationships
-----------------------------
Used by every tab in ui/ (build_folder_picker, open_path) and by ui/app.py (PathActions). Calls
  engine/project_context_import.ensure_project_context_active_dir. Imports tkinter.

Settings / parameters
---------------------
open_path(path) takes a folder or file. build_folder_picker(parent, app) takes a tab frame and the
  app object (it reads app.selected_folder and calls app.path_actions and app.calendar_tab).

Edge cases
----------
open_path uses os.startfile on Windows, `open` on macOS and `xdg-open` elsewhere, started without a
  shell so a path containing spaces or shell characters is passed as one argument. If no opener exists
  (a minimal Linux install) the path is shown in a message instead; before 3.0.0 only Windows could
  open anything and every other system only displayed the path. A failure to open is reported in a
  message, not raised.

Known limitations
-----------------
The default application chosen by the operating system decides what opening a .json or .md file
  does; ArchiveSnapshot does not control it. The macOS and Linux openers could not be tested on those
  systems when this was written.

Examples
--------
    from ui.path_actions import open_path

    open_path(Path("C:/Lab/Notebooks/ARCHIVE_SNAPSHOT"))
"""

from __future__ import annotations

import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from engine.project_context_import import ensure_project_context_active_dir


def open_command(path: Path, platform: str = sys.platform) -> list[str] | None:
    """
    Return the argument list that opens a path on this platform, or None on Windows where
    os.startfile is used instead.
    """
    if hasattr(os, "startfile"):
        return None
    if platform == "darwin":
        return ["open", str(path)]
    return ["xdg-open", str(path)]


def open_path(path: Path) -> None:
    """
    Open a path in the system file browser / default application.
    """
    try:
        command = open_command(path)
        if command is None:
            os.startfile(str(path))  # type: ignore[attr-defined]
        else:
            subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
    except FileNotFoundError:
        messagebox.showinfo("Path", str(path))
    except Exception as exc:
        messagebox.showerror("Open Failed", str(exc))


class PathActions:
    """
    Shared folder/file actions used by multiple tabs.
    """

    def __init__(self, app) -> None:
        self.app = app

    def browse_folder(self) -> None:
        """
        Prompt the user to select an archive folder, then refresh the
        Calendar tab.
        """
        folder = filedialog.askdirectory(title="Select archive folder")
        if folder:
            self.app.selected_folder.set(folder)
            self.app.calendar_tab.refresh()

    def open_selected_folder(self) -> None:
        """
        Open the currently selected archive folder.
        """
        folder = self.app.selected_folder.get().strip()
        if folder:
            open_path(Path(folder))

    def open_project_context_inbox(self) -> None:
        """
        Create (if needed) and open the Project Context Helper inbox
        folder for the selected archive folder.
        """
        folder = self.app.selected_folder.get().strip()
        if not folder:
            messagebox.showerror(
                "Missing Folder", "Select an archive folder first."
            )
            return

        root = Path(folder).expanduser().resolve()
        try:
            inbox = ensure_project_context_active_dir(root)
        except OSError as exc:
            messagebox.showerror("Inbox Failed", str(exc))
            return
        open_path(inbox)


def build_folder_picker(parent: tk.Frame, app) -> tk.LabelFrame:
    """
    Build the reusable "Archive Folder" picker widget.

    Used by the Calendar, Create Snapshot, Compare, Verify, and Settings
    tabs so the folder path field and its buttons behave identically
    everywhere.
    """
    frame = tk.LabelFrame(parent, text="Archive Folder", padx=10, pady=10)
    frame.pack(fill="x", padx=14, pady=10)

    tk.Entry(frame, textvariable=app.selected_folder).pack(
        side="left", fill="x", expand=True
    )

    tk.Button(
        frame,
        text="Browse",
        command=app.path_actions.browse_folder,
    ).pack(side="left", padx=(8, 0))

    tk.Button(
        frame,
        text="Open",
        command=app.path_actions.open_selected_folder,
    ).pack(side="left", padx=(8, 0))

    tk.Button(
        frame,
        text="Refresh",
        command=lambda: app.calendar_tab.refresh(),
    ).pack(side="left", padx=(8, 0))

    tk.Button(
        frame,
        text="Open Project Context Inbox",
        command=app.path_actions.open_project_context_inbox,
    ).pack(side="left", padx=(8, 0))

    return frame
