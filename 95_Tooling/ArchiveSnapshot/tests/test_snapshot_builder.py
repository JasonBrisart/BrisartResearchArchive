"""
File: tests/test_snapshot_builder.py

Purpose
-------
Verify engine/snapshot_builder.py and engine/snapshot_writer.py end to end: the files a snapshot
  contains, that the ZIP and the manifest agree, that a snapshot is built atomically (a failure or an
  interrupt leaves nothing behind), that two snapshots in the same second both survive, that a file
  that changes or vanishes while being archived is reported, and that the Project Context Helper
  bundle is attached safely.

Communication / relationships
-----------------------------
Imports engine/snapshot_builder.py, engine/snapshot_writer.py, engine/snapshot_index.py,
  engine/snapshot_check.py (to confirm a built snapshot passes its own check) and tests/support.py.
  Run by unittest discovery and by pytest in .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Tests that need a fixed time patch engine.snapshot_builder.date_key_now and time_slug_now. Failures are
  injected by patching the function that does the work (scan, zip, copy, comparison).

Edge cases
----------
Failure at three stages (scan, ZIP, records) and a KeyboardInterrupt; a stale and a fresh build folder; a file
  that changes or is deleted during the ZIP step (triggered from the progress callback, which runs
  between the scan and the ZIP); a Project Context Helper file that is a link or changes while copied;
  a change report that fails; invalid limits; a source folder inside a store.

Known limitations
-----------------
A file changing mid-read is simulated at a defined moment, not by racing real threads.

Examples
--------
    python -m unittest tests.test_snapshot_builder
"""

import hashlib
import json
import os
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from support import TempDirTestCase, make_project, symlink_skip

import version
from engine import snapshot_builder
from engine.app_info import BUILD_DIR_PREFIX
from engine.settings import ArchiveSettings
from engine.snapshot_builder import create_snapshot, remove_stale_builds
from engine.snapshot_check import check_snapshot
from engine.snapshot_index import discover_snapshots


def store_of(project: Path) -> Path:
    return project / "ARCHIVE_SNAPSHOT"


def store_contents(project: Path) -> list[str]:
    store = store_of(project)
    return sorted(str(p.relative_to(project)) for p in store.rglob("*")) if store.exists() else []


class FixedClock:
    """Patch the builder's clock so successive snapshots get chosen folder names."""

    def __init__(self, date_key="2026-01-01", slug="010101"):
        self.patches = [
            mock.patch.object(snapshot_builder, "date_key_now", lambda: date_key),
            mock.patch.object(snapshot_builder, "time_slug_now", lambda: slug),
        ]

    def __enter__(self):
        for patch in self.patches:
            patch.start()
        return self

    def __exit__(self, *exc):
        for patch in self.patches:
            patch.stop()


