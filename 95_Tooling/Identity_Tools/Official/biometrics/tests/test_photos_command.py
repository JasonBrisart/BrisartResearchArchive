"""
File: biometrics/tests/test_photos_command.py

Purpose
-------
Tests for the command line's use of biometrics/engine/photo_library.py:
``photos list`` prints a profile's parts and numbered pictures, finds a
profile by id or exact name in either store, and says so when the name is
unknown or belongs to two profiles; ``photos export`` writes
<folder>/<name>/<part>/<part>-<n>.<ext>, warns that the files are not
encrypted, and turns a refusal into a plain error; ``enroll`` seals the
pictures among its captures only when --keep-pictures is given or the
keep_pictures setting is on (it is off until a lab turns it on), and
--no-keep-pictures overrides the setting; the parser accepts the new commands
and flags, and refuses both keep flags together.
The keyring, the stores, the sealing and the report folder are stood in for,
because the encryption library is not part of this tree.

Contains 20 test case(s) across 2 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app (command_photos, command_enroll, build_parser)
- biometrics.engine.photo_library, attachments, enrollment, profile_storage
- biometrics.identity.identity_record, identity_store (IdentityStoreError)
Standard library: argparse, contextlib, io, json, os, tempfile, unittest,
unittest.mock, hashlib, pathlib.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- The same in-memory stand-in for sealing as test_photo_library.py.
- The keep_pictures setting is read from a temporary settings file named by
  BRISART_AUTO_PROFILES_SETTINGS, so the user's own file is never touched.

Edge cases
----------
- Two profiles (one enrolled, one automatic) with the same name: the name
  is refused and both ids are listed.
- A name matches case-insensitively, but an id is tried first.

Known limitations
-----------------
- This proves the command wiring and messages, not real sealing or a real
  keyring; test_photo_library.py's RealSealingTests covers the real sealing on
  a machine with the encryption folder.
- ``auto-profiles`` keeping pictures is covered at apply() level in
  test_photo_library.py, not through the command.

Examples
--------
::

    python -m unittest biometrics.tests.test_photos_command -v
"""

import argparse
import contextlib
import hashlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics import app
from biometrics.codecs import pgm
from biometrics.engine import attachments, enrollment, photo_library, profile_storage
from biometrics.identity import identity_record
from biometrics.identity.identity_record import new_record
from biometrics.identity.identity_store import IdentityStoreError

KEY = b"k" * 32
T0 = 1798800000.0


def _pgm(seed: int) -> bytes:
    return pgm.encode(16, 12, bytes((seed * 7 + x * 3 + y) % 256 for y in range(12) for x in range(16)))


def _attach(record, filename, data, master_key):
    identity_record._validate_attachment_filename(filename)
    updated = dict(record)
    updated["attachments"] = dict(record.get("attachments", {}))
    updated["attachments"][filename] = {
        "payload": {"fake": bytes(data).hex(), "for": record["identity_id"], "name": filename, "key": master_key.hex()},
        "original_size_bytes": len(data), "sha256": hashlib.sha256(bytes(data)).hexdigest()}
    return updated


def _extract(record, filename, master_key):
    entry = record.get("attachments", {}).get(filename)
    if entry is None or entry["payload"]["key"] != master_key.hex() or entry["payload"]["for"] != record["identity_id"]:
        raise attachments.AttachmentError(f"attachment {filename!r} failed to authenticate.")
    return bytes.fromhex(entry["payload"]["fake"])


class FakeStore:
    def __init__(self, *records):
        self.records = {r["identity_id"]: r for r in records}
        self.saved = []

    def load(self, identity_id):
        if identity_id not in self.records:
            raise IdentityStoreError(f"no identity {identity_id!r}.")
        return self.records[identity_id]

    def list_records(self):
        return list(self.records.values())

    def exists(self, identity_id):
        return identity_id in self.records

    def save(self, record):
        self.saved.append(record)
        self.records[record["identity_id"]] = record


