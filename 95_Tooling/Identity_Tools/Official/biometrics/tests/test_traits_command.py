"""
File: biometrics/tests/test_traits_command.py

Purpose
-------
Tests for the ``traits`` commands in biometrics/app.py: ``calibrate`` saves the camera's
height, tilt and field of view only when all three are given and in range, says what height
needs, and ``--clear`` forgets them; ``read on|off`` switches the setting; ``show`` prints what
the camera has seen of a profile found by id or name, with a weight guess and its basis; ``tell``
records a true weight, height or trait (sealed on the profile), refuses a bad value and says
nothing is changed, removes what it is told to forget and needs something to say; ``learn`` reports
how many profiles have been told a weight, fits the model from eight or more and reports the
camera's height correction; ``calibrate`` and ``read`` do not ask for the passphrase and the others do;
the parser accepts every form.

Contains 20 test case(s) across 3 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app (command_traits, build_parser), biometrics.engine.trait_history, profile_storage,
  appearance, attachments
- biometrics.identity.identity_record, identity_store
Standard library: argparse, contextlib, hashlib, io, os, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
- The keyring, the stores and the sealing are stood in for (the real need 97_Encryption); the settings
  file is a temporary one.

Edge cases
----------
- ``learn`` with a damaged history among the profiles skips it and counts the rest.

Known limitations
-----------------
- This proves the command wiring and messages, not the real sealing or a real keyring; the model's own
  behaviour is test_trait_history.py's concern.

Examples
--------
::

    python -m unittest biometrics.tests.test_traits_command -v
"""

import argparse
import contextlib
import hashlib
import io
import os
import tempfile
import unittest
from unittest import mock

from biometrics import app
from biometrics.engine import appearance, attachments, profile_storage, trait_history
from biometrics.identity.identity_record import new_record
from biometrics.identity.identity_store import IdentityStoreError

KEY = b"k" * 32
T0 = 1798800000


def _attach(record, filename, data, master_key):
    updated = dict(record)
    updated["attachments"] = dict(record.get("attachments", {}))
    updated["attachments"][filename] = {"payload": {"d": bytes(data).hex(), "k": master_key.hex()},
                                        "original_size_bytes": len(data), "sha256": hashlib.sha256(bytes(data)).hexdigest()}
    return updated


def _extract(record, filename, master_key):
    entry = (record.get("attachments") or {}).get(filename)
    if entry is None or entry["payload"]["k"] != master_key.hex():
        raise attachments.AttachmentError("failed to authenticate.")
    return bytes.fromhex(entry["payload"]["d"])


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

    def save(self, record):
        self.saved.append(record)
        self.records[record["identity_id"]] = record


def reading(value, confidence=0.8, **detail):
    return {"value": value, "confidence": confidence, "detail": detail}


def seen(record, height=176.0, width=2.4, eye="brown", count=4):
    doc = trait_history.new_doc()
    for i in range(count):
        doc = trait_history.observe(doc, {"eye_colour": reading(eye), "height_cm": reading(height, 0.7, sd=4.0),
                                          "face_width_ratio": reading(width, 0.4)}, clock=lambda i=i: T0 + i)
    return trait_history.save(record, doc, KEY)


