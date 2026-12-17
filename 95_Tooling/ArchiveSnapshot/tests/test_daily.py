"""
File: tests/test_daily.py

Purpose
-------
Verify automation/daily_snapshot_runner.py and engine/schedule.py: the config is validated with clear
  messages, a run does what the config says, state and logs survive failures, two runs cannot overlap,
  exit codes tell a scheduler what happened, and the schedule logic is right across midnight and
  retries.

Communication / relationships
-----------------------------
Imports automation/daily_snapshot_runner.py, engine/schedule.py, engine/snapshot_index.py and
  tests/support.py. Run by unittest discovery and by pytest in
  .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Configs are written to a temporary folder next to the projects they snapshot. The clock for the schedule
  tests is an argument, not patched.

Edge cases
----------
Duplicate job names, an hour of 25, a size of zero, a state file name containing a folder, text where a
  flag belongs, a relative source folder, a corrupt state file, a job that fails and then succeeds, a
  held lock and a stale lock, history growth, and a run that crosses midnight.

Known limitations
-----------------
The long-running watcher is not started; its decision (should_run_now) and the run it triggers
  (run_all_due_jobs) are tested instead.

Examples
--------
    python -m unittest tests.test_daily
"""

import argparse
import datetime
import json
import os
import time
import unittest
from pathlib import Path
from unittest import mock

from support import TempDirTestCase, make_project

from automation import daily_snapshot_runner as runner
from engine.schedule import daily_due, parse_run_time
from engine.snapshot_index import discover_snapshots


def write_config(path: Path, **overrides):
    data = {
        "jobs": [{"name": "Job A", "source_folder": "proj", "include_zip_snapshot": False}],
        "run_hour": 2,
        "run_minute": 0,
    }
    data.update(overrides)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class ConfigTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.config = self.base / "DAILY_SNAPSHOT_CONFIG.json"

    def load(self, **overrides):
        write_config(self.config, **overrides)
        return runner.load_config(self.config)

    def test_a_valid_config_loads_with_defaults(self):
        config = self.load()
        self.assertEqual((config.run_hour, config.run_minute), (2, 0))
        job = config.jobs[0]
        self.assertEqual((job.name, job.enabled, job.keep_last, job.keep_within_days, job.max_file_mb), ("Job A", True, 0, 0, 2000))
        self.assertEqual(config.state_filename, "DAILY_SNAPSHOT_STATE.json")

    def test_default_config_round_trips(self):
        runner.create_default_config(self.config)
        config = runner.load_config(self.config)
        self.assertFalse(config.jobs[0].enabled)
        with self.assertRaises(FileExistsError):
            runner.create_default_config(self.config)

    def test_a_missing_config_says_how_to_create_one(self):
        with self.assertRaisesRegex(FileNotFoundError, "--init-config"):
            runner.load_config(self.base / "nope.json")

    def test_unusable_configs_are_rejected_with_a_reason(self):
        cases = {
            "not json": "{nope",
            "not an object": "[1]",
            "jobs not a list": json.dumps({"jobs": "x"}),
            "job not an object": json.dumps({"jobs": [5]}),
            "name not text": json.dumps({"jobs": [{"name": 5, "source_folder": "x"}]}),
            "hour": json.dumps({"jobs": [], "run_hour": 25}),
            "hour text": json.dumps({"jobs": [], "run_hour": "soon"}),
            "minute": json.dumps({"jobs": [], "run_minute": 60}),
            "size zero": json.dumps({"jobs": [{"name": "a", "source_folder": "x", "max_file_mb": 0}]}),
            "size text": json.dumps({"jobs": [{"name": "a", "source_folder": "x", "max_total_mb": "lots"}]}),
            "flag text": json.dumps({"jobs": [{"name": "a", "source_folder": "x", "enabled": "false"}]}),
            "negative keep": json.dumps({"jobs": [{"name": "a", "source_folder": "x", "keep_last": -1}]}),
            "fraction keep": json.dumps({"jobs": [{"name": "a", "source_folder": "x", "keep_last": 1.5}]}),
            "state path": json.dumps({"jobs": [], "state_filename": "sub/state.json"}),
            "log parent": json.dumps({"jobs": [], "log_filename": ".."}),
        }
        for label, text in cases.items():
            with self.subTest(label=label):
                self.config.write_text(text, encoding="utf-8")
                with self.assertRaises(runner.ConfigError):
                    runner.load_config(self.config)

    def test_duplicate_job_names_are_rejected_with_the_reason(self):
        jobs = [{"name": "Same", "source_folder": "a"}, {"name": "Same", "source_folder": "b"}]
        with self.assertRaisesRegex(runner.ConfigError, "Two jobs are named 'Same'"):
            self.load(jobs=jobs)

    def test_unnamed_jobs_may_repeat_because_they_are_never_run(self):
        self.assertEqual(len(self.load(jobs=[{"source_folder": "a"}, {"source_folder": "b"}]).jobs), 2)

    def test_relative_source_folders_resolve_against_the_config_folder(self):
        job = self.load().jobs[0]
        self.assertEqual(runner.resolve_source_folder(job, self.base), self.base / "proj")
        absolute = runner.DailySnapshotJob(name="x", source_folder=str(self.base))
        self.assertEqual(runner.resolve_source_folder(absolute, Path("/elsewhere")), self.base)


class RunTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.project = make_project(self.base, "proj")
        self.config = write_config(self.base / "DAILY_SNAPSHOT_CONFIG.json")
        self.state = self.base / "DAILY_SNAPSHOT_STATE.json"
        self.log = self.base / "DAILY_SNAPSHOT_LOG.md"

    def test_a_due_job_runs_once_per_day_and_is_logged(self):
        first = runner.run_all_due_jobs(self.config)
        self.assertEqual([r["success"] for r in first], [True])
        self.assertEqual(len(discover_snapshots(self.project)), 1)
        self.assertEqual(runner.run_all_due_jobs(self.config), [])
        self.assertIn("Already ran today", self.log.read_text(encoding="utf-8"))
        forced = runner.run_all_due_jobs(self.config, force=True)
        self.assertEqual(len(forced), 1)
        self.assertEqual(len(discover_snapshots(self.project)), 2)
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(state["last_run_by_job"], {"Job A": runner.today_key()})
        self.assertEqual(len(state["history"]), 2)
        log = self.log.read_text(encoding="utf-8")
        self.assertIn("### Job Complete: `Job A`", log)
        self.assertIn("Manifest SHA-256", log)

    def test_the_relative_source_folder_works_from_any_current_folder(self):
        elsewhere = self.base / "elsewhere"
        elsewhere.mkdir()
        previous = Path.cwd()
        os.chdir(elsewhere)
        try:
            results = runner.run_all_due_jobs(self.config)
        finally:
            os.chdir(previous)
        self.assertTrue(results[0]["success"])
        self.assertEqual(len(discover_snapshots(self.project)), 1)

    def test_disabled_unnamed_and_folderless_jobs_are_skipped_with_a_log_line(self):
        write_config(self.config, jobs=[
            {"name": "Off", "source_folder": "proj", "enabled": False},
            {"name": "", "source_folder": "proj"},
            {"name": "Empty", "source_folder": ""},
        ])
        self.assertEqual(runner.run_all_due_jobs(self.config), [])
        log = self.log.read_text(encoding="utf-8")
        for text in ("Skipped disabled job: `Off`", "Skipped unnamed job", "`Empty` because source folder is empty"):
            self.assertIn(text, log)

    def test_a_failing_job_is_reported_not_marked_done_and_retried(self):
        write_config(self.config, jobs=[
            {"name": "Bad", "source_folder": "missing-folder"},
            {"name": "Good", "source_folder": "proj", "include_zip_snapshot": False},
        ])
        results = runner.run_all_due_jobs(self.config)
        self.assertEqual([r["success"] for r in results], [False, True])
        self.assertIn("FileNotFoundError", results[0]["error"])
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(list(state["last_run_by_job"]), ["Good"])
        (self.base / "missing-folder").mkdir()
        retry = runner.run_all_due_jobs(self.config)
        self.assertEqual([(r["job_name"], r["success"]) for r in retry], [("Bad", True)])
        self.assertIn("### Job Failed: `Bad`", self.log.read_text(encoding="utf-8"))

    def test_state_is_saved_after_every_job_so_a_crash_keeps_earlier_results(self):
        write_config(self.config, jobs=[
            {"name": "One", "source_folder": "proj", "include_zip_snapshot": False},
            {"name": "Two", "source_folder": "proj", "include_zip_snapshot": False},
        ])
        real = runner.run_job
        calls = []

        def crash_on_second(job, config_dir=None):
            calls.append(job.name)
            if len(calls) == 2:
                raise KeyboardInterrupt()
            return real(job, config_dir)

        with mock.patch.object(runner, "run_job", crash_on_second):
            with self.assertRaises(KeyboardInterrupt):
                runner.run_all_due_jobs(self.config)
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(list(state["last_run_by_job"]), ["One"])
        self.assertFalse((self.base / "DAILY_SNAPSHOT.lock").exists())

    def test_a_corrupt_state_file_is_set_aside_not_overwritten(self):
        self.state.write_text("{corrupt", encoding="utf-8")
        results = runner.run_all_due_jobs(self.config)
        self.assertTrue(results[0]["success"])
        self.assertEqual((self.base / "DAILY_SNAPSHOT_STATE.json.corrupt").read_text(encoding="utf-8"), "{corrupt")
        self.assertIn("Job A", json.loads(self.state.read_text(encoding="utf-8"))["last_run_by_job"])

    def test_state_with_the_wrong_shape_is_repaired(self):
        self.state.write_text(json.dumps({"last_run_by_job": [], "history": "x"}), encoding="utf-8")
        state = runner.load_state(self.state)
        self.assertEqual((state["last_run_by_job"], state["history"]), ({}, []))
        self.state.write_text("[1]", encoding="utf-8")
        self.assertEqual(runner.load_state(self.state), {"last_run_by_job": {}, "history": []})

    def test_history_is_capped(self):
        state = {"last_run_by_job": {}, "history": [{"n": i} for i in range(runner.MAX_HISTORY_ENTRIES + 50)]}
        runner.save_state(self.state, state)
        saved = json.loads(self.state.read_text(encoding="utf-8"))["history"]
        self.assertEqual(len(saved), runner.MAX_HISTORY_ENTRIES)
        self.assertEqual(saved[-1], {"n": runner.MAX_HISTORY_ENTRIES + 49})

    def test_a_job_can_prune_its_own_store_after_succeeding(self):
        write_config(self.config, jobs=[{"name": "Job A", "source_folder": "proj", "include_zip_snapshot": False, "keep_last": 2}])
        for _ in range(4):
            runner.run_all_due_jobs(self.config, force=True)
        self.assertEqual(len(discover_snapshots(self.project)), 2)
        last = json.loads(self.state.read_text(encoding="utf-8"))["history"][-1]
        self.assertEqual((last["pruned_count"], last["prune_failed_count"]), (1, 0))

    def test_without_keep_settings_nothing_is_ever_deleted(self):
        for _ in range(3):
            runner.run_all_due_jobs(self.config, force=True)
        self.assertEqual(len(discover_snapshots(self.project)), 3)

    def test_snapshot_warnings_reach_the_log_and_the_result(self):
        original = runner.create_snapshot

        def noisy(source_root, settings):
            result = original(source_root=source_root, settings=settings)
            result.warnings.append("a.txt changed while the snapshot was being made")
            return result

        with mock.patch.object(runner, "create_snapshot", noisy):
            results = runner.run_all_due_jobs(self.config)
        self.assertEqual(results[0]["warnings"], ["a.txt changed while the snapshot was being made"])
        self.assertIn("Warning: a.txt changed", self.log.read_text(encoding="utf-8"))


