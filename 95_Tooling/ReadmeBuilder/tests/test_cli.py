"""
File: tests/test_cli.py

Purpose
-------
Verify the command line end to end by running run.py as a separate process: it writes the three
  files and prints their paths, --output-dir works, --folders writes a draft in every folder, a
  missing project or output folder prints "Error: ..." and exits 1 without a traceback, --version
  prints the version, an unknown option exits 2, no folder on a Python without tkinter explains
  itself instead of crashing, and a command-line run never loads tkinter or a network module.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT, ProjectCase) and version.py (APP_VERSION). Starts run.py
  with the same Python, so it exercises run.py, cli.py, and everything they call.

Settings / parameters
---------------------
Each run has a 60-second timeout.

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
