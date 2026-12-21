"""
File: tests/test_window.py

Purpose
-------
Verify the window in gui/window.py without a display: moving a section to a new position, the
  Sections list lines, the question asked before a build, the audience line, the template line,
  the Preview's Changes page, the message shown after a build, and that run_gui builds the whole
  window, every tab, menu, and control, without an error. A stand-in tkinter is installed for
  the import, so these run on any Python.

Communication / relationships
-----------------------------
Imports tests/support.py (puts the application on sys.path), gui/window.py (run_gui, moved,
  section_rows, confirm_text, audience_text, template_text, diff_text, finished_text), and
  documents/preferences.py (ReadmeOptions, TITLES).

Settings / parameters
---------------------
The stand-in tkinter modules are unittest.mock objects removed again after the import, except
  that IntVar, StringVar, and BooleanVar are _Variable, which holds a value and calls its traces
  so the window's slider and audience logic runs as it would.

Edge cases
----------
Positions past either end are clamped, and an index outside the list leaves the order unchanged.

Known limitations
-----------------
No real widget is created: layout, drawing, and clicks are checked by eye.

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

class _Variable:
    """A stand-in tkinter variable that holds a value and calls its traces, so the window can be built."""

    def __init__(self, master=None, value=None):
        self.value, self.traces = value, []

    def get(self):
        return self.value

    def set(self, value):
        self.value = value
        for trace in self.traces:
            trace()

    def trace_add(self, _mode, callback):
        self.traces.append(callback)


_STAND_IN = {name: mock.MagicMock() for name in ("tkinter", "tkinter.ttk", "tkinter.filedialog", "tkinter.messagebox")}
_STAND_IN["tkinter"].IntVar = _STAND_IN["tkinter"].StringVar = _STAND_IN["tkinter"].BooleanVar = _Variable
with mock.patch.dict(sys.modules, _STAND_IN):
    sys.modules.pop("gui.window", None)
    from gui import window
    from gui.window import audience_text, confirm_text, diff_text, finished_text, moved, section_rows, template_text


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

    def test_template_and_diff_lines(self):
        self.assertEqual(template_text(None), "Template: none (the standard layout).")
        self.assertEqual(template_text("/lab/house.md"), "Template: house.md (/lab/house.md).")
        self.assertIn("whole draft is new", diff_text(Path("/p/README.md"), "", False))
        self.assertIn("matches", diff_text(Path("/p/README.md"), "", True))
        self.assertEqual(diff_text(Path("/p/README.md"), "-a\n+b\n", True), "-a\n+b\n")

    def test_the_window_builds_with_every_control_wired(self):
        with mock.patch.dict(sys.modules, _STAND_IN):
            window.run_gui()

    def test_finished_message_counts_folder_drafts(self):
        paths = [Path("/out/README_DRAFT.md"), Path("/out/a.md"), Path("/out/b.json"), Path("/out/x/README_DRAFT.md")]
        self.assertIn("Wrote 4 files", finished_text(paths))
        self.assertIn("including 1 folder draft.", finished_text(paths))
        self.assertNotIn("including", finished_text(paths[:3]))


if __name__ == "__main__":
    unittest.main()
