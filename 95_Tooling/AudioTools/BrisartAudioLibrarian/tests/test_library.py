"""
Brisart File Organizer — end-to-end tests: scan, voices, groups, plan, search, apply, undo, CLI.

Purpose:
    Runs the real pipeline over a temporary recording folder and checks what a
    user relies on: every file is found and either listened to or explained;
    voices from voices/ are recognised and the host is told apart from
    guests; titles come from tags, transcripts or guests; groups.txt rules
    (voice, tag, words) decide folders; duplicates and mislabelled files are
    caught; listening results are cached; search works on transcripts; and
    apply/undo are exact.

Communication / relationships:
    Exercises library/scan.py, library/search.py, library/workspace.py,
    organize/plan.py, report/catalog.py, listening/* and cli.py together.

Settings / parameters:
    Recordings are synthetic 8 kHz WAV files from tests/helpers.py, listened to
    in full (coverage 100) so results do not depend on sampling.

Edge cases:
    Covers an unreadable file, a byte-identical copy, a WAV named
    .m4a, filename collisions, rows pointing outside the folder, skipped rows,
    moves and their undo, and Windows reserved names.

Known limitations:
    Synthetic voices only; see tests/test_listening.py.

Examples:
    python -m unittest discover -s tests
"""

import io
import math
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest import mock

from helpers import srt, synth_voice, write_text, write_wav

import library.scan as scan_module
from cli import main
from library.scan import scan, todos
from library.search import search_library
from organize.plan import apply_plan, number_in_name, read_plan, safe_component, safe_folder, undo_last
from version import CATALOG_FILENAME, GROUPS_FILENAME, INDEX_FILENAME, PLAN_FILENAME, UNDO_FILENAME, WORKSPACE_DIRNAME

JASON, SARAH, STRANGER = (110, 1.0), (205, 1.17), (150, 0.86)
COMPILER = ["today we dig into the compiler and the parser for bcc",
            "the parser feeds the compiler a syntax tree and bytecode comes out",
            "compiler bugs in the parser are the worst kind of syntax problem"]


def voices(parts, seed):
    samples = []
    for index, ((f0, tract), seconds) in enumerate(parts):
        samples += synth_voice(f0, tract, seconds, seed=seed * 10 + index)
    return samples


class LibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = tempfile.TemporaryDirectory()
        root = os.path.join(cls.template.name, "Audio")
        os.makedirs(os.path.join(root, "season 2"))
        write_wav(os.path.join(root, "ep01.wav"), voices([(JASON, 10), (SARAH, 12), (JASON, 6)], 1), rate=8000)
        write_wav(os.path.join(root, "Episode 7.wav"), voices([(JASON, 14)], 2), rate=8000)
        write_text(os.path.join(root, "Episode 7.srt"), srt(COMPILER))
        write_wav(os.path.join(root, "season 2", "2024-05-01 chat.wav"),
                  voices([(STRANGER, 10), (JASON, 10)], 3), rate=8000)
        write_wav(os.path.join(root, "diary.wav"), voices([(STRANGER, 8)], 4), rate=8000,
                  info={"INAM": "Lab Diaries 4", "ITRK": "4"})
        shutil.copy(os.path.join(root, "ep01.wav"), os.path.join(root, "ep01 copy.wav"))
        with open(os.path.join(root, "broken.mp3"), "wb") as handle:
            handle.write(b"definitely not audio" * 20)
        write_wav(os.path.join(root, "music.m4a"), [0.4 * math.sin(2 * math.pi * 440 * i / 8000) for i in range(8000 * 6)],
                  rate=8000, info={"INAM": "Theme Music"})
        clips = os.path.join(root, WORKSPACE_DIRNAME, "voices")
        os.makedirs(clips)
        write_wav(os.path.join(clips, "Jason Brisart.wav"), synth_voice(*JASON, 20, seed=901), rate=8000)
        write_wav(os.path.join(clips, "Sarah Chen.wav"), synth_voice(*SARAH, 20, seed=902), rate=8000)
        write_text(os.path.join(root, WORKSPACE_DIRNAME, GROUPS_FILENAME),
                   "Guests/Sarah Chen: voice:Sarah Chen\nSeries/Lab Diaries: tag:lab diaries\n"
                   "Topics/Compilers: compiler, parser\n")
        cls.log = []
        cls.recordings = scan(root, coverage=100, log=cls.log.append)
        cls.cached = os.path.join(cls.template.name, "cached")
        shutil.copytree(root, cls.cached)

    @classmethod
    def tearDownClass(cls):
        cls.template.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.join(self.tmp.name, "Audio")
        shutil.copytree(self.cached, self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def ws(self, name):
        return os.path.join(self.root, WORKSPACE_DIRNAME, name)

    def by_name(self):
        return {e.rel.replace(os.sep, "/"): e for e in self.recordings}

    def test_every_file_is_listened_to_or_explained(self):
        e = self.by_name()
        self.assertEqual(len(e), 7)
        self.assertEqual(e["ep01 copy.wav"].duplicate_of, "ep01.wav")
        self.assertIn("no MP3 frames", e["broken.mp3"].error)
        self.assertEqual(e["music.m4a"].profile["format"], "WAV")
        self.assertTrue(any("really WAV but named .m4a" in t for t in e["music.m4a"].todos))
        self.assertAlmostEqual(e["ep01.wav"].profile["duration"], 28.0, delta=0.01)

    def test_voices_host_and_titles(self):
        e = self.by_name()
        self.assertEqual({n for n, _, _ in e["ep01.wav"].voices}, {"Jason Brisart", "Sarah Chen"})
        self.assertEqual([n for n, _, _ in e["season 2/2024-05-01 chat.wav"].voices], ["Jason Brisart"])
        self.assertGreater(e["season 2/2024-05-01 chat.wav"].unmatched, 0.3)
        self.assertEqual((e["ep01.wav"].title, e["ep01.wav"].title_source), ("With Sarah Chen", "recognised guests"))
        self.assertEqual(e["diary.wav"].title_source, "title tag")
        self.assertEqual(e["Episode 7.wav"].title_source, "transcript keywords")
        self.assertIn("Compiler", e["Episode 7.wav"].title)
        self.assertEqual(e["season 2/2024-05-01 chat.wav"].title, "")

    def test_rules_choose_folders_and_plan(self):
        rows = {r["source"]: r for r in read_plan(self.ws(PLAN_FILENAME))}
        self.assertEqual(len(rows), 6)
        self.assertEqual((rows["ep01.wav"]["folder"], rows["ep01.wav"]["new_name"]),
                         ("Guests/Sarah Chen", "001 - With Sarah Chen.wav"))
        self.assertEqual(rows["diary.wav"]["folder"], "Series/Lab Diaries")
        self.assertEqual(rows["diary.wav"]["new_name"], "004 - Lab Diaries 4.wav")
        self.assertEqual(rows["Episode 7.wav"]["folder"], "Topics/Compilers")
        self.assertTrue(rows["Episode 7.wav"]["new_name"].startswith("007 - "))
        self.assertEqual(rows["music.m4a"]["new_name"], "Theme Music.wav")
        self.assertEqual(rows["season 2/2024-05-01 chat.wav"]["folder"], "Unsorted")
        self.assertIn("Jason Brisart", rows["ep01.wav"]["voices"])

    def test_catalog_and_index(self):
        with open(self.ws(CATALOG_FILENAME), encoding="utf-8") as handle:
            catalog = handle.read()
        for heading in ("## What needs doing", "## Voices", "## Your groups", "### With Sarah Chen"):
            self.assertIn(heading, catalog)
        self.assertIn("`broken.mp3` — Can't be read", catalog)
        with open(self.ws(INDEX_FILENAME), encoding="utf-8") as handle:
            index = json.load(handle)
        self.assertEqual(len(index["recordings"]), 7)
        chat = next(x for x in index["recordings"] if x["file"].endswith("chat.wav"))
        self.assertTrue(any("matches no reference voice" in t for t in chat["todo"]))

    def test_second_scan_reuses_what_was_heard(self):
        log = []
        with mock.patch.object(scan_module, "listen", side_effect=AssertionError("listened again")):
            recordings = scan(self.root, coverage=100, log=log.append)
        self.assertTrue(any("5 recording(s) already listened to" in line for line in log))
        self.assertEqual(len(recordings), 7)

    def test_lower_coverage_reuses_fuller_listening(self):
        with mock.patch.object(scan_module, "listen", side_effect=AssertionError("listened again")):
            scan(self.root, coverage=25, log=[].append)

    def test_search_finds_phrases_with_timestamps(self):
        hits = search_library(self.root, ["syntax tree"])
        self.assertEqual([(h["file"], h["start"]) for h in hits], [("Episode 7.wav", 15.0)])

    def test_apply_copy_then_undo(self):
        rows = read_plan(self.ws(PLAN_FILENAME))
        dest = os.path.join(self.root, "_sorted")
        ops = apply_plan(self.root, rows, dest, False, self.ws(UNDO_FILENAME), log=[].append)
        self.assertEqual(len(ops), 6)
        self.assertTrue(os.path.isfile(os.path.join(dest, "Guests", "Sarah Chen", "001 - With Sarah Chen.wav")))
        again = apply_plan(self.root, rows[:1], dest, False, self.ws(UNDO_FILENAME), log=[].append)
        self.assertTrue(again[0]["target"].endswith(" (2).wav"))
        self.assertEqual(undo_last(self.ws(UNDO_FILENAME), log=[].append), 1)
        self.assertEqual(undo_last(self.ws(UNDO_FILENAME), log=[].append), 6)
        self.assertFalse(os.path.exists(dest))
        self.assertIsNone(undo_last(self.ws(UNDO_FILENAME)))

    def test_apply_move_then_undo_restores_originals(self):
        rows = read_plan(self.ws(PLAN_FILENAME))
        rows.append({"source": "../outside.wav", "folder": "x", "new_name": "x.wav"})
        for row in rows:
            if row["source"] == "broken.mp3":
                row["new_name"] = ""
        log = []
        ops = apply_plan(self.root, rows, os.path.join(self.root, "_sorted"), True, self.ws(UNDO_FILENAME), log=log.append)
        self.assertEqual(len(ops), 5)
        self.assertFalse(os.path.exists(os.path.join(self.root, "ep01.wav")))
        self.assertTrue(any("skipped" in line for line in log))
        undo_last(self.ws(UNDO_FILENAME), log=[].append)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "season 2", "2024-05-01 chat.wav")))
        self.assertTrue(os.path.isfile(os.path.join(self.root, "ep01.wav")))

    def test_cli_round_trip(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["scan", self.root, "--listen", "100"]), 0)
            self.assertEqual(main(["search", self.root, "bytecode"]), 0)
            self.assertEqual(main(["apply", self.root]), 0)
            self.assertEqual(main(["undo", self.root]), 0)
            self.assertEqual(main(["undo", self.root]), 1)
        text = out.getvalue()
        for expected in ("mention(s) in 1 recording(s)", "6 file(s) copied"):
            self.assertIn(expected, text)


