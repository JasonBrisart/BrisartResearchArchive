"""
Brisart File Organizer — version and identity metadata.

Purpose:
    Single source of truth for Brisart File Organizer's name, version,
    identity, the Brisart programs it needs, and every filename and folder name the tool writes.

Communication / relationships:
    Imported by cli.py (which uses REQUIRES to find the programs this one
    depends on), library/workspace.py, library/scan.py,
    library/search.py and report/catalog.py. No other file defines these values.

Settings / parameters:
    REQUIRES — {folder name: environment variable}. Each program is looked for
    in the environment variable's path first, then in a sibling folder.
    WORKSPACE_DIRNAME — folder created inside the scanned recording folder that
    holds listening profiles, transcripts, voice clips, the catalog, the plan
    and the undo journal.
    VOICES_DIRNAME — folder inside the workspace where you put reference clips.
    SORTED_DIRNAME — default destination for `apply`, inside the recording folder.
    Both folders are skipped when scanning for audio.

Edge cases:
    None; constants only.

Known limitations:
    Renaming WORKSPACE_DIRNAME orphans existing caches and voice clips.

Examples:
    from version import NAME, VERSION
    print(f"{NAME} {VERSION}")
"""

NAME = "Brisart File Organizer"
VERSION = "0.3.0"
AUTHOR = "Jason Brisart"
AFFILIATION = "Brisart Research Archive"
REPOSITORY_NAME = "github.com/JasonBrisart/BrisartResearchArchive"
REPOSITORY_URL = "https://github.com/JasonBrisart/BrisartResearchArchive"

NAME_FOLDER = "BrisartFileOrganizer"
REQUIRES = {"BrisartAudioDecoder": "BRISART_AUDIO_DECODER", "BrisartAudioAnalyzer": "BRISART_AUDIO_ANALYZER"}

WORKSPACE_DIRNAME = "_brisart_organizer"
SORTED_DIRNAME = "_sorted"
TRANSCRIPTS_DIRNAME = "transcripts"
LISTENING_DIRNAME = "listening"
VOICES_DIRNAME = "voices"
CATALOG_FILENAME = "catalog.md"
INDEX_FILENAME = "index.json"
PLAN_FILENAME = "plan.csv"
GROUPS_FILENAME = "groups.txt"
UNDO_FILENAME = "undo.json"
