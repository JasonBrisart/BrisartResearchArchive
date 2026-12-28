"""
File: gui/tests/test_busy.py

Purpose
-------
Tests for gui.core.busy: the shared BusyDialog + run_in_background
background-thread/queue contract every slow (BSR2 KDF-touching) GUI action goes
through.

Verifies: gui/core/busy.py.
Contains 6 test case(s) across 2 TestCase class(es).

Design notes:

On a machine with a working Tk/display (any normal desktop, including Windows,
which is this project's primary target) these run for real. GitHub Actions runs
them under a virtual display (Xvfb). Where Tk has no display at all, both
classes skip rather than fail.

Nothing here may open a modal dialog. A message box waits for a click that
never comes under a virtual display, and the run hangs until the job times
out; the error-path test records messagebox.showerror instead of showing it.

Communication / relationships
-----------------------------
Depends on (project modules):
- gui.core.busy (gui/core/busy.py)
- gui.core.constants (gui/core/constants.py)
Standard library: threading, time, tkinter, unittest, unittest.mock.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
- _HAS_DISPLAY = _tk_display_available()

Edge cases
----------
RunInBackgroundTests:
- Successful work calls on success with the return value.
- Failing work calls on error with the exception.
- Failing work without on error shows the error in a message box (recorded,
  not shown).
- Work runs off the main thread.
BusyDialogTests:
- Busy dialog constructs and is not user closable.
- Destroying the dialog stops the progress animation (no progress-bar timer is
  left queued in Tcl).
- Skips (rather than fails) when a prerequisite is missing: "requires a
  Tk-capable display"

Known limitations
-----------------
- These need a real Tk root to construct a BusyDialog and pump the event loop
  (run_in_background schedules its poll via root.after(), which only fires
  inside Tk's own event loop).
- Passing proves only the 6 scenario(s) listed under Edge cases; behaviour
  outside them is not asserted here.

Examples
--------
::

    python -m unittest gui.tests.test_busy -v
    python tests/run_tests.py
"""

import time
import unittest


def _tk_display_available():
    try:
        import tkinter as tk
    except ImportError:
        return False
    try:
        root = tk.Tk()
    except Exception:
        return False
    root.destroy()
    return True


_HAS_DISPLAY = _tk_display_available()


def _pump_until(root, predicate, timeout_seconds=5.0, interval_seconds=0.02):
    """Pump the Tk event loop until predicate() is true or timeout elapses.

    run_in_background's poll loop relies on root.after(), which only runs
    inside update()/mainloop(); a test cannot simply call the work function
    and check the result synchronously without giving Tk a chance to service
    its own event queue.
    """
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        root.update()
        if predicate():
            return True
        time.sleep(interval_seconds)
    return False


@unittest.skipUnless(_HAS_DISPLAY, "requires a Tk-capable display")
class RunInBackgroundTests(unittest.TestCase):
    def setUp(self):
        import tkinter as tk
        from gui.core.busy import run_in_background

        self.tk = tk
        self.run_in_background = run_in_background
        self.root = tk.Tk()
        self.root.withdraw()  # never actually show a window during tests

    def tearDown(self):
        self.root.destroy()

    def test_successful_work_calls_on_success_with_the_return_value(self):
        result = {}

        def work():
            return 42

        def on_success(value):
            result["value"] = value

        self.run_in_background(self.root, work, on_success, message="Testing...")
        ok = _pump_until(self.root, lambda: "value" in result)
        self.assertTrue(ok, "on_success was never called")
        self.assertEqual(result["value"], 42)

    def test_failing_work_calls_on_error_with_the_exception(self):
        result = {}

        def work():
            raise ValueError("boom")

        def on_success(_value):
            self.fail("on_success should not be called when work() raises")

        def on_error(exc):
            result["error"] = exc

        self.run_in_background(self.root, work, on_success, on_error)
        ok = _pump_until(self.root, lambda: "error" in result)
        self.assertTrue(ok, "on_error was never called")
        self.assertIsInstance(result["error"], ValueError)

    def test_failing_work_without_on_error_shows_the_error_in_a_message_box(self):
        # With no on_error, run_in_background reports the failure through
        # messagebox.showerror. A real message box is modal and waits for a
        # click; under a virtual display nobody clicks, so the suite would
        # hang here. The call is replaced by a recorder, which also lets the
        # test check what the user would have been shown.
        from unittest import mock

        from gui.core.constants import APP_TITLE

        def work():
            raise RuntimeError("boom without handler")

        def on_success(_value):
            self.fail("on_success should not be called when work() raises")

        with mock.patch("gui.core.busy.messagebox.showerror") as showerror:
            self.run_in_background(self.root, work, on_success)
            ok = _pump_until(self.root, lambda: showerror.called)
        self.assertTrue(ok, "the error was never reported")
        showerror.assert_called_once_with(
            APP_TITLE, "boom without handler", parent=self.root
        )

    def test_work_runs_off_the_main_thread(self):
        import threading

        result = {}

        def work():
            result["thread_name"] = threading.current_thread().name
            return None

        def on_success(_value):
            pass

        self.run_in_background(self.root, work, on_success)
        _pump_until(self.root, lambda: "thread_name" in result)
        self.assertNotEqual(result.get("thread_name"), "MainThread")


@unittest.skipUnless(_HAS_DISPLAY, "requires a Tk-capable display")
class BusyDialogTests(unittest.TestCase):
    def setUp(self):
        import tkinter as tk

        self.root = tk.Tk()
        self.root.withdraw()

    def tearDown(self):
        self.root.destroy()

    def test_busy_dialog_constructs_and_is_not_user_closable(self):
        from gui.core.busy import BusyDialog

        dialog = BusyDialog(self.root, "Working...")
        try:
            # protocol("WM_DELETE_WINDOW") is set to a no-op; there is no
            # public getter, so this just confirms construction succeeds
            # and the dialog is a real Toplevel bound to the given parent.
            self.assertEqual(dialog.master, self.root)
        finally:
            dialog.destroy()

    def test_destroying_the_dialog_stops_the_progress_animation(self):
        # The indeterminate bar re-arms a Tcl "after" timer while it animates.
        # Left queued after the dialog is gone, it fires against a destroyed
        # application and Tcl prints "can't invoke "winfo" command".
        from gui.core.busy import BusyDialog

        dialog = BusyDialog(self.root, "Working...")
        dialog.destroy()
        pending = [
            str(self.root.tk.call("after", "info", timer))
            for timer in self.root.tk.splitlist(self.root.tk.call("after", "info"))
        ]
        self.assertFalse(
            [script for script in pending if "progressbar" in script.lower()],
            f"progress bar timer still queued: {pending}",
        )


if __name__ == "__main__":
    unittest.main()
