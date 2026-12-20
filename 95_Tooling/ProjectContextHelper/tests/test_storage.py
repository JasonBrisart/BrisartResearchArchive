"""
File: tests/test_storage.py

Purpose
-------
Verify remembered state (application/storage.py): the window half of a custom profile (saved,
  restored, kept when the command line overwrites only the settings, tolerant of wrong types,
  ignored by settings-only readers, absent from v4.2.0 profiles), settings saved by v4.3.0 gaining
  the Brisart Custom Code file types and folders exactly once (standard and archive entries,
  last-used settings and profiles, nothing else changed, a name removed afterwards staying
  removed, odd shapes and a corrupted file skipped, a busy folder raising and changing nothing), Expert Mode (a real boolean,
  off when missing or mistyped, kept in the window half), the per-user folder on each platform,
  one-time migration from beside run.py (every file moved once, nothing overwritten, a failed
  copy keeps the original, four processes released at the same instant move each file exactly once),
  simultaneous profile saves from threads and processes all survive,
  a corrupted custom_profiles.json is never overwritten, preferences accept only real
  booleans and a list of hidden section names, failed writes leave no temp file, a stale lock is recovered, malformed history is
  ignored, record_export adds history and never raises, a v4.0.x saved worker count loads
  unchanged, and importing storage does not load the scanner, renderer, or pipeline.
  Since v4.7.0 it also verifies that settings saved by v4.6.0 gain the BCC record extensions
  (.led, .chain, .code, .history) once, in archive entries only; that settings saved before the
  overview sections load with them on; that 150 random settings survive saving and loading in a custom
  profile and in last-used settings; that profile names are trimmed, overwritten, and deleted
  cleanly; and that an entry that is not a profile is not listed.
  Since v4.8.0 it also verifies that history items with a field of the wrong type are skipped while
  keys from a newer release are ignored, that one entry can be removed, that settings saved at lists
  version 3 gain the credential names once (a name removed afterwards stays removed), and that
  settings saved before v4.8.0 load with no character limit and every expert output on.
  Since v4.9.0 it also verifies that settings saved at lists version 4 become today's archive lists
  (.exe included and no longer an excluded suffix) while standard entries only lose the excluded
  .exe, once, with .exe excluded again afterwards staying excluded; and that a v4.8.0 memory percent
  loads unchanged with no MB limit.

Communication / relationships
-----------------------------
Imports tests/support.py, application/storage.py, export/pipeline.py, and export/settings.py. Run by
  unittest discovery.

Settings / parameters
---------------------
Every test points PCH_STATE_DIR at its own temporary folder, so real state files beside
  run.py are never read or written. The process test starts four Python
  processes; the pipeline-boundary test starts one.

Edge cases
----------
The process-concurrency test relies on the O_EXCL lock file behaving the same on the test
  filesystem as on the user's.

Known limitations
-----------------
Locking on network filesystems is not tested.

Examples
--------
From the directory containing run.py:

    python -m unittest discover -s tests -p test_storage.py -v
"""

from concurrent.futures import ThreadPoolExecutor
from unittest import mock
import json
import os
import subprocess
import sys
import textwrap
import time
import unittest
from pathlib import Path

from support import APP_ROOT, IsolatedStateMixin

from export.pipeline import create_context
from export.settings import ScanSettings, settings_for_profile
from application import storage
from application.identity import STATE_FILENAMES


