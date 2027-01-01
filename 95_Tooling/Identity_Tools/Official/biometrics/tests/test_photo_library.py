"""
File: biometrics/tests/test_photo_library.py

Purpose
-------
Tests for biometrics/engine/photo_library.py: names are read and made as the
library defines them; pictures are numbered per part in the order taken
(ear-1, ear-2, ...) whatever order they were kept in; the same picture is not
kept twice; a part keeps its newest PHOTOS_PER_PART; an oversized picture, a
non-picture and a profile over its byte limit are refused; files that are not
pictures are skipped and problems are reported in words; a merge of two
profiles keeps every picture and puts them in time order; an export writes
exactly <profile name>/<part>/<part>-<n>.<ext>, refuses a folder that is not
empty, cannot escape its folder, and writes nothing else; a preview is a
smaller grey picture; the rows a window shows come out parents first and read
back as a part or a picture; and auto_profiles.apply() and
profile_storage.apply_sync() keep the photos they file only when asked (the
setting is off by default), never for a paused profile, and never twice.

Contains 62 test case(s) across 9 TestCase classes (LibraryCase is their base
and holds none); two skip without 97_Encryption.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.photo_library, attachments, enrollment (merge_identities),
  auto_profiles (apply), profile_storage (keep_pictures, apply_sync)
- biometrics.codecs.pgm, image_loader
- biometrics.identity.identity_record
- crypto.encryption (status, for the real-sealing class)
Standard library: hashlib, os, secrets, stat, tempfile, unittest, unittest.mock,
pathlib.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- A stand-in for the sealing layer (FakeSealing): it keeps the bytes in the
  record's attachment entry, bound to the profile id and the attachment name
  as the real context binding is, so a picture cannot be opened under another
  name, profile or key. The real sealing needs 97_Encryption.
- A fixed clock, so names and order are exact.
- RealSealingTests uses the real sealing and is skipped when the linked
  encryption library is not present.

Edge cases
----------
- Pictures kept out of time order come back in time order.
- A camera picture from before 1.55.0 (``live-<part>-NN.pgm``) is listed
  before the newer ones; an attachment that is not a picture is never listed.
- Export names that would be unusable or unsafe (a device name, a slash, an
  empty name) are turned into folder names that are not.

Known limitations
-----------------
- Everything outside RealSealingTests runs against the stand-in, not BSR2;
  that the sealed bytes are encrypted is test_attachments.py's and
  RealSealingTests' concern, not this file's.
- The desktop window that shows the library
  (gui/widgets/photo_library_window.py) has no test: it needs a display.

Examples
--------
::

    python -m unittest biometrics.tests.test_photo_library -v
"""

import hashlib
import os
import secrets
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics.codecs import image_loader, pgm
from biometrics.engine import attachments, enrollment, photo_library
from biometrics.identity import identity_record
from biometrics.identity.identity_record import new_record
from crypto import encryption

KEY = b"k" * 32
T0 = 1798800000.0            # 2027-01-01 10:40:00 UTC


def _pgm(seed: int, width: int = 16, height: int = 12) -> bytes:
    return pgm.encode(width, height, bytes((seed * 7 + x * 3 + y) % 256 for y in range(height) for x in range(width)))


class FakeSealing:
    """Stands in for attach_bytes() and extract_attachment_bytes()."""

    def attach(self, record, filename, data, master_key):
        identity_record._validate_attachment_filename(filename)
        updated = dict(record)
        updated["attachments"] = dict(record.get("attachments", {}))
        updated["attachments"][filename] = {
            "payload": {"fake": bytes(data).hex(), "for": record["identity_id"], "name": filename, "key": master_key.hex()},
            "original_size_bytes": len(data), "sha256": hashlib.sha256(bytes(data)).hexdigest()}
        return updated

    def extract(self, record, filename, master_key):
        entry = record.get("attachments", {}).get(filename)
        if entry is None:
            raise attachments.AttachmentError(f"no attachment named {filename!r}.")
        payload = entry["payload"]
        if (payload["for"], payload["name"], payload["key"]) != (record["identity_id"], filename, master_key.hex()):
            raise attachments.AttachmentError(f"attachment {filename!r} failed to authenticate.")
        return bytes.fromhex(payload["fake"])


