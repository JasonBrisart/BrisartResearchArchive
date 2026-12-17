"""
File: tests/test_scanner.py

Purpose
-------
Verify engine/folder_scanner.py and the size-limit helpers in engine/settings.py: what is included
  and skipped, that links are never followed, that unreadable files are never listed without a hash,
  that excluded folders are skipped as one entry, and that the folder tree cannot loop.

Communication / relationships
-----------------------------
Imports engine/folder_scanner.py, engine/settings.py and tests/support.py. Run by unittest
  discovery and by pytest in .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Builds throw-away folders under a temporary directory; no real folder is read.

Edge cases
----------
Symbolic links to a file outside the folder and to the folder itself, a file named like an excluded
  folder, a file that cannot be read, a file whose size changes while it is hashed, and size limits
  at their boundaries. Link tests are skipped where the system forbids creating links.

Known limitations
-----------------
Permission-denied behaviour is simulated by patching the hash function, because a test running as an
  administrator or root can read any file.

Examples
--------
    python -m unittest tests.test_scanner
"""

import hashlib
import os
import unittest
from unittest import mock

from support import TempDirTestCase, make_project, symlink_skip

from engine.folder_scanner import (
    build_folder_tree,
    exclusion_reason,
    iter_source_files,
    scan_folder,
    should_include_file,
    validate_root,
)
from engine.settings import ArchiveSettings, megabytes_to_bytes


def names(scan):
    return [record.relative_path.replace("\\", "/") for record in scan.included_records]


def skips(scan):
    return {record.relative_path.replace("\\", "/"): record.reason for record in scan.skipped_records}


