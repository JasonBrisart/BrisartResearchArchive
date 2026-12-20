"""
File: tests/test_export.py

Purpose
-------
Verify the export engine end to end and the settings rules it depends on: outputs and
  manifest, ZIP hashes matching the manifest, the parallel ZIP writer (valid, ordered, block
  boundaries, forced ZIP64 records, members keeping each file's real modification time and a
  time the operating system cannot convert becoming 1980), compound-suffix and case-insensitive
  extension rules, settings that would silently do nothing being rejected, a file that cannot be
  staged being reported instead of aborting, Brisart Custom Code (.bcc) sources exported by both
  profiles with a bcc fence hint while compiled .bccbin artifacts stay out, a whole BCC
  repository (language files by both profiles; the recorded .args, .exit, .expected, .input,
  .seal, and .sha256 files by archive only; seed/bcc.exe by archive only, as a binary file kept
  byte for byte in the ZIP and listed without contents; build/ and the generated .bcc- folders
  never), the BCC test results archive reads from build/ (build/ itself and the
  newest run only, only in a BCC repository, never twice), the fast line
  count and redaction matching their
  reference rules exactly, Git State pruning excluded folders, identical results with 1 or 8 threads, auto and
  clamped worker counts, single-read capture, Markdown-only redaction, completeness stops,
  cancellation and failure cleanup, unique and flat output folders, output-folder safety,
  pruning, symlinks, embedded fences, settings validation and loading, Git branch names, CPU
  core detection, that export/ loads without application/storage.py, the GUI, tkinter, or
  urllib.request, and that application/identity.py imports nothing else.
  Since v4.7.0 it also verifies that the table of contents and the manifest's sections list equal
  the headings of the file they describe for six combinations of switches; the File Type Summary
  adding up to the manifest and ordering by size; Largest Files ranking by size then path and capping
  at ten; the Export Settings section; the bullet-list header; the BCC ledger, run log, and history
  extensions (archive only, and the run log and revision history folders staying excluded); the
  redaction of quoted keys, SECRET_KEY, and Authorization without hiding lines that only mention a key
  word; Git's branch-name rules; and a crafted .git/HEAD being unable to put text into the file.
  Since v4.8.0 it also verifies the character limit (every part at most the limit, counted as on
  disk; the parts joined in order equal an export without a limit; parts listed in the manifest,
  summary, and ZIP; a line longer than a part cut and kept; flat output removing a longer export's
  parts; the limit validated), the expert output switches (each section or file gone, the table of
  contents following, the completeness stop still working with its section off), and the v4.8.0
  fixes: a folder named like an excluded file or suffix exported; folders deeper than the recursion
  limit exported and drawn; a name with backticks unable to close the Folder Tree; a custom output
  folder leaving out only what the tool wrote; the tree not following a link out of the project;
  control and bidirectional characters escaped; the root unable to break its code span; credential
  files excluded by both profiles; a file swapped for a link after discovery refused without
  O_NOFOLLOW; PEM blocks, token formats, and URL passwords redacted while placeholders stay; and the
  Git reader comparing links as links, hashing in chunks, refusing an object that inflates past its
  cap and a HEAD that is a pipe or too large, and walking a self-containing or very wide tree safely.
  Since v4.9.0 it also verifies that a binary file under a text extension is marked binary with no
  line count and listed, not embedded, while UTF-8 text beside it is embedded, and that the
  standard profile leaves .exe out by extension.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT, IsolatedStateMixin), export/events.py,
  export/git_state.py, export/pipeline.py, export/render.py, export/scan.py,
  export/snapshot.py, and export/settings.py. Run by
  unittest discovery; nothing imports it.

Settings / parameters
---------------------
Each engine test gets a temporary project and points PCH_STATE_DIR at a temporary folder.
  Core counts are patched (export.settings.detect_cpu_cores) where a result depends on them,
  so outcomes do not depend on the test machine.

Edge cases
----------
The symlink test is skipped where unprivileged symlinks are not allowed (common on Windows
  without Developer Mode).

Known limitations
-----------------
Fixture projects are small; behavior on very large projects, network drives, and every
  platform is not covered.

Examples
--------
From the directory containing run.py:

    python -m unittest discover -s tests -p test_export.py -v
"""

from pathlib import Path
from threading import Event
from unittest import mock
import hashlib
import json
import os
import random
import re
import time
import zlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

from support import APP_ROOT, IsolatedStateMixin

from export.events import BuildCancelled
from export.git_state import build_git_state, is_valid_branch, read_head_ref
from export.pipeline import create_context, validate_root
from export.render import _SECRET_PATTERN, heading_anchor, redact_text, safe_read, source_fence
from export.scan import count_lines
import export.snapshot as snapshot
from export.settings import (
    ScanSettings,
    detect_cpu_cores,
    normalize_extension,
    resolve_workers,
    settings_for_profile,
    validate_settings,
    worker_limit,
)


# A tiny stand-in for a Windows program: the MZ header and a NUL, so it is binary.
SEED_EXE = b"MZ\x90\x00\x03\x00\x00\x00bcc!"


