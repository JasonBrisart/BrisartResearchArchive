"""
File: common/tests/test_atomic_io_permissions.py

Purpose
-------
Regression tests for LTS-2028-1.3-SEC-7: an atomic write that asks for
owner-only permissions creates its temporary file owner-only, before any byte
is written, and never writes through a file or link already at the temporary
name; identity records are stored owner-only.

Verifies: common/atomic_io.py, biometrics/identity/identity_store.py.
Contains 5 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- common.atomic_io (common/atomic_io.py)
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
- biometrics.identity.identity_store (biometrics/identity/identity_store.py)
Standard library: os, pathlib, stat, tempfile, unittest, unittest.mock.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
No module-level settings. The process umask is set to 0o022, the common
default, for each test and restored afterwards, so a widened file would be
0o644.

Edge cases
----------
- With SENSITIVE_FILE_MODE, the temporary file is already 0o600 when its data
  is written.
- With SENSITIVE_FILE_MODE, the finished file is 0o600.
- Without a mode, the finished file keeps the umask default (0o644).
- A link planted at the temporary name is not written through and the write
  fails with AtomicWriteError.
- IdentityStore.save() writes a record 0o600.
- Skips (rather than fails) when a prerequisite is missing: "POSIX permission
  bits are not enforced on Windows"

Known limitations
-----------------
- Permissions are POSIX-only; on Windows every test here is skipped.
- Passing proves only the 5 scenario(s) listed under Edge cases; behaviour
  outside them is not asserted here.

Examples
--------
::

    python -m unittest common.tests.test_atomic_io_permissions -v
    python tests/run_tests.py
"""

import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from common import atomic_io
from common.atomic_io import SENSITIVE_FILE_MODE, AtomicWriteError, atomic_write_text
from biometrics.identity.identity_record import new_record
from biometrics.identity.identity_store import IdentityStore


@unittest.skipIf(os.name == "nt", "POSIX permission bits are not enforced on Windows")
class AtomicWritePermissionTests(unittest.TestCase):
    def setUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self._tmp_dir.name)
        self._umask = os.umask(0o022)

    def tearDown(self):
        os.umask(self._umask)
        self._tmp_dir.cleanup()

    def _mode(self, path):
        return stat.S_IMODE(os.stat(path).st_mode)

    def test_the_temporary_file_is_owner_only_while_it_is_written(self):
        seen = []
        real_fsync = os.fsync

        def fsync(descriptor):
            seen.append(stat.S_IMODE(os.fstat(descriptor).st_mode))
            return real_fsync(descriptor)

        with mock.patch.object(atomic_io.os, "fsync", side_effect=fsync):
            atomic_write_text(self.folder / "vault.json", "{}", file_mode=SENSITIVE_FILE_MODE,
                              fsync_dir=False)
        self.assertEqual(seen, [0o600])

    def test_the_finished_file_is_owner_only(self):
        target = self.folder / "vault.json"
        atomic_write_text(target, "{}", file_mode=SENSITIVE_FILE_MODE)
        self.assertEqual(self._mode(target), 0o600)

    def test_without_a_mode_the_umask_default_is_kept(self):
        target = self.folder / "report.json"
        atomic_write_text(target, "{}")
        self.assertEqual(self._mode(target), 0o644)

    def test_a_link_at_the_temporary_name_is_not_written_through(self):
        target = self.folder / "vault.json"
        victim = self.folder / "victim.txt"
        victim.write_text("untouched")
        (self.folder / f".{target.name}.{'ab' * 8}.tmp").symlink_to(victim)
        with mock.patch.object(atomic_io.secrets, "token_hex", return_value="ab" * 8):
            with self.assertRaises(AtomicWriteError):
                atomic_write_text(target, "secret", file_mode=SENSITIVE_FILE_MODE)
        self.assertEqual(victim.read_text(), "untouched")
        self.assertFalse(target.exists())

    def test_identity_records_are_written_owner_only(self):
        store = IdentityStore(self.folder / "identities")
        store.save(new_record("alice", "Alice Example", "device-binding-placeholder"))
        self.assertEqual(self._mode(self.folder / "identities" / "alice.json"), 0o600)


if __name__ == "__main__":
    unittest.main()
