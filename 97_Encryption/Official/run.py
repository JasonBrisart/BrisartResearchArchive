"""
File: run.py

Purpose
-------
The one thing a person runs. With no arguments (``python run.py``, or a
double-click on run.py) it opens the encryption window; with arguments
(``python run.py <command>``) it runs that command of the command line. It
works from any working directory.

Communication / relationships
-----------------------------
Puts this folder on ``sys.path`` (so ``cli``, ``version``, ``gui``, and the
``brisart_security`` package import no matter where Python was started), then
hands over to gui/window.py's ``main`` or cli.py's ``main``. Nothing imports
run.py; tests/test_entry_points.py runs it in child processes.

Settings / parameters
---------------------
MINIMUM_PYTHON (3, 10): the oldest Python the toolkit supports. Arguments are
cli.py's; see ``python run.py --help``.

Edge cases
----------
An older Python stops here with a one-line message and exit status 2, before
any toolkit module is imported (their syntax needs 3.10). With no arguments on
a Python without tkinter (some minimal Linux installs), it says that the
window needs tkinter, points to ``python run.py --help``, and exits with
status 2. Otherwise the exit status is cli.py's: 0 success, 1 a reported
error, 2 a usage error.

Known limitations
-----------------
A double-click on Windows also opens a console window behind the encryption
window; it closes with the window.

Examples
--------
    python run.py
    python run.py selftest
    python run.py encrypt notes.txt notes.bsrs --key-file lab.key
"""
import sys
from pathlib import Path

MINIMUM_PYTHON = (3, 10)


def main(argv=None) -> int:
    if sys.version_info < MINIMUM_PYTHON:
        print(f"error: Python {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]} or newer is required", file=sys.stderr)
        return 2
    root = str(Path(__file__).resolve().parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    arguments = sys.argv[1:] if argv is None else list(argv)
    if not arguments:
        try:
            from gui import window
        except ImportError as exc:
            if getattr(exc, "name", None) not in ("tkinter", "_tkinter"):
                raise
            print("error: the window needs tkinter, which this Python does not have; "
                  "use the command line instead: python run.py --help", file=sys.stderr)
            return 2
        return window.main()
    import cli
    return cli.main(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