class LockTests(TempDirTestCase):
    def test_a_second_run_is_refused_while_the_lock_is_held(self):
        project = make_project(self.base, "proj")
        config = write_config(self.base / "DAILY_SNAPSHOT_CONFIG.json")
        with runner.RunLock(self.base / "DAILY_SNAPSHOT.lock"):
            with self.assertRaises(runner.RunLockedError):
                runner.run_all_due_jobs(config)
        self.assertEqual(discover_snapshots(project), [])
        self.assertFalse((self.base / "DAILY_SNAPSHOT.lock").exists())
        self.assertTrue(runner.run_all_due_jobs(config)[0]["success"])

    def test_a_stale_lock_is_taken_over(self):
        lock = self.base / "DAILY_SNAPSHOT.lock"
        lock.write_text("pid 1 started long ago")
        old = time.time() - runner.STALE_LOCK_SECONDS - 60
        os.utime(lock, (old, old))
        with runner.RunLock(lock):
            self.assertIn(f"pid {os.getpid()}", lock.read_text())
        self.assertFalse(lock.exists())

    def test_a_fresh_lock_is_respected_and_left_alone(self):
        lock = self.base / "DAILY_SNAPSHOT.lock"
        lock.write_text("someone else")
        with self.assertRaises(runner.RunLockedError):
            with runner.RunLock(lock):
                pass
        self.assertEqual(lock.read_text(), "someone else")


