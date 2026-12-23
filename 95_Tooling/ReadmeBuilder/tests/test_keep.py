"""
File: tests/test_keep.py

Purpose
-------
Verify documents/keep.py and the drafts that use it: named and unnamed keep blocks are found
  with their section; markers inside code fences are text; nested, stray, and unclosed markers
  are problems and keep nothing; a kept block reappears unchanged at the end of its section;
  regenerating from a README that already holds the block keeps it once; a block whose section
  is left out is reported, not placed; a block under a non-standard heading is kept under it;
  folder drafts keep their folder README's blocks; the README check reports bad markers; and a
  plan that would drop a kept block from an existing README.md records it (Plan.dropped) and says
  so in words (lost_blocks_text), while a plan that keeps every block says nothing.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), documents/keep.py (kept_blocks, dropped), documents/build.py
  (create_readme_draft, plan_drafts, lost_blocks_text), and documents/preferences.py (ReadmeOptions, TITLES).

Settings / parameters
---------------------
KEEP wraps text in a named keep block.

Edge cases
----------
The regeneration test publishes a draft as README.md and builds again, as a person would.

Known limitations
-----------------
Placement inside a section is always after the generated text; that order is what is tested.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_keep.py -v
"""

import json
import unittest

from support import ProjectCase

from documents.build import create_readme_draft
from documents.keep import kept_blocks
from documents.preferences import ReadmeOptions, TITLES

RUN = '"""\nPurpose\n-------\nSort lab notes into dated folders for a small team.\n"""\nif __name__ == "__main__":\n    pass\n'


def keep(name, text):
    return f"<!-- readmebuilder:keep {name} -->\n{text}\n<!-- readmebuilder:end -->"


class KeepTests(ProjectCase):
    def test_blocks_and_problems(self):
        text = ("# T\n\n<!-- readmebuilder:keep -->\nIntro.\n<!-- readmebuilder:end -->\n\n## Usage\n\n" + keep("ci", "Run in CI.")
                + "\n\n```\n<!-- readmebuilder:keep shown -->\n```\n")
        blocks, problems = kept_blocks(text)
        self.assertEqual([(block.name, block.section) for block in blocks], [("line 3", ""), ("ci", "Usage")])
        self.assertEqual(problems, ())
        for bad in ("<!-- readmebuilder:keep a -->\nx\n", "<!-- readmebuilder:end -->\n",
                    "<!-- readmebuilder:keep a -->\n<!-- readmebuilder:keep b -->\n<!-- readmebuilder:end -->\n"):
            blocks, problems = kept_blocks(bad)
            self.assertEqual(blocks, (), bad)
            self.assertTrue(problems, bad)

    def test_kept_text_returns_to_its_section_once(self):
        self.write({"run.py": RUN, "README.md": "# Notes\n\nIntro.\n\n## Usage\n\n" + keep("ci", "Run it nightly in CI.")
                    + "\n\n## Gallery\n\n" + keep("pics", "Screenshots live on the lab wiki.") + "\n"})
        paths = create_readme_draft(self.root)
        text = paths[0].read_text(encoding="utf-8")
        usage = text.split("## Usage", 1)[1].split("\n## ", 1)[0]
        self.assertTrue(usage.rstrip().endswith(keep("ci", "Run it nightly in CI.")))
        self.assertIn("## Gallery\n\n" + keep("pics", "Screenshots live on the lab wiki."), text)
        self.assertEqual(json.loads(paths[2].read_text(encoding="utf-8"))["readme_draft"]["kept"], ["ci", "pics"])
        (self.root / "README.md").write_text(text.split("\n", 2)[2], encoding="utf-8")
        again = create_readme_draft(self.root)[0].read_text(encoding="utf-8")
        self.assertEqual(again.count("Run it nightly in CI."), 1)

    def test_left_out_section_is_reported_and_folders_keep_blocks(self):
        self.write({"run.py": RUN, "README.md": "# Notes\n\n## Usage\n\n" + keep("ci", "Run in CI.") + "\n",
                    "lib/a.py": "", "lib/README.md": "# lib/\n\nHelpers.\n\n" + keep("note", "Do not rename.") + "\n"})
        options = ReadmeOptions(tuple(title for title in TITLES if title != "Usage"))
        paths = create_readme_draft(self.root, folders=True, options=options)
        self.assertNotIn("Run in CI.", paths[0].read_text(encoding="utf-8"))
        draft = json.loads(paths[2].read_text(encoding="utf-8"))["readme_draft"]
        self.assertEqual(draft["kept"], [])
        self.assertIn("left out of this draft", draft["keep_problems"][0])
        self.assertIn("Do not rename.", (self.root / "lib" / "README_DRAFT.md").read_text(encoding="utf-8"))

    def test_a_run_that_would_drop_kept_text_says_so(self):
        from documents.build import lost_blocks_text, plan_drafts
        from documents.keep import dropped
        self.assertEqual(dropped("## A\n\n" + keep("x", "One.") + "\n" + keep("y", "Two.") + "\n", keep("x", "One.") + "\n"), ("y",))
        self.write({"run.py": RUN, "README.md": "# Notes\n\n## Usage\n\n" + keep("ci", "Run in CI.") + "\n"})
        self.assertEqual(plan_drafts([self.root]).dropped, [])
        options = ReadmeOptions(tuple(title for title in TITLES if title != "Usage"))
        plan = plan_drafts([self.root], options=options, publish=True)
        self.assertEqual(plan.dropped, [(self.root.resolve() / "README.md", ("ci",))])
        warning = lost_blocks_text(plan)
        self.assertTrue(warning.startswith("Warning: this run would drop text you marked to keep:"))
        self.assertIn("kept block ci would be dropped", warning)
        self.assertEqual(lost_blocks_text([]), "")

    def test_the_check_reports_unclosed_markers(self):
        self.write({"run.py": RUN, "README.md": "# Notes\n\n<!-- readmebuilder:keep x -->\nlost\n"})
        manifest = json.loads(create_readme_draft(self.root)[2].read_text(encoding="utf-8"))
        self.assertIn("never closed", manifest["readme_check"][0]["keep_problems"][0])


if __name__ == "__main__":
    unittest.main()
