"""
File: tests/test_template.py

Purpose
-------
Verify documents/template.py and templated drafts: placeholders are filled in the template's
  order with the template's own text kept; {{sections}} holds the rest in the chosen order; the
  contents line links only the sections that appear; a section named twice appears once;
  unknown placeholders, non-UTF-8 files, and oversized files are refused; the draft still opens
  with ReadmeBuilder's comment; and the README check still measures a published template draft
  against the standard.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), documents/template.py, documents/build.py
  (create_readme_draft), and documents/preferences.py (ReadmeOptions).

Settings / parameters
---------------------
TEMPLATE places Usage first under a house heading, then the remaining sections.

Edge cases
----------
The oversized-template test lowers MAX_TEMPLATE_BYTES instead of writing a large file.

Known limitations
-----------------
Templates have no conditionals, so none are tested.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_template.py -v
"""

from unittest import mock
import json
import unittest

from support import ProjectCase

from documents import template as template_module
from documents.build import create_readme_draft
from documents.preferences import ReadmeOptions
from documents.template import load_template, placeholders

TEMPLATE = "{{title}}\n\n{{byline}}\n\nLab house style.\n\n{{contents}}\n\n{{section: usage}}\n\n{{section: Usage}}\n\n{{sections}}\n"


class TemplateTests(ProjectCase):
    def test_template_lays_out_the_draft(self):
        self.write({"run.py": '"""\nPurpose\n-------\nSort lab notes into dated folders.\n"""\nAPP_VERSION = "1.0.0"\n'
                              'if __name__ == "__main__":\n    pass\n', "house.md": TEMPLATE})
        options = ReadmeOptions(("Overview", "Usage", "License"), template=str(self.root / "house.md"))
        paths = create_readme_draft(self.root, options=options)
        text = paths[0].read_text(encoding="utf-8")
        self.assertTrue(text.startswith("<!-- Draft written by ReadmeBuilder"))
        self.assertIn("# Sample Project\n\nVersion 1.0.0\n\nLab house style.\n\n**Contents:** [Usage](#usage) · "
                      "[Overview](#overview) · [License](#license)\n\n## Usage", text)
        self.assertEqual(text.count("## Usage"), 1)
        self.assertLess(text.index("## Overview"), text.index("## License"))
        draft = json.loads(paths[2].read_text(encoding="utf-8"))["readme_draft"]
        self.assertEqual(draft["template"], str(self.root / "house.md"))
        (self.root / "README.md").write_text(text, encoding="utf-8")
        check = json.loads(create_readme_draft(self.root)[2].read_text(encoding="utf-8"))["readme_check"][0]
        self.assertIn("Quick Start", check["missing_sections"], "the standard stays the measure")

    def test_bad_templates_are_refused(self):
        with self.assertRaises(ValueError):
            placeholders("{{title}} {{footer}}")
        with self.assertRaises(ValueError):
            placeholders("{{section: Gallery}}")
        self.write({"latin.md": b"caf\xe9 {{title}}", "ok.md": "{{title}}\n"})
        with self.assertRaises(ValueError):
            load_template(self.root / "latin.md")
        with self.assertRaises(ValueError):
            load_template(self.root / "missing.md")
        with mock.patch.object(template_module, "MAX_TEMPLATE_BYTES", 4), self.assertRaises(ValueError):
            load_template(self.root / "ok.md")


if __name__ == "__main__":
    unittest.main()
