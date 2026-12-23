"""
File: tests/test_write.py

Purpose
-------
Verify documents/write.py: a plan is written all-or-nothing. A failure while files are being moved
  into place puts every file back as it was and leaves no temporary file, backup, or journal; an
  interrupted run found on the next write is undone when it had not finished and completed when it
  had; an unreadable journal is set aside rather than trusted; and the checks made before writing
  refuse plans that cannot be written as a whole.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase) and documents/write.py (commit, recover, preflight,
  JOURNAL_NAME). Interruptions are simulated by replacing os.replace with a stand-in that fails on
  a chosen call.

Settings / parameters
---------------------
leftovers() lists every hidden ReadmeBuilder file (TEMPORARY_PREFIX) under the project folder.

Edge cases
----------
KeyboardInterrupt is used as well as OSError, because Ctrl+C must undo a run just as a disk error
  does.

Known limitations
-----------------
A real power cut cannot be simulated; the journal states a power cut would leave are built by hand
  and handed to recover.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_write.py -v
"""

import json
import os
import unittest
from unittest import mock

from support import ProjectCase

from documents import write
from documents.write import JOURNAL_NAME, commit, preflight, recover


class WriteTests(ProjectCase):
    def leftovers(self):
        return sorted(path.name for path in self.root.rglob(".readmebuilder-*"))

    def test_a_plan_is_written_and_leaves_nothing_behind(self):
        self.write({"README.md": "old\n"})
        commit([(self.root / "README.md", "new\n"), (self.root / "docs" / "README.md", "docs\n")])
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "new\n")
        self.assertEqual((self.root / "docs" / "README.md").read_text(encoding="utf-8"), "docs\n")
        self.assertEqual(self.leftovers(), [])

    def test_a_failure_while_moving_files_into_place_undoes_the_whole_run(self):
        for failure in (OSError("disk full"), KeyboardInterrupt()):
            with self.subTest(failure=type(failure).__name__):
                self.write({"README.md": "old root\n", "lib/README.md": "old lib\n"})
                (self.root / "new.md").unlink(missing_ok=True)
                real, calls = os.replace, []

                def flaky(source, target):
                    calls.append(target)
                    if len(calls) == 3:      # the journal is the first replace; fail on the second file
                        raise failure
                    return real(source, target)

                plan = [(self.root / "README.md", "new root\n"), (self.root / "new.md", "brand new\n"),
                        (self.root / "lib" / "README.md", "new lib\n")]
                with mock.patch.object(write.os, "replace", flaky), self.assertRaises(type(failure)):
                    commit(plan)
                self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "old root\n")
                self.assertEqual((self.root / "lib" / "README.md").read_text(encoding="utf-8"), "old lib\n")
                self.assertFalse((self.root / "new.md").exists())
                self.assertEqual(self.leftovers(), [])

    def test_an_interrupted_run_is_undone_or_finished_on_the_next_write(self):
        self.write({"README.md": "old\n"})
        backup = self.root / ".readmebuilder-a.bak"
        backup.write_text("old\n", encoding="utf-8")
        (self.root / "README.md").write_text("half-written run\n", encoding="utf-8")
        staged = self.root / ".readmebuilder-b.tmp"
        staged.write_text("never moved\n", encoding="utf-8")
        entries = [{"target": str(self.root / "README.md"), "temporary": str(self.root / ".readmebuilder-gone.tmp"),
                    "backup": str(backup), "existed": True},
                   {"target": str(self.root / "other.md"), "temporary": str(staged), "backup": None, "existed": False}]
        (self.root / JOURNAL_NAME).write_text(json.dumps({"phase": "staged", "entries": entries}), encoding="utf-8")
        self.assertEqual(recover(self.root), "undone")
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "old\n")
        self.assertFalse((self.root / "other.md").exists())
        self.assertEqual(self.leftovers(), [])

        backup.write_text("old\n", encoding="utf-8")
        entries[1]["temporary"] = None
        (self.root / JOURNAL_NAME).write_text(json.dumps({"phase": "committed", "entries": entries[:1]}), encoding="utf-8")
        (self.root / "README.md").write_text("finished run\n", encoding="utf-8")
        commit([(self.root / "notes.md", "x\n")])      # the next write recovers first
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "finished run\n")
        self.assertEqual(self.leftovers(), [])

    def test_an_unreadable_journal_is_set_aside(self):
        (self.root / JOURNAL_NAME).write_text("{not json", encoding="utf-8")
        self.assertEqual(recover(self.root), "unreadable")
        self.assertTrue((self.root / (JOURNAL_NAME + ".unreadable")).exists())
        self.assertEqual(recover(self.root), "")

    def test_preflight_refuses_what_cannot_be_written(self):
        self.write({"run.py": "pass\n"})
        out = self.root / "new.txt"
        for plan, error in (([], ValueError), ([(out, "a"), (out, "b")], ValueError), ([(out, b"x")], TypeError),
                            ([(out, "a"), (self.root, "b")], IsADirectoryError),
                            ([(self.root / "run.py" / "x.md", "a")], NotADirectoryError)):
            with self.subTest(plan=plan), self.assertRaises(error):
                preflight(plan)
        self.assertFalse(out.exists())

    def test_a_symbolic_link_is_never_replaced(self):
        self.write({"run.py": "pass\n"})
        link = self.root / "README.md"
        try:
            link.symlink_to(self.root / "run.py")
        except (OSError, NotImplementedError):
            self.skipTest("this system cannot make symbolic links")
        with self.assertRaises(ValueError):
            commit([(self.root / "new.md", "new\n"), (link, "replacement\n")])
        self.assertEqual((self.root / "run.py").read_text(encoding="utf-8"), "pass\n")
        self.assertFalse((self.root / "new.md").exists())


if __name__ == "__main__":
    unittest.main()
