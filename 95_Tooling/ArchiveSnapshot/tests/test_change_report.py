"""
File: tests/test_change_report.py

Purpose
-------
Verify engine/change_report.py and engine/manifest.py: what counts as added, removed, modified and
  moved, how a snapshot made without hashes is compared, how Windows and Linux paths line up, and what
  the Markdown report says.

Communication / relationships
-----------------------------
Imports engine/change_report.py and engine/manifest.py. Run by unittest discovery and by pytest in
  .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Manifests are written as small dictionaries; no snapshots are made.

Edge cases
----------
A hashed snapshot compared with an unhashed one (every file used to be listed as modified), backslash
  and forward-slash paths, identical files that were duplicated (not a move), empty files, malformed
  manifests, and an empty snapshot.

Known limitations
-----------------
Move detection is deliberately conservative and is not exercised for edited-and-moved files.

Examples
--------
    python -m unittest tests.test_change_report
"""

import json
import unittest

from support import TempDirTestCase

from engine.change_report import build_diff_markdown, compare_manifests, compare_snapshot_dirs
from engine.manifest import file_map, load_manifest, manifest_has_hashes


def rec(path, size=3, sha="aa"):
    item = {"relative_path": path, "size_bytes": size}
    if sha is not None:
        item["sha256"] = sha
    return item


def man(*records, hashes=True, created="2026-01-01 00:00:00 +0000"):
    return {"created": created, "settings": {"include_hashes": hashes}, "included_files": list(records)}


class CompareTests(unittest.TestCase):
    def test_added_removed_modified_and_unchanged(self):
        old = man(rec("keep"), rec("gone"), rec("edit", sha="11"))
        new = man(rec("keep"), rec("fresh"), rec("edit", sha="22"))
        diff = compare_manifests(old, new)
        self.assertEqual((diff["added"], diff["removed"], diff["modified"]), (["fresh"], ["gone"], ["edit"]))
        self.assertEqual((diff["added_count"], diff["removed_count"], diff["modified_count"], diff["unchanged_count"]), (1, 1, 1, 1))
        self.assertTrue(diff["hash_comparison"])

    def test_same_size_different_hash_is_modified(self):
        self.assertEqual(compare_manifests(man(rec("a", sha="11")), man(rec("a", sha="22")))["modified"], ["a"])

    def test_different_size_is_modified_even_without_hashes(self):
        old = man(rec("a", 1, None), hashes=False)
        new = man(rec("a", 2, None), hashes=False)
        self.assertEqual(compare_manifests(old, new)["modified"], ["a"])

    def test_a_hashed_snapshot_against_an_unhashed_one_compares_by_size_only(self):
        old = man(rec("a", 3, "ab"), rec("b", 3, "cd"))
        new = man(rec("a", 3, None), rec("b", 9, None), hashes=False)
        diff = compare_manifests(old, new)
        self.assertEqual(diff["modified"], ["b"])
        self.assertFalse(diff["hash_comparison"])
        text = build_diff_markdown(diff)
        self.assertIn("WARNING", text)
        self.assertIn("size only", text)

    def test_windows_and_posix_paths_line_up(self):
        old = man(rec("docs\\a.txt"))
        new = man(rec("docs/a.txt"))
        diff = compare_manifests(old, new)
        self.assertEqual((diff["added"], diff["removed"], diff["unchanged_count"]), ([], [], 1))

    def test_a_clean_move_is_reported_and_still_listed_as_added_and_removed(self):
        old = man(rec("old/name.txt", 5, "ff"), rec("same", 3, "aa"))
        new = man(rec("new/place.txt", 5, "ff"), rec("same", 3, "aa"))
        diff = compare_manifests(old, new)
        self.assertEqual(diff["moved"], [{"from": "old/name.txt", "to": "new/place.txt"}])
        self.assertEqual((diff["added"], diff["removed"]), (["new/place.txt"], ["old/name.txt"]))
        text = build_diff_markdown(diff)
        self.assertIn("## Possible Moves", text)
        self.assertIn("`old/name.txt` -> `new/place.txt`", text)

    def test_duplicates_and_empty_files_are_not_called_moves(self):
        old = man(rec("a", 5, "ff"))
        new = man(rec("b", 5, "ff"), rec("c", 5, "ff"))
        self.assertEqual(compare_manifests(old, new)["moved"], [])
        old = man(rec("x", 0, "e3"))
        new = man(rec("y", 0, "e3"))
        self.assertEqual(compare_manifests(old, new)["moved"], [])

    def test_no_moves_section_when_nothing_moved(self):
        self.assertNotIn("Possible Moves", build_diff_markdown(compare_manifests(man(rec("a")), man(rec("a")))))

    def test_empty_snapshots_compare_cleanly(self):
        diff = compare_manifests(man(), man())
        self.assertEqual((diff["added_count"], diff["removed_count"], diff["modified_count"], diff["unchanged_count"]), (0, 0, 0, 0))
        self.assertTrue(diff["hash_comparison"])

    def test_report_text_has_each_section(self):
        diff = compare_manifests(man(rec("a")), man(rec("b")))
        diff["old_snapshot_dir"], diff["new_snapshot_dir"] = "OLD", "NEW"
        text = build_diff_markdown(diff)
        for heading in ("# Archive Snapshot Change Report", "Old snapshot: `OLD`", "New snapshot: `NEW`", "## Added Files", "- `b`", "## Removed Files", "- `a`", "## Modified Files", "- No modified files."):
            self.assertIn(heading, text)
        self.assertIn("sha256 + size", text)


