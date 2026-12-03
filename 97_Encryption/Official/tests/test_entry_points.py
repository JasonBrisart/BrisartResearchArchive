"""
File: tests/test_entry_points.py

Purpose
-------
Hold the promises the folder layout makes: ``python run.py <command>`` works
from any working directory; ``python run.py`` with no arguments opens the
window, or, where tkinter is missing, says so and exits with status 2; and the
brisart_security library never depends on a front end (cli.py, gui/) or on
the release record (version.py).

Communication / relationships
-----------------------------
Runs run.py in a child Python process and reads the source of every module in
brisart_security/ with ``ast``. Imports version.py for the expected release.

Settings / parameters
---------------------
ROOT is the folder that holds run.py. Child processes get a 120-second limit.

Edge cases
----------
The child starts in a temporary folder that holds nothing of the toolkit, so
a passing run cannot be explained by the working directory. The no-argument
test blocks tkinter in the child, so it never opens a real window. Imports inside
functions count, as well as those at the top of a module.

Known limitations
-----------------
The boundary check reads ``import`` statements; a module loaded through
``importlib`` by a computed name would not be seen (none is).

Examples
--------
    python -m unittest discover -s tests -p test_entry_points.py -v
"""
import ast
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from version import PROJECT_RELEASE

ROOT = Path(__file__).resolve().parents[1]


def run_toolkit(*arguments: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as elsewhere:
        return subprocess.run(
            [sys.executable, str(ROOT / "run.py"), *arguments],
            cwd=elsewhere, capture_output=True, text=True, timeout=120,
        )


class EntryPointTests(unittest.TestCase):
    def test_run_py_starts_the_command_line_from_any_folder(self):
        result = run_toolkit("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(PROJECT_RELEASE, result.stdout)
        result = run_toolkit("selftest")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_run_py_passes_on_the_command_lines_exit_status(self):
        result = run_toolkit("nonesuch")
        self.assertEqual(result.returncode, 2)
        result = run_toolkit("fingerprint", "no-such.key")
        self.assertEqual(result.returncode, 1)
        self.assertIn("error:", result.stderr)

    def test_the_library_imports_no_front_end_and_not_the_release_record(self):
        offenders = []
        for path in sorted((ROOT / "brisart_security").glob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module or ""]
                offenders += [f"{path.name}: {name}" for name in names if name.split(".")[0] in ("cli", "version", "run", "gui")]
        self.assertEqual(offenders, [])

    def test_run_py_without_arguments_explains_a_missing_tkinter(self):
        # Without arguments run.py opens the window. Where tkinter is missing it must say
        # so and point to the command line, not fail with a traceback. tkinter is blocked
        # in the child, so this never opens a real window on a machine that has one.
        script = (
            "import runpy, sys; sys.modules['tkinter'] = None; sys.argv = ['run.py']; "
            f"runpy.run_path({str(ROOT / 'run.py')!r}, run_name='__main__')"
        )
        with tempfile.TemporaryDirectory() as elsewhere:
            result = subprocess.run([sys.executable, "-c", script], cwd=elsewhere, capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("needs tkinter", result.stderr)
        self.assertIn("python run.py --help", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
