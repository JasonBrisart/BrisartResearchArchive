"""
File: biometrics/tests/test_bundle_restore.py

Purpose
-------
Tests for how the Biometrics tool writes decrypted attachments to disk:
restore_paths() restores a single large file stored as a bundle (not a ZIP
archive) as one file instead of failing, refuses to replace an existing file,
and extract_attachment_to_file() writes owner-only.

Communication / relationships
-----------------------------
Verifies: biometrics/engine/bulk_attachments.py,
biometrics/engine/attachments.py.
Uses biometrics/identity/identity_record.py for an in-memory record and a
random master key, so no keyring is needed.
Standard library: os, secrets, stat, tempfile, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Bundles use 256-byte chunks so several chunks are sealed quickly.

Edge cases
----------
- The mode check is skipped on Windows.

Known limitations
-----------------
- The desktop Extract action is not driven; it calls the same restore_paths().

Examples
--------
::

    python -m unittest biometrics.tests.test_bundle_restore -v
"""

import os
import secrets
import stat
import tempfile
import unittest
from pathlib import Path

from biometrics.engine import attachments, bulk_attachments
from biometrics.engine.bulk_attachments import BulkAttachmentError
from biometrics.identity.identity_record import new_record


class BundleRestoreTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.master_key = secrets.token_bytes(32)
        self.record = new_record("alice", "Alice Example", "device-binding-placeholder")
        self.chunk = 256

    def tearDown(self):
        self._tmp.cleanup()

    def test_a_single_file_bundle_restores_as_one_file(self):
        data = bytes(range(256)) * 3
        record = bulk_attachments.attach_large_bytes(
            self.record, "scan.bin", data, self.master_key, chunk_bytes=self.chunk)
        result = bulk_attachments.restore_paths(record, "scan.bin", self.master_key, self.tmp / "out")
        self.assertEqual(result["files_restored"], 1)
        self.assertEqual((self.tmp / "out" / "scan.bin").read_bytes(), data)

    def test_a_restore_does_not_replace_an_existing_file(self):
        record = bulk_attachments.attach_large_bytes(
            self.record, "scan.bin", b"bundled", self.master_key, chunk_bytes=self.chunk)
        (self.tmp / "scan.bin").write_bytes(b"mine")
        with self.assertRaises(BulkAttachmentError):
            bulk_attachments.restore_paths(record, "scan.bin", self.master_key, self.tmp)
        self.assertEqual((self.tmp / "scan.bin").read_bytes(), b"mine")

    def test_names_differing_only_in_case_are_both_kept(self):
        used = set()
        self.assertEqual(bulk_attachments._unique_arcname("A.txt", used), "A.txt")
        self.assertEqual(bulk_attachments._unique_arcname("a.txt", used), "a (2).txt")

    @unittest.skipIf(os.name == "nt", "POSIX modes do not apply on Windows")
    def test_an_extracted_attachment_is_owner_only(self):
        record = attachments.attach_bytes(self.record, "note.txt", b"secret", self.master_key)
        out = self.tmp / "note.txt"
        old = os.umask(0o022)
        try:
            attachments.extract_attachment_to_file(record, "note.txt", self.master_key, out)
        finally:
            os.umask(old)
        self.assertEqual(out.read_bytes(), b"secret")
        self.assertEqual(stat.S_IMODE(out.stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
