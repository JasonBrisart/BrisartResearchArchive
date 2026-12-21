"""
File: tests/test_metadata.py

Purpose
-------
Verify what project/metadata.py finds a project saying about itself: identity constants,
  including affiliation and repository, with a root version.py first; pyproject.toml and
  package.json fields, including an author given as an object and a repository URL; the existing
  README's title and lead paragraph, past comments, badges, code, and the standard layout's
  byline, with a version number or a link to version.py, and never from a section after the
  Overview; the required Python version; the
  install file; the test command for pytest and unittest suites; the changelog in the root or
  docs/, its latest entry, and its recent entries; and malformed files ignored.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), project/scan.py (scan_project, which calls
  read_metadata), project/metadata.py (readme_lead, changelog_entries, changelog_latest,
  OVERVIEW_HEADINGS), and documents/standard.py (PROJECT_SECTIONS). Run by unittest discovery,
  or by pytest when it is installed.

Settings / parameters
---------------------
Every test works in its own temporary project (support.ProjectCase).

Edge cases
----------
The pyproject.toml test skips itself on Python 3.10, where the standard library has no tomllib.

Known limitations
-----------------
setup.py and setup.cfg are not read, so they are not tested.

Examples
--------
From the folder containing run.py:

    python -m unittest discover -s tests -p test_metadata.py -v
"""

import sys
import unittest

from support import ProjectCase

from project.metadata import changelog_entries, changelog_latest, readme_lead
from project.scan import scan_project


class MetadataTests(ProjectCase):
    def meta(self):
        return scan_project(self.root).metadata

    def test_identity_constants_prefer_the_root_version_file(self):
        self.write({"run.py": "APP_VERSION = '9.9.9'\nif __name__ == '__main__':\n    pass\n",
                    "version.py": "APP_NAME = 'Tool'\nAPP_VERSION = '1.0.0'\nAUTHOR = 'Ada'\nAFFILIATION = 'Lab'\n"
                                  "REPOSITORY_URL = 'https://example.org/tool'\n",
                    "tests/test_a.py": "__version__ = '0.0.1'\n"})
        meta = self.meta()
        self.assertEqual((meta.name, meta.version, meta.author), ("Tool", "1.0.0", "Ada"))
        self.assertEqual((meta.affiliation, meta.repository_url), ("Lab", "https://example.org/tool"))
        self.assertEqual(meta.sources["version"], "version.py")
        self.assertEqual(scan_project(self.root).name, "Tool")

    @unittest.skipIf(sys.version_info < (3, 11), "tomllib arrived in Python 3.11")
    def test_pyproject_fields(self):
        self.write({"pyproject.toml": '[project]\nname = "notes"\nversion = "2.0"\ndescription = "Sort   notes."\n'
                                      'requires-python = ">=3.11"\nauthors = [{name = "Ada"}]\n', "a.py": ""})
        meta = self.meta()
        self.assertEqual((meta.name, meta.version, meta.author, meta.description), ("notes", "2.0", "Ada", "Sort notes."))
        self.assertEqual((meta.python_requires, meta.install), (">=3.11", "pyproject.toml"))

    def test_package_json_and_malformed_files(self):
        self.write({"package.json": '{"name": "web", "version": "3.1.0", "author": {"name": "Bo"}, "scripts": {"test": "x", "build": "y"}, '
                                    '"repository": {"url": "https://example.org/web"}}'})
        meta = self.meta()
        self.assertEqual(meta.repository_url, "https://example.org/web")
        self.assertEqual((meta.name, meta.version, meta.author, meta.install), ("web", "3.1.0", "Bo", "package.json"))
        self.assertEqual(meta.npm_scripts, ("build", "test"))
        self.write({"package.json": "[1, 2]", "pyproject.toml": "not = [toml"})
        meta = self.meta()
        self.assertEqual((meta.name, meta.version), ("", ""), "malformed files count as absent")

    def test_readme_title_and_lead(self):
        self.write({"README.md": "<!-- note -->\n# Notes Tool\n\n[![ci](b.svg)](x)\n\n> quote\n\n```\ncode\n```\n\n"
                                 "Sorts notes into\nfolders.\n\n## Usage\n"})
        meta = self.meta()
        self.assertEqual((meta.name, meta.sources["name"]), ("Notes Tool", "README.md"))
        self.assertEqual(meta.readme_lead, "Sorts notes into folders.")
        self.assertEqual(readme_lead("# T\n\n- a list\n\n1. step\n\n| a |\n"), "")
        self.assertEqual(readme_lead("# T\n\nVersion 1.4.0 · Ada Byron\n\nVersion 3 of the parser.\n"), "Version 3 of the parser.")
        self.assertEqual(readme_lead("# T\n\nVersion [`version.py`](version.py) · Ada Byron\n\nSorts notes.\n"), "Sorts notes.")
        self.assertEqual(readme_lead("# T\n\n## Overview\n\nSorts notes.\n"), "Sorts notes.")
        self.assertEqual(readme_lead("# T\n\n## Overview\n\n| a |\n\n## Installation\n\nNothing to install.\n"), "",
                         "a later section is not the overview")
        from documents.standard import PROJECT_SECTIONS
        from project.metadata import OVERVIEW_HEADINGS
        self.assertEqual(OVERVIEW_HEADINGS, {"overview", *PROJECT_SECTIONS[0].alternatives})

    def test_a_root_readme_copied_from_a_folder_readme_is_not_the_overview(self):
        self.write({"README.md": "# Tool\n\nThe automated test suite.\n",
                    "tests/README.md": "# tests/\n\nThe automated test suite.\n",
                    "run.py": '"""\nPurpose\n-------\nSort lab notes into dated folders for a small team.\n"""\n'})
        scan = scan_project(self.root)
        self.assertEqual(scan.metadata.readme_lead, "")
        self.assertIn("tests/README.md", scan.metadata.sources["readme_lead"])
        self.assertEqual(scan.description_and_source, ("Sort lab notes into dated folders for a small team.", "run.py"))

    def test_python_version_and_tests(self):
        self.write({"run.py": "import sys\nif sys.version_info < (3, 9):\n    pass\n",
                    "tests/test_a.py": "import unittest\nclass A(unittest.TestCase):\n    def test_x(self): pass\n    def test_y(self): pass\n"})
        meta = self.meta()
        self.assertEqual((meta.python_requires, meta.sources["python_requires"]), ("3.9", "a sys.version_info check"))
        self.assertEqual((meta.test_files, meta.test_functions, meta.test_command), (1, 2, "python -m unittest discover -s tests"))
        self.write({"tests/test_b.py": "import pytest\ndef test_z(): pass\n"})
        self.assertEqual(self.meta().test_command, "python -m pytest")

    def test_changelog_in_docs_and_its_latest_entry(self):
        self.write({"docs/CHANGELOG.md": "# Changes\n\n```\n## not this\n```\n\n## [1.1.0] - Faster\n\n## [1.0.0] - First\n"})
        meta = self.meta()
        self.assertEqual((meta.changelog, meta.changelog_latest), ("docs/CHANGELOG.md", "[1.1.0] - Faster"))
        self.assertEqual(meta.changelog_recent, ("[1.1.0] - Faster", "[1.0.0] - First"))
        self.assertEqual(changelog_entries("".join(f"## {n}\n" for n in range(9)), 3), ("0", "1", "2"))
        self.write({"CHANGES.md": "## 2.0\n"})
        self.assertEqual(self.meta().changelog, "CHANGES.md", "the root comes first")
        self.assertEqual(changelog_latest("no headings"), "")


if __name__ == "__main__":
    unittest.main()
