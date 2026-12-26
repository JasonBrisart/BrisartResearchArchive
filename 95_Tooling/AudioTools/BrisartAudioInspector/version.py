"""
Brisart Audio Analyzer — version and identity metadata.

Purpose:
    Single source of truth for Brisart Audio Analyzer's name, version, identity
    and the Brisart programs it needs.

Communication / relationships:
    Imported by cli.py, which uses REQUIRES to find the programs this one
    depends on. Brisart File Organizer finds this folder by NAME_FOLDER.

Settings / parameters:
    REQUIRES — {folder name: environment variable}. Each program is looked for
    in the environment variable's path first, then in a sibling folder with
    that name.
    NAME_FOLDER — the folder name other Brisart programs look for.

Edge cases:
    None; constants only.

Known limitations:
    None.

Examples:
    from version import NAME, VERSION, REQUIRES
"""

NAME = "Brisart Audio Analyzer"
VERSION = "0.3.0"
AUTHOR = "Jason Brisart"
AFFILIATION = "Brisart Research Archive"
REPOSITORY_NAME = "github.com/JasonBrisart/BrisartResearchArchive"
REPOSITORY_URL = "https://github.com/JasonBrisart/BrisartResearchArchive"

NAME_FOLDER = "BrisartAudioAnalyzer"
REQUIRES = {"BrisartAudioDecoder": "BRISART_AUDIO_DECODER"}
