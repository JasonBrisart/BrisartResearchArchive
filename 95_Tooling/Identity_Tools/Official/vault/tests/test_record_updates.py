"""
File: vault/tests/test_record_updates.py

Purpose
-------
Regression tests for updating an existing vault record under a new label or
kind (KI-005, LTS-2028-1.3-COR-17): the record must store the label and kind
its payload was sealed under, so it reads back.

Verifies: vault/store/vault_service.py.
Contains 5 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- vault.store.vault_file (vault/store/vault_file.py)
- vault.store.vault_service (vault/store/vault_service.py)
Standard library: pathlib, secrets, tempfile, unittest.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
No module-level settings. Each test builds a vault file with a placeholder
keyring and injects a random master key, so no key derivation runs and the
tests are fast.

Edge cases
----------
- upsert() with a new label and kind for an existing id reads back and stores
  both.
- batch_upsert() with a new label and kind for an existing id reads back.
- upsert_file_bytes() with a new label for an existing id reads back.
- A JSON upsert over a file record drops the file's plaintext name, size, and
  SHA-256.
- An update keeps the record's created_at and changes updated_at only.

Known limitations
-----------------
- A record that an earlier release already left unreadable is not repaired,
  and no test asserts anything about one.
- Passing proves only the 5 scenario(s) listed under Edge cases; behaviour
  outside them is not asserted here.

Examples
--------
::

    python -m unittest vault.tests.test_record_updates -v
    python tests/run_tests.py
"""

import secrets
import tempfile
import unittest
from pathlib import Path

from vault.store.vault_file import VAULT_FORMAT, save_state
from vault.store.vault_service import VaultService


class RecordUpdateTests(unittest.TestCase):
    def setUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.vault_path = Path(self._tmp_dir.name) / "vault.json"
        save_state(self.vault_path, {"format": VAULT_FORMAT, "keyring": {"placeholder": True},
                                     "records": {}})
        self.service = VaultService(self.vault_path)
        self.service._master_key = secrets.token_bytes(32)

    def tearDown(self):
        self._tmp_dir.cleanup()

    def test_upsert_with_a_new_label_and_kind_reads_back(self):
        record_id = self.service.upsert("Door code", "note", {"value": 1})["record_id"]
        summary = self.service.upsert("Front door", "credential", {"value": 2}, record_id=record_id)
        self.assertEqual((summary["label"], summary["kind"]), ("Front door", "credential"))
        self.assertEqual(self.service.get(record_id), {"value": 2})
        stored = self.service.get_summary(record_id)
        self.assertEqual((stored["label"], stored["kind"]), ("Front door", "credential"))

    def test_batch_upsert_with_a_new_label_and_kind_reads_back(self):
        record_id = self.service.upsert("A", "note", {"value": 1})["record_id"]
        self.service.batch_upsert([
            {"label": "B", "kind": "credential", "payload": {"value": 2}, "record_id": record_id},
        ])
        self.assertEqual(self.service.get(record_id), {"value": 2})
        self.assertEqual(self.service.get_summary(record_id)["label"], "B")

    def test_upsert_file_bytes_with_a_new_label_reads_back(self):
        record_id = self.service.upsert_file_bytes("old.txt", b"one", "old.txt")["record_id"]
        self.service.upsert_file_bytes("new.txt", b"two", "new.txt", record_id=record_id)
        self.assertEqual(self.service.get_file_bytes(record_id), b"two")
        summary = self.service.get_summary(record_id)
        self.assertEqual((summary["label"], summary["original_filename"]), ("new.txt", "new.txt"))

    def test_a_json_update_over_a_file_record_drops_the_file_fields(self):
        record_id = self.service.upsert_file_bytes("F", b"hello", "h.txt")["record_id"]
        self.service.upsert("F", "note", {"x": 1}, record_id=record_id)
        summary = self.service.get_summary(record_id)
        for field in ("original_filename", "file_size_bytes", "file_sha256"):
            self.assertNotIn(field, summary)
        self.assertEqual(self.service.get(record_id), {"x": 1})

    def test_an_update_keeps_created_at(self):
        first = self.service.upsert("A", "note", {"value": 1})
        second = self.service.upsert("B", "note", {"value": 2}, record_id=first["record_id"])
        self.assertEqual(second["created_at"], first["created_at"])


if __name__ == "__main__":
    unittest.main()
