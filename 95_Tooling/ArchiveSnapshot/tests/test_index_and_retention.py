"""
File: tests/test_index_and_retention.py

Purpose
-------
Verify engine/snapshot_index.py (what counts as a snapshot, ordering, choosing one by name, the
  index file) and engine/retention.py (the plan, the safeguards, and the deletion). The prune tests
  include the case that, before 3.0.0, planned the removal of a whole store.

Communication / relationships
-----------------------------
Imports engine/snapshot_index.py, engine/retention.py, engine/snapshot_builder.py (to make real
  snapshots) and tests/support.py. Run by unittest discovery and by pytest in
  .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Snapshots are made with patched clocks so their folder names and created times are known; their
  created time can be rewritten in the manifest to test age rules.

Edge cases
----------
A manifest in the store root, in a year folder, in a month folder, in an attached bundle folder, in a
  misnamed folder and in a linked folder; a prune whose rules would remove every snapshot; a snapshot
  that cannot be deleted; read-only files; an undateable snapshot; empty month and year folders after a
  prune.

Known limitations
-----------------
Deleting a folder that the operating system refuses to delete is simulated by patching rmtree.

Examples
--------
    python -m unittest tests.test_index_and_retention
"""

import datetime
import json
import os
import stat
import unittest
from pathlib import Path
from unittest import mock

from support import TempDirTestCase, make_project, symlink_skip

from engine import retention, snapshot_builder
from engine.retention import RetentionPolicy, apply_retention, build_retention_report, plan_retention
from engine.settings import ArchiveSettings
from engine.snapshot_builder import create_snapshot
from engine.snapshot_index import (
    discover_snapshots,
    find_snapshot,
    list_problem_snapshots,
    snapshots_by_date,
    unique_snapshot_folder,
    write_store_index,
)

FAST = ArchiveSettings(include_zip_snapshot=False)


def make_snapshot(project: Path, date_key: str, slug: str = "120000", days_old: int | None = None):
    with mock.patch.object(snapshot_builder, "date_key_now", lambda: date_key), mock.patch.object(
        snapshot_builder, "time_slug_now", lambda: slug
    ):
        result = create_snapshot(project, FAST)
    if days_old is not None:
        created = (datetime.datetime.now().astimezone() - datetime.timedelta(days=days_old)).strftime("%Y-%m-%d %H:%M:%S %z")
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        manifest["created"] = created
        result.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return result


class DiscoveryTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.project = make_project(self.base)

    def test_snapshots_are_listed_oldest_first_with_summary_fields(self):
        b = make_snapshot(self.project, "2026-03-05")
        a = make_snapshot(self.project, "2026-01-02")
        c = make_snapshot(self.project, "2026-03-05", "130000")
        found = discover_snapshots(self.project)
        self.assertEqual([s.snapshot_dir for s in found], [a.export_dir, b.export_dir, c.export_dir])
        self.assertEqual(found[0].date_key, "2026-01-02")
        self.assertEqual(found[0].included_count, 2)
        grouped = snapshots_by_date(self.project)
        self.assertEqual({k: len(v) for k, v in grouped.items()}, {"2026-01-02": 1, "2026-03-05": 2})

    def test_manifests_outside_the_dated_layout_are_not_snapshots(self):
        real = make_snapshot(self.project, "2026-01-02")
        store = self.project / "ARCHIVE_SNAPSHOT"
        text = real.manifest_path.read_text(encoding="utf-8")
        for place in (store, store / "2026", store / "2026" / "01", store / "2026" / "01" / "misnamed", real.export_dir / "PROJECT_CONTEXT_HELPER", store / "2027" / "01" / "2026-01-02_120000"):
            place.mkdir(parents=True, exist_ok=True)
            (place / "ARCHIVE_MANIFEST.json").write_text(text, encoding="utf-8")
        self.assertEqual([s.snapshot_dir for s in discover_snapshots(self.project)], [real.export_dir])

    def test_a_linked_snapshot_folder_is_not_followed(self):
        symlink_skip(self, self.base)
        real = make_snapshot(self.project, "2026-01-02")
        month = real.export_dir.parent
        os.symlink(real.export_dir, month / "2026-01-05_000000", target_is_directory=True)
        self.assertEqual(len(discover_snapshots(self.project)), 1)

    def test_a_folder_with_a_broken_manifest_is_reported_as_a_problem_not_listed(self):
        real = make_snapshot(self.project, "2026-01-02")
        broken = real.export_dir.parent / "2026-01-09_000000"
        broken.mkdir()
        (broken / "ARCHIVE_MANIFEST.json").write_text("{not json", encoding="utf-8")
        self.assertEqual(len(discover_snapshots(self.project)), 1)
        self.assertEqual(list_problem_snapshots(self.project), [broken])

    def test_no_store_means_no_snapshots(self):
        self.assertEqual(discover_snapshots(self.project), [])
        self.assertEqual(list_problem_snapshots(self.project), [])

    def test_unique_folder_adds_a_counter(self):
        first = make_snapshot(self.project, "2026-01-02", "010101")
        with mock.patch.object(snapshot_builder, "date_key_now", lambda: "2026-01-02"), mock.patch.object(snapshot_builder, "time_slug_now", lambda: "010101"):
            self.assertEqual(unique_snapshot_folder(self.project, "2026-01-02", "010101").name, "2026-01-02_010101_2")
        self.assertTrue(first.export_dir.exists())

    def test_find_snapshot_by_name_date_latest_and_previous(self):
        a = make_snapshot(self.project, "2026-01-02", "010101")
        b = make_snapshot(self.project, "2026-01-02", "020202")
        c = make_snapshot(self.project, "2026-01-05", "010101")
        self.assertEqual(find_snapshot(self.project, "latest").snapshot_dir, c.export_dir)
        self.assertEqual(find_snapshot(self.project, "previous").snapshot_dir, b.export_dir)
        self.assertEqual(find_snapshot(self.project, "2026-01-02").snapshot_dir, b.export_dir)
        self.assertEqual(find_snapshot(self.project, "2026-01-02_010101").snapshot_dir, a.export_dir)
        with self.assertRaisesRegex(LookupError, "No snapshot named"):
            find_snapshot(self.project, "2025-01-01")

    def test_find_snapshot_with_nothing_or_one_snapshot(self):
        with self.assertRaises(LookupError):
            find_snapshot(self.project, "latest")
        make_snapshot(self.project, "2026-01-02")
        with self.assertRaisesRegex(LookupError, "no previous"):
            find_snapshot(self.project, "previous")

    def test_the_index_file_lists_every_snapshot(self):
        make_snapshot(self.project, "2026-01-02")
        make_snapshot(self.project, "2026-01-03")
        path = write_store_index(self.project)
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["snapshot_count"], 2)
        self.assertEqual([s["date_key"] for s in data["snapshots"]], ["2026-01-02", "2026-01-03"])


class RetentionTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.project = make_project(self.base)

    def make_series(self, ages):
        return [make_snapshot(self.project, f"2026-01-{i + 1:02d}", days_old=age) for i, age in enumerate(ages)]

    def test_keep_last_keeps_the_newest_and_a_dry_run_deletes_nothing(self):
        series = self.make_series([40, 30, 20, 10, 5])
        plan = plan_retention(self.project, RetentionPolicy(keep_last=2))
        self.assertEqual(plan.removed, [str(s.export_dir) for s in series[:3]])
        self.assertEqual(plan.kept, [str(s.export_dir) for s in series[3:]])
        self.assertFalse(plan.applied)
        self.assertTrue(all(s.export_dir.exists() for s in series))
        self.assertGreater(plan.freed_bytes, 0)

    def test_apply_deletes_exactly_the_planned_snapshots_and_rewrites_the_index(self):
        series = self.make_series([40, 30, 20, 10, 5])
        plan = apply_retention(self.project, RetentionPolicy(keep_last=2))
        self.assertTrue(plan.applied)
        self.assertEqual(plan.failed, [])
        self.assertEqual([s.snapshot_dir for s in discover_snapshots(self.project)], [s.export_dir for s in series[3:]])
        index = json.loads((self.project / "ARCHIVE_SNAPSHOT" / "ARCHIVE_SNAPSHOT_INDEX.json").read_text(encoding="utf-8"))
        self.assertEqual(index["snapshot_count"], 2)
        self.assertGreater(plan.freed_bytes, 0)

    def test_age_and_count_rules_add_together(self):
        series = self.make_series([100, 50, 3, 2, 1])
        plan = plan_retention(self.project, RetentionPolicy(keep_last=1, keep_within_days=10))
        self.assertEqual(plan.removed, [str(series[0].export_dir), str(series[1].export_dir)])

    def test_both_rules_off_keeps_everything(self):
        series = self.make_series([100, 50])
        plan = plan_retention(self.project, RetentionPolicy(keep_last=0, keep_within_days=0))
        self.assertEqual(plan.removed, [])
        self.assertEqual(len(plan.kept), 2)

    def test_the_newest_snapshot_is_never_removed_even_if_the_rules_say_so(self):
        series = self.make_series([100, 90, 80])
        plan = apply_retention(self.project, RetentionPolicy(keep_last=0, keep_within_days=1))
        self.assertTrue(plan.newest_protected)
        self.assertEqual(plan.kept, [str(series[-1].export_dir)])
        self.assertEqual([s.snapshot_dir for s in discover_snapshots(self.project)], [series[-1].export_dir])
        self.assertIn("never deletes the last snapshot", build_retention_report(plan))

    def test_a_snapshot_whose_time_cannot_be_read_falls_back_to_its_folder_date(self):
        series = self.make_series([100, 100])
        manifest = json.loads(series[0].manifest_path.read_text(encoding="utf-8"))
        manifest["created"] = "not a date"
        series[0].manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        plan = plan_retention(self.project, RetentionPolicy(keep_last=0, keep_within_days=5))
        self.assertEqual(plan.removed, [str(series[0].export_dir)])

    def test_a_snapshot_that_cannot_be_dated_at_all_is_kept_by_the_age_rule(self):
        series = self.make_series([100, 100, 100])
        with mock.patch.object(retention, "parse_created", return_value=None):
            plan = plan_retention(self.project, RetentionPolicy(keep_last=0, keep_within_days=5))
        self.assertEqual(plan.removed, [])
        self.assertEqual(len(plan.kept), 3)

    def test_a_stray_manifest_can_no_longer_make_a_prune_target_the_store(self):
        series = self.make_series([30, 20, 10])
        store = self.project / "ARCHIVE_SNAPSHOT"
        for place in (store, store / "2026", store / "2026" / "01"):
            (place / "ARCHIVE_MANIFEST.json").write_text(
                json.dumps({"created": "2000-01-01 00:00:00 +0000", "summary": {}}), encoding="utf-8")
        plan = apply_retention(self.project, RetentionPolicy(keep_last=1))
        self.assertEqual(plan.removed, [str(series[0].export_dir), str(series[1].export_dir)])
        self.assertTrue(store.is_dir())
        self.assertTrue(series[2].export_dir.is_dir())
        self.assertTrue((store / "ARCHIVE_SNAPSHOT_LOG.md").is_file())

    def test_a_linked_snapshot_folder_is_never_deleted(self):
        symlink_skip(self, self.base)
        series = self.make_series([30, 20])
        precious = self.base / "precious"
        precious.mkdir()
        (precious / "keep.txt").write_text("keep")
        link = series[0].export_dir.parent / "2026-01-01_000000"
        os.symlink(precious, link, target_is_directory=True)
        apply_retention(self.project, RetentionPolicy(keep_last=1))
        self.assertTrue((precious / "keep.txt").is_file())

    def test_a_snapshot_that_cannot_be_deleted_is_reported_not_counted(self):
        series = self.make_series([30, 20, 10])
        with mock.patch.object(retention, "_remove_tree", side_effect=OSError("in use")):
            plan = apply_retention(self.project, RetentionPolicy(keep_last=1))
        self.assertEqual(plan.removed, [])
        self.assertEqual(plan.failed, [str(series[0].export_dir), str(series[1].export_dir)])
        self.assertEqual(plan.freed_bytes, 0)
        self.assertTrue(all(s.export_dir.exists() for s in series))
        report = build_retention_report(plan)
        self.assertIn("could not be removed".lower(), report.lower())

    def test_read_only_files_and_folders_do_not_block_deletion(self):
        series = self.make_series([30, 10])
        doomed = series[0].export_dir
        os.chmod(doomed / "ARCHIVE_SUMMARY.md", stat.S_IREAD)
        os.chmod(doomed, stat.S_IREAD | stat.S_IEXEC)
        try:
            plan = apply_retention(self.project, RetentionPolicy(keep_last=1))
        finally:
            if doomed.exists():
                os.chmod(doomed, stat.S_IRWXU)
        self.assertEqual((plan.removed, plan.failed), ([str(doomed)], []))
        self.assertFalse(doomed.exists())

    def test_the_rmtree_handler_frees_a_read_only_item_and_retries_only_removals(self):
        folder = self.base / "locked"
        folder.mkdir()
        victim = folder / "f.txt"
        victim.write_text("x")
        os.chmod(victim, stat.S_IREAD)
        os.chmod(folder, stat.S_IREAD | stat.S_IEXEC)
        calls = []

        def unlink(path):
            calls.append(path)
            os.unlink(path)

        try:
            retention._make_writable_and_retry(unlink, str(victim), None)
            self.assertEqual(calls, [str(victim)])
            self.assertFalse(victim.exists())
            self.assertEqual(stat.S_IMODE(folder.stat().st_mode) & 0o700, 0o700)

            def scandir(path):
                calls.append(("scandir", path))

            retention._make_writable_and_retry(scandir, str(folder), None)
            self.assertEqual(len(calls), 1)
        finally:
            os.chmod(folder, stat.S_IRWXU)

    def test_empty_month_and_year_folders_are_removed_after_a_prune(self):
        old = make_snapshot(self.project, "2025-06-01", days_old=400)
        new = make_snapshot(self.project, "2026-01-01", days_old=1)
        apply_retention(self.project, RetentionPolicy(keep_last=1))
        store = self.project / "ARCHIVE_SNAPSHOT"
        self.assertFalse((store / "2025").exists())
        self.assertTrue(new.export_dir.exists())
        self.assertFalse(old.export_dir.exists())

    def test_a_store_with_no_snapshots_prunes_nothing(self):
        plan = apply_retention(self.project, RetentionPolicy(keep_last=1))
        self.assertEqual((plan.total_snapshots, plan.removed, plan.failed), (0, [], []))
        self.assertIn("None. Every snapshot is protected", build_retention_report(plan))


if __name__ == "__main__":
    unittest.main()
