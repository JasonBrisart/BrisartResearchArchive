"""
File: gui/tabs/tab_biometrics.py

Purpose
-------
The Biometrics tab: create/unlock the keyring, enroll/verify/inspect/delete
identities, and attach/extract arbitrary files, folders, or drives to/from an
identity (large content stored as fixed-size sealed chunks).

Public interface:
- class BiometricsTab(ttk.Frame) -- Create/unlock the biometrics keyring,
  enroll/verify/inspect/delete identities, and attach/extract arbitrary
  files, folders, or drives to/from an identity -- independent of the
  biometric modality system. Large content is stored as
  chunks plus a manifest.
  - identity_source() -> (enrolled identities + automatic profiles, master
    key, automatic-profile store) for Live View and automatic profiles;
    ValueError while the keyring is locked.
  - main_store() -> the enrolled-identities store; refresh_list().
  - unlocked_key() -> the keyring's master key while it is unlocked, else
    None; the Photos window opens pictures with it.
  - Double-clicking an identity (or Photos...) opens its Photos window;
    Inspect still shows the non-secret summary.
  - vault_unlocked() -> bool, replaced by app.py with the Vault tab's
    is_unlocked; automatic-profile syncs save only while it is True.

Design notes:

UNLOCK THROTTLING (since 1.9.0, forward-ported from LTS-2028-SEC-2): the
"Unlock / Create Keyring" button's unlock branch now goes through
biometrics.identity.keyring_access instead of calling
crypto.keyring.Keyring.unlock_with_passphrase() directly. Before this change,
the GUI enforced no attempt throttling at all, independent of whatever
biometrics/app.py's CLI did on the same keyring.json -- an attacker with GUI
access had unlimited passphrase guesses even after the CLI path was throttled.
Both interfaces now enforce the identical policy.

KEYRING PERSISTENCE: a keyring created from this tab is written by
_save_new_keyring(), which uses common.atomic_io.atomic_write_json with
SENSITIVE_FILE_MODE -- the same write the CLI (biometrics/app.py) and the
throttled unlock path (biometrics/identity/keyring_access.py) use. Loading an
existing keyring.json runs warn_if_permissive(), also matching the CLI. Earlier
versions wrote the new keyring with a plain open()/json.dump(), so a
GUI-created keyring got neither the atomic replace nor the owner-only mode.

VERIFICATION RESULT: the result window lists each modality (a flagged
presentation attack in place of its score, and the winning capture when the
template holds several), the combined score, and the overall result under
the rule chosen in the dialog. Enrolment runs the quality check and attack
screen with no override; a refused capture shows the reason, and the CLI's
--allow-low-quality / --skip-attack-check are the way to enrol it anyway.

ENCRYPTION MIGRATION: unlocking when the keyring or any identity record still
uses the previous encryption first shows gui.widgets.dialogs.migration_prompt(). OK runs
biometrics.identity.encryption_migration.migrate() in place of the unlock and
then shows what was re-encrypted, what was left, and any new recovery code;
Cancel unlocks with the previous encryption.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.identity.encryption_migration
  (biometrics/identity/encryption_migration.py)
- gui.core.constants (gui/core/constants.py)
- gui.core.busy (gui/core/busy.py)
- gui.widgets.dialogs (gui/widgets/dialogs.py)
- gui.widgets.path_panel (gui/widgets/path_panel.py)
- biometrics.config.settings (biometrics/config/settings.py)
- biometrics.engine.enrollment (biometrics/engine/enrollment.py)
- biometrics.engine.attempt_guard, verification (biometrics/engine/; Verify
  goes through verification.verify_guarded, so it is counted and locked out
  like the command line's)
- biometrics.engine.photo_library (Enroll seals the pictures among its files
  onto the profile when the keep_pictures setting is on; it is off until a lab
  turns it on),
  gui.widgets.photo_library_window (double-click an identity, or Photos...,
  for its pictures)
- biometrics.engine.attachments (biometrics/engine/attachments.py)
- biometrics.engine.bulk_attachments (biometrics/engine/bulk_attachments.py)
- biometrics.identity.keyring_access (biometrics/identity/keyring_access.py)
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
- biometrics.identity.identity_store (biometrics/identity/identity_store.py)
- biometrics.samples.sample_generator (biometrics/samples/sample_generator.py)
- crypto.keyring (crypto/keyring.py)
- common.atomic_io (common/atomic_io.py)
Standard library: json, pathlib, tkinter.
Imported by:
- app.py
Covered by tests: gui/tests/test_tab_biometrics.py.

Settings / parameters
---------------------
- BiometricsTab.KEYRING_FILE_NAME = "keyring.json" -- stored in
  biometrics_settings.DATA_DIR, the same file the CLI uses.
- New keyrings are written with SENSITIVE_FILE_MODE (0o600) on POSIX.

Edge cases
----------
- BiometricsTab._attach_selected_paths(),
  BiometricsTab._extract_selected_attachment(),
  BiometricsTab._inspect_selected(), BiometricsTab._refresh_attachment_list(),
  BiometricsTab._refresh_list(), BiometricsTab._remove_selected_attachment(),
  BiometricsTab._verify(): catches IdentityStoreError and handles it in place;
  it does not propagate to the caller.
- BiometricsTab._verify(): an identity over its attempt limit
  (attempt_guard.LockedOut) and a VerificationError reach the error dialog
  through the background runner's error callback. Every desktop verify counts
  as an attempt, as on the command line.
- _save_new_keyring(): lets AtomicWriteError propagate; the create branch of
  _ensure_keyring() reports it as "Could not create keyring" through its error
  callback, and no partially written keyring.json is left behind.

Known limitations
-----------------
- The desktop verifies at standard clearance with replay refusal off, as
  the command line does by default, so it counts and locks out repeated
  failures but never refuses a repeated probe file (KI-031). Verify was not
  run on a display in 1.54.0.
- The double-click that opens the Photos window (it used to open Inspect),
  the Photos... button and the picture-keeping step of Enroll were not run on
  a display in 1.55.0; the engine they call is tested
  (biometrics/tests/test_photo_library.py).
- The attachment list hides only the internal <bundle>.chunkN entries of a
  bundle that has a manifest (KI-007, fixed in 1.3.15, 1.4.6, and 1.10.6 as
  LTS-2028-1.3-COR-18). A plain attachment and a bundle that share a display
  name (for example ``doc`` and ``doc.manifest``) are both listed as ``doc``.
- The 0o600 mode and the permissions warning are POSIX-only; on Windows both
  are no-ops, exactly as in common/atomic_io.py.
- warn_if_permissive() prints its advisory to stderr, which is not visible when
  the GUI is started without a console (for example with pythonw).
- Security rests on BSR2, a custom research construction that has not been
  independently audited (see docs/SECURITY.md); do not treat it as a
  replacement for vetted, audited cryptography.

Examples
--------
Call shapes only, not a runnable script: master stands for a value the caller
supplies.

::

    from gui.tabs.tab_biometrics import BiometricsTab
    BiometricsTab(master)
"""

