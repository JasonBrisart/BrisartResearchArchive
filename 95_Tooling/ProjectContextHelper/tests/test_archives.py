"""
File: tests/test_archives.py

Purpose
-------
Verify the archive scan: it is off by default and changes no output when off; when on,
  PROJECT_CONTEXT.md ends with an Archive Contents section holding each archive's folder tree and
  the full text of every file inside it; archives inside archives are opened down to
  archive_depth layers (1 to 99, default 10, or unlimited) and stop with a note past the limit;
  7z archives are read through bsdtar; binary, oversized, over-budget, unreadable, and linked
  entries are listed with the reason and never stop the export; redaction, the file-contents
  switch, and the exclusions behave as documented; nothing is left in the export folder or
  written to the project; and the settings round-trip and are reachable from the command line.
  Since v4.7.0 it also verifies that a corrupt member (zlib.error) is listed and does not stop the
  export; that a name that is both a file and a folder does not crash the tree; that decompression
  is bounded by the remaining budget for ZIP members, for streams of unknown size, and for headers;
  that the spool folder belongs to the caller; and that extraction cannot leave the scratch folder
  (a hand-built cpio naming ../escape.txt, and a path-not-prefix containment check).
  Since v4.8.0 it also verifies that secret files inside archives (.env, credentials.json, .key,
  .pem) are listed and never read until their exclusion is removed; that a named pipe called
  stuck.zip does not block an export; that entries stop at the per-export limit with a note on that
  archive and every later one; that member names cannot forge lines or reorder text; that a member
  path deeper than the recursion limit renders; that archive notes are escaped; and that bsdtar is
  looked up only in System32 and absolute PATH folders, never the current folder.

Communication / relationships
-----------------------------
Imports tests/support.py, export/archives.py, export/pipeline.py, export/settings.py, and
  export/events.py. Run by unittest discovery.

Settings / parameters
---------------------
Each test builds its archives in a temporary project with zipfile, tarfile, gzip, and (where
  bsdtar exists) bsdtar, and points PCH_STATE_DIR at a temporary folder.

Edge cases
----------
The RAR fixture is not a real RAR (no writer exists), so it proves the note and that the export
  continues, not that RAR is read. 7z tests are skipped where bsdtar is not installed.

Known limitations
-----------------
Reading real RAR archives, encrypted archives, and Windows' tar.exe are not exercised here.

Examples
--------
From the directory containing run.py:

    python -m unittest discover -s tests -p test_archives.py -v
"""

from pathlib import Path
import gzip
import io
import json
import os
import subprocess
import sys
import tarfile
import unittest
import zipfile
import zlib
from unittest import mock

from support import APP_ROOT, IsolatedStateMixin
import export.archives as archives_module
from export.archives import ArchiveEntry, ArchiveReport, archive_kind, archive_tree, find_bsdtar, scan_archives
from export.events import BuildCancelled
from export.pipeline import create_context
from export.settings import (
    DEFAULT_ARCHIVE_DEPTH,
    ScanSettings,
    UNLIMITED_DEPTH,
    settings_for_profile,
    validate_settings,
)
from threading import Event

BSDTAR = find_bsdtar()


