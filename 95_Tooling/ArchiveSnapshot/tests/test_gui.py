"""
File: tests/test_gui.py

Purpose
-------
Run tests/gui_scenario.py, which builds the real ArchiveSnapshot window on a stand-in for tkinter and
  presses its buttons, and fail with the scenario's output if any check in it fails.

Communication / relationships
-----------------------------
Starts tests/gui_scenario.py in its own Python process with ARCHIVE_SNAPSHOT_STATE_DIR pointing at a
  temporary folder, so the stand-in tkinter never leaks into other tests and no real settings are touched.
  Run by unittest discovery and by pytest in .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
A 120-second limit on the scenario.

Edge cases
----------
The scenario needs no display and no tkinter, so it runs on the test servers. It also proves that
  the ui/ modules import cleanly.

Known limitations
-----------------
This does not replace opening the window on a real display with real Tk.

Examples
--------
    python -m unittest tests.test_gui
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from support import APP_ROOT


class GuiScenarioTest(unittest.TestCase):
    def test_the_window_builds_and_every_button_does_what_it_should(self):
        with tempfile.TemporaryDirectory() as state:
            env = dict(os.environ)
            env["ARCHIVE_SNAPSHOT_STATE_DIR"] = state
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("gui_scenario.py"))],
                cwd=str(APP_ROOT), env=env, capture_output=True, text=True, timeout=120,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertRegex(result.stdout.strip().splitlines()[-1], r"^OK \d+ checks$")


if __name__ == "__main__":
    unittest.main()
