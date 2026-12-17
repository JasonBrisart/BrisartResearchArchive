"""
File: version.py

Purpose
-------
Hold the one version number of ArchiveSnapshot. Every other file that shows or records a
  version (the window title, snapshot manifests, the daily log, python run.py --version) reads
  it from here, so a release changes one line.

Communication / relationships
-----------------------------
Imported by engine/app_info.py as APP_VERSION, which engine/, automation/, ui/ and cli.py
  re-use. Nothing here imports anything.

Settings / parameters
---------------------
__version__ is a plain dotted string: major.minor.patch.

Edge cases
----------
The value is written into every new ARCHIVE_MANIFEST.json as app_version; snapshots made by an
  earlier version keep the version they were made with and stay readable.

Known limitations
-----------------
Nothing checks that the value matches the newest docs/CHANGELOG.md entry; update both together.

Examples
--------
From the directory containing run.py:

    from version import __version__

    print(f"ArchiveSnapshot {__version__}")
"""

__version__ = "3.0.3"
