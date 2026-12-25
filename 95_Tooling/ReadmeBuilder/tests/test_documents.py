"""
File: tests/test_documents.py

Purpose
-------
Verify the files a run writes (documents/) from the scan (project/scan.py): readable project
  names; the project README in the Brisart README Standard (every section in order, the byline
  and contents line, the at-a-glance table, the quick start, features, how it works, testing,
  recent releases, author and repository, and To do markers only where the files cannot answer);
  a fully documented project getting a draft with no To do; collections of several projects
  (written where the folders meet, every project's sections in order one level down, title,
  output folder, repeated folder names, and folders with no shared parent); the folder drafts;
  the check of existing READMEs; the analysis and manifest; Features listing the program's on/off
  options rather than its folders; Usage putting examples before options and folding the options
  for plain readers while the check still reads them; Quick Start naming the project's folder in
  its repository and a copy outside its repository saying its license could not be checked; the
  root README described as "This README."; Known Limitations leaving a Python version requirement
  to Requirements when Requirements is included; a settings file the code names being
  described under Configuration (and in the manifest) instead of denied; table cells ending on a
  whole clause; repeat runs; failure handling; that
  docs/README_STANDARD.md is exactly what the program prints; and ReadmeBuilder describing
  itself, including that its root README.md is the project README, needs no To do, and that none
  of its README.md files mentions a missing path, a version other than the current one, a fact
  the code no longer matches, or a broken keep marker, and that an option's help text bound to a
  module-level name reaches its README, and composed folder leads that read the way a person would
  write them (a test folder counted, a bare "Holds ..." summary skipped, a name's capital kept),
  with ReadmeBuilder's own draft checked against a copy whose folder READMEs are set up inside
  the test, so what a person last published does not decide the result. DriftTests check every drifted fact a published draft can
  develop and the diff of a draft against README.md; SettingsTests check that saved settings
  round-trip, stay out of the scan, and refuse bad files and templates from outside the project.

Communication / relationships
-----------------------------
Imports tests/support.py (APP_ROOT, ProjectCase), project/scan.py (readable_name,
  scan_project), documents/build.py (create_drafts, create_readme_draft), documents/readme.py
  (brief), documents/standard.py (PROJECT_SECTIONS, README_SECTIONS, render_standard),
  documents/preferences.py (ReadmeOptions, arrange, read_settings), documents/check.py
  (check_readmes, draft_diff), and
  version.py (APP_VERSION, REPOSITORY_NAME, REPOSITORY_URL). Run by unittest discovery, or by
  pytest when it is installed.

Settings / parameters
---------------------
Every test works in its own temporary project (support.ProjectCase), except the self-description
  test, which scans APP_ROOT and writes to a temporary folder.

Edge cases
----------
The failed-write test makes os.replace fail and checks that the temporary file is removed. The
  no-shared-parent test makes os.path.commonpath fail, as it does for folders on different
  Windows drives.

Known limitations
-----------------
The window (gui/window.py) is not exercised; it calls the same create_readme_draft.

Examples
--------
From the folder containing run.py:

    python -m unittest discover -s tests -p test_documents.py -v
"""

from unittest import mock
import json
import os
import shutil
import unittest

from support import APP_ROOT, ProjectCase

from documents import build
from documents.build import create_drafts, create_readme_draft
from documents.preferences import ReadmeOptions, TITLES
from documents.readme import brief
from documents.standard import PROJECT_SECTIONS, README_SECTIONS, render_standard
from project.scan import readable_name, scan_project
from version import APP_VERSION, REPOSITORY_NAME, REPOSITORY_URL

APP = '''"""
Purpose
-------
Turn a folder of notes into one printable booklet, in order.
"""
import argparse
import requests
from helpers import tidy


def main():
    argparse.ArgumentParser().parse_args()


if __name__ == "__main__":
    main()
'''


