"""
File: tests/test_guide.py

Purpose
-------
Verify documents/guide.py, the 200-level reading guide: level 0 is empty, every level from 41 to
  200 gives a different guide on a project with enough findings, each 40-step band uses its own voice,
  the within-band knobs (file roles, line numbers, docstrings) switch on at their steps, findings
  grow with the level, private names are hidden, out-of-range levels are refused, the Tour (levels
  1-40) says only what the program is, how to use it, what it is for, and what to keep in mind
  (never a Python version requirement), leaves out what it is when asked to, and is the same at
  every level and for a library as well as a program, Orientation and Task map give one row per
  file with its classes and functions named inside it, every file gets its first part before any
  file gets more (the last files are never left empty) and says how many more it has, and the
  Walkthrough names each file once.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), documents/guide.py, project/scan.py.

Settings / parameters
---------------------
big_project() writes 6 modules with 40 public functions each plus data files: over 240 findings.

Edge cases
----------
A tiny project reaches a plateau; the guide stays valid and never invents findings.

Known limitations
-----------------
Checks structure and distinctness, not how well the prose reads.

Examples
--------
    python -m unittest tests.test_guide
"""

import unittest

from support import ProjectCase
from documents.guide import BAND, MAX_LEVEL, VOICES, describe_level, findings, reading_guide
from project.scan import scan_project