def zip_bytes(files: dict[str, bytes | str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return buffer.getvalue()


def tgz_bytes(files: dict[str, bytes | str]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, data in files.items():
            raw = data.encode() if isinstance(data, str) else data
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            archive.addfile(info, io.BytesIO(raw))
    return buffer.getvalue()


class ArchiveScanTests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()
        self.project = self.base / "project"
        (self.project / "data").mkdir(parents=True)
        (self.project / "sample.py").write_text("x = 1\n", encoding="utf-8")
        (self.project / "data" / "pack.zip").write_bytes(zip_bytes({
            "src/main.bcc": "show 1\n",
            "src/lib/util.bcc": "show 2\nshow 3\n",
            "README.txt": "hello from the zip",
            "empty_dir/": "",
        }))
        self.settings = settings_for_profile("archive")
        self.settings.scan_archives = True

    def build(self, **changes) -> tuple[str, dict, Path]:
        for name, value in changes.items():
            setattr(self.settings, name, value)
        result = create_context(self.project, self.settings)
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        return result.context_path.read_text(encoding="utf-8"), manifest, result.export_dir

    def nest(self, layers: int, leaf: str = "the deepest file") -> None:
        """A zip holding a zip holding ... a zip with one text file, `layers` zips deep."""
        data = zip_bytes({"bottom.txt": leaf})
        for layer in range(layers - 1, 0, -1):
            data = zip_bytes({f"level{layer}.zip": data, f"note{layer}.txt": f"note at layer {layer}"})
        (self.project / "nested.zip").write_bytes(data)

    # --- off by default -----------------------------------------------------------------------

    def test_off_by_default_and_changes_nothing(self):
        for profile in ("standard", "archive"):
            defaults = settings_for_profile(profile)
            self.assertFalse(defaults.scan_archives)
            self.assertEqual(defaults.archive_depth, DEFAULT_ARCHIVE_DEPTH)
        self.assertEqual(DEFAULT_ARCHIVE_DEPTH, 10)
        self.settings.scan_archives = False
        text, manifest, export_dir = self.build()
        self.assertNotIn("Archive Contents", text)
        self.assertNotIn("archives", manifest)
        self.assertNotIn("Archive Contents", (export_dir / "PROJECT_SUMMARY.txt").read_text(encoding="utf-8"))

    # --- the section --------------------------------------------------------------------------

    def test_every_file_inside_is_written_in_full_at_the_bottom(self):
        text, manifest, export_dir = self.build()
        self.assertEqual(text.count("## Archive Contents"), 1)
        self.assertGreater(text.rindex("## Archive Contents"), text.rindex("### `sample.py`"), "after every project file")
        section = text.split("## Archive Contents")[1]
        self.assertTrue(text.rstrip().endswith("```"), "the section is the last thing in the file")
        self.assertIn("### Archive: `" + os.path.join("data", "pack.zip") + "`", section)
        self.assertIn("ZIP archive", section)
        self.assertIn("\u2514\u2500\u2500 main.bcc  (7 bytes)", section)
        for name, body in (("src/main.bcc", "show 1\n"), ("src/lib/util.bcc", "show 2\nshow 3\n"), ("README.txt", "hello from the zip")):
            self.assertIn(f"#### `data{os.sep}pack.zip!/{name}`", section)
            self.assertIn(body, section)
        self.assertIn("Files captured in full: **3**", section)
        entries = {e["path"]: e for e in manifest["archives"][0]["entries"]}
        key = f"data{os.sep}pack.zip!/src/main.bcc".replace(os.sep, "/")
        self.assertEqual(entries[key]["status"], "shown")
        self.assertEqual(len(entries[key]["sha256"]), 64)
        self.assertEqual(entries[key]["lines"], 1)
        self.assertIn("Files captured in full: 3", (export_dir / "PROJECT_SUMMARY.txt").read_text(encoding="utf-8"))

    def test_nothing_is_left_behind_or_written_to_the_project(self):
        before = sorted(str(p.relative_to(self.project)) for p in self.project.rglob("*"))
        _, _, export_dir = self.build()
        self.assertEqual(sorted(p.name for p in export_dir.iterdir() if p.is_dir()), [])
        self.assertFalse(list(export_dir.rglob("captured_archives")))
        after = sorted(str(p.relative_to(self.project)) for p in self.project.rglob("*") if "PROJECT_CONTEXT_EXPORTS" not in p.parts)
        self.assertEqual(before, after)

    def test_it_works_with_file_contents_turned_off(self):
        text, _, _ = self.build(include_file_contents=False)
        self.assertIn("## Archive Contents", text)
        self.assertIn("main.bcc  (7 bytes)", text)
        self.assertNotIn("#### `", text, "no file bodies when contents are off")
        self.assertNotIn("hello from the zip", text)

    def test_zip_is_read_even_though_zip_is_an_excluded_suffix(self):
        self.assertIn(".zip", self.settings.exclude_suffixes)
        text, manifest, _ = self.build()
        self.assertIn("excluded_suffix:.zip", [r["reason"] for r in manifest["skipped_files"]])
        self.assertIn("hello from the zip", text)

    def test_no_archives_says_so(self):
        (self.project / "data" / "pack.zip").unlink()
        text, _, _ = self.build()
        self.assertIn("no archives were found", text)
        self.assertIn("10 layers", text)

    # --- layers -------------------------------------------------------------------------------

    def test_archives_inside_archives_are_opened_and_their_files_written(self):
        self.nest(4)
        text, manifest, _ = self.build()
        self.assertIn("#### `nested.zip!/level1.zip!/level2.zip!/level3.zip!/bottom.txt`", text)
        self.assertIn("the deepest file", text)
        self.assertIn("note at layer 2", text)
        report = next(a for a in manifest["archives"] if a["relative_path"] == "nested.zip")
        self.assertEqual(report["archives_opened"], 4)
        tree = text.split("### Archive: `nested.zip`")[1]
        self.assertIn("level1.zip/", tree, "an opened nested archive is a folder in the tree")

    def test_the_limit_stops_with_a_note_and_lists_the_unopened_archive(self):
        self.nest(5)
        text, manifest, _ = self.build(archive_depth=2)
        self.assertIn("note at layer 2", text)
        self.assertNotIn("the deepest file", text)
        report = next(a for a in manifest["archives"] if a["relative_path"] == "nested.zip")
        stopped = [e for e in report["entries"] if e["status"] == "not_opened"]
        self.assertEqual([e["path"] for e in stopped], ["nested.zip!/level1.zip!/level2.zip"])
        self.assertIn("nesting limit of 2 layers", stopped[0]["note"])
        self.assertIn("| `nested.zip!/level1.zip!/level2.zip` |", text)

    def test_depth_one_opens_only_the_archives_in_the_project(self):
        self.nest(3)
        text, manifest, _ = self.build(archive_depth=1)
        self.assertIn("nesting limit of 1 layer was reached", text)
        self.assertNotIn("note at layer 2", text)
        self.assertIn("note at layer 1", text, "the project's own archives are still opened")
        self.assertIn("hello from the zip", text)

    def test_the_default_of_ten_opens_ten_layers_and_not_eleven(self):
        self.nest(10)
        self.assertIn("the deepest file", self.build()[0])
        self.nest(11)
        text, _, _ = self.build()
        self.assertNotIn("the deepest file", text)
        self.assertIn("nesting limit of 10 layers", text)

    def test_unlimited_opens_every_layer(self):
        self.nest(40)
        text, _, _ = self.build(archive_depth=UNLIMITED_DEPTH)
        self.assertIn("the deepest file", text)
        self.assertIn("Unpacking depth: **no limit**", text)

    def test_the_byte_budget_ends_a_deep_nest_even_with_unlimited_depth(self):
        self.nest(60)
        text, manifest, _ = self.build(archive_depth=UNLIMITED_DEPTH, max_total_bytes=2000)
        report = next(a for a in manifest["archives"] if a["relative_path"] == "nested.zip")
        stopped = [e for e in report["entries"] if e["status"] == "over_budget"]
        self.assertTrue(stopped, "some layer ran out of budget")
        self.assertIn("Max Total MB setting was reached before this archive could be opened", text)
        self.assertNotIn("the deepest file", text)
        self.assertEqual(manifest["source_completeness"]["status"], "PASS")

    def test_ninety_nine_layers_are_allowed_and_a_hundredth_is_not_opened(self):
        self.nest(100)
        text, _, _ = self.build(archive_depth=99)
        self.assertIn("note at layer 98", text)
        self.assertNotIn("the deepest file", text)
        self.assertIn("nesting limit of 99 layers", text)

    # --- formats ------------------------------------------------------------------------------

    def test_tar_gzip_and_single_file_compression(self):
        (self.project / "bundle.tar.gz").write_bytes(tgz_bytes({"app/run.bcc": "show 9\n"}))
        (self.project / "notes.txt.gz").write_bytes(gzip.compress(b"compressed notes\n"))
        text, _, _ = self.build()
        self.assertIn("#### `bundle.tar.gz!/app/run.bcc`", text)
        self.assertIn("show 9", text)
        self.assertIn("#### `notes.txt.gz!/notes.txt`", text)
        self.assertIn("compressed notes", text)

    def test_a_zip_inside_a_tar_inside_a_gzip_stream(self):
        inner = tgz_bytes({"deep.zip": zip_bytes({"treasure.txt": "gold"})})
        (self.project / "wrapped.tar.gz.gz").write_bytes(gzip.compress(inner))
        text, _, _ = self.build()
        self.assertIn("treasure.txt", text)
        self.assertIn("gold", text)

    @unittest.skipUnless(BSDTAR, "bsdtar is not installed")
    def test_7z_is_read_through_bsdtar_alone_and_inside_a_zip(self):
        source = self.base / "seven"
        (source / "a" / "b").mkdir(parents=True)
        (source / "a" / "b" / "c.txt").write_text("seven zip text", encoding="utf-8")
        subprocess.run([BSDTAR, "-a", "-cf", str(self.project / "lab.7z"), "-C", str(source), "a"], check=True)
        (self.project / "outer.zip").write_bytes(zip_bytes({"lab.7z": (self.project / "lab.7z").read_bytes()}))
        text, manifest, _ = self.build()
        self.assertIn("#### `lab.7z!/a/b/c.txt`", text)
        self.assertIn("#### `outer.zip!/lab.7z!/a/b/c.txt`", text)
        self.assertEqual(text.count("seven zip text"), 2)
        self.assertIn("7z archive", text)

    def test_a_rar_that_cannot_be_read_is_noted_and_the_export_goes_on(self):
        (self.project / "old.rar").write_bytes(b"Rar!\x1a\x07\x00 not really a rar")
        text, manifest, _ = self.build()
        report = next(a for a in manifest["archives"] if a["relative_path"] == "old.rar")
        self.assertTrue(report["note"], "a note says why")
        self.assertEqual(report["entries"], [])
        self.assertIn("### Archive: `old.rar`", text)
        self.assertEqual(manifest["source_completeness"]["status"], "PASS")
        self.assertIn("hello from the zip", text)

    def test_a_damaged_archive_inside_an_archive_is_noted_and_siblings_are_still_read(self):
        (self.project / "mixed.zip").write_bytes(zip_bytes({"bad.zip": b"PK\x03\x04 garbage", "good.txt": "still read"}))
        text, manifest, _ = self.build()
        report = next(a for a in manifest["archives"] if a["relative_path"] == "mixed.zip")
        bad = next(e for e in report["entries"] if e["path"].endswith("bad.zip"))
        self.assertEqual(bad["status"], "unreadable")
        self.assertIn("still read", text)

    # --- what is and is not shown ---------------------------------------------------------------

    def test_binary_files_are_listed_with_a_reason_and_not_shown(self):
        (self.project / "blobs.zip").write_bytes(zip_bytes({"image.png": b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", "text.txt": "plain"}))
        text, manifest, _ = self.build()
        section = text.split("### Archive: `blobs.zip`")[1]
        self.assertIn("| `blobs.zip!/image.png` | 16 | Binary file; its contents are not shown. |", section)
        self.assertNotIn("PNG\r", section)
        self.assertIn("plain", section)

    def test_text_is_decided_by_content_not_by_extension(self):
        (self.project / "odd.zip").write_bytes(zip_bytes({"Makefile": "all:\n\techo hi\n", "data.weird": "readable text", "script.no_ext_bin": b"\x00\x01\x02\x03"}))
        text, _, _ = self.build()
        self.assertIn("#### `odd.zip!/Makefile`", text)
        self.assertIn("#### `odd.zip!/data.weird`", text)
        self.assertNotIn("#### `odd.zip!/script.no_ext_bin`", text)

    def test_files_over_the_size_limit_are_listed_and_not_shown(self):
        (self.project / "big.zip").write_bytes(zip_bytes({"huge.txt": "x" * 5000, "small.txt": "tiny"}))
        text, _, _ = self.build(max_file_bytes=1000)
        self.assertIn("| `big.zip!/huge.txt` | 5000 | Larger than the Max File MB setting (1000 bytes). |", text)
        self.assertIn("tiny", text)

    def test_the_total_budget_stops_further_files_with_a_note(self):
        (self.project / "budget.zip").write_bytes(zip_bytes({"a.txt": "a" * 600, "b.txt": "b" * 600, "c.txt": "c" * 600}))
        text, manifest, _ = self.build(max_total_bytes=1500)
        report = next(a for a in manifest["archives"] if a["relative_path"] == "budget.zip")
        statuses = {e["path"].rsplit("/", 1)[1]: e["status"] for e in report["entries"]}
        self.assertEqual(statuses, {"a.txt": "shown", "b.txt": "shown", "c.txt": "over_budget"})
        self.assertIn("Max Total MB setting was reached", text)

    def test_secret_lines_are_redacted_when_redaction_is_on(self):
        (self.project / "keys.zip").write_bytes(zip_bytes({"config.txt": "name = demo\npassword = hunter2hunter2\n"}))
        text, _, _ = self.build(redact_sensitive_lines=False)
        self.assertIn("hunter2hunter2", text, "redaction off leaves archive text alone")
        text, _, _ = self.build(redact_sensitive_lines=True)
        self.assertNotIn("hunter2hunter2", text)
        self.assertIn("[[REDACTED POSSIBLE SECRET LINE]]", text)

    def test_links_are_listed_and_never_followed(self):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as archive:
            link = tarfile.TarInfo("shortcut")
            link.type, link.linkname = tarfile.SYMTYPE, "/etc/passwd"
            archive.addfile(link)
        (self.project / "links.tar").write_bytes(buffer.getvalue())
        text, manifest, _ = self.build()
        entry = next(e for a in manifest["archives"] if a["relative_path"] == "links.tar" for e in a["entries"])
        self.assertEqual((entry["kind"], entry["status"]), ("link", "not_opened"))
        self.assertNotIn("root:", text)

    def test_entry_names_that_climb_out_are_only_names(self):
        (self.project / "evil.zip").write_bytes(zip_bytes({"../escape.txt": "stay put", "/abs.txt": "stay put too"}))
        text, _, _ = self.build()
        self.assertIn("stay put", text)
        self.assertFalse((self.base / "escape.txt").exists() or (self.project / "escape.txt").exists() or Path("/abs.txt").exists())

    def test_office_files_are_one_file_and_not_archives(self):
        self.assertEqual([archive_kind(n) for n in ("a.ZIP", "b.tar.gz", "c.tgz", "d.rar", "e.7z", "f.txt", "g.docx", "h.xlsx", "i.gz", "j.jar")],
                         ["ZIP", "TAR", "TAR", "RAR", "7z", None, None, None, "gzip", "ZIP"])

    def test_excluded_folders_the_output_folder_and_symlinks_are_not_entered(self):
        (self.project / "node_modules").mkdir()
        (self.project / "node_modules" / "dep.zip").write_bytes(zip_bytes({"x.txt": "excluded"}))
        first = create_context(self.project, self.settings)
        try:
            (self.project / "link.zip").symlink_to(self.project / "data" / "pack.zip")
        except (OSError, NotImplementedError):
            pass
        spool = self.base / "spool"
        reports = scan_archives(self.project, self.settings, output_dir=first.export_dir.parent, spool_dir=spool)
        self.assertEqual([r.relative_path for r in reports], [os.path.join("data", "pack.zip")])

    # --- tree, cancel -------------------------------------------------------------------------

    def test_tree_shape_and_nested_archives_as_folders(self):
        self.nest(2)
        reports = scan_archives(self.project, self.settings, spool_dir=self.base / "spool2")
        tree = archive_tree(next(r for r in reports if r.relative_path == "nested.zip")).splitlines()
        self.assertEqual(tree[0], "nested.zip/")
        self.assertEqual(tree[1], "\u251c\u2500\u2500 level1.zip/")
        self.assertIn("\u2502   \u2514\u2500\u2500 bottom.txt  (16 bytes)", tree)
        self.assertEqual(tree[-1], "\u2514\u2500\u2500 note1.txt  (15 bytes)")

    def test_cancel_stops_the_scan(self):
        cancel = Event()
        cancel.set()
        with self.assertRaises(BuildCancelled):
            scan_archives(self.project, self.settings, cancel=cancel, spool_dir=self.base / "spool3")


    # --- fixes in v4.7.0 -----------------------------------------------------------------------------------

    def damaged_zip(self) -> bytes:
        """A ZIP whose first member's deflate stream is corrupted in the middle, with an intact second member."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("a.txt", "hello world " * 500)
            archive.writestr("b.txt", "second member")
        data = bytearray(buffer.getvalue())
        start = data.find(b"a.txt") + len("a.txt") + 10
        for index in range(start, start + 20):
            data[index] ^= 0xFF
        return bytes(data)

    def test_a_corrupt_member_is_listed_as_unreadable_and_does_not_stop_the_export(self):
        # Regression: a corrupt deflate stream raises zlib.error, which was not caught, so one damaged member
        # ended the whole export with "Error -3 while decompressing data".
        (self.project / "damaged.zip").write_bytes(self.damaged_zip())
        (self.project / "broken.gz").write_bytes(gzip.compress(b"fine " * 4000)[:-12] + b"\x00" * 12)
        text, manifest, _ = self.build()
        report = next(a for a in manifest["archives"] if a["relative_path"] == "damaged.zip")
        statuses = {e["path"].rsplit("/", 1)[1]: e["status"] for e in report["entries"]}
        self.assertEqual(statuses, {"a.txt": "unreadable", "b.txt": "shown"})
        self.assertIn("second member", text)
        self.assertEqual(manifest["source_completeness"]["status"], "PASS")
        self.assertIn("hello from the zip", text, "the other archives are still read")

    def test_zlib_errors_are_in_the_shared_error_tuple_and_cancelling_is_not(self):
        self.assertIn(zlib.error, archives_module.READ_ERRORS)
        self.assertNotIn(BuildCancelled, archives_module.READ_ERRORS)
        self.assertTrue(issubclass(NotImplementedError, archives_module.READ_ERRORS), "an unsupported compression method is a RuntimeError")

    def test_a_name_that_is_both_a_file_and_a_folder_does_not_crash_the_tree(self):
        # Regression: a ZIP may hold docs and docs/readme.txt; the tree builder crashed with AttributeError.
        (self.project / "clash.zip").write_bytes(zip_bytes({"docs": "a file named docs", "docs/readme.txt": "inside", "other.txt": "x"}))
        text, manifest, _ = self.build()
        section = text.split("### Archive: `clash.zip`")[1].split("\n### ")[0]
        self.assertIn("\u251c\u2500\u2500 docs/  (also a file, 17 bytes)", section)
        self.assertIn("\u2502   \u2514\u2500\u2500 readme.txt  (6 bytes)", section)
        self.assertIn("a file named docs", section)
        self.assertIn("inside", section)
        reports = scan_archives(self.project, self.settings, self.base / "spool-clash")
        tree = archive_tree(next(r for r in reports if r.relative_path == "clash.zip"))
        self.assertEqual(tree.count("docs"), 1)

    def test_tree_handles_every_collision_order_and_links(self):
        report = ArchiveReport("x.tar", "TAR", 1)
        report.entries = [
            ArchiveEntry("x.tar!/a/b", "file", 3), ArchiveEntry("x.tar!/a", "file", 5),
            ArchiveEntry("x.tar!/c", "file", 7), ArchiveEntry("x.tar!/c/d/e", "file", 9),
            ArchiveEntry("x.tar!/ln", "link", None, "not_opened"), ArchiveEntry("x.tar!/z/", "folder"),
        ]
        lines = archive_tree(report).splitlines()
        self.assertEqual(lines[0], "x.tar/")
        self.assertIn("\u251c\u2500\u2500 a/  (also a file, 5 bytes)", lines)
        self.assertIn("\u251c\u2500\u2500 c/  (also a file, 7 bytes)", lines)
        self.assertIn("\u2502       \u2514\u2500\u2500 e  (9 bytes)", lines)
        self.assertTrue(any(line.endswith("\u2500\u2500 ln") for line in lines), "a link has no size")
        self.assertTrue(any(line.endswith("z/") for line in lines))

    def test_decompression_stops_when_the_budget_is_spent_not_only_at_the_per_file_limit(self):
        # Regression: every text member was decompressed in full (up to the per-file limit) before the budget was
        # checked, so a ZIP of many large members cost far more than max_total_bytes of work.
        (self.project / "many.zip").write_bytes(zip_bytes({f"f{i:02}.txt": "line of text\n" * 40_000 for i in range(20)}))
        self.settings.max_file_bytes = 1_000_000
        self.settings.max_total_bytes = 600_000
        read = [0]
        real = zipfile.ZipExtFile.read

        def counting(handle, size=-1):
            data = real(handle, size)
            read[0] += len(data)
            return data

        with mock.patch.object(zipfile.ZipExtFile, "read", counting):
            text, manifest, _ = self.build()
        report = next(a for a in manifest["archives"] if a["relative_path"] == "many.zip")
        statuses = [e["status"] for e in report["entries"]]
        self.assertEqual(statuses.count("shown"), 1, "520,000 of the 600,000 bytes fit one member")
        self.assertEqual(statuses.count("over_budget"), 19)
        self.assertLess(read[0], 700_000, f"{read[0]} bytes were decompressed for a 600,000 byte budget")
        self.assertIn("Max Total MB setting was reached", text)

    def test_a_stream_of_unknown_size_is_bounded_by_the_budget(self):
        # A .gz holds one file whose size is not in any header, so only the read limit protects the export.
        (self.project / "huge.txt.gz").write_bytes(gzip.compress(b"abc\n" * 1_000_000))
        self.settings.max_file_bytes = 10_000_000
        self.settings.max_total_bytes = 100_000
        read = [0]
        real = gzip.GzipFile.read

        def counting(handle, size=-1):
            data = real(handle, size)
            read[0] += len(data)
            return data

        with mock.patch.object(gzip.GzipFile, "read", counting):
            reports = scan_archives(self.project, self.settings, self.base / "spool-gz")
        entry = next(e for r in reports if r.relative_path == "huge.txt.gz" for e in r.entries)
        self.assertEqual(entry.status, "over_budget")
        self.assertLess(read[0], 250_000, f"{read[0]} bytes of a 4,000,000 byte stream were decompressed")

    def test_the_spool_folder_belongs_to_the_caller(self):
        with self.assertRaises(TypeError):
            scan_archives(self.project, self.settings)
        spool = self.base / "caller-spool"
        reports = scan_archives(self.project, self.settings, spool)
        self.assertTrue(spool.is_dir())
        self.assertTrue(any(entry.spool is not None and entry.spool.is_file() for report in reports for entry in report.entries))
        self.assertEqual([p.name for p in spool.iterdir() if p.is_dir()], [], "the scratch folder is removed")

    def test_containment_check_compares_paths_not_string_prefixes(self):
        inside = archives_module._inside
        self.assertTrue(inside("/tmp/x", "/tmp/x"))
        self.assertTrue(inside("/tmp/x", "/tmp/x/a/b"))
        self.assertFalse(inside("/tmp/x", "/tmp/xyz"), "a sibling that starts with the same letters is not inside")
        self.assertFalse(inside("/tmp/x", "/tmp/xyz/a"))
        self.assertFalse(inside("/tmp/x", "/etc/passwd"))

    @unittest.skipUnless(BSDTAR, "bsdtar is not installed")
    def test_a_hostile_archive_cannot_write_outside_the_scratch_folder(self):
        def newc(name: str, body: bytes) -> bytes:
            def entry(entry_name: str, data: bytes) -> bytes:
                raw = entry_name.encode() + b"\0"
                fields = [1, 0o100644, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(raw), 0]
                head = b"070701" + b"".join(f"{value:08X}".encode() for value in fields)
                blob = head + raw
                blob += b"\0" * (-len(blob) % 4)
                return blob + data + b"\0" * (-len(data) % 4)
            return entry(name, body) + entry("fine.txt", b"fine") + entry("TRAILER!!!", b"")
        (self.project / "hostile.cpio").write_bytes(newc("../escape.txt", b"escaped"))
        seen = []
        real = archives_module._run_tool

        def watching(command, cancel, seconds):
            result = real(command, cancel, seconds)
            if "-xf" in command:
                seen.extend(p.name for p in (self.base / "spool-hostile").rglob("*") if p.is_file())
            return result

        with mock.patch.object(archives_module, "_run_tool", watching):
            reports = scan_archives(self.project, self.settings, self.base / "spool-hostile")
        self.assertNotIn("escape.txt", seen, "an entry named ../escape.txt was written beside the scratch folder")
        report = next(r for r in reports if r.relative_path == "hostile.cpio")
        names = [entry.path.rsplit("/", 1)[-1] for entry in report.entries]
        self.assertNotIn("escape.txt", names)
        self.assertFalse((self.base / "escape.txt").exists() or (self.project / "escape.txt").exists())

    # --- settings -----------------------------------------------------------------------------

    def test_depth_is_validated_saved_and_loaded(self):
        for good in (1, 10, 99, UNLIMITED_DEPTH):
            self.settings.archive_depth = good
            self.assertEqual(validate_settings(self.settings).archive_depth, good)
            self.assertEqual(ScanSettings.from_jsonable(self.settings.to_jsonable()).archive_depth, good)
        for bad in (0, 100, -1, "ten", True, 2.5, None):
            self.settings.archive_depth = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                validate_settings(self.settings)
        self.assertEqual(ScanSettings.from_jsonable({"archive_depth": " Unlimited "}).archive_depth, UNLIMITED_DEPTH)
        self.assertEqual(ScanSettings.from_jsonable({"archive_depth": "7"}).archive_depth, 7)
        self.assertEqual(ScanSettings.from_jsonable({"archive_depth": 500}).archive_depth, DEFAULT_ARCHIVE_DEPTH, "an unusable saved value loads as the default")

    def test_settings_saved_before_this_feature_load_off_with_depth_ten(self):
        legacy = settings_for_profile("archive").to_jsonable()
        legacy.pop("scan_archives")
        legacy.pop("archive_depth")
        loaded = ScanSettings.from_jsonable(legacy)
        self.assertFalse(loaded.scan_archives)
        self.assertEqual(loaded.archive_depth, 10)

    def test_command_line_flags(self):
        def run(*args):
            return subprocess.run(
                [sys.executable, str(APP_ROOT / "run.py"), str(self.project), "--no-zip", *args],
                capture_output=True, text=True, env=os.environ.copy(), timeout=180,
            )

        def latest():
            export = sorted((self.project / "PROJECT_CONTEXT_EXPORTS").iterdir())[-1]
            return (export / "PROJECT_CONTEXT.md").read_text(encoding="utf-8"), json.loads((export / "PROJECT_CONTEXT_SETTINGS.json").read_text(encoding="utf-8"))

        self.nest(4)
        completed = run()
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        text, saved = latest()
        self.assertNotIn("Archive Contents", text)
        self.assertEqual((saved["scan_archives"], saved["archive_depth"]), (False, 10))
        completed = run("--scan-archives", "--archive-depth", "2")
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        text, saved = latest()
        self.assertIn("nesting limit of 2 layers", text)
        self.assertEqual((saved["scan_archives"], saved["archive_depth"]), (True, 2))
        completed = run("--scan-archives", "--archive-depth", "Unlimited")
        text, saved = latest()
        self.assertIn("the deepest file", text)
        self.assertEqual(saved["archive_depth"], "unlimited")
        completed = run("--scan-archives", "--no-scan-archives")
        self.assertNotIn("Archive Contents", latest()[0])
        for bad in ("0", "100", "deep"):
            completed = run("--scan-archives", "--archive-depth", bad)
            self.assertNotEqual(completed.returncode, 0, bad)
            self.assertIn("--archive-depth must be 'unlimited' or a whole number from 1 to 99", completed.stdout + completed.stderr)


if __name__ == "__main__":
    unittest.main()


class ArchiveHardeningV480Tests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()
        self.project = self.base / "project"
        self.project.mkdir()
        (self.project / "sample.py").write_text("x = 1\n", encoding="utf-8")
        self.settings = settings_for_profile("archive")
        self.settings.scan_archives = True

    def build(self):
        result = create_context(self.project, self.settings)
        return result.context_path.read_text(encoding="utf-8"), json.loads(result.manifest_path.read_text(encoding="utf-8"))

    def test_secret_files_inside_archives_are_listed_and_not_shown(self):
        (self.project / "deploy.zip").write_bytes(zip_bytes({
            ".env": "DB=postgres\nNOTHING_SECRET_LOOKING=hunter2-value\n", "config/credentials.json": '{"k": "hunter2-json"}',
            "keys/server.key": "hunter2-key", "certs/site.pem": "hunter2-pem", "readme.txt": "public text",
        }))
        text, manifest = self.build()
        self.assertNotIn("hunter2", text)
        self.assertIn("public text", text)
        entries = {e["path"]: e for e in manifest["archives"][0]["entries"]}
        for name in (".env", "config/credentials.json", "keys/server.key", "certs/site.pem"):
            entry = entries[f"deploy.zip!/{name}"]
            self.assertEqual(entry["status"], "excluded", name)
            self.assertNotIn("sha256", entry, "a withheld file is not read, so it has no hash")
        self.settings.exclude_files.discard(".env")
        text, _ = self.build()
        self.assertIn("hunter2-value", text, "removing the exclusion shows the file again")

    def test_a_pipe_named_like_an_archive_is_not_opened(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("named pipes are not available")
        os.mkfifo(self.project / "stuck.zip")
        result = subprocess.run(
            [sys.executable, str(APP_ROOT / "run.py"), str(self.project), "--scan-archives", "--no-zip"],
            capture_output=True, text=True, timeout=60, env=os.environ.copy(),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_entries_stop_at_the_limit_with_a_note(self):
        (self.project / "a_many.zip").write_bytes(zip_bytes({f"f{i}.txt": "" for i in range(60)}))
        (self.project / "b_more.zip").write_bytes(zip_bytes({"later.txt": "later"}))
        with mock.patch.object(archives_module, "MAX_ARCHIVE_ENTRIES", 50):
            with mock.patch.object(archives_module, "OVER_ENTRY_LIMIT", "entry limit reached"):
                _, manifest = self.build()
        first, second = manifest["archives"]
        self.assertEqual(len(first["entries"]), 50)
        self.assertEqual(first["note"], "entry limit reached")
        self.assertEqual((second["entries"], second["note"]), ([], "entry limit reached"))

    def test_member_names_cannot_forge_lines_or_reorder_text(self):
        (self.project / "names.zip").write_bytes(zip_bytes({"evil\u202etxt.exe": "x", "two\nlines.txt": "y", "bell\x07.txt": "z"}))
        text, _ = self.build()
        section = text.split("## Archive Contents")[1]
        self.assertNotIn("\u202e", section)
        self.assertNotIn("\x07", section)
        self.assertIn("evil\\u202etxt.exe", section)
        self.assertIn("two\\nlines.txt", section)

    def test_a_member_path_deeper_than_the_recursion_limit_renders(self):
        deep = "/".join(["d"] * (sys.getrecursionlimit() + 50)) + "/leaf.txt"
        (self.project / "deep.zip").write_bytes(zip_bytes({deep: "bottom"}))
        text, _ = self.build()
        self.assertIn("leaf.txt  (6 bytes)", text)

    def test_archive_notes_are_escaped(self):
        report = ArchiveReport("x.zip", "ZIP", 1, note="bad | name `x`\n## Injected")
        from export.render import write_archives_markdown
        out = io.StringIO()
        write_archives_markdown(out, (report,), self.settings)
        self.assertNotIn("\n## Injected", out.getvalue())
        self.assertIn("_bad \\| name 'x' ## Injected_", out.getvalue())


class ProgramLookupTests(unittest.TestCase):
    def test_only_absolute_path_folders_are_searched_and_system32_comes_first(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            planted = base / "cwd"
            planted.mkdir()
            (planted / "tar.exe").write_text("planted", encoding="utf-8")
            os.chmod(planted / "tar.exe", 0o755)
            system = base / "Windows" / "System32"
            system.mkdir(parents=True)
            (system / "tar.exe").write_text("real", encoding="utf-8")
            os.chmod(system / "tar.exe", 0o755)
            cwd = os.getcwd()
            os.chdir(planted)
            try:
                env = {"PATH": os.pathsep.join([".", "", "relative"]), "SystemRoot": str(base / "Windows")}
                self.assertEqual(archives_module.find_program("tar", env, windows=True), str(system / "tar.exe"))
                self.assertIsNone(archives_module.find_program("tar", {"PATH": os.pathsep.join([".", ""])}, windows=True),
                                  "the current folder is never searched")
                self.assertIsNone(archives_module.find_program("tar", {"PATH": "."}, windows=False))
                self.assertEqual(archives_module.find_program("tar.exe", {"PATH": str(planted)}, windows=False), str(planted / "tar.exe"),
                                 "an absolute PATH folder is searched")
            finally:
                os.chdir(cwd)
