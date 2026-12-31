"""
File: gui/widgets/dialogs.py

Purpose
-------
Modal dialog helpers shared across the tabs.

Public interface:
- class TextPromptDialog(tk.Toplevel) -- A modal dialog collecting one or more
  labelled single-line fields.
- class RecordDialog(tk.Toplevel) -- Modal dialog for creating a vault record:
  label, kind, and a JSON payload body.
- class TextViewDialog(tk.Toplevel) -- A modal, read-only, scrollable text
  viewer.
- class ModalityPathDialog(tk.Toplevel) -- Modal dialog for biometrics
  enroll/verify: arbitrary extra text fields (identity id, label, ...) plus a
  file path with a Browse button for every registered modality, and a
  Camera button for image modalities that takes a still from the camera
  last connected in the Hardware tab, or else this computer's first camera
  (auto_detector.capture_still); for face it keeps only the Live View guide
  box, so enrolled faces are cut the same way Live View cuts them
  (biometrics.engine.modalities), so a new modality added there appears here
  automatically without editing the GUI. Labels replace underscores with
  spaces ("Hand Geometry"). With include_any_match=True it adds the three
  decision rules as radio buttons -- every modality must match, any may
  match, or the combined score -- returned as fields["_any_match"] and
  fields["_fusion"]. Each modality takes one path, so the desktop enrols a
  single capture per modality.
- migration_prompt(issues_recovery_code) -- The OK/Cancel question every tab
  shows before migrating: crypto.encryption.MIGRATION_NOTICE, the
  recovery-code note when the store has a keyring, and what OK and Cancel do.
- migration_summary(migrated_count, noun, not_migrated, recovery_code) -- The
  text both tabs show in a TextViewDialog after an encryption migration.

Design notes:

None of these dialogs touch the application/service layer or the BSR2 KDF --
they only collect input or display text.

Communication / relationships
-----------------------------
Depends on (project modules):
- crypto.encryption (crypto/encryption.py) -- MIGRATION_NOTICE
- gui.core.constants (gui/core/constants.py) -- file-picker filters
- gui.widgets.catalogue_filter -- the Show / Area / Sort / Search bar
- biometrics.engine.modalities, biometrics.engine.catalogue
- gui.core.preferences, hardware.connectors.auto_detector (Camera button)
Standard library: json, os, tempfile, tkinter.
Imported by:
- gui/tabs/tab_biometrics.py
- gui/tabs/tab_hardware.py
- gui/tabs/tab_packages.py
- gui/tabs/tab_vault.py
Covered by tests: no test file imports this module directly.

Settings / parameters
---------------------
No module-level constants.
Tunable defaults are exposed as keyword arguments:
- RecordDialog(label="")
- RecordDialog(kind="note")
- RecordDialog(payload_text="{}")
- ModalityPathDialog(defaults=None)
- ModalityPathDialog(include_any_match=False)

Edge cases
----------
- RecordDialog._on_save(): catches json.JSONDecodeError and handles it in
  place; it does not propagate to the caller.

Known limitations
-----------------
- The slow work a dialog's result feeds into is always run through
  gui.core.busy.run_in_background by the caller, never here. The one
  exception is the Camera button, which waits (up to a few seconds, with
  a busy cursor) for the still while the modal dialog is open.
- No test module imports this file directly; it is exercised only through its
  callers' tests, so check changes manually.

Examples
--------
Call shapes only, not a runnable script: parent, title, fields stand for values
the caller supplies.

::

    from gui.widgets.dialogs import TextPromptDialog
    TextPromptDialog(parent, title, fields)
"""

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from crypto import encryption
from gui.core.constants import KIND_FILETYPES, _MODALITY_FILETYPES
from gui.widgets import catalogue_filter
from biometrics.engine import catalogue
from biometrics.engine import modalities as bio_modalities

PATH_LIST_HEIGHT = 320     # pixels of modality rows shown before the list scrolls

