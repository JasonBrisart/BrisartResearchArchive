"""
File: tests/test_publication.py

Purpose
-------
Verify publishing in documents/build.py: by default one README.md and nothing else; an existing
  README.md is never replaced without permission and nothing is written when permission is
  missing; folder READMEs are README.md in every folder; the draft, analysis, and manifest are
  written beside every README.md only when asked, with each folder's analysis and manifest
  describing that folder; the published first-line comment says the file was written, and
  --check and --diff still recognise it.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), documents/build.py (plan_drafts, write_plan,
  existing_readmes, published, ExistingReadme), documents/check.py (check_readmes, draft_diff),
  and project/scan.py (scan_project). tests/test_cli.py covers the same rules through run.py.

Settings / parameters
---------------------
TOOL is a small documented command-line project with one subfolder, lib/.

Edge cases
----------
A refused publish is checked to have written nothing at all, not only to have raised.

Known limitations
-----------------
Collections are published through the same _main_documents and _folder_documents as one project;
  one collection case checks the main README.md and a project's folder README.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_publication.py -v
"""

import json
import unittest
from pathlib import Path

from support import ProjectCase

from documents.build import ExistingReadme, existing_readmes, plan_drafts, published, write_plan
from documents.check import check_readmes, draft_diff
from project.scan import scan_project

TOOL = {
    "run.py": '"""\nPurpose\n-------\nSort lab notes into dated folders.\n"""\nimport lib.store\n',
    "lib/store.py": '"""Keep the notes on disk in dated folders."""\n',
}


class PublicationTests(ProjectCase):
    def test_default_publication_is_one_readme(self):
        self.write(TOOL)
        plan = plan_drafts([self.root], publish=True)
        self.assertEqual([path for path, _text in plan], [self.root / "README.md"])
        self.assertTrue(plan[0][1].startswith("<!-- Written by ReadmeBuilder v"), plan[0][1][:80])
        self.assertIn("\n\n# Sample Project\n", plan[0][1])
        write_plan(plan)
        self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["README.md", "lib", "run.py"])

    def test_an_existing_readme_needs_permission(self):
        self.write(dict(TOOL, **{"README.md": "# Mine\n\nHand-written.\n"}))
        plan = plan_drafts([self.root], publish=True, folders=True)
        self.assertEqual(existing_readmes(plan), [self.root / "README.md"])
        with self.assertRaises(ExistingReadme) as refused:
            write_plan(plan)
        self.assertEqual(refused.exception.paths, (self.root / "README.md",))
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "# Mine\n\nHand-written.\n")
        self.assertFalse((self.root / "lib" / "README.md").exists(), "a refused publish writes nothing at all")
        write_plan(plan, overwrite=True)
        self.assertTrue((self.root / "README.md").read_text(encoding="utf-8").startswith("<!-- Written by ReadmeBuilder"))

    def test_folder_readmes_and_their_files_when_asked(self):
        self.write(TOOL)
        plain = plan_drafts([self.root], folders=True, publish=True)
        self.assertEqual([path.relative_to(self.root).as_posix() for path, _text in plain], ["README.md", "lib/README.md"])
        full = {path.relative_to(self.root).as_posix(): text
                for path, text in plan_drafts([self.root], folders=True, publish=True, artifacts=True)}
        for folder in ("", "lib/"):
            for name in ("README.md", "README_DRAFT.md", "README_ANALYSIS.md", "README_BUILDER_MANIFEST.json"):
                self.assertIn(folder + name, full)
        manifest = json.loads(full["lib/README_BUILDER_MANIFEST.json"])
        self.assertEqual((manifest["folder"], manifest["contents"][0]["path"], manifest["used_by"]),
                         ("lib", "store.py", ["run.py"]))
        self.assertIn("# README analysis: lib/", full["lib/README_ANALYSIS.md"])
        self.assertIn("- Used by: `run.py`", full["lib/README_ANALYSIS.md"])
        self.assertEqual(json.loads(full["README_BUILDER_MANIFEST.json"])["folder_drafts"], ["lib/README.md"])

    def test_a_folder_without_a_readme_is_described_from_its_code(self):
        self.write(TOOL)
        text = dict((path.parent.name, text) for path, text in plan_drafts([self.root], folders=True, publish=True))["lib"]
        self.assertIn("# lib/\n\n<!-- readmebuilder:guessed-lead -->\nKeeps the notes on disk in dated folders.\n", text)
        self.assertNotIn("To do", text)

    def test_published_readmes_are_recognised_and_diff_cleanly(self):
        self.write(TOOL)
        for _publish in range(2):      # the second one lists the README.md the first one wrote
            write_plan(plan_drafts([self.root], publish=True), overwrite=True)
        check = next(check for check in check_readmes(scan_project(self.root)) if check.path == "README.md")
        self.assertTrue(check.written_by_readmebuilder)
        again = plan_drafts([self.root])[0][1]
        self.assertEqual(draft_diff((self.root / "README.md").read_text(encoding="utf-8"), again), "")
        self.assertEqual(published("# Hand-made\n"), "# Hand-made\n", "only ReadmeBuilder's own comment is rewritten")

    def test_a_collection_publishes_one_readme(self):
        self.write({"one/run.py": TOOL["run.py"], "one/lib/store.py": TOOL["lib/store.py"],
                    "two/run.py": '"""Second tool."""\n'})
        plan = plan_drafts([self.root / "one", self.root / "two"], folders=True, publish=True)
        names = [path.relative_to(self.root).as_posix() for path, _text in plan]
        self.assertEqual(names, ["README.md", "one/lib/README.md"])


if __name__ == "__main__":
    unittest.main()


class NestedProjectFolderTests(unittest.TestCase):
    def test_nested_selected_project_owns_its_folder_readmes(self):
        import tempfile
        from documents.build import plan_drafts
        with tempfile.TemporaryDirectory() as temp:
            outer = Path(temp) / "outer"
            inner = outer / "runtime" / "library"
            for folder in (outer, outer / "runtime", inner, inner / "core"):
                folder.mkdir(parents=True, exist_ok=True)
                (folder / "mod.py").write_text('"""A module."""\n', encoding="utf-8")
            (outer / "run.py").write_text('"""Outer."""\n', encoding="utf-8")
            (inner / "run.py").write_text('"""Inner."""\n', encoding="utf-8")
            plan = plan_drafts([outer, inner], folders=True, publish=True)
            paths = [str(path) for path, _ in plan]
            self.assertEqual(len(paths), len(set(paths)))
            self.assertIn(str(inner / "core" / "README.md"), paths)
            self.assertIn(str(outer / "runtime" / "README.md"), paths)
