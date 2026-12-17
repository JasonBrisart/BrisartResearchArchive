"""
File: tests/test_ui_logic.py

Purpose
-------
Verify the parts of ui/ that do not need a display: where the window's settings are kept and how they
  are read back (including the old location and damaged files), the per-folder daily-mode state, and the
  background-work helper that keeps the window responsive.

Communication / relationships
-----------------------------
Imports ui/app_settings.py and ui/background.py, neither of which imports tkinter, plus tests/support.py.
  The tab and window code is exercised in tests/test_gui.py. Run by unittest discovery and by pytest in
  .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
ARCHIVE_SNAPSHOT_STATE_DIR is set to a temporary folder for each test, so the real per-user folder is
  never read or written. The current folder is changed to a temporary one to test the pre-3.0.0 location.

Edge cases
----------
A settings file that is missing, not JSON, not an object, or has individual bad fields; the legacy file
  in the current folder, with and without ARCHIVE_SNAPSHOT_STATE_DIR; the per-user folder for each
  operating system; failure marks and the retry time; work that raises or never reports progress.

Known limitations
-----------------
The Tk polling is replaced by a stand-in window whose after() the test drives by hand.

Examples
--------
    python -m unittest tests.test_ui_logic
"""

import datetime
import json
import os
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from support import TempDirTestCase

from engine.settings import AppSettings
from ui import app_settings
from ui.background import BackgroundJob, run_in_background


class StateFolderTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.state = self.base / "state"
        patcher = mock.patch.dict(os.environ, {"ARCHIVE_SNAPSHOT_STATE_DIR": str(self.state)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_the_override_wins(self):
        self.assertEqual(app_settings.state_dir(), self.state.resolve())
        self.assertEqual(app_settings.app_settings_path(), self.state.resolve() / "ARCHIVE_SNAPSHOT_SETTINGS.json")

    def test_per_user_folder_for_each_operating_system(self):
        home = Path("/home/lab")
        windows = app_settings.per_user_state_dir("nt", "win32", {"APPDATA": "C:/Users/L/AppData/Roaming"}, home)
        self.assertEqual(windows, Path("C:/Users/L/AppData/Roaming/Brisart Research Archive/ArchiveSnapshot"))
        self.assertEqual(
            app_settings.per_user_state_dir("nt", "win32", {}, home),
            home / "AppData" / "Roaming" / "Brisart Research Archive" / "ArchiveSnapshot",
        )
        self.assertEqual(
            app_settings.per_user_state_dir("posix", "darwin", {}, home),
            home / "Library" / "Application Support" / "Brisart Research Archive" / "ArchiveSnapshot",
        )
        self.assertEqual(
            app_settings.per_user_state_dir("posix", "linux", {"XDG_CONFIG_HOME": "/x"}, home),
            Path("/x/Brisart Research Archive/ArchiveSnapshot"),
        )
        self.assertEqual(
            app_settings.per_user_state_dir("posix", "linux", {}, home),
            home / ".config" / "Brisart Research Archive" / "ArchiveSnapshot",
        )

    def test_settings_round_trip(self):
        original = AppSettings(selected_archive_folder="/data", archive_name="N", daily_mode_enabled=True, daily_run_hour=5, daily_run_minute=15, include_zip_snapshot=False, max_file_mb=12.5)
        app_settings.save_app_settings(original)
        self.assertEqual(app_settings.load_app_settings(), original)
        self.assertEqual([p.name for p in self.state.iterdir()], ["ARCHIVE_SNAPSHOT_SETTINGS.json"])

    def test_no_file_gives_defaults(self):
        self.assertEqual(app_settings.load_app_settings(), AppSettings())

    def test_damaged_files_give_defaults(self):
        self.state.mkdir()
        for text in ("{nope", "[1, 2]", '"text"', ""):
            with self.subTest(text=text):
                app_settings.app_settings_path().write_text(text, encoding="utf-8")
                self.assertEqual(app_settings.load_app_settings(), AppSettings())

    def test_one_bad_field_does_not_discard_the_others(self):
        self.state.mkdir()
        bad = {
            "selected_archive_folder": "/keep/me", "archive_name": 5, "daily_mode_enabled": "yes",
            "daily_run_hour": 25, "daily_run_minute": 30, "max_file_mb": -4, "max_total_mb": "big",
            "include_hashes": False, "include_zip_snapshot": "no",
        }
        app_settings.app_settings_path().write_text(json.dumps(bad), encoding="utf-8")
        loaded = app_settings.load_app_settings()
        self.assertEqual(loaded.selected_archive_folder, "/keep/me")
        self.assertFalse(loaded.include_hashes)
        self.assertEqual(loaded.archive_name, "")
        self.assertFalse(loaded.daily_mode_enabled)
        self.assertEqual((loaded.daily_run_hour, loaded.daily_run_minute), (2, 0))
        self.assertEqual((loaded.max_file_mb, loaded.max_total_mb), (2000, 100000))
        self.assertTrue(loaded.include_zip_snapshot)

    def test_non_finite_sizes_are_replaced(self):
        self.state.mkdir()
        app_settings.app_settings_path().write_text('{"max_file_mb": NaN, "max_total_mb": Infinity}', encoding="utf-8")
        loaded = app_settings.load_app_settings()
        self.assertEqual((loaded.max_file_mb, loaded.max_total_mb), (2000, 100000))

    def test_saving_does_not_leave_temporary_files(self):
        app_settings.save_app_settings(AppSettings())
        app_settings.save_app_settings(AppSettings(archive_name="two"))
        self.assertEqual([p.name for p in self.state.iterdir()], ["ARCHIVE_SNAPSHOT_SETTINGS.json"])


class LegacyLocationTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.cwd = self.base / "cwd"
        self.cwd.mkdir()
        previous = Path.cwd()
        os.chdir(self.cwd)
        self.addCleanup(os.chdir, previous)
        (self.cwd / "ARCHIVE_SNAPSHOT_SETTINGS.json").write_text(json.dumps({"archive_name": "from the old place"}), encoding="utf-8")

    def test_the_old_file_is_read_when_the_new_place_has_none_and_is_left_in_place(self):
        env = dict(os.environ)
        env.pop("ARCHIVE_SNAPSHOT_STATE_DIR", None)
        env["APPDATA"] = str(self.base / "roaming")
        env["XDG_CONFIG_HOME"] = str(self.base / "xdg")
        env["HOME"] = str(self.base / "home")
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(app_settings.load_app_settings().archive_name, "from the old place")
            app_settings.save_app_settings(AppSettings(archive_name="saved anew"))
            self.assertEqual(app_settings.load_app_settings().archive_name, "saved anew")
        self.assertEqual(json.loads((self.cwd / "ARCHIVE_SNAPSHOT_SETTINGS.json").read_text())["archive_name"], "from the old place")

    def test_the_old_file_is_ignored_when_a_state_folder_is_chosen(self):
        with mock.patch.dict(os.environ, {"ARCHIVE_SNAPSHOT_STATE_DIR": str(self.base / "chosen")}):
            self.assertEqual(app_settings.load_app_settings(), AppSettings())


class DailyStateTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        patcher = mock.patch.dict(os.environ, {"ARCHIVE_SNAPSHOT_STATE_DIR": str(self.base / "state")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_state_is_kept_per_folder(self):
        state = app_settings.load_daily_state()
        app_settings.record_daily_success(state, "/a", "2026-12-16")
        app_settings.save_daily_state(state)
        again = app_settings.load_daily_state()
        self.assertEqual(app_settings.daily_state_view(again, "/a"), ("2026-12-16", None))
        self.assertEqual(app_settings.daily_state_view(again, "/b"), (None, None))

    def test_a_failure_is_remembered_and_cleared_by_a_success(self):
        state = app_settings.load_daily_state()
        when = datetime.datetime(2026, 12, 16, 2, 5).astimezone()
        app_settings.record_daily_failure(state, "/a", when)
        self.assertEqual(app_settings.daily_state_view(state, "/a"), (None, when))
        app_settings.record_daily_success(state, "/a", "2026-12-16")
        self.assertEqual(app_settings.daily_state_view(state, "/a"), ("2026-12-16", None))

    def test_a_damaged_state_file_or_value_gives_an_empty_view(self):
        path = app_settings.daily_state_path()
        path.parent.mkdir(parents=True)
        path.write_text("{nope", encoding="utf-8")
        state = app_settings.load_daily_state()
        self.assertEqual(app_settings.daily_state_view(state, "/a"), (None, None))
        state["last_failure_by_folder"]["/a"] = "not a time"
        state["last_run_by_folder"]["/a"] = 7
        self.assertEqual(app_settings.daily_state_view(state, "/a"), (None, None))


class FakeWindow:
    def __init__(self):
        self.queue = []

    def after(self, _ms, callback):
        self.queue.append(callback)

    def pump(self, until, timeout=10.0):
        deadline = time.time() + timeout
        while not until() and time.time() < deadline:
            queue, self.queue = self.queue, []
            for callback in queue:
                callback()
            time.sleep(0.005)
        return until()


class BackgroundTests(unittest.TestCase):
    def test_the_result_arrives_on_the_polling_thread_with_progress(self):
        window, seen, done = FakeWindow(), [], []

        def work(progress):
            progress("step one")
            time.sleep(0.05)
            progress("step two")
            return 42

        run_in_background(window, work, seen.append, lambda result, error: done.append((result, error, threading.current_thread() is threading.main_thread())))
        self.assertTrue(window.pump(lambda: done))
        self.assertEqual(done, [(42, None, True)])
        self.assertIn("step two", seen)
        self.assertEqual(len(done), 1)

    def test_an_exception_is_delivered_not_raised(self):
        window, done = FakeWindow(), []

        def work(progress):
            raise ValueError("boom")

        run_in_background(window, work, lambda _t: None, lambda result, error: done.append((result, error)))
        self.assertTrue(window.pump(lambda: done))
        self.assertIsNone(done[0][0])
        self.assertIsInstance(done[0][1], ValueError)

    def test_a_keyboard_interrupt_in_the_worker_is_delivered_too(self):
        window, done = FakeWindow(), []

        def work(progress):
            raise KeyboardInterrupt()

        run_in_background(window, work, lambda _t: None, lambda result, error: done.append(error))
        self.assertTrue(window.pump(lambda: done))
        self.assertIsInstance(done[0], KeyboardInterrupt)

    def test_work_that_never_reports_progress_still_finishes(self):
        window, done, seen = FakeWindow(), [], []
        run_in_background(window, lambda progress: "ok", seen.append, lambda r, e: done.append(r))
        self.assertTrue(window.pump(lambda: done))
        self.assertEqual((done, seen), (["ok"], []))

    def test_the_job_reports_unfinished_then_finished(self):
        gate = threading.Event()
        job = BackgroundJob(lambda progress: (gate.wait(5), "late")[1])
        job.start()
        self.assertFalse(job.finished)
        gate.set()
        deadline = time.time() + 5
        while not job.finished and time.time() < deadline:
            time.sleep(0.005)
        self.assertEqual(job.outcome(), ("late", None))


if __name__ == "__main__":
    unittest.main()
