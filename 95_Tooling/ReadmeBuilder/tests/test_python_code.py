"""
File: tests/test_python_code.py

Purpose
-------
Verify the Python analysis (project/python_code.py). shorten keeps the longest whole leading
  clause that fits, never one that leaves a bracket open, ends after a closed aside rather than
  cutting a word after it, and cuts at a word only when no clause fits, using a phrase-ending
  comma before an ellipsis but never a comma inside a list, and never leaving a bracket open; settings
  files are read from SETTINGS or CONFIG constants naming a bare file, and not from paths, other
  names, or test modules; help built from a constant imported from another project module is
  worked out, a name no module defines stays dynamic, and only store_true/store_false options are
  switches. Signals come from the syntax tree: the words
  "sys.argv", "tkinter", and "__main__" in strings do not count, so a module that only mentions them
  is never reported as the entry point, and a main block is found with either operand order. Only
  top-level classes and functions, async included, are listed. Imports are sorted into standard
  library, internal (relative imports included), and possibly third-party. Entry points leave out
  tests and rank by main block, name, and depth. Purposes come from six-section headers, with a
  short Purpose falling back to a real paragraph; header sections keep their line breaks and
  indentation, and Known limitations splits into statements at the margin. Argparse options with
  their help (worked out from concatenation, f-strings, join, and module-level names, or marked as
  built at run time), environment variables, the required Python version, identity constants, test
  counts, and dotted import names are read. Unparsable, oversized, undecodable, and
  too-deeply-nested files are reported, not fatal.

Communication / relationships
-----------------------------
Imports tests/support.py and project/python_code.py. Run by unittest discovery, or by pytest
  when it is installed.

Settings / parameters
---------------------
Every test works in its own temporary project (support.ProjectCase).

Edge cases
----------
The oversized-file test lowers MAX_SOURCE_BYTES instead of writing megabytes.

Known limitations
-----------------
The standard-library check uses this Python's sys.stdlib_module_names, so the exact list follows
  the interpreter running the tests.

Examples
--------
From the folder containing run.py:

    python -m unittest discover -s tests -p test_python_code.py -v
"""

from pathlib import PurePosixPath
from unittest import mock
import unittest

from support import ProjectCase

from project import python_code
from project.python_code import analyze_module, analyze_python, describe_docstring, is_test_path, shorten, statements

HEADER = '''"""
File: tool.py

Purpose
-------
Turn a folder of notes into one printable booklet, in order.

Communication / relationships
-----------------------------
Imports nothing from the application at all.
"""
'''


