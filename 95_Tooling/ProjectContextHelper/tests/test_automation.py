"""
File: tests/test_automation.py

Purpose
-------
Verify the v4.8.0 safety and automation pieces: the memory limit (export/memory.py), the activity
  log (application/activity.py), and the automatic export schedule (application/schedule.py).
  The memory tests drive MemoryGuard with a fake memory reading: capture threads shrink to fit
  the headroom, the ZIP's bytes in flight stay inside their bounds, a run over the limit is slowed
  once and then stopped, an unknown machine size applies no percent limit (an MB limit still
  applies), the percentage is clamped to 1-100 and settings refuse 0 and 101, an MB limit replaces
  the percent and is never above the computer, MB below 64 is refused, and use that cannot be
  measured is reported as such instead of as a 0 MB peak. Through the real pipeline, an export over its memory limit
  publishes nothing, capture threads cut by the limit are reported as cut by memory (not by CPU
  cores), and a normal export records its memory block in the manifest and a Memory
  line in the summary. The activity log tests check that lines read newest first, in local time
  with AM/PM and the zone in letters (Windows' "Eastern Standard Time" becomes EST, a zone named by
  its offset becomes UTC+5:30), that every export writes a started line and
  a done, stopped, failed, or cancelled line, that the history is still recorded, that the log rotates at
  its size limit, and that a log that cannot be written never stops an export. The schedule
  tests check interval parsing bounds, that a damaged or mistyped schedule file loads as off,
  and when the next export is due (including a clock set backwards).

Communication / relationships
-----------------------------
Imports tests/support.py, export/memory.py, export/pipeline.py, export/settings.py,
  application/activity.py, and application/schedule.py. Run by unittest discovery.

Settings / parameters
---------------------
Every test points PCH_STATE_DIR at its own temporary folder.

Edge cases
----------
The pipeline memory test replaces MemoryGuard inside export/pipeline.py with one that reports a
  reading above the budget on every check, so it never depends on the real machine's memory.

Known limitations
-----------------
The real memory probes (GlobalMemoryStatusEx, sysctl, /proc) are only checked to return a
  positive number or None on the machine running the tests.

Examples
--------
From the directory containing run.py:

    python -m unittest discover -s tests -p test_automation.py -v
"""

from dataclasses import replace
import json
import threading
import unittest
from unittest import mock

from support import IsolatedStateMixin

from export import memory, pipeline
from export.events import BuildCancelled
from export.memory import MemoryGuard, MemoryLimitExceeded
from export.settings import ScanSettings, settings_for_profile, validate_settings
from application import activity, schedule, storage

MB = 1_000_000


def standard(**changes) -> ScanSettings:
    return replace(settings_for_profile("standard"), **changes)


