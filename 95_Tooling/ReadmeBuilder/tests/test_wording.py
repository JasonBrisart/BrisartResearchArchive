"""
File: tests/test_wording.py

Purpose
-------
Verify documents/wording.py, the 0-200 wording slider: position 100 writes the standard wording
  with nothing added; sliding left within a voice explains more of the words the draft actually
  uses and never a word it does not use; sliding right adds technical notes in threshold order;
  each 40-position band has its own voice for the fixed sentences; the line under the slider
  describes each position; levels outside 0-200 are refused; and no voice states a fact more
  strongly than the scan found it (the offline phrases never say the code cannot reach a network,
  and every test_count phrase says the tests were counted, not run); and the word list is folded
  in a <details> block and leaves out words that appear only in code blocks. described turns an
  instruction into a description, and a second verb joined by "and" with it, while nouns such as
  "Set of helpers" and "its path and name." stay as they are.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), documents/wording.py, documents/readme.py (build_readme),
  documents/preferences.py (ReadmeOptions), and project/scan.py (scan_project).

Settings / parameters
---------------------
sample() writes a small documented command-line project with a test, a changelog, and no network
  imports, so most phrases, terms, and notes have something to show. The test that counts the
  explained words at position 0 adds a lib/ folder of two modules, so "module" is among the words
  used whatever the tests folder's own summary says.

Edge cases
----------
A term is listed only when it occurs in the finished draft, so a project without tests never gets
  "test" explained.

Known limitations
-----------------
Checks which explanations and notes appear and in what order, not how well the prose reads.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_wording.py -v
"""

import re
import unittest

from support import ProjectCase
from documents import wording
from documents.preferences import ReadmeOptions
from documents.readme import build_readme
from project.scan import scan_project