class CommandTests(TempDirTestCase):
    def parsed(self, **kwargs):
        defaults = {"config": str(self.base / "DAILY_SNAPSHOT_CONFIG.json"), "init_config": False, "once": False, "force": False, "watch": False}
        defaults.update(kwargs)
        return argparse.Namespace(**defaults)

    def test_exit_codes(self):
        make_project(self.base, "proj")
        self.assertEqual(runner.run_daily_command(self.parsed(init_config=True)), 0)
        self.assertEqual(runner.run_daily_command(self.parsed(init_config=True)), 1)
        write_config(self.base / "DAILY_SNAPSHOT_CONFIG.json")
        self.assertEqual(runner.run_daily_command(self.parsed(once=True)), 0)
        self.assertEqual(runner.run_daily_command(self.parsed(once=True)), 0)
        write_config(self.base / "DAILY_SNAPSHOT_CONFIG.json", jobs=[{"name": "Bad", "source_folder": "gone"}])
        self.assertEqual(runner.run_daily_command(self.parsed(once=True)), 1)
        with runner.RunLock(self.base / "DAILY_SNAPSHOT.lock"):
            self.assertEqual(runner.run_daily_command(self.parsed(once=True)), 3)
        (self.base / "DAILY_SNAPSHOT_CONFIG.json").write_text("{nope")
        self.assertEqual(runner.run_daily_command(self.parsed(once=True)), 1)
        self.assertEqual(runner.run_daily_command(self.parsed(config=str(self.base / "absent.json"), once=True)), 1)
        self.assertEqual(runner.run_daily_command(self.parsed()), 0)