def migration_prompt(issues_recovery_code: bool) -> str:
    """The text of the OK/Cancel migration question."""
    text = encryption.MIGRATION_NOTICE
    if issues_recovery_code:
        text += (
            "\n\nIf the recovery code still uses the previous encryption, a new "
            "one is issued and shown once after migrating; the old code will "
            "stop working."
        )
    return text + (
        "\n\nPress OK to re-encrypt now with the new encryption. Press Cancel "
        "to keep using the previous encryption for now."
    )


def migration_summary(migrated_count: int, noun: str, not_migrated: list, recovery_code) -> str:
    """Describe a finished encryption migration for display."""
    lines = [f"Re-encrypted {migrated_count} {noun} with the new encryption."]
    if not_migrated:
        lines.append("\nLeft in the previous encryption (could not be migrated):")
        lines.extend(f"    {item}" for item in not_migrated)
    if recovery_code is not None:
        lines.append(
            "\nSAVE THIS NEW RECOVERY CODE NOW. It replaces the old one, is shown "
            f"only once, and cannot be recovered later:\n\n    {recovery_code}"
        )
    return "\n".join(lines) + "\n"


class TextPromptDialog(tk.Toplevel):
    """A modal dialog collecting one or more labelled single-line fields.

    ``fields`` is a list of ``(key, label, is_secret)`` tuples. The result is
    stored in ``self.result`` as ``{key: value, ...}``, or ``None`` if the
    user cancelled.
    """

    def __init__(self, parent, title, fields):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.result = None
        self._entries = {}
        body = ttk.Frame(self, padding=16)
        body.pack(fill="both", expand=True)
        for row, (key, label, is_secret) in enumerate(fields):
            ttk.Label(body, text=label).grid(row=row, column=0, sticky="w", pady=4)
            entry = ttk.Entry(body, width=42, show="*" if is_secret else "")
            entry.grid(row=row, column=1, pady=4, padx=(8, 0))
            self._entries[key] = entry
        if fields:
            self._entries[fields[0][0]].focus_set()
        button_row = ttk.Frame(self, padding=(16, 0, 16, 16))
        button_row.pack(fill="x")
        ttk.Button(button_row, text="Cancel", command=self._on_cancel).pack(side="right")
        ttk.Button(button_row, text="OK", command=self._on_ok).pack(side="right", padx=(0, 8))
        self.bind("<Return>", lambda _event: self._on_ok())
        self.bind("<Escape>", lambda _event: self._on_cancel())
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.grab_set()
        self.wait_window(self)

    def _on_ok(self):
        self.result = {key: entry.get() for key, entry in self._entries.items()}
        self.destroy()

    def _on_cancel(self):
        self.result = None
        self.destroy()


