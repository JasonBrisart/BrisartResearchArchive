"""
File: tests/test_documents.py

Purpose
-------
Verify the scan and the three files (project/scan.py and documents/): readable project names;
  the README draft naming the real entry point, describing the project from its own docstring,
  listing third-party imports, and drawing a tree whose fence a file name cannot close; the
  analysis listing what was not analyzed; the manifest's keys and values; a second run describing
  the same files; an existing README.md left alone; --output-dir; nothing written when the scan
  fails; and no temporary file left after a failed write. It also runs ReadmeBuilder on its own
  folder, so the tool must describe itself correctly.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT, ProjectCase), project/scan.py, and documents/build.py. Run by
  pytest or unittest discovery.

Settings / parameters
---------------------
Every test works in its own temporary project (support.ProjectCase), except the self-description
  test, which scans APP_ROOT and writes to a temporary folder.

Edge cases
----------
The failed-write test makes os.replace fail and checks that the temporary file is removed.

Known limitations
-----------------
The window (gui/window.py) is not exercised; it calls the same create_readme_draft.

Examples
--------
    python -m pytest tests/test_documents.py -v
"""

from unittest import mock
import json
import os
import unittest

from support import APP_ROOT, ProjectCase

from documents import build
from documents.build import create_readme_draft
from project.scan import readable_name, scan_project

APP = '''"""
Purpose
-------
Turn a folder of notes into one printable booklet, in order.
"""
import argparse
import requests
from helpers import tidy


def main():
    argparse.ArgumentParser().parse_args()


if __name__ == "__main__":
    main()
'''


class DocumentTests(ProjectCase):
    def sample(self):
        self.write({"run.py": APP, "helpers.py": "def tidy():\n    pass\n", "LICENSE": "MIT", "odd```name.txt": "",
                    "analysis.py": "x = 'sys.argv tkinter'\nif False:\n    pass\n"})

    def test_readable_names(self):
        for folder, wanted in (("ReadmeBuilder", "ReadmeBuilder"), ("project_context_helper", "Project Context Helper"),
                               ("json-cli-tool", "JSON CLI Tool"), ("my.app v2", "My App V2"), ("___", "Project")):
            self.assertEqual(readable_name(folder), wanted, folder)

    def test_readme_draft(self):
        self.sample()
        readme_path, _analysis, _manifest = create_readme_draft(self.root)
        text = readme_path.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("<!-- Draft written by ReadmeBuilder v2.0.0 on "))
        self.assertIn("# Sample Project\n\nTurn a folder of notes into one printable booklet, in order.\n", text)
        self.assertIn("```bash\npython run.py\n```", text)
        self.assertIn("`python run.py --help` lists the command-line options", text)
        self.assertNotIn("analysis.py\n```", text)
        self.assertIn("Third-party packages imported: `requests`", text)
        self.assertIn("See `LICENSE`.", text)
        self.assertIn("````text\nsample_project/", text, "the fence is longer than the backticks in odd```name.txt")
        self.assertIn("- A command line", text)
        self.assertNotIn("desktop window", text)

    def test_analysis_and_manifest(self):
        self.sample()
        self.write({"broken.py": "def (:\n"})
        _readme, analysis_path, manifest_path = create_readme_draft(self.root)
        analysis = analysis_path.read_text(encoding="utf-8")
        self.assertIn("- `run.py` (main block, conventional name)", analysis)
        self.assertIn("## Not Analyzed\n\n- `broken.py`: does not parse (line 1)", analysis)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual((manifest["version"], manifest["entry_point"], manifest["files_scanned"]), ("2.0.0", "run.py", 6))
        self.assertEqual(manifest["python_analysis"]["possible_external_imports"], ["requests"])
        self.assertEqual(manifest["traits"]["license_file"], "LICENSE")
        self.assertEqual(manifest["repository_url"], "https://github.com/JasonBrisart/BrisartDevTools")
        self.assertEqual(manifest["description"], "Turn a folder of notes into one printable booklet, in order.")

    def test_second_run_describes_the_same_files_and_readme_is_untouched(self):
        self.sample()
        self.write({"README.md": "# Mine\n"})
        create_readme_draft(self.root)
        first = json.loads((self.root / "README_BUILDER_MANIFEST.json").read_text(encoding="utf-8"))
        create_readme_draft(self.root)
        second = json.loads((self.root / "README_BUILDER_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(first["files_scanned"], second["files_scanned"])
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "# Mine\n")
        self.assertTrue(second["traits"]["has_readme"])

    def test_output_dir_and_failures_write_nothing(self):
        self.sample()
        out = self.base / "drafts"
        out.mkdir()
        paths = create_readme_draft(self.root, out)
        self.assertTrue(all(path.parent == out for path in paths))
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        with self.assertRaises(FileNotFoundError):
            create_readme_draft(self.root, self.base / "missing")
        with self.assertRaises(FileNotFoundError):
            create_readme_draft(self.base / "missing")
        with self.assertRaises(NotADirectoryError):
            create_readme_draft(self.root / "run.py")
        with mock.patch.object(build, "scan_project", side_effect=OSError("disk")), self.assertRaises(OSError):
            create_readme_draft(self.root)
        self.assertFalse((self.root / "README_DRAFT.md").exists(), "a failed scan writes nothing")

    def test_a_failed_write_leaves_no_temporary_file(self):
        self.sample()
        with mock.patch.object(build.os, "replace", side_effect=OSError("locked")), self.assertRaises(OSError):
            create_readme_draft(self.root)
        self.assertEqual([name for name in os.listdir(self.root) if name.startswith(".readmebuilder-")], [])

    def test_readmebuilder_describes_itself(self):
        out = self.base / "self"
        out.mkdir()
        readme, _analysis, manifest_path = create_readme_draft(APP_ROOT, out)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["entry_point"], "run.py")
        self.assertTrue(manifest["traits"]["has_window"] and manifest["traits"]["has_command_line"])
        self.assertEqual(manifest["python_analysis"]["possible_external_imports"], [])
        self.assertIn("```bash\npython run.py\n```", readme.read_text(encoding="utf-8"))


class ScanTests(ProjectCase):
    def test_project_kinds(self):
        self.write({"lib.py": "def f():\n    pass\n"})
        self.assertEqual(scan_project(self.root).project_type, "Python library")
        self.write({"app.py": "import tkinter\nif __name__ == '__main__':\n    pass\n"})
        self.assertEqual(scan_project(self.root).project_type, "Python desktop application")
        self.write({"tests/test_cli.py": "import argparse\n"})
        self.assertEqual(scan_project(self.root).project_type, "Python desktop application", "tests do not count")


if __name__ == "__main__":
    unittest.main()
