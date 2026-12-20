"""
File: run.py

Purpose
-------
ReadmeBuilder writes a finished-looking README for a Python project from the project's own files,
  offline and with the standard library only. It reads the code the way Python does, takes the
  project's name, version, author, purpose, options, examples, tests, and limitations from what
  the files already say, and lays them out in the Brisart README Standard: the same fourteen
  sections every time, from Overview and Quick Start to How It Works and License. Several
  projects can be described in one collection README. It also checks the README files a project
  already has and can draft one for every folder. Start it with run.py: with project folders it
  runs from the command line, and without them it opens the desktop window.

Communication / relationships
-----------------------------
Imports sys and cli.py (main) only, so starting the program loads nothing else until it is
  needed. The work is done by project/ (scanning and reading the project) and documents/ (writing
  the drafts); gui/ holds the window, and version.py holds the name and version. Nothing imports
  this file; tests/test_cli.py starts it as a separate process.

Settings / parameters
---------------------
Every argument is passed to cli.main; python run.py --help lists them. Without arguments, as
  when run.py is opened from a file manager where .py files start Python, the window opens. The
  project's existing README.md files are never changed: drafts are written as README_DRAFT.md,
  with README_ANALYSIS.md and README_BUILDER_MANIFEST.json beside them.

Edge cases
----------
On Python older than 3.10 it stops with a one-line message before importing anything else. The
  exit code is cli.main's: 0 after writing the files or closing the window, 1 when a folder is
  missing or a file cannot be written, 2 for an unknown argument.

Known limitations
-----------------
Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).
Python is read in depth; other languages appear in the file counts and folder tree only.
What a program does for its user is partly inferred from its structure and module headers, so
  the Features and How It Works sections should be read before publishing, and a project without
  module documentation gets a thinner draft.
Nothing runs the scanned project's code and nothing goes over the network.

Examples
--------
From the folder containing run.py:

    python run.py
    python run.py "C:\\Path\\To\\Project"
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
    python run.py "/path/to/project" --folders
    python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"

"""

import sys

if sys.version_info < (3, 10):
    raise SystemExit("ReadmeBuilder needs Python 3.10 or newer.")

from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
