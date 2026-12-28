"""
File: common/tests/test_bundle_extract.py

Purpose
-------
Tests for common/bundle_extract.py and atomic_write_bytes() in
common/atomic_io.py: a restore never replaces an existing file, never writes
through a link, leaves nothing behind when it fails, refuses unsafe entry
names, and writes owner-only files; a decrypted single file is written
atomically and owner-only.

Communication / relationships
-----------------------------
Verifies: common/bundle_extract.py, common/atomic_io.py.
Standard library: io, os, stat, tempfile, unittest, unittest.mock, zipfile.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
None. Archives are built in memory for each test.

Edge cases
----------
- Mode checks are skipped on Windows, where POSIX modes do not apply.
- The link test is skipped where the platform or account cannot create
  symbolic links.

Known limitations
-----------------
- The race between the link check and the write is not exercised.

Examples
--------
::

    python -m unittest common.tests.test_bundle_extract -v
"""

import io
import os
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from common import bundle_extract
from common.atomic_io import SENSITIVE_FILE_MODE, atomic_write_bytes
from common.bundle_extract import BundleExtractError, extract_archive, write_single_file


def _archive(entries: dict) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in entries.items():
            archive.writestr(name, data)
    return buffer.getvalue()


def _mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


class ExtractArchiveTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name) / "out"

    def tearDown(self):
        self._tmp.cleanup()

    def test_restores_the_tree(self):
        result = extract_archive(_archive({"src/a.txt": b"A", "src/sub/b.txt": b"B"}), self.out)
        self.assertEqual(result["files_restored"], 2)
        self.assertEqual((self.out / "src" / "a.txt").read_bytes(), b"A")
        self.assertEqual((self.out / "src" / "sub" / "b.txt").read_bytes(), b"B")

    def test_an_existing_file_is_not_replaced_and_nothing_is_written(self):
        (self.out / "src").mkdir(parents=True)
        (self.out / "src" / "b.txt").write_bytes(b"mine")
        with self.assertRaises(BundleExtractError) as caught:
            extract_archive(_archive({"src/a.txt": b"A", "src/b.txt": b"B"}), self.out)
        self.assertIn("already exist", str(caught.exception))
        self.assertEqual((self.out / "src" / "b.txt").read_bytes(), b"mine")
        self.assertFalse((self.out / "src" / "a.txt").exists())

    def test_a_failure_partway_removes_what_was_written(self):
        real_fdopen = os.fdopen
        calls = {"n": 0}

        def failing_fdopen(descriptor, *args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 2:
                os.close(descriptor)
                raise OSError("disk full")
            return real_fdopen(descriptor, *args, **kwargs)

        with mock.patch.object(bundle_extract.os, "fdopen", failing_fdopen):
            with self.assertRaises(BundleExtractError):
                extract_archive(_archive({"new/a.txt": b"A", "new/b.txt": b"B"}), self.out)
        self.assertFalse((self.out / "new").exists())
        self.assertTrue(self.out.is_dir())

    def test_unsafe_names_are_refused(self):
        for name in ("../escape.txt", "/abs.txt", "C:/drive.txt", "a/../../b.txt"):
            with self.subTest(name=name), self.assertRaises(BundleExtractError):
                extract_archive(_archive({name: b"x"}), self.out)

    def test_a_link_inside_the_output_folder_is_not_written_through(self):
        outside = Path(self._tmp.name) / "outside"
        outside.mkdir()
        self.out.mkdir()
        try:
            os.symlink(outside, self.out / "src", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symbolic links are not available here")
        with self.assertRaises(BundleExtractError) as caught:
            extract_archive(_archive({"src/a.txt": b"A"}), self.out)
        self.assertIn("link", str(caught.exception))
        self.assertEqual(list(outside.iterdir()), [])

    def test_bytes_that_are_not_an_archive_are_refused(self):
        with self.assertRaises(BundleExtractError):
            extract_archive(b"not a zip", self.out)

    def test_windows_unsafe_names_are_refused(self):
        for name in ("dir/a:stream", "NUL", "con.txt", "dir/COM1", "LPT9.log", "trailing.",
                     "space ", "a<b", 'q"x', "p|q", "wild*", "q?", "ctl\x01"):
            with self.subTest(name=name), self.assertRaises(BundleExtractError):
                bundle_extract._safe_parts(name, windows=True)

    def test_windows_rules_accept_ordinary_names(self):
        for name in ("docs/a.txt", "Report 2026.pdf", "my.file.tar.gz", "COMMON/readme",
                     "console.txt", "data/com10.txt", ".hidden"):
            with self.subTest(name=name):
                self.assertEqual(bundle_extract._safe_parts(name, windows=True),
                                 tuple(name.split("/")))

    def test_a_colon_is_allowed_off_windows_but_a_drive_prefix_never_is(self):
        self.assertEqual(bundle_extract._safe_parts("ab:c/d", windows=False), ("ab:c", "d"))
        for name in ("C:/x", "C:x", "z:\\y"):
            for windows in (False, True):
                with self.subTest(name=name, windows=windows), self.assertRaises(BundleExtractError):
                    bundle_extract._safe_parts(name, windows=windows)

    def test_a_restore_on_windows_refuses_the_whole_bundle_and_writes_nothing(self):
        data = _archive({"ok/a.txt": b"A", "ok/b:stream.txt": b"B"})
        with mock.patch.object(bundle_extract, "_IS_WINDOWS", True):
            with self.assertRaises(BundleExtractError):
                extract_archive(data, self.out)
            with self.assertRaises(BundleExtractError):
                write_single_file(b"x", self.out, "notes:v2.txt")
        self.assertFalse((self.out / "ok").exists())
        self.assertFalse((self.out / "notes:v2.txt").exists())

    @unittest.skipIf(os.name == "nt", "POSIX modes do not apply on Windows")
    def test_restored_files_are_owner_only(self):
        old = os.umask(0o022)
        try:
            extract_archive(_archive({"src/a.txt": b"A"}), self.out)
        finally:
            os.umask(old)
        self.assertEqual(_mode(self.out / "src" / "a.txt"), 0o600)
        self.assertEqual(_mode(self.out / "src"), 0o700)


class WriteSingleFileTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_writes_one_file_named_after_the_last_component(self):
        result = write_single_file(b"data", self.out, "nested/../big.bin")
        self.assertEqual(result["files_restored"], 1)
        self.assertEqual((self.out / "big.bin").read_bytes(), b"data")

    def test_refuses_an_existing_file(self):
        (self.out / "big.bin").write_bytes(b"mine")
        with self.assertRaises(BundleExtractError):
            write_single_file(b"data", self.out, "big.bin")
        self.assertEqual((self.out / "big.bin").read_bytes(), b"mine")


class AtomicWriteBytesTests(unittest.TestCase):
    def test_writes_exact_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "sub" / "out.bin"
            atomic_write_bytes(target, b"\x00\xffdata")
            self.assertEqual(target.read_bytes(), b"\x00\xffdata")
            self.assertEqual([p.name for p in target.parent.iterdir()], ["out.bin"])

    @unittest.skipIf(os.name == "nt", "POSIX modes do not apply on Windows")
    def test_requested_mode_applies_under_a_permissive_umask(self):
        old = os.umask(0o022)
        try:
            with tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / "out.bin"
                atomic_write_bytes(target, b"x", file_mode=SENSITIVE_FILE_MODE)
                self.assertEqual(_mode(target), 0o600)
        finally:
            os.umask(old)


if __name__ == "__main__":
    unittest.main()
