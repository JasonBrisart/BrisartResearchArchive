"""
File: biometrics/tests/test_attachment_cleanup.py

Purpose
-------
Regression tests for Biometrics bulk attachments: stale chunks after a
replacement or removal (KI-012, LTS-2028-1.3-COR-20), which attachment names
the desktop list shows (KI-007, LTS-2028-1.3-COR-18), and path bundles built
and restored without a plaintext ZIP in the system temporary folder
(LTS-2028-1.3-SEC-8).

Verifies: biometrics/engine/bulk_attachments.py.
Contains 7 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.attachments (biometrics/engine/attachments.py)
- biometrics.engine.bulk_attachments (biometrics/engine/bulk_attachments.py)
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
Standard library: pathlib, secrets, tempfile, unittest, unittest.mock.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
No module-level settings. Each test uses a fresh in-memory identity record, a
random master key, and 256-byte chunks.

Edge cases
----------
- Replacing a 4-chunk bundle with a 1-chunk bundle leaves only doc.chunk0 and
  doc.manifest, and the new content restores.
- Removing a bundle also removes <name>.chunkN left by an earlier release.
- Removing or replacing bundle "doc" leaves "doc.chunked.txt", another
  bundle's chunks, and "doc.chunk1.txt" in place.
- The visible list shows a plain name containing ".chunk".
- The visible list hides <bundle>.chunkN only when <bundle>.manifest exists.
- The visible list shows a bundle by its name.
- attach_paths() and restore_paths() never call tempfile.mkdtemp or
  tempfile.mkstemp.

Known limitations
-----------------
- The desktop list itself (gui/tabs/tab_biometrics.py) needs a display and is
  not run here; it calls visible_attachment_names(), which is.
- Passing proves only the 7 scenario(s) listed under Edge cases; behaviour
  outside them is not asserted here.

Examples
--------
::

    python -m unittest biometrics.tests.test_attachment_cleanup -v
    python tests/run_tests.py
"""

import secrets
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics.engine import bulk_attachments
from biometrics.engine.attachments import attach_bytes
from biometrics.identity.identity_record import new_record


class AttachmentCleanupTests(unittest.TestCase):
    def setUp(self):
        self.master_key = secrets.token_bytes(32)
        self.record = new_record("alice", "Alice Example", "device-binding-placeholder")

    def _names(self, record):
        return sorted(record.get("attachments", {}))

    def _attach(self, record, name, data):
        return bulk_attachments.attach_large_bytes(record, name, data, self.master_key, chunk_bytes=256)

    def test_replacing_with_a_smaller_bundle_leaves_no_stale_chunks(self):
        record = self._attach(self.record, "doc", secrets.token_bytes(1024))
        self.assertEqual(len(self._names(record)), 5)
        record = self._attach(record, "doc", b"tiny")
        self.assertEqual(self._names(record), ["doc.chunk0", "doc.manifest"])
        self.assertEqual(bulk_attachments.restore_large_bytes(record, "doc", self.master_key), b"tiny")

    def test_removing_a_bundle_removes_chunks_left_by_an_earlier_release(self):
        record = self._attach(self.record, "doc", b"tiny")
        # what a pre-fix replacement left behind: chunks the manifest no longer lists
        record = attach_bytes(record, "doc.chunk1", b"old", self.master_key)
        record = attach_bytes(record, "doc.chunk2", b"old", self.master_key)
        record = bulk_attachments.remove_bulk_attachment(record, "doc", self.master_key)
        self.assertEqual(self._names(record), [])

    def test_other_names_are_left_in_place(self):
        record = attach_bytes(self.record, "doc.chunked.txt", b"keep", self.master_key)
        record = attach_bytes(record, "doc.chunk1.txt", b"keep", self.master_key)
        record = self._attach(record, "doc.chunked", secrets.token_bytes(300))
        record = self._attach(record, "doc", secrets.token_bytes(600))
        record = self._attach(record, "doc", b"tiny")
        record = bulk_attachments.remove_bulk_attachment(record, "doc", self.master_key)
        self.assertEqual(self._names(record), [
            "doc.chunk1.txt", "doc.chunked.chunk0", "doc.chunked.chunk1",
            "doc.chunked.manifest", "doc.chunked.txt",
        ])

    def test_the_visible_list_shows_a_plain_name_containing_chunk(self):
        self.assertEqual(bulk_attachments.visible_attachment_names(
            ["notes.chunked.txt", "a.chunk", "x.chunk7"]), ["notes.chunked.txt", "a.chunk", "x.chunk7"])

    def test_the_visible_list_hides_chunks_only_of_a_bundle_with_a_manifest(self):
        names = ["doc.chunk0", "doc.chunk1", "doc.manifest", "lone.chunk0"]
        self.assertEqual(bulk_attachments.visible_attachment_names(names), ["doc", "lone.chunk0"])

    def test_the_visible_list_shows_a_bundle_by_its_name(self):
        record = self._attach(self.record, "scan", secrets.token_bytes(600))
        self.assertEqual(bulk_attachments.visible_attachment_names(record["attachments"]), ["scan"])

    def test_path_bundles_never_use_the_temporary_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            source.mkdir()
            (source / "a.txt").write_bytes(b"alpha")
            with mock.patch.object(tempfile, "mkdtemp", wraps=tempfile.mkdtemp) as mkdtemp, \
                    mock.patch.object(tempfile, "mkstemp", wraps=tempfile.mkstemp) as mkstemp:
                record, _report = bulk_attachments.attach_paths(
                    self.record, "bundle", [source], self.master_key, chunk_bytes=256)
                bulk_attachments.restore_paths(record, "bundle", self.master_key, Path(tmp) / "out")
            self.assertEqual((mkdtemp.call_count, mkstemp.call_count), (0, 0))
            self.assertEqual((Path(tmp) / "out" / "source" / "a.txt").read_bytes(), b"alpha")


if __name__ == "__main__":
    unittest.main()