class ModuleTests(ProjectCase):
    def module(self, source, name="mod.py"):
        self.write({name: source})
        return analyze_module(self.root, PurePosixPath(name))

    def test_words_in_strings_are_not_signals(self):
        info = self.module('TEXT = "sys.argv tkinter if __name__ == \'__main__\':"\n# import argparse\n')
        self.assertFalse(info.has_main_block or info.uses_sys_argv or info.uses_tkinter or info.uses_argparse)

    def test_real_signals_are_found(self):
        info = self.module("import sys\nimport argparse\nfrom tkinter import ttk\nprint(sys.argv)\n"
                           "if '__main__' == __name__:\n    pass\n")
        self.assertTrue(info.has_main_block and info.uses_sys_argv and info.uses_tkinter and info.uses_argparse)

    def test_only_top_level_definitions_are_listed(self):
        info = self.module("class A:\n    def method(self):\n        def inner():\n            pass\n"
                           "def f():\n    def g():\n        pass\nasync def h():\n    pass\n")
        self.assertEqual((info.classes, info.functions), (("A",), ("f", "h")))

    def test_errors_are_reported_not_fatal(self):
        self.assertIn("does not parse (line 1)", self.module("def broken(:\n").error)
        self.assertEqual(self.module(b"\xef\xbb\xbfx = '\xff'\n", "bom.py").error, "", "a BOM and a bad byte still parse")
        with mock.patch.object(python_code, "MAX_SOURCE_BYTES", 10):
            self.assertIn("not read", self.module("x = 1234567890\n", "big.py").error)

    def test_six_section_header_gives_the_purpose(self):
        summary, purpose, sections = describe_docstring(HEADER.strip('"\n'))
        self.assertEqual(sections["Communication / relationships"], "Imports nothing from the application at all.")
        self.assertEqual(purpose, "Turn a folder of notes into one printable booklet, in order.")
        self.assertEqual(summary, purpose)

    def test_a_bare_purpose_falls_back_to_a_real_paragraph(self):
        doc = ("File: x.py\n\nPurpose\n-------\nReadmeBuilder\n\nCommunication / relationships\n"
               "-----------------------------\nDirect module imports: sys, pathlib, filesystem, generators.\n\n"
               "Additional module documentation\n-------------------------------\nReadmeBuilder\n\n"
               "A tiny no-dependency utility that scans a project folder.\n")
        self.assertEqual(describe_docstring(doc)[1], "A tiny no-dependency utility that scans a project folder.")
        self.assertEqual(describe_docstring("Short.\n\nMore text here.")[1], "Short.", "no sections: the first paragraph")


    def test_sections_keep_their_layout_and_statements_split_at_the_margin(self):
        doc = ("Known limitations\n-----------------\nFirst point that\n  continues here.\nSecond point.\n\n"
               "Examples\n--------\nFrom the folder:\n\n    python run.py\n        --flag\n")
        sections = describe_docstring(doc)[2]
        self.assertEqual(statements(sections["Known limitations"]), ["First point that continues here.", "Second point."])
        self.assertEqual(sections["Examples"], "From the folder:\n\n    python run.py\n        --flag")
        self.assertEqual(statements("Prose.\n\n    code()\nMore."), ["Prose.", "More."])

    def test_options_environment_version_identity_and_tests(self):
        info = self.module(
            "import argparse, os, sys\n"
            "if sys.version_info < (3, 10):\n    raise SystemExit\n"
            "__version__ = '1.2.3'\nAUTHOR = 'Ada'\nVERSION = 7\n"
            "p = argparse.ArgumentParser()\n"
            "p.add_argument('root', help='The   folder.')\n"
            "p.add_argument('-o', '--out', help='Where | to write.')\n"
            "p.add_argument(NAME)\n"
            "os.environ.get('APP_HOME'); os.getenv('APP_MODE'); os.environ['APP_KEY']; os.environ.get(dynamic)\n")
        self.assertEqual([(o.flags, o.help) for o in info.options],
                         [(("root",), "The folder."), (("-o", "--out"), "Where | to write.")], "a non-literal flag is left out")
        self.assertTrue(info.options[0].positional and not info.options[1].positional)
        self.assertEqual(info.env_vars, {"APP_HOME", "APP_MODE", "APP_KEY"})
        self.assertEqual(info.python_requires, (3, 10))
        self.assertEqual(info.identity, {"__version__": "1.2.3", "AUTHOR": "Ada"}, "only string constants")
        tests = self.module("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n    def helper(self): pass\n"
                            "def test_b(): pass\n", "tests/test_x.py")
        self.assertEqual((tests.test_count, tests.uses_unittest), (2, True))
        self.assertEqual(self.module("def test_not_a_test_file(): pass\n", "tools.py").test_count, 0)

    def test_help_text_worked_out_without_running(self):
        info = self.module(
            "import argparse\nPLAIN = 'Plain text.'\nJOINED = 'Two ' + 'parts.'\nSEP = ', '\nLATER = PLAIN\nLATER = input()\n"
            "p = argparse.ArgumentParser()\n"
            "p.add_argument('--a', help=PLAIN)\np.add_argument('--b', help=JOINED + ' More.')\n"
            "p.add_argument('--c', help=f'{PLAIN} {SEP}')\np.add_argument('--d', help=SEP.join(['x', 'y']))\n"
            "p.add_argument('--e', help=LATER)\np.add_argument('--f', help=str(1))\np.add_argument('--g')\n")
        self.assertEqual([(o.flags[0], o.help, o.help_dynamic) for o in info.options], [
            ("--a", "Plain text.", False), ("--b", "Two parts. More.", False), ("--c", "Plain text. ,", False),
            ("--d", "x, y", False), ("--e", "", True), ("--f", "", True), ("--g", "", False)])

    def test_imported_modules_keep_dotted_names(self):
        info = self.module("import project.files\nfrom documents.build import create\nfrom x import *\n")
        self.assertEqual(info.imported_modules, {"project.files", "documents.build", "documents.build.create", "x"})


class SummaryTests(ProjectCase):
    def test_imports_are_sorted_and_relative_ones_are_internal(self):
        self.write({"app.py": "import os, json\nimport requests\nfrom helpers import x\nfrom . import sibling\nimport pkg.sub\n",
                    "helpers.py": "", "pkg/sub.py": ""})
        summary = analyze_python(self.root, [PurePosixPath("app.py"), PurePosixPath("helpers.py"), PurePosixPath("pkg/sub.py")])
        self.assertEqual(summary.stdlib_imports, ("json", "os"))
        self.assertEqual(summary.internal_imports, ("helpers", "pkg"))
        self.assertEqual(summary.external_imports, ("requests",))

    def test_entry_points_leave_out_tests_and_rank(self):
        main = "if __name__ == '__main__':\n    pass\n"
        self.write({"tests/test_app.py": main, "tools/deep.py": main, "cli.py": "", "run.py": main, "analysis.py": "x = 'sys.argv'\n"})
        files = [PurePosixPath(name) for name in ("tests/test_app.py", "tools/deep.py", "cli.py", "run.py", "analysis.py")]
        summary = analyze_python(self.root, files)
        self.assertEqual(summary.entry_points, ("run.py", "tools/deep.py", "cli.py"))
        self.assertFalse(summary.uses_command_line)

    def test_test_paths(self):
        for path, wanted in (("tests/a.py", True), ("test/a.py", True), ("test_x.py", True), ("x_test.py", True),
                             ("contest.py", False), ("latest/run.py", False)):
            self.assertEqual(is_test_path(path), wanted, path)

    def test_modules_past_the_limit_are_counted(self):
        self.write({f"m{index}.py": "" for index in range(5)})
        with mock.patch.object(python_code, "MAX_MODULES", 3):
            summary = analyze_python(self.root, [PurePosixPath(f"m{index}.py") for index in range(5)])
        self.assertEqual((len(summary.modules), summary.not_analyzed), (3, 2))