class CommandCase(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        env = mock.patch.dict(os.environ, {"BRISART_AUTO_PROFILES_SETTINGS": str(self.tmp / "settings.json")})
        env.start()
        self.addCleanup(env.stop)

    def profile(self, identity_id, label, parts):
        record = new_record(identity_id, label, "d")
        for part, seeds in parts.items():
            for offset, seed in enumerate(seeds):
                record, _ = photo_library.keep_picture(record, part, _pgm(seed), KEY, clock=lambda o=offset: T0 + o)
        return record

    def run_command(self, command, **fields):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = command(argparse.Namespace(**fields))
        return code, out.getvalue()


class PhotosCommandTests(CommandCase):
    def setUp(self):
        super().setUp()
        self.ana = self.profile("ana-1", "Ana Lopez", {"ear": [1, 2], "iris": [3]})
        self.auto = self.profile("auto-1", "Profile 1", {"face": [4]})
        self.plain = new_record("bea-1", "Bea", "d")
        self.main, self.autos = FakeStore(self.ana, self.plain), FakeStore(self.auto)
        for target, value in ((app, {"_store": lambda: self.main}),):
            for name, fake in value.items():
                patcher = mock.patch.object(target, name, fake)
                patcher.start()
                self.addCleanup(patcher.stop)
        patcher = mock.patch.object(profile_storage, "open_store", lambda values: self.autos)
        patcher.start()
        self.addCleanup(patcher.stop)

    def list_(self, identity_id=None):
        return self.run_command(app.command_photos, photos_action="list", identity_id=identity_id)

    def export(self, identity_id, out, part=(), unlock=KEY):
        with mock.patch.object(app, "_load_or_create_keyring", return_value=object()), \
                mock.patch.object(app, "_unlock_keyring", return_value=unlock):
            return self.run_command(app.command_photos, photos_action="export", identity_id=identity_id,
                                   output_dir=str(out), part=list(part))

    def test_list_shows_the_parts_and_the_numbered_pictures(self):
        code, text = self.list_("ana-1")
        self.assertEqual(code, 0)
        for wanted in ("Ana Lopez (id ana-1): 3 picture(s) in 2 part(s)", "ear: 2", "ear-1.pgm", "ear-2.pgm", "iris-1.pgm"):
            self.assertIn(wanted, text)

    def test_a_profile_is_found_by_exact_name_in_either_store(self):
        self.assertIn("ear-1.pgm", self.list_("ana lopez")[1])
        self.assertIn("face-1.pgm", self.list_("Profile 1")[1])
        self.assertIn("face-1.pgm", self.list_("auto-1")[1])

    def test_an_unknown_name_and_a_shared_name_are_refused_in_words(self):
        with self.assertRaises(app.AppError) as caught:
            self.list_("nobody")
        self.assertIn("no profile with the id or name 'nobody'", str(caught.exception))
        self.autos.records["auto-2"] = new_record("auto-2", "ANA LOPEZ", "d")
        with self.assertRaises(app.AppError) as caught:
            self.list_("Ana Lopez")
        self.assertIn("ana-1", str(caught.exception))
        self.assertIn("auto-2", str(caught.exception))

    def test_an_id_wins_over_a_name(self):
        self.autos.records["bea-1"] = new_record("bea-1", "Somebody Else", "d")
        self.assertIn("Bea (id bea-1)", self.list_("bea-1")[1])

    def test_a_profile_with_no_pictures_says_so(self):
        self.assertIn("0 picture(s) in 0 part(s)", self.list_("bea-1")[1])

    def test_list_with_no_name_names_the_profiles_that_have_pictures(self):
        _code, text = self.list_()
        self.assertIn("ana-1: Ana Lopez -- 3 picture(s)", text)
        self.assertIn("auto-1: Profile 1 -- 1 picture(s)", text)
        self.assertNotIn("bea-1", text)

    def test_list_with_no_name_and_no_pictures_anywhere(self):
        self.main.records, self.autos.records = {}, {}
        self.assertIn("no profile has pictures.", self.list_()[1])

    def test_export_writes_the_person_folder_the_part_folders_and_the_numbered_files(self):
        out = self.tmp / "out"
        code, text = self.export("ana-1", out)
        self.assertEqual(code, 0)
        self.assertEqual(sorted(str(p.relative_to(out)).replace(os.sep, "/") for p in out.rglob("*") if p.is_file()),
                         ["Ana Lopez/ear/ear-1.pgm", "Ana Lopez/ear/ear-2.pgm", "Ana Lopez/iris/iris-1.pgm"])
        self.assertEqual((out / "Ana Lopez" / "ear" / "ear-2.pgm").read_bytes(), _pgm(2))
        self.assertIn("Wrote 3 picture(s)", text)
        self.assertIn("NOT encrypted", text)

    def test_export_of_an_automatic_profile_and_of_one_part(self):
        out = self.tmp / "auto"
        self.export("Profile 1", out)
        self.assertTrue((out / "Profile 1" / "face" / "face-1.pgm").is_file())
        only = self.tmp / "only"
        self.export("ana-1", only, part=["iris"])
        self.assertEqual([p.name for p in only.rglob("*.pgm")], ["iris-1.pgm"])

    def test_export_refusals_are_plain_errors(self):
        for identity_id, extra, wanted in (("bea-1", {}, "no pictures"), ("ana-1", {"part": ["nose"]}, "'nose'")):
            with self.subTest(identity_id=identity_id):
                with self.assertRaises(app.AppError) as caught:
                    self.export(identity_id, self.tmp / f"x-{identity_id}", **extra)
                self.assertIn(wanted, str(caught.exception))
        taken = self.tmp / "taken"
        (taken / "Ana Lopez").mkdir(parents=True)
        (taken / "Ana Lopez" / "mine.txt").write_text("mine")
        with self.assertRaises(app.AppError) as caught:
            self.export("ana-1", taken)
        self.assertIn("choose another folder", str(caught.exception))

    def test_export_with_the_wrong_key_is_an_error_and_writes_nothing(self):
        out = self.tmp / "wrong"
        with self.assertRaises(app.AppError):
            self.export("ana-1", out, unlock=b"j" * 32)
        self.assertEqual([p for p in out.rglob("*") if p.is_file()] if out.exists() else [], [])

    def test_export_needs_the_keyring_but_list_does_not(self):
        with mock.patch.object(app, "_load_or_create_keyring", side_effect=AssertionError("asked for the keyring")):
            self.list_("ana-1")
            self.list_()

    def test_the_parser_accepts_the_new_commands_and_flags(self):
        parser = app.build_parser()
        args = parser.parse_args(["photos", "list", "ana-1"])
        self.assertEqual((args.photos_action, args.identity_id, args.handler), ("list", "ana-1", app.command_photos))
        self.assertIsNone(parser.parse_args(["photos", "list"]).identity_id)
        args = parser.parse_args(["photos", "export", "ana-1", "out", "--part", "ear", "--part", "iris"])
        self.assertEqual((args.identity_id, args.output_dir, args.part), ("ana-1", "out", ["ear", "iris"]))
        for command in (["enroll", "x", "--label", "X", "--ear", "e.pgm"], ["auto-profiles", "folder"]):
            with self.subTest(command=command[0]):
                plain = parser.parse_args(command)
                self.assertEqual((plain.keep_pictures, plain.no_keep_pictures), (False, False))
                self.assertTrue(parser.parse_args(command + ["--keep-pictures"]).keep_pictures)
                self.assertTrue(parser.parse_args(command + ["--no-keep-pictures"]).no_keep_pictures)
                with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                    parser.parse_args(command + ["--keep-pictures", "--no-keep-pictures"])
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            parser.parse_args(["photos"])


class EnrollKeepsPicturesTests(CommandCase):
    def setUp(self):
        super().setUp()
        self.store = FakeStore()
        self.ears = [str(self.tmp / f"e{i}.pgm") for i in range(2)]
        for i, path in enumerate(self.ears):
            Path(path).write_bytes(_pgm(i))
        self.voice = str(self.tmp / "v.wav")
        Path(self.voice).write_bytes(b"RIFF" + b"\0" * 40)
        for target, name, fake in (
                (app, "_load_or_create_keyring", lambda: object()), (app, "_unlock_keyring", lambda _k: KEY),
                (app, "_store", lambda: self.store),
                (app, "_modality_sources", lambda _args: {"ear": self.ears, "voice": [self.voice]}),
                (app.settings, "REPORT_DIR", self.tmp / "reports"),
                (enrollment, "enroll_identity", lambda identity_id, label, key, sources, **kw:
                 new_record(identity_id, label, "d"))):
            patcher = mock.patch.object(target, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)

    def enroll(self, **overrides):
        fields = dict(identity_id="ana-1", label="Ana Lopez", allow_static=False, allow_low_quality=False,
                      skip_attack_check=False)
        fields.update(overrides)
        return self.run_command(app.command_enroll, **fields)

    def test_enrolling_keeps_no_pictures_until_asked(self):
        code, text = self.enroll()
        self.assertEqual(code, 0)
        self.assertEqual(photo_library.count_pictures(self.store.saved[0]), 0)
        self.assertNotIn("sealed", text)
        self.assertIs(profile_storage.load()["keep_pictures"], False)

    def test_the_flag_keeps_the_pictures_among_the_captures_for_one_enrolment(self):
        code, text = self.enroll(keep_pictures=True)
        self.assertEqual(code, 0)
        record = self.store.saved[0]
        self.assertEqual([(g["part"], g["count"]) for g in photo_library.list_parts(record)], [("ear", 2)])
        self.assertIn("2 picture(s) sealed", text)
        self.assertIs(profile_storage.load()["keep_pictures"], False)           # the setting did not change

    def test_the_setting_keeps_them_until_it_is_turned_off_again(self):
        profile_storage.update(keep_pictures=True)
        self.enroll()
        self.assertEqual(photo_library.count_pictures(self.store.saved[0]), 2)
        profile_storage.update(keep_pictures=False)
        self.store.records.clear()
        self.enroll()
        self.assertEqual(photo_library.count_pictures(self.store.saved[-1]), 0)

    def test_the_no_flag_overrides_the_setting(self):
        profile_storage.update(keep_pictures=True)
        _code, text = self.enroll(no_keep_pictures=True)
        self.assertEqual(photo_library.count_pictures(self.store.saved[0]), 0)
        self.assertNotIn("sealed", text)

    def test_a_picture_that_cannot_be_kept_is_said_so_and_the_enrolment_still_happens(self):
        with mock.patch.object(photo_library, "MAX_PICTURE_BYTES", 10):
            code, text = self.enroll(keep_pictures=True)
        self.assertEqual(code, 0)
        self.assertEqual(text.count("picture not kept"), 2)
        self.assertEqual(len(self.store.saved), 1)

    def test_the_original_files_are_left_alone(self):
        before = [Path(p).read_bytes() for p in self.ears]
        self.enroll(keep_pictures=True)
        self.assertEqual([Path(p).read_bytes() for p in self.ears], before)
        self.assertTrue(all(Path(p).exists() for p in self.ears))

    def test_the_setting_file_records_a_change(self):
        profile_storage.update(keep_pictures=True)
        self.assertIs(json.loads(Path(os.environ["BRISART_AUTO_PROFILES_SETTINGS"]).read_text())["keep_pictures"], True)
        self.assertIs(profile_storage.load()["keep_pictures"], True)


if __name__ == "__main__":
    unittest.main()
