"""
File: biometrics/tests/test_typing_command.py

Purpose
-------
Tests for the ``typing`` commands in biometrics/app.py: ``learn`` adds a ``key,down_ms,up_ms`` recording to a profile (found by id or name)
and seals it, says how many keystrokes it now has and how many more it needs, refuses a recording with too few usable keystrokes, a missing
file, a file over the size limit and a file with nothing in it, and notes the lines it skipped; ``show`` says how much typing a profile has;
``identify`` reads a recording and names the profile it fits (or "not like any profile" or "unsure"), says when there is not enough to
answer, and leaves out a profile whose typing cannot be read; all three ask for the passphrase; and the parser accepts every form.

Contains 15 test case(s) across 2 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.app (command_typing, build_parser), biometrics.engine.typing_profile, attachments,
profile_storage; biometrics.identity.identity_record, identity_store.
Standard library: argparse, contextlib, hashlib, io, os, random, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
- The keyring, the stores and the sealing are stood in for (the real need 97_Encryption). Typing is simulated: each typist has their own
  speed, hold time, per-key and per-pair habits; the recordings are written to temporary files.

Edge cases
----------
- An automatic profile (the second store) is found and recognised as well as an enrolled one.

Known limitations
-----------------
- This proves the command wiring and messages on simulated typists, not the real sealing or a real keyboard (KI-068).

Examples
--------
::

    python -m unittest biometrics.tests.test_typing_command -v
"""

import argparse
import contextlib
import hashlib
import io
import os
import random
import tempfile
import unittest
from unittest import mock

from biometrics import app
from biometrics.engine import attachments, typing_profile as tp
from biometrics.identity.identity_record import new_record
from biometrics.identity.identity_store import IdentityStoreError
from biometrics.tests.test_typing_profile import type_text, typist

KEY = b"k" * 32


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


def write_recording(path, events):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("key,down_ms,up_ms\n")
        for key, down, up in events:
            handle.write(f"{key},{down:.1f},{up:.1f}\n")


