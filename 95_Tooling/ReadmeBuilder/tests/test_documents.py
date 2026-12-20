"""
File: tests/test_documents.py

Purpose
-------
Verify the files a run writes (documents/) from the scan (project/scan.py): readable project
  names; the README draft in the standard layout (all twelve sections in order, To do markers only
  where the scan cannot know, the run command, the options table, examples as code, limitations
  as bullets, structure table, tests, version history); the folder drafts (contents, connections,
  tests, layout recreated under --output-dir, the project untouched); the check of existing
  READMEs (missing sections, stale paths, other versions, leftover To do markers, code blocks and
  outside paths ignored); the analysis and manifest; repeat runs; failure handling; and
  ReadmeBuilder describing itself, including that its own README.md files mention no missing
  path and no version other than its current one.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT, ProjectCase), project/scan.py (readable_name,
  scan_project), documents/build.py, documents/readme.py (README_SECTIONS), and version.py
  (APP_VERSION, REPOSITORY_NAME, REPOSITORY_URL). Run by unittest discovery, or by pytest when it
  is installed.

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
From the folder containing run.py:

    python -m unittest discover -s tests -p test_documents.py -v
"""

from unittest import mock
import json
import os
import unittest

from support import APP_ROOT, ProjectCase

from documents import build
from documents.build import create_readme_draft
from documents.readme import README_SECTIONS
from project.scan import readable_name, scan_project
from version import APP_VERSION, REPOSITORY_NAME, REPOSITORY_URL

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

    def draft(self, *args, **kwargs):
        return create_readme_draft(self.root, *args, **kwargs)[0].read_text(encoding="utf-8")

    def test_readable_names(self):
        for folder, wanted in (("ReadmeBuilder", "ReadmeBuilder"), ("project_context_helper", "Project Context Helper"),
                               ("json-cli-tool", "JSON CLI Tool"), ("my.app v2", "My App V2"), ("___", "Project")):
            self.assertEqual(readable_name(folder), wanted, folder)

    def test_every_draft_has_the_standard_sections_in_order(self):
        for files in ({"run.py": APP}, {"notes.txt": "x"}):
            self.write(files)
            text = self.draft()
            headings = [line[3:] for line in text.splitlines() if line.startswith("## ")]
            self.assertEqual(headings, [title for title, _others in README_SECTIONS])
            self.assertTrue(text.startswith(f"<!-- Draft written by ReadmeBuilder v{APP_VERSION} on "))

    def test_readme_draft_content(self):
        self.sample()
        text = self.draft()
        self.assertIn("# Sample Project\n\n## Overview\n\nTurn a folder of notes into one printable booklet, in order.\n", text)
        self.assertIn("```bash\npython run.py\n```", text)
        self.assertNotIn("analysis.py\n```", text)
        self.assertIn("- Third-party packages imported: `requests`", text)
        self.assertIn("See `LICENSE`.", text)
        self.assertIn("````text\nsample_project/", text, "the fence is longer than the backticks in odd```name.txt")
        self.assertIn("| `helpers.py` |  |", text)
        self.assertIn("No automated tests were found.", text)
        self.assertIn("No changelog was found.", text)
        todo_sections = [block.split("\n")[0] for block in text.split("## ")[1:] if "> **To do:**" in block]
        self.assertEqual(todo_sections, ["Features", "Installation", "Known Limitations", "Author"],
                         "Installation: a third-party import without a requirements file")

    def test_usage_configuration_limitations_tests_and_history(self):
        self.write({
            "run.py": '"""\nPurpose\n-------\nSort notes into folders for a small lab.\n\nKnown limitations\n-----------------\n'
                      'Only plain text.\nNo network\n  access at all.\n\nExamples\n--------\nFrom here:\n\n    python run.py notes\n"""\n'
                      "import argparse, os, sys\nif sys.version_info < (3, 11):\n    raise SystemExit\n"
                      "APP_VERSION = '1.4.0'\nAUTHOR = 'Ada'\n"
                      "p = argparse.ArgumentParser()\np.add_argument('folder', help='Notes | folder.')\n"
                      "os.getenv('NOTES_HOME')\nif __name__ == '__main__':\n    pass\n",
            "settings.ini": "", "tests/test_run.py": "import pytest\ndef test_a(): pass\ndef test_b(): pass\n",
            "CHANGELOG.md": "# Changelog\n\n## [1.4.0] - Folders\n",
        })
        text = self.draft()
        self.assertIn("# Sample Project\n\nVersion 1.4.0 · Ada\n", text)
        self.assertIn("- Python 3.11 or newer", text)
        self.assertIn("| `folder` | Notes \\| folder. |", text)
        self.assertIn("Examples:\n\nFrom here:\n\n```bash\npython run.py notes\n```", text)
        self.assertIn("Environment variables read by the code: `NOTES_HOME`", text)
        self.assertIn("Configuration files: `settings.ini`", text)
        self.assertIn("```bash\npython -m pytest\n```\n\nRuns 2 tests in 1 test file.", text)
        self.assertIn("- Only plain text.\n- No network access at all.", text)
        self.assertIn("Current version: `1.4.0`. Changes are recorded in `CHANGELOG.md`; the latest entry is `[1.4.0] - Folders`.", text)
        self.assertIn("## Author\n\nAda\n", text)

    def test_existing_readme_supplies_the_overview_and_is_checked(self):
        self.sample()
        self.write({"version.py": "APP_VERSION = '3.0.0'\n", "docs/guide.md": "# Guide\n", "README.md": (
            "# Booklet\n\nMakes booklets.\n\n## Usage\n\nRun `run.py`, `gone.py`, `docs/guide.md`, `docs/missing.md`, "
            "[link](old/file.py), `../outside.py`, `os.path`, `--flag`, and `<file>.py`. Since v1.9.0 and version 3.0.0.\n\n"
            "```bash\npython created_later.py\n```\n\n> **To do:** finish.\n")})
        text = self.draft()
        self.assertIn("# Booklet\n", text)
        self.assertIn("## Overview\n\nMakes booklets.\n", text)
        analysis = (self.root / "README_ANALYSIS.md").read_text(encoding="utf-8")
        self.assertIn("Mentions paths that do not exist: `gone.py`, `docs/missing.md`, `old/file.py`", analysis)
        self.assertNotIn("created_later", analysis)
        self.assertIn("Mentions versions other than the current `3.0.0`: `1.9.0`", analysis)
        self.assertIn("To do markers left: 1", analysis)
        manifest = json.loads((self.root / "README_BUILDER_MANIFEST.json").read_text(encoding="utf-8"))
        check = manifest["readme_check"][0]
        self.assertEqual(check["path"], "README.md")
        self.assertNotIn("Overview", check["missing_sections"], "an opening paragraph is the overview")
        self.assertNotIn("Usage", check["missing_sections"])
        self.assertIn("License", check["missing_sections"])
        self.assertEqual(manifest["description_source"], "README.md")

    def test_folder_drafts(self):
        self.write({
            "run.py": "from lib.core import go\nif __name__ == '__main__':\n    go()\n",
            "lib/core.py": '"""Do the core work of the tool."""\nfrom lib.util import helper\nimport version\n',
            "lib/util.py": "def helper():\n    pass\n", "lib/data/table.csv": "", "lib/README.md": "# lib\n\nThe engine room.\n",
            "version.py": "APP_VERSION = '1.0.0'\n", "tests/test_core.py": "from lib import core\nimport lib.util\n",
        })
        paths = create_readme_draft(self.root, folders=True)
        self.assertEqual([path.relative_to(self.root).as_posix() for path in paths[3:]],
                         ["lib/README_DRAFT.md", "lib/data/README_DRAFT.md", "tests/README_DRAFT.md"])
        lib = (self.root / "lib" / "README_DRAFT.md").read_text(encoding="utf-8")
        self.assertIn("# lib/\n\nThe engine room.\n", lib)
        self.assertIn("| `data/` | 1 file: table.csv |", lib)
        self.assertIn("| `core.py` | Do the core work of the tool. |", lib)
        self.assertNotIn("README.md` |", lib, "the folder's own README is not a content row")
        self.assertIn("- Uses: `version.py`\n- Used by: `run.py`", lib)
        self.assertIn("Exercised by `tests/test_core.py`.", lib)
        data = (self.root / "lib" / "data" / "README_DRAFT.md").read_text(encoding="utf-8")
        self.assertIn("> **To do:**", data)
        self.assertNotIn("How It Connects", data, "no Python here and nothing imports it")
        self.assertEqual((self.root / "lib" / "README.md").read_text(encoding="utf-8"), "# lib\n\nThe engine room.\n")
        root_draft = paths[0].read_text(encoding="utf-8")
        self.assertIn("| `lib/` | The engine room. |", root_draft)
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual(manifest["folder_drafts"][0], "lib/README_DRAFT.md")
        second = create_readme_draft(self.root, folders=True)
        self.assertEqual(len(second), len(paths), "folder drafts are not scanned as project files")

    def test_folder_drafts_under_an_output_folder_leave_the_project_alone(self):
        self.write({"a/b/c.py": ""})
        out = self.base / "out"
        out.mkdir()
        create_readme_draft(self.root, out, folders=True)
        self.assertTrue((out / "a" / "b" / "README_DRAFT.md").exists())
        self.assertEqual(sorted(path.name for path in self.root.rglob("*")), ["a", "b", "c.py"])

    def test_analysis_and_manifest(self):
        self.sample()
        self.write({"broken.py": "def (:\n"})
        _readme, analysis_path, manifest_path = create_readme_draft(self.root)
        analysis = analysis_path.read_text(encoding="utf-8")
        self.assertIn("- `run.py` (main block, conventional name)", analysis)
        self.assertIn("## Not Analyzed\n\n- `broken.py`: does not parse (line 1)", analysis)
        self.assertIn("- Description: from `run.py`", analysis)
        self.assertIn("Sections still marked To do: Features, Installation, Known Limitations, Author.", analysis)
        self.assertIn("The project has no README.md yet.", analysis)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual((manifest["version"], manifest["entry_point"], manifest["files_scanned"]), (APP_VERSION, "run.py", 6))
        self.assertEqual(manifest["python_analysis"]["possible_external_imports"], ["requests"])
        self.assertEqual(manifest["traits"]["license_file"], "LICENSE")
        self.assertEqual((manifest["repository_name"], manifest["repository_url"]), (REPOSITORY_NAME, REPOSITORY_URL))
        self.assertEqual(manifest["description"], "Turn a folder of notes into one printable booklet, in order.")
        self.assertEqual(manifest["readme_draft"]["sections"][0], "Overview")
        self.assertEqual((manifest["readme_check"], manifest["folder_drafts"]), ([], []))
        self.assertEqual(manifest["metadata"]["name"], "Sample Project")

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
        paths = create_readme_draft(APP_ROOT, out, folders=True)
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual((manifest["entry_point"], manifest["metadata"]["name"], manifest["metadata"]["version"]),
                         ("run.py", "ReadmeBuilder", APP_VERSION))
        self.assertTrue(manifest["traits"]["has_window"] and manifest["traits"]["has_command_line"])
        self.assertEqual(manifest["python_analysis"]["possible_external_imports"], [])
        self.assertEqual(manifest["readme_draft"]["todo"], ["Features", "License"])
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("```bash\npython run.py\n```", text)
        self.assertIn("| `--folders` |", text)
        self.assertIn("- Python 3.10 or newer", text)
        checked = {check["path"]: check for check in manifest["readme_check"]}
        self.assertIn("README.md", checked)
        for path, check in checked.items():
            self.assertEqual((check["missing_references"], check["other_versions"], check["todo_markers"]), ([], [], 0), path)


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
