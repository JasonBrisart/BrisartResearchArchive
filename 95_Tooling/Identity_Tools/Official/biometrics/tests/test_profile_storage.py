"""
File: biometrics/tests/test_profile_storage.py

Purpose
-------
Checks the automatic-profile settings and linked-folder sync: everything
is off until turned on, damaged or hand-edited settings cannot inject
values, turning storing off for one profile and forgetting files work, a
sync reads only files not taken in before (by contents, so a renamed copy
is skipped), files that were not filed are read again next time, and the
switches never delete a profile.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.profile_storage, auto_profiles.
Standard library: json, os, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
The settings file and storage folder are pointed at a temporary folder
through BRISART_AUTO_PROFILES_SETTINGS and the "location" setting.
auto_profiles.plan and apply are replaced by stand-ins, so no keyring or
encryption tree is needed.

Edge cases
----------
Wrong types, unprintable text, duplicate folders, a renamed copy of a file
already taken in, an edited file.

Known limitations
-----------------
- The real grouping is covered by test_auto_profiles.py, not here.

Examples
--------
python -m unittest biometrics.tests.test_profile_storage
"""
import json
import os
import tempfile
import unittest
from unittest import mock

from biometrics.engine import profile_storage as ps


class ProfileStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict(os.environ, {"BRISART_AUTO_PROFILES_SETTINGS": os.path.join(self.tmp.name, "s.json")})
        env.start()
        self.addCleanup(env.stop)
        self.linked = os.path.join(self.tmp.name, "linked")
        os.makedirs(os.path.join(self.linked, "Ana"))
        self.files = []
        for name, data in (("Ana/1.pgm", b"one"), ("Ana/2.wav", b"two"), ("Ana/notes.txt", b"x")):
            path = os.path.join(self.linked, name)
            with open(path, "wb") as handle:
                handle.write(data)
            self.files.append(path)

    def values(self, **changes):
        return ps.update(location=os.path.join(self.tmp.name, "store"), folders=[self.linked], **changes)

    def test_reading_traits_is_off_and_the_camera_is_uncalibrated_until_set(self):
        values = ps.load()
        self.assertIs(values["read_traits"], False)
        self.assertIn("read_traits", ps.FLAGS)
        self.assertEqual([values[k] for k in ps.CALIBRATION], [None, None, None])
        self.assertIsNone(ps.calibration(values))

    def test_the_three_calibration_numbers_are_kept_together_and_dropped_together(self):
        good = {"camera_height_cm": 150, "camera_pitch_deg": 8, "camera_vfov_deg": 50}
        self.assertEqual(ps.calibration(ps.update(**good)),
                         {"camera_height_cm": 150.0, "camera_pitch_deg": 8.0, "camera_vfov_deg": 50.0})
        for bad in ({"camera_vfov_deg": 500}, {"camera_pitch_deg": True}, {"camera_height_cm": "tall"},
                    {"camera_height_cm": float("nan")}, {"camera_height_cm": 10}, {"camera_pitch_deg": -90}, {"camera_vfov_deg": None}):
            with self.subTest(bad=bad):
                values = ps.update(**dict(good, **bad))
                self.assertIsNone(ps.calibration(values))
                self.assertEqual([values[k] for k in ps.CALIBRATION], [None, None, None])     # never half a calibration

    def test_a_hand_edited_settings_file_cannot_inject_a_calibration(self):
        with open(ps.path(), "w", encoding="utf-8") as handle:
            handle.write('{"camera_height_cm": 150, "camera_pitch_deg": 8, "camera_vfov_deg": "fifty", "read_traits": "yes"}')
        values = ps.load()
        self.assertIsNone(ps.calibration(values))
        self.assertIs(values["read_traits"], False)                    # only a real true or false counts

    def test_combined_records_keep_one_copy_per_id(self):
        class S:
            def __init__(self, records):
                self.records = records

            def list_records(self):
                return list(self.records)
        main = S([{"identity_id": "jason", "label": "enrolled"}])
        auto = S([{"identity_id": "jason", "label": "stray copy"}, {"identity_id": "auto-0001", "label": "P1"}])
        self.assertEqual([r["label"] for r in ps.combined_records(main, auto)], ["enrolled", "P1"])

    def test_choices_survive_close_and_reopen(self):
        ps.update(enabled=True, agreed=True, ask_each=True, strengthen=True)
        reopened = ps.load()                                 # a new run reads the file again
        self.assertEqual([reopened[k] for k in ("enabled", "agreed", "ask_each", "strengthen")],
                         [True, True, True, True])

    def test_everything_is_off_until_turned_on(self):
        values = ps.load()
        self.assertFalse(any(values[k] for k in ps.FLAGS))      # a lab turns each one on itself
        self.assertEqual(values["folders"], [])

    def test_bad_settings_are_dropped(self):
        with open(ps.path(), "w", encoding="utf-8") as handle:
            json.dump({"enabled": "yes", "ask_each": False, "location": "a\x00b", "folders": ["/a", "/a", 3],
                       "paused": ["auto-0001", None], "extra": 1}, handle)
        values = ps.load()
        self.assertEqual((values["enabled"], values["ask_each"], values["location"]), (False, False, ""))
        self.assertEqual((values["folders"], values["paused"]), (["/a"], ["auto-0001"]))
        self.assertNotIn("extra", values)

    def test_storing_off_for_one_profile(self):
        ps.set_paused("auto-0002", True)
        self.assertTrue(ps.is_paused(ps.load(), "auto-0002"))
        ps.set_paused("auto-0002", False)
        self.assertFalse(ps.is_paused(ps.load(), "auto-0002"))

    def test_only_new_files_are_read_and_unfiled_ones_come_back(self):
        values = self.values(enabled=True)
        self.assertEqual(ps.linked_files(values), sorted(self.files[:2]))          # .txt is not a capture
        planned = {"people": [{"identity_id": "auto-0001", "label": "Profile 1", "new": True,
                               "files": {"face": [self.files[0]]}}], "rows": []}
        with mock.patch.object(ps.auto_profiles, "apply", return_value=["saved"]) as apply:
            self.assertEqual(ps.apply_sync(values, planned, object(), b"k", []), ["saved"])
        self.assertEqual(apply.call_args.kwargs, {"strengthen": False, "paused": [], "main_store": None,
                                                  "keep_pictures": False})         # strengthen and keep_pictures off until turned on
        self.assertEqual(ps.new_files(values), [self.files[1]])                    # the WAV was not filed
        copy = os.path.join(self.linked, "Ana", "renamed.pgm")
        with open(copy, "wb") as handle:
            handle.write(b"one")
        self.assertEqual(ps.new_files(values), [self.files[1]])                    # same contents: skipped
        with open(copy, "wb") as handle:
            handle.write(b"edited")
        self.assertIn(copy, ps.new_files(values))
        ps.forget_files(values)
        self.assertEqual(len(ps.new_files(values)), 3)

    def test_turning_off_deletes_nothing(self):
        values = self.values(enabled=True)
        ps.open_store(values)
        marker = os.path.join(str(ps.location(values)), "profiles", "auto-0001.json")
        with open(marker, "w", encoding="utf-8") as handle:
            handle.write("{}")
        ps.update(enabled=False)
        ps.set_paused("auto-0001", True)
        self.assertTrue(os.path.exists(marker))
        self.assertEqual(ps.open_store(ps.load()).list_identity_ids(), ["auto-0001"])


if __name__ == "__main__":
    unittest.main()
