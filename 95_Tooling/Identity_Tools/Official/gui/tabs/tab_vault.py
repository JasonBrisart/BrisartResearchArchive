"""
File: gui/tabs/tab_vault.py

Purpose
-------
The Vault tab: init/unlock/lock a vault, manage JSON records, and
encrypt/decrypt arbitrary files, folders, or drives (any size, large content
stored as fixed-size sealed chunks).

Public interface:
- VaultTab.is_unlocked() -> bool -- whether a vault is open; the desktop
  saves automatic profiles only while it is True.
- class VaultTab(ttk.Frame) -- Init/unlock/lock a vault, create/view/delete
  JSON records, and encrypt/decrypt arbitrary files, folders, or drives
  -- any combination, any size, large content stored as fixed-size sealed
  chunks. VaultTab(master, identity_source=None): with the Biometrics tab's
  identity_source, "Unlock with Face" opens the vault when the camera sees
  the person face unlock was set up for, and "Face Unlock Setup..." sets it
  up (vault unlocked by passphrase, person picked, then confirmed at the
  camera) or turns it off (biometrics/engine/biometric_unlock.py,
  gui/widgets/face_unlock.py).

Design notes:

Encryption migration. Unlocking a vault that still holds anything in the
previous encryption first shows gui.widgets.dialogs.migration_prompt(). OK
runs VaultService.migrate_encryption() in place of the unlock and then shows
what was re-encrypted, what was left, and any new recovery code; Cancel
unlocks with the previous encryption and the question comes back next time.

Communication / relationships
-----------------------------
Depends on (project modules):
- gui.core.constants (gui/core/constants.py)
- gui.core.busy (gui/core/busy.py)
- gui.widgets.dialogs (gui/widgets/dialogs.py)
- gui.widgets.path_panel (gui/widgets/path_panel.py)
- vault.config.settings (vault/config/settings.py)
- vault.store.vault_file (vault/store/vault_file.py)
- vault.store.vault_service (vault/store/vault_service.py)
- vault.store.bulk_file_service (vault/store/bulk_file_service.py)
Standard library: json, pathlib, tkinter.
Imported by:
- app.py
Covered by tests: gui/tests/test_tab_vault.py.

Settings / parameters
---------------------
No module-level constants, environment variables, or defaulted arguments:
behaviour is controlled entirely by the values callers pass in.

Edge cases
----------
- VaultTab._decrypt_selected_bundle(): catches VaultServiceError and handles it
  in place; it does not propagate to the caller.
- VaultTab._refresh_file_list(), VaultTab._refresh_list(): catches
  (VaultServiceError, VaultFileError) and handles it in place; it does not
  propagate to the caller.

Known limitations
-----------------
- Automated tests cover only the selection and list-refresh helpers
  (gui/tests/test_tab_vault.py). The dialog workflows (init, unlock, new
  record, view, encrypt, decrypt) are not exercised by tests and are checked by
  hand.
- Init and unlock run key derivations (BSR2-MHF-1 for new vaults, the slower
  legacy KDF for vaults not yet migrated; init runs two), and bulk
  encryption is slow
  (docs/KNOWN_ISSUES.md KI-003). They run in a background thread behind a modal
  "Working..." dialog, so the window stays responsive but the action takes that
  long.
- Deleting a record runs on the UI thread, not through run_in_background(), and
  has no error handling. Every other vault action runs in the background and
  reports failures in an error dialog.
- Requires a Tk display; there is no headless mode.

Examples
--------
Call shapes only, not a runnable script: master stands for a value the caller
supplies.

::

    from gui.tabs.tab_vault import VaultTab
    VaultTab(master)
"""

import json
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from gui.core.constants import APP_TITLE
from gui.core.busy import run_in_background
from gui.widgets.dialogs import (
    RecordDialog, TextPromptDialog, TextViewDialog, migration_prompt, migration_summary,
)
from gui.widgets.path_panel import PathSelectionPanel
from vault.config import settings as vault_settings
from vault.store.vault_file import VaultFileError, vault_exists
from vault.store.vault_service import VaultService, VaultServiceError, needs_encryption_migration
from vault.store.bulk_file_service import BulkFileService