class RecordDialog(tk.Toplevel):
    """Modal dialog for creating a vault record: label, kind, and a JSON
    payload body."""

    def __init__(self, parent, title, label="", kind="note", payload_text="{}"):
        super().__init__(parent)
        self.title(title)
        self.resizable(True, True)
        self.transient(parent)
        self.result = None
        body = ttk.Frame(self, padding=16)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="Label").grid(row=0, column=0, sticky="w")
        self._label_entry = ttk.Entry(body, width=48)
        self._label_entry.insert(0, label)
        self._label_entry.grid(row=0, column=1, pady=4, sticky="ew")
        ttk.Label(body, text="Kind").grid(row=1, column=0, sticky="w")
        self._kind_entry = ttk.Entry(body, width=48)
        self._kind_entry.insert(0, kind)
        self._kind_entry.grid(row=1, column=1, pady=4, sticky="ew")
        ttk.Label(body, text="Payload (JSON object)").grid(row=2, column=0, sticky="nw", pady=(8, 0))
        self._payload_text = scrolledtext.ScrolledText(body, width=48, height=10, wrap="word")
        self._payload_text.insert("1.0", payload_text)
        self._payload_text.grid(row=2, column=1, pady=(8, 0), sticky="nsew")
        body.columnconfigure(1, weight=1)
        body.rowconfigure(2, weight=1)
        button_row = ttk.Frame(self, padding=(16, 8, 16, 16))
        button_row.pack(fill="x")
        ttk.Button(button_row, text="Cancel", command=self._on_cancel).pack(side="right")
        ttk.Button(button_row, text="Save", command=self._on_save).pack(side="right", padx=(0, 8))
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.geometry("480x420")
        self.grab_set()
        self.wait_window(self)

    def _on_save(self):
        label = self._label_entry.get().strip()
        kind = self._kind_entry.get().strip()
        raw_payload = self._payload_text.get("1.0", "end").strip()
        if not label:
            messagebox.showerror("BrisartIdentityTools", "Label cannot be empty.", parent=self)
            return
        if not kind:
            messagebox.showerror("BrisartIdentityTools", "Kind cannot be empty.", parent=self)
            return
        try:
            payload = json.loads(raw_payload or "{}")
        except json.JSONDecodeError as exc:
            messagebox.showerror("BrisartIdentityTools", f"Payload is not valid JSON: {exc}", parent=self)
            return
        if not isinstance(payload, dict):
            messagebox.showerror("BrisartIdentityTools", "Payload must be a JSON object.", parent=self)
            return
        self.result = {"label": label, "kind": kind, "payload": payload}
        self.destroy()

    def _on_cancel(self):
        self.result = None
        self.destroy()


class TextViewDialog(tk.Toplevel):
    """A modal, read-only, scrollable text viewer.

    Used to show a decrypted payload, a verification result, a custody-chain
    summary, or a one-time recovery code -- anything that is safe to display
    but should not be silently logged anywhere else.
    """

    def __init__(self, parent, title, text):
        super().__init__(parent)
        self.title(title)
        self.transient(parent)
        body = scrolledtext.ScrolledText(self, width=76, height=24, wrap="word")
        body.insert("1.0", text)
        body.configure(state="disabled")
        body.pack(fill="both", expand=True, padx=12, pady=(12, 4))
        ttk.Button(self, text="Close", command=self.destroy).pack(pady=(0, 12))
        self.geometry("620x460")
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.grab_set()


