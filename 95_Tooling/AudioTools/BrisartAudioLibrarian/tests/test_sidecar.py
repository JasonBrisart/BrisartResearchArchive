"""
Brisart File Organizer — tests for transcription/* (sidecar transcripts, data model).

Purpose:
    Verifies reading transcripts saved next to recordings (SRT, WebVTT, plain
    text), their cache tags, and the transcript data model.

Communication / relationships:
    Exercises transcription/sidecar.py and transcription/transcript.py.

Settings / parameters:
    None.

Edge cases:
    Covers VTT headers, styling/voice tags and mm:ss stamps, untimed text,
    and a cache tag that must change when the transcript is edited.

Known limitations:
    None beyond the scope above.

Examples:
    python -m unittest discover -s tests
"""

import os
import tempfile
import time
import unittest

from helpers import write_text

from transcription.sidecar import cache_tag, find_sidecar, parse_cues, read_sidecar
from transcription.transcript import Transcript, Word


class SidecarTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_srt_words_are_spread_across_the_cue(self):
        words = parse_cues("1\n00:00:10,000 --> 00:00:14,000\nhello there big world\n")
        self.assertEqual([w.text for w in words], ["hello", "there", "big", "world"])
        self.assertEqual([w.start for w in words], [10.0, 11.0, 12.0, 13.0])

    def test_vtt_header_tags_and_short_stamps(self):
        words = parse_cues("WEBVTT\n\n00:01.500 --> 00:03.500 align:start\n<v Jason>hello <b>world</b>\n")
        self.assertEqual([w.text for w in words], ["hello", "world"])
        self.assertEqual(words[0].start, 1.5)

    def test_txt_is_untimed_and_srt_preferred(self):
        audio = os.path.join(self.dir, "ep.mp3")
        write_text(os.path.join(self.dir, "ep.txt"), "just some words")
        self.assertTrue(find_sidecar(audio).endswith(".txt"))
        transcript = read_sidecar(find_sidecar(audio))
        self.assertFalse(transcript.timed)
        write_text(os.path.join(self.dir, "ep.srt"), "1\n00:00:00,000 --> 00:00:02,000\nhi\n")
        self.assertTrue(find_sidecar(audio).endswith(".srt"))
        self.assertIsNone(find_sidecar(os.path.join(self.dir, "other.mp3")))

    def test_cache_tag_changes_when_edited(self):
        path = os.path.join(self.dir, "ep.srt")
        write_text(path, "1\n00:00:00,000 --> 00:00:02,000\nhi\n")
        first = cache_tag(path)
        time.sleep(0.01)
        write_text(path, "1\n00:00:00,000 --> 00:00:02,000\nhi again\n")
        self.assertNotEqual(first, cache_tag(path))

    def test_round_trip(self):
        t = Transcript("sidecar", [Word("hi", 0.0, 0.3)], 0.3)
        self.assertEqual(Transcript.from_dict(t.to_dict()), t)


if __name__ == "__main__":
    unittest.main()
