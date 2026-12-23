"""
File: tests/test_cache.py

Purpose
-------
Verify project/cache.py: a remembered module comes back exactly as it was parsed; an unchanged
  file is reused and a changed one is read again; a file changed moments ago is never stored; a
  cache from another version, a broken cache file, or a broken entry is ignored rather than
  trusted; turning the cache off reads every file; clear() forgets everything; a README built
  from remembered scans is the same as one built from fresh ones; scans are kept in the shared
  Brisart Research Archive folder; and the scan files 3.8 left in the old cache folder are removed
  without touching anything else there.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase, which keeps the cache in a temporary folder),
  project/cache.py, project/python_code.py (analyze_module), project/scan.py (scan_project), and
  documents/readme.py (build_readme).

Settings / parameters
---------------------
age() sets a file's modification time an hour back, past SETTLE_NS, so it can be remembered.

Edge cases
----------
Every test clears the cache and turns it back on when it finishes, so no test sees another's entries.

Known limitations
-----------------
The disk layer is checked through the files it writes in the temporary cache folder; the
  Windows APPDATA location is chosen by the same code but only exercised on Windows.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_cache.py -v
"""

from pathlib import Path, PurePosixPath
from unittest import mock
import json
import os
import time
import unittest

from support import ProjectCase
from documents.readme import build_readme
from project import cache
from project.python_code import analyze_module
from project.scan import scan_project

SOURCE = ('"""\nPurpose\n-------\nSort lab notes into dated folders.\n"""\nimport argparse, os, sys\n'
          "if sys.version_info < (3, 11):\n    raise SystemExit\nAPP_VERSION = '1.2.0'\nSETTINGS_FILE = 'notes.json'\n"
          "p = argparse.ArgumentParser()\np.add_argument('--fast', action='store_true', help='Go fast.')\n"
          "os.getenv('NOTES_HOME')\nclass Notes(dict):\n    \"\"\"Hold notes.\"\"\"\n    def save(self, path): pass\n"
          "def tidy(text: str) -> str:\n    \"\"\"Tidy text.\"\"\"\nif __name__ == '__main__':\n    pass\n")


class CacheTests(ProjectCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        cache.set_enabled(True)
        self.addCleanup(cache.clear)
        self.addCleanup(cache.set_enabled, True)

    def age(self, *names):
        old = time.time() - 3600
        for name in names:
            os.utime(self.root / name, (old, old))

    def test_a_module_survives_the_trip_to_json(self):
        self.write({"run.py": SOURCE})
        module = analyze_module(self.root, PurePosixPath("run.py"))
        self.assertTrue(module.symbols and module.options and module.identity and module.settings_files)
        self.assertEqual(cache.decode(json.loads(json.dumps(cache.encode(module)))), module)

    def test_unchanged_files_are_reused_and_changed_ones_read_again(self):
        self.write({"run.py": SOURCE, "lib/a.py": '"""Helpers."""\n'})
        self.age("run.py", "lib/a.py")
        first = scan_project(self.root)
        self.assertEqual(first.reused_files, 0)
        self.assertEqual(scan_project(self.root).reused_files, 2)
        with mock.patch.object(cache, "_memory", {}), mock.patch.object(cache, "_loaded", set()):
            self.assertEqual(scan_project(self.root).reused_files, 2, "a new process reads the cache file on disk")
        (self.root / "lib" / "a.py").write_text('"""Other helpers, longer."""\n', encoding="utf-8")
        again = scan_project(self.root)
        self.assertEqual(again.reused_files, 1)
        self.assertEqual(again.module("lib/a.py").summary, "Other helpers, longer.")

    def test_a_file_changed_moments_ago_is_not_remembered(self):
        self.write({"run.py": SOURCE})
        scan_project(self.root)
        self.assertEqual(scan_project(self.root).reused_files, 0, "two edits in one clock tick could look the same")

    def test_bad_caches_are_ignored(self):
        self.write({"run.py": SOURCE})
        self.age("run.py")
        scan_project(self.root)
        (stored,) = list(cache.folder().glob("*.json"))
        for broken in ("not json", json.dumps({"format": cache.FORMAT, "version": "0.0.1", "root": "x", "files": {}}),
                       json.dumps({"format": cache.FORMAT, "version": cache.APP_VERSION, "root": str(self.root.resolve()),
                                   "files": {"run.py": [1, 2, {"path": "run.py"}]}})):
            with self.subTest(broken=broken[:30]):
                stored.write_text(broken, encoding="utf-8")
                with mock.patch.object(cache, "_memory", {}), mock.patch.object(cache, "_loaded", set()):
                    scan = scan_project(self.root)
                self.assertEqual(scan.reused_files, 0)
                self.assertEqual(scan.module("run.py").summary, "Sort lab notes into dated folders.")

    def test_off_and_clear(self):
        self.write({"run.py": SOURCE})
        self.age("run.py")
        scan_project(self.root)
        cache.set_enabled(False)
        self.assertEqual(scan_project(self.root).reused_files, 0)
        cache.set_enabled(True)
        self.assertEqual(scan_project(self.root).reused_files, 1)
        cache.clear()
        self.assertFalse(cache.folder().exists())
        self.assertEqual(scan_project(self.root).reused_files, 0)

    def test_a_readme_from_remembered_scans_is_the_same(self):
        files = {"run.py": SOURCE, "cli.py": "from run import APP_VERSION\nimport argparse\n"
                 "argparse.ArgumentParser().add_argument('--v', help='Version ' + APP_VERSION)\n"}
        files.update({f"pkg/m{index}.py": f'"""Handle part {index}."""\ndef f{index}(): pass\n' for index in range(12)})
        self.write(files)
        self.age(*files)
        fresh = build_readme(scan_project(self.root)).text.split("\n", 1)[1]
        remembered = scan_project(self.root)
        self.assertEqual(remembered.reused_files, len(files))
        self.assertEqual(build_readme(remembered).text.split("\n", 1)[1], fresh)
        self.assertIn("Version 1.2.0", fresh, "help built from an imported constant is remembered too")

    def test_scans_live_in_the_brisart_research_archive_folder(self):
        from version import AFFILIATION, APP_NAME
        self.assertEqual(cache.folder().parts[-3:], (AFFILIATION, APP_NAME, "scans"))
        self.assertEqual(cache.folder().parent, cache.data_folder())

    def test_old_scan_files_are_tidied_away_and_nothing_else(self):
        for old in cache.legacy_folders():
            (old / "scans").mkdir(parents=True, exist_ok=True)
            (old / "scans" / "abc.json").write_text("{}", encoding="utf-8")
        mine = cache.legacy_folders()[-1] / "keep.txt"
        mine.write_text("not a scan", encoding="utf-8")
        cache.tidy_legacy()
        for old in cache.legacy_folders():
            self.assertFalse((old / "scans").exists())
        self.assertTrue(mine.exists(), "a folder with other files in it is left alone")
        mine.unlink()
        cache.tidy_legacy()
        self.assertFalse(cache.legacy_folders()[-1].exists())


if __name__ == "__main__":
    unittest.main()