class ImportedHelpTests(ProjectCase):
    def test_help_built_from_an_imported_project_constant_is_worked_out(self):
        self.write({"version.py": 'SETTINGS_FILENAME = ".tool.json"\n',
                    "cli.py": "import argparse\nfrom version import SETTINGS_FILENAME as NAME\np = argparse.ArgumentParser()\n"
                              "p.add_argument('--no-settings', action='store_true', help=f'Ignore a saved {NAME}.')\n"
                              "p.add_argument('--when', help=f'At {RUNTIME}.')\n"
                              "p.add_argument('--version', action='version', version='1', help='Print the version.')\n"})
        summary = analyze_python(self.root, [PurePosixPath("version.py"), PurePosixPath("cli.py")])
        options = {option.flags[0]: option for option in summary.options}
        self.assertEqual((options["--no-settings"].help, options["--no-settings"].help_dynamic), ("Ignore a saved .tool.json.", False))
        self.assertTrue(options["--when"].help_dynamic, "a name no module defines stays dynamic")
        self.assertEqual([flag for flag, option in options.items() if option.switch], ["--no-settings"],
                         "store_true is a switch; version and value options are not")


class ShortenAndSettingsTests(ProjectCase):
    def test_shorten_keeps_whole_clauses(self):
        self.assertEqual(shorten("Short enough.", 40), "Short enough.")
        long = "Infer what kind of project a scan describes (desktop app, command-line tool, web service, compiler, game)"
        self.assertEqual(shorten(long, 60), "Infer what kind of project a scan describes.", "a clause that opens a bracket is never used")
        check = ("Check every README.md against the project as it is now, so stale documentation is found before it "
                 "misleads anyone: which sections are missing and which files are gone")
        self.assertEqual(shorten(check, 120), "Check every README.md against the project as it is now, so stale "
                                              "documentation is found before it misleads anyone.", "the longest clause that fits")
        self.assertEqual(shorten(check, 80), "Check every README.md against the project as it is now.")
        self.assertEqual(shorten("ReadmeBuilder writes a finished README for a Python project from its own files, offline and "
                                 "with the standard library only.", 100),
                         "ReadmeBuilder writes a finished README for a Python project from its own files.", "a phrase-ending comma")
        self.assertTrue(shorten("Define the standard, the one layout the tool writes, checks, documents, prints, and stores for every "
                                "project in the archive", 80)
                        .endswith("…"), "a comma inside a list is never an ending")
        aside = ("Lay a draft out in a template the author supplies, for a project that must match a house layout "
                 "(a journal's software page, a department's format) while keeping the content")
        self.assertEqual(shorten(aside, 170), "Lay a draft out in a template the author supplies, for a project that must match "
                                              "a house layout (a journal's software page, a department's format).",
                         "a closed aside is a better ending than a word cut after it")
        open_bracket = "alpha beta gamma delta epsilon(one two three four five six seven eight nine ten eleven"
        self.assertEqual(shorten(open_bracket, 60), "alpha beta gamma delta epsilon…", "an ellipsis never leaves a bracket open")
        words = "word " * 60
        self.assertTrue(shorten(words, 50).endswith("word…") and len(shorten(words, 50)) <= 50, "no clause: cut at a word")

    def test_settings_files_named_in_constants(self):
        self.write({"version.py": 'SETTINGS_FILENAME = ".tool.json"\nCONFIG_PATH = "conf/x.toml"\nOTHER = "notes.json"\n',
                    "tests/test_x.py": 'TEST_CONFIG = "fixture.ini"\n'})
        summary = analyze_python(self.root, [PurePosixPath("version.py"), PurePosixPath("tests/test_x.py")])
        self.assertEqual(summary.settings_files, ((".tool.json", "SETTINGS_FILENAME", "version.py"),),
                         "paths, unrelated names, and test modules do not count")


class DeepNestingTests(ProjectCase):
    def test_source_too_deep_for_the_parser_is_reported_not_fatal(self):
        self.write({"deep.py": "x = " + "-" * 200_000 + "1\n", "chain.py": "x = a" + " + a" * 300_000 + "\n", "ok.py": ""})
        result = analyze_python(self.root, [PurePosixPath("chain.py"), PurePosixPath("deep.py"), PurePosixPath("ok.py")])
        errors = {module.path: module.error for module in result.modules}
        self.assertEqual(errors["deep.py"], "nested too deeply to analyze")
        self.assertEqual(errors["chain.py"], "nested too deeply to analyze")
        self.assertEqual(errors["ok.py"], "")


if __name__ == "__main__":
    unittest.main()
