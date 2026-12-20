"""
File: gui/window.py

Purpose
-------
The desktop window: choose a project folder, choose whether every folder also gets a draft, write
  the drafts on a background thread so the window never freezes, and open the folder the files
  went to.

Communication / relationships
-----------------------------
Imports version.py (title and attribution) and documents/build.py (create_readme_draft).
  Imported only by cli.py, and only when no project folder is given. run_gui() builds the window
  and blocks until it closes; open_folder(folder) opens a folder in the system file manager
  (Explorer on Windows, open on macOS, xdg-open elsewhere).

Settings / parameters
---------------------
The window opens at 700x480 (at least 560x440) and every label wraps to the window's width. The
  folder box starts empty and the folder-drafts box unticked; ticking it is the same as the
  command line's --folders. Build README Draft is disabled while a build runs; the worker's result
  is collected every POLL_MS (100 ms) on the Tk thread, which is the only thread that touches a
  widget. Open Output Folder opens the folder of the last build.

Edge cases
----------
An empty folder box shows a warning instead of building. The status line names the three main
  files and counts the folder drafts rather than listing them. Errors from the
  build appear in a dialog and the status line; the window stays usable. Open Output Folder opens
  only an existing folder, never a file, and is disabled until a build succeeds.

Known limitations
-----------------
Not covered by automated tests (the tests run the same create_readme_draft the window calls);
  check it by eye after changing it. Closing the window during a build ends the program; files
  already moved into place stay, and an unfinished one is left as a .readmebuilder-*.tmp file
  that later scans ignore.

Examples
--------
From the folder containing run.py:

    python run.py
"""

from __future__ import annotations

from pathlib import Path
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from documents.build import create_readme_draft
from version import AFFILIATION, APP_NAME, APP_VERSION, AUTHOR

POLL_MS = 100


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


def run_gui() -> None:
    window = tk.Tk()
    window.title(f"{APP_NAME} v{APP_VERSION}")
    window.geometry("700x480")
    window.minsize(560, 440)
    folder_var = tk.StringVar(value="")
    folders_var = tk.BooleanVar(value=False)
    status_var = tk.StringVar(value="Choose a project folder, then click Build README Draft.")
    results: queue.Queue = queue.Queue()
    last_output: list[Path] = []

    tk.Label(window, text=APP_NAME, font=("Segoe UI", 16, "bold")).pack(pady=(14, 2))
    tk.Label(window, text=f"v{APP_VERSION} · {AUTHOR} · {AFFILIATION}", fg="gray").pack()
    info = tk.Label(
        window, justify="center",
        text="Writes README_DRAFT.md in the standard layout (fill in the To do sections, then save it as README.md), "
             "README_ANALYSIS.md (where each part came from, and problems in the READMEs you already have), "
             "and README_BUILDER_MANIFEST.json into the project folder. An existing README.md is never changed.",
    )
    info.pack(fill="x", padx=24, pady=10)

    row = tk.Frame(window)
    row.pack(fill="x", padx=24, pady=8)
    tk.Entry(row, textvariable=folder_var).pack(side="left", fill="x", expand=True)

    def browse() -> None:
        chosen = filedialog.askdirectory(title="Select project folder")
        if chosen:
            folder_var.set(chosen)

    tk.Button(row, text="Browse", command=browse).pack(side="left", padx=(8, 0))
    tk.Checkbutton(window, text="Also write a README draft for every folder", variable=folders_var).pack(anchor="w", padx=24)
    buttons = tk.Frame(window)
    buttons.pack(pady=10)
    build_button = tk.Button(buttons, text="Build README Draft", width=24, height=2)
    build_button.pack(side="left")
    open_button = tk.Button(buttons, text="Open Output Folder", state="disabled",
                            command=lambda: open_folder(last_output[0]) if last_output else None)
    open_button.pack(side="left", padx=(8, 0))
    status = tk.Label(window, textvariable=status_var, justify="left", anchor="w")
    status.pack(fill="x", padx=24, pady=10)

    def wrap(_event=None) -> None:
        width = max(200, window.winfo_width() - 60)
        info.config(wraplength=width)
        status.config(wraplength=width)

    window.bind("<Configure>", wrap)

    def collect() -> None:
        try:
            kind, payload = results.get_nowait()
        except queue.Empty:
            window.after(POLL_MS, collect)
            return
        build_button.config(state="normal")
        if kind == "done":
            last_output[:] = [payload[0].parent]
            open_button.config(state="normal")
            lines = [str(path) for path in payload[:3]]
            if len(payload) > 3:
                lines.append(f"and {len(payload) - 3} folder drafts")
            status_var.set("Created:\n" + "\n".join(lines))
        else:
            status_var.set(f"Error: {payload}")
            messagebox.showerror("Could Not Build", str(payload))

    def build() -> None:
        text = folder_var.get().strip()
        if not text:
            messagebox.showwarning("No Folder", "Choose a project folder first.")
            return
        build_button.config(state="disabled")
        status_var.set("Scanning the project...")
        folders = folders_var.get()

        def work() -> None:
            try:
                results.put(("done", create_readme_draft(Path(text), folders=folders)))
            except Exception as exc:  # reported in the window; the worker must never die silently
                results.put(("error", exc))

        threading.Thread(target=work, daemon=True).start()
        window.after(POLL_MS, collect)

    build_button.config(command=build)
    window.mainloop()
