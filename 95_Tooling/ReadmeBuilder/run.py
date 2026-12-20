"""
File: run.py

Purpose
-------
ReadmeBuilder writes a standard README for a project from the project's own files. It reads the
  code the way Python does, takes the project's name, version, author, purpose, options,
  examples, and limitations from what the files already say, lays them out in the same twelve
  sections every time, and marks with "To do" only what a person has to write. It also checks the
  README files a project already has for missing sections, paths that no longer exist, and
  outdated version numbers, and can draft a README for every folder. This file starts it: with a
  project folder it runs from the command line, and without one it opens the desktop window.

Communication / relationships
-----------------------------
Imports cli.py (main) only, so starting the program loads nothing else until it is needed. The
  work is done by project/ (scanning and reading the project) and documents/ (writing the
  drafts); gui/ holds the window. tests/test_cli.py starts this file as a separate process.

Settings / parameters
---------------------
Every argument is passed to cli.main; python run.py --help lists them. The project's existing
  README.md files are never changed: drafts are written as README_DRAFT.md beside them, with
  README_ANALYSIS.md and README_BUILDER_MANIFEST.json.

Edge cases
----------
On Python older than 3.10 it stops with a one-line message before importing anything else. The
  exit code is cli.main's: 0 after writing the files or closing the window, 1 when a folder is
  missing or a file cannot be written, 2 for an unknown argument.

Known limitations
-----------------
Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).
Python is read in depth; other languages appear in the file counts and folder tree only.
What a program does for its user cannot be read from its code, so the Features section always
  needs a person, and a project without docstrings gets mostly To do markers.
Nothing runs the scanned project's code and nothing goes over the network.

Examples
--------
    python run.py
    python run.py "C:\\Path\\To\\Project"
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
    python run.py "/path/to/project" --folders
"""

import sys

if sys.version_info < (3, 10):
    raise SystemExit("ReadmeBuilder needs Python 3.10 or newer.")

from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