class ScanTests(TempDirTestCase):
    def test_included_files_have_size_hash_and_extension(self):
        project = make_project(self.base, files={"a.txt": "hello", "docs/Report.MD": "x" * 10})
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["a.txt", "docs/Report.MD"])
        record = scan.included_records[0]
        self.assertEqual(record.size_bytes, 5)
        self.assertEqual(record.sha256, hashlib.sha256(b"hello").hexdigest())
        self.assertEqual(scan.included_records[1].extension, ".md")
        self.assertEqual(scan.total_included_bytes, 15)

    def test_hashes_off_reads_nothing(self):
        project = make_project(self.base)
        with mock.patch("engine.folder_scanner.sha256_file", side_effect=AssertionError("read")):
            scan = scan_folder(project, ArchiveSettings(include_hashes=False))
        self.assertTrue(all(r.sha256 is None for r in scan.included_records))

    def test_an_excluded_folder_is_one_skipped_entry_and_is_not_entered(self):
        files = {"keep.txt": "k"}
        files.update({f"node_modules/pkg/f{i}.js": "x" for i in range(30)})
        project = make_project(self.base, files=files)
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["keep.txt"])
        self.assertEqual(skips(scan), {"node_modules/": "excluded_directory:node_modules"})

    def test_excluded_folder_names_apply_at_any_depth_and_to_folders_only(self):
        project = make_project(
            self.base,
            files={"src/build/out.txt": "x", "src/real.txt": "y", "build": "a file called build"},
        )
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["build", "src/real.txt"])
        self.assertEqual(skips(scan), {"src/build/": "excluded_directory:build"})

    def test_excluded_files_and_suffixes_are_skipped_with_a_reason(self):
        project = make_project(self.base, files={"a.txt": "a", "x.tmp": "t", "ARCHIVE_MANIFEST.json": "{}", "mod.PYC": "c"})
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["a.txt"])
        self.assertEqual(
            skips(scan),
            {
                "x.tmp": "excluded_suffix:.tmp",
                "ARCHIVE_MANIFEST.json": "excluded_file:ARCHIVE_MANIFEST.json",
                "mod.PYC": "excluded_suffix:.pyc",
            },
        )

    def test_the_project_context_inbox_is_not_scanned_as_source(self):
        project = make_project(self.base, files={"a.txt": "a", "SNAPSHOT_ACTIVE/PROJECT_CONTEXT_HELPER/PROJECT_CONTEXT.md": "ctx"})
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["a.txt"])

    def test_file_too_large_and_total_limit_are_recorded(self):
        project = make_project(self.base, files={"a.txt": "12345", "b.txt": "1234567890", "c.txt": "123"})
        scan = scan_folder(project, ArchiveSettings(max_file_bytes=8, max_total_bytes=7))
        self.assertEqual(names(scan), ["a.txt"])
        self.assertEqual(skips(scan), {"b.txt": "file_too_large", "c.txt": "total_size_limit"})

    def test_limits_are_inclusive(self):
        project = make_project(self.base, files={"a.txt": "12345"})
        scan = scan_folder(project, ArchiveSettings(max_file_bytes=5, max_total_bytes=5))
        self.assertEqual(names(scan), ["a.txt"])

    def test_the_size_that_was_hashed_is_the_size_recorded(self):
        project = make_project(self.base, files={"a.txt": "hello"})
        with mock.patch("engine.folder_scanner.sha256_file", return_value=("ab" * 32, 99)):
            scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(scan.included_records[0].size_bytes, 99)
        self.assertEqual(scan.total_included_bytes, 99)

    def test_a_file_that_grows_past_the_total_limit_while_hashed_is_skipped(self):
        project = make_project(self.base, files={"a.txt": "hello"})
        with mock.patch("engine.folder_scanner.sha256_file", return_value=("ab" * 32, 99)):
            scan = scan_folder(project, ArchiveSettings(max_total_bytes=50))
        self.assertEqual(names(scan), [])
        self.assertEqual(skips(scan), {"a.txt": "total_size_limit"})

    def test_an_unreadable_file_is_skipped_never_listed_without_a_hash(self):
        project = make_project(self.base, files={"a.txt": "a", "b.txt": "b"})
        real = __import__("engine.folder_scanner", fromlist=["sha256_file"]).sha256_file

        def flaky(path):
            if path.name == "a.txt":
                raise PermissionError("denied")
            return real(path)

        with mock.patch("engine.folder_scanner.sha256_file", side_effect=flaky):
            scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["b.txt"])
        self.assertEqual(skips(scan), {"a.txt": "unreadable:PermissionError"})
        self.assertTrue(all(r.sha256 for r in scan.included_records))

    def test_sorted_order_matches_path_order(self):
        project = make_project(self.base, files={"b/z.txt": "1", "a.txt": "1", "b.txt": "1", "a/y.txt": "1"})
        candidates, _ = iter_source_files(project, ArchiveSettings())
        self.assertEqual(candidates, sorted(candidates))

    def test_exclusion_reason_checks_folders_on_the_way_and_the_file_itself(self):
        project = make_project(self.base, files={"build/x.txt": "x", "x.txt": "x"})
        settings = ArchiveSettings()
        self.assertEqual(exclusion_reason(project / "build" / "x.txt", project, settings, is_dir=False), "excluded_directory:build")
        self.assertEqual(exclusion_reason(project / "build", project, settings, is_dir=True), "excluded_directory:build")
        self.assertIsNone(exclusion_reason(project / "x.txt", project, settings, is_dir=False))
        self.assertEqual(exclusion_reason(self.base / "elsewhere", project, settings), "outside_root")

    def test_should_include_file_ignores_directories(self):
        project = make_project(self.base)
        include, skip = should_include_file(project / "docs", project, ArchiveSettings(), 0)
        self.assertEqual((include, skip), (False, None))


