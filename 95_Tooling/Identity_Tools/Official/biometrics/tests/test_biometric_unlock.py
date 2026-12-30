"""
File: biometrics/tests/test_biometric_unlock.py

Purpose
-------
Checks face unlock's rules: the vault key is only handed over for the
vault and person it was set up for; status, turning it off and a damaged
file behave; and the camera check needs REQUIRED_MATCHES agreeing checks
in a row of the right person, clear of the threshold by UNLOCK_MARGIN,
from a changing picture -- anyone else, an unsure match, a photo/screen
flag, a weak match or an unchanging picture starts it again.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.biometric_unlock. Sealing is replaced by a
stand-in that records the context, so these tests run without the
encryption tree. Standard library: json, os, tempfile, unittest,
unittest.mock.

Settings / parameters
---------------------
The face-unlock file is pointed at a temporary file through
BRISART_FACE_UNLOCK.

Edge cases
----------
A second vault path, a wrong biometrics key, a hand-edited file.

Known limitations
-----------------
- Real sealing, and the vault side (VaultService.unlock_with_master_key),
  are covered by vault/tests/test_unlock_throttle.py, a slow real-KDF test.

Examples
--------
python -m unittest biometrics.tests.test_biometric_unlock
"""
import json
import os
import tempfile
import unittest
from unittest import mock

from biometrics.engine import biometric_unlock as bu


def fake_seal(key, data, context, rng):
    return {"key": key.hex(), "data": data.hex(), "context": context}


def fake_open(key, envelope, context):
    if envelope["key"] != key.hex() or envelope["context"] != context:
        raise ValueError("authentication failed")
    return bytes.fromhex(envelope["data"])


def result(decision="match", who="jason", score=0.97, threshold=0.93, attack=False):
    best = {"identity_id": who, "label": who.title(), "score": score, "threshold": threshold}
    if attack:
        best["presentation_attack"] = {"is_attack": True}
    return {"decision": decision, "best": best, "results": [best]}


class FaceUnlockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patches = [mock.patch.dict(os.environ, {"BRISART_FACE_UNLOCK": os.path.join(self.tmp.name, "f.json")}),
                   mock.patch("crypto.envelope.seal_bytes", fake_seal),
                   mock.patch("crypto.envelope.open_bytes", fake_open),
                   mock.patch("crypto.rng.new_generator", lambda label: None)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.vault = os.path.join(self.tmp.name, "vault.json")

    def test_key_only_for_its_vault_and_keyring(self):
        self.assertIsNone(bu.status(self.vault))
        bu.enable(self.vault, b"V" * 32, "jason", "Jason", b"B" * 32)
        self.assertEqual(bu.status(self.vault), {"identity_id": "jason", "label": "Jason"})
        self.assertEqual(bu.open_key(self.vault, b"B" * 32), b"V" * 32)
        with self.assertRaises(bu.FaceUnlockError):
            bu.open_key(self.vault, b"X" * 32)                               # another biometrics keyring
        with self.assertRaises(bu.FaceUnlockError):
            bu.open_key(os.path.join(self.tmp.name, "other.json"), b"B" * 32)
        stored = json.loads(open(bu.path(), encoding="utf-8").read())
        entry = stored["vaults"][bu.vault_id(self.vault)]
        self.assertIn("jason", entry["sealed_key"]["context"])                # bound to the person
        self.assertIn(bu.vault_id(self.vault), entry["sealed_key"]["context"])  # and to the vault

    def test_turning_off_and_a_damaged_file(self):
        bu.enable(self.vault, b"V" * 32, "jason", "Jason", b"B" * 32)
        self.assertTrue(bu.disable(self.vault))
        self.assertFalse(bu.disable(self.vault))
        self.assertIsNone(bu.status(self.vault))
        with open(bu.path(), "w", encoding="utf-8") as handle:
            handle.write("{not json")
        self.assertIsNone(bu.status(self.vault))

    def test_three_agreeing_checks_from_a_changing_picture(self):
        check = bu.FaceCheck("jason")
        crops = [bytes([i * 10 % 256]) * 100 for i in range(1, 6)]
        self.assertEqual(check.feed(result(), crops[0]), "waiting")
        self.assertEqual(check.feed(result(), crops[1]), "waiting")
        self.assertEqual(check.feed(result(), crops[2]), "unlocked")

    def test_anything_else_starts_again(self):
        crops = iter(bytes([i * 7 % 256]) * 100 for i in range(1, 100))
        for bad, reason in ((result(who="ben"), "Ben"), (result("ambiguous"), "close"),
                            (result("no_match"), "not recognised"), (result(attack=True), "photo"),
                            (result(score=0.94), "weak")):
            check = bu.FaceCheck("jason")
            check.feed(result(), next(crops))
            self.assertIn(reason, check.feed(bad, next(crops)))
            self.assertEqual(check.count, 0)
        still = bytes([80]) * 100
        check = bu.FaceCheck("jason")
        check.feed(result(), still)
        self.assertIn("not changing", check.feed(result(), still))


if __name__ == "__main__":
    unittest.main()
