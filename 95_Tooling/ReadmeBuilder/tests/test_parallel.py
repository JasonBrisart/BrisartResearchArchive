"""
File: tests/test_parallel.py

Purpose
-------
Verify project/parallel.py and the promise it makes to every caller: results come back in the
  order the items were given, one thread and many threads produce the same README, an exception
  reaches the caller, work started inside a worker stays on that worker's thread, the worker
  count is validated and capped at eight when automatic, cancel() stops items not yet started
  until reset(), a Tracker counts running, finished, and failed items and writes its progress
  line, and a collection tries every project and names every one that failed, writing nothing.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), project/parallel.py (ordered_map, set_workers, workers,
  AUTO_WORKERS, Cancelled, cancel, reset, Tracker, Progress, clock), project/scan.py
  (scan_project), documents/readme.py (build_readme), and documents/build.py (plan_drafts,
  ProjectsFailed, with scan_project replaced to make projects fail).

Settings / parameters
---------------------
Every test returns the worker count to automatic when it finishes (tearDown).

Edge cases
----------
The sleep in the ordering test makes early items finish last, so a result kept in completion
  order instead of item order would fail.

Known limitations
-----------------
Speed is not measured: on the standard CPython build the gain depends on the drive, so only
  correctness and determinism are checked.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_parallel.py -v
"""

from unittest import mock
import threading
import time
import unittest

from support import ProjectCase
from documents.readme import build_readme
from project.parallel import (AUTO_WORKERS, Cancelled, Progress, Tracker, cancel, clock, ordered_map, reset, set_workers,
                              workers)
from project.scan import scan_project


class ParallelTests(ProjectCase):
    def tearDown(self):
        set_workers(None)
        reset()

    def test_results_keep_the_order_of_the_items(self):
        set_workers(8)
        slow_first = lambda n: (time.sleep(0.02 * (8 - n)), n * n)[1]
        self.assertEqual(ordered_map(slow_first, range(8)), [n * n for n in range(8)])

    def test_one_worker_and_nested_calls_stay_on_the_calling_thread(self):
        set_workers(1)
        self.assertEqual(set(ordered_map(lambda _n: threading.get_ident(), range(5))), {threading.get_ident()})
        set_workers(4)
        inner = ordered_map(lambda _n: {threading.get_ident()} == set(ordered_map(lambda _m: threading.get_ident(), range(3))),
                            range(4))
        self.assertEqual(inner, [True] * 4, "a call inside a worker runs on that worker, not in a second pool")

    def test_an_exception_reaches_the_caller(self):
        set_workers(4)

        def fail_on_three(n):
            if n == 3:
                raise ValueError("three")
            return n
        with self.assertRaisesRegex(ValueError, "three"):
            ordered_map(fail_on_three, range(6))

    def test_worker_count_is_validated(self):
        set_workers(0)
        self.assertEqual(workers(), AUTO_WORKERS)
        set_workers(3)
        self.assertEqual(workers(), 3)
        for bad in (-1, 2.5, "4"):
            with self.assertRaises(ValueError):
                set_workers(bad)

    def test_one_thread_and_many_write_the_same_readme(self):
        files = {"run.py": '"""\nPurpose\n-------\nSort lab notes.\n"""\nimport argparse\nif __name__ == "__main__": pass\n'}
        for index in range(30):
            files[f"pkg/m{index:02}.py"] = f'"""Handle part {index}."""\ndef f{index}(): pass\nclass C{index}: pass\n'
        files["tools/a.bcc"] = "## Purpose: Build things.\njob make(x):\n"
        self.write(files)
        texts = []
        for count in (1, 16):
            set_workers(count)
            texts.append(build_readme(scan_project(self.root)).text.split("\n", 1)[1])
        self.assertEqual(texts[0], texts[1])

    def test_cancel_stops_items_not_yet_started_and_reset_clears_it(self):
        set_workers(2)
        started = []

        def item(n):
            started.append(n)
            if n == 1:
                cancel()
            time.sleep(0.01)
            return n
        with self.assertRaises(Cancelled):
            ordered_map(item, range(40))
        self.assertLess(len(started), 40, "items queued after cancel() never start")
        set_workers(1)
        with self.assertRaises(Cancelled):
            ordered_map(str, range(3))
        reset()
        self.assertEqual(ordered_map(str, range(3)), ["0", "1", "2"])

    def test_tracker_counts_running_finished_and_failed(self):
        seen = []
        tracker = Tracker("Scanning", 3, seen.append)
        self.assertEqual(tracker.run("a", lambda: 1), 1)
        with self.assertRaises(ValueError):
            tracker.run("b", lambda: (_ for _ in ()).throw(ValueError("bad")))
        tracker.start("c")
        last = seen[-1]
        self.assertEqual((last.done, last.total, last.running, last.failed), (2, 3, ("c",), ("b",)))
        self.assertTrue(last.text().startswith("Scanning 2/3 · c · 0:00 · 1 failed"))
        self.assertEqual(Progress("Checking", 4, 29, tuple("abcde")).text(), "Checking 4/29 · a, b, c and 2 more · 0:00")
        self.assertEqual((clock(59.9), clock(61), clock(3600)), ("0:59", "1:01", "1:00:00"))

    def test_a_collection_names_every_project_that_failed(self):
        from documents import build
        for name in ("one", "two", "three"):
            (self.base / name).mkdir()
            (self.base / name / "run.py").write_text("print(1)\n", encoding="utf-8")
        real = build.scan_project

        def scan(root, gitignore=False):
            if root.name != "two":
                raise UnicodeError(f"cannot read {root.name}")
            return real(root, gitignore)
        progress = []
        with mock.patch.object(build, "scan_project", scan):
            with self.assertRaises(build.ProjectsFailed) as raised:
                build.plan_drafts([self.base / n for n in ("one", "two", "three")], progress=progress.append)
        self.assertEqual([(root.name, reason) for root, reason in raised.exception.failures],
                         [("one", "cannot read one"), ("three", "cannot read three")])
        self.assertTrue(str(raised.exception).startswith("2 of 3 projects could not be read, so nothing was written:"))
        self.assertEqual((progress[-1].done, progress[-1].total, len(progress[-1].failed)), (3, 3, 2))
        self.assertFalse(any(self.base.glob("README*")), "nothing was written")

    def test_the_automatic_count_is_capped_at_eight(self):
        self.assertLessEqual(AUTO_WORKERS, 8)


if __name__ == "__main__":
    unittest.main()