import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from gui.core.constants import APP_TITLE
from gui.core.busy import run_in_background
from gui.widgets.dialogs import (
    ModalityPathDialog, TextPromptDialog, TextViewDialog, migration_prompt, migration_summary,
)
from gui.widgets.path_panel import PathSelectionPanel
from gui.widgets.photo_library_window import open_photos
from biometrics.config import settings as biometrics_settings
from biometrics.engine import attempt_guard
from biometrics.engine import photo_library
from biometrics.engine import enrollment as bio_enrollment
from biometrics.engine import verification as bio_verification
from biometrics.engine import attachments as bio_attachment_engine
from biometrics.engine import bulk_attachments as bio_bulk_attachments
from biometrics.identity import encryption_migration as bio_encryption_migration
from biometrics.identity import keyring_access
from biometrics.identity.identity_record import public_summary as bio_public_summary
from biometrics.identity.identity_store import IdentityStore, IdentityStoreError
from biometrics.samples import sample_generator
from common.atomic_io import SENSITIVE_FILE_MODE, atomic_write_json, warn_if_permissive
from crypto.keyring import Keyring


def _save_new_keyring(path: Path, keyring) -> None:
    """Persist a newly created keyring the same way the CLI does: an atomic
    temp-file-then-replace write, restricted to owner-only (0o600) on POSIX."""
    atomic_write_json(path, keyring.to_state(), file_mode=SENSITIVE_FILE_MODE)