class WordingTests(ProjectCase):
    def test_instructions_become_descriptions_and_nouns_stay(self):
        for given, expected in (("Run the tool.", "Runs the tool."), ("Be the one place.", "Is the one place."),
                                ("Carry text over.", "Carries text over."), ("Verify the scan.", "Verifies the scan."),
                                ("Set of helpers.", "Set of helpers."), ("Python source", "Python source"),
                                ("The desktop window.", "The desktop window."), ("run lower case", "run lower case"),
                                ("Decide which files to read, and draw the tree.", "Decides which files to read, and draws the tree."),
                                ("Scan it once and hold the result.", "Scans it once and holds the result."),
                                ("Check the path and name.", "Checks the path and name."),
                                ("Read a list and list of names.", "Reads a list and list of names."),
                                ("Python source and run it", "Python source and run it")):
            with self.subTest(given=given):
                self.assertEqual(wording.described(given), expected)

    def sample(self):
        self.write({
            "run.py": '"""\nPurpose\n-------\nSort lab notes into dated folders for a small team.\n"""\n'
                      "import argparse\np = argparse.ArgumentParser()\np.add_argument('folder', help='Notes folder.')\n"
                      "if __name__ == '__main__':\n    p.parse_args()\n",
            "tests/test_run.py": "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n",
            "CHANGELOG.md": "# Changes\n\n## [1.0.0] - First\n",
        })
        return scan_project(self.root)

    def text(self, scan, level):
        return build_readme(scan, ReadmeOptions(wording=level)).text

    def test_default_adds_nothing(self):
        scan = self.sample()
        text = self.text(scan, 100)
        self.assertEqual(text, build_readme(scan).text)
        self.assertNotIn("### Words used in this README", text)
        self.assertNotIn("### Technical notes", text)
        self.assertIn("Works offline: none of its code imports a network module", text)

    def test_left_explains_more_words_and_only_words_used(self):
        self.sample()
        self.write({"lib/helpers.py": '"""\nPurpose\n-------\nNote sorting helpers for the lab.\n"""\n',
                    "lib/dates.py": '"""\nPurpose\n-------\nDate parsing helpers for the lab.\n"""\n'})
        scan = scan_project(self.root)      # a folder of two modules, so the README speaks of Python modules
        counts = []
        for level in range(0, 100):
            text = self.text(scan, level)
            block = text.split("### Words used in this README", 1)[1].split("\n## ", 1)[0] if "### Words used" in text else ""
            words = re.findall(r"^\| ([^|]+?) \| ", block, flags=re.M)[1:]
            counts.append(len(words))
            for word in words:
                rank, _word, pattern, _meaning = next(term for term in wording.TERMS if term[1] == word)
                self.assertGreaterEqual(rank, level, word)
                self.assertTrue(re.search(pattern, text.replace(block, ""), flags=re.I), word)
        for level in range(1, 100):      # within one voice; a plainer voice can stop using a word altogether
            if wording.band_of(level) == wording.band_of(level - 1):
                self.assertLessEqual(counts[level], counts[level - 1], f"level {level}")
        self.assertGreaterEqual(counts[0], 20)
        self.assertNotIn("| pytest |", self.text(scan, 0), "pytest is not used by this project")

    def test_right_adds_technical_notes_in_order(self):
        scan = self.sample()
        notes = [self.text(scan, level).count("\n- ", self.text(scan, level).find("### Technical notes"))
                 if "### Technical notes" in self.text(scan, level) else 0 for level in (101, 104, 105, 150, 200)]
        self.assertEqual(notes, sorted(notes))
        self.assertIn("Nothing was run", self.text(scan, 101))
        self.assertNotIn("The overview comes from", self.text(scan, 104))
        self.assertIn("The overview comes from `run.py`.", self.text(scan, 105))
        self.assertIn("by ReadmeBuilder", self.text(scan, 200))

    def test_each_band_has_its_own_voice(self):
        scan = self.sample()
        texts = [self.text(scan, band * wording.BAND + 1) for band in range(len(wording.VOICES))]
        for band, text in enumerate(texts):
            with self.subTest(voice=wording.VOICES[band][0]):
                self.assertIn(wording.PHRASES["offline_feature"][band], text)
        self.assertIn("Open a terminal (the window where you type commands)", texts[0])
        self.assertEqual(len({wording.say("check_works", band * 40 + 1, command="x") for band in range(5)}), 5)

    def test_describe_level_and_limits(self):
        self.assertIn("100: Balanced.", wording.describe_level(100))
        self.assertIn("Plain", wording.describe_level(0))
        self.assertIn("Explains up to 45 common words", wording.describe_level(0))
        self.assertIn(f"Adds up to {len(wording.NOTE_THRESHOLDS)} of", wording.describe_level(200))
        self.assertEqual(wording.band_of(200), 4)
        for bad in (-1, 201, 1.5, True):
            with self.assertRaises(ValueError):
                wording.describe_level(bad)

    def test_note_thresholds_match_the_notes(self):
        scan = self.sample()
        self.assertEqual(tuple(threshold for threshold, _text in wording._notes(scan)), wording.NOTE_THRESHOLDS)
        ranks = [rank for rank, *_rest in wording.TERMS]
        self.assertEqual(len(ranks), len(set(ranks)), "one term per rank, so each tick adds at most one word")

    def test_plain_voices_claim_no_more_than_the_scan_found(self):
        for key in ("offline_feature", "network_glance"):
            for phrase in wording.PHRASES[key]:
                with self.subTest(phrase=phrase):
                    self.assertNotRegex(phrase.lower(), r"does not use the internet|cannot|never connects")
        for band, phrase in enumerate(wording.PHRASES["test_count"]):
            with self.subTest(band=band):
                self.assertIn("{count}", phrase)
                self.assertRegex(phrase, r"not run|no run is recorded|does not record a run")

    def test_word_list_is_folded_and_ignores_words_only_in_code(self):
        block = wording.glossary("Run this:\n\n```bash\npython -m pytest\n```\n\nThe changelog lists versions.", 10)
        self.assertIn("<details>\n<summary>Show the 2 words this README explains</summary>", block)
        self.assertNotIn("pytest", block, "a word only inside a code block is not explained")
        self.assertIn("| changelog |", block)

    def test_test_count_sentence_follows_the_voice(self):
        scan = self.sample()
        self.assertIn("The project comes with 1 test in 1 test file. They were counted by reading the files, not run",
                      self.text(scan, 10))
        self.assertIn("1 test in 1 test file, counted from the source, not run here.", self.text(scan, 100))


if __name__ == "__main__":
    unittest.main()