class ManifestTests(TempDirTestCase):
    def write(self, data):
        (self.base / "ARCHIVE_MANIFEST.json").write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def test_load_manifest_errors(self):
        with self.assertRaises(FileNotFoundError):
            load_manifest(self.base)
        self.write("{nope")
        with self.assertRaises(json.JSONDecodeError):
            load_manifest(self.base)
        for bad in ([], "text", {"included_files": "no"}, {"included_files": [1]}, {"skipped_files": {"a": 1}}):
            with self.subTest(bad=bad):
                self.write(bad)
                with self.assertRaises(ValueError):
                    load_manifest(self.base)

    def test_load_manifest_accepts_a_minimal_manifest(self):
        self.write({"included_files": []})
        self.assertEqual(load_manifest(self.base), {"included_files": []})

    def test_file_map_ignores_entries_without_a_path(self):
        mapped = file_map({"included_files": [{"relative_path": "a\\b"}, {"relative_path": ""}, {"size": 1}, {"relative_path": 5}]})
        self.assertEqual(list(mapped), ["a/b"])

    def test_manifest_has_hashes_prefers_the_recorded_setting_then_the_files(self):
        self.assertTrue(manifest_has_hashes({"settings": {"include_hashes": True}, "included_files": [{}]}))
        self.assertFalse(manifest_has_hashes({"settings": {"include_hashes": False}}))
        self.assertTrue(manifest_has_hashes({"included_files": []}))
        self.assertTrue(manifest_has_hashes({"included_files": [{"sha256": "a"}]}))
        self.assertFalse(manifest_has_hashes({"included_files": [{"sha256": "a"}, {}]}))

    def test_compare_snapshot_dirs_adds_the_folders(self):
        old, new = self.base / "old", self.base / "new"
        for folder, records in ((old, [rec("a")]), (new, [rec("a"), rec("b")])):
            folder.mkdir()
            (folder / "ARCHIVE_MANIFEST.json").write_text(json.dumps(man(*records)), encoding="utf-8")
        diff = compare_snapshot_dirs(old, new)
        self.assertEqual((diff["old_snapshot_dir"], diff["new_snapshot_dir"], diff["added"]), (str(old), str(new), ["b"]))


if __name__ == "__main__":
    unittest.main()
