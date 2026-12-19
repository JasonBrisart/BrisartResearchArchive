"""
File: vault/tests/test_bundle_cleanup.py

Purpose
-------
Regression tests for removing a Vault bulk bundle's chunk records when the
bundle is replaced or deleted (KI-011, LTS-2028-1.3-COR-19), and for building
and restoring a path bundle without a plaintext ZIP in the system temporary
folder (LTS-2028-1.3-SEC-8).

Verifies: vault/store/bulk_file_service.py, vault/store/vault_service.py,
vault/app.py (command_delete).
Contains 7 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- vault.app (vault/app.py)
- vault.store.bulk_file_service (vault/store/bulk_file_service.py)
- vault.store.vault_file (vault/store/vault_file.py)
- vault.store.vault_service (vault/store/vault_service.py)
Standard library: argparse, pathlib, secrets, tempfile, unittest,
unittest.mock.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
No module-level settings. Each test builds a vault file with a placeholder
keyring, injects a random master key, and uses 256-byte chunks, so the
multi-chunk paths run in a few seconds.

Edge cases
----------
- Replacing a 3-chunk bundle with a 1-chunk bundle leaves 1 chunk and the
  manifest, and the new content restores.
- delete_bundle() removes every chunk record and the manifest.
- delete_bundle() refuses a record that is not a bundle manifest.
- delete_bundle() never deletes a listed record that is not a bundle chunk.
- delete_records() writes the vault once and skips missing ids.
- `vault delete` on a manifest unlocks and deletes the whole bundle.
- upsert_paths() and restore_paths() never call tempfile.mkdtemp or
  tempfile.mkstemp.

Known limitations
-----------------
- Chunk records left behind by an earlier release are not found by these
  operations and are not asserted on (KI-015).
- Passing proves only the 7 scenario(s) listed under Edge cases; behaviour
  outside them is not asserted here.

Examples
--------
::

    python -m unittest vault.tests.test_bundle_cleanup -v
    python tests/run_tests.py
"""

import argparse
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from vault import app as vault_app
from vault.store.bulk_file_service import (
    BUNDLE_CHUNK_KIND, BUNDLE_MANIFEST_KIND, BulkFileService, BulkFileServiceError,
)
from vault.store.vault_file import VAULT_FORMAT, load_records, save_state
from vault.store import vault_service
from vault.store.vault_service import VaultService


class BundleCleanupTests(unittest.TestCase):
    def setUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp_dir.name)
        self.vault_path = self.tmp_path / "vault.json"
        save_state(self.vault_path, {"format": VAULT_FORMAT, "keyring": {"placeholder": True},
                                     "records": {}})
        self.service = VaultService(self.vault_path)
        self.service._master_key = secrets.token_bytes(32)
        self.bulk = BulkFileService(self.service, chunk_bytes=256)

    def tearDown(self):
        self._tmp_dir.cleanup()

    def _kinds(self):
        return sorted(record["kind"] for record in load_records(self.vault_path).values())

    def test_replacing_a_bundle_removes_its_old_chunks(self):
        summary = self.bulk.upsert_large_bytes("big", secrets.token_bytes(768))
        self.assertEqual(self._kinds(), [BUNDLE_CHUNK_KIND] * 3 + [BUNDLE_MANIFEST_KIND])
        self.bulk.upsert_large_bytes("big", b"tiny", record_id=summary["record_id"])
        self.assertEqual(self._kinds(), [BUNDLE_CHUNK_KIND, BUNDLE_MANIFEST_KIND])
        self.assertEqual(self.bulk.restore_bytes(summary["record_id"]), b"tiny")

    def test_delete_bundle_removes_every_chunk_and_the_manifest(self):
        summary = self.bulk.upsert_large_bytes("big", secrets.token_bytes(768))
        result = self.bulk.delete_bundle(summary["record_id"])
        self.assertEqual(result, {"manifest_deleted": True, "chunks_deleted": 3})
        self.assertEqual(load_records(self.vault_path), {})

    def test_delete_bundle_refuses_a_record_that_is_not_a_manifest(self):
        record_id = self.service.upsert("note", "note", {"v": 1})["record_id"]
        with self.assertRaises(BulkFileServiceError):
            self.bulk.delete_bundle(record_id)
        self.assertEqual(self._kinds(), ["note"])

    def test_delete_bundle_never_deletes_a_listed_record_that_is_not_a_chunk(self):
        note_id = self.service.upsert("keep me", "note", {"v": 1})["record_id"]
        manifest_id = self.service.upsert("forged", BUNDLE_MANIFEST_KIND, {
            "chunk_record_ids": [note_id], "chunk_count": 1,
            "total_size_bytes": 0, "whole_sha256": "",
        })["record_id"]
        result = self.bulk.delete_bundle(manifest_id)
        self.assertEqual(result["chunks_deleted"], 0)
        self.assertEqual(self.service.get(note_id), {"v": 1})

    def test_delete_records_writes_once_and_skips_missing_ids(self):
        ids = [self.service.upsert(f"n{i}", "note", {"v": i})["record_id"] for i in range(3)]
        with mock.patch.object(vault_service, "save_records",
                               wraps=vault_service.save_records) as save:
            removed = self.service.delete_records(ids[:2] + ["missing"])
        self.assertEqual(removed, ids[:2])
        self.assertEqual(save.call_count, 1)
        self.assertEqual(list(load_records(self.vault_path)), [ids[2]])

    def test_vault_delete_on_a_manifest_deletes_the_whole_bundle(self):
        summary = self.bulk.upsert_large_bytes("big", secrets.token_bytes(600))
        args = argparse.Namespace(vault=str(self.vault_path), record_id=summary["record_id"])
        unlocked = []
        with mock.patch.object(vault_app, "_open_service", return_value=self.service), \
                mock.patch.object(vault_app, "_unlock", side_effect=unlocked.append), \
                mock.patch("builtins.print"):
            self.assertEqual(vault_app.command_delete(args), 0)
        self.assertEqual(unlocked, [self.service])
        self.assertEqual(load_records(self.vault_path), {})

    def test_path_bundles_create_nothing_in_the_temporary_folder(self):
        source = self.tmp_path / "source"
        source.mkdir()
        (source / "a.txt").write_bytes(b"alpha")
        # Every temporary file or folder the standard library makes goes
        # through mkstemp or mkdtemp; neither may be called.
        with mock.patch.object(tempfile, "mkdtemp", wraps=tempfile.mkdtemp) as mkdtemp, \
                mock.patch.object(tempfile, "mkstemp", wraps=tempfile.mkstemp) as mkstemp:
            summary = self.bulk.upsert_paths([source], "bundle")
            report = self.bulk.restore_paths(summary["record_id"], self.tmp_path / "out")
        self.assertEqual((mkdtemp.call_count, mkstemp.call_count), (0, 0))
        self.assertEqual(report["files_restored"], 1)
        self.assertEqual((self.tmp_path / "out" / "source" / "a.txt").read_bytes(), b"alpha")


if __name__ == "__main__":
    unittest.main()