class LibraryCase(unittest.TestCase):
    def setUp(self):
        self.sealing = FakeSealing()
        for name, fake in (("attach_bytes", self.sealing.attach), ("extract_attachment_bytes", self.sealing.extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.record = new_record("ana-1", "Ana Lopez", "device-binding-placeholder")

    def keep(self, part, seed, at=T0, record=None):
        record, kept = photo_library.keep_picture(record or self.record, part, _pgm(seed), KEY, clock=lambda: at)
        self.record = record
        return kept

    def labels(self, part):
        return [p["label"] for g in photo_library.list_parts(self.record) if g["part"] == part for p in g["pictures"]]


class NameTests(LibraryCase):
    def test_a_new_picture_name_is_read_back(self):
        info = photo_library.parse_name("pic-ear-20270101-104000-2.pgm")
        self.assertEqual((info["part"], info["ext"], info["group"], info["taken"]),
                         ("ear", "pgm", 1, "2027-01-01 10:40:00 UTC"))

    def test_a_camera_picture_from_before_1_55_0_is_read_back(self):
        info = photo_library.parse_name("live-left_eyebrow-07.pgm")
        self.assertEqual((info["part"], info["group"], info["key"], info["taken"]),
                         ("left_eyebrow", 0, (7,), ""))

    def test_a_merge_prefix_is_ignored_however_many_times(self):
        for name in ("merged-pic-ear-20270101-104000-1.pgm", "merged-merged-live-face-03.pgm"):
            with self.subTest(name=name):
                self.assertIsNotNone(photo_library.parse_name(name))

    def test_other_attachments_are_not_pictures(self):
        for name in ("notes.txt", "bundle.manifest", "bundle.chunk1", "pic-ear.pgm", "live-face.pgm",
                     "pic-ear-2027-1-1.pgm", "pic-ear-20270101-104000-1.exe", "pic-ear-20270101-104000-1.bat",
                     "live-ear-01.exe", "pic--20270101-104000-1.pgm",
                     "", None, 7):
            with self.subTest(name=name):
                self.assertIsNone(photo_library.parse_name(name))

    def test_a_part_name_is_reduced_to_letters_digits_and_underscores(self):
        cases = {"ear": "ear", "palm vein": "palm_vein", "left-eye": "left_eye", "  iris!! ": "iris",
                 "a/b\\c": "a_b_c", "x" * 99: "x" * 40}
        for given, wanted in cases.items():
            with self.subTest(given=given):
                self.assertEqual(photo_library._part_name(given), wanted)
        for bad in ("", "  ", "!!!", "---", None, 5):
            with self.subTest(bad=bad):
                with self.assertRaises(photo_library.PhotoLibraryError):
                    photo_library._part_name(bad)


class KeepTests(LibraryCase):
    def test_a_kept_picture_is_named_by_part_and_time_and_numbered_from_one(self):
        self.assertTrue(self.keep("ear", 1))
        self.assertEqual(list(self.record["attachments"]), ["pic-ear-20270101-104000-1.pgm"])
        self.assertEqual(self.labels("ear"), ["ear-1.pgm"])

    def test_pictures_of_one_second_get_a_counter_and_keep_their_order(self):
        for seed in (1, 2, 3):
            self.keep("ear", seed)
        self.assertEqual(list(self.record["attachments"]),
                         [f"pic-ear-20270101-104000-{k}.pgm" for k in (1, 2, 3)])
        self.assertEqual(self.labels("ear"), ["ear-1.pgm", "ear-2.pgm", "ear-3.pgm"])

    def test_pictures_come_back_in_the_order_taken_whatever_order_they_were_kept(self):
        self.keep("ear", 1, at=T0 + 60)
        self.keep("ear", 2, at=T0)
        self.keep("ear", 3, at=T0 + 30)
        taken = [p["taken"] for g in photo_library.list_parts(self.record) for p in g["pictures"]]
        self.assertEqual(taken, sorted(taken))
        self.assertEqual(taken[0], "2027-01-01 10:40:00 UTC")
        first = photo_library.find_picture(self.record, "ear", 1)
        self.assertEqual(photo_library.open_picture(self.record, first, KEY), _pgm(2))

    def test_each_part_is_numbered_on_its_own(self):
        self.keep("ear", 1)
        self.keep("iris", 2)
        self.keep("ear", 3, at=T0 + 1)
        self.assertEqual(self.labels("ear"), ["ear-1.pgm", "ear-2.pgm"])
        self.assertEqual(self.labels("iris"), ["iris-1.pgm"])
        self.assertEqual([g["part"] for g in photo_library.list_parts(self.record)], ["ear", "iris"])

    def test_the_same_picture_is_not_kept_twice_for_a_part(self):
        self.assertTrue(self.keep("ear", 1))
        before = self.record
        self.assertFalse(self.keep("ear", 1, at=T0 + 5))
        self.assertIs(self.record, before)
        self.assertTrue(self.keep("iris", 1))                      # another part may hold it

    def test_a_part_keeps_only_its_newest_pictures(self):
        for seed in range(photo_library.PHOTOS_PER_PART + 5):
            self.keep("ear", seed, at=T0 + seed)
        group = photo_library.list_parts(self.record)[0]
        self.assertEqual(group["count"], photo_library.PHOTOS_PER_PART)
        oldest = photo_library.open_picture(self.record, group["pictures"][0]["name"], KEY)
        self.assertEqual(oldest, _pgm(5))                          # pictures 0 to 4 were dropped
        self.assertEqual(group["pictures"][-1]["number"], photo_library.PHOTOS_PER_PART)

    def test_the_sealed_bytes_are_the_original_bytes(self):
        data = _pgm(9)
        self.record, _ = photo_library.keep_picture(self.record, "ear", data, KEY, clock=lambda: T0)
        name = photo_library.find_picture(self.record, "ear", 1)
        self.assertEqual(photo_library.open_picture(self.record, name, KEY), data)

    def test_a_picture_is_stored_under_its_real_format(self):
        png = self.tmp / "p.png"
        image_loader.save_image(png, 8, 8, bytes(range(64)))
        cases = {"pgm": _pgm(1), "png": png.read_bytes(), "jpg": b"\xff\xd8\xff\xe0" + b"x" * 20,
                 "bmp": b"BM" + b"\0" * 30, "tif": b"II*\0" + b"\0" * 20, "ppm": b"P6\n1 1\n255\n\0\0\0",
                 "pbm": b"P4\n1 1\n\x80"}
        for ext, data in cases.items():
            with self.subTest(ext=ext):
                record, _ = photo_library.keep_picture(new_record("x", "X", "d"), "p", data, KEY, clock=lambda: T0)
                self.assertTrue(next(iter(record["attachments"])).endswith("." + ext))

    def test_things_that_are_not_pictures_are_refused(self):
        for bad in (b"", b"hello", b"RIFF....WAVE", b"key,down_ms\n1,2\n", "text", None, 5):
            with self.subTest(bad=bad):
                with self.assertRaises(photo_library.PhotoLibraryError):
                    photo_library.keep_picture(self.record, "ear", bad, KEY)
        self.assertEqual(self.record["attachments"], {})

    def test_an_oversized_picture_is_refused(self):
        with mock.patch.object(photo_library, "MAX_PICTURE_BYTES", 100):
            with self.assertRaises(photo_library.PhotoLibraryError) as caught:
                photo_library.keep_picture(self.record, "ear", _pgm(1), KEY)
        self.assertIn("limit", str(caught.exception))

    def test_a_profile_cannot_pass_its_byte_limit(self):
        size = len(_pgm(1))
        with mock.patch.object(photo_library, "MAX_LIBRARY_BYTES", size * 2 + 10):
            self.keep("ear", 1)
            self.keep("ear", 2, at=T0 + 1)
            with self.assertRaises(photo_library.PhotoLibraryError):
                self.keep("ear", 3, at=T0 + 2)
        self.assertEqual(photo_library.count_pictures(self.record), 2)

    def test_dropping_the_oldest_of_a_full_part_makes_room_under_the_byte_limit(self):
        size = len(_pgm(1))
        with mock.patch.object(photo_library, "PHOTOS_PER_PART", 2), \
                mock.patch.object(photo_library, "MAX_LIBRARY_BYTES", size * 2 + 10):
            for seed in (1, 2, 3):
                self.keep("ear", seed, at=T0 + seed)
        self.assertEqual(photo_library.count_pictures(self.record), 2)

    def test_a_failed_sealing_is_reported_as_a_library_error(self):
        with mock.patch.object(attachments, "attach_bytes", side_effect=attachments.AttachmentError("boom")):
            with self.assertRaises(photo_library.PhotoLibraryError):
                photo_library.keep_picture(self.record, "ear", _pgm(1), KEY)

    def test_keeping_does_not_change_the_record_it_was_given(self):
        original = dict(self.record, attachments=dict(self.record["attachments"]))
        photo_library.keep_picture(self.record, "ear", _pgm(1), KEY, clock=lambda: T0)
        self.assertEqual(self.record, original)


class FilesAndListingTests(LibraryCase):
    def write(self, name, data):
        path = self.tmp / name
        path.write_bytes(data)
        return str(path)

    def test_files_are_kept_and_others_skipped_without_a_note(self):
        paths = [self.write("a.pgm", _pgm(1)), self.write("b.wav", b"RIFF" + b"\0" * 40),
                 self.write("c.csv", b"a,b\n1,2\n"), self.write("d.pgm", _pgm(2))]
        self.record, kept, notes = photo_library.keep_files(self.record, "ear", paths, KEY, clock=lambda: T0)
        self.assertEqual((kept, notes), (2, []))
        self.assertEqual(self.labels("ear"), ["ear-1.pgm", "ear-2.pgm"])

    def test_a_single_path_is_as_good_as_a_list(self):
        self.record, kept, _ = photo_library.keep_files(self.record, "ear", self.write("a.pgm", _pgm(1)), KEY)
        self.assertEqual(kept, 1)

    def test_an_unreadable_and_an_oversized_file_are_noted_and_the_rest_carry_on(self):
        good, big = self.write("good.pgm", _pgm(1)), self.write("big.pgm", _pgm(2, 64, 64))
        with mock.patch.object(photo_library, "MAX_PICTURE_BYTES", len(_pgm(1)) + 1):
            self.record, kept, notes = photo_library.keep_files(
                self.record, "ear", [str(self.tmp / "missing.pgm"), big, good], KEY)
        self.assertEqual(kept, 1)
        self.assertEqual(len(notes), 2)
        self.assertTrue(any(n.startswith("missing.pgm: picture not kept") for n in notes))
        self.assertTrue(any(n.startswith("big.pgm: picture not kept") and "limit" in n for n in notes))

    def test_a_large_recording_is_skipped_without_a_note(self):
        recording = self.write("long.wav", b"RIFF" + b"\0" * 5000)
        with mock.patch.object(photo_library, "MAX_PICTURE_BYTES", 100):
            self.record, kept, notes = photo_library.keep_files(self.record, "voice", [recording], KEY)
        self.assertEqual((kept, notes), (0, []))

    def test_a_repeat_of_a_kept_picture_is_not_counted_or_noted(self):
        path = self.write("a.pgm", _pgm(1))
        self.record, _, _ = photo_library.keep_files(self.record, "ear", [path], KEY)
        self.record, kept, notes = photo_library.keep_files(self.record, "ear", [path], KEY)
        self.assertEqual((kept, notes), (0, []))

    def test_a_long_list_stops_at_the_per_part_limit_and_says_so(self):
        with mock.patch.object(photo_library, "PHOTOS_PER_PART", 3):
            paths = [self.write(f"p{i}.pgm", _pgm(i)) for i in range(5)]
            self.record, kept, notes = photo_library.keep_files(self.record, "ear", paths, KEY)
        self.assertEqual(kept, 3)
        self.assertEqual(len(notes), 1)
        self.assertIn("2 more ear file(s) not kept", notes[0])

    def test_sources_are_kept_per_modality(self):
        sources = {"ear": [self.write("e1.pgm", _pgm(1)), self.write("e2.pgm", _pgm(2))],
                   "iris": self.write("i1.pgm", _pgm(3)), "voice": [self.write("v.wav", b"RIFF" + b"\0" * 40)]}
        self.record, kept, notes = photo_library.keep_sources(self.record, sources, KEY, clock=lambda: T0)
        self.assertEqual((kept, notes), (3, []))
        self.assertEqual([(g["part"], g["count"]) for g in photo_library.list_parts(self.record)],
                         [("ear", 2), ("iris", 1)])

    def test_the_camera_pictures_of_before_1_55_0_come_first_and_are_numbered_with_the_rest(self):
        for slot in (2, 1):
            self.record = self.sealing.attach(self.record, f"live-ear-{slot:02d}.pgm", _pgm(slot), KEY)
        self.keep("ear", 9)
        group = photo_library.list_parts(self.record)[0]
        self.assertEqual([p["name"] for p in group["pictures"]],
                         ["live-ear-01.pgm", "live-ear-02.pgm", "pic-ear-20270101-104000-1.pgm"])
        self.assertEqual([p["label"] for p in group["pictures"]], ["ear-1.pgm", "ear-2.pgm", "ear-3.pgm"])
        self.assertEqual(group["pictures"][0]["taken"], "")

    def test_other_attachments_are_not_listed_or_counted(self):
        self.record = self.sealing.attach(self.record, "notes.txt", b"hello", KEY)
        self.record = self.sealing.attach(self.record, "bundle.chunk1", b"data", KEY)
        self.assertEqual(photo_library.list_parts(self.record), [])
        self.assertEqual((photo_library.count_pictures(self.record), photo_library.library_bytes(self.record)), (0, 0))

    def test_a_record_with_no_attachments_has_an_empty_library(self):
        self.assertEqual(photo_library.list_parts({"identity_id": "x"}), [])

    def test_find_picture_names_the_right_one_and_refuses_the_wrong_one(self):
        self.keep("ear", 1)
        self.keep("ear", 2, at=T0 + 1)
        self.assertTrue(photo_library.find_picture(self.record, "ear", 2).endswith("104001-1.pgm"))
        for part, number in (("ear", 0), ("ear", 3), ("ear", True), ("ear", "1"), ("nose", 1)):
            with self.subTest(part=part, number=number):
                with self.assertRaises(photo_library.PhotoLibraryError):
                    photo_library.find_picture(self.record, part, number)

    def test_a_picture_only_opens_under_its_own_name_profile_and_key(self):
        self.keep("ear", 1)
        name = photo_library.find_picture(self.record, "ear", 1)
        other = new_record("bea-1", "Bea", "d")
        other["attachments"] = dict(self.record["attachments"])
        for record, key in ((other, KEY), (self.record, b"j" * 32)):
            with self.assertRaises(photo_library.PhotoLibraryError):
                photo_library.open_picture(record, name, key)
        with self.assertRaises(photo_library.PhotoLibraryError):
            photo_library.open_picture(self.record, "notes.txt", KEY)

    def test_the_summary_names_the_person_each_part_and_each_label(self):
        self.keep("ear", 1)
        self.keep("iris", 2)
        text = "\n".join(photo_library.summary_lines(self.record))
        for wanted in ("Ana Lopez (id ana-1): 2 picture(s) in 2 part(s)", "ear: 1", "ear-1.pgm",
                       "2027-01-01 10:40:00 UTC", "iris-1.pgm"):
            self.assertIn(wanted, text)


class MergeTests(LibraryCase):
    def test_merging_a_profile_keeps_every_picture_and_puts_them_in_time_order(self):
        target = self.record
        source = new_record("auto-1", "Profile 1", "d")
        self.keep("ear", 1, at=T0 + 10, record=target)
        target = self.record
        self.keep("ear", 2, at=T0, record=source)
        source = self.record
        self.keep("ear", 3, at=T0 + 20, record=source)
        source = self.record
        self.keep("iris", 4, at=T0 + 5, record=source)
        source = self.record
        merged, moved = enrollment.merge_identities(target, source, KEY)
        self.assertEqual(moved, ["3 picture(s)"])                  # the source held three
        self.record = merged
        self.assertEqual(self.labels("ear"), ["ear-1.pgm", "ear-2.pgm", "ear-3.pgm"])
        self.assertEqual(self.labels("iris"), ["iris-1.pgm"])
        order = [photo_library.open_picture(merged, photo_library.find_picture(merged, "ear", n), KEY)
                 for n in (1, 2, 3)]
        self.assertEqual(order, [_pgm(2), _pgm(1), _pgm(3)])        # by time, not by profile
        self.assertEqual(merged["identity_id"], "ana-1")

    def test_a_picture_name_the_two_profiles_share_survives_the_merge_and_is_still_listed(self):
        target = self.sealing.attach(self.record, "pic-ear-20270101-104000-1.pgm", _pgm(1), KEY)
        source = self.sealing.attach(new_record("auto-2", "Profile 2", "d"), "pic-ear-20270101-104000-1.pgm",
                                     _pgm(2), KEY)
        merged, _ = enrollment.merge_identities(target, source, KEY)
        self.assertEqual(sorted(merged["attachments"]),
                         ["merged-pic-ear-20270101-104000-1.pgm", "pic-ear-20270101-104000-1.pgm"])
        self.record = merged
        self.assertEqual(self.labels("ear"), ["ear-1.pgm", "ear-2.pgm"])


class ExportTests(LibraryCase):
    def setUp(self):
        super().setUp()
        self.keep("ear", 1)
        self.keep("ear", 2, at=T0 + 1)
        self.keep("palm vein", 3, at=T0 + 2)
        self.out = self.tmp / "out"

    def tree(self, root):
        return sorted(str(p.relative_to(root)).replace(os.sep, "/") for p in Path(root).rglob("*") if p.is_file())

    def test_it_writes_the_person_folder_then_a_folder_per_part_then_numbered_pictures(self):
        written = photo_library.export(self.record, KEY, self.out)
        self.assertEqual(self.tree(self.out), ["Ana Lopez/ear/ear-1.pgm", "Ana Lopez/ear/ear-2.pgm",
                                               "Ana Lopez/palm_vein/palm_vein-1.pgm"])
        self.assertEqual(len(written), 3)
        self.assertEqual((self.out / "Ana Lopez" / "ear" / "ear-1.pgm").read_bytes(), _pgm(1))
        self.assertEqual((self.out / "Ana Lopez" / "ear" / "ear-2.pgm").read_bytes(), _pgm(2))
        self.assertEqual((self.out / "Ana Lopez" / "palm_vein" / "palm_vein-1.pgm").read_bytes(), _pgm(3))

    def test_it_writes_nothing_but_the_pictures(self):
        photo_library.export(self.record, KEY, self.out)
        everything = [p for p in self.out.rglob("*") if p.is_file()]
        self.assertTrue(all(p.suffix == ".pgm" for p in everything))
        self.assertEqual(len(everything), 3)
        self.assertEqual([p.name for p in self.out.iterdir()], ["Ana Lopez"])

    @unittest.skipIf(os.name == "nt", "POSIX permissions")
    def test_the_files_are_owner_only(self):
        photo_library.export(self.record, KEY, self.out)
        for path in self.out.rglob("*.pgm"):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0)

    def test_one_part_can_be_asked_for(self):
        photo_library.export(self.record, KEY, self.out, parts=["ear"])
        self.assertEqual(self.tree(self.out), ["Ana Lopez/ear/ear-1.pgm", "Ana Lopez/ear/ear-2.pgm"])
        other = self.tmp / "other"
        photo_library.export(self.record, KEY, other, parts="palm_vein")
        self.assertEqual(self.tree(other), ["Ana Lopez/palm_vein/palm_vein-1.pgm"])

    def test_a_part_with_no_pictures_and_an_empty_library_are_refused(self):
        with self.assertRaises(photo_library.PhotoLibraryError) as caught:
            photo_library.export(self.record, KEY, self.out, parts=["nose", "ear"])
        self.assertIn("'nose'", str(caught.exception))
        with self.assertRaises(photo_library.PhotoLibraryError):
            photo_library.export(new_record("x", "X", "d"), KEY, self.out)
        self.assertFalse(self.out.exists())

    def test_a_folder_that_already_holds_something_is_refused_and_left_alone(self):
        target = self.out / "Ana Lopez"
        target.mkdir(parents=True)
        (target / "mine.txt").write_text("keep me")
        with self.assertRaises(photo_library.PhotoLibraryError) as caught:
            photo_library.export(self.record, KEY, self.out)
        self.assertIn("choose another folder", str(caught.exception))
        self.assertEqual(self.tree(self.out), ["Ana Lopez/mine.txt"])

    def test_an_empty_existing_folder_is_fine(self):
        (self.out / "Ana Lopez").mkdir(parents=True)
        self.assertEqual(len(photo_library.export(self.record, KEY, self.out)), 3)

    def test_the_wrong_key_writes_nothing_and_says_so(self):
        with self.assertRaises(photo_library.PhotoLibraryError):
            photo_library.export(self.record, b"j" * 32, self.out)
        self.assertEqual(self.tree(self.out) if self.out.exists() else [], [])

    def test_a_profile_name_is_made_into_a_safe_folder_name(self):
        cases = {"CON": "CON_", "nul.txt": "nul.txt_", "a/b": "a_b", "..\\..\\x": "_.._x", "  Ana.  ": "Ana",
                 "": "ana-1", "???": "_", "x" * 200: "x" * 80}
        for label, folder in cases.items():
            with self.subTest(label=label):
                record = dict(self.record, label=label)
                target = self.tmp / f"case-{abs(hash(label))}"
                written = photo_library.export(record, KEY, target, parts=["ear"])
                relative = written[0].relative_to(target.resolve())
                self.assertEqual(relative.parts[0], folder)
                self.assertEqual(len(relative.parts), 3)
                self.assertNotIn("..", relative.parts)

    def test_a_stored_name_cannot_write_outside_the_folder(self):
        hostile = dict(self.record)
        hostile["attachments"] = dict(self.record["attachments"])
        name = photo_library.find_picture(self.record, "ear", 1)
        hostile["attachments"]["pic-..-20270101-104000-1.pgm"] = hostile["attachments"][name]
        self.assertIsNone(photo_library.parse_name("pic-..-20270101-104000-1.pgm"))
        photo_library.export(hostile, KEY, self.out)
        for path in self.out.rglob("*"):
            self.assertIn(self.out.resolve(), path.resolve().parents)


class TreeTests(LibraryCase):
    def setUp(self):
        super().setUp()
        self.keep("ear", 1)
        self.keep("ear", 2, at=T0 + 1)
        self.keep("iris", 3, at=T0 + 2)
        self.record = self.sealing.attach(self.record, "live-ear-01.pgm", _pgm(4), KEY)

    def test_rows_list_each_part_then_its_pictures_under_it(self):
        rows = photo_library.tree_rows(self.record)
        self.assertEqual([(r["parent"], r["text"]) for r in rows],
                         [("", "ear  (3)"), ("part:ear", "ear-1.pgm"), ("part:ear", "ear-2.pgm"),
                          ("part:ear", "ear-3.pgm"), ("", "iris  (1)"), ("part:iris", "iris-1.pgm")])
        ids = [r["iid"] for r in rows]
        self.assertEqual(len(set(ids)), len(ids))
        seen = set()
        for row in rows:                                            # a parent always comes before its children
            self.assertTrue(row["parent"] == "" or row["parent"] in seen)
            seen.add(row["iid"])

    def test_rows_show_when_taken_and_how_big(self):
        rows = {r["text"]: r["values"] for r in photo_library.tree_rows(self.record)}
        self.assertEqual(rows["ear-1.pgm"][0], "before 1.55.0")
        self.assertEqual(rows["ear-2.pgm"][0], "2027-01-01 10:40:00 UTC")
        self.assertTrue(rows["ear-2.pgm"][1].endswith(" B") or rows["ear-2.pgm"][1].endswith(" KB"))

    def test_an_empty_library_has_no_rows(self):
        self.assertEqual(photo_library.tree_rows(new_record("x", "X", "d")), [])

    def test_a_row_id_reads_back_as_a_part_or_a_picture(self):
        rows = photo_library.tree_rows(self.record)
        kinds = [photo_library.parse_row_id(r["iid"])[0] for r in rows]
        self.assertEqual(kinds, ["part", "picture", "picture", "picture", "part", "picture"])
        for row in rows:
            self.assertIn(photo_library.part_of(self.record, row["iid"]), ("ear", "iris"))
        self.assertEqual(photo_library.part_of(self.record, rows[3]["iid"]), "ear")
        self.assertEqual(photo_library.part_of(self.record, rows[5]["iid"]), "iris")

    def test_a_row_id_that_means_nothing_is_nothing(self):
        for iid in ("", "part:", "pic:", "pic:notes.txt", "pic:..\\x.pgm", "other:x", None, 5):
            with self.subTest(iid=iid):
                self.assertEqual(photo_library.parse_row_id(iid), (None, None))
                self.assertIsNone(photo_library.part_of(self.record, iid))
        self.assertIsNone(photo_library.part_of(self.record, "part:nose"))
        self.assertIsNone(photo_library.part_of(self.record, "pic:pic-ear-20270101-104000-9.pgm"))

    def test_the_export_notice_says_how_many_where_and_that_they_are_not_encrypted(self):
        out = self.tmp / "out"
        written = photo_library.export(self.record, KEY, out)
        text = photo_library.export_notice(written)
        self.assertIn(f"Wrote {len(written)} picture(s) to", text)
        self.assertIn(str(out.resolve() / "Ana Lopez"), text)
        self.assertIn("NOT encrypted", text)


class PreviewTests(LibraryCase):
    def test_a_large_picture_is_shrunk_by_whole_steps(self):
        shown = pgm.decode(photo_library.preview_pgm(_pgm(1, 200, 100), max_side=50))
        self.assertEqual((shown["width"], shown["height"]), (50, 25))

    def test_a_small_picture_is_shown_as_it_is(self):
        data = _pgm(1, 16, 12)
        shown = pgm.decode(photo_library.preview_pgm(data, max_side=360))
        original = pgm.decode(data)
        self.assertEqual((shown["width"], shown["height"], shown["pixels"]),
                         (original["width"], original["height"], original["pixels"]))

    def test_a_picture_that_cannot_be_decoded_and_a_bad_size_are_refused(self):
        for call in (lambda: photo_library.preview_pgm(b"\xff\xd8\xff garbage"),
                     lambda: photo_library.preview_pgm(b"not a picture"),
                     lambda: photo_library.preview_pgm(_pgm(1), max_side=4),
                     lambda: photo_library.preview_pgm(_pgm(1), max_side=True)):
            with self.assertRaises(photo_library.PhotoLibraryError):
                call()


class _Store:
    def __init__(self):
        self.saved = {}

    def save(self, record):
        self.saved[record["identity_id"]] = record

    def list_identity_ids(self):
        return list(self.saved)


class ImportTests(LibraryCase):
    """auto_profiles.apply() and profile_storage.apply_sync() keeping the photos they file."""

    def setUp(self):
        super().setUp()
        self.ears = [self.write(f"e{i}.pgm", _pgm(i)) for i in range(3)]
        self.voice = self.write("v.wav", b"RIFF" + b"\0" * 40)
        patcher = mock.patch.object(enrollment, "enroll_identity",
                                    lambda identity_id, label, key, sources, allow_low_quality=False:
                                    new_record(identity_id, label, "d"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, name, data):
        path = self.tmp / name
        path.write_bytes(data)
        return str(path)

    def new_person(self):
        return {"people": [{"new": True, "identity_id": "auto-1", "label": "Profile 1",
                            "files": {"ear": self.ears, "voice": [self.voice]}}]}

    def known_person(self, identity_id="ana-1"):
        return {"people": [{"new": False, "identity_id": identity_id, "label": "Ana Lopez",
                            "files": {"ear": self.ears, "voice": [self.voice]}}]}

    def enrolled(self, identity_id="ana-1"):
        record = new_record(identity_id, "Ana Lopez", "d")
        record["templates"] = {"ear": {"sealed": True}, "voice": {"sealed": True}}
        return record

    def test_a_new_profile_keeps_its_photos_when_asked(self):
        store = _Store()
        lines = auto_profiles_apply(self.new_person(), store, keep_pictures=True)
        self.assertEqual(photo_library.count_pictures(store.saved["auto-1"]), 3)
        self.assertEqual(labels_of(store.saved["auto-1"], "ear"), ["ear-1.pgm", "ear-2.pgm", "ear-3.pgm"])
        self.assertEqual(lines, ["Profile 1: new profile auto-1 with 3 ear, 1 voice; 3 picture(s) sealed"])

    def test_a_new_profile_keeps_nothing_by_default(self):
        store = _Store()
        lines = auto_profiles_apply(self.new_person(), store)
        self.assertEqual(photo_library.count_pictures(store.saved["auto-1"]), 0)
        self.assertEqual(lines, ["Profile 1: new profile auto-1 with 3 ear, 1 voice"])

    def test_an_existing_profile_gains_the_photos_and_is_saved(self):
        main, auto = _Store(), _Store()
        record = self.enrolled()
        main.save(record)
        lines = auto_profiles_apply(self.known_person(), auto, records=[record], keep_pictures=True, main_store=main)
        self.assertEqual(photo_library.count_pictures(main.saved["ana-1"]), 3)
        self.assertEqual(auto.saved, {})                              # saved back where it came from
        self.assertEqual(lines, ["Ana Lopez: 4 file(s) matched; 3 picture(s) sealed"])

    def test_a_paused_profile_keeps_nothing(self):
        main = _Store()
        record = self.enrolled()
        main.save(record)
        lines = auto_profiles_apply(self.known_person(), _Store(), records=[record], keep_pictures=True,
                                    main_store=main, paused=["ana-1"])
        self.assertEqual(photo_library.count_pictures(main.saved["ana-1"]), 0)
        self.assertIn("storing is off", lines[0])

    def test_a_photo_already_kept_is_not_kept_again_on_the_next_sync(self):
        main = _Store()
        record = self.enrolled()
        main.save(record)
        auto_profiles_apply(self.known_person(), _Store(), records=[record], keep_pictures=True, main_store=main)
        record = main.saved["ana-1"]
        lines = auto_profiles_apply(self.known_person(), _Store(), records=[record], keep_pictures=True, main_store=main)
        self.assertEqual(photo_library.count_pictures(main.saved["ana-1"]), 3)
        self.assertEqual(lines, ["Ana Lopez: 4 file(s) matched"])

    def test_a_photo_that_cannot_be_kept_is_reported_and_the_profile_is_still_made(self):
        store = _Store()
        with mock.patch.object(photo_library, "MAX_PICTURE_BYTES", 10):
            lines = auto_profiles_apply(self.new_person(), store, keep_pictures=True)
        self.assertIn("auto-1", store.saved)
        self.assertEqual(sum("picture not kept" in line for line in lines), 3)
        self.assertTrue(lines[-1].startswith("Profile 1: new profile auto-1"))

    def test_the_setting_is_off_until_turned_on_and_reaches_apply(self):
        from biometrics.engine import profile_storage
        self.assertIs(profile_storage.DEFAULTS["keep_pictures"], False)
        self.assertIn("keep_pictures", profile_storage.FLAGS)
        self.assertIs(profile_storage._clean(None)["keep_pictures"], False)
        self.assertIs(profile_storage._clean({"keep_pictures": True})["keep_pictures"], True)
        self.assertIs(profile_storage._clean({"keep_pictures": "yes"})["keep_pictures"], False)
        self.assertIs(profile_storage._clean({"keep_pictures": 1})["keep_pictures"], False)
        for value in (True, False):
            with mock.patch.object(profile_storage.auto_profiles, "apply", return_value=[]) as applied, \
                    mock.patch.object(profile_storage, "_ledger", return_value=set()), \
                    mock.patch.object(profile_storage, "location", return_value=self.tmp):
                profile_storage.apply_sync({"keep_pictures": value}, {"people": []}, _Store(), KEY, [])
            self.assertIs(applied.call_args.kwargs["keep_pictures"], value)
        with mock.patch.object(profile_storage.auto_profiles, "apply", return_value=[]) as applied, \
                mock.patch.object(profile_storage, "_ledger", return_value=set()), \
                mock.patch.object(profile_storage, "location", return_value=self.tmp):
            profile_storage.apply_sync({}, {"people": []}, _Store(), KEY, [])
        self.assertIs(applied.call_args.kwargs["keep_pictures"], False)         # no setting: nothing is kept


def auto_profiles_apply(plan, store, records=(), keep_pictures=False, main_store=None, paused=()):
    from biometrics.engine import auto_profiles
    return auto_profiles.apply(plan, store, KEY, list(records), paused=paused, main_store=main_store,
                               keep_pictures=keep_pictures)


def labels_of(record, part):
    return [p["label"] for g in photo_library.list_parts(record) if g["part"] == part for p in g["pictures"]]


@unittest.skipUnless(encryption.status().available, "needs the linked 97_Encryption/v4 library")
class RealSealingTests(unittest.TestCase):
    """The same flow through the real BSR2 sealing, when the library is present."""

    def test_pictures_are_encrypted_in_the_record_and_open_only_with_the_key(self):
        key = secrets.token_bytes(32)
        record = new_record("ana-1", "Ana Lopez", "device-binding-placeholder")
        data = _pgm(4, 32, 32)
        record, kept = photo_library.keep_picture(record, "ear", data, key, clock=lambda: T0)
        self.assertTrue(kept)
        name = photo_library.find_picture(record, "ear", 1)
        self.assertNotIn(data[-20:].hex(), str(record["attachments"][name]["payload"]))
        self.assertEqual(photo_library.open_picture(record, name, key), data)
        with self.assertRaises(photo_library.PhotoLibraryError):
            photo_library.open_picture(record, name, secrets.token_bytes(32))

    def test_a_merge_and_an_export_work_through_the_real_sealing(self):
        key = secrets.token_bytes(32)
        target = new_record("ana-1", "Ana Lopez", "d")
        source = new_record("auto-1", "Profile 1", "d")
        target, _ = photo_library.keep_picture(target, "ear", _pgm(1), key, clock=lambda: T0 + 5)
        source, _ = photo_library.keep_picture(source, "ear", _pgm(2), key, clock=lambda: T0)
        merged, _ = enrollment.merge_identities(target, source, key)
        with tempfile.TemporaryDirectory() as out:
            photo_library.export(merged, key, out)
            self.assertEqual((Path(out) / "Ana Lopez" / "ear" / "ear-1.pgm").read_bytes(), _pgm(2))
            self.assertEqual((Path(out) / "Ana Lopez" / "ear" / "ear-2.pgm").read_bytes(), _pgm(1))


if __name__ == "__main__":
    unittest.main()