class GuideTests(ProjectCase):
    def big_project(self):
        files = {"run.py": '"""Start the lab tool."""\nimport mod0\nif __name__ == "__main__": pass\n',
                 "data/table.csv": "a,b\n", "config.toml": "x = 1\n"}
        for m in range(6):
            body = f'"""Module {m} does part {m}."""\n' + "".join(
                f'def f{m}_{i}(a, b=1):\n    """Compute item {i}."""\n\n' for i in range(40)) + "def _hidden(): pass\n"
            files[f"mod{m}.py"] = body
        self.write(files)
        return scan_project(self.root)

    def test_every_level_is_different(self):
        scan = self.big_project()
        outputs = [reading_guide(scan, level) for level in range(MAX_LEVEL + 1)]
        self.assertEqual(outputs[0], "")
        self.assertEqual(len(set(outputs[1:BAND + 1])), 1, "the Tour says the same three things at every level")
        self.assertEqual(len(set(outputs[BAND + 1:])), MAX_LEVEL - BAND, "every level from 41 adds something")

    def test_each_band_has_its_voice(self):
        scan = self.big_project()
        self.assertTrue(reading_guide(scan, 1).startswith("### In short\n"))
        for band, (name, _intent) in list(enumerate(VOICES))[1:]:
            with self.subTest(voice=name):
                self.assertIn(f"**{name}:**", reading_guide(scan, band * BAND + 1))
        self.assertIn("| What it does | Open |", reading_guide(scan, 2 * BAND + 1))
        self.assertIn("| File | Line | Kind | Signature | Description |", reading_guide(scan, MAX_LEVEL))

    def test_knobs_switch_on_in_order(self):
        scan = self.big_project()
        ref = 4 * BAND + 1                           # Reference voice, step 0
        self.assertIn("| `mod0.py` |  | Function |", reading_guide(scan, ref + 19))
        self.assertIn("| `mod0.py` | 2 | Function |", reading_guide(scan, ref + 20))
        self.assertNotIn("Computes item", reading_guide(scan, ref + 29))
        self.assertIn("Computes item", reading_guide(scan, ref + 30))

    def test_file_roles_switch_on_at_step_ten(self):
        self.write({"run.py": '"""Tiny."""\nif __name__ == "__main__": pass\n', "config.toml": "x = 1\n"})
        scan = scan_project(self.root)
        self.assertNotIn("config.toml", reading_guide(scan, BAND + 10))
        self.assertIn("| `config.toml` | TOML configuration |", reading_guide(scan, BAND + 11))

    def test_findings_grow_and_hide_private_names(self):
        scan = self.big_project()
        rows = [reading_guide(scan, level).count("\n| ") for level in range(BAND * 4 + 1, MAX_LEVEL + 1)]
        self.assertEqual(rows, sorted(rows))
        self.assertNotIn("_hidden", reading_guide(scan, MAX_LEVEL))

    def test_small_project_plateaus_without_inventing(self):
        self.write({"run.py": '"""Tiny."""\nif __name__ == "__main__": pass\n'})
        scan = scan_project(self.root)
        self.assertEqual(reading_guide(scan, BAND + 5), reading_guide(scan, BAND + 6))
        self.assertIn("Tiny.", reading_guide(scan, 200))

    def test_describe_level_names_the_voice_and_knobs(self):
        self.assertEqual(describe_level(0), "0: broadest README; no code guide.")
        self.assertTrue(describe_level(1).startswith("1: Tour. What the program is, how to use it, what it is for, and what to keep in mind")
                        and describe_level(1).endswith("The same at every level from 1 to 40."))
        self.assertTrue(describe_level(41).endswith("Every file, with up to 41 names inside them."))
        self.assertIn("and file roles, line numbers, docstrings.", describe_level(200))
        with self.assertRaises(ValueError):
            describe_level(201)

    def test_tour_says_what_how_and_what_for_and_nothing_else(self):
        self.write({"run.py": '"""\nPurpose\n-------\nTurn a folder of notes into one printable booklet. It also sorts them.\n\n'
                              'Known limitations\n-----------------\nNeeds Python 3.10 or newer.\nReads Markdown notes only; '
                              'Word and PDF files are skipped, which matters for scanned notebooks.\n\n'
                              'Examples\n--------\n    python run.py\n    python run.py notes --merge\n"""\n'
                              'import argparse\nimport tkinter\nimport lib.store\nif __name__ == "__main__": pass\n',
                    "lib/store.py": '"""Keep the notes on disk."""\n', "lib/markdown.py": '"""Write Markdown."""\n',
                    "tests/test_store.py": "def test_a(): pass\n"})
        self.assertEqual(reading_guide(scan_project(self.root), 20),
                         "### In short\n\n"
                         "**What it is:** Turns a folder of notes into one printable booklet.\n\n"
                         "**How to use it:** Run `python run.py` to open its window, or add arguments to use it from the "
                         "command line, for example `python run.py notes --merge`.\n\n"
                         "**What it is for:** Writing and checking project documentation.\n\n"
                         "**Keep in mind:** Reads Markdown notes only; Word and PDF files are skipped, which matters "
                         "for scanned notebooks.", "a Python version requirement is left to Requirements")
        self.assertNotIn("What it is:", reading_guide(scan_project(self.root), 20, describe=False),
                         "a README whose Overview says what it is does not say it twice")

    def test_tour_of_a_library_and_of_a_bare_project(self):
        self.write({"lib/store.py": '"""Keep the notes on disk."""\n'})
        tour = reading_guide(scan_project(self.root), 1)
        self.assertIn("**How to use it:** Import it from your own Python code", tour)
        self.assertIn("**What it is for:** Use from other Python programs.", tour)
        self.assertNotIn("lib/store.py", tour, "files are left to the later voices")

    def test_first_three_voices_give_one_row_per_file(self):
        scan = self.big_project()
        task_map = reading_guide(scan, 2 * BAND + 15)
        rows = [line for line in task_map.splitlines() if line.startswith("| ") and "`mod" in line]
        self.assertEqual(len(rows), 6, "one row per module, its functions named inside it")
        self.assertIn("`f0_0`, `f0_1`", task_map)
        orientation = reading_guide(scan, BAND + 25)
        self.assertIn("| Open | What it is | Inside |", orientation)
        self.assertIn("`f0_0` (2)", orientation, "line numbers appear in the Inside cell once that knob is on")

    def test_every_file_gets_its_main_parts_before_any_gets_more(self):
        scan = self.big_project()
        for level in (2 * BAND + 1, 2 * BAND + 20, BAND + 5):
            rows = [line for line in reading_guide(scan, level).splitlines() if "`mod" in line]
            for m in range(6):
                with self.subTest(level=level, module=m):
                    self.assertIn(f"`f{m}_0`", rows[m], "the last file gets its first part too")
        task_map = reading_guide(scan, 2 * BAND + 20)
        self.assertIn("`f0_16`, and 23 more |", task_map, "a file says how many names it has beyond the ones shown")
        self.assertIn("| Module 5 does part 5 | `mod5.py` | `f5_0`", task_map)

    def test_walkthrough_names_each_file_once(self):
        walkthrough = reading_guide(self.big_project(), 3 * BAND + 1)
        self.assertEqual(walkthrough.count("**`mod3.py`**"), 1)
        self.assertIn("- Function `f3_0(a, b=1)`", walkthrough)

    def test_out_of_range(self):
        scan = self.big_project()
        for bad in (-1, MAX_LEVEL + 1):
            with self.assertRaises(ValueError):
                reading_guide(scan, bad)


if __name__ == "__main__":
    unittest.main()
