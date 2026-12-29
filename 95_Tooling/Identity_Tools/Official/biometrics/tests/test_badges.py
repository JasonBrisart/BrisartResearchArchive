"""
File: biometrics/tests/test_badges.py

Purpose
-------
Checks badge linking: a code finds its identity only with the right master
key, codes are not stored in the file, a badge cannot belong to two
identities, unlinking and limits work, and a damaged file is reported
rather than replaced.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.badges. Standard library: os, tempfile, unittest.

Settings / parameters
---------------------
Two fixed 32-byte test keys.

Edge cases
----------
Surrounding whitespace in a scan is ignored; control characters are refused.

Known limitations
-----------------
Does not run the CLI (that needs the keyring and 97_Encryption).

Examples
--------
python -m unittest biometrics.tests.test_badges
"""
import os
import tempfile
import unittest

from biometrics.engine import badges

KEY = bytes(range(32))
OTHER_KEY = bytes(range(1, 33))


class BadgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "badges.json")
        self.map = badges.BadgeMap(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_link_lookup_and_key(self):
        self.assertTrue(self.map.link("alice", "EMP-00042", KEY))
        self.assertFalse(self.map.link("alice", " EMP-00042\n", KEY))
        self.assertEqual(self.map.lookup("EMP-00042", KEY), "alice")
        self.assertIsNone(self.map.lookup("EMP-00042", OTHER_KEY))
        self.assertIsNone(self.map.lookup("emp-00042", KEY))
        with open(self.path, encoding="utf-8") as handle:
            self.assertNotIn("EMP-00042", handle.read())

    def test_one_owner_per_badge_and_unlink(self):
        self.map.link("alice", "A1", KEY)
        self.map.link("alice", "A2", KEY)
        with self.assertRaises(badges.BadgeError):
            self.map.link("bob", "A1", KEY)
        self.assertEqual(self.map.counts(), {"alice": 2})
        self.assertEqual(self.map.unlink("alice"), 2)
        self.assertIsNone(self.map.lookup("A1", KEY))
        self.assertEqual(self.map.unlink("alice"), 0)

    def test_bad_codes_and_limits(self):
        for bad in ("", "   ", "a\x07b", "x" * (badges.MAX_CODE_LENGTH + 1)):
            with self.subTest(bad[:5]), self.assertRaises(badges.BadgeError):
                self.map.link("alice", bad, KEY)
        for i in range(badges.MAX_BADGES_PER_IDENTITY):
            self.map.link("alice", f"code-{i}", KEY)
        with self.assertRaises(badges.BadgeError):
            self.map.link("alice", "one-too-many", KEY)

    def test_damaged_file_is_reported(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        with self.assertRaises(badges.BadgeError):
            self.map.lookup("A1", KEY)
        with self.assertRaises(badges.BadgeError):
            self.map.link("alice", "A1", KEY)
        with open(self.path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "{not json")


if __name__ == "__main__":
    unittest.main()
