"""
Brisart Audio Decoder — double-click entry point.

Purpose:
    Shows what is inside an audio file. With no arguments it asks for the file,
    so it works from a double-click or a bare `python run.py`.

Communication / relationships:
    Calls cli.main(["info", ...]); everything else lives behind cli.py.

Settings / parameters:
    Arguments, if given, are passed to cli.main unchanged.

Edge cases:
    An empty answer exits without doing anything. Surrounding quotes from
    drag-and-dropped paths are removed.

Known limitations:
    Only `info`; use cli.py to decode.

Examples:
    python run.py
    python run.py decode ep12.mp3 ep12.wav
"""

import sys

from cli import main

if __name__ == "__main__":
    arguments = sys.argv[1:]
    if not arguments:
        path = input("Audio file: ").strip().strip('"').strip("'")
        if not path:
            sys.exit(0)
        arguments = ["info", path]
    sys.exit(main(arguments))
