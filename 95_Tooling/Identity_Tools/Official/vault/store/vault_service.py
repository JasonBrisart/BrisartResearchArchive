"""
File: vault/store/vault_service.py

Purpose
-------
Vault orchestration: unlock/lock, and sealed create/read/update/delete.

Public interface:
- class VaultServiceError(ValueError)
- needs_encryption_migration(path) -- Report, without unlocking, whether the
  vault at ``path`` still holds anything in the previous encryption.
- class VaultService. Public methods: create, unlock,
  unlock_with_recovery_code, unlock_with_master_key (face unlock),
  master_key, migrate_encryption, lock, is_unlocked, upsert,
  batch_upsert, upsert_file_bytes, upsert_file, get_file_bytes, get_file,
  delete, delete_records, get, get_summary, list_records, find_by_label,
  change_passphrase,
  rotate_recovery_code.

Design notes:

This is the vault's application layer -- the single place that ties together
the vault's keyring, its record model, its on-disk file, and its audit log into
the operations the CLI (vault.app) and GUI (gui.tabs.tab_vault) actually call.
It owns no file format details of its own: reading and writing the vault file
is vault.store.vault_file's job, record shape/validation is
vault.records.record_model's job, and the master-key wrapping is
crypto.keyring's job.

Encryption migration. migrate_encryption(passphrase) is the vault's half of
the move to BSR2's current formats. It unlocks through
Keyring.migrate() under the same attempt limiting as unlock(), reseals every
record payload still in the legacy envelope (JSON records, file records, and
bundle manifests and chunks alike, each under its own record context), and
writes the whole vault file once, atomically, so an interruption leaves either
the old file or the fully written new one. A record whose payload fails to
authenticate under its stored context (see KI-005) is left as it is and
reported, rather than aborting the migration. Running it again migrates
whatever is left; on a fully migrated vault it is an ordinary unlock.

Communication / relationships
-----------------------------
Depends on (project modules):
- common.atomic_io (common/atomic_io.py)
- common.hashing (common/hashing.py)
- crypto.attempt_store (crypto/attempt_store.py)
- crypto.context (crypto/context.py)
- crypto.envelope (crypto/envelope.py)
- crypto.errors (crypto/errors.py)
- crypto.rng (crypto/rng.py)
- crypto.throttle (crypto/throttle.py)
- vault.core.ids (vault/core/ids.py)
- vault.core.time_tools (vault/core/time_tools.py)
- vault.records.record_model (vault/records/record_model.py)
- vault.reports.audit_log (vault/reports/audit_log.py)
- vault.store.vault_file (vault/store/vault_file.py)
- crypto.keyring (crypto/keyring.py)
Standard library: pathlib.
Imported by:
- gui/tabs/tab_vault.py
- vault/app.py
Covered by tests: gui/tests/test_tab_vault.py,
vault/tests/test_batch_upsert.py, vault/tests/test_bulk_file_service.py,
vault/tests/test_bundle_cleanup.py, vault/tests/test_record_updates.py,
vault/tests/test_file_records.py, vault/tests/test_label_normalization.py,
vault/tests/test_public_summary_file_metadata.py,
vault/tests/test_restore_safety.py, vault/tests/test_sealed_vault.py,
vault/tests/test_unlock_throttle.py.

Settings / parameters
---------------------
- FILE_RECORD_KIND = "file"

Edge cases
----------
- VaultService.unlock() raises VaultServiceError: "unlock refused: too many
  recent failed attempts; retry in {...} second(s)."
- VaultService.unlock() raises VaultServiceError: "unlock failed: {...}"
- VaultService.unlock_with_recovery_code() raises VaultServiceError: "unlock
  refused: too many recent failed attempts; retry in {...} second(s)."
- VaultService.unlock_with_recovery_code() raises VaultServiceError: "unlock
  failed: {...}"
- VaultService.migrate_encryption() raises VaultServiceError with the same
  messages as unlock() for a throttled or wrong passphrase, and changes
  nothing in that case beyond recording the failed attempt.
- VaultService._require_unlocked() raises VaultServiceError: "vault is locked;
  unlock it before this operation."
- VaultService.batch_upsert() raises VaultServiceError: "each batch item must
  contain 'label', 'kind', and 'payload'."
- VaultService.upsert_file_bytes() raises VaultServiceError: "file_bytes must
  be bytes."
- VaultService.upsert_file() raises VaultServiceError: "no file found at
  {...}."
- VaultService.get_file_bytes() raises VaultServiceError: "no record found for
  {...}."
- VaultService.get_file_bytes() raises VaultServiceError: "record {...} failed
  to authenticate: {...}"
- VaultService.get() raises VaultServiceError: "no record found for {...}."
- VaultService.get() raises VaultServiceError: "record {...} failed to
  authenticate: {...}"
- VaultService.get_summary() raises VaultServiceError: "no record found for
  {...}."
- VaultService.change_passphrase() raises VaultServiceError: "unlock the vault
  before changing its passphrase."
- VaultService.rotate_recovery_code() raises VaultServiceError: "unlock the
  vault before rotating its recovery code."
- VaultService.get(), VaultService.get_file_bytes(), VaultService.unlock(),
  VaultService.unlock_with_recovery_code(): translates Bsr2IntegrationError
  into VaultServiceError; other exceptions may still propagate.
- VaultService.unlock(), VaultService.unlock_with_recovery_code(): translates
  AttemptLockedOut into VaultServiceError; other exceptions may still propagate.

Known limitations
-----------------
- Updating an existing record through upsert(), batch_upsert(), or
  upsert_file_bytes() stores the supplied label and kind with the new payload
  (KI-005, fixed in 1.3.15, 1.4.6, and 1.10.6 as LTS-2028-1.3-COR-17). A record
  that an earlier release left unreadable this way stays unreadable: its
  payload is sealed under a label and kind that were never stored.
- migrate_encryption() replaces a legacy recovery code with a new one (see
  crypto/keyring.py) and re-encrypts in place; no backup of the previous file
  is written. A migrated vault cannot be opened by any LTS-2028 1.3.x
  release, or by Official 1.9.2 and earlier.
- This module only sequences them, holds the unlocked master key for the
  session, and records an audit event for every mutation.
- Security rests on BSR2, a custom research construction that has not been
  independently audited (see docs/SECURITY.md); do not treat it as a
  replacement for vetted, audited cryptography.

Examples
--------
Call shapes only, not a runnable script: path, passphrase stand for values the
caller supplies.

::

    from vault.store.vault_service import VaultService
    obj = VaultService(path)
    obj.create(path, passphrase)
"""

