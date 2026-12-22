"""
File: tests/test_guide.py

Purpose
-------
Verify documents/guide.py, the 200-level reading guide: level 0 is empty, every level from 1 to 200
  gives a different guide on a project with enough findings, each 40-step band uses its own voice,
  the within-band knobs (file roles, line numbers, docstrings) switch on at their steps, findings
  grow with the level, private names are hidden, out-of-range levels are refused, and the Tour opens
  with a "How it fits together" paragraph (start file, how it is used, each folder's role, where the
  tests are) followed by one short bullet per file, each ending on a whole clause, and the Tour,
  Orientation, and Task map give one row or bullet per file with its classes and functions named
  inside it.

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
        self.assertEqual(len(set(outputs)), MAX_LEVEL + 1)

    def test_each_band_has_its_voice(self):
        scan = self.big_project()
        for band, (name, _intent) in enumerate(VOICES):
            with self.subTest(voice=name):
                self.assertIn(f"**{name}:**", reading_guide(scan, band * BAND + 1))
        self.assertIn("| To work on | Open |", reading_guide(scan, 2 * BAND + 1))
        self.assertIn("| File | Line | Kind | Signature | Description |", reading_guide(scan, MAX_LEVEL))

    def test_knobs_switch_on_in_order(self):
        scan = self.big_project()
        ref = 4 * BAND + 1                           # Reference voice, step 0
        self.assertIn("| `mod0.py` |  | Function |", reading_guide(scan, ref + 19))
        self.assertIn("| `mod0.py` | 2 | Function |", reading_guide(scan, ref + 20))
        self.assertNotIn("Compute item", reading_guide(scan, ref + 29))
        self.assertIn("Compute item", reading_guide(scan, ref + 30))

    def test_file_roles_switch_on_at_step_ten(self):
        self.write({"run.py": '"""Tiny."""\nif __name__ == "__main__": pass\n', "config.toml": "x = 1\n"})
        scan = scan_project(self.root)
        self.assertNotIn("config.toml", reading_guide(scan, 10))
        self.assertIn("`config.toml`: TOML configuration.", reading_guide(scan, 11))

    def test_findings_grow_and_hide_private_names(self):
        scan = self.big_project()
        rows = [reading_guide(scan, level).count("\n| ") for level in range(BAND * 4 + 1, MAX_LEVEL + 1)]
        self.assertEqual(rows, sorted(rows))
        self.assertNotIn("_hidden", reading_guide(scan, MAX_LEVEL))

    def test_small_project_plateaus_without_inventing(self):
        self.write({"run.py": '"""Tiny."""\nif __name__ == "__main__": pass\n'})
        scan = scan_project(self.root)
        self.assertEqual(reading_guide(scan, 5), reading_guide(scan, 6))
        self.assertIn("Tiny.", reading_guide(scan, 200))

    def test_describe_level_names_the_voice_and_knobs(self):
        self.assertEqual(describe_level(0), "0: broadest README; no code guide.")
        self.assertTrue(describe_level(1).startswith("1: Tour.") and describe_level(1).endswith("Up to 1 finding."))
        self.assertIn("with file roles, line numbers, docstrings.", describe_level(200))
        with self.assertRaises(ValueError):
            describe_level(201)

    def test_tour_opens_with_how_it_fits_together(self):
        self.write({"run.py": '"""Start the notes tool."""\nimport argparse\nimport lib.store\nif __name__ == "__main__": pass\n',
                    "lib/store.py": '"""Keep the notes on disk: one file per day, never overwritten, with a ' + "very " * 30 + 'long tail."""\n',
                    "tests/test_store.py": "def test_a(): pass\n"})
        tour = reading_guide(scan_project(self.root), 20)
        self.assertIn("**How it fits together:** You start the program with `run.py`, which you run from the command line. "
                      "The work is split between `lib/` (keep the notes on disk). The automated checks are in `tests/`.", tour)
        self.assertIn("- `lib/store.py`: Keep the notes on disk.", tour)
        bullets = [line for line in tour.splitlines() if line.startswith("- ")]
        self.assertTrue(bullets and all(len(line) < 140 for line in bullets), "one short line per finding")

    def test_first_three_voices_give_one_row_per_file(self):
        scan = self.big_project()
        task_map = reading_guide(scan, 2 * BAND + 15)
        rows = [line for line in task_map.splitlines() if line.startswith("| ") and "`mod" in line]
        self.assertEqual(len(rows), 6, "one row per module, its functions named inside it")
        self.assertIn("`f0_0`, `f0_1`", task_map)
        orientation = reading_guide(scan, BAND + 25)
        self.assertIn("| Open | What it is | Inside |", orientation)
        self.assertIn("`f0_0` (2)", orientation, "line numbers appear in the Inside cell once that knob is on")

    def test_out_of_range(self):
        scan = self.big_project()
        for bad in (-1, MAX_LEVEL + 1):
            with self.assertRaises(ValueError):
                reading_guide(scan, bad)


if __name__ == "__main__":
    unittest.main()
