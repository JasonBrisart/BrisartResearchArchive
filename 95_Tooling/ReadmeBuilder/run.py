"""
File: run.py

Purpose
-------
ReadmeBuilder writes a finished-looking README for a Python project from the project's own files,
  offline and with the standard library only. It reads the code the way Python does, takes the
  project's name, version, author, purpose, options, examples, tests, and limitations from what
  the files already say, reads what the code itself does (the files it reads and writes, the
  databases, web addresses, and programs it uses, the steps it takes and the options that turn
  them on) to fill the gaps the documentation leaves, and lays them out in the Brisart README Standard: the same fourteen
  sections every time, from Overview and Quick Start to How It Works and License, or in a
  template of your own. Text you mark to keep survives every regeneration. It checks the READMEs
  a project already has, including facts that have drifted from the code and claims the code
  contradicts, can run that check in
  CI across every project in a monorepo, shows how a new draft differs from the current README,
  and can draft a README for every folder or one collection README for several projects. Start it
  with run.py: with project folders it runs from the command line, and without them it opens the
  desktop window.

Communication / relationships
-----------------------------
Imports sys and cli.py (main) only, so starting the program loads nothing else until it is
  needed. The work is done by project/ (scanning and reading the project) and documents/ (writing
  the drafts); gui/ holds the window, and version.py holds the name and version. Nothing imports
  this file; tests/test_cli.py starts it as a separate process.

Settings / parameters
---------------------
Every argument is passed to cli.main; python run.py --help lists them. Without arguments, as
  when run.py is opened from a file manager where .py files start Python, the window opens. From
  the command line it writes drafts to review (README_DRAFT.md, with README_ANALYSIS.md and
  README_BUILDER_MANIFEST.json beside them) unless --publish asks for README.md itself; an
  existing README.md is replaced only after a Yes or with --overwrite-readme. A project's
  .readmebuilder.json, written only by --save-settings or the window's Save Settings, sets the
  starting options for that project.

Edge cases
----------
On Python older than 3.10 it stops with a one-line message before importing anything else. The
  exit code is cli.main's: 0 after writing the files, closing the window, a clean --check, or a
  --diff with no changes; 1 when a folder is missing, a file cannot be written, --check finds a
  stale README, or --diff finds a difference; 2 for an unknown argument or options that cannot be
  combined.

Known limitations
-----------------
Only Python and BCC (.bcc) files are read for their content; files in other languages appear in
  the file counts and folder tree but are not described.
Features and How It Works are partly inferred from the code's structure, its function names, and
  its module headers, so read them before publishing. Calls through self, callbacks, and plug-in
  registries are not followed, so a program built that way gets fewer steps.
Facts that exist only when a program runs are not seen, because the scanned code is never run:
  options added in a loop, file names built from user input, and values it reads from the
  network.
Projects are recognised by marker files (version.py, pyproject.toml, run.py, and similar); a
  project with none of them must be added by its own folder.

Examples
--------
From the folder containing run.py:
    python run.py
    python run.py "C:\\Path\\To\\Project"
    python run.py "/path/to/project" --output-dir "/path/to/drafts"
    python run.py "/path/to/project" --folders
    python run.py "/path/to/project" --diff
    python run.py "/path/to/archive" --discover --check --json
    python run.py "/path/to/tool_one" "/path/to/tool_two" --title "Lab Tools"
"""

import sys

if sys.version_info < (3, 10):
    raise SystemExit("ReadmeBuilder needs Python 3.10 or newer.")

from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
