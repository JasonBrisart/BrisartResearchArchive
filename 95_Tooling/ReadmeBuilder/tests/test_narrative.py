"""
File: tests/test_narrative.py

Purpose
-------
Verify that a README written for a thinly documented project says what its code does, in plain
  sentences, and never repeats or lets stand a claim the code contradicts: documents/narrative.py
  (the description, features, options described from how the code uses them, what the program
  reads, writes, and connects to, and its TODO notes), documents/claims.py (code_claims and
  uncontradicted), and their use in documents/readme.py, documents/check.py (including a path
  written with a line number, as "where in the code" writes it), and documents/analysis.py.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), tests/test_behaviour.py (CLI and HOOK, the same two small
  projects), project/scan.py (scan_project), documents/narrative.py, documents/claims.py,
  documents/check.py (check_readmes), and documents/build.py (create_readme_draft).

Settings / parameters
---------------------
Each test writes one small project into a temporary folder and reads the draft, the analysis, or
  the check that ReadmeBuilder produces for it.

Edge cases
----------
An author's description wins over one written from the code unless it is a placeholder, a single
  word, or contradicted by the code; a one-word docstring stays when the code says nothing more.

Known limitations
-----------------
Checks the facts and key phrases the drafts contain, not how well every sentence reads.

Examples
--------
    python -m unittest tests.test_narrative
"""

import unittest

from support import ProjectCase
from test_behaviour import CLI, HOOK
from documents.build import create_readme_draft
from documents.check import check_readmes
from documents.claims import code_claims, uncontradicted
from documents.narrative import description, module_summary, option_uses
from project.scan import scan_project


class NarrativeTests(ProjectCase):
    def draft(self):
        return create_readme_draft(self.root)[0].read_text(encoding="utf-8")

    def test_an_undocumented_program_is_described_from_its_code(self):
        self.write({"run.py": CLI, "README.md": "# sensorlog\n\nTODO: write docs\n"})
        text, source = description(scan_project(self.root))
        self.assertEqual(source, "code")
        self.assertIn("collects readings from the `*.csv` files in `<folder>` and saves them to the SQLite database "
                      "`readings.db`", text, "the second step takes \"them\" rather than repeating its object")
        self.assertIn("It can also export to the file given with `--export`.", text)

    def test_options_are_described_from_how_the_code_uses_them(self):
        self.write({"run.py": CLI})
        uses = option_uses(scan_project(self.root))
        self.assertEqual(uses["folder"], "The folder whose `*.csv` files it reads.")
        self.assertEqual(uses["db"], "The SQLite database it saves to.")
        self.assertEqual(uses["export_path"], "The file it exports to.")
        draft = self.draft()
        self.assertIn("| `--db` | The SQLite database it saves to. Default: `readings.db`. |", draft)
        self.assertIn("- Exports to the file given with `--export`\n", draft, "the flag is not repeated in brackets")

    def test_draft_lists_what_it_touches_and_the_authors_todo(self):
        self.write({"run.py": CLI})
        draft = self.draft()
        self.assertIn("| Uses the SQLite database `readings.db` (table `readings`) | `run.py:14` |", draft)
        self.assertNotIn("| Reads files |", draft, "a vague row is left out when the same function's files are named")
        self.assertIn("Handle duplicate readings. (TODO in `run.py:", draft)

    def test_author_help_wins_over_the_code(self):
        self.write({"run.py": CLI.replace('add_argument("--db", default=DB)',
                                          'add_argument("--db", default=DB, help="Where readings go.")')})
        self.assertIn("| `--db` | Where readings go. |", self.draft())

    def test_web_service_is_not_called_offline(self):
        self.write({"app.py": HOOK})
        draft = self.draft()
        self.assertIn("is a web service that serves HTTP requests on `localhost:8080` and answers POST requests to "
                      "`/notify`", draft)
        self.assertNotIn("works offline", draft.lower())
        self.assertNotIn("| Serves HTTP requests |", draft, "Flask() and app.run() are one server: one row, with its port")

    def test_claims_the_code_contradicts(self):
        self.write({"app.py": HOOK})
        scan = scan_project(self.root)
        found = code_claims(scan, "Works offline with no dependencies. Set `HOOK_SECRET` in the environment variables. "
                                  "Run `python app.py --verbose`.")
        self.assertEqual(len(found), 4, found)
        self.assertIn("the code makes network requests to https://chat.example.org/api/post (app.py:8)", found[0])
        self.assertIn("the code imports flask, requests", found[1])
        self.assertIn("HOOK_SECRET", found[2])
        self.assertIn("--verbose", found[3])
        self.assertEqual(code_claims(scan, "Posts each alert to the team chat."), [])
        self.assertEqual(uncontradicted(scan, "Posts alerts to chat. Works offline."), "Posts alerts to chat.")

    def test_a_contradicted_readme_is_reported_and_not_repeated(self):
        self.write({"app.py": HOOK, "README.md": "# hook\n\nWorks offline, no dependencies.\n"})
        scan = scan_project(self.root)
        root = next(check for check in check_readmes(scan) if str(check.path) == "README.md")
        self.assertTrue(any("Works offline" in fact for fact in root.drifted_facts), root.drifted_facts)
        text, source = description(scan)
        self.assertEqual(source, "code")
        self.assertNotIn("offline", text.lower())

    def test_a_path_with_a_line_number_is_checked_as_the_path(self):
        self.write({"run.py": "print('hi')\n", "README.md": "# Tool\n\nSee `run.py:1` and `gone.py:3`.\n"})
        root = check_readmes(scan_project(self.root))[0]
        self.assertEqual(root.missing_references, ("gone.py",), "where-in-the-code references name real files")

    def test_an_honest_offline_claim_is_not_reported(self):
        self.write({"run.py": CLI, "README.md": "# sensorlog\n\nWorks offline and needs only the standard library.\n"})
        root = next(check for check in check_readmes(scan_project(self.root)) if str(check.path) == "README.md")
        self.assertEqual(root.drifted_facts, ())

    def test_a_library_names_its_functions(self):
        self.write({"mathbits/core.py": '"""Helpers."""\ndef moving_average(values, window=3):\n    return values\n'
                                        "def normalize(values):\n    return values\n"})
        scan = scan_project(self.root)
        text, source = description(scan)
        self.assertEqual((text, source), ("Sample Project is a Python library that provides `moving_average` and "
                                          "`normalize`.", "code"), "a one-word docstring gives way to the code")
        self.assertIn("- `normalize(values)`: normalizes values", self.draft())

    def test_a_one_word_summary_stays_when_the_code_says_nothing(self):
        self.write({"tool.py": '"""Tiny."""\ndef alpha():\n    pass\n'})
        scan = scan_project(self.root)
        self.assertEqual(module_summary(scan, scan.python.modules[0]), "Tiny.")

    def test_analysis_records_what_the_code_does(self):
        self.write({"run.py": CLI})
        analysis = create_readme_draft(self.root)[1].read_text(encoding="utf-8")
        self.assertIn("## What the Code Does", analysis)
        self.assertIn("| 3 | `run.py:export` | `--export` |", analysis)
        self.assertIn("- Handle duplicate readings. (TODO in `run.py:30`)", analysis)
        self.assertIn("| --db | (no help text; the code uses it as: The SQLite database it saves to.) |", analysis)


if __name__ == "__main__":
    unittest.main()
