"""
File: tests/test_files.py

Purpose
-------
Verify the shared helpers in engine/files.py: safe_join refuses every path that could leave a folder,
  hashing reports the bytes it really read, atomic writes never leave half a file, and link
  detection sees symbolic links.

Communication / relationships
-----------------------------
Imports engine/files.py and tests/support.py. Run by unittest discovery and by pytest in the
  workflow .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
None.

Edge cases
----------
A failed atomic write must leave the old file intact and no temporary file behind; backslash
  separators (Windows manifests) must be accepted; every traversal and absolute form must be
  rejected.

Known limitations
-----------------
The Windows junction case of is_link cannot be exercised on other systems.

Examples
--------
    python -m unittest tests.test_files
"""

import hashlib
import os
import unittest
from pathlib import Path
from unittest import mock

from support import TempDirTestCase, symlink_skip

from engine import files


class SafeJoinTests(unittest.TestCase):
    root = Path("/data/project")

    def test_plain_relative_paths_are_joined(self):
        for text, expected in (
            ("a.txt", "a.txt"),
            ("docs/b.txt", "docs/b.txt"),
            ("docs\\b.txt", "docs/b.txt"),
            ("./a.txt", "a.txt"),
            ("a//b", "a/b"),
        ):
            with self.subTest(text=text):
                self.assertEqual(files.safe_join(self.root, text), self.root / expected)

    def test_anything_that_could_leave_the_folder_is_refused(self):
        for text in (
            "",
            "..",
            "../x",
            "a/../../x",
            "a/..",
            "/etc/passwd",
            "\\windows\\system32",
            "C:/x",
            "C:\\x",
            "c:x",
            "a\x00b",
            "..\\..\\x",
        ):
            with self.subTest(text=text):
                self.assertIsNone(files.safe_join(self.root, text))

    def test_non_text_is_refused(self):
        for value in (None, 5, b"a"):
            self.assertIsNone(files.safe_join(self.root, value))

    def test_normalize_relative_uses_forward_slashes(self):
        self.assertEqual(files.normalize_relative("a\\b\\c.txt"), "a/b/c.txt")
        self.assertEqual(files.normalize_relative("/a/b/"), "a/b")


class HashAndWriteTests(TempDirTestCase):
    def test_sha256_reports_digest_and_bytes_read(self):
        path = self.base / "f.bin"
        data = os.urandom(3 * 1024 * 1024 + 17)
        path.write_bytes(data)
        digest, size = files.sha256_file(path)
        self.assertEqual(digest, hashlib.sha256(data).hexdigest())
        self.assertEqual(size, len(data))

    def test_sha256_of_empty_file(self):
        path = self.base / "empty"
        path.write_bytes(b"")
        self.assertEqual(files.sha256_file(path), (hashlib.sha256(b"").hexdigest(), 0))

    def test_sha256_raises_oserror_for_a_missing_file(self):
        with self.assertRaises(OSError):
            files.sha256_file(self.base / "missing")

    def test_atomic_write_replaces_content(self):
        path = self.base / "out" / "x.txt"
        files.write_text_atomic(path, "one")
        files.write_text_atomic(path, "two")
        self.assertEqual(path.read_text(), "two")
        self.assertEqual([p.name for p in path.parent.iterdir()], ["x.txt"])

    def test_failed_atomic_write_keeps_old_file_and_leaves_no_temp_file(self):
        path = self.base / "x.txt"
        files.write_text_atomic(path, "original")
        with mock.patch("engine.files.os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                files.write_text_atomic(path, "new")
        self.assertEqual(path.read_text(), "original")
        self.assertEqual([p.name for p in self.base.iterdir()], ["x.txt"])

    def test_write_json_atomic_round_trips(self):
        path = self.base / "x.json"
        files.write_json_atomic(path, {"a": [1, 2], "b": "é"})
        import json
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"a": [1, 2], "b": "é"})

    def test_timestamp_has_offset(self):
        self.assertRegex(files.timestamp_now(), r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}$")


class LinkTests(TempDirTestCase):
    def test_symlink_is_a_link_and_plain_file_is_not(self):
        symlink_skip(self, self.base)
        target = self.base / "t.txt"
        target.write_text("x")
        link = self.base / "l.txt"
        os.symlink(target, link)
        self.assertTrue(files.is_link(link))
        self.assertFalse(files.is_link(target))
        self.assertFalse(files.is_link(self.base / "missing"))


if __name__ == "__main__":
    unittest.main()
