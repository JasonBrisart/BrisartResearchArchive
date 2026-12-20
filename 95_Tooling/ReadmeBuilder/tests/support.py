"""
File: tests/support.py

Purpose
-------
Hold the setup the test files share: put the application folder on sys.path so tests import
  project/, documents/, cli.py, and version.py the way run.py does, and build small throwaway
  projects.

Communication / relationships
-----------------------------
Imports nothing from the application. Imported by every tests/test_*.py file, which finds it
  because test discovery puts the tests folder on sys.path.

Settings / parameters
---------------------
APP_ROOT is the folder containing run.py. ProjectCase gives each test a temporary folder
  (self.base) and a project inside it (self.root); write(files) creates files from a
  {relative path: text or bytes} mapping.

Edge cases
----------
Every temporary folder is removed after its test, even when the test fails.

Known limitations
-----------------
Tests that need symbolic links skip themselves where the platform or the account cannot create them.

Examples
--------
From the folder containing run.py:

    python -m unittest discover -s tests

Inside a test file:

    from support import ProjectCase

    class ExampleTests(ProjectCase):
        def test_reads_a_file(self):
            self.write({"run.py": "print('hi')\\n"})
            self.assertTrue((self.root / "run.py").is_file())
"""

from pathlib import Path
import sys
import tempfile
import unittest

APP_ROOT = Path(__file__).resolve().parents[1]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))


class ProjectCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.root = self.base / "sample_project"
        self.root.mkdir()

    def write(self, files: dict) -> None:
        for name, content in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