class LinkTests(TempDirTestCase):
    def test_a_link_to_a_file_outside_is_skipped_not_archived(self):
        symlink_skip(self, self.base)
        secret = self.base / "secret.txt"
        secret.write_text("TOP SECRET")
        project = make_project(self.base, files={"a.txt": "a"})
        os.symlink(secret, project / "link.txt")
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["a.txt"])
        self.assertEqual(skips(scan), {"link.txt": "symlink"})

    def test_a_link_to_a_folder_is_skipped_and_not_entered(self):
        symlink_skip(self, self.base)
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "inner.txt").write_text("inner")
        project = make_project(self.base, files={"a.txt": "a"})
        os.symlink(outside, project / "linked", target_is_directory=True)
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["a.txt"])
        self.assertEqual(skips(scan), {"linked/": "symlink_directory"})

    def test_a_link_back_to_the_folder_cannot_make_the_walk_circle(self):
        symlink_skip(self, self.base)
        project = make_project(self.base, files={"a.txt": "a"})
        os.symlink(project, project / "loop", target_is_directory=True)
        scan = scan_folder(project, ArchiveSettings())
        self.assertEqual(names(scan), ["a.txt"])
        tree = build_folder_tree(project, ArchiveSettings())
        self.assertEqual(tree.count("loop"), 1)
        self.assertIn("link, not followed", tree)


class TreeTests(TempDirTestCase):
    def test_tree_lists_files_and_honours_exclusions(self):
        project = make_project(self.base, files={"a.txt": "a", "docs/b.txt": "b", "node_modules/x.js": "x"})
        tree = build_folder_tree(project, ArchiveSettings())
        self.assertIn("docs/", tree)
        self.assertIn("b.txt", tree)
        self.assertNotIn("node_modules", tree)
        self.assertTrue(tree.startswith("proj/"))

    def test_tree_stops_at_the_depth_limit(self):
        project = self.base / "deep"
        current = project
        for _ in range(8):
            current = current / "d"
        current.mkdir(parents=True)
        (current / "leaf.txt").write_text("x")
        with mock.patch("engine.folder_scanner.TREE_MAX_DEPTH", 3):
            tree = build_folder_tree(project, ArchiveSettings())
        self.assertIn("depth limit reached", tree)
        self.assertNotIn("leaf.txt", tree)


class RootAndLimitTests(TempDirTestCase):
    def test_validate_root_resolves_and_rejects_bad_roots(self):
        project = make_project(self.base)
        self.assertEqual(validate_root(str(project)), project)
        with self.assertRaises(FileNotFoundError):
            validate_root(self.base / "missing")
        with self.assertRaises(NotADirectoryError):
            validate_root(project / "a.txt")

    def test_a_folder_inside_a_store_is_rejected(self):
        inside = self.base / "proj" / "ARCHIVE_SNAPSHOT" / "2026"
        inside.mkdir(parents=True)
        with self.assertRaises(ValueError):
            validate_root(inside)

    def test_megabytes_to_bytes_accepts_numbers_and_rejects_the_rest(self):
        self.assertEqual(megabytes_to_bytes("2", "x"), 2_000_000)
        self.assertEqual(megabytes_to_bytes(0.5, "x"), 500_000)
        for bad in ("abc", "", None, "nan", "inf", "-inf", 0, "0", -1, "-3.5", "-0"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    megabytes_to_bytes(bad, "Size limit")

    def test_the_error_names_the_setting(self):
        with self.assertRaisesRegex(ValueError, "Max File MB must be a number"):
            megabytes_to_bytes("abc", "Max File MB")

    def test_archive_settings_validate_rejects_non_positive_limits(self):
        ArchiveSettings().validate()
        for kwargs in ({"max_file_bytes": 0}, {"max_total_bytes": -1}, {"max_file_bytes": True}, {"max_total_bytes": 1.5}):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    ArchiveSettings(**kwargs).validate()

    def test_from_manifest_reads_exclusions_and_falls_back_to_defaults(self):
        rules = ArchiveSettings.from_manifest({"settings": {"excluded_dirs": ["x"], "excluded_files": "bad"}})
        self.assertEqual(rules.excluded_dirs, {"x"})
        self.assertEqual(rules.excluded_files, ArchiveSettings().excluded_files)
        self.assertEqual(ArchiveSettings.from_manifest({}).excluded_dirs, ArchiveSettings().excluded_dirs)
        self.assertEqual(ArchiveSettings.from_manifest("nonsense").excluded_dirs, ArchiveSettings().excluded_dirs)


if __name__ == "__main__":
    unittest.main()
