"""
File: tests/test_snapshot_check.py

Purpose
-------
Verify engine/snapshot_check.py: a snapshot is checked against itself, so each kind of damage a
  preserved copy can suffer is reported with a specific problem, and an undamaged snapshot is reported
  as OK. Each test damages a real snapshot in one way.

Communication / relationships
-----------------------------
Imports engine/snapshot_check.py, engine/snapshot_builder.py (to make snapshots) and tests/support.py.
  Run by unittest discovery and by pytest in .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Snapshots are made from a three-file folder with an attached Project Context Helper bundle. The
  helper rewrite_zip replaces one ZIP member, or drops or adds one, without disturbing the rest.

Edge cases
----------
A changed or truncated or missing ZIP; a ZIP member that is wrong, missing, extra, or named with ../; a
  member with a bad stored checksum; a tampered or missing HASHES.sha256, manifest, or bundle file;
  a snapshot made without hashes or without a ZIP; a supplied manifest digest that matches and one that
  does not.

Known limitations
-----------------
A consistent forgery (manifest, hash list and ZIP all rewritten together) is not detectable without an
  outside digest; test_a_consistent_forgery_is_caught_only_by_the_outside_digest documents that.

Examples
--------
    python -m unittest tests.test_snapshot_check
"""

import hashlib
import json
import shutil
import unittest
import zipfile
from pathlib import Path

from support import TempDirTestCase, make_project

from engine.settings import ArchiveSettings
from engine.snapshot_builder import create_snapshot
from engine.snapshot_check import build_check_report, check_snapshot


def kinds(result):
    return sorted({problem["kind"] for problem in result["problems"]})


def rewrite_zip(path: Path, replace=None, drop=(), add=None):
    temp = path.with_suffix(".new")
    with zipfile.ZipFile(path) as source, zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as target:
        for info in source.infolist():
            if info.filename in drop:
                continue
            data = (replace or {}).get(info.filename, source.read(info.filename))
            target.writestr(info.filename, data)
        for name, data in (add or {}).items():
            target.writestr(name, data)
    shutil.move(temp, path)


class CheckTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.project = make_project(self.base, files={"a.txt": "alpha", "b.txt": "bravo", "docs/c.txt": "charlie"})
        inbox = self.project / "SNAPSHOT_ACTIVE" / "PROJECT_CONTEXT_HELPER"
        inbox.mkdir(parents=True)
        (inbox / "PROJECT_CONTEXT.md").write_text("context", encoding="utf-8")
        self.result = create_snapshot(self.project)
        self.folder = self.result.export_dir
        self.zip_path = self.folder / "ARCHIVE_FILES.zip"

    def check(self, **kwargs):
        return check_snapshot(self.folder, **kwargs)

    def test_an_undamaged_snapshot_is_ok(self):
        result = self.check()
        self.assertTrue(result["ok"], result["problems"])
        self.assertEqual((result["files_recorded"], result["zip_members_checked"], result["project_context_files_checked"]), (3, 3, 1))
        self.assertEqual(result["manifest_sha256"], self.result.manifest_sha256)
        self.assertIn("Result: `OK`", build_check_report(result))

    def test_a_changed_zip_member_is_found(self):
        rewrite_zip(self.zip_path, replace={"archive_files/a.txt": b"tampered"})
        result = self.check()
        self.assertEqual(kinds(result), ["zip_member_hash_mismatch"])
        self.assertEqual(result["problems"][0]["path"], "a.txt")

    def test_a_missing_zip_member_is_found(self):
        rewrite_zip(self.zip_path, drop={"archive_files/b.txt"})
        self.assertEqual(kinds(self.check()), ["zip_member_missing"])

    def test_an_extra_zip_member_is_found_including_a_traversal_name(self):
        rewrite_zip(self.zip_path, add={"archive_files/extra.txt": b"e", "../evil.txt": b"x"})
        result = self.check()
        self.assertEqual(kinds(result), ["zip_unexpected_entry"])
        self.assertEqual(sorted(p["path"] for p in result["problems"]), ["../evil.txt", "archive_files/extra.txt"])
        self.assertFalse((self.base / "evil.txt").exists())

    def test_a_zip_copy_of_a_record_that_differs_from_the_folder_is_found(self):
        rewrite_zip(self.zip_path, replace={"ARCHIVE_SUMMARY.md": b"different"})
        self.assertEqual(kinds(self.check()), ["zip_generated_mismatch"])

    def test_a_truncated_zip_is_found(self):
        data = self.zip_path.read_bytes()
        self.zip_path.write_bytes(data[: len(data) // 2])
        self.assertEqual(kinds(self.check()), ["zip_unreadable"])

    def test_a_zip_that_is_not_a_zip_is_found(self):
        self.zip_path.write_bytes(b"this is not a zip")
        self.assertEqual(kinds(self.check()), ["zip_unreadable"])

    def test_a_missing_zip_is_found_when_the_snapshot_should_have_one(self):
        self.zip_path.unlink()
        self.assertEqual(kinds(self.check()), ["zip_missing"])

    def test_a_flipped_byte_in_stored_zip_data_is_found(self):
        with zipfile.ZipFile(self.zip_path) as archive:
            info = archive.getinfo("archive_files/b.txt")
        raw = bytearray(self.zip_path.read_bytes())
        offset = info.header_offset + 30 + len(info.filename.encode()) + 3
        raw[offset] ^= 0xFF
        self.zip_path.write_bytes(bytes(raw))
        found = kinds(self.check())
        self.assertTrue(set(found) & {"zip_member_unreadable", "zip_member_hash_mismatch", "zip_member_size_mismatch"}, found)

    def test_zip_contents_can_be_skipped_for_speed(self):
        rewrite_zip(self.zip_path, replace={"archive_files/a.txt": b"tampered"})
        result = self.check(check_zip=False)
        self.assertTrue(result["ok"])
        self.assertEqual(result["zip_members_checked"], 0)
        self.assertIn("skipped by request", " ".join(result["skipped_checks"]))
        self.assertIn("Checks Not Performed", build_check_report(result))

    def test_a_tampered_hash_list_is_found(self):
        path = self.folder / "HASHES.sha256"
        path.write_text(path.read_text().replace(hashlib.sha256(b"alpha").hexdigest(), "0" * 64), encoding="utf-8")
        self.assertEqual(kinds(self.check(check_zip=False)), ["hashes_file_mismatch"])
        self.assertEqual(kinds(self.check()), ["hashes_file_mismatch", "zip_generated_mismatch"])

    def test_hash_list_lines_that_are_missing_or_extra_or_malformed_are_found(self):
        path = self.folder / "HASHES.sha256"
        lines = path.read_text().splitlines()
        path.write_text("\n".join(lines[1:] + [f"{'a' * 64}  ghost.txt", "garbage"]) + "\n", encoding="utf-8")
        self.assertEqual(kinds(self.check(check_zip=False)), ["hashes_file_extra_entry", "hashes_file_malformed", "hashes_file_missing_entry"])

    def test_a_missing_hash_list_is_found(self):
        (self.folder / "HASHES.sha256").unlink()
        self.assertEqual(kinds(self.check()), ["hashes_file_missing"])

    def test_a_missing_manifest_is_a_problem_not_a_crash(self):
        (self.folder / "ARCHIVE_MANIFEST.json").unlink()
        result = self.check()
        self.assertIn("manifest_missing", kinds(result))
        self.assertFalse(result["ok"])
        self.assertEqual(result["manifest_sha256"], "")

    def test_a_corrupt_manifest_is_a_problem_not_a_crash(self):
        (self.folder / "ARCHIVE_MANIFEST.json").write_text("{broken", encoding="utf-8")
        self.assertIn("manifest_unreadable", kinds(self.check()))
        (self.folder / "ARCHIVE_MANIFEST.json").write_text("[1, 2]", encoding="utf-8")
        self.assertIn("manifest_unreadable", kinds(self.check()))

    def test_a_missing_record_is_found(self):
        (self.folder / "FOLDER_TREE.txt").unlink()
        (self.folder / "ARCHIVE_SETTINGS.json").unlink()
        result = self.check()
        self.assertEqual(set(kinds(result)), {"record_missing"})
        self.assertEqual(sorted(p["path"] for p in result["problems"] if p["kind"] == "record_missing"), ["ARCHIVE_SETTINGS.json", "FOLDER_TREE.txt"])

    def test_a_changed_bundle_file_is_found(self):
        (self.folder / "PROJECT_CONTEXT_HELPER" / "PROJECT_CONTEXT.md").write_text("altered", encoding="utf-8")
        self.assertIn("project_context_file_mismatch", kinds(self.check(check_zip=False)))

    def test_a_missing_bundle_file_and_an_unsafe_index_path_are_found(self):
        context = self.folder / "PROJECT_CONTEXT_HELPER"
        (context / "PROJECT_CONTEXT.md").unlink()
        self.assertIn("project_context_file_missing", kinds(self.check(check_zip=False)))
        index = json.loads((context / "PROJECT_CONTEXT_INDEX.json").read_text(encoding="utf-8"))
        index["files"].append({"relative_path": "../../etc/passwd", "sha256": "0" * 64})
        (context / "PROJECT_CONTEXT_INDEX.json").write_text(json.dumps(index), encoding="utf-8")
        self.assertIn("project_context_unsafe_path", kinds(self.check(check_zip=False)))

    def test_an_expected_manifest_digest_is_compared(self):
        self.assertTrue(self.check(expected_manifest_sha256=self.result.manifest_sha256.upper())["ok"])
        wrong = self.check(expected_manifest_sha256="0" * 64)
        self.assertEqual(kinds(wrong), ["manifest_digest_mismatch"])

    def test_a_consistent_forgery_is_caught_only_by_the_outside_digest(self):
        manifest_path = self.folder / "ARCHIVE_MANIFEST.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        new_hash = hashlib.sha256(b"forged").hexdigest()
        manifest["included_files"][0]["sha256"] = new_hash
        manifest["included_files"][0]["size_bytes"] = len(b"forged")
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        hashes = self.folder / "HASHES.sha256"
        lines = hashes.read_text().splitlines()
        lines[0] = f"{new_hash}  {manifest['included_files'][0]['relative_path'].replace(chr(92), '/')}"
        hashes.write_text("\n".join(lines) + "\n", encoding="utf-8")
        rewrite_zip(
            self.zip_path,
            replace={
                "archive_files/a.txt": b"forged",
                "ARCHIVE_MANIFEST.json": manifest_path.read_bytes(),
                "HASHES.sha256": hashes.read_bytes(),
            },
        )
        self.assertTrue(self.check()["ok"])
        self.assertFalse(self.check(expected_manifest_sha256=self.result.manifest_sha256)["ok"])


class OptionTests(TempDirTestCase):
    def test_a_snapshot_without_hashes_is_checked_by_size_and_says_so(self):
        project = make_project(self.base)
        result = create_snapshot(project, ArchiveSettings(include_hashes=False))
        check = check_snapshot(result.export_dir)
        self.assertTrue(check["ok"], check["problems"])
        self.assertTrue(any("hash" in item for item in check["skipped_checks"]))
        rewrite_zip(result.export_dir / "ARCHIVE_FILES.zip", replace={"archive_files/a.txt": b"hello, longer"})
        self.assertEqual(kinds(check_snapshot(result.export_dir)), ["zip_member_size_mismatch"])

    def test_a_snapshot_made_without_a_zip_is_not_blamed_for_lacking_one(self):
        project = make_project(self.base)
        result = create_snapshot(project, ArchiveSettings(include_zip_snapshot=False))
        check = check_snapshot(result.export_dir)
        self.assertTrue(check["ok"], check["problems"])
        self.assertTrue(any("without one" in item for item in check["skipped_checks"]))

    def test_an_empty_folder_snapshot_is_ok(self):
        project = self.base / "empty"
        project.mkdir()
        result = create_snapshot(project)
        self.assertTrue(check_snapshot(result.export_dir)["ok"])

    def test_report_lists_problems(self):
        project = make_project(self.base)
        result = create_snapshot(project)
        (result.export_dir / "HASHES.sha256").unlink()
        text = build_check_report(check_snapshot(result.export_dir))
        self.assertIn("PROBLEMS FOUND", text)
        self.assertIn("hashes_file_missing", text)


if __name__ == "__main__":
    unittest.main()
