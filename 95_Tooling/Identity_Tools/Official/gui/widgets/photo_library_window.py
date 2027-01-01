"""
File: gui/widgets/photo_library_window.py

Purpose
-------
The Photos window: double-click a profile (an enrolled identity on the
Biometrics tab, or an automatic profile in the Automatic Profiles window) and
this opens with the profile's name in its title. It lists the parts the
profile has pictures of as folders -- ear, face, iris ... -- each with its
count; opening a folder lists its pictures numbered in the order they were
taken (ear-1, ear-2, ear-3 ...); selecting a picture shows it. Export writes
the pictures, opened, to <folder you pick>/<profile name>/<part>/<part>-<n>.

The pictures are encrypted in the profile; showing or exporting one needs the
Biometrics keyring unlocked, and the window says so instead of failing.

Public interface:
- class PhotoLibraryWindow(tk.Toplevel)(master, biometrics_tab, store,
  identity_id) -- Raises IdentityStoreError if the profile cannot be loaded;
  callers show that as a message.
- open_photos(parent, biometrics_tab, store, identity_id) -- Opens the window,
  or shows why it cannot be opened.

Design notes:

This module only displays. Which pictures a profile has, their labels and
order, the tree rows, the preview picture and the export are all
biometrics/engine/photo_library.py, which has tests; nothing here decides
anything about pictures.

A picture is decoded by this tool's own image code and handed to Tk as a
small grey PGM, so the preview does not depend on which formats the installed
Tk can read; colour pictures are therefore shown in grey.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.photo_library (tree_rows, parse_row_id, part_of,
  open_picture, preview_pgm, export, export_notice)
- biometrics.identity.identity_store (IdentityStoreError)
- gui.core.busy (run_in_background), gui.core.constants (APP_TITLE)
Uses from the Biometrics tab: unlocked_key().
Standard library: tkinter.
Imported by: gui/tabs/tab_biometrics.py, gui/widgets/auto_profiles_window.py.
Covered by tests: none -- it needs a display (the logic it shows is covered by
biometrics/tests/test_photo_library.py).

Settings / parameters
---------------------
- PREVIEW_SIDE = 360 -- Longest side of the picture shown, in pixels.

Edge cases
----------
- Keyring locked: the list still shows (names, counts, times and sizes are not
  encrypted) but a picture cannot be shown or exported until it is unlocked.
- A picture that will not open or decode is reported in the preview area; the
  window stays usable.
- Export needs a folder the user picks and refuses one that already holds the
  profile's folder with something in it; the reason is shown.
- Refresh reloads the profile, so pictures added by Live View or a sync while
  the window is open appear.

Known limitations
-----------------
- Not exercised against a real display in development (no Tk there), so the
  layout, the double-click behaviour and the preview are unverified; the
  engine calls it makes are tested.
- The preview is grey and shrunk by whole steps; Export gives the picture as
  it was kept.
- It shows a profile's pictures; it does not add, move or delete them. Merging
  profiles moves their pictures (Live View does this on its own); deleting a
  profile deletes its pictures.

Examples
--------
Call shapes only, not a runnable script:

::

    from gui.widgets.photo_library_window import open_photos
    open_photos(self, biometrics_tab, store, "ana-1")
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from biometrics.engine import photo_library
from biometrics.identity.identity_store import IdentityStoreError
from gui.core.busy import run_in_background
from gui.core.constants import APP_TITLE

PREVIEW_SIDE = 360
LOCKED = "Unlock the biometrics keyring on the Biometrics tab to show or export pictures."


def open_photos(parent, biometrics_tab, store, identity_id):
    """Open the Photos window for a profile, or say why it cannot be opened."""
    try:
        return PhotoLibraryWindow(parent, biometrics_tab, store, identity_id)
    except IdentityStoreError as exc:
        messagebox.showerror(APP_TITLE, str(exc), parent=parent)
        return None


class PhotoLibraryWindow(tk.Toplevel):
    def __init__(self, master, biometrics_tab, store, identity_id):
        super().__init__(master)
        self.tab, self.store, self.identity_id = biometrics_tab, store, identity_id
        self.record = store.load(identity_id)
        self._shown = None                      # keeps the preview image alive
        self.geometry("780x480")
        self._build()
        self.refresh()

    # ------------------------------------------------------------ layout
    def _who(self) -> str:
        return self.record.get("label") or self.identity_id

    def _build(self):
        body = ttk.Frame(self, padding=8)
        body.pack(fill="both", expand=True)
        self.heading = ttk.Label(body, text="", font=("TkDefaultFont", 11, "bold"))
        self.heading.pack(anchor="w")
        ttk.Label(body, text="Double-click a folder to open it; select a picture to see it.",
                  foreground="#555").pack(anchor="w", pady=(0, 6))

        middle = ttk.Frame(body)
        middle.pack(fill="both", expand=True)
        left = ttk.Frame(middle)
        left.pack(side="left", fill="both", expand=True)
        self.tree = ttk.Treeview(left, columns=("taken", "size"), show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Picture")
        self.tree.heading("taken", text="Taken")
        self.tree.heading("size", text="Size")
        self.tree.column("#0", width=170)
        self.tree.column("taken", width=150)
        self.tree.column("size", width=70, anchor="e")
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")
        self.tree.bind("<<TreeviewSelect>>", lambda _e: self._show_selected())

        self.preview = ttk.Label(middle, text="", anchor="center", width=46, wraplength=320, justify="center")
        self.preview.pack(side="left", fill="both", padx=(8, 0))

        row = ttk.Frame(body)
        row.pack(fill="x", pady=(8, 0))
        ttk.Button(row, text="Export All...", command=lambda: self._export(None)).pack(side="left")
        ttk.Button(row, text="Export This Folder...", command=self._export_selected_part).pack(side="left", padx=4)
        ttk.Button(row, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(row, text="Close", command=self.destroy).pack(side="right")

    # ------------------------------------------------------------ data
    def refresh(self):
        try:
            self.record = self.store.load(self.identity_id)
        except IdentityStoreError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        self.title(f"Photos - {self._who()}")
        self.tree.delete(*self.tree.get_children())
        rows = photo_library.tree_rows(self.record)
        for row in rows:
            self.tree.insert(row["parent"], "end", iid=row["iid"], text=row["text"], values=row["values"])
        count = photo_library.count_pictures(self.record)
        parts = sum(1 for row in rows if not row["parent"])
        self.heading.configure(text=f"{self._who()} - {count} picture(s) in {parts} folder(s)")
        self._set_preview("This profile has no pictures yet." if not rows else "")

    def _key(self):
        key = self.tab.unlocked_key()
        if key is None:
            self._set_preview(LOCKED)
        return key

    def _set_preview(self, text, image=None):
        self._shown = image
        self.preview.configure(text=text, image=image or "")

    # ------------------------------------------------------------ actions
    def _show_selected(self):
        chosen = self.tree.selection()
        kind, name = photo_library.parse_row_id(chosen[0]) if chosen else (None, None)
        if kind != "picture":
            return
        key = self._key()
        if key is None:
            return
        try:
            data = photo_library.open_picture(self.record, name, key)
            image = tk.PhotoImage(data=photo_library.preview_pgm(data, PREVIEW_SIDE))
        except (photo_library.PhotoLibraryError, tk.TclError) as exc:
            self._set_preview(f"This picture cannot be shown here ({exc}). Export gives it as it was kept.")
            return
        self._set_preview("", image)

    def _export_selected_part(self):
        chosen = self.tree.selection()
        part = photo_library.part_of(self.record, chosen[0]) if chosen else None
        if part is None:
            messagebox.showinfo(APP_TITLE, "Select a folder (or a picture in it) first.", parent=self)
            return
        self._export([part])

    def _export(self, parts):
        key = self._key()
        if key is None:
            messagebox.showinfo(APP_TITLE, LOCKED, parent=self)
            return
        folder = filedialog.askdirectory(parent=self, title=f"Folder to export {self._who()}'s pictures into")
        if not folder:
            return
        record = self.record

        def work():
            return photo_library.export(record, key, folder, parts=parts)

        def on_success(written):
            messagebox.showinfo(APP_TITLE, photo_library.export_notice(written), parent=self)

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
        run_in_background(self, work, on_success, on_error, "Exporting pictures...")
