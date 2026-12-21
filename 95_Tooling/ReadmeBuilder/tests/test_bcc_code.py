"""
File: tests/test_bcc_code.py

Purpose
-------
Verify project/bcc_code.py and where its results appear: the "##" header's sections and Purpose
  summary, job declarations with their parameters and line numbers, look-alikes in comments not
  counted, a file with no header, an oversized file reported instead of read, BCC jobs in the
  code guide, a .bcc file's Purpose as its row in Project Structure, and the manifest's
  bcc_analysis.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), project/bcc_code.py, project/scan.py (scan_project),
  documents/guide.py (reading_guide), and documents/build.py (create_readme_draft).

Settings / parameters
---------------------
ARM64 is a short .bcc file in the layout of BCC's own sources: a "##" header, then jobs.

Edge cases
----------
The oversized-file test lowers MAX_BCC_BYTES instead of writing megabytes.

Known limitations
-----------------
The samples follow BCC syntax as of this release; they are not taken from the BCC tree.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_bcc_code.py -v
"""

from pathlib import PurePosixPath
from unittest import mock
import json
import unittest

from support import ProjectCase

from documents.build import create_readme_draft
from documents.guide import reading_guide
from project import bcc_code
from project.bcc_code import analyze_bcc
from project.scan import scan_project

ARM64 = """## Purpose:
## AArch64 instruction encoding for the compiler. It knows the machine.
##
## Communication / relationships:
## compiler/codegen.bcc calls these jobs.

job register_form(base: Whole, rm: Whole,   rd: Whole):
    give Arm64.word(base + rm * 65536 + rd)
    ## job not_a_job(x: Whole):
job word(value: Whole):
    give Bytes.le(value, 4)
"""


class BccTests(ProjectCase):
    def test_header_and_jobs(self):
        self.write({"compiler/arm64.bcc": ARM64, "plain.bcc": "job only():\n    give 1\n"})
        arm, plain = analyze_bcc(self.root, [PurePosixPath("compiler/arm64.bcc"), PurePosixPath("plain.bcc"),
                                             PurePosixPath("notes.txt")])
        self.assertEqual(arm.summary, "AArch64 instruction encoding for the compiler.")
        self.assertEqual(arm.sections["Communication / relationships"], "compiler/codegen.bcc calls these jobs.")
        self.assertEqual([(job.name, job.parameters, job.line) for job in arm.jobs],
                         [("register_form", "base: Whole, rm: Whole, rd: Whole", 7), ("word", "value: Whole", 10)])
        self.assertEqual((plain.summary, [job.name for job in plain.jobs]), ("", ["only"]))
        with mock.patch.object(bcc_code, "MAX_BCC_BYTES", 10):
            self.assertIn("not read", analyze_bcc(self.root, [PurePosixPath("plain.bcc")])[0].error)

    def test_jobs_reach_the_guide_structure_and_manifest(self):
        self.write({"compiler/arm64.bcc": ARM64, "run.py": '"""Start the compiler."""\nif __name__ == "__main__": pass\n'})
        scan = scan_project(self.root)
        guide = reading_guide(scan, 200)
        self.assertIn("| `compiler/arm64.bcc` | 10 | Job | `word(value: Whole)` |", guide)
        self.assertIn("AArch64 instruction encoding for the compiler.", guide)
        paths = create_readme_draft(self.root, folders=True)
        folder = (self.root / "compiler" / "README_DRAFT.md").read_text(encoding="utf-8")
        self.assertIn("| `arm64.bcc` | AArch64 instruction encoding for the compiler. |", folder)
        modules = json.loads(paths[2].read_text(encoding="utf-8"))["bcc_analysis"]["modules"]
        self.assertEqual([job["name"] for job in modules[0]["jobs"]], ["register_form", "word"])


if __name__ == "__main__":
    unittest.main()
