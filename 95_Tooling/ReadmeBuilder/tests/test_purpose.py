"""
File: tests/test_purpose.py

Purpose
-------
Verify documents/purpose.py: every rule in RULES is detected from an import, a file name, or a file
  type; desktop, command-line, library, and test-heavy projects are recognised; test files never
  count as evidence; a general module (shutil, struct) never makes a purpose on its own but is
  listed beside a real signal; and the README's at-a-glance table names the detected type.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), documents/purpose.py, documents/readme.py, project/scan.py.

Settings / parameters
---------------------
None; each RULES entry is exercised through its first signal.

Edge cases
----------
A network import inside tests/ must not make a project a web service.

Known limitations
-----------------
Checks that signals are found, not that every guess is right for real projects.

Examples
--------
    python -m unittest tests.test_purpose
"""

import unittest

from support import ProjectCase
from documents.purpose import RULES, detect_purposes
from documents.readme import build_readme
from project.scan import scan_project


def labels(root):
    return [p.label for p in detect_purposes(scan_project(root))]


class PurposeTests(ProjectCase):
    def test_each_rule_has_a_working_signal(self):
        for index, (label, modules, _supporting, words, suffixes) in enumerate(RULES):
            with self.subTest(rule=label):
                folder = self.root / f"rule{index}"
                folder.mkdir()
                if modules:
                    (folder / "run.py").write_text(f"import {sorted(modules)[0]}\n", encoding="utf-8")
                elif words:
                    (folder / f"{sorted(words)[0]}.py").write_text("x = 1\n", encoding="utf-8")
                else:
                    (folder / f"data{sorted(suffixes)[0]}").write_text("x\n", encoding="utf-8")
                self.assertIn(label, labels(folder))

    def test_interfaces_library_and_tests(self):
        self.write({"app/run.py": "import tkinter, argparse\nargparse.ArgumentParser().parse_args()\nif __name__ == '__main__': pass\n",
                    "lib/core.py": "def f(): pass\n",
                    "lib/tests/test_core.py": "def test_a(): pass\ndef test_b(): pass\n"})
        found = labels(self.root / "app")
        self.assertIn("Desktop application", found)
        self.assertIn("Command-line tool", found)
        self.assertIn("Reusable library", labels(self.root / "lib"))
        self.assertIn("Test-heavy project", labels(self.root / "lib"))

    def test_test_files_are_not_evidence(self):
        self.write({"run.py": "print(1)\nif __name__ == '__main__': pass\n", "tests/test_net.py": "import urllib\ndef test_x(): pass\n"})
        self.assertNotIn("Web service or HTTP client", labels(self.root))

    def test_a_general_module_alone_is_not_a_purpose(self):
        self.write({"run.py": '"""Copy notes."""\nimport shutil, struct\nif __name__ == "__main__": pass\n'})
        found = labels(self.root)
        self.assertNotIn("Archiving, backup, or packaging", found, "shutil alone copies files; it does not archive")
        self.assertNotIn("Operating-system or low-level tool", found, "struct alone packs bytes for any format")
        self.write({"cache.py": '"""Remember files."""\nimport hashlib\n'})
        self.assertNotIn("Security, hashing, or encryption", labels(self.root),
                         "hashlib alone fingerprints files for a cache; it does not make a security tool")
        self.write({"backup.py": '"""Make a backup."""\n'})
        evidence = dict((p.label, p.evidence) for p in detect_purposes(scan_project(self.root)))
        self.assertIn("run.py imports shutil", evidence["Archiving, backup, or packaging"],
                      "beside a real signal, shutil is listed as supporting evidence")

    def test_readme_names_the_project_type(self):
        self.write({"run.py": '"""Pack files."""\nimport zipfile\nif __name__ == "__main__": pass\n'})
        self.assertIn("| Kind of project | Archiving, backup, or packaging |", build_readme(scan_project(self.root)).text)

    def test_kind_of_project_leaves_the_interfaces_to_their_own_row(self):
        from documents.purpose import kind_of_project
        self.write({"run.py": '"""Write docs."""\nimport tkinter, argparse, hashlib\nargparse.ArgumentParser().parse_args()\n'
                              'if __name__ == "__main__": pass\n', "markdown.py": "x = 1\n"})
        self.assertEqual(kind_of_project(scan_project(self.root)), "Documentation generator")
        (self.root / "markdown.py").unlink()
        self.assertEqual(kind_of_project(scan_project(self.root)), "Desktop application and command-line tool",
                         "with nothing else found, the interfaces are what it is")


if __name__ == "__main__":
    unittest.main()
