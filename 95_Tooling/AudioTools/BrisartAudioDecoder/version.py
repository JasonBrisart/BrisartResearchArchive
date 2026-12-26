"""
Brisart Audio Decoder — version and identity metadata.

Purpose:
    Single source of truth for Brisart Audio Decoder's name, version and identity.

Communication / relationships:
    Imported by cli.py. Programs that depend on this one (Brisart Audio
    Analyzer, Brisart File Organizer) locate this folder by its name, NAME_FOLDER.

Settings / parameters:
    NAME_FOLDER — the folder name other Brisart programs look for next to themselves.

Edge cases:
    None; constants only.

Known limitations:
    None.

Examples:
    from version import NAME, VERSION
"""

NAME = "Brisart Audio Decoder"
VERSION = "0.3.0"
AUTHOR = "Jason Brisart"
AFFILIATION = "Brisart Research Archive"
REPOSITORY_NAME = "github.com/JasonBrisart/BrisartResearchArchive"
REPOSITORY_URL = "https://github.com/JasonBrisart/BrisartResearchArchive"

NAME_FOLDER = "BrisartAudioDecoder"
