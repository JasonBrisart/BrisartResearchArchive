"""
File: tests/test_window.py

Purpose
-------
Verify the window's helpers in gui/window.py without a display: moving a section to a new
  position, the Sections list lines, the question asked before a build, and the message shown
  after it. A stand-in tkinter is installed for the import, so these run on any Python.

Communication / relationships
-----------------------------
Imports tests/support.py (puts the application on sys.path), gui/window.py (moved, section_rows,
  confirm_text, finished_text), and documents/preferences.py (ReadmeOptions, TITLES).

Settings / parameters
---------------------
None; the stand-in tkinter modules are unittest.mock objects removed again after the import.

Edge cases
----------
Positions past either end are clamped, and an index outside the list leaves the order unchanged.

Known limitations
-----------------
No widget is created: the real window, its tabs, and its dialogs are checked by eye.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_window.py -v
"""

from pathlib import Path
from unittest import mock
import sys
import unittest

import support  # noqa: F401  (puts the application folder on sys.path)
from documents.preferences import ReadmeOptions, TITLES

_STAND_IN = {name: mock.MagicMock() for name in ("tkinter", "tkinter.ttk", "tkinter.filedialog", "tkinter.messagebox")}
with mock.patch.dict(sys.modules, _STAND_IN):
    sys.modules.pop("gui.window", None)
    from gui.window import audience_text, confirm_text, finished_text, moved, section_rows


class WindowHelperTests(unittest.TestCase):
    def test_moved_places_a_section_and_clamps(self):
        self.assertEqual(moved(TITLES, 5, 1)[:2], ("Usage", "Overview"))
        self.assertEqual(moved(TITLES, 0, 14)[-1], "Overview")
        self.assertEqual(moved(TITLES, 0, 99)[-1], "Overview")
        self.assertEqual(moved(TITLES, 3, 0)[0], "Requirements")
        self.assertEqual(moved(TITLES, 40, 1), TITLES)
        self.assertEqual(sorted(moved(TITLES, 2, 7)), sorted(TITLES))

    def test_section_rows_show_inclusion_and_position(self):
        rows = section_rows(TITLES[:2], {"Quick Start"})
        self.assertEqual(rows, ["[ ]  1. Overview", "[x]  2. Quick Start"])

    def test_confirmation_names_files_replacements_and_settings(self):
        options = ReadmeOptions(TITLES[:-1], detail=40, wording=180)
        text = confirm_text(Path("/out"), True, options, ["README_DRAFT.md"])
        for expected in ("README_ANALYSIS.md", "in every folder", "already exist and will be replaced: README_DRAFT.md",
                         "13 sections (1 left out), Custom audience (detail 40, wording 180)", "never changed"):
            self.assertIn(expected, text)
        self.assertNotIn("replaced", confirm_text(Path("/out"), False, ReadmeOptions(), []))

    def test_audience_line_names_the_preset_or_custom(self):
        self.assertTrue(audience_text(20, 20).startswith("Newcomer (detail 20, wording 20): Someone who has never"))
        self.assertEqual(audience_text(200, 0), "Custom (detail 200, wording 0): a combination set by hand.")

    def test_finished_message_counts_folder_drafts(self):
        paths = [Path("/out/README_DRAFT.md"), Path("/out/a.md"), Path("/out/b.json"), Path("/out/x/README_DRAFT.md")]
        self.assertIn("Wrote 4 files", finished_text(paths))
        self.assertIn("including 1 folder draft.", finished_text(paths))
        self.assertNotIn("including", finished_text(paths[:3]))


if __name__ == "__main__":
    unittest.main()
