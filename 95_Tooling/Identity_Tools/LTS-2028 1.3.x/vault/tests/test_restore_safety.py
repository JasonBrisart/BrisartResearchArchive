"""
File: vault/tests/test_restore_safety.py

Purpose
-------
Tests for how the Vault writes decrypted data to disk: VaultService.get_file()
writes owner-only, BulkFileService.restore_paths() refuses to replace an
existing file and leaves it untouched, and two selected files whose names
differ only in letter case are both kept in a bundle.

Communication / relationships
-----------------------------
Verifies: vault/store/vault_service.py, vault/store/bulk_file_service.py.
Uses vault/store/vault_file.py to create an empty vault and injects a random
master key, as vault/tests/test_bulk_file_service.py does, so no key
derivation is paid.
Standard library: os, secrets, stat, tempfile, unittest, zipfile.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Bundles use 256-byte chunks to keep sealing fast.

Edge cases
----------
- The mode check is skipped on Windows.

Known limitations
-----------------
- The case-collision test checks the archive names; it does not run on a
  case-insensitive file system.

Examples
--------
::

    python -m unittest vault.tests.test_restore_safety -v
"""

import os
import secrets
import stat
import tempfile
import unittest
from pathlib import Path

from vault.store.bulk_file_service import BulkFileService, BulkFileServiceError, _unique_arcname
from vault.store.vault_file import VAULT_FORMAT, save_state
from vault.store.vault_service import VaultService


class RestoreSafetyTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        vault_path = self.tmp / "vault.json"
        save_state(vault_path, {"format": VAULT_FORMAT, "keyring": {"placeholder": True},
                                "records": {}})
        self.service = VaultService(vault_path)
        self.service._master_key = secrets.token_bytes(32)
        self.bulk = BulkFileService(self.service, chunk_bytes=256)

    def tearDown(self):
        self._tmp.cleanup()

    def test_restore_refuses_to_replace_an_existing_file(self):
        source = self.tmp / "src"
        source.mkdir()
        (source / "a.txt").write_text("bundled")
        summary = self.bulk.upsert_paths([source], "docs")
        out = self.tmp / "out"
        (out / "src").mkdir(parents=True)
        (out / "src" / "a.txt").write_text("mine")
        with self.assertRaises(BulkFileServiceError) as caught:
            self.bulk.restore_paths(summary["record_id"], out)
        self.assertIn("already exist", str(caught.exception))
        self.assertEqual((out / "src" / "a.txt").read_text(), "mine")

    def test_restore_into_an_empty_folder_still_works(self):
        source = self.tmp / "src"
        source.mkdir()
        (source / "a.txt").write_text("bundled")
        summary = self.bulk.upsert_paths([source], "docs")
        result = self.bulk.restore_paths(summary["record_id"], self.tmp / "out")
        self.assertEqual(result["files_restored"], 1)
        self.assertEqual((self.tmp / "out" / "src" / "a.txt").read_text(), "bundled")

    def test_names_differing_only_in_case_are_both_kept(self):
        used = set()
        self.assertEqual(_unique_arcname("Report.txt", used), "Report.txt")
        self.assertEqual(_unique_arcname("report.txt", used), "report (2).txt")

    @unittest.skipIf(os.name == "nt", "POSIX modes do not apply on Windows")
    def test_decrypted_file_is_owner_only(self):
        record = self.service.upsert_file_bytes("note", b"secret bytes", "note.txt")
        out = self.tmp / "note.txt"
        old = os.umask(0o022)
        try:
            self.service.get_file(record["record_id"], out)
        finally:
            os.umask(old)
        self.assertEqual(out.read_bytes(), b"secret bytes")
        self.assertEqual(stat.S_IMODE(out.stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