from pathlib import Path

# Plaintext metadata that only a record written by upsert_file_bytes()
# carries; a JSON payload written over such a record must not keep it.
_FILE_ONLY_FIELDS = ("original_filename", "file_size_bytes", "file_sha256")

from common.atomic_io import SENSITIVE_FILE_MODE, atomic_write_bytes
from common.hashing import sha256_bytes
from crypto import attempt_store
from crypto.context import record_context
from crypto.envelope import is_legacy, open_bytes, open_json, reseal, seal_bytes, seal_json
from crypto.errors import Bsr2IntegrationError
from crypto.rng import new_generator
from crypto.throttle import AttemptLockedOut
from vault.core.ids import new_record_id, validate_record_id
from vault.core.time_tools import stamp_new_record, stamp_updated
from vault.records.record_model import (
    new_record, normalize_label, public_summary, validate_record,
)
from vault.reports import audit_log
from vault.store.vault_file import (
    create_vault_file, load_records, load_state, save_keyring, save_records, save_state,
)

# The vault record "kind" reserved for arbitrary raw-file payloads created by
# upsert_file(). Nothing about this kind is special-cased in
# vault.records.record_model or vault.store.vault_file -- a file record is a
# completely ordinary vault record whose payload happens to have been sealed
# with crypto.envelope.seal_bytes (raw bytes) instead of seal_json (a JSON
# object). Both produce the exact same BSR2 envelope shape, so
# record_model.validate_record's is_envelope() check accepts either without
# modification.
FILE_RECORD_KIND = "file"


class VaultServiceError(ValueError):
    pass


def needs_encryption_migration(path) -> bool:
    """Report whether the vault at ``path`` still holds anything in the
    previous encryption: a legacy keyring part or a legacy record payload."""
    from crypto.keyring import Keyring
    state = load_state(path)
    if Keyring(state["keyring"]).needs_migration:
        return True
    return any(is_legacy(record.get("payload")) for record in state["records"].values())


