"""
File: version.py

Purpose
-------
Be the one place where ReadmeBuilder's identity and version are written: its name, version,
  author, affiliation, and the repository that holds it, followed by the names of the files it
  writes. Every other module, test, and document reads or links to these constants instead of
  repeating them, so a release changes the version here and nowhere else.

Communication / relationships
-----------------------------
Imports nothing. Imported by cli.py (--version, the help description, and SETTINGS_FILENAME),
  project/files.py (OUTPUT_FILENAMES and SETTINGS_FILENAME, so they are never scanned),
  documents/build.py (the output names, PUBLISHED_FILENAME, and SETTINGS_FILENAME), documents/preferences.py
  (SETTINGS_FILENAME), documents/check.py (OUTPUT_FILENAMES and SETTINGS_FILENAME, never reported
  as missing), documents/readme.py and documents/folders.py (the name and version in
  each draft's first-line comment), documents/analysis.py (attribution), documents/manifest.py
  and documents/collection.py (identity, repository, and output names), documents/wording.py
  (the closing technical note), gui/window.py (title, attribution, repository, output names, and
  SETTINGS_FILENAME), tests/test_cli.py (APP_VERSION, compared with --version), and
  tests/test_documents.py (APP_VERSION, REPOSITORY_NAME, and REPOSITORY_URL, compared with the
  manifest). README.md, written by ReadmeBuilder itself, gives the version it reads here.

Settings / parameters
---------------------
The identity block follows the Brisart Research Archive baseline for version.py, the same six
  constants in the same order in every project of the archive:
  - APP_NAME: the program's name as shown to its user.
  - APP_VERSION: the release, as MAJOR.MINOR.PATCH; the only place the version is written.
  - AUTHOR: the author or maintainer.
  - AFFILIATION: Brisart Research Archive.
  - REPOSITORY_NAME: github.com/JasonBrisart/BrisartResearchArchive, the repository that holds
    every project of the archive.
  - REPOSITORY_URL: the same repository as an https address.
Project-specific constants follow the identity block. Here they are the outputs:
  README_FILENAME (README_DRAFT.md), ANALYSIS_FILENAME (README_ANALYSIS.md), and
  MANIFEST_FILENAME (README_BUILDER_MANIFEST.json); OUTPUT_FILENAMES is the three together.
  PUBLISHED_FILENAME (README.md) is the file written when publishing is asked for (--publish, or
  the window's README.md choice); it is not in OUTPUT_FILENAMES, because a published README is
  part of the project and is scanned like any other file.
  SETTINGS_FILENAME (.readmebuilder.json) is where a project keeps its saved settings
  (documents/preferences.py); it is written only when asked.

Edge cases
----------
Every value is a plain string literal, because ReadmeBuilder, scanning a project, reads identity
  constants from the syntax tree without running the code; a computed or imported value would not
  be found. The output names are fixed: every draft, for the project or for a folder, is
  README_DRAFT.md beside it, and an existing README.md is replaced only when publishing with
  permission (documents/build.py write_plan).

Known limitations
-----------------
Renaming an output here also changes which files later scans skip; drafts written under an old
  name would then be scanned like project files. The release history in docs/CHANGELOG.md names
  each version in its headings by necessity; those headings record past releases and are not a
  second source of the current version.

Examples
--------
From the folder containing run.py:

    from version import APP_NAME, APP_VERSION, REPOSITORY_URL
    print(f"{APP_NAME} v{APP_VERSION} ({REPOSITORY_URL})")
"""

APP_NAME = "ReadmeBuilder"
APP_VERSION = "3.10.1"
AUTHOR = "Jason Brisart"
AFFILIATION = "Brisart Research Archive"
REPOSITORY_NAME = "github.com/JasonBrisart/BrisartResearchArchive"
REPOSITORY_URL = "https://github.com/JasonBrisart/BrisartResearchArchive"

README_FILENAME = "README_DRAFT.md"
PUBLISHED_FILENAME = "README.md"
ANALYSIS_FILENAME = "README_ANALYSIS.md"
MANIFEST_FILENAME = "README_BUILDER_MANIFEST.json"
OUTPUT_FILENAMES = (README_FILENAME, ANALYSIS_FILENAME, MANIFEST_FILENAME)
SETTINGS_FILENAME = ".readmebuilder.json"
