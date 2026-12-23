"""
File: tests/test_cli.py

Purpose
-------
Verify the command line end to end by running run.py as a separate process: it writes the three
  files and prints their paths, --output-dir works, --folders writes a draft in every folder,
  several folders write one collection with --title, --standard prints the Brisart README
  Standard, a missing project or output folder prints "Error: ..." and exits 1 without a
  traceback, --version prints the version, an unknown option exits 2, no folder on a Python
  without tkinter explains itself instead of crashing, and a command-line run never loads tkinter
  or a network module. Also --check with --json and --discover across a monorepo, with the
  projects found listed on stderr, --nested refused without --discover, the same draft from one
  thread and sixteen (--workers), a --workers count of 0 refused, the warning before a run would
  drop kept text and its absence when nothing is lost, the closing summary with reused files and
  --no-cache, no progress line when stderr is not a terminal, --check reporting a project that
  cannot be read while checking the rest, Ctrl+C stopping with exit 130 and nothing written,
  --diff exit
  statuses and writing nothing, saved settings applying until a flag or --no-settings overrides
  them and a broken settings file reported, the option combinations refused with exit 2, and
  AUDIENCE_HELP naming every audience.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT, ProjectCase), version.py (APP_VERSION), and, for the
  help-text test, cli.py (AUDIENCE_HELP) and documents/preferences.py (AUDIENCES). Starts run.py
  with the same Python, so it exercises run.py, cli.py, and everything they call; the failure and
  Ctrl+C tests call cli.main in this process with scan_project or plan_drafts replaced.

Settings / parameters
---------------------
run_tool(*args) starts run.py with the given arguments and returns the finished process; each
  run has a 60-second timeout. Every test works in its own temporary project
  (support.ProjectCase).

Edge cases
----------
The import check runs cli.main inside a fresh interpreter and inspects sys.modules afterwards.

Known limitations
-----------------
The window itself is not opened.

Examples
--------
From the folder containing run.py:

    python -m unittest discover -s tests -p test_cli.py -v
"""

from unittest import mock
import json
import subprocess
import sys
import unittest

from support import APP_ROOT, ProjectCase

from version import APP_VERSION