class EngineTests(IsolatedStateMixin, unittest.TestCase):
    def setUp(self):
        self.isolate()
        self.project = self.base / "project"
        self.project.mkdir()
        (self.project / "sample.py").write_text("print('hello')\n", encoding="utf-8")
        self.settings = settings_for_profile("archive")

    def build(self, **kwargs):
        return create_context(self.project, self.settings, **kwargs)

    def exports(self):
        return self.project / "PROJECT_CONTEXT_EXPORTS"

    def assert_no_staging(self):
        if self.exports().exists():
            self.assertEqual([p.name for p in self.exports().iterdir() if p.name.startswith(".pch-")], [])

    def test_archive_export_outputs_and_manifest(self):
        result = self.build()
        for path in (result.context_path, result.manifest_path, result.summary_path, result.settings_path, result.snapshot_path):
            self.assertTrue(path.is_file(), path)
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_completeness"]["status"], "PASS")
        self.assertEqual(manifest["settings"]["workers"], "auto")
        self.assertGreaterEqual(manifest["summary"]["capture_workers"], 1)
        self.assertEqual(manifest["author"], "Jason Brisart")
        self.assertEqual(manifest["affiliation"], "Brisart Research Archive")
        self.assertNotIn("repository_url", manifest)
        for path in (result.context_path, result.manifest_path, result.summary_path):
            self.assertNotIn("github", path.read_text(encoding="utf-8").lower(), path)
        self.assertIn("Affiliation: **Brisart Research Archive**", result.context_path.read_text(encoding="utf-8"))
        self.assert_no_staging()

    def test_zip_members_keep_the_original_modification_time(self):
        kept = time.mktime((2020, 1, 2, 3, 4, 6, 0, 0, -1))
        ancient = time.mktime((1975, 6, 7, 8, 9, 10, 0, 0, -1))
        (self.project / "old.py").write_text("z = 3\n", encoding="utf-8")
        os.utime(self.project / "sample.py", (kept, kept))
        os.utime(self.project / "old.py", (ancient, ancient))
        with zipfile.ZipFile(self.build().snapshot_path) as archive:
            self.assertEqual(archive.getinfo("project_files/sample.py").date_time, (2020, 1, 2, 3, 4, 6))
            self.assertEqual(archive.getinfo("project_files/old.py").date_time, (1980, 1, 1, 0, 0, 0))
            self.assertEqual(archive.getinfo("PROJECT_CONTEXT.md").date_time[0], time.localtime().tm_year)

    def test_unconvertible_file_times_become_1980_instead_of_failing(self):
        path = self.base / "a.txt"
        path.write_text("x", encoding="utf-8")
        zip_path = self.base / "t.zip"
        with mock.patch("export.snapshot.time.localtime", side_effect=OSError(22, "Invalid argument")):
            snapshot.write_zip(zip_path, [(path, "a.txt")], workers=1)
        with zipfile.ZipFile(zip_path) as archive:
            self.assertEqual(archive.getinfo("a.txt").date_time, (1980, 1, 1, 0, 0, 0))

    def test_compound_suffixes_and_configured_case_apply_to_exclusions(self):
        (self.project / "deep").mkdir()
        for name in ("app.js", "app.min.js", "notes.toml", "x.tmp", "deep/lib.MIN.JS"):
            (self.project / name).write_text("v = 1\n", encoding="utf-8")
        self.settings.include_extensions |= {".js", ".TOML"}
        self.settings.exclude_suffixes |= {".min.js", ".TMP"}
        result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        skipped = {Path(r["relative_path"]).as_posix(): r["reason"] for r in manifest["skipped_files"]}
        self.assertTrue({"app.js", "notes.toml"} <= included, included)
        self.assertEqual(skipped["app.min.js"], "excluded_suffix:.min.js")
        self.assertEqual(skipped["deep/lib.MIN.JS"], "excluded_suffix:.min.js")
        self.assertEqual(skipped["x.tmp"], "excluded_suffix:.tmp")
        tree = result.context_path.read_text(encoding="utf-8").split("## Folder Tree")[1].split("## File Index")[0]
        self.assertIn("app.js", tree)
        self.assertNotIn("min.js", tree.lower())

    def test_settings_that_would_silently_do_nothing_are_rejected(self):
        cases = (
            (lambda s: s.include_extensions.clear(), "include_extensions is empty"),
            (lambda s: setattr(s, "include_extensions", {"py"}), "must start with a dot"),
            (lambda s: s.exclude_suffixes.add("min.js"), "must start with a dot"),
            (lambda s: s.exclude_dirs.add("lib/gen"), "single name"),
            (lambda s: s.exclude_files.add("lib\\gen.py"), "single name"),
        )
        for change, message in cases:
            with self.subTest(message=message):
                self.settings = settings_for_profile("archive")
                change(self.settings)
                with self.assertRaisesRegex(ValueError, message):
                    validate_settings(self.settings)
                with self.assertRaisesRegex(ValueError, message):
                    self.build()
        self.assertFalse(self.exports().exists())
        for profile in ("standard", "archive"):
            validate_settings(settings_for_profile(profile))

    def test_a_file_that_cannot_be_staged_is_reported_instead_of_aborting(self):
        (self.project / "deep").mkdir()
        (self.project / "deep" / "gen.py").write_text("y = 2\n", encoding="utf-8")
        real = Path.write_bytes
        def refuse(path, data):
            if path.name == "gen.py":
                raise OSError(36, "File name too long")
            return real(path, data)
        self.settings = settings_for_profile("standard")
        with mock.patch.object(Path, "write_bytes", refuse):
            manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        reasons = {Path(r["relative_path"]).as_posix(): r["reason"] for r in manifest["skipped_files"]}
        self.assertEqual(reasons["deep/gen.py"], "read_unavailable")
        self.assertEqual([r["relative_path"] for r in manifest["included_files"]], ["sample.py"])
        self.assertEqual(manifest["source_completeness"]["status"], "FAIL")
        self.settings = settings_for_profile("archive")
        with mock.patch.object(Path, "write_bytes", refuse):
            with self.assertRaisesRegex(ValueError, "gen.py"):
                self.build()
        self.assert_no_staging()

    def test_zip_hashes_match_manifest(self):
        result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        with zipfile.ZipFile(result.snapshot_path) as archive:
            for record in manifest["included_files"]:
                data = archive.read("project_files/" + Path(record["relative_path"]).as_posix())
                self.assertEqual(hashlib.sha256(data).hexdigest(), record["sha256"])

    def test_sequential_and_parallel_capture_match(self):
        for index in range(25):
            (self.project / f"file_{index:02}.txt").write_text(f"line {index}\n" * index, encoding="utf-8")
        self.settings.workers = 1
        one = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.settings.workers = 8
        with mock.patch("export.settings.detect_cpu_cores", return_value=8):
            eight = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(eight["summary"]["capture_workers"], 8)
        self.assertEqual(one["included_files"], eight["included_files"])

    def test_auto_workers_use_every_detected_core(self):
        with mock.patch("export.settings.detect_cpu_cores", return_value=6):
            result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["settings"]["workers"], "auto")
        self.assertEqual(manifest["summary"]["capture_workers"], 6)
        self.assertIn("Capture workers: **6 (auto)**", result.context_path.read_text(encoding="utf-8"))
        self.assertIn("Capture workers: 6 (auto)", result.summary_path.read_text(encoding="utf-8"))

    def test_explicit_workers_are_limited_to_detected_cores(self):
        self.settings.workers = 16
        with mock.patch("export.settings.detect_cpu_cores", return_value=4):
            result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["settings"]["workers"], 16)
        self.assertEqual(manifest["summary"]["capture_workers"], 4)
        self.assertIn("4 (requested 16, limited to available CPU cores)", result.context_path.read_text(encoding="utf-8"))

    def test_bcc_source_is_exported_in_both_profiles(self):
        (self.project / "app.bcc").write_text('do greet(name: Text):\n    return "Hi " + name\n', encoding="utf-8")
        (self.project / "app.bccbin").write_text("compiled artifact", encoding="utf-8")
        for profile in ("standard", "archive"):
            self.settings = settings_for_profile(profile)
            self.settings.include_file_contents = True
            result = self.build()
            manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
            included = {r["relative_path"]: r["extension"] for r in manifest["included_files"]}
            skipped = {r["relative_path"]: r["reason"] for r in manifest["skipped_files"]}
            self.assertEqual(included.get("app.bcc"), ".bcc", profile)
            self.assertEqual(skipped.get("app.bccbin"), "extension_not_included", profile)
            self.assertIn("```bcc\ndo greet(name: Text):", result.context_path.read_text(encoding="utf-8"))

    def bcc_repository(self):
        """A miniature BCC repository: the language's files, what it records beside them, and what bcc generates."""
        files = {
            "cli.bcc": "show 1\n", "version.bcc": "give 1\n", "docs/README.bccdoc": "title BCC\n",
            "data/list.bccv": "[1, 2]\n", "examples/values.bccpkg": "BCC-PACKAGE-1\n",
            "tests/commands/hello.bcc": "show 2\n", "tests/commands/hello.args": "--x\n", "tests/commands/hello.exit": "0\n",
            "tests/commands/hello.expected": "2\n", "tests/commands/hello.input": "in\n", "tests/commands/Hello2.EXPECTED": "3\n",
            "seed/bcc.exe": "MZ binary", "seed/bcc.exe.sha256": "abc  bcc.exe\n", "seed/bcc.exe.seal": "bcc.exe sealed abc\n",
            "build/cache/out.bccdoc": "generated\n", "app.bccbin": "compiled",
            ".bcc-runlog/events.chain": "x", ".bcc-runlog/detail/000001.code": "x", ".bcc-revisions/cli.bcc.history": "x",
            ".bcc-revisions/old.bcc": "stale copy\n", ".bcc-lease/a.bccv": "1\n", ".bcc-tmp/scratch.bcc": "show 9\n",
        }
        for name, text in files.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        (self.project / "seed/bcc.exe").write_bytes(SEED_EXE)

    def test_bcc_language_and_recorded_files_are_exported_by_archive(self):
        self.bcc_repository()
        result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        skipped = {Path(r["relative_path"]).as_posix(): r["reason"] for r in manifest["skipped_files"]}
        self.assertEqual(
            {name for name in included if name != "sample.py"},
            {"cli.bcc", "version.bcc", "docs/README.bccdoc", "data/list.bccv", "examples/values.bccpkg", "tests/commands/hello.bcc",
             "tests/commands/hello.args", "tests/commands/hello.exit", "tests/commands/hello.expected", "tests/commands/hello.input",
             "tests/commands/Hello2.EXPECTED", "seed/bcc.exe.sha256", "seed/bcc.exe.seal", "seed/bcc.exe"},
        )
        seed = next(r for r in manifest["included_files"] if Path(r["relative_path"]).as_posix() == "seed/bcc.exe")
        self.assertEqual((seed["binary"], seed["line_count"], seed["sha256"]), (True, None, hashlib.sha256(SEED_EXE).hexdigest()))
        self.assertEqual(skipped["app.bccbin"], "extension_not_included")
        for folder in (".bcc-runlog", ".bcc-revisions", ".bcc-lease", ".bcc-tmp"):
            self.assertEqual(skipped[folder], f"excluded_directory:{folder}")
        self.assertEqual(manifest["source_completeness"]["status"], "PASS")
        text = result.context_path.read_text(encoding="utf-8")
        for fence in ("```bccdoc\ntitle BCC", "```bccv\n[1, 2]", "```bccpkg\nBCC-PACKAGE-1", "```text\n2\n", "```text\nabc  bcc.exe"):
            self.assertIn(fence, text)
        tree = text.split("## Folder Tree")[1].split("## File Index")[0]
        for generated in (".bcc-", "build"):
            self.assertNotIn(generated, tree)
        for generated in ("stale copy", "scratch.bcc", "generated\n"):
            self.assertNotIn(generated, text)
        with zipfile.ZipFile(result.snapshot_path) as archive:
            self.assertEqual(archive.read("project_files/tests/commands/hello.expected"), b"2\n")
            self.assertEqual(archive.read("project_files/seed/bcc.exe"), SEED_EXE, "the program is kept byte for byte")
        heading = "### `" + str(Path("seed/bcc.exe")) + "`"
        listed = text.split(heading)[1].split("###")[0]
        self.assertIn("_Binary file, 12 bytes; its contents are not shown.", listed)
        self.assertNotIn("```", listed, "no program bytes are written into the context file")

    def test_standard_exports_the_bcc_language_but_not_the_recorded_files(self):
        self.bcc_repository()
        self.settings = settings_for_profile("standard")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        skipped = {Path(r["relative_path"]).as_posix(): r["reason"] for r in manifest["skipped_files"]}
        self.assertEqual(
            {name for name in included if name != "sample.py"},
            {"cli.bcc", "version.bcc", "docs/README.bccdoc", "data/list.bccv", "examples/values.bccpkg", "tests/commands/hello.bcc"},
        )
        for name in ("tests/commands/hello.args", "tests/commands/hello.exit", "tests/commands/hello.expected", "tests/commands/hello.input",
                     "seed/bcc.exe.sha256", "seed/bcc.exe.seal"):
            self.assertEqual(skipped[name], "extension_not_included", name)

    def bcc_results(self):
        """What `bcc verify` and BCC Studio.bat leave in build/: results, executables, a cache, and two run folders."""
        files = {
            "build/lists-tests.out": "CHECK FAIL sorted\n", "build/command.err": "usage\n", "build/studio-launch.txt": "stopped\n",
            "build/studio-crash-1.bccdoc": "title Crash\n", "build/lists-tests.exe": "MZ", "build/notes.md": "x\n",
            "build/cache/studio.out": "cached\n",
            "build/output/runs/20261203-055013-034/random-tests.out": "ERROR newest\n",
            "build/output/runs/20261203-055013-034/random-tests.exe": "MZ",
            "build/output/runs/20261202-101010-001/random-tests.out": "ERROR older\n",
        }
        for name, text in files.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def test_archive_exports_the_bcc_results_in_build_and_the_newest_run_only(self):
        self.bcc_repository()
        self.bcc_results()
        result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        self.assertEqual(
            {name for name in included if name.startswith("build/")},
            {"build/lists-tests.out", "build/command.err", "build/studio-launch.txt", "build/studio-crash-1.bccdoc",
             "build/output/runs/20261203-055013-034/random-tests.out"},
        )
        self.assertEqual(manifest["source_completeness"]["status"], "PASS")
        text = result.context_path.read_text(encoding="utf-8")
        self.assertIn("CHECK FAIL sorted", text)
        self.assertIn("ERROR newest", text)
        for absent in ("ERROR older", "cached\n", "generated\n"):
            self.assertNotIn(absent, text)
        tree = text.split("## Folder Tree")[1].split("## File Index")[0]
        self.assertIn("build/output/runs/20261203-055013-034/random-tests.out", tree)
        self.assertNotIn("random-tests.exe", tree)
        with zipfile.ZipFile(result.snapshot_path) as archive:
            names = archive.namelist()
            self.assertEqual(archive.read("project_files/build/lists-tests.out"), b"CHECK FAIL sorted\n")
            self.assertFalse([name for name in names if name.startswith("project_files/build/") and name.endswith(".exe")],
                             "build/ is read for results only, never for programs")

    def test_bcc_results_are_read_only_from_a_bcc_repository_and_only_by_archive(self):
        self.bcc_results()
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        self.assertFalse([name for name in included if name.startswith("build/")], "not a BCC repository: no cli.bcc and seed")
        self.bcc_repository()
        self.settings = settings_for_profile("standard")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        self.assertFalse([name for name in included if name.startswith("build/")], "standard includes .txt and .bccdoc but not .out")

    def test_a_build_folder_that_is_not_excluded_is_walked_normally_and_listed_once(self):
        self.bcc_repository()
        self.bcc_results()
        self.settings.exclude_dirs.discard("build")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        paths = [Path(r["relative_path"]).as_posix() for r in manifest["included_files"]]
        self.assertEqual(len(paths), len(set(paths)), "no file is captured twice")
        self.assertIn("build/output/runs/20261202-101010-001/random-tests.out", paths, "every run, since nothing excludes build")

    def test_a_bcc_result_over_the_file_limit_fails_required_completeness(self):
        self.bcc_repository()
        self.bcc_results()
        (self.project / "build" / "huge-tests.out").write_bytes(b"x" * 4096)
        self.settings.max_file_bytes = 1024
        with self.assertRaises(ValueError) as caught:
            self.build()
        self.assertIn("huge-tests.out", str(caught.exception))

    def test_zip_is_valid_ordered_and_parallel_safe(self):
        (self.project / "big.txt").write_bytes(b"block " * 300_000)
        (self.project / "empty.txt").write_bytes(b"")
        (self.project / "unicod\u00e9.txt").write_text("caf\u00e9\n", encoding="utf-8")
        self.settings.workers = 4
        with mock.patch("export.settings.detect_cpu_cores", return_value=4), mock.patch.object(snapshot, "BLOCK_BYTES", 65536):
            result = self.build()
        with zipfile.ZipFile(result.snapshot_path) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertEqual(names[:4], ["PROJECT_CONTEXT.md", "PROJECT_MANIFEST.json", "PROJECT_SUMMARY.txt", "PROJECT_CONTEXT_SETTINGS.json"])
            self.assertEqual(archive.read("project_files/big.txt"), b"block " * 300_000)
            self.assertEqual(archive.read("project_files/empty.txt"), b"")
            self.assertEqual(archive.read("PROJECT_CONTEXT.md"), result.context_path.read_bytes())
            self.assertIn("project_files/unicod\u00e9.txt", names)

    def test_zip64_records_round_trip(self):
        members = []
        for name, data in (("a.txt", b"x" * 300_000), ("b.bin", os.urandom(70_000)), ("c.txt", b"")):
            path = self.base / name
            path.write_bytes(data)
            members.append((path, f"project_files/{name}"))
        zip_path = self.base / "forced64.zip"
        with mock.patch.multiple(snapshot, ZIP64_LIMIT=1000, ZIP64_COUNT_LIMIT=2, BLOCK_BYTES=32768, IN_FLIGHT_BYTES=50_000):
            snapshot.write_zip(zip_path, members, workers=3)
        with zipfile.ZipFile(zip_path) as archive:
            self.assertIsNone(archive.testzip())
            for path, name in members:
                self.assertEqual(archive.read(name), path.read_bytes())

    def test_git_state_prunes_excluded_folders(self):
        git = self.project / ".git"
        def store(kind, body):
            raw = f"{kind} {len(body)}\0".encode() + body
            sha = hashlib.sha1(raw).hexdigest()
            target = git / "objects" / sha[:2] / sha[2:]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zlib.compress(raw))
            return sha
        blob = store("blob", b"print('hello')\n")
        tree = store("tree", b"100644 sample.py\0" + bytes.fromhex(blob))
        commit = store("commit", f"tree {tree}\nauthor a <a> 0 +0000\ncommitter a <a> 0 +0000\n\ninitial\n".encode())
        (git / "refs" / "heads").mkdir(parents=True)
        (git / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
        (git / "refs" / "heads" / "main").write_text(commit, encoding="utf-8")
        modules = self.project / "Node_Modules" / "pkg"
        modules.mkdir(parents=True)
        (modules / "index.js").write_text("x", encoding="utf-8")
        (self.project / "new.py").write_text("y = 2\n", encoding="utf-8")
        state = build_git_state(self.project, exclude_dirs={"node_modules"}, exclude_files=set())
        self.assertEqual((state.is_dirty, state.untracked_files, state.modified_files), (True, ("new.py",), ()))
        (self.project / "sample.py").write_text("changed\n", encoding="utf-8")
        self.assertEqual(build_git_state(self.project, exclude_dirs={"node_modules"}).modified_files, ("sample.py",))

    def test_source_changed_after_capture_does_not_change_outputs(self):
        def progress(event):
            if event.phase == "rendering":
                (self.project / "sample.py").write_text("changed = True\n", encoding="utf-8")
        result = self.build(progress=progress)
        self.assertIn("print('hello')", result.context_path.read_text(encoding="utf-8"))
        with zipfile.ZipFile(result.snapshot_path) as archive:
            self.assertEqual(archive.read("project_files/sample.py"), b"print('hello')\n")

    def test_redaction_is_markdown_only(self):
        (self.project / "config.txt").write_text("api_key = fixture-only\n", encoding="utf-8")
        result = self.build()
        self.assertNotIn("fixture-only", result.context_path.read_text(encoding="utf-8"))
        with zipfile.ZipFile(result.snapshot_path) as archive:
            self.assertIn(b"fixture-only", archive.read("project_files/config.txt"))

    def test_completeness_failure_leaves_no_staging(self):
        self.settings.max_file_bytes = 3
        with self.assertRaises(ValueError):
            self.build()
        self.assert_no_staging()

    def test_standard_profile_reports_failures_without_stopping(self):
        self.settings = settings_for_profile("standard")
        self.settings.max_file_bytes = 3
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_completeness"]["status"], "FAIL")

    def test_cancel_before_start(self):
        cancel = Event()
        cancel.set()
        with self.assertRaises(BuildCancelled):
            self.build(cancel=cancel)
        self.assertFalse(self.exports().exists())

    def test_cancel_during_render_cleans_staging(self):
        cancel = Event()
        with self.assertRaises(BuildCancelled):
            self.build(cancel=cancel, progress=lambda e: cancel.set() if e.phase == "rendering" else None)
        self.assertEqual(list(self.exports().iterdir()), [])

    def test_render_failure_cleans_staging(self):
        with mock.patch("export.pipeline.build_manifest", side_effect=OSError("fixture failure")):
            with self.assertRaises(OSError):
                self.build()
        self.assertEqual(list(self.exports().iterdir()), [])

    def test_same_second_builds_get_unique_folders(self):
        with mock.patch("export.pipeline.timestamp_slug", return_value="20260101_000000"):
            first = self.build().export_dir
            second = self.build().export_dir
        self.assertNotEqual(first, second)
        self.assertEqual(second.name, "project_context_20260101_000000_2")

    def test_flat_output_overwrites_like_v3(self):
        self.settings.timestamped_export_folder = False
        first = self.build()
        second = self.build()
        self.assertEqual(first.export_dir, self.exports())
        self.assertTrue(second.context_path.is_file())
        self.assert_no_staging()

    def test_custom_output_folder_leaves_out_only_what_the_tool_wrote(self):
        # The output folder used to be skipped whole, so project files kept in it were silently missing and the
        # completeness check still said PASS. Only this tool's exports, flat outputs, and staging are left out now.
        self.settings.output_dir_name = "docs"
        (self.project / "docs").mkdir()
        (self.project / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
        self.build()
        self.settings.timestamped_export_folder = False
        self.build()
        self.settings.timestamped_export_folder = True
        result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual([r["relative_path"] for r in manifest["included_files"]], [os.path.join("docs", "guide.md"), "sample.py"])
        skipped = {r["relative_path"]: r["reason"] for r in manifest["skipped_files"] if r["relative_path"].startswith("docs")}
        self.assertTrue(skipped and set(skipped.values()) <= {"export_output_directory", "internal_tool_file"}, skipped)
        self.assertTrue(any(name.startswith(os.path.join("docs", "project_context_")) for name in skipped), skipped)
        self.assertIn(os.path.join("docs", "PROJECT_CONTEXT.md"), skipped, "a flat export in the folder is left out too")
        tree = result.context_path.read_text(encoding="utf-8").split("## Folder Tree")[1].split("\n## ")[0]
        self.assertIn("guide.md", tree)
        self.assertNotIn("project_context_", tree)
        self.assertNotIn("PROJECT_MANIFEST", tree)

    def test_output_folder_must_stay_inside_project(self):
        for name in ("../outside", str(self.base / "absolute"), "C:\\outside", "a/../../b", "."):
            self.settings.output_dir_name = name
            with self.assertRaises(ValueError, msg=name):
                self.build()

    def test_excluded_directory_is_pruned_to_one_record(self):
        modules = self.project / "Node_Modules"
        modules.mkdir()
        for index in range(5):
            (modules / f"m{index}.js").write_text("x", encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        reasons = [r["reason"] for r in manifest["skipped_files"]]
        self.assertEqual(reasons.count("excluded_directory:Node_Modules"), 1)

    def test_symlinks_are_skipped(self):
        try:
            (self.project / "link.py").symlink_to(self.project / "sample.py")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertIn("symlink_not_followed", [r["reason"] for r in manifest["skipped_files"]])
        self.assertEqual(manifest["summary"]["included_count"], 1)

    def test_internal_files_are_skipped(self):
        (self.project / ".pch-custom_profiles.json.abc.tmp").write_text("{}", encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertIn("internal_tool_file", [r["reason"] for r in manifest["skipped_files"]])

    def test_compound_extension_still_matches(self):
        (self.project / "config.env.example").write_text("MODE=local\n", encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertIn("config.env.example", [r["relative_path"] for r in manifest["included_files"]])

    def test_embedded_fences_do_not_break_markdown(self):
        (self.project / "notes.md").write_text("```python\nx = 1\n```\n", encoding="utf-8")
        text = self.build().context_path.read_text(encoding="utf-8")
        self.assertIn("````markdown\n```python", text)
        self.assertEqual(source_fence("a ``````` b"), "````````")

    def test_default_settings_use_archive_preset(self):
        result = create_context(self.project)
        self.assertEqual(json.loads(result.settings_path.read_text(encoding="utf-8"))["profile"], "archive")

    def test_settings_validation(self):
        for workers in (0, 33, True, "fast", "4", 2.0):
            self.settings.workers = workers
            with self.assertRaises(ValueError, msg=repr(workers)):
                validate_settings(self.settings)
        for workers in ("auto", 1, 32):
            self.settings.workers = workers
            self.assertEqual(validate_settings(self.settings).workers, workers)
        self.settings.workers = 4
        copy = validate_settings(self.settings)
        copy.include_extensions.add(".new")
        self.assertNotIn(".new", self.settings.include_extensions)

    def test_settings_parsing_fixes(self):
        self.assertEqual(ScanSettings.from_jsonable({"max_file_bytes": "--5"}).max_file_bytes, 350000)
        legacy = settings_for_profile("archive").to_jsonable()
        legacy.pop("workers")
        self.assertEqual(ScanSettings.from_jsonable(legacy).workers, "auto")
        self.assertEqual(ScanSettings.from_jsonable({"workers": True}).workers, "auto")
        self.assertEqual(ScanSettings.from_jsonable({"workers": [4]}).workers, "auto")
        self.assertEqual(ScanSettings.from_jsonable({"workers": " AUTO "}).workers, "auto")
        self.assertEqual(ScanSettings.from_jsonable({"workers": 4}).workers, 4)
        self.assertEqual(ScanSettings.from_jsonable({"workers": "6"}).workers, 6)

    def test_git_state_slash_branch_and_output_exclusion(self):
        git = self.project / ".git"
        (git / "refs" / "heads" / "feature").mkdir(parents=True)
        (git / "HEAD").write_text("ref: refs/heads/feature/test\n", encoding="utf-8")
        (git / "refs" / "heads" / "feature" / "test").write_text("a" * 40, encoding="utf-8")
        state = build_git_state(self.project)
        self.assertEqual(state.branch, "feature/test")
        self.settings.include_git_state = True
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["git_state"]["branch"], "feature/test")


    # --- the overview sections, the table of contents, and the header -----------------------------------

    def headings(self, text):
        return re.findall(r"^## (.+)$", text, re.M)

    def test_the_table_of_contents_matches_the_headings_of_the_file_it_is_in(self):
        (self.project / "sub").mkdir()
        (self.project / "sub" / "b.md").write_text("# b\n", encoding="utf-8")
        (self.project / "photo.png").write_bytes(b"\x89PNG")
        variants = {
            "archive": {},
            "no overview": dict(include_export_settings=False, include_type_summary=False, include_largest_files=False),
            "no listings": dict(include_folder_tree=False, include_file_index=False, include_skipped_details=False),
            "no contents": dict(include_file_contents=False),
            "git": dict(include_git_state=True),
            "no toc": dict(include_table_of_contents=False),
        }
        for name, changes in variants.items():
            with self.subTest(name):
                self.settings = settings_for_profile("archive")
                for field, value in changes.items():
                    setattr(self.settings, field, value)
                result = self.build()
                text = result.context_path.read_text(encoding="utf-8")
                manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
                found = self.headings(text)
                expected = manifest["sections"]
                if self.settings.include_table_of_contents:
                    self.assertEqual(found, ["Table of Contents"] + expected)
                    block = text.split("## Table of Contents")[1].split("\n## ")[0]
                    links = re.findall(r"^- \[(.+?)\]\(#(.+?)\)", block, re.M)
                    self.assertEqual(links, [(title, heading_anchor(title)) for title in expected])
                else:
                    self.assertEqual(found, expected)
                    self.assertNotIn("Table of Contents", text)

    def test_the_standard_profile_shows_only_the_type_summary_of_the_new_sections(self):
        self.settings = settings_for_profile("standard")
        result = self.build()
        text = result.context_path.read_text(encoding="utf-8")
        found = self.headings(text)
        self.assertIn("File Type Summary", found)
        for absent in ("Table of Contents", "Export Settings", "Largest Files"):
            self.assertNotIn(absent, found)
        self.assertEqual(found, json.loads(result.manifest_path.read_text(encoding="utf-8"))["sections"])

    def test_anchors_follow_the_markdown_renderers_rules(self):
        self.assertEqual(
            [heading_anchor(t) for t in ("Export Summary", "Source Completeness Check", "File Type Summary", "Included File Contents")],
            ["export-summary", "source-completeness-check", "file-type-summary", "included-file-contents"])
        self.assertEqual(heading_anchor("Skipped File Details"), "skipped-file-details")

    def test_the_header_is_a_bullet_list_not_one_run_on_paragraph(self):
        text = self.build().context_path.read_text(encoding="utf-8")
        head = text.split("## ")[0]
        self.assertIn("\n- Created: `", head)
        self.assertIn("\n- Affiliation: **Brisart Research Archive**\n", head)
        self.assertIn("\n- Root: `", head)
        for plain in ("\nAuthor:", "\nAffiliation:", "\nRoot:", "\nProfile:", "\nCreated:"):
            self.assertNotIn(plain, head, "consecutive plain lines run together into one paragraph")

    def test_file_type_summary_adds_up_and_is_ordered_by_size(self):
        (self.project / "big.md").write_text("x" * 900 + "\n", encoding="utf-8")
        (self.project / "mid.json").write_text('{"k": 1}\n' * 40, encoding="utf-8")
        (self.project / "second.py").write_text("y = 2\n" * 5, encoding="utf-8")
        result = self.build()
        text = result.context_path.read_text(encoding="utf-8")
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        block = text.split("## File Type Summary")[1].split("\n## ")[0]
        rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in block.splitlines() if line.startswith("| `") or line.startswith("| **")]
        self.assertEqual(rows[0][0], "`.md`", "the biggest type is first")
        total = rows[-1]
        self.assertEqual(total[0], "**Total**")
        self.assertEqual(int(total[1]), len(manifest["included_files"]))
        self.assertEqual(int(total[2]), manifest["summary"]["included_bytes"])
        self.assertEqual(int(total[3]), sum(r["line_count"] for r in manifest["included_files"]))
        self.assertEqual(total[-1], "100.0%")
        by_type = {}
        for record in manifest["included_files"]:
            by_type.setdefault(record["extension"], [0, 0])
            by_type[record["extension"]][0] += 1
            by_type[record["extension"]][1] += record["size_bytes"]
        for row in rows[:-1]:
            files, size = by_type[row[0].strip("`")]
            self.assertEqual((int(row[1]), int(row[2])), (files, size))
        sizes = [int(row[2]) for row in rows[:-1]]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertIn("Share of bytes", block)

    def test_file_type_summary_omits_lines_when_line_counts_are_off_and_the_archive_note_only_when_scanning(self):
        self.settings.include_line_counts = False
        block = self.build().context_path.read_text(encoding="utf-8").split("## File Type Summary")[1].split("\n## ")[0]
        self.assertNotIn("Lines", block)
        self.assertNotIn("Archive Contents", block, "the note about archives is only written when the scan is on")
        self.settings.scan_archives = True
        block = self.build().context_path.read_text(encoding="utf-8").split("## File Type Summary")[1].split("\n## ")[0]
        self.assertIn("listed under Archive Contents", block)

    def test_largest_files_lists_the_ten_biggest_by_size_then_path(self):
        for index in range(12):
            (self.project / f"f{index:02}.txt").write_text("z" * (100 + index) + "\n", encoding="utf-8")
        (self.project / "tie_b.txt").write_text("z" * 111 + "\n", encoding="utf-8")
        (self.project / "tie_a.txt").write_text("z" * 111 + "\n", encoding="utf-8")
        text = self.build().context_path.read_text(encoding="utf-8")
        block = text.split("## Largest Files")[1].split("\n## ")[0]
        self.assertIn("The 10 largest of the 15 included files.", block)
        names = re.findall(r"^\| \d+ \| `(.+?)` \|", block, re.M)
        self.assertEqual(len(names), 10)
        sizes = [int(n) for n in re.findall(r"^\| \d+ \| `.+?` \| (\d+) \|", block, re.M)]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertLess(names.index("tie_a.txt"), names.index("tie_b.txt"), "equal sizes are ordered by path")
        self.assertNotIn("sample.py", names, "the smallest file is not among the ten largest")

    def test_largest_files_shows_every_file_when_there_are_fewer_than_ten(self):
        block = self.build().context_path.read_text(encoding="utf-8").split("## Largest Files")[1].split("\n## ")[0]
        self.assertIn("The 1 largest of the 1 included files.", block)

    def test_no_files_means_no_empty_summary_tables(self):
        (self.project / "sample.py").unlink()
        result = self.build()
        found = self.headings(result.context_path.read_text(encoding="utf-8"))
        self.assertNotIn("File Type Summary", found)
        self.assertNotIn("Largest Files", found)
        self.assertEqual(found, ["Table of Contents"] + json.loads(result.manifest_path.read_text(encoding="utf-8"))["sections"])

    def test_the_export_settings_section_records_what_the_export_ran_with(self):
        self.settings.max_file_bytes = 123456
        self.settings.scan_archives = True
        self.settings.archive_depth = 7
        self.settings.git_state_commit_limit = 3
        text = self.build().context_path.read_text(encoding="utf-8")
        block = text.split("## Export Settings")[1].split("\n## ")[0]
        for expected in ("| Profile | `archive` |", "| Max file bytes | 123456 |", "| Scan inside archives | on (depth 7 layers) |",
                         "| Git state | off (history limit 3) |", "| File type summary | on |", "| Largest files | on |", "| CPU cores requested | `auto` |"):
            self.assertIn(expected, block)
        included = re.search(r"- Included extensions: `(.+?)`", block).group(1).split(", ")
        self.assertEqual(included, sorted(self.settings.include_extensions))
        for name in (".led", ".chain", ".code", ".history", ".bcc", ".bccdoc", ".bccv", ".bccpkg", ".args", ".exit", ".expected", ".input", ".seal", ".sha256", ".out", ".err", ".log"):
            self.assertIn(name, included, name)
        self.assertIn("- Excluded folders: `", block)

    def test_the_summary_lists_the_new_switches(self):
        text = self.build().summary_path.read_text(encoding="utf-8")
        for line in ("Table of contents: True", "Export settings: True", "File type summary: True", "Largest files: True"):
            self.assertIn(line, text)

    # --- Brisart Custom Code records ---------------------------------------------------------------------

    def test_bcc_ledger_and_record_files_are_exported_by_archive_only(self):
        files = {
            ".bcc-ledger-1.215.0/L134419290984257539-49757139.led": "1 stamp exit x HASH\n",
            ".bcc-ledger-1.215.0/L134419291987900778-98903816.led": "1 stamp folder y HASH\n",
            "records/events.chain": "chain\n", "records/000001.code": "code\n", "records/cli.bcc.history": "history\n",
            "run.log": "log line\n",
        }
        for name, text in files.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        self.assertEqual(included - {"sample.py"}, set(files))
        self.settings = settings_for_profile("standard")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        skipped = {Path(r["relative_path"]).as_posix(): r["reason"] for r in manifest["skipped_files"]}
        for name in files:
            self.assertEqual(skipped[name], "extension_not_included", name)

    def test_the_run_log_and_revision_history_folders_stay_excluded_until_the_person_removes_them(self):
        for name in (".bcc-runlog/events.chain", ".bcc-runlog/detail/000001.code", ".bcc-revisions/cli.bcc.history"):
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("record\n", encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        self.assertEqual(included, {"sample.py"})
        self.settings.exclude_dirs -= {".bcc-runlog", ".bcc-revisions"}
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {Path(r["relative_path"]).as_posix() for r in manifest["included_files"]}
        self.assertEqual(included - {"sample.py"}, {".bcc-runlog/events.chain", ".bcc-runlog/detail/000001.code", ".bcc-revisions/cli.bcc.history"})

    def test_compiled_bcc_files_stay_out_and_programs_are_archive_only(self):
        (self.project / "app.bccbin").write_bytes(b"\x00\x01compiled")
        (self.project / "seed.exe").write_bytes(SEED_EXE)
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        skipped = {r["relative_path"]: r["reason"] for r in manifest["skipped_files"]}
        self.assertEqual(skipped["app.bccbin"], "extension_not_included")
        self.assertIn("seed.exe", {r["relative_path"] for r in manifest["included_files"]})
        self.settings = settings_for_profile("standard")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertEqual({r["relative_path"]: r["reason"] for r in manifest["skipped_files"]}["seed.exe"], "extension_not_included")
        self.assertNotIn(".exe", settings_for_profile("standard").exclude_suffixes)

    def test_a_binary_file_with_a_text_extension_is_listed_not_embedded(self):
        (self.project / "data.txt").write_bytes(b"\x00\x01\x02" + bytes(range(256)) * 4)
        (self.project / "plain.txt").write_text("caf\u00e9 text\n", encoding="utf-8")
        result = self.build()
        records = {r["relative_path"]: r for r in json.loads(result.manifest_path.read_text(encoding="utf-8"))["included_files"]}
        self.assertEqual((records["data.txt"]["binary"], records["data.txt"]["line_count"]), (True, None))
        self.assertEqual((records["plain.txt"]["binary"], records["plain.txt"]["line_count"]), (False, 1))
        text = result.context_path.read_text(encoding="utf-8")
        self.assertIn("### `data.txt`\n\n_Binary file, 1027 bytes; its contents are not shown. SHA256 `", text)
        self.assertIn("```text\ncaf\u00e9 text", text)
        self.assertNotIn("\x00", text)

    # --- Git State: text from the repository cannot put anything into the export --------------------------

    def test_a_crafted_head_cannot_inject_text_into_the_context_file(self):
        git = self.project / ".git"
        git.mkdir()
        self.settings.include_git_state = True
        rejected = {
            "branch with newline": "ref: refs/heads/x**\n\n# INJECTED HEADING\n",
            "branch with spaces": "ref: refs/heads/a b",
            "branch with a backtick and star": "ref: refs/heads/a*`b",
            "detached text": "# INJECTED HEADING and `code`\nmore",
            "detached prose": "not a commit id",
        }
        for name, head in rejected.items():
            with self.subTest(name):
                (git / "HEAD").write_text(head, encoding="utf-8")
                text = self.build().context_path.read_text(encoding="utf-8")
                self.assertNotIn("INJECTED", text)
                section = text.split("## Git State")[1].split("\n## ")[0]
                self.assertIn("HEAD commit could not be determined", section)
        with self.subTest("only the first line counts"):
            (git / "HEAD").write_text("ref: refs/heads/main\n# INJECTED HEADING", encoding="utf-8")
            text = self.build().context_path.read_text(encoding="utf-8")
            self.assertNotIn("INJECTED", text)
            self.assertIn("- Branch: **main**", text)

    def test_only_the_first_line_of_head_counts_and_a_normal_branch_still_works(self):
        git = self.project / ".git"
        (git / "refs" / "heads" / "feature").mkdir(parents=True)
        (git / "HEAD").write_text("ref: refs/heads/feature/test\n# a second line is ignored\n", encoding="utf-8")
        (git / "refs" / "heads" / "feature" / "test").write_text("a" * 40, encoding="utf-8")
        state = build_git_state(self.project)
        self.assertEqual(state.branch, "feature/test")
        (git / "HEAD").write_text("a" * 40 + "\n", encoding="utf-8")
        self.assertEqual(read_head_ref(git), (None, "a" * 40))
        (git / "HEAD").write_text("ref: refs/remotes/origin/main\n", encoding="utf-8")
        self.assertEqual(read_head_ref(git), ("refs/remotes/origin/main", None))
        (git / "HEAD").write_text("", encoding="utf-8")
        self.assertEqual(read_head_ref(git), (None, None))
        (git / "HEAD").unlink()
        self.assertEqual(read_head_ref(git), (None, None))

    def test_git_warnings_and_names_are_escaped_in_the_markdown(self):
        from export.git_state import GitState
        from export.render import append_git_state_markdown
        chunks = []
        append_git_state_markdown(chunks, GitState(True, branch="a|b", head_commit="`x`\nY", warnings=("bad `tick`\n# heading",)))
        joined = "\n".join(chunks)
        self.assertNotIn("\n# heading", joined)
        self.assertIn("**a\\|b**", joined)
        self.assertNotIn("`x`\nY", joined)

    def test_identity_is_a_leaf_module(self):
        code = (
            f"import sys; sys.path.insert(0, {str(APP_ROOT)!r});"
            "import application.identity;"
            "loaded = [m for m in sys.modules if m in ('application.storage',) or m.split('.')[0] in ('export', 'gui', 'tkinter')];"
            "assert not loaded, loaded"
        )
        self.assertEqual(subprocess.run([sys.executable, "-c", code], capture_output=True).returncode, 0)

    def test_engine_does_not_load_app_state_gui_or_network(self):
        code = (
            f"import sys; sys.path.insert(0, {str(APP_ROOT)!r});"
            "import export.pipeline;"
            "loaded = [m for m in sys.modules if m == 'application.storage' or m.split('.')[0] in ('gui', 'tkinter') or m == 'urllib.request'];"
            "assert not loaded, loaded"
        )
        self.assertEqual(subprocess.run([sys.executable, "-c", code], capture_output=True).returncode, 0)


class ExportHelperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_extension_normalization_handles_whitespace_and_case(self):
        self.assertEqual(normalize_extension(' PY '), '.py')
        self.assertEqual(normalize_extension(' .JSON '), '.json')
        self.assertEqual(normalize_extension(' '), '')

    def test_redaction_removes_secret_lines_but_preserves_other_lines(self):
        path = self.root / 'settings.txt'
        path.write_text('name = sample\napi_key = private-value\nmode = local', encoding='utf-8')
        result = safe_read(path)
        self.assertNotIn('private-value', result)
        self.assertIn('[[REDACTED POSSIBLE SECRET LINE]]', result)
        self.assertIn('name = sample', result)
        self.assertIn('mode = local', result)

    def test_explicit_unredacted_read_preserves_original(self):
        path = self.root / 'settings.txt'
        value = 'token = fixture-only\n'
        path.write_text(value, encoding='utf-8')
        self.assertEqual(safe_read(path, False), value)

    def test_fast_line_count_matches_splitlines(self):
        rng = random.Random(7)
        pieces = [b"a", b"\n", b"\r", b"\r\n", b"\x0b", b"\x0c", b"\x1c", b"\x1d", b"\x1e", b"\xc2\x85",
                  b"\xe2\x80\xa8", b"\xe2\x80\xa9", b"\xc2", b"\x85", b"\xff", b"\xf0\x9f\x98\x80"]
        for _ in range(20_000):
            data = b"".join(rng.choice(pieces) for _ in range(rng.randint(0, 10)))
            self.assertEqual(count_lines(data), len(data.decode("utf-8", errors="replace").splitlines()), data)

    def test_redaction_matches_line_by_line_rule(self):
        def reference(text):
            return "\n".join("[[REDACTED POSSIBLE SECRET LINE]]" if _SECRET_PATTERN.search(line) else line for line in text.splitlines())
        samples = ["a = 1\nAPI_KEY = x\nb", "Password : y\r\nok", "password\n= split across lines", "no secrets\n",
                   "pa\u017f\u017fword = long s", "API_\u212aEY = kelvin", "caf\u00e9\ntoken= t", "",
                   '{"password": "x"}', "SECRET_KEY = 1", "'Api-Key' : z", "Authorization: Bearer q", "token_count: 5", '"pa\u017f\u017fword": 1']
        for index, text in enumerate(samples):
            path = self.root / f"s{index}.txt"
            path.write_text(text, encoding="utf-8", newline="")
            self.assertEqual(safe_read(path), reference(path.read_text(encoding="utf-8")), text)


    def test_redaction_catches_quoted_keys_and_secret_key(self):
        # Regression: only password: x and password = x matched, so the most common secret format, JSON
        # and YAML with a quoted key, and Django's SECRET_KEY, went into the context file in the clear.
        for line in ('{"password": "hunter2"}', "'api_key': 'abc'", '"access_key" : "x"', "SECRET_KEY = 'abc'",
                     'secret-key: abc', '"client_secret":"abc"', '"Authorization": "Bearer abc"', "Authorization: Bearer abc",
                     "DB_PASSWORD=abc", 'token="abc"', "PASSWD : x", '"private_key" = "-----BEGIN"'):
            with self.subTest(line):
                self.assertEqual(redact_text(line), "[[REDACTED POSSIBLE SECRET LINE]]")
                self.assertEqual(redact_text("name = ok\n" + line + "\nmode = local"), "name = ok\n[[REDACTED POSSIBLE SECRET LINE]]\nmode = local")

    def test_redaction_leaves_lines_that_only_mention_a_key_word(self):
        for line in ("token_count: 5", "password_hash = x", "tokenizer = 1", "secretary: Jo", "# the password is set elsewhere",
                     'print("enter your password")', '"passwordless": true', "authorized_keys = []"):
            with self.subTest(line):
                self.assertEqual(redact_text(line), line)

    def test_is_valid_branch_follows_gits_rules(self):
        for good in ("main", "feature/login-page", "users/name/experiment", "release/1.0", "caf\u00e9", "a.b", "x" * 255):
            self.assertTrue(is_valid_branch(good), good)
        for bad in ("", "a b", "a\nb", "a\tb", "a*b", "a?b", "a[b", "a~b", "a^b", "a:b", "a\\b", "a..b", "a@{b", "/a", "a/", "a//b",
                    "a.", ".hidden", "a/.hidden", "a.lock", "a/b.lock", "x" * 256, "a\x00b", "a\x1b[31mb"):
            self.assertFalse(is_valid_branch(bad), repr(bad))

    def test_valid_root_is_resolved(self):
        self.assertEqual(validate_root(self.root), self.root.resolve())

    def test_missing_root_is_rejected(self):
        with self.assertRaises(FileNotFoundError):
            validate_root(self.root / 'missing')

    def test_file_instead_of_root_is_rejected(self):
        path = self.root / 'file.txt'
        path.write_text('fixture', encoding='utf-8')
        with self.assertRaises(NotADirectoryError):
            validate_root(path)

    def test_cpu_core_detection_never_reports_zero(self):
        self.assertGreaterEqual(detect_cpu_cores(), 1)
        with mock.patch("export.settings.os.process_cpu_count", create=True, return_value=None):
            self.assertEqual(detect_cpu_cores(), 1)

    def test_worker_resolution(self):
        self.assertEqual(resolve_workers("auto", cores=8), 8)
        self.assertEqual(resolve_workers(3, cores=8), 3)
        self.assertEqual(resolve_workers(16, cores=4), 4)
        self.assertEqual(resolve_workers("auto", cores=64), 32)
        self.assertEqual(worker_limit(1), 1)


if __name__ == "__main__":
    unittest.main()


class ContextLimitAndExpertOutputTests(IsolatedStateMixin, unittest.TestCase):
    """v4.8.0: the character limit, the expert output switches, and the five bug fixes in the engine."""

    def setUp(self):
        self.isolate()
        self.project = self.base / "project"
        self.project.mkdir()
        rng = random.Random(11)
        for index in range(12):
            lines = [f"value_{index}_{line} = {rng.randint(0, 10 ** 9)}" for line in range(rng.randint(50, 900))]
            (self.project / f"module_{index:02d}.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (self.project / "notes.md").write_text("## A heading inside a file\n```\nfenced\n```\n" + "x" * 30_000 + "\n", encoding="utf-8")
        self.settings = settings_for_profile("archive")

    def build(self):
        with mock.patch("export.pipeline.timestamp_now", return_value="2026-12-19 12:00:00 -0500"):
            return create_context(self.project, self.settings)

    def test_parts_hold_at_most_the_limit_and_join_into_the_unlimited_file(self):
        whole = self.build().context_path.read_text(encoding="utf-8")
        self.settings.max_context_chars = 20_000
        result = self.build()
        self.assertGreater(len(result.context_paths), 5)
        self.assertEqual([path.name for path in result.context_paths],
                         ["PROJECT_CONTEXT.md"] + [f"PROJECT_CONTEXT_{n}.md" for n in range(2, len(result.context_paths) + 1)])
        texts = []
        for path in result.context_paths:
            with open(path, encoding="utf-8", newline="") as handle:
                texts.append(handle.read())
        weight = len(os.linesep)
        for text in texts:
            self.assertTrue(text, "no part is empty")
            self.assertLessEqual(len(text.replace("\r\n", "\n")) + (weight - 1) * text.count("\n"), 20_000)
        def without_limit_lines(text):
            # The two exports differ only in the lines that state the limit.
            return "\n".join(line for line in text.replace("\r\n", "\n").split("\n") if "Max characters per context file" not in line)
        self.assertEqual(without_limit_lines("".join(texts)), without_limit_lines(whole), "joined in order, the parts are the whole file")
        starts = [text.split("\n", 1)[0] for text in texts[1:]]
        self.assertGreaterEqual(sum(line.startswith(("## ", "### `")) for line in starts), len(starts) // 2,
                                "most parts start at a section or an embedded file")
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual([item["name"] for item in manifest["context_files"]], [path.name for path in result.context_paths])
        summary = result.summary_path.read_text(encoding="utf-8")
        self.assertIn("Character limit: 20000", summary)
        self.assertIn(f"{result.context_paths[-1].name}: ", summary)
        with zipfile.ZipFile(result.snapshot_path) as archive:
            self.assertTrue({path.name for path in result.context_paths} <= set(archive.namelist()))

    def test_no_limit_changes_nothing_and_a_file_longer_than_the_limit_is_continued(self):
        result = self.build()
        self.assertEqual(result.context_paths, (result.context_path,))
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertNotIn("context_files", manifest, "without a limit the manifest is as before")
        self.assertNotIn("Context Files", result.summary_path.read_text(encoding="utf-8"))
        (self.project / "one_line.txt").write_text("y" * 45_000, encoding="utf-8")
        self.settings.max_context_chars = 10_000
        result = self.build()
        joined = "".join(path.read_text(encoding="utf-8") for path in result.context_paths)
        self.assertIn("y" * 45_000, joined, "a line longer than a part is cut, not dropped")

    def test_flat_output_removes_parts_left_by_a_longer_export(self):
        self.settings.timestamped_export_folder = False
        self.settings.max_context_chars = 10_000
        first = self.build()
        self.assertGreater(len(first.context_paths), 3)
        self.settings.max_context_chars = 0
        second = self.build()
        left = sorted(p.name for p in second.export_dir.iterdir() if p.name.startswith("PROJECT_CONTEXT") and p.suffix == ".md")
        self.assertEqual(left, ["PROJECT_CONTEXT.md"])

    def test_the_limit_is_validated(self):
        for bad in (1, 9_999, -5, True, "20000"):
            self.settings.max_context_chars = bad
            with self.assertRaises(ValueError, msg=bad):
                validate_settings(self.settings)
        for good in (0, 10_000, 10 ** 9):
            self.settings.max_context_chars = good
            self.assertEqual(validate_settings(self.settings).max_context_chars, good)
        self.assertEqual(ScanSettings.from_jsonable({"max_context_chars": "25000"}).max_context_chars, 25_000)
        self.assertEqual(ScanSettings.from_jsonable({}).max_context_chars, 0, "settings saved earlier have no limit")

    def test_expert_switches_remove_their_section_or_file(self):
        (self.project / "big.py").write_text("z\n" * 3_000_000, encoding="utf-8")
        self.settings.require_complete_source = False
        self.settings.skipped_details_limit = 0
        baseline = self.build()
        text = baseline.context_path.read_text(encoding="utf-8")
        for heading in ("## Export Summary", "## Source Completeness Check", "## Skip Reason Summary"):
            self.assertIn(heading, text)
        self.assertIn("additional skipped files are listed in PROJECT_MANIFEST.json", text)
        self.assertNotIn("| File | Reason | Bytes |\n|---|---|---:|\n\n", text, "a limit of 0 writes no empty table")
        for field in ("include_export_summary", "include_completeness_check", "include_skip_summary", "write_manifest", "write_summary_file"):
            setattr(self.settings, field, False)
        result = self.build()
        text = result.context_path.read_text(encoding="utf-8")
        for heading in ("## Export Summary", "## Source Completeness Check", "## Skip Reason Summary"):
            self.assertNotIn(heading, text)
        self.assertIn("are not listed, because PROJECT_MANIFEST.json was turned off", text)
        front = text.split("## Included File Contents")[0] + "## Included File Contents"
        headings = [line[3:] for line in front.splitlines() if line.startswith("## ") and line[3:] != "Table of Contents"]
        toc = re.findall(r"^- \[([^\]]+)\]", text.split("## Table of Contents")[1].split("\n## ")[0], re.M)
        self.assertEqual(headings, toc, "the table of contents follows the switches")
        self.assertIsNone(result.manifest_path)
        self.assertIsNone(result.summary_path)
        self.assertEqual(sorted(p.name for p in result.export_dir.iterdir()),
                         ["PROJECT_CONTEXT.md", "PROJECT_CONTEXT_SETTINGS.json", "PROJECT_SNAPSHOT.zip"])
        with zipfile.ZipFile(result.snapshot_path) as archive:
            self.assertNotIn("PROJECT_MANIFEST.json", archive.namelist())

    def test_completeness_still_stops_the_export_when_its_section_is_off(self):
        self.settings.include_completeness_check = False
        self.settings.max_file_bytes = 100
        with self.assertRaises(ValueError):
            self.build()

    # --- bug fixes ---------------------------------------------------------------------------

    def test_a_folder_named_like_an_excluded_file_or_suffix_is_still_exported(self):
        for folder in ("cache.db", "assets.zip", ".env"):
            (self.project / folder).mkdir()
            (self.project / folder / "inside.py").write_text("v = 1\n", encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        included = {r["relative_path"] for r in manifest["included_files"]}
        for folder in ("cache.db", "assets.zip", ".env"):
            self.assertIn(os.path.join(folder, "inside.py"), included, folder)
        (self.project / "real.db").write_text("x", encoding="utf-8")
        manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
        self.assertIn({"relative_path": "real.db", "reason": "excluded_suffix:.db", "size_bytes": 1}, manifest["skipped_files"])

    def test_folders_deeper_than_the_recursion_limit_export(self):
        depth = sys.getrecursionlimit() + 100
        made = []
        deepest = self.project
        def remove():
            for folder in reversed(made):
                for child in folder.iterdir():
                    if child.is_file():
                        child.unlink()
                folder.rmdir()
        self.addCleanup(remove)
        try:
            for _ in range(depth):
                deepest = deepest / "d"
                os.mkdir(deepest)
                made.append(deepest)
            (deepest / "leaf.py").write_text("leaf = 1\n", encoding="utf-8")
        except OSError:
            self.skipTest("this file system cannot hold folders this deep")
        result = self.build()
        manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
        self.assertIn(os.path.join(*(["d"] * depth), "leaf.py"), {r["relative_path"] for r in manifest["included_files"]})
        self.assertIn("leaf.py", result.context_path.read_text(encoding="utf-8").split("## Folder Tree")[1].split("\n## ")[0])

    def test_a_name_with_backticks_cannot_close_the_folder_tree(self):
        (self.project / "odd ```name.py").write_text("q = 1\n", encoding="utf-8")
        text = self.build().context_path.read_text(encoding="utf-8")
        block = text.split("## Folder Tree\n\n")[1]
        fence = block.split("text\n", 1)[0]
        self.assertGreaterEqual(len(fence), 4)
        self.assertIn("\n" + fence + "\n", block, "the tree closes with its own longer fence")
        self.assertIn("## File Index", text)

    # --- security --------------------------------------------------------------------------

    def test_the_folder_tree_does_not_follow_a_link_out_of_the_project(self):
        outside = self.base / "outside"
        (outside / "private").mkdir(parents=True)
        (outside / "private" / "salary-list.xlsx").write_text("x", encoding="utf-8")
        try:
            os.symlink(outside, self.project / "linked", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are not available")
        tree = self.build().context_path.read_text(encoding="utf-8").split("## Folder Tree")[1].split("\n## ")[0]
        self.assertIn("linked/ (symlink, not followed)", tree)
        self.assertNotIn("salary-list", tree)

    def test_control_and_bidirectional_characters_in_names_are_shown_escaped(self):
        name = "invoice\u202excod.py"
        try:
            (self.project / name).write_text("r = 1\n", encoding="utf-8")
            (self.project / "bell\x07.py").write_text("b = 1\n", encoding="utf-8")
        except OSError:
            self.skipTest("this file system refuses these names")
        text = self.build().context_path.read_text(encoding="utf-8")
        self.assertNotIn("\u202e", text)
        self.assertNotIn("\x07", text)
        self.assertIn("invoice\\u202excod.py", text)
        self.assertIn("bell\\u0007.py", text)

    def test_the_project_root_cannot_break_its_code_span(self):
        odd = self.base / "odd`root"
        odd.mkdir()
        (odd / "a.py").write_text("a = 1\n", encoding="utf-8")
        with mock.patch("export.pipeline.timestamp_now", return_value="t"):
            result = create_context(odd, self.settings)
        root_line = [line for line in result.context_path.read_text(encoding="utf-8").splitlines() if line.startswith("- Root:")][0]
        self.assertEqual(root_line.count("`"), 2, root_line)

    def test_credential_files_are_excluded_by_default(self):
        for name in ("credentials.json", "client_secret.json", "secrets.yml", "service-account.json"):
            (self.project / name).write_text('{"type": "service_account"}\n', encoding="utf-8")
        for profile in ("archive", "standard"):
            self.settings = settings_for_profile(profile)
            manifest = json.loads(self.build().manifest_path.read_text(encoding="utf-8"))
            included = {r["relative_path"] for r in manifest["included_files"]}
            self.assertFalse(included & {"credentials.json", "client_secret.json", "secrets.yml", "service-account.json"}, profile)
        self.assertTrue({".ppk", ".jks", ".keystore", ".kdbx", ".p8"} <= settings_for_profile("standard").exclude_suffixes)

    def test_a_file_swapped_for_a_link_after_discovery_is_not_read(self):
        from export import scan
        candidates, _ = scan.discover_candidates(self.project, self.settings)
        meta = [m for m in candidates if m.relative_path == "module_00.py"][0]
        target = self.base / "secret.txt"
        target.write_bytes(b"s" * meta.size_bytes)  # the same size, so only the identity check can tell
        meta.path.unlink()
        try:
            os.symlink(target, meta.path)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are not available")
        with mock.patch.object(scan, "_NOFOLLOW", 0):
            self.assertEqual(scan.capture_file(meta, self.settings), (None, "source_changed"),
                             "without O_NOFOLLOW (Windows) the identity check still refuses the link")


class RedactionV480Tests(unittest.TestCase):
    def test_private_key_blocks_are_redacted_whole(self):
        text = "before\n-----BEGIN OPENSSH PRIVATE KEY-----\nb3BlbnNzaA\nAAAA\n-----END OPENSSH PRIVATE KEY-----\nafter"
        self.assertEqual(redact_text(text), "before\n[[REDACTED PRIVATE KEY BLOCK]]\nafter")
        self.assertEqual(redact_text("-----BEGIN PRIVATE KEY-----\nMIIE\nno end"), "[[REDACTED PRIVATE KEY BLOCK]]",
                         "a block without an END line is redacted to the end")
        self.assertEqual(redact_text("-----BEGIN PUBLIC KEY-----\nMIIB"), "-----BEGIN PUBLIC KEY-----\nMIIB", "public keys stay")

    def test_tokens_and_url_passwords_are_redacted_by_their_value(self):
        for line in ("aws = AKIAIOSFODNN7EXAMPLE", "GH=ghp_" + "a1" * 18, "x github_pat_" + "B" * 30,
                     "slack: xoxb-1234567890-abcdef", "key AIza" + "c" * 35, "stripe sk_live_" + "d" * 24,
                     "openai sk-" + "e" * 40, "jwt eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U",
                     "DATABASE_URL=postgres://admin:hunter2@db.internal/app", "git clone https://bob:pa55@git.example.com/r.git"):
            with self.subTest(line):
                self.assertEqual(redact_text("ok\n" + line), "ok\n[[REDACTED POSSIBLE SECRET LINE]]")

    def test_placeholders_and_ordinary_urls_stay(self):
        for line in ('url = f"postgres://{user}:{password}@{host}/db"', "uri = postgres://$USER:$PASS@db/x",
                     "see https://example.com/a:b@c", "mailto:someone@example.com", "http://localhost:8080/path",
                     "sk-short", "AKIA_not_a_key", "task-list: done"):
            with self.subTest(line):
                self.assertEqual(redact_text(line), line)


class GitHardeningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name) / "project"
        self.git = self.project / ".git"
        (self.git / "refs" / "heads").mkdir(parents=True)

    def store(self, kind, body):
        raw = f"{kind} {len(body)}\0".encode() + body
        sha = hashlib.sha1(raw).hexdigest()
        target = self.git / "objects" / sha[:2] / sha[2:]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(zlib.compress(raw))
        return sha

    def commit(self, tree):
        commit = self.store("commit", f"tree {tree}\nauthor a <a> 0 +0000\ncommitter a <a> 0 +0000\n\ninitial\n".encode())
        (self.git / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
        (self.git / "refs" / "heads" / "main").write_text(commit, encoding="utf-8")
        return commit

    def test_a_link_out_of_the_project_is_compared_as_a_link_and_never_read(self):
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("secret\n", encoding="utf-8")
        try:
            os.symlink(outside, self.project / "link.txt")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are not available")
        blob = self.store("blob", os.fsencode(str(outside)))
        self.commit(self.store("tree", b"120000 link.txt\0" + bytes.fromhex(blob)))
        state = build_git_state(self.project)
        self.assertEqual((state.is_dirty, state.modified_files), (False, ()),
                         "Git stores a link as its target path; reading the target would have hashed 'secret' instead")
        self.assertFalse([w for w in state.warnings if "could not read" in w], state.warnings)
        if hasattr(os, "mkfifo"):
            pipe = Path(self.tmp.name) / "pipe"
            os.mkfifo(pipe)
            (self.project / "link.txt").unlink()
            os.symlink(pipe, self.project / "link.txt")
            blob = self.store("blob", os.fsencode(str(pipe)))
            self.commit(self.store("tree", b"120000 link.txt\0" + bytes.fromhex(blob)))
            started = time.monotonic()
            self.assertFalse(build_git_state(self.project).is_dirty, "a link to a pipe is not opened (it would block)")
            self.assertLess(time.monotonic() - started, 5)

    def test_tracked_files_are_hashed_in_chunks(self):
        from export import git_state
        data = os.urandom(3 * git_state.HASH_CHUNK + 7)
        (self.project / "big.bin").write_bytes(data)
        self.assertEqual(git_state.hash_working_file(str(self.project / "big.bin")), git_state.git_blob_sha1(data))

    def test_an_object_that_inflates_past_the_cap_is_not_read(self):
        from export import git_state
        raw = b"blob " + str(git_state.MAX_OBJECT_BYTES + 10).encode() + b"\0" + b"\0" * (git_state.MAX_OBJECT_BYTES + 10)
        sha = "ab" * 20
        target = self.git / "objects" / sha[:2] / sha[2:]
        target.parent.mkdir(parents=True)
        target.write_bytes(zlib.compress(raw, 9))
        self.assertLess(target.stat().st_size, 1_000_000)
        self.assertIsNone(git_state.read_loose_object(self.git, sha))

    def test_head_that_is_not_a_regular_file_is_not_read(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("named pipes are not available")
        os.mkfifo(self.git / "HEAD")
        import threading
        answer = []
        reader = threading.Thread(target=lambda: answer.append(read_head_ref(self.git)), daemon=True)
        reader.start()
        reader.join(5)
        if reader.is_alive():
            with open(self.git / "HEAD", "w") as unblock:  # let the stuck reader finish
                unblock.write("x")
            self.fail("reading a HEAD that is a named pipe blocked")
        self.assertEqual(answer, [(None, None)])
        (self.git / "HEAD").unlink()
        (self.git / "HEAD").write_text("ref: refs/heads/main\n" + "#" * 70_000, encoding="utf-8")
        self.assertEqual(read_head_ref(self.git), (None, None), "an oversized HEAD is refused")

    def test_a_tree_that_contains_itself_is_walked_once_with_a_warning(self):
        from export import git_state
        blob = self.store("blob", b"x\n")
        # A tree cannot name its own hash, so plant one under a chosen name that points at itself.
        sha = "cd" * 20
        body = b"100644 a.txt\0" + bytes.fromhex(blob) + b"40000 loop\0" + bytes.fromhex(sha)
        raw = f"tree {len(body)}\0".encode() + body
        target = self.git / "objects" / sha[:2] / sha[2:]
        target.parent.mkdir(parents=True)
        target.write_bytes(zlib.compress(raw))
        with mock.patch.object(git_state, "MAX_TREE_ENTRIES", 10_000):
            paths, warnings = git_state.walk_tree(self.git, sha)
        self.assertEqual(paths, {"a.txt": blob})
        self.assertTrue(any("contains itself" in w for w in warnings), warnings)

    def test_a_wide_tree_stops_at_the_entry_limit(self):
        from export import git_state
        blob = self.store("blob", b"x\n")
        level = self.store("tree", b"100644 f\0" + bytes.fromhex(blob))
        for _ in range(16):  # 2**16 paths from 17 objects
            level = self.store("tree", b"40000 a\0" + bytes.fromhex(level) + b"40000 b\0" + bytes.fromhex(level))
        with mock.patch.object(git_state, "MAX_TREE_ENTRIES", 5000):
            paths, warnings = git_state.walk_tree(self.git, level)
        self.assertLessEqual(len(paths), 5000)
        self.assertTrue(any("more than 5000 entries" in w for w in warnings), warnings[-1:])
