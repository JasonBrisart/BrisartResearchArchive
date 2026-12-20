"""
File: gui/window.py

Purpose
-------
The desktop window: use the Projects and README Settings tabs to build a list of project folders (one, or several for a collection README),
  choose an output folder and a collection title if wanted, choose whether every folder also gets
  a draft, write the drafts on a background thread so the window never freezes, and open the
  folder the files went to. README Settings has a checkbox for every standard section and a
  201-position evidence-detail slider; Restore defaults selects all sections and level 100.

Communication / relationships
-----------------------------
Imports version.py (title and attribution), documents/build.py (create_drafts, the same call the
  command line makes), and project/files.py (subfolders). Imported only by cli.py, and only when
  no project folder is given. run_gui() builds the window and blocks until it closes;
  open_folder(folder) opens a folder in the system file manager (Explorer on Windows, open on
  macOS, xdg-open elsewhere).

Settings / parameters
---------------------
The window opens at 820x710 (at least 660x580) and every label wraps to the window's width.
  Project folders: Add Folder adds one folder; Add Every Folder Inside adds each folder directly
  inside the chosen one (hidden and excluded folders left out), which suits a folder of tools;
  Remove drops the selected rows; Clear empties the list. A folder already listed is not added
  twice. With one folder the build writes that project's README; with several it writes one
  collection README. Output folder: empty means the project folder, or for a collection the
  folder the projects share; Browse picks one. Collection title: empty means the shared folder's
  name. The folder-drafts box is the command line's --folders. Build README Draft is disabled
  while a build runs; the worker's result is collected every POLL_MS (100 ms) on the Tk thread,
  which is the only thread that touches a widget.

Edge cases
----------
An empty folder list shows a warning instead of building. The status line names the three main
  files and counts the folder drafts rather than listing them. Errors from the build appear in a
  dialog and the status line; the window stays usable. Open Output Folder opens only an existing
  folder, never a file, and is disabled until a build succeeds.

Known limitations
-----------------
Not covered by automated tests (the tests run the same create_drafts the window calls); check it
  by eye after changing it. Closing the window during a build ends the program; files already
  moved into place stay, and an unfinished one is left as a .readmebuilder-*.tmp file that later
  scans ignore.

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
from tkinter import filedialog, messagebox, ttk
from documents.preferences import ReadmeOptions, TITLES
from documents.guide import BAND, VOICES

from documents.build import create_drafts
from project.files import subfolders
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


def detail_text(level: int) -> str:
    """The line under the slider: which voice the level uses and what it adds."""
    if level <= 0:
        return "0: broadest README; no code guide."
    band, step = min((level - 1) // BAND, len(VOICES) - 1), (level - 1) % BAND
    name, intent = VOICES[band]
    extras = [label for threshold, label in ((10, "file roles"), (20, "line numbers"), (30, "docstrings")) if step >= threshold]
    return f"{level}: {name}. {intent} Up to {level} finding" + ("s" if level != 1 else "") + (f", with {', '.join(extras)}." if extras else ".")


def run_gui() -> None:
    window = tk.Tk()
    window.title(f"{APP_NAME} v{APP_VERSION}")
    window.geometry("820x710")
    window.minsize(660, 580)

    output_var = tk.StringVar(value="")
    title_var = tk.StringVar(value="")
    folders_var = tk.BooleanVar(value=False)
    status_var = tk.StringVar(value="Add one project folder for its README, or several for one collection README.")
    results: queue.Queue = queue.Queue()
    last_output: list[Path] = []

    tk.Label(window, text=APP_NAME, font=("Segoe UI", 16, "bold")).pack(pady=(14, 2))
    tk.Label(window, text=f"v{APP_VERSION} · {AUTHOR} · {AFFILIATION}", fg="gray").pack()
    info = tk.Label(
        window, justify="center",
        text="Writes README_DRAFT.md in the Brisart README Standard, README_ANALYSIS.md (where each part came from), "
             "and README_BUILDER_MANIFEST.json. One folder gives that project's README; several give one README "
             "covering them all. An existing README.md is never changed.",
    )
    info.pack(fill="x", padx=24, pady=8)

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=12, pady=8)
    projects_tab = ttk.Frame(notebook)
    settings_tab = ttk.Frame(notebook)
    notebook.add(projects_tab, text="Projects")
    notebook.add(settings_tab, text="README Settings")
    tk.Label(projects_tab, text="Project folders", anchor="w").pack(fill="x", padx=24)
    listing = tk.Frame(projects_tab)
    listing.pack(fill="both", expand=True, padx=24)
    folder_list = tk.Listbox(listing, selectmode="extended", height=8)
    scroll = tk.Scrollbar(listing, command=folder_list.yview)
    folder_list.config(yscrollcommand=scroll.set)
    folder_list.pack(side="left", fill="both", expand=True)
    scroll.pack(side="left", fill="y")

    def add(paths) -> None:
        present = set(folder_list.get(0, "end"))
        for path in paths:
            if str(path) not in present:
                folder_list.insert("end", str(path))
                present.add(str(path))

    def add_folder() -> None:
        chosen = filedialog.askdirectory(title="Add a project folder")
        if chosen:
            add([Path(chosen)])

    def add_inside() -> None:
        chosen = filedialog.askdirectory(title="Add every folder inside this folder")
        if chosen:
            found = subfolders(Path(chosen))
            if not found:
                messagebox.showinfo("No Folders", f"{chosen} has no folders inside it to add.")
            add(found)

    def remove() -> None:
        for index in reversed(folder_list.curselection()):
            folder_list.delete(index)

    controls = tk.Frame(projects_tab)
    controls.pack(fill="x", padx=24, pady=(6, 4))
    for text, action in (("Add Folder", add_folder), ("Add Every Folder Inside", add_inside), ("Remove", remove),
                         ("Clear", lambda: folder_list.delete(0, "end"))):
        tk.Button(controls, text=text, command=action).pack(side="left", padx=(0, 6))

    options = tk.Frame(projects_tab)
    options.pack(fill="x", padx=24, pady=6)
    tk.Label(options, text="Output folder (optional)").grid(row=0, column=0, sticky="w")
    tk.Entry(options, textvariable=output_var).grid(row=0, column=1, sticky="ew", padx=6)

    def browse_output() -> None:
        chosen = filedialog.askdirectory(title="Write the files here")
        if chosen:
            output_var.set(chosen)

    tk.Button(options, text="Browse", command=browse_output).grid(row=0, column=2)
    tk.Label(options, text="Collection title (optional)").grid(row=1, column=0, sticky="w", pady=(6, 0))
    tk.Entry(options, textvariable=title_var).grid(row=1, column=1, columnspan=2, sticky="ew", padx=6, pady=(6, 0))
    options.columnconfigure(1, weight=1)
    tk.Checkbutton(projects_tab, text="Also write a README draft for every folder", variable=folders_var).pack(anchor="w", padx=24)

    tk.Label(settings_tab, text="Customize the standard README", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(14, 4))
    tk.Label(settings_tab, text="All sections are enabled by default. Uncheck any section you don't need. "
             "The shared standard remains unchanged; only this draft is customized.",
             wraplength=660, justify="left").pack(anchor="w", padx=20)
    choices = {title: tk.BooleanVar(value=True) for title in TITLES}
    section_grid = tk.Frame(settings_tab)
    section_grid.pack(fill="x", padx=20, pady=12)
    for index, title in enumerate(TITLES):
        tk.Checkbutton(section_grid, text=title, variable=choices[title], anchor="w").grid(
            row=index // 2, column=index % 2, sticky="w", padx=10, pady=2)
    detail_var = tk.IntVar(value=100)
    tk.Label(settings_tab, text="Detail: broad / generalized                                      narrow / specific").pack(
        anchor="w", padx=20, pady=(14, 0))
    scale = tk.Scale(settings_tab, from_=0, to=200, resolution=1, orient="horizontal", variable=detail_var,
                     tickinterval=20, length=600, showvalue=True)
    scale.pack(fill="x", padx=20)
    voice_var = tk.StringVar()

    def describe(*_args) -> None:
        voice_var.set(detail_text(detail_var.get()))

    detail_var.trace_add("write", describe)
    describe()
    tk.Label(settings_tab, textvariable=voice_var, wraplength=660, justify="left").pack(anchor="w", padx=20)

    def reset_defaults() -> None:
        for value in choices.values():
            value.set(True)
        detail_var.set(100)

    tk.Button(settings_tab, text="Restore defaults", command=reset_defaults).pack(anchor="w", padx=20, pady=16)

    buttons = tk.Frame(projects_tab)
    buttons.pack(pady=8)
    build_button = tk.Button(buttons, text="Build README Draft", width=24, height=2)
    build_button.pack(side="left")
    open_button = tk.Button(buttons, text="Open Output Folder", state="disabled",
                            command=lambda: open_folder(last_output[0]) if last_output else None)
    open_button.pack(side="left", padx=(8, 0))

    status = tk.Label(projects_tab, textvariable=status_var, justify="left", anchor="w")
    status.pack(fill="x", padx=24, pady=(4, 12))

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
        roots = [Path(text) for text in folder_list.get(0, "end")]
        if not roots:
            messagebox.showwarning("No Folder", "Add at least one project folder first.")
            return
        output = output_var.get().strip()
        title = title_var.get().strip() or None
        folders = folders_var.get()
        build_button.config(state="disabled")
        status_var.set(f"Scanning {len(roots)} project{'s' if len(roots) != 1 else ''}...")

        selected_options = ReadmeOptions(tuple(title for title in TITLES if choices[title].get()), detail_var.get())

        def work() -> None:
            try:
                results.put(("done", create_drafts(roots, Path(output) if output else None, folders, title, selected_options)))
            except Exception as exc:  # reported in the window; the worker must never die silently
                results.put(("error", exc))

        threading.Thread(target=work, daemon=True).start()
        window.after(POLL_MS, collect)

    build_button.config(command=build)
    window.mainloop()
