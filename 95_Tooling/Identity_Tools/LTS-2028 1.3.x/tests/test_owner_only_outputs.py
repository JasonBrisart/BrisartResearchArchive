"""
File: tests/test_owner_only_outputs.py

Purpose
-------
Tests that the files these tools write about records, identities, and
packages are owner-only on POSIX: Vault audit entries, package audit entries,
biometric enrolment and verification reports, and package files saved by the
Packages command line.

Communication / relationships
-----------------------------
Verifies: vault/reports/audit_log.py, packages/audit.py,
biometrics/reports/report_writer.py, packages/main.py (_save_state).
Standard library: os, stat, tempfile, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Every write runs under a umask of 022, the common default that made these
  files readable by every local user before.

Edge cases
----------
- Skipped on Windows, where files take the folder's ACLs instead.

Known limitations
-----------------
- The desktop Packages tab saves through the same atomic_write_json() call
  with the same mode; it is not driven here because it needs Tkinter.

Examples
--------
::

    python -m unittest tests.test_owner_only_outputs -v
"""

import os
import stat
import tempfile
import unittest
from pathlib import Path

from biometrics.reports import report_writer
from packages import audit as package_audit
from packages import main as packages_main
from vault.reports import audit_log


def _mode(path) -> int:
    return stat.S_IMODE(Path(path).stat().st_mode)


@unittest.skipIf(os.name == "nt", "POSIX modes do not apply on Windows")
class OwnerOnlyOutputTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self._umask = os.umask(0o022)

    def tearDown(self):
        os.umask(self._umask)
        self._tmp.cleanup()

    def test_vault_audit_entry(self):
        path = audit_log.record_event(self.tmp, "created", "rec-1", "Email password", "credential")
        self.assertEqual(_mode(path), 0o600)

    def test_package_audit_entry(self):
        path = package_audit.record_event(self.tmp, "created", "pkg-1", "alice")
        self.assertEqual(_mode(path), 0o600)

    def test_biometric_report(self):
        report = report_writer.build_enrollment_report("alice", "Alice", ["voice"])
        path = report_writer.write_report(self.tmp, report)
        self.assertEqual(_mode(path), 0o600)

    def test_package_file(self):
        path = self.tmp / "package.json"
        packages_main._save_state(path, {"format": "placeholder"})
        self.assertEqual(_mode(path), 0o600)


if __name__ == "__main__":
    unittest.main()
