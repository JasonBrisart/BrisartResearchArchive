"""
Brisart File Organizer — double-click entry point.

Purpose:
    Scans a recording folder with default settings. With no arguments it asks
    for the folder, so it works from a double-click or a bare `python run.py`.

Communication / relationships:
    Calls cli.main(["scan", ...]); everything else lives behind cli.py.

Settings / parameters:
    Any arguments are passed to `scan` unchanged (e.g. --jobs 4 --listen 100).

Edge cases:
    An empty answer to the folder prompt exits without doing anything.
    Surrounding quotes from drag-and-dropped paths are removed.

Known limitations:
    Only scans; use cli.py for search, apply and undo.

Examples:
    python run.py
    python run.py "D:/Audio" --jobs 4
"""

import sys

from cli import main

if __name__ == "__main__":
    arguments = sys.argv[1:]
    if not arguments:
        folder = input("Folder with your recordings: ").strip().strip('"').strip("'")
        if not folder:
            sys.exit(0)
        arguments = [folder]
    sys.exit(main(["scan", *arguments]))