class DocumentTests(ProjectCase):
    def sample(self):
        self.write({"run.py": APP, "helpers.py": "def tidy():\n    pass\n", "LICENSE": "MIT", "odd```name.txt": "",
                    "analysis.py": "x = 'sys.argv tkinter'\nif False:\n    pass\n"})

    def draft(self, *args, **kwargs):
        return create_readme_draft(self.root, *args, **kwargs)[0].read_text(encoding="utf-8")

    def test_readable_names(self):
        for folder, wanted in (("ReadmeBuilder", "ReadmeBuilder"), ("project_context_helper", "Project Context Helper"),
                               ("json-cli-tool", "JSON CLI Tool"), ("my.app v2", "My App V2"), ("___", "Project")):
            self.assertEqual(readable_name(folder), wanted, folder)

    def test_every_draft_has_the_standard_sections_in_order(self):
        for files in ({"run.py": APP}, {"notes.txt": "x"}):
            self.write(files)
            text = self.draft()
            headings = [line[3:] for line in text.splitlines() if line.startswith("## ")]
            self.assertEqual(headings, [title for title, _others in README_SECTIONS])
            self.assertTrue(text.startswith(f"<!-- Draft written by ReadmeBuilder v{APP_VERSION} on "))

    def test_readme_draft_content(self):
        self.sample()
        text = self.draft()
        self.assertIn("# Sample Project\n\n**Contents:** [Overview](#overview)", text)
        self.assertIn("## Overview\n\nTurn a folder of notes into one printable booklet, in order.\n\n| At a glance |", text)
        self.assertIn("```bash\npython run.py\n```", text)
        self.assertNotIn("analysis.py\n```", text)
        self.assertIn("- Third-party packages imported: `requests`", text)
        self.assertIn("See `LICENSE`.", text)
        self.assertIn("````text\nsample_project/", text, "the fence is longer than the backticks in odd```name.txt")
        self.assertIn("| Python source | `helpers.py` | `tidy` |", text, "the Task map names every file once")
        self.assertNotIn("| Module | Role |", text, "at the default detail the guide, not a module table, lists the files")
        self.assertIn("No automated tests were found.", text)
        self.assertIn("No changelog was found.", text)
        todo_sections = [block.split("\n")[0] for block in text.split("## ")[1:] if "> **To do:**" in block]
        self.assertEqual(todo_sections, ["Features", "Installation", "Known Limitations", "Author"],
                         "Installation: a third-party import without a requirements file")

    def test_usage_configuration_limitations_tests_and_history(self):
        self.write({
            "run.py": '"""\nPurpose\n-------\nSort notes into folders for a small lab.\n\nKnown limitations\n-----------------\n'
                      'Needs Python 3.11 or newer.\nOnly plain text.\nNo network\n  access at all.\n\nExamples\n--------\nFrom here:\n\n    python run.py notes\n"""\n'
                      "import argparse, os, sys\nif sys.version_info < (3, 11):\n    raise SystemExit\n"
                      "APP_VERSION = '1.4.0'\nAUTHOR = 'Ada'\n"
                      "p = argparse.ArgumentParser()\np.add_argument('folder', help='Notes | folder.')\n"
                      "os.getenv('NOTES_HOME')\nif __name__ == '__main__':\n    pass\n",
            "settings.ini": "", "tests/test_run.py": "import pytest\ndef test_a(): pass\ndef test_b(): pass\n",
            "CHANGELOG.md": "# Changelog\n\n## [1.4.0] - Folders\n",
        })
        text = self.draft()
        self.assertIn("# Sample Project\n\nVersion 1.4.0 · Ada\n", text)
        self.assertIn("- Python 3.11 or newer", text)
        self.assertIn("| `folder` | Notes \\| folder. |", text)
        self.assertIn("Examples:\n\nFrom here:\n\n```bash\npython run.py notes\n```", text)
        self.assertIn("It reads these environment variables: `NOTES_HOME`.", text)
        self.assertIn("Configuration files in the project folder: `settings.ini`.", text)
        self.assertIn("```bash\npython -m pytest\n```\n\n2 tests in 1 test file, counted from the source, not run here.", text)
        self.assertIn("## Known Limitations\n\n- Only plain text.\n- No network access at all.", text,
                      "the version requirement is left to Requirements, which already states it")
        self.assertIn("Needs Python 3.11", self.draft(options=ReadmeOptions(tuple(t for t in TITLES if t != "Requirements"))))
        self.assertIn("This is version `1.4.0`. Every release is described in `CHANGELOG.md`, newest first.\n\n"
                      "Recent releases:\n\n- [1.4.0] - Folders\n", text)
        self.assertIn("## Author\n\nWritten by Ada.\n", text)

    def test_existing_readme_supplies_the_overview_and_is_checked(self):
        self.sample()
        self.write({"version.py": "APP_VERSION = '3.0.0'\n", "docs/guide.md": "# Guide\n", "README.md": (
            "# Booklet\n\nMakes booklets.\n\n## Usage\n\nRun `run.py`, `gone.py`, `docs/guide.md`, `docs/missing.md`, "
            "[link](old/file.py), `../outside.py`, `os.path`, `--flag`, `run(path: Path \\| None)`, and `<file>.py`. Since v1.9.0 and version 3.0.0.\n\n"
            "```bash\npython created_later.py\n```\n\n> **To do:** finish.\n")})
        text = self.draft()
        self.assertIn("# Booklet\n", text)
        self.assertIn("## Overview\n\nMakes booklets.\n", text)
        analysis = (self.root / "README_ANALYSIS.md").read_text(encoding="utf-8")
        self.assertIn("Mentions paths that do not exist: `gone.py`, `docs/missing.md`, `old/file.py`", analysis)
        self.assertNotIn("created_later", analysis)
        self.assertIn("Mentions versions other than the current `3.0.0`: `1.9.0`", analysis)
        self.assertIn("To do markers left: 1", analysis)
        manifest = json.loads((self.root / "README_BUILDER_MANIFEST.json").read_text(encoding="utf-8"))
        check = manifest["readme_check"][0]
        self.assertEqual(check["path"], "README.md")
        self.assertNotIn("Overview", check["missing_sections"], "an opening paragraph is the overview")
        self.assertNotIn("Usage", check["missing_sections"])
        self.assertIn("License", check["missing_sections"])
        self.assertEqual(manifest["description_source"], "README.md")

    def test_folder_drafts(self):
        self.write({
            "run.py": "from lib.core import go\nif __name__ == '__main__':\n    go()\n",
            "lib/core.py": '"""Do the core work of the tool."""\nfrom lib.util import helper\nimport version\n',
            "lib/util.py": "def helper():\n    pass\n", "lib/data/table.csv": "", "lib/README.md": "# lib\n\nThe engine room.\n",
            "version.py": "APP_VERSION = '1.0.0'\n", "tests/test_core.py": "from lib import core\nimport lib.util\n",
        })
        paths = create_readme_draft(self.root, folders=True)
        self.assertEqual([path.relative_to(self.root).as_posix() for path in paths[3:]],
                         ["lib/README_DRAFT.md", "lib/data/README_DRAFT.md", "tests/README_DRAFT.md"])
        lib = (self.root / "lib" / "README_DRAFT.md").read_text(encoding="utf-8")
        self.assertIn("# lib/\n\nThe engine room.\n", lib)
        self.assertIn("| `data/` | Holds `lib/data/table.csv` (tabular CSV data). |", lib)
        self.assertIn("| `core.py` | Does the core work of the tool. |", lib)
        self.assertNotIn("README.md` |", lib, "the folder's own README is not a content row")
        self.assertIn("- Uses: `version.py`\n- Used by: `run.py`", lib)
        self.assertIn("Exercised by `tests/test_core.py`.", lib)
        data = (self.root / "lib" / "data" / "README_DRAFT.md").read_text(encoding="utf-8")
        self.assertIn("<!-- readmebuilder:guessed-lead -->\nHolds `lib/data/table.csv` (tabular CSV data).", data,
                      "a folder of data files is described from its files instead of left as a To do")
        self.assertNotIn("How It Connects", data, "no Python here and nothing imports it")
        self.assertEqual((self.root / "lib" / "README.md").read_text(encoding="utf-8"), "# lib\n\nThe engine room.\n")
        root_draft = paths[0].read_text(encoding="utf-8")
        self.assertIn("| `lib/` | The engine room. |", root_draft)
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual(manifest["folder_drafts"][0], "lib/README_DRAFT.md")
        second = create_readme_draft(self.root, folders=True)
        self.assertEqual(len(second), len(paths), "folder drafts are not scanned as project files")

    def test_composed_leads_read_the_way_a_person_would_write_them(self):
        from pathlib import PurePosixPath
        from documents.folders import composed_lead
        self.write({
            "docs/CHANGELOG.md": "# ReadmeBuilder Changelog\n", "docs/STANDARD.md": "# The Brisart README Standard\n",
            "lib/a.py": '"""Holds the setup the others share."""\n',
            "lib/b.py": '"""Collect readings from files."""\nimport lib.a\n',
            "lib/c.py": '"""Decide which files count."""\nimport lib.a\n',
            "lib/d.py": '"""Find the newest file."""\n', "lib/e.py": '"""Count the lines in a file."""\n',
            "tests/support.py": '"""Holds the setup the test files share."""\n',
            "tests/test_a.py": "import tests.support\n", "tests/test_b.py": "import tests.support\n",
            "pkg/tests/test_only.py": "import unittest\n",
        })
        scan = scan_project(self.root)
        docs = composed_lead(scan, PurePosixPath("docs"))
        self.assertIn("(ReadmeBuilder Changelog)", docs, "a name keeps its capital letter")
        self.assertIn("(the Brisart README Standard)", docs, "an ordinary first word is lower-cased")
        lib = composed_lead(scan, PurePosixPath("lib"))
        self.assertTrue(lib.startswith("Holds the code that collects readings from files, decides which files count"), lib)
        self.assertNotIn("holds the setup", lib, "a summary that only says it holds something adds nothing")
        self.assertRegex(lib, r", and more\.$", "what was left out is said once, after a comma")
        self.assertEqual(composed_lead(scan, PurePosixPath("tests")),
                         "Holds the automated tests: 2 test files and the setup they share.")
        self.assertEqual(composed_lead(scan, PurePosixPath("pkg/tests")), "Holds the automated tests: 1 test file.")

    def test_folder_drafts_under_an_output_folder_leave_the_project_alone(self):
        self.write({"a/b/c.py": ""})
        out = self.base / "out"
        out.mkdir()
        create_readme_draft(self.root, out, folders=True)
        self.assertTrue((out / "a" / "b" / "README_DRAFT.md").exists())
        self.assertEqual(sorted(path.name for path in self.root.rglob("*")), ["a", "b", "c.py"])

    def test_analysis_and_manifest(self):
        self.sample()
        self.write({"broken.py": "def (:\n"})
        _readme, analysis_path, manifest_path = create_readme_draft(self.root)
        analysis = analysis_path.read_text(encoding="utf-8")
        self.assertIn("- `run.py` (main block, conventional name)", analysis)
        self.assertIn("## Not Analyzed\n\n- `broken.py`: does not parse (line 1)", analysis)
        self.assertIn("- Description: from `run.py`", analysis)
        self.assertIn("Sections still marked To do: Features, Installation, Known Limitations, Author.", analysis)
        self.assertIn("The project has no README.md yet.", analysis)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual((manifest["version"], manifest["entry_point"], manifest["files_scanned"]), (APP_VERSION, "run.py", 6))
        self.assertEqual(manifest["python_analysis"]["possible_external_imports"], ["requests"])
        self.assertEqual(manifest["traits"]["license_file"], "LICENSE")
        self.assertEqual((manifest["repository_name"], manifest["repository_url"]), (REPOSITORY_NAME, REPOSITORY_URL))
        self.assertEqual(manifest["description"], "Turn a folder of notes into one printable booklet, in order.")
        self.assertEqual(manifest["readme_draft"]["sections"][0], "Overview")
        self.assertEqual((manifest["readme_check"], manifest["folder_drafts"]), ([], []))
        self.assertEqual(manifest["metadata"]["name"], "Sample Project")

    def test_second_run_describes_the_same_files_and_readme_is_untouched(self):
        self.sample()
        self.write({"README.md": "# Mine\n"})
        create_readme_draft(self.root)
        first = json.loads((self.root / "README_BUILDER_MANIFEST.json").read_text(encoding="utf-8"))
        create_readme_draft(self.root)
        second = json.loads((self.root / "README_BUILDER_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(first["files_scanned"], second["files_scanned"])
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "# Mine\n")
        self.assertTrue(second["traits"]["has_readme"])

    def test_output_dir_and_failures_write_nothing(self):
        self.sample()
        out = self.base / "drafts"
        out.mkdir()
        paths = create_readme_draft(self.root, out)
        self.assertTrue(all(path.parent == out for path in paths))
        self.assertFalse((self.root / "README_DRAFT.md").exists())
        with self.assertRaises(FileNotFoundError):
            create_readme_draft(self.root, self.base / "missing")
        with self.assertRaises(FileNotFoundError):
            create_readme_draft(self.base / "missing")
        with self.assertRaises(NotADirectoryError):
            create_readme_draft(self.root / "run.py")
        with mock.patch.object(build, "scan_project", side_effect=OSError("disk")), self.assertRaises(OSError):
            create_readme_draft(self.root)
        self.assertFalse((self.root / "README_DRAFT.md").exists(), "a failed scan writes nothing")

    def test_a_failed_write_leaves_no_temporary_file(self):
        self.sample()
        with mock.patch.object(build.os, "replace", side_effect=OSError("locked")), self.assertRaises(OSError):
            create_readme_draft(self.root)
        self.assertEqual([name for name in os.listdir(self.root) if name.startswith(".readmebuilder-")], [])

    def test_readmebuilder_describes_itself(self):
        out = self.base / "self"
        out.mkdir()
        paths = create_readme_draft(APP_ROOT, out, folders=True)
        copy = self.base / "copy"
        shutil.copytree(APP_ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        (copy / "docs" / "README.md").write_text(
            "# docs/\n\nThe documents about ReadmeBuilder that are not tied to a single source file.\n", encoding="utf-8")
        (copy / "documents" / "README.md").write_text("# documents/\n\n<!-- readmebuilder:guessed-lead -->\nHolds code.\n",
                                                      encoding="utf-8")
        (self.base / "described").mkdir()
        described = create_readme_draft(copy, self.base / "described")[0].read_text(encoding="utf-8")
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual((manifest["entry_point"], manifest["metadata"]["name"], manifest["metadata"]["version"]),
                         ("run.py", "ReadmeBuilder", APP_VERSION))
        self.assertTrue(manifest["traits"]["has_window"] and manifest["traits"]["has_command_line"])
        self.assertEqual(manifest["python_analysis"]["possible_external_imports"], [])
        self.assertEqual(manifest["readme_draft"]["todo"], [], "ReadmeBuilder's own draft needs no To do")
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("```bash\npython run.py\n```", text)
        self.assertIn("| `--folders` |", text)
        self.assertIn("- Python 3.10 or newer", text)
        checked = {check["path"]: check for check in manifest["readme_check"]}
        self.assertEqual(checked["README.md"]["missing_sections"], [], "the root README is the project README")
        own = (APP_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(own.startswith("<!-- Written by ReadmeBuilder v") and "\n\n# ReadmeBuilder\n" in own,
                        "the root README is published by ReadmeBuilder itself")
        for path, check in checked.items():
            self.assertEqual((check["missing_references"], check["other_versions"], check["todo_markers"],
                              check["drifted_facts"], check["keep_problems"]), ([], [], 0, [], []), path)
        self.assertIn("| `--audience` | Set detail and wording together for a reader:", text, "module-level help text is read")
        self.assertIn("| `docs/README.md` | The documents about ReadmeBuilder", described, "documents are described by their own lead")
        self.assertNotIn("Holds code.", described, "a lead ReadmeBuilder composed is composed again, not quoted")


class CustomizationTests(ProjectCase):
    def test_options_validate_and_order(self):
        from documents.preferences import ReadmeOptions, TITLES
        self.assertEqual(ReadmeOptions().selected, TITLES)
        self.assertEqual(ReadmeOptions(("Testing", "Overview"), 0).selected, ("Overview", "Testing"))
        for value in (-1, 201, 2.5, "100"):
            with self.assertRaises(ValueError): ReadmeOptions(detail=value)
        with self.assertRaises(ValueError): ReadmeOptions(("Invented",))

    def test_detail_reveals_progressively_more_real_evidence(self):
        from documents.preferences import ReadmeOptions
        from documents.readme import build_readme
        from project.scan import scan_project
        self.write({"run.py": '"""Start the tool."""\ndef alpha(): pass\ndef beta(): pass\n'
                              'class Gamma: pass\nif __name__ == "__main__": pass\n'})
        scan = scan_project(self.root)
        low = build_readme(scan, ReadmeOptions(detail=0)).text
        tour = build_readme(scan, ReadmeOptions(detail=1)).text
        one = build_readme(scan, ReadmeOptions(detail=41)).text
        two = build_readme(scan, ReadmeOptions(detail=121)).text
        self.assertNotIn("### In short", low)
        self.assertIn("## How It Works\n\n### In short\n\n**How to use it:** Run `python run.py`.\n\n### Where to go next", tour,
                      "the Tour comes first, and leaves what it is to the Overview")
        alone = build_readme(scan, ReadmeOptions(sections=("How It Works",), detail=1)).text
        self.assertIn("**What it is:** Starts the tool.", alone, "without an Overview the Tour says what it is")
        self.assertNotIn("### Where to look in the code", tour)
        self.assertIn("### Where to look in the code", one)
        self.assertNotEqual(one, two)
        self.assertIn("`run.py`", two)

    def test_selected_sections_and_manifest_are_consistent(self):
        from documents.preferences import ReadmeOptions
        self.write({"run.py": '"""A command-line program."""\nif __name__ == "__main__": pass\n'})
        opts = ReadmeOptions(("Overview", "Usage", "How It Works"), 7)
        paths = create_readme_draft(self.root, options=opts)
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("## Overview", text)
        self.assertIn("## How It Works", text)
        self.assertNotIn("## Testing", text)
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual(manifest["readme_draft"]["selected"], list(opts.selected))
        self.assertEqual(manifest["readme_draft"]["detail"], 7)

    def test_collection_respects_section_choices(self):
        from documents.preferences import ReadmeOptions
        self.write({"a/run.py": '"""One program."""\n', "b/run.py": '"""Another program."""\n'})
        paths = create_drafts([self.root / "a", self.root / "b"], options=ReadmeOptions(("Overview", "Usage"), 0))
        text = paths[0].read_text(encoding="utf-8")
        self.assertEqual(text.count("### Usage"), 2)
        self.assertNotIn("### Testing", text)


    def test_sections_follow_the_chosen_order(self):
        from documents.preferences import ReadmeOptions, arrange
        self.write({"run.py": APP})
        order = arrange(["Usage", "License", "Overview"])
        paths = create_readme_draft(self.root, options=ReadmeOptions(tuple(t for t in order if t != "Testing"), 100, 40, order))
        text = paths[0].read_text(encoding="utf-8")
        headings = [line[3:] for line in text.splitlines() if line.startswith("## ")]
        self.assertEqual(headings[:4], ["Usage", "License", "Overview", "Quick Start"])
        self.assertNotIn("Testing", headings)
        self.assertIn("**Contents:** [Usage](#usage) · [License](#license) · [Overview](#overview)", text)
        self.assertIn("### Words used in this README", text.split("## Overview", 1)[1].split("\n## ", 1)[0])
        draft = json.loads(paths[2].read_text(encoding="utf-8"))["readme_draft"]
        self.assertEqual((draft["order"][:3], draft["wording"], draft["selected"][0]), (["Usage", "License", "Overview"], 40, "Usage"))
        self.assertEqual(draft["sections"][0], "Overview", "the standard itself keeps its order")
        self.assertIn("Settings: Custom audience (detail 100, wording 40); sections, in order: Usage, License, Overview",
                      paths[1].read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            ReadmeOptions(order=("Usage",))
        with self.assertRaises(ValueError):
            arrange(["Usage", "Usage"])

    def test_audiences_pair_the_sliders(self):
        from documents.preferences import AUDIENCES, CUSTOM, ReadmeOptions, audience_levels, audience_of
        self.assertEqual([name for name, *_rest in AUDIENCES], ["Newcomer", "User", "Standard", "Contributor", "Maintainer"])
        self.assertEqual(audience_levels("standard"), (100, 100), "the default README is the Standard audience")
        self.assertEqual(ReadmeOptions().audience, "Standard")
        for name, detail, wording, _who in AUDIENCES:
            self.assertEqual(audience_of(detail, wording), name)
        self.assertEqual(audience_of(200, 0), CUSTOM)
        with self.assertRaises(ValueError):
            audience_levels("Everyone")
        self.write({"run.py": APP})
        detail, wording = audience_levels("Newcomer")
        paths = create_readme_draft(self.root, options=ReadmeOptions(detail=detail, wording=wording))
        self.assertEqual(json.loads(paths[2].read_text(encoding="utf-8"))["readme_draft"]["audience"], "Newcomer")
        self.assertIn("Settings: Newcomer audience (detail 20, wording 20)", paths[1].read_text(encoding="utf-8"))
        self.assertIn("### Words used in this README", paths[0].read_text(encoding="utf-8"))

    def test_preview_writes_nothing_and_matches_the_build(self):
        from documents.build import plan_drafts, target_folder
        self.write({"run.py": APP, "helpers.py": "def tidy():\n    pass\n", "lib/core.py": ""})
        plan = plan_drafts([self.root], folders=True)
        self.assertEqual(sorted(path.name for path in self.root.rglob("*")), ["core.py", "helpers.py", "lib", "run.py"])
        self.assertEqual(target_folder([self.root]), self.root.resolve())
        written = create_drafts([self.root], folders=True)
        self.assertEqual([path for path, _text in plan], list(written))
        draft = written[0].read_text(encoding="utf-8").split("\n", 1)[1]
        self.assertEqual(plan[0][1].split("\n", 1)[1], draft, "same text, apart from the timestamp line")


class StandardTests(ProjectCase):
    def test_the_standard_document_is_the_programs_own(self):
        self.assertEqual((APP_ROOT / "docs" / "README_STANDARD.md").read_text(encoding="utf-8"), render_standard(),
                         "docs/README_STANDARD.md is written by python run.py --standard")
        alternatives = [name for section in PROJECT_SECTIONS for name in section.alternatives]
        self.assertEqual(len(alternatives), len(set(alternatives)), "a heading counts for one section only")
        self.assertEqual([title for title, _others in README_SECTIONS], [section.title for section in PROJECT_SECTIONS])

    def test_a_documented_project_gets_a_finished_readme(self):
        self.write({
            "version.py": "APP_NAME = 'Notebook'\nAPP_VERSION = '3.2.0'\nAUTHOR = 'Ada'\nAFFILIATION = 'Brisart Research Archive'\n"
                          "REPOSITORY_URL = 'https://example.org/notebook'\n",
            "run.py": '"""\nPurpose\n-------\nKeep a lab notebook as plain text files, one per day.\n\nKnown limitations\n'
                      '-----------------\nOne notebook per folder.\nNo images.\n\nExamples\n--------\nFrom here:\n\n'
                      '    python run.py\n    python run.py notes --today\n"""\nimport argparse\nfrom lib import store\n'
                      "p = argparse.ArgumentParser()\np.add_argument('folder', help='Notebook folder.')\n"
                      "p.add_argument('--today', action='store_true', help='Open today.')\nif __name__ == '__main__':\n    pass\n",
            "lib/store.py": '"""\nPurpose\n-------\nRead and write the daily files: one file per date, never overwritten.\n"""\nimport json\n',
            "lib/README.md": "# lib/\n\nStorage for the notebook. Everything on disk goes through here.\n",
            "tests/test_store.py": "import unittest\nfrom lib import store\nclass S(unittest.TestCase):\n    def test_a(self): pass\n",
            "tests/support.py": "", "docs/CHANGELOG.md": "# Changes\n\n## [3.2.0] - Daily files\n\n## [3.1.0] - Search\n",
            "LICENSE": "MIT",
        })
        paths = create_readme_draft(self.root)
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("# Notebook\n\nVersion 3.2.0 · Ada · Brisart Research Archive\n\n**Contents:** [Overview](#overview) · "
                      "[Quick Start](#quick-start)", text)
        self.assertIn("| Version | 3.2.0 |\n| Python | 3 |\n| Dependencies | standard library only |\n| Kind of project | Command-line tool |\n| Interface | command line |\n"
                      "| Network | works offline (imports no network module) |\n| Tests | 1 test in 1 file |\n| License | LICENSE |", text)
        self.assertIn("1. Install Python 3.\n2. Get the code from https://example.org/notebook and open the `sample_project` "
                      "folder.\n3. Nothing else to install: the code uses only the standard library.\n"
                      "4. Run `python run.py notes --today`.\n5. Check that everything works: "
                      "`python -m unittest discover -s tests`.", text)
        self.assertIn("- **lib/**: Storage for the notebook.", text)
        self.assertIn("The program starts in `run.py`, which imports `lib/store.py`.", text)
        self.assertIn("| Reads and writes the daily files: one file per date, never overwritten | `lib/store.py` |", text)
        self.assertIn("**How it fits together:** You start the program with `run.py`", text.split("## How It Works", 1)[1])
        long = "Write the analysis file: " + "where every fact came from, " * 6 + "and more."
        self.assertEqual(brief(long), "Write the analysis file.", "a long summary is cut at its colon")
        self.assertTrue(brief("word, " * 40).endswith("…") and len(brief("word, " * 40)) <= 121)
        self.assertIn("From the standard library it uses `argparse` and `json`.", text)
        self.assertIn("| `tests/test_store.py` | 1 |", text)
        self.assertIn("- One notebook per folder.\n- No images.", text)
        self.assertIn("Recent releases:\n\n- [3.2.0] - Daily files\n- [3.1.0] - Search", text)
        self.assertIn("## Author\n\nWritten by Ada at Brisart Research Archive. The source is at https://example.org/notebook.", text)
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual(manifest["kind"], "project")
        self.assertEqual(manifest["readme_draft"]["todo"], [])
        self.assertEqual(manifest["readme_draft"]["derived"], ["Quick Start", "Features", "How It Works"])
        self.assertEqual(manifest["metadata"]["test_files"], 1, "tests/support.py holds no test")
        self.assertIn("read them before publishing: Quick Start, Features, How It Works.", paths[1].read_text(encoding="utf-8"))

    def test_no_license_is_stated_not_left_to_do(self):
        self.write({"run.py": APP})
        text = create_readme_draft(self.root)[0].read_text(encoding="utf-8")
        self.assertIn("## License\n\nNo license file is included with this project.\n", text)

    def test_a_project_inside_a_repository_uses_its_license(self):
        self.write({"run.py": APP})
        repository = self.base / "archive"
        project = repository / "tools" / "notes"
        project.mkdir(parents=True)
        (repository / ".git").mkdir()
        (repository / "LICENSE.md").write_text("terms", encoding="utf-8")
        (project / "run.py").write_text(APP, encoding="utf-8")
        paths = create_readme_draft(project)
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("## License\n\nSee `../../LICENSE.md`, the license of the repository this project is part of.", text)
        traits = json.loads(paths[2].read_text(encoding="utf-8"))["traits"]
        self.assertEqual((traits["license_file"], traits["license_inherited"]), ("../../LICENSE.md", True))
        self.assertIn("(from the repository root)", paths[1].read_text(encoding="utf-8"))
        (project / "LICENSE").write_text("own", encoding="utf-8")
        self.assertIn("See `LICENSE`.", create_readme_draft(project)[0].read_text(encoding="utf-8"), "the project's own wins")


class CollectionTests(ProjectCase):
    def projects(self):
        self.write({"one/run.py": APP, "one/version.py": "APP_VERSION = '1.0.0'\nAFFILIATION = 'Lab'\n",
                    "two/lib.py": '"""\nPurpose\n-------\nShared helpers for the other tools in this lab.\n"""\n',
                    "two/version.py": "APP_NAME = 'Helpers'\nAFFILIATION = 'Lab'\n"})
        return [self.root / "one", self.root / "two"]

    def test_several_folders_make_one_collection_readme(self):
        paths = create_drafts(self.projects() + [self.root / "one"])
        self.assertEqual([path.parent for path in paths], [self.root] * 3, "written into the folder they share")
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("# Sample Project\n\n2 projects · Lab\n\n**Contents:** [Overview](#overview) · [One](#one) · "
                      "[Helpers](#helpers)\n", text)
        self.assertIn("| [One](#one) | `1.0.0` | Turn a folder of notes into one printable booklet, in order. | `python run.py` |", text)
        self.assertIn("| [Helpers](#helpers) |  | Shared helpers for the other tools in this lab. | none |", text)
        self.assertIn("## One\n\nVersion 1.0.0 · Lab\n\n### Overview\n", text)
        self.assertIn("```text\ntwo/\n", text, "the folder tree keeps its fence and is not demoted")
        self.assertNotIn("**Contents:** [Overview](#overview) · [Quick Start]", text, "project contents lines are dropped")
        self.assertEqual(text.count("<!-- Draft written by"), 1)
        for project in ("## One", "## Helpers"):
            block = text.split(project + "\n", 1)[1]
            headings = [line[4:] for line in block.splitlines() if line.startswith("### ")][:len(PROJECT_SECTIONS)]
            self.assertEqual(headings, [section.title for section in PROJECT_SECTIONS], project)
        manifest = json.loads(paths[2].read_text(encoding="utf-8"))
        self.assertEqual((manifest["kind"], manifest["title"], len(manifest["projects"])), ("collection", "Sample Project", 2))
        self.assertEqual(manifest["projects"][1]["metadata"]["name"], "Helpers")
        self.assertIn("## Helpers\n\nProject folder:", paths[1].read_text(encoding="utf-8"))

    def test_title_output_folder_and_folder_drafts(self):
        roots = self.projects()
        self.write({"other/one/pkg/x.py": ""})
        roots.append(self.root / "other" / "one")
        out = self.base / "out"
        out.mkdir()
        paths = create_drafts(roots, out, folders=True, title="Lab Tools")
        self.assertTrue(paths[0].read_text(encoding="utf-8").startswith("<!--"))
        self.assertIn("\n# Lab Tools\n\n3 projects\n", paths[0].read_text(encoding="utf-8"))
        self.assertTrue((out / "one-2" / "pkg" / "README_DRAFT.md").is_file(), "a repeated folder name gets a number")
        self.assertFalse((self.root / "README_DRAFT.md").exists(), "an output folder keeps the projects untouched")

    def test_folders_with_no_shared_parent_need_an_output_folder(self):
        roots = self.projects()
        with mock.patch.object(build.os.path, "commonpath", side_effect=ValueError("different drives")):
            with self.assertRaises(ValueError):
                create_drafts(roots)
            out = self.base / "out"
            out.mkdir()
            self.assertEqual(create_drafts(roots, out)[0].parent, out)


class DriftTests(ProjectCase):
    def project(self):
        self.write({"run.py": "import argparse\nimport sys\nif sys.version_info < (3, 11):\n    raise SystemExit\n"
                              "p = argparse.ArgumentParser()\np.add_argument('--fast', help='Go fast.')\n"
                              "if __name__ == '__main__':\n    p.parse_args()\n",
                    "tests/test_a.py": "def test_one(): pass\ndef test_two(): pass\n"})

    def test_a_published_draft_has_no_drift_until_the_project_changes(self):
        from documents.check import check_readmes
        self.project()
        draft = create_readme_draft(self.root)[0].read_text(encoding="utf-8")
        (self.root / "README.md").write_text(draft.split("\n", 2)[2], encoding="utf-8")
        self.assertEqual(check_readmes(scan_project(self.root))[0].drifted_facts, ())
        self.write({"tests/test_a.py": "def test_one(): pass\ndef test_two(): pass\ndef test_three(): pass\n",
                    "run.py": (self.root / "run.py").read_text(encoding="utf-8").replace("(3, 11)", "(3, 12)")
                    .replace("--fast', help='Go fast.')", "--slow', help='Go slow.')")})
        drift = check_readmes(scan_project(self.root))[0].drifted_facts
        self.assertIn("says 2 tests in 1 files; the project has 3 in 1", drift)
        self.assertIn("lists tests/test_a.py with 2 tests; it has 3", drift)
        self.assertIn("does not list the options --slow", drift)
        self.assertIn("lists options the code no longer declares: --fast", drift)
        self.assertIn("says Python 3.11 or newer; the code requires 3.12", drift)
        analysis = create_readme_draft(self.root)[1].read_text(encoding="utf-8")
        self.assertIn("- No longer true: says Python 3.11 or newer; the code requires 3.12", analysis)

    def test_file_types_local_folders_and_readmebuilder_files_are_not_missing_paths(self):
        from documents.check import check_readmes
        self.project()
        self.write({"README.md": "# P\n\nReads `.bcc` files, `.git/info/exclude`, `node_modules/x.js`, "
                                 "`.readmebuilder.json`, `README_DRAFT.md`, and `python run.py \"C:\\Path\\To\\Project\"`, "
                                 "but `lib/gone.py` is gone.\n"})
        self.assertEqual(check_readmes(scan_project(self.root))[0].missing_references, ("lib/gone.py",))

    def test_the_diff_leaves_out_the_draft_comment(self):
        from documents.check import draft_diff
        self.assertEqual(draft_diff("# T\n\nText.\n", "<!-- Draft written by ReadmeBuilder -->\n\n# T\n\nText.\n"), "")
        difference = draft_diff("# T\n\nOld.\n", "<!-- Draft written by ReadmeBuilder -->\n\n# T\n\nNew.\n")
        self.assertIn("-Old.\n+New.\n", difference)


class SettingsTests(ProjectCase):
    def test_settings_round_trip_and_refuse_bad_files(self):
        from documents.build import save_settings
        from documents.preferences import ReadmeOptions, read_settings
        self.write({"run.py": APP, "house.md": "{{title}}\n\n{{sections}}\n"})
        self.assertIsNone(read_settings(self.root))
        options = ReadmeOptions(("Overview", "Usage"), 40, 160, None, True, str(self.root / "house.md"))
        path = save_settings(self.root, options, True)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["template"], "house.md", "stored relative to the project")
        saved = read_settings(self.root)
        self.assertEqual((saved.options, saved.folders), (options, True))
        self.assertNotIn(".readmebuilder.json", [p.name for p in scan_project(self.root).listing.files])
        outside = self.base / "outside.md"
        outside.write_text("{{title}}\n", encoding="utf-8")
        for data in ({"readmebuilder_settings": 1, "template": "../outside.md"}, {"readmebuilder_settings": 1, "detail": 900},
                     {"readmebuilder_settings": 1, "colour": "red"}, {"readmebuilder_settings": 2}, ["not", "an", "object"]):
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError, msg=data):
                read_settings(self.root)
        with self.assertRaises(ValueError):
            save_settings(self.root, ReadmeOptions(template=str(outside)))


class ReadabilityTests(ProjectCase):
    TOOL = ('"""\nPurpose\n-------\nSort lab notes into dated folders.\n\nExamples\n--------\n    python run.py notes\n"""\n'
            "import argparse\np = argparse.ArgumentParser()\np.add_argument('folder', help='Notes folder.')\n"
            "p.add_argument('--check', action='store_true', help='Report notes without a date.')\n"
            "p.add_argument('--merge', action='store_true', help='Merge notes from the same day.')\n"
            "p.add_argument('--archive', action='store_true', help='Move old notes into archive/.')\n"
            "p.add_argument('--out', help='Where to write.')\nif __name__ == '__main__':\n    p.parse_args()\n")

    def test_features_list_what_the_program_can_do(self):
        from documents.readme import build_readme
        self.write({"run.py": self.TOOL, "lib/store.py": '"""Keep the notes on disk in dated folders."""\n'})
        features = build_readme(scan_project(self.root)).text.split("## Features", 1)[1].split("\n## ", 1)[0]
        self.assertIn("- Reports notes without a date (`--check`)\n- Merges notes from the same day (`--merge`)\n"
                      "- Moves old notes into archive/ (`--archive`)", features, "what it does first, then the option")
        self.assertNotIn("**lib/**", features, "folders are described under Project Structure, not as features")
        self.assertNotIn("--out", features, "an option that takes a value is not a feature by itself")
        for repeated in ("A command line", "standard library", "network module", "Automated tests"):
            self.assertNotIn(repeated, features, "the at-a-glance table already says it")

    def test_modifiers_and_off_switches_are_not_features(self):
        from documents.readme import build_readme
        tool = self.TOOL.replace("p.add_argument('--out'", "p.add_argument('--folders', action='store_true', "
                                 "help='Also write a README for every folder (README_DRAFT.md).')\n"
                                 "p.add_argument('--verify', action='store_true', help='Check the notes; exit 1 if any are stale.')\n"
                                 "p.add_argument('--json', action='store_true', help='With --check, print JSON.')\n"
                                 "p.add_argument('--no-cache', action='store_true', help='Ignore the cache.')\n"
                                 "p.add_argument('--out'")
        self.write({"run.py": tool})
        features = build_readme(scan_project(self.root)).text.split("## Features", 1)[1].split("\n## ", 1)[0]
        self.assertIn("- Writes a README for every folder (`--folders`)", features)
        self.assertIn("- Checks the notes (`--verify`)", features, "exit statuses belong in the options table")
        self.assertNotIn("--json", features)
        self.assertNotIn("--no-cache", features)

    def test_usage_shows_examples_first_and_folds_options_for_plain_readers(self):
        from documents.preferences import ReadmeOptions
        from documents.readme import build_readme
        from documents.check import drifted_facts
        self.write({"run.py": self.TOOL})
        scan = scan_project(self.root)
        standard = build_readme(scan).text
        self.assertLess(standard.index("Examples:"), standard.index("Command-line options:"))
        plain = build_readme(scan, ReadmeOptions(detail=20, wording=20)).text
        self.assertIn("<details>\n<summary>All 5 options (click to show)</summary>\n\n| Option | What it does |", plain)
        self.assertEqual(drifted_facts(scan, plain), (), "the check still reads a folded options table")

    def test_quick_start_and_license_name_the_repository_folder(self):
        from documents.readme import build_readme
        repository = self.base / "archive"
        (repository / ".git").mkdir(parents=True)
        (repository / "LICENSE.md").write_text("MIT", encoding="utf-8")
        project = repository / "tools" / "notes"
        project.mkdir(parents=True)
        (project / "run.py").write_text(self.TOOL, encoding="utf-8")
        (project / "version.py").write_text('REPOSITORY_URL = "https://example.org/archive"\n', encoding="utf-8")
        inside = build_readme(scan_project(project)).text
        self.assertIn("Get the code from https://example.org/archive and open the `tools/notes` folder.", inside)
        self.assertIn("See `../../LICENSE.md`", inside)
        self.write({"run.py": self.TOOL, "version.py": 'REPOSITORY_URL = "https://example.org/archive"\n'})
        copy = build_readme(scan_project(self.root)).text
        self.assertIn("| License | not found in this copy |", copy)
        self.assertIn("No license file was found in this copy, which is not inside its repository; see https://example.org/archive.",
                      copy)
        self.assertNotIn("| `README.md` | Sample Project |", copy)

    def test_root_readme_is_described_as_this_readme(self):
        from documents.folders import file_summary
        from pathlib import PurePosixPath
        self.write({"run.py": self.TOOL, "README.md": "# Notes\n\nSort notes.\n", "docs/README.md": "# docs\n"})
        scan = scan_project(self.root)
        self.assertEqual(file_summary(scan, PurePosixPath("README.md")), "This README.")
        self.assertNotEqual(file_summary(scan, PurePosixPath("docs/README.md")), "docs")


class ConfigurationTests(ProjectCase):
    def test_a_settings_file_the_code_names_is_described_not_denied(self):
        from documents.readme import build_readme
        from documents.manifest import build_manifest
        self.write({"run.py": APP, "version.py": 'SETTINGS_FILENAME = ".tool.json"\n'})
        scan = scan_project(self.root)
        draft = build_readme(scan)
        self.assertIn("Saved settings go in `.tool.json` (`SETTINGS_FILENAME` in `version.py`) in the project folder.", draft.text)
        self.assertNotIn("No environment variables or configuration files were found", draft.text)
        manifest = build_manifest(scan, draft, (), ())
        self.assertEqual(manifest["python_analysis"]["settings_files"],
                         [{"file": ".tool.json", "constant": "SETTINGS_FILENAME", "module": "version.py"}])

    def test_table_cells_end_on_a_whole_clause(self):
        from documents.preferences import ReadmeOptions
        from documents.readme import build_readme
        purpose = ("Check every README.md against the project as it is now, so stale documentation is found before it "
                   "misleads anyone: which sections are missing, which files are gone, and which facts drifted.")
        self.write({"run.py": APP, "lib/check.py": f'"""\nPurpose\n-------\n{purpose}\n"""\n'})
        text = build_readme(scan_project(self.root), ReadmeOptions(detail=140)).text
        self.assertIn("| `lib/check.py` | Checks every README.md against the project as it is now, so stale documentation "
                      "is found before it misleads anyone. |", text)


class ScanTests(ProjectCase):
    def test_project_kinds(self):
        self.write({"lib.py": "def f():\n    pass\n"})
        self.assertEqual(scan_project(self.root).project_type, "Python library")
        self.write({"app.py": "import tkinter\nif __name__ == '__main__':\n    pass\n"})
        self.assertEqual(scan_project(self.root).project_type, "Python desktop application")
        self.write({"tests/test_cli.py": "import argparse\n"})
        self.assertEqual(scan_project(self.root).project_type, "Python desktop application", "tests do not count")


if __name__ == "__main__":
    unittest.main()