class CliTests(ProjectCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(APP_ROOT / "run.py"), *args], capture_output=True, text=True, timeout=60)

    def test_writes_the_files_and_reports_errors(self):
        self.write({"main.py": "if __name__ == '__main__':\n    print(1)\n"})
        done = self.run_tool(str(self.root))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines()[0], "Created:")
        self.assertTrue((self.root / "README_DRAFT.md").exists())
        out = self.base / "out"
        out.mkdir()
        self.assertEqual(self.run_tool(str(self.root), "--output-dir", str(out)).returncode, 0)
        self.assertTrue((out / "README_ANALYSIS.md").exists())
        for args in ((str(self.base / "missing"),), (str(self.root), "--output-dir", str(self.base / "nowhere"))):
            failed = self.run_tool(*args)
            self.assertEqual(failed.returncode, 1, args)
            self.assertTrue(failed.stderr.startswith("Error: "), failed.stderr)
            self.assertNotIn("Traceback", failed.stderr)

    def test_folders_option_writes_one_draft_per_folder(self):
        self.write({"run.py": "if __name__ == '__main__':\n    pass\n", "lib/a.py": "", "lib/deep/b.py": ""})
        done = self.run_tool(str(self.root), "--folders")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.root / "lib" / "README_DRAFT.md").exists())
        self.assertTrue((self.root / "lib" / "deep" / "README_DRAFT.md").exists())
        self.assertEqual(len(done.stdout.splitlines()), 6, "Created: plus three main files plus two folder drafts")

    def test_several_folders_write_one_collection(self):
        self.write({"one/run.py": "if __name__ == '__main__':\n    pass\n", "two/lib.py": ""})
        done = self.run_tool(str(self.root / "one"), str(self.root / "two"), "--title", "Lab Tools")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines()[1], str(self.root.resolve() / "README_DRAFT.md"))
        self.assertIn("# Lab Tools\n\n2 projects\n", (self.root / "README_DRAFT.md").read_text(encoding="utf-8"))

    def test_standard_prints_the_brisart_readme_standard(self):
        done = self.run_tool("--standard")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("# The Brisart README Standard\n"))
        self.assertIn("| 9 | How It Works |", done.stdout)

    def test_preview_order_and_wording_options(self):
        self.write({"run.py": "import argparse\nif __name__ == '__main__':\n    argparse.ArgumentParser().parse_args()\n"})
        done = self.run_tool(str(self.root), "--preview", "--wording", "10", "--section-order", "Usage, Overview")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("### Words used in this README", done.stdout)
        self.assertLess(done.stdout.index("## Usage"), done.stdout.index("## Overview"))
        self.assertIn("Would write (nothing was written):", done.stderr)
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        bad_order = self.run_tool(str(self.root), "--section-order", "Usage,Nonsense")
        self.assertEqual(bad_order.returncode, 1)
        self.assertIn("Error: Section order must be unique names", bad_order.stderr)
        self.assertEqual(self.run_tool(str(self.root), "--wording", "201").returncode, 2)
        self.assertEqual(self.run_tool(str(self.root), "--detail", "lots").returncode, 2)

    def test_audience_sets_both_levels_and_explicit_levels_override_it(self):
        self.write({"run.py": "if __name__ == '__main__':\n    pass\n"})
        out = self.base / "out"
        out.mkdir()
        manifest = out / "README_BUILDER_MANIFEST.json"
        for args, wanted in ((("--audience", "Maintainer"), (200, 200, "Maintainer")),
                             (("--audience", "newcomer", "--wording", "200"), (20, 200, "Custom")),
                             ((), (100, 100, "Standard"))):
            done = self.run_tool(str(self.root), "--output-dir", str(out), *args)
            self.assertEqual(done.returncode, 0, done.stderr)
            draft = json.loads(manifest.read_text(encoding="utf-8"))["readme_draft"]
            self.assertEqual((draft["detail"], draft["wording"], draft["audience"]), wanted, args)
        self.assertEqual(self.run_tool(str(self.root), "--audience", "everyone").returncode, 2)

    def test_runs_end_with_a_summary_and_the_cache_can_be_skipped(self):
        import os
        import time
        self.write({"run.py": "print(1)\n", "lib/a.py": "x = 1\n"})
        old = time.time() - 3600
        for name in ("run.py", "lib/a.py"):
            os.utime(self.root / name, (old, old))
        first = self.run_tool(str(self.root), "--preview")
        self.assertRegex(first.stderr, r"Scanned 1 project in 0:\d\d with up to \d+ threads?; 0 of 2 Python files reused")
        self.assertIn("2 of 2 Python files reused", self.run_tool(str(self.root), "--preview").stderr)
        self.assertIn("0 of 2 Python files reused", self.run_tool(str(self.root), "--preview", "--no-cache").stderr)
        self.assertNotIn("\r", first.stderr, "no progress line is drawn when stderr is not a terminal")

    def test_check_reports_a_project_that_fails_and_checks_the_rest(self):
        import contextlib
        import io
        import cli
        for name in ("good", "bad"):
            (self.base / name).mkdir()
            (self.base / name / "run.py").write_text("print(1)\n", encoding="utf-8")
        real = cli.scan_project

        def scan(root, gitignore=False):
            if root.name == "bad":
                raise UnicodeError("cannot decode a file name")
            return real(root, gitignore)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(cli, "scan_project", scan), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main([str(self.base / "bad"), str(self.base / "good"), "--check"])
        self.assertEqual(code, 1)
        self.assertIn(f"ERROR {(self.base / 'bad').resolve()}: could not be read (cannot decode a file name)", out.getvalue())
        self.assertIn(f"STALE {(self.base / 'good').resolve() / 'README.md'}: missing root README", out.getvalue())
        self.assertIn("Scanned 2 projects", err.getvalue())

    def test_ctrl_c_stops_without_writing(self):
        import contextlib
        import io
        import cli
        self.write({"run.py": "print(1)\n"})

        def interrupted(*_args, **_kwargs):
            raise KeyboardInterrupt
        err = io.StringIO()
        with mock.patch.object(cli, "plan_drafts", interrupted), contextlib.redirect_stderr(err):
            self.assertEqual(cli.main([str(self.root)]), 130)
        self.assertRegex(err.getvalue(), r"Stopped after 0:\d\d\. Nothing was written\.")
        self.assertFalse((self.root / "README_DRAFT.md").exists())

    def test_check_mode_is_read_only_and_ci_compatible(self):
        self.write({"run.py": "print(1)\n"})
        missing = self.run_tool(str(self.root), "--check")
        self.assertEqual(missing.returncode, 1)
        self.assertIn("missing root README", missing.stdout)
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        self.write({"README.md": "# Tool\n\nOverview.\n\n## Usage\n\n`gone.py`\n"})
        stale = self.run_tool(str(self.root), "--check")
        self.assertEqual(stale.returncode, 1)
        self.assertIn("Missing paths: gone.py", stale.stdout)
        self.assertEqual(self.run_tool(str(self.root), "--check", "--preview").returncode, 2)
        self.assertEqual(self.run_tool("--check").returncode, 2)
        from documents.standard import README_SECTIONS
        self.write({"README.md": "# Tool\n\nOverview.\n\n" + "\n".join("## " + name for name, _ in README_SECTIONS) + "\n"})
        clean = self.run_tool(str(self.root), "--check")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertIn("OK ", clean.stdout)
        self.assertFalse((self.root / "README_DRAFT.md").exists())

    def test_check_json_and_discover(self):
        self.write({"one/run.py": "print(1)\n", "group/two/version.py": "APP_VERSION = '1.0.0'\n",
                    "group/two/README.md": "# Two\n\nShared helpers for the lab.\n", "notes/plain.txt": ""})
        done = self.run_tool(str(self.root), "--discover", "--check", "--json")
        self.assertEqual(done.returncode, 1, done.stderr)
        report = json.loads(done.stdout)
        self.assertEqual([project["root"] for project in report["projects"]],
                         [str((self.root / "group" / "two").resolve()), str((self.root / "one").resolve())])
        self.assertFalse(report["passed"])
        self.assertEqual(report["projects"][0]["readmes"][0]["path"], "README.md")
        self.assertIn("Quick Start", report["projects"][0]["readmes"][0]["missing_sections"])
        self.assertIn(f"Found 2 projects in {self.root.resolve()}:\n  group/two   (version.py)\n  one   (run.py)\n", done.stderr)
        self.assertEqual(self.run_tool(str(self.root / "notes"), "--discover", "--check").returncode, 1)
        self.assertEqual(self.run_tool(str(self.root), "--nested", "--check").returncode, 2)
        one = self.run_tool(str(self.root / "one"), "--preview", "--workers", "1")
        many = self.run_tool(str(self.root / "one"), "--preview", "--workers", "16")
        self.assertEqual(one.stdout.split("\n", 1)[1], many.stdout.split("\n", 1)[1], "the thread count never changes the draft")
        self.assertEqual(self.run_tool(str(self.root), "--workers", "0").returncode, 2)
        self.assertEqual(self.run_tool(str(self.root), "--json").returncode, 2)

    def test_publish_writes_readme_and_asks_before_replacing(self):
        self.write({"run.py": "if __name__ == '__main__':\n    pass\n", "lib/a.py": '"""Helpers."""\n'})
        done = self.run_tool(str(self.root), "--publish")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["Created:", str(self.root / "README.md")])
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        refused = self.run_tool(str(self.root), "--publish", "--folders")
        self.assertEqual(refused.returncode, 1, "a script is never asked, so an existing README.md stops it")
        self.assertIn("--overwrite-readme", refused.stderr)
        self.assertFalse((self.root / "lib" / "README.md").exists(), "nothing is written when one file is refused")
        full = self.run_tool(str(self.root), "--publish", "--folders", "--folder-artifacts", "--overwrite-readme")
        self.assertEqual(full.returncode, 0, full.stderr)
        for name in ("README.md", "README_DRAFT.md", "README_ANALYSIS.md", "README_BUILDER_MANIFEST.json"):
            self.assertTrue((self.root / "lib" / name).exists(), name)
        for args in (("--overwrite-readme",), ("--folder-artifacts",), ("--publish", "--check"),
                     ("--publish", "--folder-artifacts")):
            self.assertEqual(self.run_tool(str(self.root), *args).returncode, 2, args)
        readme = self.root / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace(
            "## Usage\n", "## Usage\n\n<!-- readmebuilder:keep ci -->\nRun nightly.\n<!-- readmebuilder:end -->\n", 1),
            encoding="utf-8")
        warned = self.run_tool(str(self.root), "--preview", "--exclude-section", "Usage")
        self.assertIn("Warning: this run would drop text you marked to keep:", warned.stderr)
        self.assertIn("kept block ci would be dropped", warned.stderr)
        self.assertNotIn("Warning", self.run_tool(str(self.root), "--preview").stderr, "nothing is said when nothing is lost")

    def test_diff_writes_nothing_and_reports_changes(self):
        self.write({"run.py": "if __name__ == '__main__':\n    pass\n"})
        missing = self.run_tool(str(self.root), "--diff")
        self.assertEqual(missing.returncode, 1)
        self.assertIn("the whole draft is new", missing.stderr)
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        for _publish in range(2):      # the second run lists the README.md the first one published
            self.run_tool(str(self.root))
            draft = (self.root / "README_DRAFT.md").read_text(encoding="utf-8")
            (self.root / "README.md").write_text(draft.split("\n", 2)[2], encoding="utf-8")
        (self.root / "README_DRAFT.md").unlink()
        same = self.run_tool(str(self.root), "--diff")
        self.assertEqual((same.returncode, same.stdout), (0, ""), same.stdout)
        self.assertEqual(self.run_tool(str(self.root), "--diff", "--preview").returncode, 2)

    def test_saved_settings_apply_until_overridden(self):
        self.write({"run.py": "if __name__ == '__main__':\n    pass\n"})
        saved = self.run_tool(str(self.root), "--audience", "maintainer", "--exclude-section", "License", "--save-settings")
        self.assertEqual(saved.returncode, 0, saved.stderr)
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        manifest = self.root / "README_BUILDER_MANIFEST.json"
        for args, wanted in (((), (200, 200, False)), (("--wording", "20"), (200, 20, False)),
                             (("--no-settings",), (100, 100, True))):
            done = self.run_tool(str(self.root), *args)
            self.assertEqual(done.returncode, 0, done.stderr)
            draft = json.loads(manifest.read_text(encoding="utf-8"))["readme_draft"]
            self.assertEqual((draft["detail"], draft["wording"], "License" in draft["selected"]), wanted, args)
        (self.root / ".readmebuilder.json").write_text("{broken", encoding="utf-8")
        broken = self.run_tool(str(self.root))
        self.assertEqual(broken.returncode, 1)
        self.assertIn(".readmebuilder.json cannot be read", broken.stderr)

    def test_audience_help_names_every_audience(self):
        from cli import AUDIENCE_HELP
        from documents.preferences import AUDIENCES
        for name, detail, wording, _who in AUDIENCES:
            self.assertIn(f"{name.lower()} ({detail}/{wording})", AUDIENCE_HELP)

    def test_version_and_unknown_options(self):
        version = self.run_tool("--version")
        self.assertEqual((version.returncode, version.stdout.strip()), (0, f"ReadmeBuilder v{APP_VERSION}"))
        self.assertEqual(self.run_tool("--colour").returncode, 2)

    def test_command_line_runs_load_no_window_or_network_code(self):
        self.write({"a.py": ""})
        code = (
            f"import sys; sys.path.insert(0, {str(APP_ROOT)!r}); import cli;"
            f"assert cli.main([{str(self.root)!r}]) == 0;"
            "loaded = [m for m in ('tkinter', 'urllib.request', 'http.client', 'socket') if m in sys.modules];"
            "assert not loaded, loaded"
        )
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_no_folder_without_tkinter_explains_instead_of_crashing(self):
        code = (
            f"import sys; sys.path.insert(0, {str(APP_ROOT)!r}); sys.modules['tkinter'] = None; import cli;"
            "sys.exit(cli.main([]))"
        )
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 1)
        self.assertIn("needs tkinter", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
