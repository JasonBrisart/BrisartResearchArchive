"""
File: version.py

Purpose
-------
Hold ReadmeBuilder's identity (name, version, author, and affiliation within Brisart Research
  Archive) and the names of the files it writes, in one leaf module, because the scanner must recognize
  those files so a second run never describes the first run's output.

Communication / relationships
-----------------------------
Imports nothing. Imported by cli.py (--version), project/files.py (OUTPUT_FILENAMES, so they are
  never scanned), documents/build.py (the output names), documents/readme.py,
  documents/folders.py, documents/analysis.py, and documents/manifest.py (attribution), and gui/window.py (title and
  attribution).

Settings / parameters
---------------------
APP_VERSION is 2.1.0. REPOSITORY_NAME and REPOSITORY_URL record where ReadmeBuilder itself is kept;
  they appear only in the manifest and never in a draft. README_FILENAME (README_DRAFT.md), ANALYSIS_FILENAME (README_ANALYSIS.md),
  and MANIFEST_FILENAME (README_BUILDER_MANIFEST.json) are the outputs; OUTPUT_FILENAMES is the
  three together.

Edge cases
----------
The output names are fixed so a project's existing README.md is never overwritten: every draft,
  for the project or for a folder, is README_DRAFT.md beside it.

Known limitations
-----------------
Renaming an output here also changes which files later scans skip; drafts written under an old
  name would then be scanned like project files.

Examples
--------
From the folder containing run.py:

    from version import APP_NAME, APP_VERSION
    print(f"{APP_NAME} v{APP_VERSION}")
"""

APP_NAME = "ReadmeBuilder"
APP_VERSION = "2.1.0"
AUTHOR = "Jason Brisart"
AFFILIATION = "Brisart Research Archive"
REPOSITORY_NAME = "BrisartDevTools"
REPOSITORY_URL = "https://github.com/JasonBrisart/BrisartDevTools"

README_FILENAME = "README_DRAFT.md"
ANALYSIS_FILENAME = "README_ANALYSIS.md"
MANIFEST_FILENAME = "README_BUILDER_MANIFEST.json"
OUTPUT_FILENAMES = (README_FILENAME, ANALYSIS_FILENAME, MANIFEST_FILENAME)