class VaultTab(ttk.Frame):
    """Init/unlock/lock a vault, create/view/delete JSON records, and
    encrypt/decrypt arbitrary files, folders, or drives -- any combination,
    any size, large content stored as fixed-size sealed chunks."""

    def __init__(self, master, identity_source=None):
        super().__init__(master, padding=12)
        self.identity_source = identity_source
        self.service = None
        from gui.core import preferences
        remembered = preferences.load()["vault_path"]
        self.vault_path = Path(remembered) if remembered else vault_settings.VAULT_FILE
        self._build_widgets()
        self._refresh_path_label()
        self._refresh_list()

    def _build_widgets(self):
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Choose Vault File...", command=self._choose_path).pack(side="left")
        self._path_label = ttk.Label(top, text="")
        self._path_label.pack(side="left", padx=8)

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 8))
        ttk.Button(actions, text="Init Vault", command=self._init_vault).pack(side="left")
        ttk.Button(actions, text="Unlock", command=self._unlock).pack(side="left", padx=4)
        ttk.Button(actions, text="Unlock with Face", command=self._unlock_with_face).pack(side="left", padx=4)
        ttk.Button(actions, text="Lock", command=self._lock).pack(side="left", padx=4)
        ttk.Button(actions, text="Face Unlock Setup...", command=self._face_unlock_setup).pack(side="left", padx=4)
        ttk.Button(actions, text="Refresh", command=self._refresh_list).pack(side="left", padx=4)
        self._status_label = ttk.Label(actions, text="locked")
        self._status_label.pack(side="right")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        self._build_records_subtab(notebook)
        self._build_files_subtab(notebook)

    # -- records sub-tab (unchanged JSON-record behavior) -- #
    def _build_records_subtab(self, notebook):
        tab = ttk.Frame(notebook, padding=8)
        notebook.add(tab, text="Records")

        columns = ("record_id", "label", "kind", "updated_at")
        self.tree = ttk.Treeview(tab, columns=columns, show="headings", selectmode="browse")
        for col, width in zip(columns, (140, 220, 100, 180)):
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=width)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _e: self._view_selected())

        record_actions = ttk.Frame(tab)
        record_actions.pack(fill="x", pady=(8, 0))
        ttk.Button(record_actions, text="New Record...", command=self._new_record).pack(side="left")
        ttk.Button(record_actions, text="View / Decrypt", command=self._view_selected).pack(side="left", padx=4)
        ttk.Button(record_actions, text="Delete", command=self._delete_selected).pack(side="left", padx=4)

    # -- files sub-tab (any file/folder/drive, multi-select) -- #
    def _build_files_subtab(self, notebook):
        tab = ttk.Frame(notebook, padding=8)
        notebook.add(tab, text="Files / Folders / Drives")

        ttk.Label(
            tab,
            text="Encrypt ANY combination of files, folders, or whole drives together as "
                 "one bundle -- any extension, no extension, any size. Larger content is "
                 "automatically split across multiple sealed chunks and reassembled on decrypt.",
            foreground="#555", wraplength=620, justify="left",
        ).pack(anchor="w", pady=(0, 6))

        self.file_selection_panel = PathSelectionPanel(tab)
        self.file_selection_panel.pack(fill="both", expand=True, pady=(0, 8))

        encrypt_row = ttk.Frame(tab)
        encrypt_row.pack(fill="x", pady=(0, 8))
        ttk.Label(encrypt_row, text="Bundle label:").pack(side="left")
        self._bundle_label_var = ttk.Entry(encrypt_row, width=30)
        self._bundle_label_var.pack(side="left", padx=(6, 8))
        ttk.Button(encrypt_row, text="Encrypt Selected", command=self._encrypt_selected_paths).pack(side="left")

        ttk.Separator(tab, orient="horizontal").pack(fill="x", pady=8)
        ttk.Label(tab, text="Encrypted bundles/files in this vault:").pack(anchor="w")

        columns = ("record_id", "label", "size")
        self.file_tree = ttk.Treeview(tab, columns=columns, show="headings", height=6, selectmode="browse")
        for col, width in zip(columns, (140, 260, 100)):
            self.file_tree.heading(col, text=col.replace("_", " ").title())
            self.file_tree.column(col, width=width)
        self.file_tree.pack(fill="both", expand=True, pady=(4, 8))

        restore_row = ttk.Frame(tab)
        restore_row.pack(fill="x")
        ttk.Button(restore_row, text="Refresh List", command=self._refresh_file_list).pack(side="left")
        ttk.Button(restore_row, text="Decrypt / Restore Selected...",
                   command=self._decrypt_selected_bundle).pack(side="left", padx=4)

    def _refresh_path_label(self):
        exists = vault_exists(self.vault_path)
        self._path_label.configure(
            text=f"{self.vault_path}  ({'exists' if exists else 'not created yet'})"
        )

    def _choose_path(self):
        chosen = filedialog.asksaveasfilename(
            title="Vault file", defaultextension=".json", initialfile="vault.json",
            filetypes=[("Vault files", "*.json"), ("All files", "*.*")],
        )
        if chosen:
            from gui.core import preferences
            self.vault_path = Path(chosen)
            preferences.update(vault_path=str(self.vault_path))   # reopened with the same vault next time
            self.service = None
            self._status_label.configure(text="locked")
            self._refresh_path_label()
            self._refresh_list()
            self._refresh_file_list()

    def _clear_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def _init_vault(self):
        if vault_exists(self.vault_path):
            messagebox.showerror(APP_TITLE, "A vault already exists at this path.", parent=self)
            return
        prompt = TextPromptDialog(
            self, "Create Vault",
            [("passphrase", "New passphrase", True), ("confirm", "Confirm passphrase", True)],
        )
        if prompt.result is None:
            return
        passphrase, confirm = prompt.result["passphrase"], prompt.result["confirm"]
        if not passphrase:
            messagebox.showerror(APP_TITLE, "Passphrase cannot be empty.", parent=self)
            return
        if passphrase != confirm:
            messagebox.showerror(APP_TITLE, "Passphrases did not match.", parent=self)
            return

        vault_settings.ensure_data_dirs()
        path = self.vault_path

        def work():
            return VaultService.create(path, passphrase, audit_dir=vault_settings.AUDIT_DIR)

        def on_success(result):
            service, recovery_code = result
            self.service = service
            self._status_label.configure(text="unlocked")
            self._refresh_path_label()
            self._refresh_list()
            self._refresh_file_list()
            TextViewDialog(
                self, "Recovery Code -- Save This Now",
                "This code is shown once and cannot be recovered later.\n"
                "Without it or the passphrase, the vault cannot be opened by "
                "anyone, including you.\n\n"
                f"    {recovery_code}\n",
            )

        def on_error(exc):
            messagebox.showerror(APP_TITLE, f"Could not create vault: {exc}", parent=self)

        run_in_background(
            self, work, on_success, on_error,
            "Creating vault (this runs a slow key derivation twice)...",
        )

    def _unlock(self):
        if not vault_exists(self.vault_path):
            messagebox.showerror(APP_TITLE, "No vault file exists at this path yet.", parent=self)
            return
        migrate = needs_encryption_migration(self.vault_path) and messagebox.askokcancel(
            APP_TITLE, migration_prompt(issues_recovery_code=True), parent=self,
        )
        prompt = TextPromptDialog(self, "Unlock Vault", [("passphrase", "Passphrase", True)])
        if prompt.result is None:
            return
        passphrase = prompt.result["passphrase"]

        vault_settings.ensure_data_dirs()
        path = self.vault_path

        def work():
            service = VaultService(path, audit_dir=vault_settings.AUDIT_DIR)
            if migrate:
                return service, service.migrate_encryption(passphrase)
            service.unlock(passphrase)
            return service, None

        def on_success(result):
            service, migration = result
            self.service = service
            self._status_label.configure(text="unlocked")
            self._refresh_list()
            self._refresh_file_list()
            if migration is not None:
                TextViewDialog(self, "Encryption Migration Complete", migration_summary(
                    migration["records_migrated"], "record(s)",
                    [f"record {record_id}" for record_id in migration["records_not_migrated"]],
                    migration["recovery_code"],
                ))

        def on_error(exc):
            messagebox.showerror(APP_TITLE, f"Unlock failed: {exc}", parent=self)

        run_in_background(
            self, work, on_success, on_error,
            "Migrating vault to the new encryption..." if migrate
            else "Unlocking vault (this runs a slow key derivation)...",
        )

    # -- face unlock -- #
    def _face_source(self):
        if self.identity_source is None:
            raise ValueError("Face unlock needs the Biometrics tab.")
        return self.identity_source()

    def _unlock_with_face(self):
        from biometrics.engine import biometric_unlock
        from gui.widgets.face_unlock import FaceUnlockWindow, camera_source
        if not vault_exists(self.vault_path):
            messagebox.showerror(APP_TITLE, "No vault file exists at this path yet.", parent=self)
            return
        who = biometric_unlock.status(self.vault_path)
        if who is None:
            messagebox.showinfo(APP_TITLE, "Face unlock is not set up for this vault. Unlock with the passphrase, "
                                           "then use Face Unlock Setup...", parent=self)
            return
        try:
            self._face_source()
        except ValueError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        source = camera_source()
        if source is None:
            messagebox.showerror(APP_TITLE, "No camera was found on this computer.", parent=self)
            return
        path = self.vault_path

        def passed(biometrics_key):
            def work():
                service = VaultService(path, audit_dir=vault_settings.AUDIT_DIR)
                service.unlock_with_master_key(biometric_unlock.open_key(path, biometrics_key))
                return service

            def on_success(service):
                self.service = service
                self._status_label.configure(text=f"unlocked (face: {who['label']})")
                self._refresh_list()
                self._refresh_file_list()
            run_in_background(self, work, on_success,
                              lambda exc: messagebox.showerror(APP_TITLE, f"Unlock failed: {exc}", parent=self),
                              "Unlocking vault...")
        vault_settings.ensure_data_dirs()
        FaceUnlockWindow(self, source, self._face_source, who["identity_id"], who["label"], passed)

    def _face_unlock_setup(self):
        from biometrics.engine import biometric_unlock
        from gui.widgets.face_unlock import FaceUnlockWindow, camera_source, choose_identity
        current = biometric_unlock.status(self.vault_path)
        if current is not None and messagebox.askyesno(
                APP_TITLE, f"Face unlock is set up for {current['label']}. Turn it off for this vault?\n\n"
                           "No keeps it and lets you set it up for someone else.", parent=self):
            biometric_unlock.disable(self.vault_path)
            messagebox.showinfo(APP_TITLE, "Face unlock is off for this vault. The passphrase still unlocks it.",
                                parent=self)
            return
        if self.service is None or not self.service.is_unlocked:
            messagebox.showerror(APP_TITLE, "Unlock the vault with its passphrase first.", parent=self)
            return
        try:
            records, _key, _store = self._face_source()
        except ValueError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        picked = choose_identity(self, records)
        if picked is None:
            if not any("face" in r.get("templates", {}) for r in records):
                messagebox.showerror(APP_TITLE, "Nobody has a face enrolled. Enrol a face with the Camera button "
                                                "on the Biometrics tab first.", parent=self)
            return
        source = camera_source()
        if source is None:
            messagebox.showerror(APP_TITLE, "No camera was found on this computer.", parent=self)
            return
        if not messagebox.askokcancel(
                APP_TITLE, f"{picked[1]} will be able to open this vault by looking at the camera while the "
                           "biometrics keyring is unlocked.\n\nA face is not a secret: a good photo or video of "
                           f"{picked[1]} could also pass. The passphrase and recovery code keep working.\n\n"
                           f"Next, {picked[1]} looks at the camera to confirm.", parent=self):
            return
        service, path = self.service, self.vault_path

        def confirmed(biometrics_key):
            try:
                biometric_unlock.enable(path, service.master_key, picked[0], picked[1], biometrics_key)
            except Exception as exc:                        # noqa: BLE001 - shown to the user
                messagebox.showerror(APP_TITLE, f"Face unlock was not set up: {exc}", parent=self)
                return
            messagebox.showinfo(APP_TITLE, f"Face unlock is on: {picked[1]} can now use Unlock with Face.",
                                parent=self)
        FaceUnlockWindow(self, source, self._face_source, picked[0], picked[1], confirmed,
                         title="Confirm Face Unlock")

    def is_unlocked(self) -> bool:
        """True while a vault is open on this tab; automatic profiles are only
        saved then (see gui/widgets/live_view.py and auto_profiles_window)."""
        return self.service is not None and self.service.is_unlocked

    def _lock(self):
        if self.service is not None:
            self.service.lock()
        self._status_label.configure(text="locked")

    def _require_service(self):
        if self.service is None:
            messagebox.showerror(APP_TITLE, "Unlock the vault first.", parent=self)
            return None
        return self.service

    def _refresh_list(self):
        service = self.service
        if service is None:
            if not vault_exists(self.vault_path):
                self._clear_list()
                return
            service = VaultService(self.vault_path, audit_dir=vault_settings.AUDIT_DIR)
        try:
            summaries = service.list_records()
        except (VaultServiceError, VaultFileError) as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        self._clear_list()
        for summary in summaries:
            if summary["kind"] in ("file", "bundle-manifest", "bundle-chunk"):
                continue  # shown on the Files sub-tab instead
            self.tree.insert(
                "", "end",
                values=(summary["record_id"], summary["label"], summary["kind"], summary["updated_at"]),
            )

    def _refresh_file_list(self):
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        service = self.service
        if service is None:
            return
        try:
            summaries = service.list_records()
        except (VaultServiceError, VaultFileError):
            return
        for summary in summaries:
            # BUG FIX (2026-08-25): "bundle-chunk" records (see
            # vault.store.bulk_file_service's BUNDLE_CHUNK_KIND) are
            # internal pieces of a chunked bundle, never meant to be
            # listed or decrypted on their own. Before this kind existed,
            # chunks were sealed with the same "file" kind as a genuinely
            # standalone file, so every chunk of a large bundle cluttered
            # this list as if it were its own independent encrypted file.
            if summary["kind"] not in ("file", "bundle-manifest"):
                continue
            size = summary.get("file_size_bytes") or summary.get("total_size_bytes") or ""
            self.file_tree.insert("", "end", values=(summary["record_id"], summary["label"], size))

    def _new_record(self):
        service = self._require_service()
        if service is None:
            return
        dialog = RecordDialog(self, "New Record")
        if dialog.result is None:
            return

        def work():
            return service.upsert(dialog.result["label"], dialog.result["kind"], dialog.result["payload"])

        def on_success(_summary):
            self._refresh_list()

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)

        run_in_background(self, work, on_success, on_error, "Sealing record...")

    def _selected_record_id(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return self.tree.item(selection[0], "values")[0]

    def _view_selected(self):
        service = self._require_service()
        if service is None:
            return
        record_id = self._selected_record_id()
        if record_id is None:
            messagebox.showinfo(APP_TITLE, "Select a record first.", parent=self)
            return

        def work():
            return service.get(record_id)

        def on_success(payload):
            TextViewDialog(self, f"Record {record_id}", json.dumps(payload, indent=2, sort_keys=True))

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)

        run_in_background(self, work, on_success, on_error, "Decrypting record...")

    def _delete_selected(self):
        service = self._require_service()
        if service is None:
            return
        record_id = self._selected_record_id()
        if record_id is None:
            messagebox.showinfo(APP_TITLE, "Select a record first.", parent=self)
            return
        if not messagebox.askyesno(APP_TITLE, f"Delete record {record_id}?", parent=self):
            return
        service.delete(record_id)
        self._refresh_list()

    # -- bulk file/folder/drive encrypt/decrypt -- #
    def _encrypt_selected_paths(self):
        service = self._require_service()
        if service is None:
            return
        paths = self.file_selection_panel.paths
        if not paths:
            messagebox.showinfo(
                APP_TITLE, "Add at least one file, folder, or drive first "
                "(use the buttons above).", parent=self,
            )
            return
        label = self._bundle_label_var.get().strip() or Path(paths[0]).name
        if not messagebox.askyesno(
            APP_TITLE,
            f"Encrypt {len(paths)} selected item(s) as one bundle labelled {label!r}?\n\n"
            "Any content over roughly 16 MB will be automatically split into "
            "multiple sealed chunks.",
            parent=self,
        ):
            return

        bulk = BulkFileService(service)

        def work():
            return bulk.upsert_paths(paths, label)

        def on_success(summary):
            self.file_selection_panel._clear_all()
            self._bundle_label_var.delete(0, "end")
            self._refresh_file_list()
            messagebox.showinfo(
                APP_TITLE,
                f"Encrypted {summary['files_bundled']} file(s) across "
                f"{summary['chunk_count']} sealed chunk(s), "
                f"{summary['total_size_bytes']:,} bytes total."
                + (f"\n\n{len(summary['files_skipped'])} file(s) could not be read "
                   "and were skipped." if summary.get("files_skipped") else ""),
                parent=self,
            )

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)

        run_in_background(
            self, work, on_success, on_error,
            f"Zipping and encrypting {len(paths)} item(s) (this can take a while for "
            f"large folders/drives)...",
        )

    def _selected_file_record_id(self):
        selection = self.file_tree.selection()
        if not selection:
            return None
        return self.file_tree.item(selection[0], "values")[0]

    def _decrypt_selected_bundle(self):
        service = self._require_service()
        if service is None:
            return
        record_id = self._selected_file_record_id()
        if record_id is None:
            messagebox.showinfo(APP_TITLE, "Select an encrypted file/bundle first.", parent=self)
            return

        # BUG FIX (2026-08-25): this button previously called
        # BulkFileService.restore_paths() unconditionally for whatever was
        # selected, which assumes the record's payload is a JSON bundle
        # manifest wrapping a zip archive. A record created as a genuinely
        # standalone single file (kind "file", e.g. one created via the
        # CLI's `vault.app encrypt-file` command, or any small file sealed
        # directly through VaultService.upsert_file/upsert_file_bytes
        # rather than through BulkFileService.upsert_paths) has its raw
        # file bytes sealed directly -- never JSON, never a zip -- so
        # treating it as a manifest raised a confusing
        # "decrypted payload is not valid JSON" error instead of just
        # decrypting the file. The record's own "kind" is checked first so
        # each kind is decrypted through the path that actually matches how
        # it was sealed.
        try:
            summary = service.get_summary(record_id)
        except VaultServiceError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return

        if summary["kind"] == "file":
            output_path = filedialog.asksaveasfilename(
                title="Save decrypted file as", initialfile=summary["label"],
            )
            if not output_path:
                return

            def work():
                return service.get_file(record_id, output_path)

            def on_success(result_path):
                messagebox.showinfo(APP_TITLE, f"Decrypted to:\n{result_path}", parent=self)

            def on_error(exc):
                messagebox.showerror(APP_TITLE, str(exc), parent=self)

            run_in_background(self, work, on_success, on_error, "Decrypting file...")
            return

        output_dir = filedialog.askdirectory(title="Choose a folder to restore into")
        if not output_dir:
            return

        bulk = BulkFileService(service)

        def work():
            return bulk.restore_paths(record_id, output_dir)

        def on_success(result):
            messagebox.showinfo(
                APP_TITLE,
                f"Restored {result['files_restored']} file(s) to:\n{result['output_dir']}",
                parent=self,
            )

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)

        run_in_background(self, work, on_success, on_error, "Decrypting and restoring...")
