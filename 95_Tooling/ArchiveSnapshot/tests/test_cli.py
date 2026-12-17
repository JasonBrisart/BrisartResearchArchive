"""
File: tests/test_cli.py

Purpose
-------
Verify the command line through real run.py processes: each command prints what it should, exit
  statuses let a script tell success from failure, bad arguments and missing folders produce one-line
  errors instead of tracebacks, and importing run.py or cli.py loads neither tkinter nor the window.

Communication / relationships
-----------------------------
Starts run.py with the current Python through tests/support.py (run_cli), which points the per-user
  state folder at a temporary folder. Run by unittest discovery and by pytest in
  .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Each test builds its own project folder. Snapshot names are taken from `list --json`, so no test
  depends on the clock.

Edge cases
----------
verify exit status with changes, with only added files, and with --strict; check on a damaged
  snapshot, with --all, and with a wrong or right --expect-manifest-sha256; prune dry run, apply, and
  negative counts; compare with one snapshot; list with a damaged snapshot; main.py must not exist;
  a size limit of zero or text.

Known limitations
-----------------
The window (run.py with no command) and daily --watch are not started here.

Examples
--------
    python -m unittest tests.test_cli
"""

import json
import subprocess
import sys
import time
import unittest

from support import APP_ROOT, TempDirTestCase, make_project, run_cli


class CliTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.state = self.base / "state"
        self.project = make_project(self.base)

    def cli(self, *args):
        return run_cli(*args, state_dir=self.state)

    def snapshot(self, *extra):
        result = self.cli("snapshot", str(self.project), "--no-zip", *extra)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def names(self):
        listing = json.loads(self.cli("list", str(self.project), "--json").stdout)
        return [s["name"] for s in listing["snapshots"]]

    def test_version_and_help(self):
        self.assertEqual(self.cli("--version").stdout.strip(), f"ArchiveSnapshot {__import__('version').__version__}")
        help_text = self.cli("--help").stdout
        for command in ("snapshot", "list", "compare", "verify", "check", "prune", "daily"):
            self.assertIn(command, help_text)

    def test_the_old_entry_point_is_gone(self):
        self.assertFalse((APP_ROOT / "main.py").exists())

    def test_snapshot_prints_the_outputs_and_the_manifest_digest(self):
        result = self.cli("snapshot", str(self.project), "--name", "Demo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Part of BrisartResearchArchive", result.stdout)
        for text in ("Archive snapshot complete.", "Included files : 2", "Manifest SHA256:", "ZIP snapshot", "--expect-manifest-sha256"):
            self.assertIn(text, result.stdout)

    def test_bad_limits_and_missing_folders_are_one_line_errors(self):
        for args, message in (
            (["snapshot", str(self.project), "--max-file-mb", "0"], "greater than zero"),
            (["snapshot", str(self.project), "--max-total-mb", "-5"], "greater than zero"),
            (["snapshot", str(self.project), "--max-file-mb", "lots"], "must be a number"),
            (["snapshot", str(self.project), "--max-file-mb", "nan"], "finite"),
            (["prune", str(self.project), "--keep-last", "-1"], "cannot be negative"),
        ):
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        missing = self.cli("snapshot", str(self.base / "nope"))
        self.assertEqual(missing.returncode, 1)
        self.assertTrue(missing.stderr.startswith("Error:"))
        self.assertNotIn("Traceback", missing.stderr)

    def test_list_table_and_json(self):
        self.snapshot()
        table = self.cli("list", str(self.project))
        self.assertIn("1 snapshot(s)", table.stdout)
        self.assertIn("2 files", table.stdout)
        data = json.loads(self.cli("list", str(self.project), "--json").stdout)
        self.assertEqual(data["snapshots"][0]["included_count"], 2)
        self.assertEqual(data["unreadable"], [])

    def test_list_reports_a_snapshot_it_cannot_read(self):
        self.snapshot()
        broken = self.project / "ARCHIVE_SNAPSHOT" / "2026" / "01" / "2026-01-09_000000"
        broken.mkdir(parents=True)
        (broken / "ARCHIVE_MANIFEST.json").write_text("{nope")
        self.assertIn("UNREADABLE", self.cli("list", str(self.project)).stdout)

    def test_compare_prints_and_writes_the_report(self):
        self.snapshot()
        time.sleep(1.1)
        (self.project / "new.txt").write_text("n")
        self.snapshot()
        out = self.base / "report.md"
        result = self.cli("compare", str(self.project), "--output", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("`new.txt`", result.stdout)
        self.assertIn("`new.txt`", out.read_text(encoding="utf-8"))
        same = self.cli("compare", str(self.project), "--old", "latest", "--new", "latest")
        self.assertEqual(same.returncode, 1)
        self.assertIn("two different snapshots", same.stderr)

    def test_compare_needs_two_snapshots(self):
        self.snapshot()
        result = self.cli("compare", str(self.project))
        self.assertEqual(result.returncode, 1)
        self.assertIn("only one exists", result.stderr)

    def test_verify_exit_statuses(self):
        self.snapshot()
        self.assertEqual(self.cli("verify", str(self.project)).returncode, 0)
        (self.project / "added.txt").write_text("x")
        relaxed = self.cli("verify", str(self.project))
        self.assertEqual(relaxed.returncode, 0)
        self.assertIn("added.txt", relaxed.stdout)
        strict = self.cli("verify", str(self.project), "--strict")
        self.assertEqual(strict.returncode, 1)
        self.assertIn("RESULT: DIFFERENCES FOUND", strict.stdout)
        (self.project / "a.txt").write_text("changed")
        out = self.base / "verify.md"
        changed = self.cli("verify", str(self.project), "--output", str(out))
        self.assertEqual(changed.returncode, 1)
        self.assertIn("`a.txt`", out.read_text(encoding="utf-8"))

    def test_verify_with_no_snapshots_is_an_error(self):
        result = self.cli("verify", str(self.project))
        self.assertEqual(result.returncode, 1)
        self.assertIn("No snapshots found", result.stderr)

    def test_check_exit_statuses_and_the_outside_digest(self):
        made = self.cli("snapshot", str(self.project))
        digest = [line.split(":")[1].strip() for line in made.stdout.splitlines() if line.startswith("Manifest SHA256")][0]
        self.assertEqual(self.cli("check", str(self.project)).returncode, 0)
        self.assertEqual(self.cli("check", str(self.project), "--expect-manifest-sha256", digest).returncode, 0)
        wrong = self.cli("check", str(self.project), "--expect-manifest-sha256", "0" * 64)
        self.assertEqual(wrong.returncode, 1)
        self.assertIn("manifest_digest_mismatch", wrong.stdout)
        both = self.cli("check", str(self.project), "--all", "--expect-manifest-sha256", digest)
        self.assertEqual(both.returncode, 1)
        self.assertIn("belongs to one snapshot", both.stderr)

    def test_check_finds_damage_and_all_checks_every_snapshot(self):
        self.cli("snapshot", str(self.project))
        time.sleep(1.1)
        self.cli("snapshot", str(self.project))
        folders = sorted((self.project / "ARCHIVE_SNAPSHOT").rglob("HASHES.sha256"))
        folders[0].unlink()
        everything = self.cli("check", str(self.project), "--all")
        self.assertEqual(everything.returncode, 1)
        self.assertIn("RESULT: 1 of 2 snapshot(s) OK, 1 with problems", everything.stdout)
        latest = self.cli("check", str(self.project))
        self.assertEqual(latest.returncode, 0)
        out = self.base / "check.md"
        self.cli("check", str(self.project), "--all", "--no-zip", "--output", str(out))
        self.assertIn("hashes_file_missing", out.read_text(encoding="utf-8"))

    def test_prune_is_a_dry_run_unless_applied(self):
        for _ in range(3):
            self.snapshot()
            time.sleep(1.1)
        dry = self.cli("prune", str(self.project), "--keep-last", "1")
        self.assertEqual(dry.returncode, 0)
        self.assertIn("Dry run only", dry.stdout)
        self.assertEqual(len(self.names()), 3)
        applied = self.cli("prune", str(self.project), "--keep-last", "1", "--apply")
        self.assertEqual(applied.returncode, 0)
        self.assertIn("Applied Prune", applied.stdout)
        self.assertEqual(len(self.names()), 1)

    def test_prune_of_a_folder_without_snapshots_removes_nothing(self):
        result = self.cli("prune", str(self.project), "--apply")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Total snapshots: `0`", result.stdout)

    def test_daily_through_the_command_line(self):
        config = self.base / "daily.json"
        self.assertEqual(self.cli("daily", "--init-config", "--config", str(config)).returncode, 0)
        data = json.loads(config.read_text(encoding="utf-8"))
        data["jobs"][0].update({"enabled": True, "source_folder": str(self.project), "include_zip_snapshot": False})
        config.write_text(json.dumps(data), encoding="utf-8")
        once = self.cli("daily", "--once", "--config", str(config))
        self.assertEqual(once.returncode, 0, once.stderr)
        self.assertIn("Jobs processed: 1", once.stdout)
        data["jobs"][0]["source_folder"] = str(self.base / "gone")
        config.write_text(json.dumps(data), encoding="utf-8")
        failed = self.cli("daily", "--once", "--force", "--config", str(config))
        self.assertEqual(failed.returncode, 1)
        self.assertIn("FAILED", failed.stdout)
        config.write_text("{nope", encoding="utf-8")
        self.assertEqual(self.cli("daily", "--once", "--config", str(config)).returncode, 1)

    def test_run_from_another_working_folder(self):
        result = run_cli("--version", cwd=self.base, state_dir=self.state)
        self.assertEqual(result.returncode, 0)


class ImportTests(unittest.TestCase):
    def test_importing_run_and_cli_loads_no_tkinter_and_starts_nothing(self):
        code = (
            "import sys; sys.path.insert(0, %r); import run, cli, engine.snapshot_builder, "
            "automation.daily_snapshot_runner; "
            "bad = [m for m in sys.modules if m.split('.')[0] in ('tkinter', '_tkinter') or m == 'ui' or m.startswith('ui.')]; "
            "print('LOADED', bad)" % str(APP_ROOT)
        )
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "LOADED []")


if __name__ == "__main__":
    unittest.main()