class BiometricsTab(ttk.Frame):
    """Create/unlock the biometrics keyring, enroll/verify/inspect/delete
    identities, and attach/extract arbitrary files, folders, or
    drives to/from an identity -- independent of the biometric
    modality system. Large content is stored as chunks plus a
    manifest."""

    KEYRING_FILE_NAME = "keyring.json"

    def __init__(self, master):
        super().__init__(master, padding=12)
        self._keyring = None
        self._store = None
        self._build_widgets()
        self._refresh_list()

    def _keyring_path(self) -> Path:
        biometrics_settings.ensure_data_dirs()
        return biometrics_settings.DATA_DIR / self.KEYRING_FILE_NAME

    def _store_ref(self) -> IdentityStore:
        if self._store is None:
            biometrics_settings.ensure_data_dirs()
            self._store = IdentityStore(biometrics_settings.IDENTITY_DIR)
        return self._store

    def identity_source(self):
        """(records, master key, automatic-profile store) for live
        identification and automatic profiles. records are the enrolled
        identities followed by the automatic profiles; ValueError with the
        reason when the keyring is locked."""
        from biometrics.engine import profile_storage
        if self._keyring is None or not self._keyring.is_unlocked:
            raise ValueError("Unlock the biometrics keyring on the Biometrics tab to identify people.")
        auto_store = profile_storage.open_store(profile_storage.load())
        records = profile_storage.combined_records(self._store_ref(), auto_store)
        return records, self._keyring.master_key, auto_store

    def vault_unlocked(self) -> bool:
        """Replaced by app.py with the Vault tab's is_unlocked; with no Vault
        tab nothing counts as unlocked, so nothing is saved automatically."""
        return False

    def main_store(self) -> IdentityStore:
        """The store of enrolled identities."""
        return self._store_ref()

    def refresh_list(self):
        self._refresh_list()

    def _build_widgets(self):
        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 8))
        ttk.Button(actions, text="Unlock / Create Keyring", command=self._ensure_keyring).pack(side="left")
        ttk.Button(actions, text="Lock", command=self._lock).pack(side="left", padx=4)
        ttk.Button(actions, text="Refresh", command=self._refresh_list).pack(side="left", padx=4)
        ttk.Button(actions, text="Make Samples...", command=self._make_samples).pack(side="left", padx=4)
        self._status_label = ttk.Label(actions, text="locked")
        self._status_label.pack(side="right")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        self._build_identities_subtab(notebook)
        self._build_attachments_subtab(notebook)

    def _build_identities_subtab(self, notebook):
        tab = ttk.Frame(notebook, padding=8)
        notebook.add(tab, text="Identities")

        columns = ("identity_id", "label", "modalities")
        self.tree = ttk.Treeview(tab, columns=columns, show="headings", selectmode="browse")
        for col, width in zip(columns, (160, 220, 220)):
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=width)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _e: self._open_photos())

        record_actions = ttk.Frame(tab)
        record_actions.pack(fill="x", pady=(8, 0))
        ttk.Button(record_actions, text="Enroll...", command=self._enroll).pack(side="left")
        ttk.Button(record_actions, text="Verify...", command=self._verify).pack(side="left", padx=4)
        ttk.Button(record_actions, text="Photos...", command=self._open_photos).pack(side="left", padx=4)
        ttk.Button(record_actions, text="Inspect", command=self._inspect_selected).pack(side="left", padx=4)
        ttk.Button(record_actions, text="Delete", command=self._delete_selected).pack(side="left", padx=4)

    def _build_attachments_subtab(self, notebook):
        tab = ttk.Frame(notebook, padding=8)
        notebook.add(tab, text="File Attachments")

        ttk.Label(
            tab,
            text="Attach ANY combination of files, folders, or whole drives to the "
                 "identity selected on the Identities tab -- any extension, no extension, "
                 "any size (large content is chunked automatically).",
            foreground="#555", wraplength=620, justify="left",
        ).pack(anchor="w", pady=(0, 6))

        target_row = ttk.Frame(tab)
        target_row.pack(fill="x", pady=(0, 6))
        ttk.Label(target_row, text="Target identity:").pack(side="left")
        self._attach_identity_var = tk.StringVar()
        ttk.Entry(target_row, textvariable=self._attach_identity_var, width=24).pack(
            side="left", padx=(6, 0))
        ttk.Label(target_row, text="(defaults to the identity selected above)",
                  foreground="#777").pack(side="left", padx=(6, 0))

        self.attach_selection_panel = PathSelectionPanel(tab)
        self.attach_selection_panel.pack(fill="both", expand=True, pady=(0, 8))

        attach_row = ttk.Frame(tab)
        attach_row.pack(fill="x", pady=(0, 8))
        ttk.Label(attach_row, text="Bundle name:").pack(side="left")
        self._attach_bundle_name_var = tk.StringVar()
        ttk.Entry(attach_row, textvariable=self._attach_bundle_name_var, width=30).pack(
            side="left", padx=(6, 8))
        ttk.Button(attach_row, text="Attach Selected", command=self._attach_selected_paths).pack(side="left")

        ttk.Separator(tab, orient="horizontal").pack(fill="x", pady=8)

        ttk.Label(tab, text="Attachments on the selected identity:").pack(anchor="w")
        columns = ("filename", "size_bytes")
        self.attachment_tree = ttk.Treeview(tab, columns=columns, show="headings",
                                            height=6, selectmode="browse")
        for col, width in zip(columns, (300, 120)):
            self.attachment_tree.heading(col, text=col.replace("_", " ").title())
            self.attachment_tree.column(col, width=width)
        self.attachment_tree.pack(fill="both", expand=True, pady=(4, 8))

        restore_row = ttk.Frame(tab)
        restore_row.pack(fill="x")
        ttk.Button(restore_row, text="Refresh", command=self._refresh_attachment_list).pack(side="left")
        ttk.Button(restore_row, text="Extract Selected...",
                   command=self._extract_selected_attachment).pack(side="left", padx=4)
        ttk.Button(restore_row, text="Remove Selected",
                   command=self._remove_selected_attachment).pack(side="left", padx=4)

    def _ensure_keyring(self):
        if self._keyring is not None and self._keyring.is_unlocked:
            messagebox.showinfo(APP_TITLE, "Keyring is already unlocked.", parent=self)
            return
        path = self._keyring_path()
        if path.is_file():
            with open(path, "r", encoding="utf-8") as handle:
                state = json.load(handle)
            warn_if_permissive(path, label="biometrics keyring")
            keyring = Keyring(state)
            store = self._store_ref()
            migrate = bio_encryption_migration.needs_migration(keyring, store) and messagebox.askokcancel(
                APP_TITLE, migration_prompt(issues_recovery_code=True), parent=self,
            )
            prompt = TextPromptDialog(self, "Unlock Biometrics", [("passphrase", "Passphrase", True)])
            if prompt.result is None:
                return
            passphrase = prompt.result["passphrase"]

            def work():
                if migrate:
                    return keyring, bio_encryption_migration.migrate(keyring, path, store, passphrase)
                keyring_access.unlock_with_passphrase(keyring, path, passphrase)
                return keyring, None

            def on_success(result):
                unlocked_keyring, report = result
                self._keyring = unlocked_keyring
                self._status_label.configure(text="unlocked")
                self._refresh_attachment_list()
                if report is not None:
                    TextViewDialog(self, "Encryption Migration Complete", migration_summary(
                        report["payloads_migrated"], "sealed item(s)",
                        report["not_migrated"], report["recovery_code"],
                    ))

            def on_error(exc):
                messagebox.showerror(APP_TITLE, f"Unlock failed: {exc}", parent=self)
            run_in_background(
                self, work, on_success, on_error,
                "Migrating biometrics data to the new encryption..." if migrate
                else "Unlocking (slow key derivation)...",
            )
        else:
            prompt = TextPromptDialog(
                self, "Create Biometrics Keyring",
                [("passphrase", "New passphrase", True), ("confirm", "Confirm passphrase", True)],
            )
            if prompt.result is None:
                return
            passphrase, confirm = prompt.result["passphrase"], prompt.result["confirm"]
            if not passphrase or passphrase != confirm:
                messagebox.showerror(APP_TITLE, "Passphrases must match and cannot be empty.", parent=self)
                return

            def work():
                keyring, recovery_code = Keyring.create(passphrase)
                _save_new_keyring(path, keyring)
                return keyring, recovery_code

            def on_success(result):
                keyring, recovery_code = result
                self._keyring = keyring
                self._status_label.configure(text="unlocked")
                TextViewDialog(
                    self, "Recovery Code -- Save This Now",
                    "This code is shown only once and cannot be recovered later.\n\n"
                    f"    {recovery_code}\n",
                )

            def on_error(exc):
                messagebox.showerror(APP_TITLE, f"Could not create keyring: {exc}", parent=self)
            run_in_background(self, work, on_success, on_error, "Creating keyring (slow key derivation)...")

    def _lock(self):
        if self._keyring is not None:
            self._keyring.lock()
        self._status_label.configure(text="locked")

    def _refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        biometrics_settings.ensure_data_dirs()
        store = self._store_ref()
        for identity_id in store.list_identity_ids():
            try:
                record = store.load(identity_id)
            except IdentityStoreError:
                continue
            summary = bio_public_summary(record)
            self.tree.insert(
                "", "end",
                values=(summary["identity_id"], summary["label"], ", ".join(summary["modalities"])),
            )

    def _selected_identity_id(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return self.tree.item(selection[0], "values")[0]

    def _target_identity_id(self):
        typed = self._attach_identity_var.get().strip()
        return typed or self._selected_identity_id()

    def unlocked_key(self):
        """The keyring's master key while it is unlocked, else None (the Photos window opens pictures
        with it)."""
        if self._keyring is None or not self._keyring.is_unlocked:
            return None
        return self._keyring.master_key

    def _open_photos(self):
        identity_id = self._selected_identity_id()
        if identity_id is None:
            messagebox.showinfo(APP_TITLE, "Select an identity first.", parent=self)
            return
        open_photos(self, self, self._store_ref(), identity_id)

    def _inspect_selected(self):
        identity_id = self._selected_identity_id()
        if identity_id is None:
            messagebox.showinfo(APP_TITLE, "Select an identity first.", parent=self)
            return
        try:
            record = self._store_ref().load(identity_id)
        except IdentityStoreError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        TextViewDialog(
            self, f"Identity {identity_id}",
            json.dumps(bio_public_summary(record), indent=2, sort_keys=True),
        )
        self._attach_identity_var.set(identity_id)
        self._refresh_attachment_list()

    def _delete_selected(self):
        identity_id = self._selected_identity_id()
        if identity_id is None:
            messagebox.showinfo(APP_TITLE, "Select an identity first.", parent=self)
            return
        if not messagebox.askyesno(APP_TITLE, f"Delete identity {identity_id!r}?", parent=self):
            return
        self._store_ref().delete(identity_id)
        self._refresh_list()

    def _enroll(self):
        dialog = ModalityPathDialog(
            self, "Enroll Identity",
            [("identity_id", "Identity id"), ("label", "Label")],
        )
        if dialog.result is None:
            return
        fields, sources = dialog.result["fields"], dialog.result["sources"]
        identity_id, label = fields["identity_id"].strip(), fields["label"].strip()
        if not identity_id or not label:
            messagebox.showerror(APP_TITLE, "Identity id and label are required.", parent=self)
            return
        if not sources:
            messagebox.showerror(
                APP_TITLE, "Choose at least one sample file.", parent=self
            )
            return
        if self._store_ref().exists(identity_id):
            messagebox.showerror(
                APP_TITLE,
                f"Identity {identity_id!r} already exists; delete it first to re-enroll.",
                parent=self,
            )
            return
        if self._keyring is None or not self._keyring.is_unlocked:
            messagebox.showerror(APP_TITLE, "Unlock (or create) the biometrics keyring first.", parent=self)
            return
        master_key = self._keyring.master_key
        store = self._store_ref()

        def work():
            from biometrics.engine import profile_storage
            record = bio_enrollment.enroll_identity(identity_id, label, master_key, sources)
            kept, notes = 0, []
            if profile_storage.load().get("keep_pictures", False):
                record, kept, notes = photo_library.keep_sources(record, sources, master_key)
            store.save(record)
            return record, kept, notes

        def on_success(result):
            _record, kept, notes = result
            self._refresh_list()
            messagebox.showinfo(APP_TITLE, f"Enrolled {identity_id!r}."
                                + (f" {kept} picture(s) sealed on the profile." if kept else "")
                                + ("\n" + "\n".join(notes) if notes else ""), parent=self)

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
        run_in_background(self, work, on_success, on_error, "Enrolling (sealing templates)...")

    def _verify(self):
        default_id = self._selected_identity_id() or ""
        dialog = ModalityPathDialog(
            self, "Verify Identity",
            [("identity_id", "Identity id")],
            defaults={"identity_id": default_id},
            include_any_match=True,
        )
        if dialog.result is None:
            return
        fields, sources = dialog.result["fields"], dialog.result["sources"]
        identity_id = fields["identity_id"].strip()
        any_match = fields.get("_any_match", False)
        use_fusion = fields.get("_fusion", False)
        if not identity_id:
            messagebox.showerror(APP_TITLE, "Identity id is required.", parent=self)
            return
        if not sources:
            messagebox.showerror(
                APP_TITLE, "Choose at least one sample file.", parent=self
            )
            return
        if self._keyring is None or not self._keyring.is_unlocked:
            messagebox.showerror(APP_TITLE, "Unlock the biometrics keyring first.", parent=self)
            return
        master_key = self._keyring.master_key
        try:
            record = self._store_ref().load(identity_id)
        except IdentityStoreError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return

        def work():
            guard = attempt_guard.AttemptGuard(
                biometrics_settings.DATA_DIR / biometrics_settings.ATTEMPT_FILE_NAME)
            return bio_verification.verify_guarded(guard, record, sources, master_key,
                                                   require_all=not any_match, use_fusion=use_fusion)

        def on_success(result):
            lines = [f"Identity: {result['identity_id']}", ""]
            if result.get("replayed_files"):
                lines.append(f"REPLAYED PROBE: the same {', '.join(result['replayed_files'])} file "
                             "was presented before; a new capture is needed.")
                TextViewDialog(self, "Verification Result", "\n".join(lines))
                return
            for modality_result in result["results"]:
                attack = modality_result.get("presentation_attack")
                if attack is not None and attack["is_attack"]:
                    lines.append(f"{modality_result['modality']}: PRESENTATION ATTACK "
                                 f"(pattern score {attack['pattern_score']:.4f})")
                    continue
                outcome = "MATCH" if modality_result["matched"] else "NO MATCH"
                captures = modality_result.get("captures", 1)
                best_of = f" (best of {captures} captures)" if captures > 1 else ""
                lines.append(
                    f"{modality_result['modality']}: score={modality_result['score']:.4f} "
                    f"threshold={modality_result['threshold']:.4f} -> {outcome}{best_of}"
                )
                for name, score in modality_result.get("regions", {}).items():
                    lines.append(f"    {name}: {score:.4f}")
            combined = result["fusion"]
            lines.append("")
            lines.append(f"Combined score: {combined['score']:+.4f} -> "
                         f"{'MATCH' if combined['matched'] else 'NO MATCH'}")
            rule = {"all": "every modality must match", "any": "any one modality may match",
                    "fusion": "combined score"}[result["decision"]]
            lines.append(f"Overall ({rule}): {'MATCH' if result['matched'] else 'NO MATCH'}")
            TextViewDialog(self, "Verification Result", "\n".join(lines))

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
        run_in_background(self, work, on_success, on_error, "Verifying...")

    def _make_samples(self):
        prompt = TextPromptDialog(self, "Make Samples", [("seed", "Seed", False)])
        if prompt.result is None:
            return
        seed = prompt.result["seed"].strip()
        if not seed:
            messagebox.showerror(APP_TITLE, "Seed cannot be empty.", parent=self)
            return
        biometrics_settings.ensure_data_dirs()
        output_dir = biometrics_settings.SAMPLE_DIR

        def work():
            sample_generator.write_samples(output_dir, seed)
            return output_dir

        def on_success(directory):
            messagebox.showinfo(APP_TITLE, f"Samples written to {directory}", parent=self)

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
        run_in_background(self, work, on_success, on_error, "Generating samples...")

    # -- generic file/folder/drive attachments -- #
    def _refresh_attachment_list(self):
        for item in self.attachment_tree.get_children():
            self.attachment_tree.delete(item)
        identity_id = self._target_identity_id()
        if not identity_id:
            return
        try:
            record = self._store_ref().load(identity_id)
        except IdentityStoreError:
            return
        summary = bio_public_summary(record)
        attachments = summary.get("attachments", [])
        # A chunked bundle surfaces as "{name}.manifest" plus several
        # "{name}.chunkN" entries in the raw record; it is shown as one row,
        # and a plain attachment whose name merely contains ".chunk" is shown
        # too (LTS-2028-1.3-COR-18, KI-007).
        shown = bio_bulk_attachments.visible_attachment_names(a["filename"] for a in attachments)
        sizes = {}
        for attachment in attachments:
            filename = attachment["filename"]
            display = filename[: -len(".manifest")] if filename.endswith(".manifest") else filename
            sizes.setdefault(display, attachment["size_bytes"])
        for display_name in shown:
            self.attachment_tree.insert("", "end", values=(display_name, sizes[display_name]))

    def _selected_attachment_name(self):
        selection = self.attachment_tree.selection()
        if not selection:
            return None
        return self.attachment_tree.item(selection[0], "values")[0]

    def _attach_selected_paths(self):
        identity_id = self._target_identity_id()
        if not identity_id:
            messagebox.showinfo(APP_TITLE, "Type or select a target identity first.", parent=self)
            return
        if self._keyring is None or not self._keyring.is_unlocked:
            messagebox.showerror(APP_TITLE, "Unlock the biometrics keyring first.", parent=self)
            return
        paths = self.attach_selection_panel.paths
        if not paths:
            messagebox.showinfo(
                APP_TITLE, "Add at least one file, folder, or drive first "
                "(use the buttons above).", parent=self,
            )
            return
        try:
            record = self._store_ref().load(identity_id)
        except IdentityStoreError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        bundle_name = self._attach_bundle_name_var.get().strip() or Path(paths[0]).name
        master_key = self._keyring.master_key
        store = self._store_ref()

        def work():
            updated, report = bio_bulk_attachments.attach_paths(record, bundle_name, paths, master_key)
            store.save(updated)
            return report

        def on_success(report):
            self.attach_selection_panel._clear_all()
            self._attach_bundle_name_var.set("")
            self._refresh_attachment_list()
            messagebox.showinfo(
                APP_TITLE,
                f"Attached {report['files_bundled']} file(s), "
                f"{report['total_size_bytes']:,} bytes total, to {identity_id!r}."
                + (f"\n\n{len(report['files_skipped'])} file(s) could not be read "
                   "and were skipped." if report.get("files_skipped") else ""),
                parent=self,
            )

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
        run_in_background(
            self, work, on_success, on_error,
            f"Zipping and attaching {len(paths)} item(s)...",
        )

    def _extract_selected_attachment(self):
        identity_id = self._target_identity_id()
        if not identity_id:
            messagebox.showinfo(APP_TITLE, "Type or select a target identity first.", parent=self)
            return
        if self._keyring is None or not self._keyring.is_unlocked:
            messagebox.showerror(APP_TITLE, "Unlock the biometrics keyring first.", parent=self)
            return
        name = self._selected_attachment_name()
        if name is None:
            messagebox.showinfo(APP_TITLE, "Select an attachment first.", parent=self)
            return
        try:
            record = self._store_ref().load(identity_id)
        except IdentityStoreError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        master_key = self._keyring.master_key
        is_bundle = f"{name}.manifest" in record.get("attachments", {})
        if is_bundle:
            output_dir = filedialog.askdirectory(title="Choose a folder to restore into")
            if not output_dir:
                return

            def work():
                return bio_bulk_attachments.restore_paths(record, name, master_key, output_dir)

            def on_success(result):
                messagebox.showinfo(
                    APP_TITLE, f"Restored {result['files_restored']} file(s) to:\n{result['output_dir']}",
                    parent=self,
                )
        else:
            output_path = filedialog.asksaveasfilename(title="Save extracted file as", initialfile=name)
            if not output_path:
                return

            def work():
                return bio_attachment_engine.extract_attachment_to_file(record, name, master_key, output_path)

            def on_success(result_path):
                messagebox.showinfo(APP_TITLE, f"Extracted to:\n{result_path}", parent=self)

        def on_error(exc):
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
        run_in_background(self, work, on_success, on_error, "Decrypting attachment...")

    def _remove_selected_attachment(self):
        identity_id = self._target_identity_id()
        if not identity_id:
            messagebox.showinfo(APP_TITLE, "Type or select a target identity first.", parent=self)
            return
        name = self._selected_attachment_name()
        if name is None:
            messagebox.showinfo(APP_TITLE, "Select an attachment first.", parent=self)
            return
        if not messagebox.askyesno(APP_TITLE, f"Remove attachment {name!r}?", parent=self):
            return
        try:
            record = self._store_ref().load(identity_id)
        except IdentityStoreError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        is_bundle = f"{name}.manifest" in record.get("attachments", {})
        if is_bundle:
            if self._keyring is None or not self._keyring.is_unlocked:
                messagebox.showerror(
                    APP_TITLE, "Unlock the keyring first (needed to identify this bundle's "
                    "chunk parts before removing them).", parent=self,
                )
                return
            updated = bio_bulk_attachments.remove_bulk_attachment(record, name, self._keyring.master_key)
        else:
            updated = bio_attachment_engine.remove_identity_attachment(record, name)
        self._store_ref().save(updated)
        self._refresh_attachment_list()
