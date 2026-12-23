"""
File: project/parallel.py

Purpose
-------
Run independent parts of a run on several threads and hand back their results in the order given,
  so one thread and many give the same output; let a long run be stopped cleanly; and report how
  far it has got. Reading Python and BCC files, finding the projects in a monorepo, scanning the
  projects of a collection or a --check run, writing folder READMEs, and checking README files all
  go through ordered_map; cli.py and gui/window.py show the Progress a Tracker reports.

Communication / relationships
-----------------------------
Imports concurrent.futures, dataclasses, os, threading, and time only. Imported by
  project/python_code.py (analyze_python), project/bcc_code.py (analyze_bcc), project/files.py
  (find_projects and its Progress, and check_cancelled in the folder walk), documents/check.py
  (check_readmes), documents/folders.py (folder_drafts), documents/build.py (the projects of a
  collection, Tracker, Cancelled), cli.py (--workers, the progress line, Ctrl+C, and the projects of
  --check), and gui/window.py (Cancel, the progress bar); tests/test_parallel.py exercises it.

Settings / parameters
---------------------
ordered_map(function, items) returns [function(item) for item in items], in that order, computed
  on up to workers() threads. workers() is the number set with set_workers(count), else
  AUTO_WORKERS: os.cpu_count() + 4, capped at 8. Eight is the cap because a run's threads mostly
  wait on the disk and share one interpreter, so more rarely helps and costs memory; --workers
  allows up to MAX_WORKERS (32) for slow network or cloud-synced drives. set_workers(0) or
  set_workers(None) returns to the automatic count; set_workers(1) runs everything on the calling
  thread. cli.py sets it from --workers; the window uses the automatic count.
cancel() asks the run to stop: check_cancelled(), called before every item ordered_map starts and
  at every folder of the walk, then raises Cancelled, and items not yet started never start.
  reset() starts a new run; cli.py and gui/window.py call it before each one. Ctrl+C while
  ordered_map waits calls cancel() itself, so the threads already running stop at their next
  check instead of finishing their whole project.
Tracker(stage, total, report) counts the items of one stage as threads start (start), finish
  (finish), or fail; run(name, work) does all three around work(). Each change calls
  report(Progress) from the thread that made it. Progress(stage, done, total, running, failed,
  elapsed).text() is the one-line form, such as "Scanning 12/29 · tool_12, tool_13 · 0:14 · 1
  failed"; clock(seconds) writes m:ss, or h:mm:ss past an hour.

Edge cases
----------
Fewer than two items, a count of 1, or a call made from inside another ordered_map worker runs on
  the calling thread: only the outermost level of a run fans out, so a collection that scans its
  projects in parallel reads each project's files on that project's own thread instead of
  starting a pool inside a pool. An exception raised for any item is raised to the caller, and
  the items not yet started are cancelled. The main thread waits in 0.2-second steps, so Ctrl+C
  reaches it on Windows, where a plain wait cannot be interrupted.

Known limitations
-----------------
On the standard CPython build only one thread runs Python code at a time, so the gain comes from
  overlapping file reads (largest on network, cloud-synced, or slow drives); parsing itself speeds
  up only on a free-threaded Python build. The folder walk in project/files.py list_project and
  every write in documents/write.py stay on one thread: the walk applies .gitignore rules in tree
  order, and a run's writes must stay all-or-nothing, so a write cannot be cancelled once begun.
  cancel() is one flag for the whole process, so two runs at once in one process would stop
  together; the window and the command line run one at a time.

Examples
--------
From the folder containing run.py:
    from project.parallel import Tracker, ordered_map, set_workers
    set_workers(4)
    tracker = Tracker("Counting", 3, lambda progress: print(progress.text()))
    print(ordered_map(lambda word: tracker.run(word, lambda: len(word)), ["a", "bb", "ccc"]))
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from dataclasses import dataclass
import os
import threading
import time

MAX_WORKERS = 32
AUTO_WORKERS = min(8, (os.cpu_count() or 1) + 4)

_chosen: list[int | None] = [None]
_inside = threading.local()
_stop = threading.Event()


class Cancelled(Exception):
    """The run was stopped (cancel(), Ctrl+C, or the window's Cancel) before it finished; nothing was written."""

    def __init__(self, message: str = "Stopped before finishing; nothing was written."):
        super().__init__(message)


def cancel() -> None:
    """Ask the running work to stop: every item not yet started, and every loop that checks, raises Cancelled."""
    _stop.set()


def reset() -> None:
    """Start a new run: forget an earlier cancel()."""
    _stop.clear()


def cancelled() -> bool:
    return _stop.is_set()


def check_cancelled() -> None:
    if _stop.is_set():
        raise Cancelled()


def set_workers(count: int | None) -> None:
    """Use count threads from now on; 0 or None returns to AUTO_WORKERS, 1 runs on the calling thread."""
    if count is not None and (type(count) is not int or count < 0):
        raise ValueError("workers must be a whole number, 0 for automatic")
    _chosen[0] = min(count, MAX_WORKERS) if count else None


def workers() -> int:
    return _chosen[0] or AUTO_WORKERS


def _marked(function):
    def run(item):
        check_cancelled()
        _inside.active = True
        try:
            return function(item)
        finally:
            _inside.active = False
    return run


def ordered_map(function, items) -> list:
    """[function(item) for item in items], in order, on up to workers() threads; Cancelled once cancel() is called."""
    items = list(items)
    count = min(workers(), len(items))
    if count < 2 or getattr(_inside, "active", False):
        out = []
        for item in items:
            check_cancelled()
            out.append(function(item))
        return out
    pool = ThreadPoolExecutor(max_workers=count, thread_name_prefix="readmebuilder")
    futures = [pool.submit(_marked(function), item) for item in items]
    try:
        out = []
        for future in futures:
            while True:     # a short wait at a time, so Ctrl+C reaches this thread on Windows too
                try:
                    out.append(future.result(timeout=0.2))
                    break
                except FutureTimeout:
                    continue
        return out
    except BaseException as exc:
        if isinstance(exc, KeyboardInterrupt):
            cancel()            # Ctrl+C: the items already running stop at their next check
        for future in futures:
            future.cancel()
        raise
    finally:
        pool.shutdown(wait=True)


@dataclass(frozen=True)
class Progress:
    """One moment of a run, for a progress line or bar."""
    stage: str                      # "Finding projects", "Scanning", "Checking", ...
    done: int
    total: int                      # 0 when the total is not known yet
    running: tuple[str, ...] = ()   # the items being worked on now, by name
    failed: tuple[str, ...] = ()    # the items that failed so far, by name
    elapsed: float = 0.0            # seconds since the stage started

    def text(self) -> str:
        """The progress as one line, such as "Scanning 12/29 projects · tool_12, tool_13 · 0:14 · 1 failed"."""
        count = f"{self.done}/{self.total}" if self.total else f"{self.done}"
        parts = [f"{self.stage} {count}"]
        if self.running:
            shown = ", ".join(self.running[:3]) + (f" and {len(self.running) - 3} more" if len(self.running) > 3 else "")
            parts.append(shown)
        parts.append(clock(self.elapsed))
        if self.failed:
            parts.append(f"{len(self.failed)} failed")
        return " · ".join(parts)


def clock(seconds: float) -> str:
    """Elapsed time as m:ss, or h:mm:ss past an hour."""
    whole = int(seconds)
    hours, rest = divmod(whole, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02}:{secs:02}" if hours else f"{minutes}:{secs:02}"


class Tracker:
    """Counts the items of one stage as threads start and finish them, and reports each change.

    report(progress) is called from whichever thread made the change, never while the tracker's
    lock is held, so it may print or put the progress on a queue but must not touch widgets.
    """

    def __init__(self, stage: str, total: int, report=None):
        self.stage, self.total, self.report = stage, total, report
        self.started_at = time.monotonic()
        self._lock = threading.Lock()
        self._done = 0
        self._running: list[str] = []
        self._failed: list[str] = []

    def snapshot(self) -> Progress:
        with self._lock:
            return Progress(self.stage, self._done, self.total, tuple(self._running), tuple(self._failed),
                            time.monotonic() - self.started_at)

    def _send(self) -> None:
        if self.report is not None:
            self.report(self.snapshot())

    def start(self, name: str) -> None:
        with self._lock:
            self._running.append(name)
        self._send()

    def finish(self, name: str, failed: bool = False) -> None:
        with self._lock:
            if name in self._running:
                self._running.remove(name)
            self._done += 1
            if failed:
                self._failed.append(name)
        self._send()

    def run(self, name: str, work):
        """work(), counted under name; an exception other than Cancelled counts it as failed and is raised."""
        self.start(name)
        try:
            result = work()
        except Cancelled:
            self.finish(name)
            raise
        except Exception:
            self.finish(name, failed=True)
            raise
        self.finish(name)
        return result
