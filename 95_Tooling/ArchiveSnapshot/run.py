"""
File: run.py

Purpose
-------
Start ArchiveSnapshot. This is only the entry point: cli.py beside it does the work. python run.py
  with no arguments opens the calendar window, and python run.py <command> runs that command, so
  one file starts the window, the command line and the daily automation. It was main.py before
  3.0.0; run.py is the name every Brisart tool uses for its entry point.

Communication / relationships
-----------------------------
Imports cli (main) and calls it when run as a script. Python puts this file's folder on the import
  path when it runs, which is how cli, version, engine/, automation/ and ui/ resolve from any
  working folder.

Settings / parameters
---------------------
Takes the command-line arguments documented in cli.py; python run.py --help lists them. With no
  arguments it opens the window.

Edge cases
----------
Importing run does nothing; only running it as a script starts the program. The exit status is the
  one cli.main returns. Scheduled tasks and shortcuts that still call main.py must be changed to
  run.py: main.py no longer exists.

Known limitations
-----------------
Importing run from another script requires that script to put this folder on sys.path first. The
  window needs tkinter and a display; every command-line command needs neither.

Examples
--------
From the directory containing run.py (or with its full path from anywhere):

    python run.py
    python run.py snapshot "C:\\Lab\\Notebooks" --name "Notebooks"
    python run.py check "C:\\Lab\\Notebooks"
    python run.py daily --once --config DAILY_SNAPSHOT_CONFIG.json
"""

from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