class WatcherTests(TempDirTestCase):
    def watch(self, results):
        """Run the watcher for two loops with a run on the first; return what should_run_now saw."""
        seen = []
        days = iter(["2026-12-16"])

        def spy(config, last_loop_date, last_failure=None, now=None):
            seen.append((last_loop_date, last_failure))
            return len(seen) == 1

        sleeps = []

        def fake_sleep(_seconds):
            sleeps.append(1)
            if len(sleeps) >= 2:
                raise KeyboardInterrupt()

        with mock.patch.object(runner, "load_config", return_value=runner.DailySnapshotConfig()), \
                mock.patch.object(runner, "should_run_now", spy), \
                mock.patch.object(runner, "today_key", lambda: next(days, "2026-12-17")), \
                mock.patch.object(runner, "run_all_due_jobs", return_value=results), \
                mock.patch.object(runner.time, "sleep", fake_sleep), \
                mock.patch("builtins.print"):
            runner.watch_daily(self.base / "c.json")
        return seen

    def test_the_day_a_run_started_is_remembered_even_if_it_ends_after_midnight(self):
        seen = self.watch([{"success": True}])
        self.assertEqual(seen[1][0], "2026-12-16")
        self.assertIsNone(seen[1][1])

    def test_a_failed_job_is_retried_later_and_does_not_mark_the_day_done(self):
        seen = self.watch([{"success": False, "error": "x"}])
        self.assertIsNone(seen[1][0])
        self.assertIsInstance(seen[1][1], datetime.datetime)


class ScheduleTests(unittest.TestCase):
    def at(self, day, hour, minute=0):
        return datetime.datetime(2026, 12, day, hour, minute).astimezone()

    def test_due_from_the_run_time_onward_once_per_day(self):
        self.assertFalse(daily_due(self.at(16, 1, 59), 2, 0, "2026-12-15"))
        self.assertTrue(daily_due(self.at(16, 2, 0), 2, 0, "2026-12-15"))
        self.assertTrue(daily_due(self.at(16, 23, 59), 2, 0, "2026-12-15"))
        self.assertFalse(daily_due(self.at(16, 5), 2, 0, "2026-12-16"))
        self.assertTrue(daily_due(self.at(16, 5), 2, 0, None))

    def test_a_missed_run_happens_at_the_next_check(self):
        self.assertTrue(daily_due(self.at(17, 9), 2, 0, "2026-12-15"))

    def test_minutes_are_compared_with_hours(self):
        self.assertFalse(daily_due(self.at(16, 2, 29), 2, 30, None))
        self.assertTrue(daily_due(self.at(16, 2, 30), 2, 30, None))
        self.assertTrue(daily_due(self.at(16, 3, 0), 2, 30, None))

    def test_a_failed_attempt_waits_an_hour(self):
        failed = self.at(16, 2, 10)
        self.assertFalse(daily_due(self.at(16, 2, 40), 2, 0, None, last_failure=failed))
        self.assertTrue(daily_due(self.at(16, 3, 10), 2, 0, None, last_failure=failed))
        naive = datetime.datetime(2026, 12, 16, 2, 10)
        self.assertTrue(daily_due(self.at(16, 2, 40), 2, 0, None, last_failure=naive))

    def test_should_run_now_uses_the_configured_time_and_the_remembered_day(self):
        config = runner.DailySnapshotConfig(run_hour=23, run_minute=50)
        started_on = "2026-12-16"
        self.assertTrue(runner.should_run_now(config, None, now=self.at(16, 23, 55)))
        self.assertFalse(runner.should_run_now(config, started_on, now=self.at(16, 23, 58)))
        self.assertFalse(runner.should_run_now(config, started_on, now=self.at(17, 0, 5)))
        self.assertTrue(runner.should_run_now(config, started_on, now=self.at(17, 23, 51)))

    def test_parse_run_time(self):
        self.assertEqual(parse_run_time("2", " 30 "), (2, 30))
        self.assertEqual(parse_run_time(23, 59), (23, 59))
        for hour, minute in (("24", "0"), ("-1", "0"), ("x", "0"), ("2", "60"), ("2", ""), ("2.5", "0"), ("", "0")):
            with self.subTest(hour=hour, minute=minute):
                with self.assertRaises(ValueError):
                    parse_run_time(hour, minute)


if __name__ == "__main__":
    unittest.main()