class VaultService:
    def __init__(self, path, audit_dir=None):
        self.path = Path(path)
        self.audit_dir = Path(audit_dir) if audit_dir is not None else None
        self._keyring = None
        self._master_key = None

    @classmethod
    def create(cls, path, passphrase: str, audit_dir=None):
        keyring, recovery_code = create_vault_file(path, passphrase)
        service = cls(path, audit_dir)
        service._keyring = keyring
        service._master_key = keyring.master_key
        service._audit("unlocked")
        return service, recovery_code

    def _audit(self, action, record_id="", label="", kind=""):
        if self.audit_dir is not None:
            audit_log.record_event(self.audit_dir, action, record_id, label, kind)

    def unlock(self, passphrase: str) -> bytes:
        state = load_state(self.path)
        try:
            attempt_store.check_and_get_state(state)
        except AttemptLockedOut as exc:
            raise VaultServiceError(
                "unlock refused: too many recent failed attempts; retry in "
                f"{exc.retry_after_seconds:.0f} second(s)."
            ) from exc
        from crypto.keyring import Keyring
        keyring = Keyring(state["keyring"])
        try:
            master_key = keyring.unlock_with_passphrase(passphrase)
        except Bsr2IntegrationError as exc:
            state[attempt_store.ATTEMPT_STATE_FIELD] = attempt_store.record_failure(state)
            save_state(self.path, state)
            raise VaultServiceError(f"unlock failed: {exc}") from exc
        state[attempt_store.ATTEMPT_STATE_FIELD] = attempt_store.record_success(state)
        save_state(self.path, state)
        self._keyring = keyring
        self._master_key = master_key
        self._audit("unlocked")
        return master_key

    def unlock_with_recovery_code(self, recovery_code: str) -> bytes:
        state = load_state(self.path)
        try:
            attempt_store.check_and_get_state(state)
        except AttemptLockedOut as exc:
            raise VaultServiceError(
                "unlock refused: too many recent failed attempts; retry in "
                f"{exc.retry_after_seconds:.0f} second(s)."
            ) from exc
        from crypto.keyring import Keyring
        keyring = Keyring(state["keyring"])
        try:
            master_key = keyring.unlock_with_recovery_code(recovery_code)
        except Bsr2IntegrationError as exc:
            state[attempt_store.ATTEMPT_STATE_FIELD] = attempt_store.record_failure(state)
            save_state(self.path, state)
            raise VaultServiceError(f"unlock failed: {exc}") from exc
        state[attempt_store.ATTEMPT_STATE_FIELD] = attempt_store.record_success(state)
        save_state(self.path, state)
        self._keyring = keyring
        self._master_key = master_key
        self._audit("unlocked")
        return master_key

    def unlock_with_master_key(self, master_key: bytes, how: str = "face") -> bytes:
        """Unlock with a master key held elsewhere (face unlock keeps a copy
        sealed under the biometrics key). The attempt lock-out applies; a key
        that is not this vault's does not count as a failed guess, since it
        only means the face-unlock setup is out of date."""
        state = load_state(self.path)
        try:
            attempt_store.check_and_get_state(state)
        except AttemptLockedOut as exc:
            raise VaultServiceError(
                "unlock refused: too many recent failed attempts; retry in "
                f"{exc.retry_after_seconds:.0f} second(s).") from exc
        from crypto.keyring import Keyring
        keyring = Keyring(state["keyring"])
        try:
            keyring.unlock_with_master_key(master_key)
        except Bsr2IntegrationError as exc:
            raise VaultServiceError(f"{how} unlock failed: set it up again ({exc})") from exc
        self._keyring = keyring
        self._master_key = keyring.master_key
        self._audit(f"unlocked ({how})")
        return self._master_key

    @property
    def master_key(self) -> bytes:
        if self._master_key is None:
            raise VaultServiceError("the vault is locked.")
        return self._master_key

    def migrate_encryption(self, passphrase: str) -> dict:
        """Unlock with ``passphrase`` and move the whole vault to the current
        encryption. Returns ``{"recovery_code", "records_migrated",
        "records_not_migrated"}``; ``recovery_code`` is the newly issued code,
        or None when the recovery wrapper was already current."""
        state = load_state(self.path)
        try:
            attempt_store.check_and_get_state(state)
        except AttemptLockedOut as exc:
            raise VaultServiceError(
                "unlock refused: too many recent failed attempts; retry in "
                f"{exc.retry_after_seconds:.0f} second(s)."
            ) from exc
        from crypto.keyring import Keyring
        keyring = Keyring(state["keyring"])
        try:
            recovery_code = keyring.migrate(passphrase)
        except Bsr2IntegrationError as exc:
            state[attempt_store.ATTEMPT_STATE_FIELD] = attempt_store.record_failure(state)
            save_state(self.path, state)
            raise VaultServiceError(f"unlock failed: {exc}") from exc
        master_key = keyring.master_key
        rng = new_generator("vault-migrate")
        migrated, not_migrated = 0, []
        for record_id, record in state["records"].items():
            if not is_legacy(record.get("payload")):
                continue
            context = record_context(record_id, record["kind"], record["label"])
            try:
                record["payload"] = reseal(master_key, record["payload"], context, rng)
            except Bsr2IntegrationError:
                not_migrated.append(record_id)
                continue
            migrated += 1
        state["keyring"] = keyring.to_state()
        state[attempt_store.ATTEMPT_STATE_FIELD] = attempt_store.record_success(state)
        save_state(self.path, state)
        self._keyring = keyring
        self._master_key = master_key
        self._audit("encryption_migrated")
        return {
            "recovery_code": recovery_code,
            "records_migrated": migrated,
            "records_not_migrated": sorted(not_migrated),
        }

    def lock(self) -> None:
        if self._keyring is not None:
            self._keyring.lock()
        self._master_key = None
        self._audit("locked")

    @property
    def is_unlocked(self) -> bool:
        return self._master_key is not None

    def _require_unlocked(self) -> bytes:
        if self._master_key is None:
            raise VaultServiceError("vault is locked; unlock it before this operation.")
        return self._master_key

    @staticmethod
    def _stored(record_id, existing, label, kind, envelope, keep_file_fields):
        """The record to store for ``envelope``: a new one, or ``existing``
        with the new payload, label, and kind together.

        Fix (2026-12-19, LTS-2028-1.3-COR-17, KI-005): an update kept the stored
        label and kind while the payload was sealed under a context built from
        the supplied ones, so a changed label or kind made the record fail to
        authenticate on every later read. The record now stores exactly the
        values its payload was sealed under. A JSON update over a file record
        also drops the file's plaintext name, size, and SHA-256, which no longer
        describe the payload.
        """
        if existing is None:
            return new_record(record_id, label, kind, envelope, stamp_new_record()), "created"
        existing = validate_record(existing)
        timestamps = stamp_updated(existing["created_at"])
        record = new_record(record_id, label, kind, envelope, timestamps)
        for field, value in existing.items():
            if field in record or (field in _FILE_ONLY_FIELDS and not keep_file_fields):
                continue
            record[field] = value
        record["created_at"] = existing["created_at"]
        return record, "updated"

    def upsert(self, label: str, kind: str, payload: dict, record_id: str = None) -> dict:
        master_key = self._require_unlocked()
        normalized_label = normalize_label(label)
        records = load_records(self.path)
        if record_id is None:
            record_id = new_record_id()
            while record_id in records:
                record_id = new_record_id()
        else:
            validate_record_id(record_id)
        context = record_context(record_id, kind, normalized_label)
        rng = new_generator("vault-upsert")
        envelope = seal_json(master_key, payload, context, rng)
        record, action = self._stored(
            record_id, records.get(record_id), normalized_label, kind, envelope, False,
        )
        records[record_id] = record
        save_records(self.path, records)
        self._audit(action, record_id, normalized_label, kind)
        return public_summary(record)

    def batch_upsert(self, items: list) -> list:
        master_key = self._require_unlocked()
        records = load_records(self.path)
        summaries = []
        events = []
        for item in items:
            if "label" not in item or "kind" not in item or "payload" not in item:
                raise VaultServiceError("each batch item must contain 'label', 'kind', and 'payload'.")
            normalized_label = normalize_label(item["label"])
            record_id = item.get("record_id")
            if record_id is None:
                record_id = new_record_id()
                while record_id in records:
                    record_id = new_record_id()
            else:
                validate_record_id(record_id)
            context = record_context(record_id, item["kind"], normalized_label)
            rng = new_generator("vault-batch-upsert")
            envelope = seal_json(master_key, item["payload"], context, rng)
            record, action = self._stored(
                record_id, records.get(record_id), normalized_label, item["kind"], envelope, False,
            )
            records[record_id] = record
            summaries.append(public_summary(record))
            events.append((action, record_id, normalized_label, item["kind"]))
        save_records(self.path, records)
        for action, record_id, normalized_label, kind in events:
            self._audit(action, record_id, normalized_label, kind)
        return summaries

    def upsert_file_bytes(self, label: str, file_bytes: bytes, original_filename: str = "",
                          record_id: str = None, kind: str = FILE_RECORD_KIND) -> dict:
        """Seal arbitrary raw bytes as a vault record, with NO assumption
        about what the bytes are: any extension, no extension, binary
        content that isn't valid text/JSON at all -- an executable, an
        archive, an image, a database file, anything. This is what makes
        this genuinely "any file, no matter what it is" rather than the
        JSON-object-only path `upsert()` provides: the content is sealed
        with crypto.envelope.seal_bytes (raw bytes in, raw bytes out) rather
        than seal_json, so nothing about the payload is ever parsed,
        decoded, or interpreted as JSON at any point in this round trip.

        `kind` defaults to FILE_RECORD_KIND ("file") for a genuinely
        standalone file, but callers that are storing an internal PIECE of
        a larger construct -- e.g. BulkFileService's chunked bundle
        chunks -- should pass a distinct kind (BUNDLE_CHUNK_KIND) so those
        internal records can be told apart from a real standalone
        single-file record later.

        `original_filename` is stored in the clear as a normal, non-secret
        field on the record (vault record shells -- label, kind, timestamps
        -- are already readable by design; see vault/README.md's "What is
        readable while locked" section). A SHA-256 of the ORIGINAL
        plaintext bytes is also stored in the clear, purely so a caller can
        verify integrity after a future decrypt without needing to unlock
        the vault just to check "does this look like the same file" --
        this is an integrity fingerprint only, not a secret, exactly the
        same non-secret role common.hashing.sha256_bytes already plays
        everywhere else in this codebase.
        """
        if not isinstance(file_bytes, (bytes, bytearray)):
            raise VaultServiceError("file_bytes must be bytes.")
        master_key = self._require_unlocked()
        normalized_label = normalize_label(label)
        records = load_records(self.path)
        if record_id is None:
            record_id = new_record_id()
            while record_id in records:
                record_id = new_record_id()
        else:
            validate_record_id(record_id)
        context = record_context(record_id, kind, normalized_label)
        rng = new_generator("vault-upsert-file")
        envelope = seal_bytes(master_key, bytes(file_bytes), context, rng)
        record, action = self._stored(
            record_id, records.get(record_id), normalized_label, kind, envelope, True,
        )
        record["original_filename"] = original_filename
        record["file_size_bytes"] = len(file_bytes)
        record["file_sha256"] = sha256_bytes(bytes(file_bytes))
        records[record_id] = record
        save_records(self.path, records)
        self._audit(action, record_id, normalized_label, kind)
        # public_summary() only returns the fields every vault record kind
        # shares (record_id/label/kind/timestamps); the file-specific
        # plaintext metadata is merged in here so a caller can immediately
        # see the original filename/size/hash without a second lookup.
        return {
            **public_summary(record),
            "original_filename": record["original_filename"],
            "file_size_bytes": record["file_size_bytes"],
            "file_sha256": record["file_sha256"],
        }

    def upsert_file(self, path, label: str = None, record_id: str = None, kind: str = FILE_RECORD_KIND) -> dict:
        """Convenience wrapper around upsert_file_bytes(): reads a real file
        from disk (any name, any extension, or no extension at all -- the
        file's own name is never inspected to decide how to handle it) and
        seals its exact raw bytes. `label` defaults to the file's own name
        if not supplied.
        """
        resolved = Path(path)
        if not resolved.is_file():
            raise VaultServiceError(f"no file found at {resolved}.")
        file_bytes = resolved.read_bytes()
        return self.upsert_file_bytes(
            label or resolved.name, file_bytes, original_filename=resolved.name, record_id=record_id, kind=kind,
        )

    def get_file_bytes(self, record_id: str) -> bytes:
        """Open a file record, returning the exact original bytes -- the
        precise inverse of upsert_file_bytes(). Uses open_bytes (never
        open_json), so the result is never parsed or decoded as anything;
        whatever bytes were sealed are exactly the bytes returned, byte for
        byte, regardless of what they actually represent.
        """
        master_key = self._require_unlocked()
        records = load_records(self.path)
        record = records.get(record_id)
        if record is None:
            raise VaultServiceError(f"no record found for {record_id!r}.")
        record = validate_record(record)
        context = record_context(record_id, record["kind"], record["label"])
        try:
            return open_bytes(master_key, record["payload"], context)
        except Bsr2IntegrationError as exc:
            raise VaultServiceError(f"record {record_id!r} failed to authenticate: {exc}") from exc

    def get_file(self, record_id: str, output_path) -> Path:
        """Decrypt a file record straight to disk at `output_path`. Returns
        the resolved output path. The exact original bytes are written --
        no assumption is made about what extension `output_path` should
        have; that is entirely up to the caller.
        """
        file_bytes = self.get_file_bytes(record_id)
        resolved_output = Path(output_path)
        # Fix (2026-12-25, LTS-2028-1.3-SEC-9): the decrypted file was written
        # with write_bytes(), so it got the umask default (0o644 under a
        # common umask, readable by every local user) and an interruption
        # left a partial file. It is now written atomically and owner-only.
        atomic_write_bytes(resolved_output, file_bytes, file_mode=SENSITIVE_FILE_MODE)
        return resolved_output

    def delete(self, record_id: str) -> bool:
        records = load_records(self.path)
        record = records.pop(record_id, None)
        if record is None:
            return False
        save_records(self.path, records)
        self._audit("deleted", record_id, record.get("label", ""), record.get("kind", ""))
        return True

    def delete_records(self, record_ids) -> list:
        """Delete every listed record that exists, in one write of the vault
        file, and return the ids that were deleted. An id that is not in the
        vault is skipped. Used by BulkFileService to remove a bundle's chunk
        records together (LTS-2028-1.3-COR-19, KI-011): one write instead of one
        per chunk, so a large bundle does not rewrite the whole vault file once
        for each of its chunks.
        """
        records = load_records(self.path)
        removed = []
        for record_id in record_ids:
            record = records.pop(record_id, None)
            if record is not None:
                removed.append((record_id, record))
        if not removed:
            return []
        save_records(self.path, records)
        for record_id, record in removed:
            self._audit("deleted", record_id, record.get("label", ""), record.get("kind", ""))
        return [record_id for record_id, _record in removed]

    def get(self, record_id: str) -> dict:
        master_key = self._require_unlocked()
        records = load_records(self.path)
        record = records.get(record_id)
        if record is None:
            raise VaultServiceError(f"no record found for {record_id!r}.")
        record = validate_record(record)
        context = record_context(record_id, record["kind"], record["label"])
        try:
            return open_json(master_key, record["payload"], context)
        except Bsr2IntegrationError as exc:
            raise VaultServiceError(f"record {record_id!r} failed to authenticate: {exc}") from exc

    def get_summary(self, record_id: str) -> dict:
        records = load_records(self.path)
        record = records.get(record_id)
        if record is None:
            raise VaultServiceError(f"no record found for {record_id!r}.")
        return public_summary(validate_record(record))

    def list_records(self) -> list:
        records = load_records(self.path)
        summaries = [public_summary(validate_record(record)) for record in records.values()]
        return sorted(summaries, key=lambda summary: (summary["label"], summary["record_id"]))

    def find_by_label(self, label: str) -> list:
        target = normalize_label(label)
        return [summary for summary in self.list_records() if summary["label"] == target]

    def change_passphrase(self, new_passphrase: str) -> None:
        if self._keyring is None:
            raise VaultServiceError("unlock the vault before changing its passphrase.")
        self._keyring.change_passphrase(new_passphrase)
        save_keyring(self.path, self._keyring)

    def rotate_recovery_code(self) -> str:
        if self._keyring is None:
            raise VaultServiceError("unlock the vault before rotating its recovery code.")
        new_code = self._keyring.rotate_recovery_code()
        save_keyring(self.path, self._keyring)
        return new_code
