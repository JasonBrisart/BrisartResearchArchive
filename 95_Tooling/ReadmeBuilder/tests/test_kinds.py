"""
File: tests/test_kinds.py

Purpose
-------
Verify project/kinds.py names every file type it lists: each exact name, each name prefix, and each
  extension produces its own role, matching is case-insensitive, names win over extensions, and
  unknown files return "".

Communication / relationships
-----------------------------
Imports tests/support.py (for sys.path) and project/kinds.py. Run by
  `python -m unittest discover -s tests`.

Settings / parameters
---------------------
None; the tables in project/kinds.py are the test data, so a new entry is tested automatically.

Edge cases
----------
conftest.py and test_*.py check that names beat the .py extension.

Known limitations
-----------------
Checks names only; project/kinds.py does not read contents.

Examples
--------
    python -m unittest tests.test_kinds
"""

import unittest
from pathlib import PurePosixPath

import support  # noqa: F401  (puts the project root on sys.path)
from project.kinds import EXACT_NAMES, EXTENSION_ROLES, NAME_PREFIXES, file_role


class FileRoleTests(unittest.TestCase):
    def test_every_exact_name(self):
        for name, role in EXACT_NAMES.items():
            with self.subTest(name=name):
                self.assertEqual(file_role(PurePosixPath("sub") / name.upper()), role)

    def test_every_prefix(self):
        for prefix, role in NAME_PREFIXES:
            with self.subTest(prefix=prefix):
                self.assertEqual(file_role(PurePosixPath(prefix + "x.zzz")), role)

    def test_every_extension(self):
        for suffix, role in EXTENSION_ROLES.items():
            with self.subTest(suffix=suffix):
                self.assertEqual(file_role(PurePosixPath("data" + suffix.upper())), role)

    def test_names_beat_extensions_and_unknowns_are_blank(self):
        self.assertEqual(file_role(PurePosixPath("tests/conftest.py")), EXACT_NAMES["conftest.py"])
        self.assertEqual(file_role(PurePosixPath("test_store.py")), "Automated test module")
        self.assertEqual(file_role(PurePosixPath("archive.tar.gz")), "Gzip archive")
        self.assertEqual(file_role(PurePosixPath("mystery.qqq")), "")


if __name__ == "__main__":
    unittest.main()