class StorageTests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()

    def test_concurrent_thread_profile_saves(self):
        settings = settings_for_profile("archive")
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(lambda i: storage.save_profile(f"p{i}", settings), range(24)))
        self.assertEqual(len(storage.list_profiles()), 24)

    def test_concurrent_process_profile_saves(self):
        code = (
            "import sys; sys.path.insert(0, sys.argv[1]);"
            "from application import storage; from export.settings import settings_for_profile;"
            "storage.save_profile(sys.argv[2], settings_for_profile('archive'))"
        )
        processes = [
            subprocess.Popen([sys.executable, "-c", code, str(APP_ROOT), f"proc{i}"], env=os.environ.copy())
            for i in range(4)
        ]
        for process in processes:
            self.assertEqual(process.wait(timeout=120), 0)
        self.assertEqual(len(storage.list_profiles()), 4)

    def test_corrupt_profiles_file_is_not_overwritten(self):
        self.state_dir.mkdir(parents=True)
        path = self.state_dir / "custom_profiles.json"
        path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.save_profile("Review", settings_for_profile("archive"))
        self.assertEqual(path.read_text(encoding="utf-8"), "{broken")

    def test_preferences_require_real_booleans(self):
        self.state_dir.mkdir(parents=True)
        path = self.state_dir / "app_settings.json"
        path.write_text('{"open_after_build": "false"}', encoding="utf-8")
        self.assertFalse(storage.load_preferences().open_after_build)
        path.write_text('{"open_after_build": true, "check_updates_startup": true}', encoding="utf-8")
        self.assertTrue(storage.load_preferences().open_after_build)
        path.write_text("[]", encoding="utf-8")
        self.assertEqual(storage.load_preferences(), storage.AppPreferences())

    def test_hidden_sections_preference(self):
        self.state_dir.mkdir(parents=True)
        path = self.state_dir / "app_settings.json"
        path.write_text('{"hidden_sections": ["extras_git", 3, null, "options_help"]}', encoding="utf-8")
        self.assertEqual(storage.load_preferences().hidden_sections, ("extras_git", "options_help"))
        path.write_text('{"hidden_sections": "extras_git"}', encoding="utf-8")
        self.assertEqual(storage.load_preferences().hidden_sections, ())
        storage.save_preferences(storage.AppPreferences(hidden_sections=("b", "a", "b")))
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["hidden_sections"], ["a", "b"])

    def v430_entry(self, profile):
        """The JSON of settings saved by v4.3.0: the built-in lists without any Brisart Custom Code name, and no lists_version."""
        from export.settings import BCC_GENERATED_DIRS, BCC_LANGUAGE_EXTENSIONS, BCC_RECORDED_EXTENSIONS, BCC_RESULT_EXTENSIONS
        entry = settings_for_profile(profile).to_jsonable()
        entry["include_extensions"] = sorted(
            set(entry["include_extensions"]) - BCC_LANGUAGE_EXTENSIONS - BCC_RECORDED_EXTENSIONS - BCC_RESULT_EXTENSIONS | {".bcc"})
        entry["exclude_dirs"] = sorted(set(entry["exclude_dirs"]) - BCC_GENERATED_DIRS)
        entry["include_extensions"] = sorted(set(entry["include_extensions"]) | {".zzz"})
        self.assertNotIn("lists_version", entry)
        return entry

    def write_v430_state(self, last_profile="archive", profiles=None):
        self.state_dir.mkdir(parents=True, exist_ok=True)
        (self.state_dir / "last_export_settings.json").write_text(json.dumps(self.v430_entry(last_profile), indent=2), encoding="utf-8")
        entries = {name: {**self.v430_entry(profile), "window": {"open_after_build": True, "hidden_sections": [], "project_folder": "/p"}}
                   for name, profile in (profiles or {}).items()}
        if entries:
            (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": entries}, indent=2), encoding="utf-8")

    def test_saved_archive_settings_gain_the_bcc_lists_once(self):
        from export.settings import ARCHIVE_EXTENSIONS, BCC_GENERATED_DIRS
        self.write_v430_state("archive", {"Lab": "archive"})
        before = json.loads((self.state_dir / "last_export_settings.json").read_text(encoding="utf-8"))
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings", "1 custom profile"])
        last = json.loads((self.state_dir / "last_export_settings.json").read_text(encoding="utf-8"))
        self.assertEqual(last["lists_version"], 5)
        self.assertEqual(set(last["include_extensions"]), ARCHIVE_EXTENSIONS | {".zzz"})
        self.assertEqual(set(last["exclude_dirs"]), set(before["exclude_dirs"]) | BCC_GENERATED_DIRS)
        self.assertEqual({k: v for k, v in last.items() if k not in ("include_extensions", "exclude_dirs", "lists_version")},
                         {k: v for k, v in before.items() if k not in ("include_extensions", "exclude_dirs")}, "nothing else changes")
        loaded = storage.load_last_settings()
        self.assertTrue({".bccdoc", ".args", ".sha256", ".zzz"} <= loaded.include_extensions and ".bcc-runlog" in loaded.exclude_dirs)
        profile = json.loads((self.state_dir / "custom_profiles.json").read_text(encoding="utf-8"))["profiles"]["Lab"]
        self.assertEqual(profile["window"], {"open_after_build": True, "hidden_sections": [], "project_folder": "/p"})
        self.assertEqual(storage.load_profile("Lab").include_extensions, ARCHIVE_EXTENSIONS | {".zzz"})
        files = {name: (self.state_dir / name).read_bytes() for name in ("last_export_settings.json", "custom_profiles.json")}
        self.assertEqual(storage.upgrade_saved_lists_once(), [])
        self.assertEqual(files, {name: (self.state_dir / name).read_bytes() for name in files}, "the second run changes nothing")

    def test_saved_standard_settings_gain_only_the_language_extensions(self):
        from export.settings import BCC_GENERATED_DIRS, BCC_LANGUAGE_EXTENSIONS, BCC_RECORDED_EXTENSIONS
        self.write_v430_state("standard", {"Quick": "standard", "Deep": "archive"})
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings", "2 custom profiles"])
        quick = storage.load_profile("Quick")
        self.assertTrue(BCC_LANGUAGE_EXTENSIONS <= quick.include_extensions and BCC_GENERATED_DIRS <= quick.exclude_dirs)
        self.assertFalse(BCC_RECORDED_EXTENSIONS & quick.include_extensions)
        self.assertFalse(BCC_RECORDED_EXTENSIONS & storage.load_last_settings().include_extensions)
        self.assertTrue(BCC_RECORDED_EXTENSIONS <= storage.load_profile("Deep").include_extensions)

    def test_settings_saved_by_v440_gain_only_the_result_extensions(self):
        from export.settings import ARCHIVE_EXTENSIONS, BCC_RESULT_EXTENSIONS, STANDARD_EXTENSIONS
        self.state_dir.mkdir(parents=True)
        archive = settings_for_profile("archive").to_jsonable()
        archive["include_extensions"] = sorted(set(archive["include_extensions"]) - BCC_RESULT_EXTENSIONS - {".exit"})
        standard = settings_for_profile("standard").to_jsonable()
        (self.state_dir / "last_export_settings.json").write_text(json.dumps({**archive, "lists_version": 1}), encoding="utf-8")
        (self.state_dir / "custom_profiles.json").write_text(
            json.dumps({"profiles": {"Quick": {**standard, "lists_version": 1}}}), encoding="utf-8")
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings", "1 custom profile"])
        self.assertEqual(storage.load_last_settings().include_extensions, ARCHIVE_EXTENSIONS - {".exit"},
                         "a name removed under v4.4.0 stays removed; only .out and .err are added")
        self.assertEqual(storage.load_profile("Quick").include_extensions, STANDARD_EXTENSIONS)

    def test_settings_saved_by_v460_gain_the_bcc_record_extensions_once(self):
        from export.settings import ARCHIVE_EXTENSIONS, BCC_RECORD_EXTENSIONS, STANDARD_EXTENSIONS
        self.state_dir.mkdir(parents=True)
        archive = settings_for_profile("archive").to_jsonable()
        archive["include_extensions"] = sorted(set(archive["include_extensions"]) - BCC_RECORD_EXTENSIONS - {".exit"})
        for flag in ("include_table_of_contents", "include_export_settings", "include_type_summary", "include_largest_files"):
            archive.pop(flag)
        standard = settings_for_profile("standard").to_jsonable()
        (self.state_dir / "last_export_settings.json").write_text(json.dumps({**archive, "lists_version": 2}), encoding="utf-8")
        (self.state_dir / "custom_profiles.json").write_text(
            json.dumps({"profiles": {"Quick": {**standard, "lists_version": 2}, "Done": {**archive, "lists_version": 3}}}), encoding="utf-8")
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings", "2 custom profiles"])
        last = storage.load_last_settings()
        self.assertEqual(last.include_extensions, ARCHIVE_EXTENSIONS - {".exit"}, "a name removed by hand stays removed; the four record types are added")
        self.assertTrue({".led", ".chain", ".code", ".history"} <= last.include_extensions)
        self.assertEqual(storage.load_profile("Quick").include_extensions, STANDARD_EXTENSIONS, "standard entries gain no record extension")
        self.assertFalse(BCC_RECORD_EXTENSIONS & storage.load_profile("Done").include_extensions, "an entry at version 3 gains no record extension")
        self.assertEqual(storage.upgrade_saved_lists_once(), [])

    def test_settings_saved_before_the_overview_sections_load_with_them_on(self):
        old = settings_for_profile("standard").to_jsonable()
        for flag in ("include_table_of_contents", "include_export_settings", "include_type_summary", "include_largest_files"):
            old.pop(flag)
        loaded = ScanSettings.from_jsonable(old)
        self.assertTrue(loaded.include_table_of_contents and loaded.include_export_settings and loaded.include_type_summary and loaded.include_largest_files,
                        "a key a file does not mention takes the raw default, like every other output section")
        self.assertFalse(ScanSettings.from_jsonable({**old, "include_largest_files": False}).include_largest_files)
        self.assertTrue(ScanSettings.from_jsonable({**old, "include_largest_files": "no"}).include_largest_files, "only a real boolean counts")
        self.assertEqual(ScanSettings.from_jsonable(settings_for_profile("archive").to_jsonable()), settings_for_profile("archive"))

    def test_a_name_removed_after_the_upgrade_stays_removed(self):
        self.write_v430_state("archive", {"Lab": "archive"})
        storage.upgrade_saved_lists_once()
        trimmed = storage.load_profile("Lab")
        trimmed.include_extensions.discard(".exit")
        trimmed.exclude_dirs.discard(".bcc-tmp")
        storage.save_profile("Lab", trimmed)
        storage.save_last_settings(trimmed)
        self.assertEqual(storage.upgrade_saved_lists_once(), [])
        for loaded in (storage.load_profile("Lab"), storage.load_last_settings()):
            self.assertNotIn(".exit", loaded.include_extensions)
            self.assertNotIn(".bcc-tmp", loaded.exclude_dirs)
        raw = json.loads((self.state_dir / "custom_profiles.json").read_text(encoding="utf-8"))["profiles"]["Lab"]
        self.assertEqual(raw["lists_version"], 5)
        self.assertNotIn("lists_version", settings_for_profile("archive").to_jsonable(), "the exported settings file has no marker")

    def test_upgrade_skips_what_it_cannot_read_and_never_raises_on_bad_shapes(self):
        self.state_dir.mkdir(parents=True)
        self.assertEqual(storage.upgrade_saved_lists_once(), [])
        (self.state_dir / "custom_profiles.json").write_text("{not json", encoding="utf-8")
        (self.state_dir / "last_export_settings.json").write_text(json.dumps(self.v430_entry("archive")), encoding="utf-8")
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings"])
        self.assertEqual((self.state_dir / "custom_profiles.json").read_text(encoding="utf-8"), "{not json", "a corrupted file is not rewritten")
        odd = {"Text": {**self.v430_entry("archive"), "include_extensions": ".py"}, "Number": 7,
               "Mixed": {**self.v430_entry("archive"), "exclude_dirs": ["a", 3]}, "Marked": {**self.v430_entry("archive"), "lists_version": 5},
               "Boolean": {**self.v430_entry("archive"), "lists_version": True}}
        (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": odd}), encoding="utf-8")
        self.assertEqual(storage.upgrade_saved_lists_once(), ["3 custom profiles"])
        after = json.loads((self.state_dir / "custom_profiles.json").read_text(encoding="utf-8"))["profiles"]
        self.assertEqual(after["Text"]["include_extensions"], ".py", "a list that is not a list is left alone")
        self.assertEqual(after["Number"], 7)
        self.assertEqual(after["Mixed"]["exclude_dirs"], ["a", 3])
        self.assertNotIn(".bccdoc", after["Marked"]["include_extensions"], "an entry that already has its version is left alone")
        self.assertIn(".bccdoc", after["Boolean"]["include_extensions"], "true is not a version")

    def test_a_busy_settings_folder_raises_and_changes_nothing(self):
        self.write_v430_state("archive", {"Lab": "archive"})
        before = {name: (self.state_dir / name).read_bytes() for name in ("last_export_settings.json", "custom_profiles.json")}
        with mock.patch.object(storage, "LOCK_TIMEOUT_SECONDS", 0.2):
            (self.state_dir / storage.LOCK_FILENAME).write_text("held", encoding="utf-8")
            with self.assertRaises(TimeoutError):
                storage.upgrade_saved_lists_once()
        self.assertEqual(before, {name: (self.state_dir / name).read_bytes() for name in before})

    def test_expert_mode_preference_requires_a_real_boolean_and_defaults_off(self):
        self.state_dir.mkdir(parents=True)
        path = self.state_dir / "app_settings.json"
        path.write_text('{"expert_mode": "true"}', encoding="utf-8")
        self.assertFalse(storage.load_preferences().expert_mode)
        path.write_text('{"expert_mode": true, "check_updates_startup": true}', encoding="utf-8")
        self.assertTrue(storage.load_preferences().expert_mode)
        path.write_text('{"open_after_build": true}', encoding="utf-8")
        self.assertEqual(storage.load_preferences(), storage.AppPreferences(open_after_build=True, expert_mode=False))
        storage.save_preferences(storage.AppPreferences(expert_mode=True))
        self.assertIs(json.loads(path.read_text(encoding="utf-8"))["expert_mode"], True)
        self.assertTrue(storage.load_preferences().expert_mode)

    def test_expert_mode_is_part_of_the_profile_window_half(self):
        settings = settings_for_profile("archive")
        storage.save_profile("Lab", settings, window=storage.ProfileWindow(storage.AppPreferences(False, (), True), "/labs"))
        self.assertTrue(storage.load_profile_window("Lab").preferences.expert_mode)
        entry = {**settings.to_jsonable(), "window": {"open_after_build": True, "hidden_sections": [], "project_folder": ""}}
        (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": {"Old": entry}}), encoding="utf-8")
        self.assertEqual(storage.load_profile_window("Old"), storage.ProfileWindow(storage.AppPreferences(True, (), False), ""))
        self.assertEqual(storage.load_profile("Old"), settings)

    def test_profile_window_half_round_trips_and_survives_settings_only_saves(self):
        settings = settings_for_profile("archive")
        window = storage.ProfileWindow(storage.AppPreferences(True, ("options_help", "extras_git", "options_help")), "/labs/alice")
        storage.save_profile("Alice", settings, window=window)
        loaded = storage.load_profile_window("Alice")
        self.assertEqual(loaded, storage.ProfileWindow(storage.AppPreferences(True, ("extras_git", "options_help")), "/labs/alice"))
        self.assertEqual(storage.load_profile("Alice"), settings)
        changed = settings_for_profile("standard")
        storage.save_profile("Alice", changed)
        self.assertEqual(storage.load_profile("Alice"), changed)
        self.assertEqual(storage.load_profile_window("Alice"), loaded)
        storage.save_profile("Alice", changed, window=storage.ProfileWindow(storage.AppPreferences(), ""))
        self.assertEqual(storage.load_profile_window("Alice"), storage.ProfileWindow(storage.AppPreferences(False, ()), ""))
        storage.save_profile("Plain", settings)
        self.assertIsNone(storage.load_profile_window("Plain"))
        self.assertIsNone(storage.load_profile_window("Missing"))

    def test_profile_window_parsing_ignores_wrong_types(self):
        entry = settings_for_profile("archive").to_jsonable()
        entry["window"] = {"open_after_build": "yes", "hidden_sections": ["a", 3, None], "expert_mode": "yes", "project_folder": 7}
        self.state_dir.mkdir(parents=True)
        (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": {"Odd": entry, "NotADict": {**entry, "window": [1]}}}), encoding="utf-8")
        self.assertEqual(storage.load_profile_window("Odd"), storage.ProfileWindow(storage.AppPreferences(False, ("a",)), ""))
        self.assertIsNone(storage.load_profile_window("NotADict"))

    def test_settings_readers_ignore_the_window_half_and_v420_profiles_still_load(self):
        settings = settings_for_profile("archive")
        entry = {**settings.to_jsonable(), "window": {"open_after_build": True, "hidden_sections": ["x"], "project_folder": "/p"}}
        self.assertEqual(ScanSettings.from_jsonable(entry), settings)
        self.state_dir.mkdir(parents=True)
        (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": {"Old": settings.to_jsonable()}}), encoding="utf-8")
        self.assertEqual(storage.load_profile("Old"), settings)
        self.assertIsNone(storage.load_profile_window("Old"))

    @staticmethod
    def random_settings(rng):
        """A valid ScanSettings with every field varied, so a new field that is forgotten somewhere shows up."""
        extensions = [".py", ".md", ".bcc", ".led", ".x1", ".env.example", ".a_b"]
        names = ["build", "node modules", "S\u00e9ance", "a-b", ".hidden", "x y", "\u00fc\u00f1\u00ed"]
        settings = settings_for_profile(rng.choice(["standard", "archive"]))
        settings.include_extensions = set(rng.sample(extensions, rng.randint(1, 5)))
        settings.exclude_dirs = set(rng.sample(names, rng.randint(0, 4)))
        settings.exclude_files = set(rng.sample(names, rng.randint(0, 3)))
        settings.exclude_suffixes = set(rng.sample(extensions, rng.randint(0, 3)))
        settings.max_file_bytes = rng.choice([1, 489, 1000, 250_000, 2_000_000, 123_456_789])
        settings.max_total_bytes = rng.choice([1, 999, 5_000_000, 10 ** 10])
        settings.skipped_details_limit = rng.choice([0, 7, 1000])
        settings.git_state_commit_limit = rng.choice([0, 1, 5, 99])
        settings.workers = rng.choice(["auto", 1, 2, 3])
        settings.archive_depth = rng.choice([1, 2, 10, 99, "unlimited"])
        settings.output_dir_name = rng.choice(["PROJECT_CONTEXT_EXPORTS", "my exports", "out/deep"])
        for name in ScanSettings.__dataclass_fields__:
            if isinstance(getattr(settings, name), bool):
                setattr(settings, name, rng.random() < 0.5)
        return settings

    def test_every_field_of_a_custom_profile_survives_saving_and_loading(self):
        import random
        rng = random.Random(2026)
        for index in range(150):
            settings = self.random_settings(rng)
            with self.subTest(index=index):
                storage.save_profile("Roundtrip", settings)
                self.assertEqual(storage.load_profile("Roundtrip"), settings)
                storage.save_last_settings(settings)
                self.assertEqual(storage.load_last_settings(), settings)
        self.assertEqual(storage.list_profiles(), ["Roundtrip"])
        fields = set(ScanSettings.__dataclass_fields__)
        self.assertEqual(set(settings_for_profile("archive").to_jsonable()), fields, "to_jsonable writes every field")

    def test_profiles_are_trimmed_overwritten_and_deleted_cleanly(self):
        first, second = settings_for_profile("archive"), settings_for_profile("standard")
        storage.save_profile("  Lab One  ", first)
        self.assertEqual(storage.list_profiles(), ["Lab One"])
        self.assertEqual(storage.load_profile("Lab One"), first)
        self.assertEqual(storage.load_profile("  Lab One"), first)
        storage.save_profile("Lab One", second)
        self.assertEqual(storage.list_profiles(), ["Lab One"], "saving over a name replaces it")
        self.assertEqual(storage.load_profile("Lab One"), second)
        storage.save_profile("S\u00e9ance \u2603", first)
        self.assertEqual(storage.list_profiles(), ["Lab One", "S\u00e9ance \u2603"])
        self.assertTrue(storage.delete_profile(" Lab One "))
        self.assertFalse(storage.delete_profile("Lab One"))
        self.assertIsNone(storage.load_profile("Lab One"))
        for reserved in ("standard", "ARCHIVE", " Archive "):
            with self.assertRaises(ValueError):
                storage.save_profile(reserved, first)
        with self.assertRaises(ValueError):
            storage.save_profile("   ", first)
        self.assertEqual(storage.list_profiles(), ["S\u00e9ance \u2603"])

    def test_an_entry_that_is_not_a_profile_is_not_listed(self):
        self.state_dir.mkdir(parents=True)
        good = settings_for_profile("archive").to_jsonable()
        (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": {"Good": good, "Number": 7, "Text": "x", "List": [1]}}), encoding="utf-8")
        self.assertEqual(storage.list_profiles(), ["Good"], "the others could never be loaded")
        self.assertEqual(storage.load_profile("Good"), settings_for_profile("archive"))
        self.assertIsNone(storage.load_profile("Number"))

    def test_failed_atomic_write_leaves_no_temp_file(self):
        with mock.patch("application.storage.os.replace", side_effect=OSError("fixture")):
            with self.assertRaises(OSError):
                storage.save_profile("Review", settings_for_profile("archive"))
        self.assertEqual([p.name for p in self.state_dir.iterdir()], [])

    def test_stale_lock_is_recovered(self):
        self.state_dir.mkdir(parents=True)
        lock = self.state_dir / storage.LOCK_FILENAME
        lock.write_text("999999", encoding="utf-8")
        old = lock.stat().st_mtime - 120
        os.utime(lock, (old, old))
        storage.save_profile("Review", settings_for_profile("archive"))
        self.assertEqual(storage.list_profiles(), ["Review"])

    def test_history_ignores_bad_shapes(self):
        self.state_dir.mkdir(parents=True)
        (self.state_dir / "build_history.json").write_text('{"not": "a list"}', encoding="utf-8")
        self.assertEqual(storage.load_history(), [])
        (self.state_dir / "build_history.json").write_text('[1, "x", null]', encoding="utf-8")
        self.assertEqual(storage.load_history(), [])

    def test_record_export_adds_history_and_never_raises(self):
        project = self.base / "project"
        project.mkdir()
        (project / "a.py").write_text("x = 1\n", encoding="utf-8")
        settings = settings_for_profile("standard")
        result = create_context(project, settings)
        storage.record_export(result, settings)
        entry = storage.load_history()[0]
        self.assertEqual((entry.profile, entry.included_count, entry.export_dir), ("standard", 1, str(result.export_dir)))
        with mock.patch("application.storage.append_history_entry", side_effect=TimeoutError("busy")):
            storage.record_export(result, settings)

    def test_storage_does_not_load_the_export_pipeline(self):
        code = (
            f"import sys; sys.path.insert(0, {str(APP_ROOT)!r}); import application.storage;"
            "loaded = [m for m in ('export.pipeline', 'export.scan', 'export.render') if m in sys.modules];"
            "assert not loaded, loaded"
        )
        self.assertEqual(subprocess.run([sys.executable, "-c", code]).returncode, 0)

    def test_per_user_state_folder_by_platform(self):
        home = Path("/home/jason")
        expected = lambda root: Path(root) / "Brisart Research Archive" / "Project Context Helper"
        self.assertEqual(storage.per_user_state_dir("nt", "win32", {"APPDATA": "/u/AppData/Roaming"}, home), expected("/u/AppData/Roaming"))
        self.assertEqual(storage.per_user_state_dir("nt", "win32", {}, home), expected(home / "AppData" / "Roaming"))
        self.assertEqual(storage.per_user_state_dir("posix", "darwin", {}, home), expected(home / "Library" / "Application Support"))
        self.assertEqual(storage.per_user_state_dir("posix", "linux", {"XDG_CONFIG_HOME": "/cfg"}, home), expected("/cfg"))
        self.assertEqual(storage.per_user_state_dir("posix", "linux", {}, home), expected(home / ".config"))

    def test_default_state_folder_is_per_user_not_beside_run_py(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("PCH_STATE_DIR", None)
            self.assertEqual(storage.application_dir(), storage.per_user_state_dir())
            self.assertNotEqual(storage.application_dir(), APP_ROOT)
            self.assertEqual(storage.legacy_state_dir(), APP_ROOT)
            self.assertTrue((APP_ROOT / "run.py").is_file())

    def migration_fixture(self):
        legacy, target = self.base / "legacy", self.base / "AppData" / "Brisart Research Archive" / "Project Context Helper"
        legacy.mkdir()
        contents = {name: f'{{"name": "{name}"}}\n'.encode("utf-8") for name in STATE_FILENAMES}
        for name, data in contents.items():
            (legacy / name).write_bytes(data)
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PCH_STATE_DIR", None)
        patch = mock.patch.object(storage, "per_user_state_dir", return_value=target)
        patch.start()
        self.addCleanup(patch.stop)
        return legacy, target, contents

    def test_migration_moves_every_state_file_once(self):
        legacy, target, contents = self.migration_fixture()
        self.assertEqual(storage.migrate_legacy_state(legacy), list(STATE_FILENAMES))
        for name, data in contents.items():
            self.assertEqual((target / name).read_bytes(), data)
            self.assertFalse((legacy / name).exists())
        self.assertEqual(storage.migrate_legacy_state(legacy), [])
        self.assertEqual(sorted(p.name for p in target.iterdir()), sorted(STATE_FILENAMES))

    def test_migration_never_overwrites_newer_state(self):
        legacy, target, contents = self.migration_fixture()
        target.mkdir(parents=True)
        (target / "custom_profiles.json").write_text('{"newer": true}', encoding="utf-8")
        moved = storage.migrate_legacy_state(legacy)
        self.assertNotIn("custom_profiles.json", moved)
        self.assertEqual(json.loads((target / "custom_profiles.json").read_text(encoding="utf-8")), {"newer": True})
        self.assertTrue((legacy / "custom_profiles.json").exists())

    def test_migration_is_skipped_for_explicit_folder_and_same_folder(self):
        legacy, target, contents = self.migration_fixture()
        with mock.patch.dict(os.environ, {"PCH_STATE_DIR": str(self.base / "chosen")}):
            self.assertEqual(storage.migrate_legacy_state(legacy), [])
        self.assertTrue(all((legacy / name).exists() for name in STATE_FILENAMES))
        self.assertFalse((self.base / "chosen").exists() or target.exists())
        with mock.patch.object(storage, "per_user_state_dir", return_value=legacy):
            self.assertEqual(storage.migrate_legacy_state(legacy), [])

    def test_failed_copy_keeps_the_original(self):
        legacy, target, contents = self.migration_fixture()
        with mock.patch.object(storage, "_atomic_copy", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                storage.migrate_legacy_state(legacy)
        self.assertTrue(all((legacy / name).read_bytes() == contents[name] for name in STATE_FILENAMES))
        self.assertFalse(any((target / name).exists() for name in STATE_FILENAMES))

    def test_simultaneous_processes_move_each_file_exactly_once(self):
        legacy, target, contents = self.migration_fixture()
        # Copying a tiny file takes microseconds, so without help the processes would finish one
        # after another even without the lock. Each one therefore pauses inside the copy, and
        # all four wait at a gate until every one has started, so they overlap unless the lock
        # really serializes them.
        gate = self.base / "gate"
        gate.mkdir()
        code = textwrap.dedent("""
            import json, os, sys, time
            sys.path.insert(0, sys.argv[1])
            from pathlib import Path
            from application import storage
            real_copy = storage._atomic_copy
            storage._atomic_copy = lambda source, destination: (time.sleep(0.15), real_copy(source, destination))[1]
            gate = Path(sys.argv[3])
            (gate / f"ready{os.getpid()}").touch()
            while not (gate / "go").exists():
                time.sleep(0.05)
            print(json.dumps(storage.migrate_legacy_state(Path(sys.argv[2]))))
        """)
        env = {k: v for k, v in os.environ.items() if k != "PCH_STATE_DIR"}
        home = str(self.base / "home")
        env.update(APPDATA=home, XDG_CONFIG_HOME=home, HOME=home, USERPROFILE=home)
        processes = [
            subprocess.Popen([sys.executable, "-c", code, str(APP_ROOT), str(legacy), str(gate)], env=env, stdout=subprocess.PIPE, text=True)
            for _ in range(4)
        ]
        deadline = time.monotonic() + 60
        while len(list(gate.glob("ready*"))) < 4 and time.monotonic() < deadline:
            time.sleep(0.05)
        (gate / "go").touch()
        moved = [name for p in processes for name in json.loads(p.communicate()[0] or "[]")]
        self.assertTrue(all(p.returncode == 0 for p in processes))
        self.assertEqual(sorted(moved), sorted(STATE_FILENAMES))
        final = Path(home) / "Brisart Research Archive" / "Project Context Helper"
        self.assertEqual({p.name: p.read_bytes() for p in final.iterdir() if not p.name.startswith(".pch-")}, contents)
        self.assertFalse(any((legacy / name).exists() for name in STATE_FILENAMES))

    def test_saved_v40_settings_keep_explicit_workers(self):
        self.state_dir.mkdir(parents=True)
        legacy = settings_for_profile("archive").to_jsonable()
        legacy["workers"] = 4
        (self.state_dir / "last_export_settings.json").write_text(json.dumps(legacy), encoding="utf-8")
        self.assertEqual(storage.load_last_settings().workers, 4)


if __name__ == "__main__":
    unittest.main()


class StorageV480Tests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()
        self.state_dir.mkdir(parents=True)

    def entry(self, **changes):
        item = {"created": "2026-12-19 12:00:00 -0500", "root": "/p", "profile": "archive", "export_dir": "/p/out",
                "included_count": 3, "skipped_count": 1, "total_included_bytes": 99, "git_branch": "", "git_commit_short": ""}
        item.update(changes)
        return item

    def test_history_items_with_wrong_types_are_skipped_and_new_keys_are_ignored(self):
        items = [self.entry(), self.entry(export_dir=["/x"]), self.entry(included_count="3"), self.entry(skipped_count=True),
                 {k: v for k, v in self.entry().items() if k != "root"}, self.entry(added_by_a_later_release=1), "text", 5]
        (self.state_dir / "build_history.json").write_text(json.dumps(items), encoding="utf-8")
        entries = storage.load_history()
        self.assertEqual(len(entries), 2, entries)
        self.assertTrue(all(isinstance(e.export_dir, str) and type(e.included_count) is int for e in entries))

    def test_one_entry_can_be_removed(self):
        first, second = (storage.HistoryEntry(**self.entry(export_dir=name)) for name in ("/a", "/b"))
        storage.append_history_entry(first)
        storage.append_history_entry(second)
        self.assertTrue(storage.remove_history_entry(first))
        self.assertEqual(storage.load_history(), [second])
        self.assertFalse(storage.remove_history_entry(first), "removing it again finds nothing")

    def test_settings_saved_at_version_3_gain_the_credential_names_once(self):
        from export.settings import CREDENTIAL_FILES, CREDENTIAL_SUFFIXES
        saved = settings_for_profile("standard").to_jsonable()
        saved["exclude_files"] = sorted(set(saved["exclude_files"]) - CREDENTIAL_FILES)
        saved["exclude_suffixes"] = sorted(set(saved["exclude_suffixes"]) - CREDENTIAL_SUFFIXES)
        (self.state_dir / "last_export_settings.json").write_text(json.dumps({**saved, "lists_version": 3}), encoding="utf-8")
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings"])
        loaded = storage.load_last_settings()
        self.assertTrue(CREDENTIAL_FILES <= loaded.exclude_files and CREDENTIAL_SUFFIXES <= loaded.exclude_suffixes)
        loaded.exclude_files.discard("secrets.json")
        storage.save_last_settings(loaded)
        self.assertEqual(storage.upgrade_saved_lists_once(), [])
        self.assertNotIn("secrets.json", storage.load_last_settings().exclude_files, "a name removed afterwards stays removed")

    def test_settings_saved_at_version_4_include_programs_once(self):
        archive = {**settings_for_profile("archive").to_jsonable(), "lists_version": 4}
        archive["include_extensions"] = sorted(set(archive["include_extensions"]) - {".exe"})
        archive["exclude_suffixes"] = sorted(set(archive["exclude_suffixes"]) | {".exe"})
        standard = {**settings_for_profile("standard").to_jsonable(), "lists_version": 4}
        standard["exclude_suffixes"] = sorted(set(standard["exclude_suffixes"]) | {".exe"})
        (self.state_dir / "last_export_settings.json").write_text(json.dumps(archive), encoding="utf-8")
        (self.state_dir / "custom_profiles.json").write_text(json.dumps({"profiles": {"Quick": standard}}), encoding="utf-8")
        self.assertEqual(storage.upgrade_saved_lists_once(), ["last-used settings", "1 custom profile"])
        last = storage.load_last_settings()
        self.assertEqual(last, settings_for_profile("archive"), "a v4.8.0 archive entry becomes today's archive lists")
        quick = storage.load_profile("Quick")
        self.assertNotIn(".exe", quick.exclude_suffixes)
        self.assertNotIn(".exe", quick.include_extensions, "standard entries do not gain programs")
        last.exclude_suffixes.add(".exe")
        storage.save_last_settings(last)
        self.assertEqual(storage.upgrade_saved_lists_once(), [])
        self.assertIn(".exe", storage.load_last_settings().exclude_suffixes, ".exe excluded again afterwards stays excluded")

    def test_settings_saved_before_v490_keep_their_memory_percent(self):
        old = {**settings_for_profile("archive").to_jsonable(), "max_memory_percent": 35}
        old.pop("max_memory_mb")
        loaded = ScanSettings.from_jsonable(old)
        self.assertEqual((loaded.max_memory_percent, loaded.max_memory_mb), (35, 0))

    def test_settings_saved_before_v480_load_with_no_limit_and_every_output_on(self):
        old = settings_for_profile("archive").to_jsonable()
        for key in ("max_context_chars", "include_export_summary", "include_completeness_check", "include_skip_summary",
                    "write_manifest", "write_summary_file"):
            old.pop(key)
        loaded = ScanSettings.from_jsonable(old)
        self.assertEqual(loaded, settings_for_profile("archive"))
