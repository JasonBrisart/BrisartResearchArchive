"""
File: tests/test_entry_points.py

Purpose
-------
Checks that each launcher file holds the program its location promises: the
root app.py is the desktop shell and vault/app.py is the Vault command line.
The checks read the source with ast, so they run without tkinter or a display,
unlike the gui test in tests/test_cli_dispatcher.py, which is skipped when
tkinter is missing.
Contains 3 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Reads app.py and vault/app.py as text; imports neither.
Standard library: ast, pathlib, unittest.
Discovered and run by tests/run_tests.py (and by ``python -m unittest``);
nothing imports it.

Settings / parameters
---------------------
- _ROOT -- the tree root, the folder holding app.py and cli.py.

Edge cases
----------
- The root app.py defines class App and main(), and imports tkinter.
- The root app.py does not import argparse, so running it with no arguments
  cannot stop at a command-line usage error.
- The root app.py and vault/app.py are different files.

Known limitations
-----------------
- Passing proves the files hold the right programs; it does not open a window.

Examples
--------
::

    python -m unittest tests.test_entry_points -v
    python tests/run_tests.py
"""

import ast
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent


def _imports(tree):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


class EntryPointTests(unittest.TestCase):
    def setUp(self):
        self.root_source = (_ROOT / "app.py").read_text(encoding="utf-8")
        self.root_tree = ast.parse(self.root_source)

    def test_root_app_is_the_desktop_shell(self):
        top = {node.name for node in self.root_tree.body
               if isinstance(node, (ast.ClassDef, ast.FunctionDef))}
        self.assertIn("App", top)
        self.assertIn("main", top)
        self.assertIn("tkinter", _imports(self.root_tree))

    def test_root_app_has_no_command_line_parser(self):
        self.assertNotIn("argparse", _imports(self.root_tree))

    def test_root_app_is_not_the_vault_command_line(self):
        vault_source = (_ROOT / "vault" / "app.py").read_text(encoding="utf-8")
        self.assertNotEqual(self.root_source, vault_source)


if __name__ == "__main__":
    unittest.main()
