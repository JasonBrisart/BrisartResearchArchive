"""
File: tests/test_window.py

Purpose
-------
Verify the window in gui/window.py without a display: moving a section to a new position, the
  Sections list lines, the questions asked before writing and before an existing README.md is
  replaced, the line under the Write choice, the Preview's summary page and its kept-text warning,
  the project chooser's rows, first selection, and intro line, the error message after a failed
  search, scan, or write, the audience line, the template line,
  the Preview's Changes page, the message shown after a build, the progress line, bar, and run
  messages, and that run_gui builds the whole window, every tab, menu, and control, without an
  error. WindowRunTests drive the window's run machinery through the stand-in: a preview that
  reports how long it took, Cancel stopping a run with nothing written, and failed projects
  selected in the list. A stand-in tkinter is installed for
  the import, so these run on any Python.

Communication / relationships
-----------------------------
Imports tests/support.py (puts the application on sys.path), gui/window.py (run_gui, moved,
  section_rows, confirm_text, replace_text, choice_text, plan_summary, project_choices,
  projects_intro, no_projects_text, error_text, audience_text, template_text, diff_text,
  finished_text, progress_line, bar_value, ready_text, stopped_text, failed_text, count_text),
  documents/build.py (Plan, ProjectsFailed), project/parallel.py (Progress), project/files.py
  (FoundProject), and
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
import time
import unittest

import support  # noqa: F401  (puts the application folder on sys.path)
from support import ProjectCase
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
    from gui.window import (audience_text, bar_value, choice_text, confirm_text, count_text, diff_text, error_text,
                            failed_text, finished_text, moved, no_projects_text, plan_summary, progress_line,
                            project_choices, projects_intro, ready_text, replace_text, section_rows, stopped_text,
                            template_text)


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

    def test_confirmation_names_files_folders_and_settings(self):
        options = ReadmeOptions(TITLES[:-1], detail=40, wording=180)
        plan = [(Path("/out/README.md"), ""), (Path("/out/lib/README.md"), ""), (Path("/out/lib/deep/README.md"), "")]
        text = confirm_text(plan, options)
        for expected in ("Write these files into", "  README.md", "and 2 files in the folders inside it",
                         "13 sections (1 left out), Custom audience (detail 40, wording 180)"):
            self.assertIn(expected, text)
        self.assertNotIn("folders inside", confirm_text(plan[:1], ReadmeOptions()))

    def test_replacing_a_readme_is_asked_plainly(self):
        one = replace_text([Path("/p/README.md")])
        self.assertTrue(one.startswith("This README.md already exists:"))
        self.assertIn("Replace it with the new version? Yes replaces; No cancels and writes nothing.", one)
        many = replace_text([Path(f"/p/{n}/README.md") for n in range(10)])
        self.assertIn("These 10 README.md files already exist", many)
        self.assertIn("and 2 more", many)

    def test_the_write_choice_says_what_will_happen(self):
        self.assertEqual(choice_text(True, False, False), "Writes README.md into the project folder. "
                         "You are asked before any existing README.md is replaced.")
        self.assertIn("and every folder inside it, with README_DRAFT.md", choice_text(True, True, True))
        self.assertIn("your README.md is not touched. Every folder also gets its own README_DRAFT.md.",
                      choice_text(False, True, False))

    def test_the_preview_summary_lists_new_and_replaced_files(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "README.md").write_text("old\n", encoding="utf-8")
            summary = plan_summary([(root / "README.md", "# New\n\n> **To do:** Say more.\n"),
                                    (root / "lib" / "README.md", "# lib/\n")])
        self.assertIn("README.md       replaces your README.md (you are asked first); 3 lines, 1 To do", summary)
        self.assertIn("lib/README.md   new; 1 line", summary)
        self.assertIn("2 files: 1 new, 1 replacing an existing file.", summary)
        self.assertIn("1 To do marker left to fill in.", summary)
        self.assertEqual(plan_summary([]), "Nothing would be written.")

    def test_errors_say_whether_anything_changed(self):
        self.assertIn("Nothing was changed; every file is as it was before.", error_text("done", OSError("disk full")))
        self.assertIn("Could not read the project: missing\n\nNothing was written.", error_text("preview", OSError("missing")))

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

    def test_the_project_chooser_selects_top_level_projects(self):
        from project.files import FoundProject
        base = Path("/lab")
        found = [FoundProject(base, ("pyproject.toml",)), FoundProject(base / "a", ("run.py",)),
                 FoundProject(base / "a" / "plugin", ("pyproject.toml",), base / "a"), FoundProject(base / "b", ("version.py",))]
        rows, selected = project_choices(base, found)
        self.assertEqual(rows, [".   (pyproject.toml)", "a   (run.py)", "a/plugin   (pyproject.toml; inside a)", "b   (version.py)"])
        self.assertEqual(selected, [1, 3], "the searched folder and nested projects start unselected")
        self.assertEqual(project_choices(base, found[:1])[1], [0], "a lone project is selected")
        intro = projects_intro(base, found)
        self.assertTrue(intro.startswith("Found 4 projects. 2 top-level projects are selected."))
        self.assertIn("The folder you searched (.) is a project too", intro)
        self.assertIn("1 sits inside another project and is not selected", intro)
        self.assertIn("Add Folder", no_projects_text(base))
        self.assertIn("No folder was added.", error_text("found", OSError("denied")))

    def test_the_preview_summary_warns_about_lost_kept_text(self):
        from documents.build import Plan
        plan = Plan([(Path("/nowhere/README.md"), "# New\n")], [(Path("/nowhere/README.md"), ("ci", "publish"))])
        summary = plan_summary(plan)
        self.assertIn("Warning: this run would drop text you marked to keep:", summary)
        self.assertIn("kept blocks ci, publish would be dropped", summary)

    def test_finished_message_counts_folder_drafts(self):
        paths = [Path("/out/README_DRAFT.md"), Path("/out/a.md"), Path("/out/b.json"), Path("/out/x/README_DRAFT.md")]
        self.assertIn("Wrote 4 files", finished_text(paths))
        self.assertIn("including 1 in the folders inside it.", finished_text(paths))
        self.assertNotIn("including", finished_text(paths[:3]))

    def test_progress_and_run_messages(self):
        from documents.build import Plan, ProjectsFailed
        from project.parallel import Progress
        self.assertEqual(progress_line("planned", None, 75), "Scanning · 1:15")
        running = Progress("Scanning", 12, 29, ("tool_12", "tool_13"), ("tool_04",), 14)
        self.assertEqual(progress_line("planned", running, 99), "Scanning 12/29 · tool_12, tool_13 · 0:14 · 1 failed")
        self.assertAlmostEqual(bar_value(running), 100 * 12 / 29)
        self.assertIsNone(bar_value(Progress("Looking for projects", 3, 0)), "no total: the bar only shows activity")
        plan = Plan([(Path("/p/README.md"), "x")])
        plan.modules, plan.reused = 1334, 1300
        self.assertEqual(ready_text(plan, 8), "Preview ready in 0:08: 1 file would be written (1,300 of 1,334 Python "
                                              "files reused from the last scan). Nothing has been written.")
        self.assertEqual(stopped_text(3725), "Stopped after 1:02:05. Nothing was written.")
        failed = failed_text(ProjectsFailed([(Path("/lab/a"), "boom"), (Path("/lab/b"), "bad")], 29))
        self.assertTrue(failed.startswith("2 of 29 projects could not be read, so nothing was written:\n  /lab/a: boom"))
        self.assertIn("The 2 folders that failed are selected in the Projects list. Press Delete to remove them", failed)
        self.assertIn("none yet", count_text(0))
        self.assertEqual(count_text(29), "Project folders (29): one collection README covering all 29.")


class WindowRunTests(ProjectCase):
    """The window's run machinery, driven through the stand-in: start, progress, Cancel, results, and failures."""

    def open_window(self):
        tk = _STAND_IN["tkinter"]
        tk.reset_mock()
        tk.Listbox.return_value.get.return_value = [str(self.root)]
        made = []
        original = _Variable.__init__

        def recording(variable, master=None, value=None):
            original(variable, master, value)
            made.append(variable)
        with mock.patch.object(_Variable, "__init__", recording), mock.patch.dict(sys.modules, _STAND_IN):
            window.run_gui()
        commands = [call.kwargs["command"] for call in tk.Button.return_value.config.call_args_list if "command" in call.kwargs]
        status = next(variable for variable in made if str(variable.value).startswith("Add one project folder"))
        preview, _build, stop = commands[-3:]
        return tk, preview, stop, status

    def drain(self, tk):
        """Run every after() callback the window scheduled until it schedules none."""
        after = tk.Tk.return_value.after
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            callbacks = [call.args[1] for call in after.call_args_list if len(call.args) > 1]
            after.reset_mock()
            if not callbacks:
                return
            for callback in callbacks:
                callback()
            time.sleep(0.02)
        self.fail("the window never finished the run")

    def test_a_preview_runs_and_reports_how_long_it_took(self):
        self.write({"run.py": '"""Sort notes."""\nif __name__ == "__main__": pass\n'})
        tk, preview, _stop, status = self.open_window()
        preview()
        self.drain(tk)
        self.assertTrue(status.value.startswith("Preview ready in 0:0"), status.value)

    def test_cancel_stops_the_run_and_writes_nothing(self):
        # the window was imported inside a patched sys.modules, so it holds its own copy of project/parallel.py
        parallel = window.cancel_run.__globals__
        Progress, check_cancelled = parallel["Progress"], parallel["check_cancelled"]

        def slow(*_args, progress=None, **_kwargs):
            for step in range(2000):
                check_cancelled()
                progress(Progress("Scanning", step, 2000))
                time.sleep(0.005)
            raise AssertionError("the run was not cancelled")
        tk, preview, stop, status = self.open_window()
        with mock.patch.object(window, "plan_drafts", slow):
            preview()
            time.sleep(0.05)
            stop()
            self.drain(tk)
        self.assertTrue(status.value.startswith("Stopped after"), status.value)
        self.assertEqual(list(self.root.iterdir()), [], "nothing was written")

    def test_failed_projects_are_listed_and_selected(self):
        ProjectsFailed = window.ProjectsFailed     # the window's own copy of documents/build.py, as above

        def failing(*_args, **_kwargs):
            raise ProjectsFailed([(self.root, "could not decode")], 3)
        tk, preview, _stop, status = self.open_window()
        with mock.patch.object(window, "plan_drafts", failing):
            preview()
            self.drain(tk)
        self.assertTrue(status.value.startswith("1 of 3 projects could not be read"), status.value)
        tk.Listbox.return_value.selection_set.assert_any_call(0)
        message = window.messagebox.showerror.call_args.args[1]
        self.assertIn("is selected in the Projects list", message)


if __name__ == "__main__":
    unittest.main()
