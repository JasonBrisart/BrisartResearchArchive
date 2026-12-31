"""
File: gui/tests/test_preferences.py

Purpose
-------
Checks that the desktop's remembered choices survive a restart and that a
damaged or hand-edited preferences file cannot put unexpected values into
the Hardware tab.

Communication / relationships
-----------------------------
Depends on: gui.core.preferences. Standard library: json, os, stat, sys,
tempfile, unittest.

Settings / parameters
---------------------
Each test points BRISART_IDENTITY_PREFERENCES at its own temporary file.

Edge cases
----------
Missing file, not-JSON file, wrong types, unknown kinds, duplicate and
over-long entries, an unwritable location.

Known limitations
-----------------
- The tab's use of these values is covered in gui/tests/test_tab_hardware.py,
  which needs a display.

Examples
--------
python -m unittest gui.tests.test_preferences
"""
import json
import os
import stat
import sys
import tempfile
import unittest

from gui.core import preferences


class PreferencesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.file = os.path.join(self.tmp.name, "sub", "desktop.json")
        self.old = os.environ.get("BRISART_IDENTITY_PREFERENCES")
        os.environ["BRISART_IDENTITY_PREFERENCES"] = self.file

    def tearDown(self):
        if self.old is None:
            os.environ.pop("BRISART_IDENTITY_PREFERENCES", None)
        else:
            os.environ["BRISART_IDENTITY_PREFERENCES"] = self.old
        self.tmp.cleanup()

    def test_missing_file_gives_defaults(self):
        self.assertEqual(preferences.load(), preferences.DEFAULTS)

    def test_choices_survive_a_restart(self):
        preferences.update(include_network=True, save_folder="C:/captures", camera_source="camera:1",
                           address_devices=[{"source": "tcp://10.0.0.5:7000", "kind": "card", "name": "Door"}])
        loaded = preferences.load()
        self.assertTrue(loaded["include_network"])
        self.assertFalse(loaded["connect_automatically"])
        self.assertEqual((loaded["save_folder"], loaded["camera_source"]), ("C:/captures", "camera:1"))
        self.assertEqual(loaded["address_devices"],
                         [{"source": "tcp://10.0.0.5:7000", "kind": "card", "name": "Door"}])
        if sys.platform != "win32":
            self.assertEqual(stat.S_IMODE(os.stat(self.file).st_mode), 0o600)

    def test_vault_file_and_camera_mode_survive_a_restart(self):
        preferences.update(vault_path="D:/lab/vault.json", camera_width=1280, camera_height=720, camera_fps=30,
                           live_continuous=True)
        loaded = preferences.load()
        self.assertEqual([loaded[k] for k in ("vault_path", "camera_width", "camera_height", "camera_fps")],
                         ["D:/lab/vault.json", 1280, 720, 30])
        self.assertNotIn("live_continuous", loaded)                  # settings Live View no longer has
        preferences.update(camera_fps=999, camera_width=640, camera_height=0)
        loaded = preferences.load()                                  # out of range or half a size: camera best
        self.assertEqual((loaded["camera_fps"], loaded["camera_width"], loaded["camera_height"]), (0, 0, 0))

    def test_damaged_and_edited_files_are_cleaned(self):
        os.makedirs(os.path.dirname(self.file))
        with open(self.file, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        self.assertEqual(preferences.load(), preferences.DEFAULTS)
        with open(self.file, "w", encoding="utf-8") as handle:
            json.dump({"include_network": "yes", "passphrase": "x", "save_folder": "a" * 500,
                       "address_devices": [{"source": "tcp://a:1", "kind": "frame"},
                                           {"source": "tcp://a:1", "kind": "card"},
                                           {"source": "tcp://b:2", "kind": "printer"},
                                           "junk"] + [{"source": f"tcp://c:{i}", "kind": "line"}
                                                      for i in range(80)]}, handle)
        loaded = preferences.load()
        self.assertNotIn("passphrase", loaded)
        self.assertFalse(loaded["include_network"])
        self.assertEqual(loaded["save_folder"], "")
        self.assertEqual(loaded["address_devices"][0], {"source": "tcp://a:1", "kind": "frame", "name": "tcp://a:1"})
        self.assertFalse(any(d["kind"] == "printer" for d in loaded["address_devices"]))
        self.assertLessEqual(len(loaded["address_devices"]), preferences.MAX_ADDRESS_DEVICES)

    def test_unwritable_location_is_not_fatal(self):
        blocker = os.path.join(self.tmp.name, "a-file")
        open(blocker, "w").close()
        os.environ["BRISART_IDENTITY_PREFERENCES"] = os.path.join(blocker, "x.json")   # parent is a file
        self.assertTrue(preferences.update(include_network=True)["include_network"])


class ScanPartsTests(unittest.TestCase):
    def test_every_part_is_scanned_by_default_and_unknown_names_are_dropped(self):
        self.assertEqual(preferences._clean(None)["scan_parts"], list(preferences.SCAN_PARTS))
        self.assertEqual(preferences._clean({"scan_parts": ["ear", "bogus", "iris"]})["scan_parts"], ["ear", "iris"])
        self.assertEqual(preferences._clean({"scan_parts": []})["scan_parts"], [])


if __name__ == "__main__":
    unittest.main()