class TypingCase(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        rng = random.Random(21)
        self.typists = [typist(rng) for _ in range(3)]
        self.strangers = [typist(rng) for _ in range(3)]
        self.ana, self.bea = new_record("ana-1", "Ana Lopez", "d"), new_record("bea-1", "Bea Ruiz", "d")
        self.main, self.autos = FakeStore(self.ana, self.bea), FakeStore()
        from biometrics.engine import profile_storage
        for target, name, fake in ((app, "_store", lambda: self.main), (app, "_load_or_create_keyring", lambda: object()),
                                   (app, "_unlock_keyring", lambda _k: KEY), (profile_storage, "open_store", lambda values: self.autos)):
            patcher = mock.patch.object(target, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)

    def recording(self, who, keys, seed, name=None, day=0.0):
        path = os.path.join(self.dir, name or f"rec-{who}-{seed}.csv")
        write_recording(path, type_text(self.typists[who] if who < 3 else self.strangers[who - 3], random.Random(seed), keys, day=day))
        return path

    def run_command(self, **fields):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = app.command_typing(argparse.Namespace(**fields))
        return code, out.getvalue()

    def learn(self, identity_id, path):
        return self.run_command(typing_action="learn", identity_id=identity_id, file=path)

    def teach(self, identity_id, who, keys=1200):
        self.learn(identity_id, self.recording(who, keys, 100 + who))


class LearnShowIdentifyTests(TypingCase):
    def test_learn_seals_the_recording_on_the_profile_and_says_how_much_more_it_needs(self):
        code, text = self.learn("ana-1", self.recording(0, 150, 1))
        self.assertEqual(code, 0)
        doc = tp.load(self.main.saved[-1], KEY)
        self.assertGreater(doc["keys"], 100)
        self.assertIn("learned", text)
        self.assertIn("more before it can be recognised", text)
        _c, more = self.learn("ana-1", self.recording(0, 400, 2))
        self.assertGreaterEqual(tp.load(self.main.saved[-1], KEY)["keys"], tp.IDENTIFY_KEYS)
        self.assertNotIn("more before", more)

    def test_a_profile_is_found_by_its_name_and_an_automatic_profile_by_its_id(self):
        self.learn("Bea Ruiz", self.recording(1, 200, 3))
        self.assertEqual(self.main.saved[-1]["identity_id"], "bea-1")
        self.autos.save(new_record("auto-0001", "Profile 1", "d"))
        self.learn("auto-0001", self.recording(2, 200, 4))
        self.assertEqual(self.autos.saved[-1]["identity_id"], "auto-0001")

    def test_learning_never_stores_what_was_typed_only_statistics(self):
        self.learn("ana-1", self.recording(0, 300, 5))
        sealed = attachments.extract_attachment_bytes(self.main.saved[-1], tp.ATTACHMENT, KEY).decode("utf-8")
        self.assertEqual(set(__import__("json").loads(sealed)), {"format", "features", "keys", "stretches", "updated"})
        self.assertNotIn("down_ms", sealed)

    def test_a_recording_with_too_few_usable_keystrokes_is_refused_and_nothing_is_saved(self):
        with self.assertRaises(app.AppError) as caught:
            self.learn("ana-1", self.recording(0, 20, 6))
        self.assertIn("at least", str(caught.exception))
        self.assertEqual(self.main.saved, [])

    def test_a_missing_file_an_oversized_file_and_an_empty_one_are_refused(self):
        with self.assertRaises(app.AppError) as caught:
            self.learn("ana-1", os.path.join(self.dir, "nope.csv"))
        self.assertIn("no such file", str(caught.exception))
        big = os.path.join(self.dir, "big.csv")
        with open(big, "w", encoding="utf-8") as handle:
            handle.write("key,down_ms,up_ms\n" + "a,1,2\n" * (tp.MAX_FILE_BYTES // 6 + 10))
        with self.assertRaises(app.AppError) as caught:
            self.learn("ana-1", big)
        self.assertIn("larger than", str(caught.exception))
        empty = os.path.join(self.dir, "empty.csv")
        open(empty, "w", encoding="utf-8").close()
        with self.assertRaises(app.AppError):
            self.learn("ana-1", empty)
        self.assertEqual(self.main.saved, [])

    def test_lines_that_could_not_be_read_are_noted_and_the_rest_are_used(self):
        path = self.recording(0, 200, 7)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write("a,notanumber,5\nb,10\n# a comment\n\n")
        _code, text = self.learn("ana-1", path)
        self.assertIn("note:", text)
        self.assertIn("learned", text)

    def test_an_unknown_profile_is_refused_before_anything_is_read(self):
        with self.assertRaises(app.AppError):
            self.learn("nobody", self.recording(0, 100, 8))

    def test_show_says_how_much_typing_a_profile_has_learned(self):
        _c, text = self.run_command(typing_action="show", identity_id="ana-1")
        self.assertIn("Ana Lopez (id ana-1)", text)
        self.assertIn("more needed", text)
        self.teach("ana-1", 0)
        _c, text = self.run_command(typing_action="show", identity_id="Ana Lopez")
        self.assertIn("ready to recognise", text)
        self.assertIn("typical gap between keys", text)

    def test_identify_names_the_profile_a_recording_fits_among_several(self):
        for who, identity_id in ((0, "ana-1"), (1, "bea-1")):
            self.teach(identity_id, who)
        self.autos.save(self.learned_profile("auto-0001", 2))
        for who, name in ((0, "Ana Lopez"), (1, "Bea Ruiz"), (2, "Profile 3")):
            _code, text = self.run_command(typing_action="identify", file=self.recording(who, 500, 500 + who, day=0.02))
            with self.subTest(who=who):
                self.assertIn("3 profile(s) can be recognised", text)
                self.assertIn(f"Probably {name}", text)

    def learned_profile(self, identity_id, who):
        doc = tp.learn(tp.new_doc(), tp.summarise(type_text(self.typists[who], random.Random(900 + who), 1200)))
        return tp.save(new_record(identity_id, "Profile 3", "d"), doc, KEY)

    def test_a_stranger_is_not_named(self):
        for who, identity_id in ((0, "ana-1"), (1, "bea-1")):
            self.teach(identity_id, who)
        named = 0
        for stranger in (3, 4, 5):
            _code, text = self.run_command(typing_action="identify", file=self.recording(stranger, 500, 600 + stranger, day=0.02))
            named += "Probably" in text
        self.assertLessEqual(named, 1)

    def test_too_little_typing_or_no_profile_to_compare_with_says_not_enough_yet(self):
        _code, text = self.run_command(typing_action="identify", file=self.recording(0, 400, 9))
        self.assertIn("0 profile(s) can be recognised", text)
        self.assertIn("not enough yet", text)
        self.teach("ana-1", 0)
        short = os.path.join(self.dir, "short.csv")
        write_recording(short, type_text(self.typists[0], random.Random(10), 30)[:tp.MIN_KEYS - 10])
        _code, text = self.run_command(typing_action="identify", file=short)
        self.assertIn("not enough yet", text)

    def test_a_profile_whose_typing_cannot_be_read_is_left_out_of_the_comparison(self):
        self.teach("ana-1", 0)
        self.main.save(attachments.attach_bytes(new_record("bad-1", "Bad", "d"), tp.ATTACHMENT, b"{broken", KEY))
        _code, text = self.run_command(typing_action="identify", file=self.recording(0, 500, 11, day=0.02))
        self.assertIn("1 profile(s) can be recognised", text)
        self.assertNotIn("Bad", text)

    def test_every_typing_command_asks_for_the_passphrase(self):
        asked = []
        with mock.patch.object(app, "_unlock_keyring", side_effect=lambda _k: asked.append(1) or KEY):
            self.run_command(typing_action="show", identity_id="ana-1")
            self.run_command(typing_action="identify", file=self.recording(0, 100, 12))
            self.learn("ana-1", self.recording(0, 100, 13))
        self.assertEqual(len(asked), 3)


class ParserTests(unittest.TestCase):
    def test_every_form_is_accepted(self):
        parser = app.build_parser()
        learn = parser.parse_args(["typing", "learn", "Ana", "rec.csv"])
        self.assertEqual((learn.typing_action, learn.identity_id, learn.file, learn.handler), ("learn", "Ana", "rec.csv", app.command_typing))
        self.assertEqual(parser.parse_args(["typing", "identify", "rec.csv"]).file, "rec.csv")
        self.assertEqual(parser.parse_args(["typing", "show", "Ana"]).identity_id, "Ana")

    def test_an_unknown_action_or_a_missing_argument_is_refused(self):
        parser = app.build_parser()
        for bad in (["typing"], ["typing", "guess"], ["typing", "learn", "Ana"], ["typing", "identify"], ["typing", "show"]):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                    parser.parse_args(bad)


if __name__ == "__main__":
    unittest.main()