class ModalityPathDialog(tk.Toplevel):
    """Modal dialog for biometrics enroll/verify: arbitrary extra text
    fields (identity id, label, ...) plus a file path with a Browse button
    for every registered modality (biometrics.engine.modalities), so a
    new modality added there appears here automatically without editing the
    GUI. The rows sit in a scrolling list under the catalogue filter bar
    (Show / Area / Sort / Search) and under body-area or file-kind headings;
    a file chosen in a row the filter hides is still used.
    """

    def __init__(self, parent, title, extra_fields, defaults=None, include_any_match=False):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.result = None
        defaults = defaults or {}
        body = ttk.Frame(self, padding=16)
        body.pack(fill="both", expand=True)
        self._field_entries = {}
        row = 0
        for key, label in extra_fields:
            ttk.Label(body, text=label).grid(row=row, column=0, sticky="w", pady=4)
            entry = ttk.Entry(body, width=42)
            entry.insert(0, defaults.get(key, ""))
            entry.grid(row=row, column=1, columnspan=2, sticky="ew", pady=4)
            self._field_entries[key] = entry
            row += 1
        self._path_entries = {}
        self._path_rows, self._path_headings = {}, {}
        files = ttk.LabelFrame(body, text=f"Files -- {len(catalogue.ENTRIES)} biometrics", padding=6)
        files.grid(row=row, column=0, columnspan=4, sticky="nsew", pady=(8, 4))
        row += 1
        self._path_filter = catalogue_filter.CatalogueFilter(files, on_change=self._show_path_rows)
        self._path_filter.pack(fill="x")
        holder = ttk.Frame(files)
        holder.pack(fill="both", expand=True, pady=(4, 0))
        canvas = tk.Canvas(holder, height=PATH_LIST_HEIGHT, highlightthickness=0)
        scroll = ttk.Scrollbar(holder, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        rows_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=rows_frame, anchor="nw")
        rows_frame.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all"),
                                                                   width=rows_frame.winfo_reqwidth()))
        self._path_rows_frame = rows_frame
        for modality in bio_modalities.supported_modalities():
            filetypes = _MODALITY_FILETYPES.get(modality) or KIND_FILETYPES[catalogue.ENTRIES[modality].kind]
            entry = ttk.Entry(rows_frame, width=32)
            widgets = [ttk.Label(rows_frame, text=catalogue_filter.row_label(modality)), entry,
                       ttk.Button(rows_frame, text="Browse...",
                                  command=lambda e=entry, ft=filetypes: self._browse(e, ft))]
            if any("*.pgm" in pattern for _, pattern in filetypes):
                widgets.append(ttk.Button(rows_frame, text="Camera",
                                          command=lambda e=entry, m=modality: self._from_camera(e, m)))
            self._path_entries[modality] = entry
            self._path_rows[modality] = tuple(widgets)
        rows_frame.columnconfigure(1, weight=1)
        ttk.Label(files, text="Files chosen for rows the filter hides are still used.",
                  wraplength=560, justify="left").pack(fill="x", pady=(4, 0))
        self._show_path_rows()
        self._rule_var = tk.StringVar(value="all")
        if include_any_match:
            for value, text in (
                ("all", "Every selected modality must match"),
                ("any", "Accept if ANY selected modality matches"),
                ("fusion", "Decide on the combined (weighted) score of all selected modalities"),
            ):
                ttk.Radiobutton(body, text=text, value=value, variable=self._rule_var).grid(
                    row=row, column=0, columnspan=3, sticky="w", pady=(2, 0))
                row += 1
        body.columnconfigure(1, weight=1)
        button_row = ttk.Frame(self, padding=(16, 8, 16, 16))
        button_row.pack(fill="x")
        ttk.Button(button_row, text="Cancel", command=self._on_cancel).pack(side="right")
        ttk.Button(button_row, text="OK", command=self._on_ok).pack(side="right", padx=(0, 8))
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.grab_set()
        self.wait_window(self)

    def _show_path_rows(self):
        catalogue_filter.place_rows(self._path_rows_frame, self._path_rows, self._path_filter.ids(),
                                    self._path_filter.selection()["sort"], 1, self._path_headings)

    def _browse(self, entry, filetypes):
        chosen = filedialog.askopenfilename(
            title="Select file", filetypes=filetypes + [("All files", "*.*")]
        )
        if chosen:
            entry.delete(0, "end")
            entry.insert(0, chosen)

    def _from_camera(self, entry, modality):
        """Take a still into a private temporary file, from the camera last
        connected in the Hardware tab or else this computer's first camera."""
        import tempfile
        from gui.core import preferences
        from hardware.connectors import auto_detector
        folder = tempfile.mkdtemp(prefix="brisart-capture-")
        path = os.path.join(folder, f"{modality}.pgm")
        self.configure(cursor="watch")
        self.update_idletasks()
        try:
            summary = auto_detector.capture_still(path, auto_detector.camera_or_none(
                preferences.load()["camera_source"]), face_box=modality == "face")
        except Exception as exc:                          # noqa: BLE001 - shown to the user
            messagebox.showerror("Camera", str(exc), parent=self)
            return
        finally:
            self.configure(cursor="")
        entry.delete(0, "end")
        entry.insert(0, path)
        messagebox.showinfo("Camera", summary, parent=self)

    def _on_ok(self):
        fields = {key: entry.get() for key, entry in self._field_entries.items()}
        fields["_any_match"] = self._rule_var.get() == "any"
        fields["_fusion"] = self._rule_var.get() == "fusion"
        sources = {}
        for modality, entry in self._path_entries.items():
            value = entry.get().strip()
            if value:
                sources[modality] = value
        self.result = {"fields": fields, "sources": sources}
        self.destroy()

    def _on_cancel(self):
        self.result = None
        self.destroy()
