"""
File: tests/test_atomic_file.py

Purpose
-------
Hold the promise of brisart_security/atomic_file.py, which every output file
of the toolkit goes through: a file is written completely or not at all, an
old file survives any failure, nothing is overwritten unless asked, and the
data reaches the disk before the new file takes the old one's name.

Communication / relationships
-----------------------------
Imports brisart_security/atomic_file.py; writes only inside
``tempfile.TemporaryDirectory`` folders. The callers' own failure tests are in
tests/test_keys_and_cli.py (key files) and tests/test_archive.py.

Settings / parameters
---------------------
None.

Edge cases
----------
The durability test records the order of ``os.fsync`` and ``os.replace``
calls: losing power between a rename and the data reaching the disk is the
failure being prevented, and no test can pull the plug.

Known limitations
-----------------
Does not test what a real power loss does; that depends on the file system.

Examples
--------
    python -m unittest discover -s tests -p test_atomic_file.py -v
"""
import os
import tempfile
import unittest
from unittest.mock import patch

from brisart_security import atomic_file
from brisart_security.atomic_file import atomic_writer, write_atomically


class Refused(Exception):
    pass


class AtomicFileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.path = os.path.join(self.root, "out.bin")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def read(self) -> bytes:
        with open(self.path, "rb") as handle:
            return handle.read()

    def test_writes_and_refuses_to_overwrite_unless_asked(self) -> None:
        write_atomically(self.path, b"first", overwrite=False)
        with self.assertRaises(Refused):
            write_atomically(self.path, b"second", overwrite=False, refusal=Refused)
        self.assertEqual(self.read(), b"first")
        write_atomically(self.path, b"second", overwrite=True)
        self.assertEqual(self.read(), b"second")
        self.assertEqual(os.listdir(self.root), ["out.bin"])

    def test_a_failure_part_way_leaves_the_old_file_and_no_temporary(self) -> None:
        write_atomically(self.path, b"old", overwrite=False)
        with self.assertRaises(RuntimeError):
            with atomic_writer(self.path, overwrite=True) as handle:
                handle.write(b"half of the new")
                raise RuntimeError("interrupted")
        self.assertEqual(self.read(), b"old")
        self.assertEqual(os.listdir(self.root), ["out.bin"])
        with self.assertRaises(RuntimeError):
            with atomic_writer(os.path.join(self.root, "new.bin"), overwrite=False) as handle:
                raise RuntimeError("interrupted")
        self.assertEqual(os.listdir(self.root), ["out.bin"])

    def test_a_directory_is_never_replaced(self) -> None:
        os.makedirs(self.path)
        with self.assertRaises(Refused):
            write_atomically(self.path, b"x", overwrite=True, refusal=Refused)
        self.assertTrue(os.path.isdir(self.path))

    def test_data_reaches_the_disk_before_the_rename(self) -> None:
        # Regression (0.5.0): the command line renamed outputs into place without
        # fsync, so a power loss could leave an empty file under the final name.
        calls = []
        real_fsync, real_replace = os.fsync, os.replace
        with patch.object(atomic_file.os, "fsync", side_effect=lambda fd: (calls.append("fsync"), real_fsync(fd))[1]), \
                patch.object(atomic_file.os, "replace", side_effect=lambda a, b: (calls.append("replace"), real_replace(a, b))[1]):
            write_atomically(self.path, b"data", overwrite=False)
        self.assertEqual(calls, ["fsync", "replace"])
        self.assertEqual(self.read(), b"data")

    @unittest.skipUnless(os.name == "posix", "permission bits are POSIX")
    def test_new_files_are_private(self) -> None:
        write_atomically(self.path, b"secret", overwrite=False)
        self.assertEqual(os.stat(self.path).st_mode & 0o077, 0)


if __name__ == "__main__":
    unittest.main()