class SnapshotContentTests(TempDirTestCase):
    def test_a_snapshot_holds_every_record_and_a_matching_zip(self):
        project = make_project(self.base, files={"a.txt": "hello", "docs/b.txt": "world"})
        result = create_snapshot(project, ArchiveSettings(archive_name="Demo", archive_description="d"))
        folder = result.export_dir
        self.assertEqual(
            sorted(p.name for p in folder.iterdir()),
            ["ARCHIVE_FILES.zip", "ARCHIVE_MANIFEST.json", "ARCHIVE_SETTINGS.json", "ARCHIVE_SUMMARY.md", "FOLDER_TREE.txt", "HASHES.sha256"],
        )
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["manifest_version"], 2)
        self.assertEqual(manifest["app_version"], version.__version__)
        self.assertEqual(manifest["archive_name"], "Demo")
        self.assertEqual([f["relative_path"].replace("\\", "/") for f in manifest["included_files"]], ["a.txt", "docs/b.txt"])
        self.assertEqual(result.included_count, 2)
        self.assertEqual(result.total_included_bytes, 10)
        with zipfile.ZipFile(result.zip_path) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read("archive_files/a.txt"), b"hello")
            self.assertEqual(archive.read("archive_files/docs/b.txt"), b"world")
            self.assertIn("ARCHIVE_MANIFEST.json", archive.namelist())
            self.assertEqual(archive.read("ARCHIVE_MANIFEST.json"), result.manifest_path.read_bytes())
        self.assertEqual(result.manifest_sha256, hashlib.sha256(result.manifest_path.read_bytes()).hexdigest())

    def test_the_hash_list_matches_the_manifest(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        lines = result.hashes_path.read_text().splitlines()
        self.assertEqual(lines[0], f"{hashlib.sha256(b'hello').hexdigest()}  a.txt")

    def test_a_built_snapshot_passes_its_own_check(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        self.assertTrue(check_snapshot(result.export_dir)["ok"])

    def test_options_turn_outputs_off(self):
        project = make_project(self.base)
        result = create_snapshot(
            project,
            ArchiveSettings(include_zip_snapshot=False, include_hashes=False, include_folder_tree=False, include_summary=False),
        )
        self.assertEqual(
            sorted(p.name for p in result.export_dir.iterdir()),
            ["ARCHIVE_MANIFEST.json", "ARCHIVE_SETTINGS.json"],
        )
        self.assertIsNone(result.zip_path)
        self.assertIsNone(result.hashes_path)
        self.assertEqual(result.warnings, [])

    def test_progress_reports_each_stage(self):
        project = make_project(self.base)
        messages = []
        create_snapshot(project, progress=messages.append)
        self.assertEqual(messages[0], "Scanning the folder...")
        self.assertEqual(messages[-1], "Snapshot complete.")
        self.assertIn("Writing the ZIP of archived files...", messages)

    def test_the_store_log_and_index_are_updated(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        log = (store_of(project) / "ARCHIVE_SNAPSHOT_LOG.md").read_text(encoding="utf-8")
        self.assertIn(result.manifest_sha256, log)
        index = json.loads((store_of(project) / "ARCHIVE_SNAPSHOT_INDEX.json").read_text(encoding="utf-8"))
        self.assertEqual(index["snapshot_count"], 1)

    def test_the_store_is_not_scanned_into_the_next_snapshot(self):
        project = make_project(self.base)
        create_snapshot(project)
        with FixedClock("2030-01-01", "000001"):
            second = create_snapshot(project)
        manifest = json.loads(second.manifest_path.read_text(encoding="utf-8"))
        self.assertTrue(all("ARCHIVE_SNAPSHOT" not in f["relative_path"] for f in manifest["included_files"]))
        reasons = {f["relative_path"].rstrip("/\\"): f["reason"] for f in manifest["skipped_files"]}
        self.assertEqual(reasons, {"ARCHIVE_SNAPSHOT": "excluded_directory:ARCHIVE_SNAPSHOT"})

    def test_invalid_limits_fail_before_anything_is_created(self):
        project = make_project(self.base)
        with self.assertRaises(ValueError):
            create_snapshot(project, ArchiveSettings(max_file_bytes=0))
        self.assertFalse(store_of(project).exists())

    def test_a_folder_inside_a_store_is_refused(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        with self.assertRaises(ValueError):
            create_snapshot(result.export_dir)

    def test_a_missing_folder_is_refused(self):
        with self.assertRaises(FileNotFoundError):
            create_snapshot(self.base / "nope")

    def test_every_output_names_brisartresearcharchive_as_the_parent(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["repository_name"], "BrisartResearchArchive")
        self.assertIn("Part of: `BrisartResearchArchive`", result.summary_path.read_text(encoding="utf-8"))
        everything = "".join(
            path.read_text(encoding="utf-8", errors="ignore")
            for path in result.export_dir.iterdir()
            if path.is_file() and path.suffix != ".zip"
        )
        self.assertNotIn("PreservationTools", everything)


class AtomicBuildTests(TempDirTestCase):
    def assert_clean_after(self, project, patcher, exception):
        with patcher:
            with self.assertRaises(exception):
                create_snapshot(project)
        self.assertEqual(store_contents(project), [])

    def test_a_failed_scan_leaves_no_snapshot_and_no_build_folder(self):
        project = make_project(self.base)
        self.assert_clean_after(project, mock.patch.object(snapshot_builder, "scan_folder", side_effect=RuntimeError("disk full")), RuntimeError)

    def test_a_failure_while_writing_the_zip_leaves_nothing(self):
        project = make_project(self.base)
        self.assert_clean_after(project, mock.patch.object(snapshot_builder, "write_zip_source_files", side_effect=OSError("no space")), OSError)

    def test_a_failure_while_writing_records_leaves_nothing(self):
        project = make_project(self.base)
        self.assert_clean_after(project, mock.patch.object(snapshot_builder, "write_snapshot_outputs", side_effect=OSError("no space")), OSError)

    def test_an_interrupt_leaves_nothing(self):
        project = make_project(self.base)
        self.assert_clean_after(project, mock.patch.object(snapshot_builder, "scan_folder", side_effect=KeyboardInterrupt()), KeyboardInterrupt)

    def test_a_failed_snapshot_does_not_disturb_earlier_ones(self):
        project = make_project(self.base)
        first = create_snapshot(project)
        before = store_contents(project)
        with FixedClock("2031-01-01", "000001"):
            with mock.patch.object(snapshot_builder, "scan_folder", side_effect=RuntimeError("boom")):
                with self.assertRaises(RuntimeError):
                    create_snapshot(project)
        self.assertEqual(store_contents(project), before)
        self.assertEqual([s.snapshot_dir for s in discover_snapshots(project)], [first.export_dir])

    def test_stale_build_folders_are_removed_and_fresh_ones_kept(self):
        project = make_project(self.base)
        store = store_of(project)
        store.mkdir()
        stale, fresh = store / f"{BUILD_DIR_PREFIX}old", store / f"{BUILD_DIR_PREFIX}new"
        for folder in (stale, fresh):
            folder.mkdir()
            (folder / "x").write_text("x")
        old = time.time() - 3 * 24 * 3600
        os.utime(stale, (old, old))
        (store / "keepme").mkdir()
        remove_stale_builds(store)
        self.assertFalse(stale.exists())
        self.assertTrue(fresh.exists())
        self.assertTrue((store / "keepme").exists())

    def test_discovery_ignores_a_build_folder_that_holds_a_manifest(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        build = store_of(project) / f"{BUILD_DIR_PREFIX}abc"
        build.mkdir()
        (build / "ARCHIVE_MANIFEST.json").write_text(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(len(discover_snapshots(project)), 1)

    def test_a_rename_refused_for_a_moment_is_retried(self):
        project = make_project(self.base)
        real = os.rename
        refusals = []

        def flaky(source, target):
            if len(refusals) < 2:
                refusals.append(1)
                raise PermissionError("held by an indexer")
            return real(source, target)

        with mock.patch.object(snapshot_builder.os, "rename", flaky), mock.patch.object(snapshot_builder.time, "sleep"):
            result = create_snapshot(project)
        self.assertEqual(len(refusals), 2)
        self.assertTrue(result.export_dir.is_dir())
        self.assertEqual(len(discover_snapshots(project)), 1)

    def test_a_rename_that_is_always_refused_fails_cleanly(self):
        project = make_project(self.base)
        with mock.patch.object(snapshot_builder.os, "rename", side_effect=PermissionError("held")), \
                mock.patch.object(snapshot_builder.time, "sleep"):
            with self.assertRaises(PermissionError):
                create_snapshot(project)
        self.assertEqual(store_contents(project), [])

    def test_a_folder_name_taken_in_the_meantime_moves_on_to_the_next(self):
        project = make_project(self.base)
        real = os.rename
        taken = []

        def raced(source, target):
            if not taken:
                taken.append(target)
                Path(target).mkdir(parents=True)
                raise FileExistsError(target)
            return real(source, target)

        with FixedClock(), mock.patch.object(snapshot_builder.os, "rename", raced):
            result = create_snapshot(project)
        self.assertEqual(result.export_dir.name, "2026-01-01_010101_2")


class SameSecondTests(TempDirTestCase):
    def test_two_snapshots_in_one_second_are_two_snapshots(self):
        project = make_project(self.base)
        with FixedClock():
            first = create_snapshot(project)
            (project / "b.txt").write_text("b")
            second = create_snapshot(project)
            third = create_snapshot(project)
        self.assertEqual([first.export_dir.name, second.export_dir.name, third.export_dir.name],
                         ["2026-01-01_010101", "2026-01-01_010101_2", "2026-01-01_010101_3"])
        found = discover_snapshots(project)
        self.assertEqual([s.snapshot_dir for s in found], [first.export_dir, second.export_dir, third.export_dir])
        first_manifest = json.loads(first.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(len(first_manifest["included_files"]), 2)
        self.assertIn("b.txt", second.diff_path.read_text(encoding="utf-8"))
        self.assertEqual(
            sum(1 for f in json.loads(second.manifest_path.read_text(encoding="utf-8"))["included_files"]), 3)


class ConcurrentChangeTests(TempDirTestCase):
    def test_a_file_that_changes_before_the_zip_is_written_is_reported_and_recorded_as_zipped(self):
        project = make_project(self.base, files={"a.txt": "hello"})
        target = project / "a.txt"

        def edit(message):
            if message.startswith("Writing the ZIP"):
                target.write_text("CHANGED LATER")

        result = create_snapshot(project, progress=edit)
        self.assertEqual(len(result.warnings), 1)
        self.assertIn("a.txt changed while the snapshot was being made", result.warnings[0])
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        record = manifest["included_files"][0]
        self.assertEqual(record["sha256"], hashlib.sha256(b"CHANGED LATER").hexdigest())
        self.assertEqual(record["size_bytes"], len(b"CHANGED LATER"))
        self.assertEqual(manifest["summary"]["warnings"], result.warnings)
        self.assertIn("## Warnings", result.summary_path.read_text(encoding="utf-8"))
        self.assertEqual(result.total_included_bytes, len(b"CHANGED LATER"))
        self.assertTrue(check_snapshot(result.export_dir)["ok"])

    def test_a_file_deleted_before_the_zip_is_written_is_dropped_and_reported(self):
        project = make_project(self.base, files={"a.txt": "a", "b.txt": "b"})

        def delete(message):
            if message.startswith("Writing the ZIP"):
                (project / "a.txt").unlink()

        result = create_snapshot(project, progress=delete)
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual([f["relative_path"] for f in manifest["included_files"]], ["b.txt"])
        reasons = {f["relative_path"]: f["reason"] for f in manifest["skipped_files"]}
        self.assertEqual(reasons["a.txt"], "vanished_during_snapshot")
        self.assertEqual(result.included_count, 1)
        self.assertEqual(result.total_included_bytes, 1)
        self.assertTrue(any("a.txt disappeared" in w for w in result.warnings))
        self.assertTrue(check_snapshot(result.export_dir)["ok"])

    def test_an_unreadable_file_at_zip_time_is_dropped_and_reported(self):
        project = make_project(self.base, files={"a.txt": "a"})
        real_open = zipfile.ZipFile.open

        def refuse(self, name, mode="r", *args, **kwargs):
            if mode == "w" and getattr(name, "filename", "") == "archive_files/a.txt":
                raise PermissionError("denied")
            return real_open(self, name, mode, *args, **kwargs)

        with mock.patch.object(zipfile.ZipFile, "open", refuse):
            result = create_snapshot(project)
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["included_files"], [])
        self.assertEqual({f["relative_path"]: f["reason"] for f in manifest["skipped_files"]}["a.txt"], "unreadable_during_snapshot:PermissionError")

    def test_hash_off_snapshots_compare_size_only(self):
        project = make_project(self.base, files={"a.txt": "hello"})

        def edit(message):
            if message.startswith("Writing the ZIP"):
                (project / "a.txt").write_text("hello, longer now")

        result = create_snapshot(project, ArchiveSettings(include_hashes=False), progress=edit)
        self.assertEqual(len(result.warnings), 1)
        record = json.loads(result.manifest_path.read_text(encoding="utf-8"))["included_files"][0]
        self.assertIsNone(record["sha256"])
        self.assertEqual(record["size_bytes"], len("hello, longer now"))

    def test_zip_keeps_a_file_with_a_pre_1980_timestamp(self):
        project = make_project(self.base, files={"old.txt": "ancient"})
        os.utime(project / "old.txt", (0, 0))
        result = create_snapshot(project)
        with zipfile.ZipFile(result.zip_path) as archive:
            self.assertEqual(archive.read("archive_files/old.txt"), b"ancient")


class ChangeReportTests(TempDirTestCase):
    def test_a_failing_change_report_is_a_warning_and_the_snapshot_stands(self):
        project = make_project(self.base)
        with FixedClock():
            create_snapshot(project)
        with FixedClock("2026-01-02", "010101"):
            with mock.patch.object(snapshot_builder, "compare_snapshot_dirs", side_effect=ValueError("bad manifest")):
                result = create_snapshot(project)
        self.assertIsNone(result.diff_path)
        self.assertTrue(any("change report could not be written" in w for w in result.warnings))
        self.assertTrue(result.export_dir.is_dir())
        self.assertIn("change report", (store_of(project) / "ARCHIVE_SNAPSHOT_LOG.md").read_text(encoding="utf-8"))

    def test_no_change_report_is_attempted_without_a_manifest(self):
        project = make_project(self.base)
        with FixedClock():
            create_snapshot(project)
        with FixedClock("2026-01-02", "010101"):
            result = create_snapshot(project, ArchiveSettings(include_manifest=False))
        self.assertIsNone(result.diff_path)
        self.assertEqual(result.warnings, [])

    def test_the_change_report_names_the_final_folder_not_the_build_folder(self):
        project = make_project(self.base)
        with FixedClock():
            first = create_snapshot(project)
        (project / "new.txt").write_text("n")
        with FixedClock("2026-01-02", "010101"):
            second = create_snapshot(project)
        text = second.diff_path.read_text(encoding="utf-8")
        self.assertIn(str(second.export_dir), text)
        self.assertIn(str(first.export_dir), text)
        self.assertNotIn(BUILD_DIR_PREFIX, text)


class ProjectContextBundleTests(TempDirTestCase):
    def make_inbox(self, project, files=None):
        inbox = project / "SNAPSHOT_ACTIVE" / "PROJECT_CONTEXT_HELPER"
        inbox.mkdir(parents=True)
        for name, text in (files or {"PROJECT_CONTEXT.md": "ctx", "PROJECT_MANIFEST.json": json.dumps({"version": "4.7.0", "created": "c", "settings": {"profile": "archive"}})}).items():
            (inbox / name).write_text(text, encoding="utf-8")
        return inbox

    def test_the_bundle_is_attached_once_and_recorded_at_its_final_location(self):
        project = make_project(self.base)
        self.make_inbox(project)
        result = create_snapshot(project)
        bundle = result.project_context_path
        self.assertEqual(bundle, result.export_dir / "PROJECT_CONTEXT_HELPER")
        index = json.loads((bundle / "PROJECT_CONTEXT_INDEX.json").read_text(encoding="utf-8"))
        self.assertEqual(index["snapshot_project_context_dir"], str(bundle))
        self.assertNotIn(BUILD_DIR_PREFIX, json.dumps(index))
        self.assertEqual(index["helper_version"], "4.7.0")
        self.assertEqual(index["helper_profile"], "archive")
        self.assertEqual(index["file_count"], 2)
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["project_context"]["file_count"], 2)
        self.assertTrue(all("SNAPSHOT_ACTIVE" not in f["relative_path"] for f in manifest["included_files"]))
        with zipfile.ZipFile(result.zip_path) as archive:
            self.assertEqual(archive.read("PROJECT_CONTEXT.md"), b"ctx")
        self.assertTrue(check_snapshot(result.export_dir)["ok"])

    def test_a_snapshot_without_an_inbox_has_no_bundle(self):
        result = create_snapshot(make_project(self.base))
        self.assertIsNone(result.project_context_path)

    def test_the_bundle_can_be_switched_off(self):
        project = make_project(self.base)
        self.make_inbox(project)
        result = create_snapshot(project, ArchiveSettings(include_project_context_bundle=False))
        self.assertIsNone(result.project_context_path)

    def test_a_linked_bundle_file_is_refused_and_nothing_is_left_behind(self):
        symlink_skip(self, self.base)
        project = make_project(self.base)
        inbox = self.make_inbox(project, {"PROJECT_SUMMARY.txt": "ok"})
        secret = self.base / "secret.txt"
        secret.write_text("TOP SECRET")
        os.symlink(secret, inbox / "PROJECT_CONTEXT.md")
        with self.assertRaisesRegex(OSError, "symbolic link"):
            create_snapshot(project)
        self.assertEqual(store_contents(project), [])

    def test_a_bundle_file_that_changes_while_copied_is_an_error(self):
        project = make_project(self.base)
        self.make_inbox(project)
        real = __import__("shutil").copyfile

        def corrupting(src, dst):
            real(src, dst)
            Path(dst).write_text("corrupted in transit")

        with mock.patch("engine.project_context_import.shutil.copyfile", corrupting):
            with self.assertRaisesRegex(OSError, "changed while it was being copied"):
                create_snapshot(project)
        self.assertEqual(store_contents(project), [])


if __name__ == "__main__":
    unittest.main()