class ToDoTests(unittest.TestCase):
    CLEAN = {"format": "MP3", "speech_ratio": 0.8, "speech_level_db": -20,
             "clipped_ratio": 0.0, "dead_air": [], "damaged_frames": 0}

    def recording(self, **changes):
        base = dict(rel="ep.mp3", duplicate_of=None, error=None, title="T", folder_reason="group",
                    unmatched=None, profile=dict(self.CLEAN))
        base.update(changes)
        return SimpleNamespace(**base)

    def test_clean_recording_has_nothing_to_do(self):
        self.assertEqual(todos(self.recording(), True, True), [])

    def test_audio_problems_and_organising_notes_together(self):
        profile = dict(self.CLEAN, format="FLAC", speech_level_db=-34)
        text = "\n".join(todos(self.recording(rel="ep.m4a", profile=profile, title="", folder_reason=""), True, True))
        for expected in ("really FLAC but named .m4a; the plan renames it to .flac", "quiet (-34 dBFS)",
                         "No title", "Unsorted"):
            self.assertIn(expected, text)

    def test_group_note_needs_rules(self):
        self.assertEqual(todos(self.recording(folder_reason=""), False, False), [])

    def test_duplicates_and_unreadable(self):
        self.assertEqual(todos(self.recording(duplicate_of="a.mp3"), True, True), ["Duplicate of a.mp3; delete one copy"])
        self.assertEqual(todos(self.recording(profile=None, error="no MP3 frames found"), True, True),
                         ["Can't be read: no MP3 frames found"])


class NamingTests(unittest.TestCase):
    def test_number_in_names(self):
        cases = {"ep12.mp3": 12, "Episode_7 final.mp3": 7, "My Show #45.mp3": 45, "003 intro.mp3": 3,
                 "2024-05-01 show.mp3": None, "deep12.mp3": None, "my_ep9.mp3": 9, "notes.mp3": None,
                 "Lecture Part 3.wav": 3, "Vol. 2 talk.mp3": 2, "piano 3.mp3": None}
        for name, expected in cases.items():
            self.assertEqual(number_in_name(name), expected, name)

    def test_safe_names(self):
        self.assertEqual(safe_component('What: "Is" This?'), "What Is This")
        self.assertEqual(safe_component("CON"), "_CON")
        self.assertEqual(safe_folder("../Guests//Sarah..\\\\x"), "Guests/Sarah/x")


if __name__ == "__main__":
    unittest.main()