class CommandCase(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.dict(os.environ, {"BRISART_AUTO_PROFILES_SETTINGS": os.path.join(tmp.name, "s.json")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_command(self, **fields):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = app.command_traits(argparse.Namespace(**fields))
        return code, out.getvalue()


class SettingsCommandTests(CommandCase):
    def calibrate(self, **values):
        fields = dict(traits_action="calibrate", camera_height_cm=None, pitch_deg=None, vfov_deg=None, clear=False)
        fields.update(values)
        return self.run_command(**fields)

    def test_all_three_numbers_are_saved_and_what_height_needs_is_said(self):
        with mock.patch.object(app, "_load_or_create_keyring", side_effect=AssertionError("asked for the keyring")):
            code, text = self.calibrate(camera_height_cm=150.0, pitch_deg=8.0, vfov_deg=50.0)
        self.assertEqual(code, 0)
        self.assertEqual(profile_storage.calibration(profile_storage.load()),
                         {"camera_height_cm": 150.0, "camera_pitch_deg": 8.0, "camera_vfov_deg": 50.0})
        self.assertIn("150 cm above the floor", text)
        self.assertIn("at least 24", text)

    def test_a_missing_or_out_of_range_number_is_refused_and_nothing_is_saved(self):
        for values in ({"camera_height_cm": 150.0}, {"camera_height_cm": 150.0, "pitch_deg": 8.0},
                       {"camera_height_cm": 5.0, "pitch_deg": 8.0, "vfov_deg": 50.0},
                       {"camera_height_cm": 150.0, "pitch_deg": 90.0, "vfov_deg": 50.0},
                       {"camera_height_cm": 150.0, "pitch_deg": 8.0, "vfov_deg": 5.0}):
            with self.subTest(values=values):
                with self.assertRaises(app.AppError) as caught:
                    self.calibrate(**values)
                self.assertRegex(str(caught.exception), "give all of|must be between")      # the command's own message
                self.assertIsNone(profile_storage.calibration(profile_storage.load()))

    def test_clear_forgets_the_calibration(self):
        self.calibrate(camera_height_cm=150.0, pitch_deg=8.0, vfov_deg=50.0)
        code, text = self.calibrate(clear=True)
        self.assertEqual(code, 0)
        self.assertIsNone(profile_storage.calibration(profile_storage.load()))
        self.assertIn("not be measured", text)

    def test_read_switches_the_setting_without_the_passphrase(self):
        with mock.patch.object(app, "_load_or_create_keyring", side_effect=AssertionError("asked for the keyring")):
            _c, text = self.run_command(traits_action="read", state="on")
            self.assertIs(profile_storage.load()["read_traits"], True)
            self.assertIn("will read and keep", text)
            _c, text = self.run_command(traits_action="read", state="off")
        self.assertIs(profile_storage.load()["read_traits"], False)
        self.assertIn("will not read", text)

    def test_the_setting_is_off_until_it_is_turned_on(self):
        self.assertIs(profile_storage.load()["read_traits"], False)


class ProfileCommandTests(CommandCase):
    def setUp(self):
        super().setUp()
        self.ana = seen(new_record("ana-1", "Ana Lopez", "d"))
        self.bea = new_record("bea-1", "Bea Ruiz", "d")
        self.main, self.autos = FakeStore(self.ana, self.bea), FakeStore()
        for target, name, fake in ((app, "_store", lambda: self.main), (app, "_load_or_create_keyring", lambda: object()),
                                   (app, "_unlock_keyring", lambda _k: KEY),
                                   (profile_storage, "open_store", lambda values: self.autos)):
            patcher = mock.patch.object(target, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)

    def tell(self, identity_id="ana-1", **more):
        fields = dict(traits_action="tell", identity_id=identity_id, weight_kg=None, height_cm=None, trait=[], forget=[])
        fields.update(more)
        return self.run_command(**fields)

    def test_show_lists_what_the_camera_saw_with_a_weight_guess_and_its_basis(self):
        _c, text = self.run_command(traits_action="show", identity_id="Ana Lopez")
        for wanted in ("Ana Lopez (id ana-1)", "4 observation(s)", "eye_colour: brown", "height_cm: 176.0", "weight guess: about",
                       "population guess"):
            self.assertIn(wanted, text)

    def test_show_for_a_profile_with_no_history_says_so(self):
        _c, text = self.run_command(traits_action="show", identity_id="bea-1")
        self.assertIn("0 observation(s)", text)

    def test_show_finds_an_automatic_profile_and_refuses_an_unknown_name(self):
        self.autos.save(new_record("auto-0001", "Profile 1", "d"))
        self.assertIn("Profile 1 (id auto-0001)", self.run_command(traits_action="show", identity_id="auto-0001")[1])
        with self.assertRaises(app.AppError):
            self.run_command(traits_action="show", identity_id="nobody")

    def test_tell_seals_a_true_weight_height_and_trait_on_the_profile(self):
        code, text = self.tell(weight_kg=81.5, height_cm=177.0, trait=["eye_colour=hazel"])
        self.assertEqual(code, 0)
        doc = trait_history.load(self.main.saved[-1], KEY)
        self.assertEqual(doc["known"], {"weight_kg": 81.5, "height_cm": 177.0, "eye_colour": "hazel"})
        self.assertEqual(len(doc["observations"]), 4)                              # what was seen is kept
        self.assertIn("weight_kg=81.5", text)

    def test_a_weight_that_was_told_is_not_guessed_again(self):
        self.tell(weight_kg=81.5)
        _c, text = self.run_command(traits_action="show", identity_id="ana-1")
        self.assertIn("weight: 81.5 kg (told)", text)
        self.assertNotIn("weight guess", text)

    def test_forget_removes_what_was_told(self):
        self.tell(weight_kg=81.5, height_cm=177.0)
        self.tell(forget=["weight_kg"])
        self.assertEqual(trait_history.load(self.main.saved[-1], KEY)["known"], {"height_cm": 177.0})

    def test_a_bad_value_changes_nothing_and_says_why(self):
        for more in ({"weight_kg": 5.0}, {"height_cm": 900.0}, {"trait": ["eye_colour=purple"]}, {"trait": ["shoe_size=42"]}):
            with self.subTest(more=more):
                with self.assertRaises(app.AppError):
                    self.tell(**more)
        self.assertEqual(self.main.saved, [])

    def test_saying_nothing_is_refused(self):
        with self.assertRaises(app.AppError) as caught:
            self.tell()
        self.assertIn("say something", str(caught.exception))

    def labelled(self, count):
        for i in range(count):
            record = seen(new_record(f"p{i}", f"P{i}", "d"), height=158.0 + 3 * i + 2.5, width=2.2 + 0.03 * i)
            doc = trait_history.set_known(trait_history.load(record, KEY), weight_kg=55.0 + 2.5 * i, height_cm=158.0 + 3 * i)
            self.main.save(trait_history.save(record, doc, KEY))

    def test_learn_reports_the_profiles_and_that_no_model_can_be_fitted_yet(self):
        _c, text = self.run_command(traits_action="learn")
        self.assertIn("2 profile(s), 1 with observations, 0 told a weight", text)
        self.assertIn("no weight model yet", text)
        self.assertIn(f"{trait_history.MIN_LABELLED} profiles need a known weight", text)

    def test_learn_fits_the_model_and_the_cameras_height_correction(self):
        self.labelled(10)
        _c, text = self.run_command(traits_action="learn")
        self.assertIn("10 told a weight", text)
        self.assertIn("weight model fitted on 10 profile(s)", text)
        self.assertIn("reads height +2.5 cm off on 10 profile(s)", text)

    def test_show_uses_the_fitted_model_once_there_is_one(self):
        self.labelled(10)
        _c, text = self.run_command(traits_action="show", identity_id="ana-1")
        self.assertIn("fitted on 10 profiles", text)

    def test_a_damaged_history_is_skipped_by_learn(self):
        self.main.save(_attach(new_record("bad-1", "Bad", "d"), trait_history.ATTACHMENT, b"{broken", KEY))
        _c, text = self.run_command(traits_action="learn")
        self.assertIn("2 profile(s)", text)                                       # ana and bea; the damaged one is not counted

    def test_the_profile_commands_ask_for_the_passphrase(self):
        asked = []
        with mock.patch.object(app, "_unlock_keyring", side_effect=lambda _k: asked.append(1) or KEY):
            for fields in (dict(traits_action="learn"), dict(traits_action="show", identity_id="ana-1")):
                self.run_command(**fields)
        self.assertEqual(len(asked), 2)


class ParserTests(unittest.TestCase):
    def test_every_form_is_accepted(self):
        parser = app.build_parser()
        args = parser.parse_args(["traits", "calibrate", "--camera-height-cm", "150", "--pitch-deg", "8", "--vfov-deg", "50"])
        self.assertEqual((args.camera_height_cm, args.pitch_deg, args.vfov_deg, args.handler), (150.0, 8.0, 50.0, app.command_traits))
        self.assertTrue(parser.parse_args(["traits", "calibrate", "--clear"]).clear)
        self.assertEqual(parser.parse_args(["traits", "read", "on"]).state, "on")
        self.assertEqual(parser.parse_args(["traits", "show", "Ana"]).identity_id, "Ana")
        tell = parser.parse_args(["traits", "tell", "Ana", "--weight-kg", "70", "--trait", "eye_colour=brown", "--trait",
                                  "hair_length=long", "--forget", "height_cm"])
        self.assertEqual((tell.weight_kg, tell.trait, tell.forget), (70.0, ["eye_colour=brown", "hair_length=long"], ["height_cm"]))
        self.assertEqual(parser.parse_args(["traits", "learn"]).traits_action, "learn")

    def test_an_unknown_action_or_state_is_refused(self):
        parser = app.build_parser()
        for bad in (["traits"], ["traits", "read", "maybe"], ["traits", "guess"]):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                    parser.parse_args(bad)


if __name__ == "__main__":
    unittest.main()
