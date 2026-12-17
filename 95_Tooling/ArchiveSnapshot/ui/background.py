"""
File: ui/background.py

Purpose
-------
Run slow engine work (a snapshot, a verification, an integrity check) on a worker thread so the
  window keeps responding, and hand the result back to the window's own thread. Before 3.0.0
  these ran inside the button's click handler, which froze the window ("Not responding") for as long
  as a large folder took.

Communication / relationships
-----------------------------
Used by ui/app.py (ArchiveSnapshotApp.run_background), which the Create Snapshot, Calendar,
  Verify and Settings (daily mode) tabs call. It does not import tkinter: it only needs an
  object with an after(milliseconds, callback) method, which is a Tk window in the program and a
  stand-in in the tests. The engine never learns that a window exists; progress reaches it
  through the plain callback passed to the work function.

Settings / parameters
---------------------
BackgroundJob(work): work is called as work(progress) on the worker thread, where progress(text)
  records the latest status sentence. run_in_background(window, work, on_progress, on_done,
  interval_ms=150) starts the job and polls it on the window's thread every interval_ms.

Edge cases
----------
Any exception raised by the work is caught on the worker thread and delivered to on_done as the
  second argument, never lost and never raised on the window's thread. on_done(result, error) is
  called exactly once, on the window's thread, and exactly one of the two arguments is None. The
  worker is a daemon thread, so closing the window does not wait for it; a snapshot that is
  still running when the program exits is abandoned and its hidden .build- folder is removed by
  the next snapshot (see engine/snapshot_builder.py).

Known limitations
-----------------
There is no cancel. Progress is one sentence at a time, not a percentage. Only one background
  job at a time is started by the window (ArchiveSnapshotApp.busy), which this module does not
  enforce itself.

Examples
--------
    job = run_in_background(
        window,
        lambda progress: create_snapshot(folder, settings, progress=progress),
        on_progress=status.set,
        on_done=lambda result, error: show(result or error),
    )
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

POLL_INTERVAL_MS = 150


class BackgroundJob:
    """
    One piece of work running on a worker thread.
    """

    def __init__(self, work: Callable[[Callable[[str], None]], Any]) -> None:
        self._work = work
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._lock = threading.Lock()
        self._progress = ""
        self._finished = False
        self._result: Any = None
        self._error: BaseException | None = None

    def _set_progress(self, text: str) -> None:
        with self._lock:
            self._progress = text

    def _run(self) -> None:
        try:
            result = self._work(self._set_progress)
        except BaseException as error:
            with self._lock:
                self._error = error
                self._finished = True
            return
        with self._lock:
            self._result = result
            self._finished = True

    def start(self) -> None:
        """Start the worker thread."""
        self._thread.start()

    @property
    def progress(self) -> str:
        """The most recent progress sentence ("" until the work reports one)."""
        with self._lock:
            return self._progress

    @property
    def finished(self) -> bool:
        """True once the work has returned or raised."""
        with self._lock:
            return self._finished

    def outcome(self) -> tuple[Any, BaseException | None]:
        """Return (result, error) once finished."""
        with self._lock:
            return self._result, self._error


def run_in_background(
    window: Any,
    work: Callable[[Callable[[str], None]], Any],
    on_progress: Callable[[str], None],
    on_done: Callable[[Any, BaseException | None], None],
    interval_ms: int = POLL_INTERVAL_MS,
) -> BackgroundJob:
    """
    Start work on a thread and poll it from the window's thread until it finishes.
    """
    job = BackgroundJob(work)
    last_progress = [""]

    def poll() -> None:
        text = job.progress
        if text and text != last_progress[0]:
            last_progress[0] = text
            on_progress(text)
        if not job.finished:
            window.after(interval_ms, poll)
            return
        result, error = job.outcome()
        on_done(result, error)

    job.start()
    window.after(interval_ms, poll)
    return job