class MemoryGuardTests(unittest.TestCase):
    def test_capture_threads_fit_half_the_headroom(self):
        guard = MemoryGuard(50, total=1000 * MB, usage=lambda: 100 * MB)  # budget 500, headroom 400
        per_thread = memory.BUFFERS_PER_THREAD * (2 * MB + 1)
        self.assertEqual(guard.capture_threads(32, 2 * MB), (200 * MB) // per_thread)
        self.assertEqual(guard.capture_threads(4, 2 * MB), 4)
        self.assertEqual(guard.capture_threads(32, 500 * MB), 1, "never fewer than one thread")

    def test_zip_in_flight_stays_inside_its_bounds(self):
        self.assertEqual(MemoryGuard(60, total=100_000 * MB, usage=lambda: 0).zip_in_flight(), memory.ZIP_IN_FLIGHT_MAX)
        self.assertEqual(MemoryGuard(5, total=100 * MB, usage=lambda: 4 * MB).zip_in_flight(), memory.ZIP_IN_FLIGHT_MIN)
        self.assertEqual(MemoryGuard(60, total=1000 * MB, usage=lambda: 200 * MB).zip_in_flight(), 100 * MB)

    def test_over_the_limit_slows_once_then_stops(self):
        reading = [100 * MB]
        guard = MemoryGuard(10, total=1000 * MB, usage=lambda: reading[0])
        guard.check("capturing")
        self.assertFalse(guard.throttled)
        reading[0] = 150 * MB
        guard.check("capturing")
        self.assertTrue(guard.throttled)
        self.assertEqual(guard.capture_threads(32, 1), 1)
        with self.assertRaises(MemoryLimitExceeded) as caught:
            guard.check("capturing")
        self.assertIsInstance(caught.exception, ValueError, "the GUI and CLI treat it as a stopped build")
        self.assertIn("Nothing was published", str(caught.exception))
        self.assertEqual(guard.peak, 150 * MB)

    def test_unknown_machine_size_applies_no_limit(self):
        with mock.patch.object(memory, "total_memory_bytes", return_value=None):
            guard = MemoryGuard(60, usage=lambda: 10_000 * MB)
        self.assertIsNone(guard.budget)
        guard.check()
        guard.check()
        self.assertEqual(guard.capture_threads(8, 2 * MB), 8)
        self.assertIn("could not be applied", guard.describe())

    def test_percent_runs_from_1_to_100_and_settings_refuse_the_rest(self):
        self.assertEqual(MemoryGuard(150, total=1000 * MB, usage=lambda: 0).percent, 100)
        self.assertEqual(MemoryGuard(0, total=1000 * MB, usage=lambda: 0).percent, 1)
        self.assertEqual(MemoryGuard(100, total=1000 * MB, usage=lambda: 0).budget, 1000 * MB)
        for bad in (101, 0, -5, True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_settings(standard(max_memory_percent=bad))
        for good in (1, 60, 100):
            validate_settings(standard(max_memory_percent=good))

    def test_a_limit_in_mb_replaces_the_percent(self):
        guard = MemoryGuard(10, megabytes=500, total=4000 * MB, usage=lambda: 100 * MB)
        self.assertEqual(guard.budget, 500 * MB)
        self.assertIn("of a 500 MB limit (500 MB)", guard.describe())
        self.assertEqual(MemoryGuard(10, megabytes=9000, total=4000 * MB, usage=lambda: 0).budget, 4000 * MB, "never above the computer")
        with mock.patch.object(memory, "total_memory_bytes", return_value=None):
            unknown = MemoryGuard(60, megabytes=300, usage=lambda: 0)
        self.assertEqual(unknown.budget, 300 * MB, "an MB limit applies even when the computer's size is unknown")
        for bad in (63, -1, True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_settings(standard(max_memory_mb=bad))
        validate_settings(standard(max_memory_mb=64))
        self.assertEqual(ScanSettings.from_jsonable({"max_memory_percent": 40}).max_memory_mb, 0, "v4.8.0 settings keep their percent")

    def test_unmeasured_use_is_reported_not_shown_as_zero(self):
        guard = MemoryGuard(60, total=1000 * MB, usage=lambda: None)
        guard.check("capturing")
        self.assertFalse(guard.measured)
        self.assertIn("could not be measured", guard.describe())
        self.assertNotIn("peak 0 MB", guard.describe())

    def test_real_probes_return_a_size_or_none(self):
        for value in (memory.total_memory_bytes(), memory.process_memory_bytes()):
            self.assertTrue(value is None or value > 0, value)


class PipelineMemoryTests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()
        self.project = self.base / "project"
        self.project.mkdir()
        for index in range(20):
            (self.project / f"file{index}.py").write_text(f"x = {index}\n", encoding="utf-8")

    def test_an_export_over_its_memory_limit_publishes_nothing(self):
        over = lambda percent, megabytes=0: MemoryGuard(percent, megabytes, total=100 * MB, usage=lambda: 99 * MB)
        with mock.patch.object(pipeline, "MemoryGuard", over):
            with self.assertRaises(MemoryLimitExceeded):
                pipeline.create_context(self.project, standard())
        published = [p for p in self.base.rglob("*") if p.is_file() and p.name.startswith("PROJECT_CONTEXT")]
        self.assertEqual(published, [])

    def test_threads_cut_by_the_memory_limit_are_reported_as_such(self):
        tight = lambda percent, megabytes=0: MemoryGuard(percent, megabytes, total=100 * MB, usage=lambda: 0)  # 10 MB budget at 10%
        with mock.patch.object(pipeline, "MemoryGuard", tight), mock.patch("export.settings.detect_cpu_cores", return_value=8):
            result = pipeline.create_context(self.project, standard(workers=4, max_file_bytes=2 * MB, max_memory_percent=10))
        self.assertEqual(result.capture_workers, 1)
        summary = result.summary_path.read_text(encoding="utf-8")
        self.assertIn("1 (requested 4, limited by the memory limit)", summary)
        self.assertNotIn("limited to available CPU cores", summary)

    def test_manifest_and_summary_record_memory(self):
        result = pipeline.create_context(self.project, standard(max_memory_percent=40))
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["memory"]["limit_percent"], 40)
        self.assertEqual(result.memory_percent, 40)
        self.assertGreater(result.memory_peak, 0)
        self.assertIn("Memory:", result.summary_path.read_text(encoding="utf-8"))


class ActivityLogTests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()
        self.project = self.base / "project"
        self.project.mkdir()
        (self.project / "a.py").write_text("print(1)\n", encoding="utf-8")
        self.settings = standard()

    def events(self):
        return [line.split("  ")[1] for line in reversed(activity.read_log(100))]

    def test_a_finished_export_is_logged_and_recorded_in_history(self):
        result = activity.run_export(self.project, self.settings, source="test")
        self.assertEqual(self.events(), ["EXPORT_STARTED", "EXPORT_DONE"])
        done = activity.read_log(1)[0]
        self.assertIn("source=test", done)
        self.assertIn("files=1", done)
        self.assertEqual(storage.load_history()[0].export_dir, str(result.export_dir))

    def test_stopped_and_cancelled_exports_are_logged_and_raise(self):
        with self.assertRaises(ValueError):
            activity.run_export(self.project, standard(max_memory_percent=101), source="test")
        with self.assertRaises(OSError):
            activity.run_export(self.base / "missing", self.settings, source="test")
        cancel = threading.Event()
        cancel.set()
        with self.assertRaises(BuildCancelled):
            activity.run_export(self.project, self.settings, source="test", cancel=cancel)
        self.assertEqual(self.events(), ["EXPORT_STARTED", "EXPORT_STOPPED", "EXPORT_STARTED", "EXPORT_FAILED",
                                         "EXPORT_STARTED", "EXPORT_CANCELLED"])
        self.assertEqual(storage.load_history(), [])

    def test_lines_are_newest_first_in_local_time_with_the_zone_in_letters(self):
        for index in range(3):
            activity.log("NOTE", index=index)
        lines = activity.read_log(2)
        self.assertEqual([line.rsplit("=", 1)[1] for line in lines], ["2", "1"])
        self.assertEqual(activity.read_log(0), [])
        self.assertRegex(lines[0], r"^\d{4}-\d\d-\d\d (0[1-9]|1[0-2]):\d\d:\d\d (AM|PM) \S+  NOTE  index=2$")
        self.assertNotRegex(lines[0], r" [+-]\d{4}  ")

    def test_zone_names_become_letters(self):
        import datetime

        class Zone(datetime.tzinfo):
            def __init__(self, name, minutes):
                self.name, self.minutes = name, minutes

            def tzname(self, _moment):
                return self.name

            def utcoffset(self, _moment):
                return datetime.timedelta(minutes=self.minutes)

            def dst(self, _moment):
                return datetime.timedelta(0)

        for name, minutes, wanted in (
            ("Eastern Standard Time", -300, "EST"), ("Central Daylight Time", -300, "CDT"),
            ("Pacific Standard Time", -480, "PST"), ("EST", -300, "EST"), ("+0530", 330, "UTC+5:30"), ("", -300, "UTC-5"),
        ):
            with self.subTest(name=name):
                moment = datetime.datetime(2026, 12, 19, 22, 53, 34, tzinfo=Zone(name, minutes))
                self.assertEqual(activity.zone_abbreviation(moment), wanted)
        stamp = activity.local_stamp(datetime.datetime(2026, 12, 19, 22, 53, 34, tzinfo=Zone("Eastern Standard Time", -300)))
        self.assertEqual(stamp, "2026-12-19 10:53:34 PM EST")

    def test_values_stay_on_one_line(self):
        activity.log("NOTE", reason="two\nlines  here", empty="")
        line = activity.read_log(1)[0]
        self.assertIn('reason="two lines here"', line)
        self.assertIn('empty=""', line)

    def test_log_rotates_at_its_size_limit(self):
        with mock.patch.object(activity, "MAX_LOG_BYTES", 200):
            for index in range(10):
                activity.log("NOTE", index=index)
        path = activity.log_path()
        self.assertTrue(path.with_name(path.name + ".1").exists())
        self.assertLess(path.stat().st_size, 400)
        self.assertIn("index=9", activity.read_log(1)[0])

    def test_an_unwritable_log_never_stops_an_export(self):
        activity.log_path().mkdir(parents=True)  # a folder where the log file should be
        result = activity.run_export(self.project, self.settings, source="test")
        self.assertTrue(result.context_path.exists())
        self.assertEqual(activity.read_log(), [])


class ScheduleTests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()

    def test_hours_bounds(self):
        self.assertEqual(schedule.parse_hours("6"), 6)
        self.assertEqual(schedule.parse_hours(" 0,5 "), 0.5)
        self.assertEqual(schedule.parse_hours(720), 720)
        for bad in ("0.1", "721", "nan", "inf", "", "six", True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                schedule.parse_hours(bad)

    def test_round_trip_and_damaged_files(self):
        plan = schedule.Schedule(enabled=True, every_hours=3, project_folder="C:/p", last_run=1000.0)
        schedule.save(plan)
        self.assertEqual(schedule.load(), plan)
        path = schedule.schedule_path()
        for text in ("{broken", "[1, 2]", json.dumps({"enabled": "yes", "every_hours": 0, "project_folder": 5, "last_run": -1})):
            with self.subTest(text=text):
                path.write_text(text, encoding="utf-8")
                self.assertEqual(schedule.load(), schedule.Schedule())

    def test_next_due(self):
        plan = schedule.Schedule(enabled=True, every_hours=2, project_folder="p")
        self.assertEqual(schedule.next_due(plan, 5000.0), 5000.0, "never ran: due now")
        plan.last_run = 1000.0
        self.assertEqual(schedule.next_due(plan, 2000.0), 1000.0 + 7200)
        self.assertEqual(schedule.next_due(plan, 500.0), 500.0, "clock went back: due now rather than never")
        self.assertIn("off", schedule.describe_next(schedule.Schedule()))
        self.assertIn("Choose a project folder", schedule.describe_next(schedule.Schedule(enabled=True)))

    def test_schedule_and_log_files_are_not_exported(self):
        from application.identity import ACTIVITY_LOG_FILENAME, SCHEDULE_FILENAME
        excluded = settings_for_profile("standard").exclude_files
        self.assertIn(ACTIVITY_LOG_FILENAME, excluded)
        self.assertIn(SCHEDULE_FILENAME, excluded)


if __name__ == "__main__":
    unittest.main()
