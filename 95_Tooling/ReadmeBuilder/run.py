"""
File: run.py

Purpose
-------
Start ReadmeBuilder: with a project folder it writes the README draft from the command line, and
  without one it opens the desktop window. Double-clicking this file opens the window.

Communication / relationships
-----------------------------
Imports cli.py (main) only, so starting the program loads nothing else until it is needed.

Settings / parameters
---------------------
Every argument is passed to cli.main; run python run.py --help for the list.

Edge cases
----------
The exit code is cli.main's: 0 after writing the files or closing the window, 1 when the folder
  is missing or a file cannot be written, 2 for an unknown argument.

Known limitations
-----------------
Needs Python 3.10 or newer (the standard-library module list comes from sys.stdlib_module_names).

Examples
--------
    python run.py
    python run.py "C:\\Path\\To\\Project"
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
"""

import sys

if sys.version_info < (3, 10):
    raise SystemExit("ReadmeBuilder needs Python 3.10 or newer.")

from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
