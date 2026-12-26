"""
Brisart File Organizer — searching cached transcripts.

Purpose:
    Finds every spoken mention of a word or phrase across the whole library
    and returns where it was said, with a timestamp and surrounding words, so
    "which recording did I talk about X in?" takes seconds.

Communication / relationships:
    Reads index.json (written by report/catalog.py) to know which transcript
    belongs to which file, and loads transcripts through library/workspace.py.
    Tokenizes with analysis/text.py so matching agrees with the catalog.
    Called by cli.py (`search`).

Settings / parameters:
    phrases — each is matched as a whole phrase, case-insensitive.
    context — words shown on each side of a match (default 8).

Edge cases:
    Requires a previous scan; returns None when index.json is missing.
    Untimed .txt transcripts report start=None. Duplicate files are searched once.

Known limitations:
    Exact token matching. Only recordings with a transcript file next to the
    audio (.srt/.vtt/.txt) are searchable; Brisart File Organizer does not turn speech
    into words itself.

Examples:
    for hit in search_library("D:/Audio", ["sarah chen", "compiler"]):
        print(hit["file"], format_clock(hit["start"]), hit["context"])
"""

import json

from analysis.text import tokenize
from library.workspace import Workspace
from version import INDEX_FILENAME


def search_library(root, phrases, context=8):
    workspace = Workspace(root)
    try:
        with open(workspace.path(INDEX_FILENAME), encoding="utf-8") as handle:
            index = json.load(handle)
    except (OSError, ValueError):
        return None
    wanted = [tuple(tokenize(phrase)) for phrase in phrases]
    wanted = [phrase for phrase in wanted if phrase]
    hits = []
    for entry in index.get("recordings", []):
        if entry.get("duplicate_of") or not entry.get("transcript"):
            continue
        transcript = workspace.load_transcript(entry["content_id"])
        if transcript is None:
            continue
        tokens, owners = [], []
        for position, word in enumerate(transcript.words):
            for token in tokenize(word.text):
                tokens.append(token)
                owners.append(position)
        for phrase in wanted:
            size = len(phrase)
            for i in range(len(tokens) - size + 1):
                if tuple(tokens[i:i + size]) != phrase:
                    continue
                first, last = owners[i], owners[i + size - 1]
                words = transcript.words
                snippet = " ".join(w.text for w in words[max(0, first - context):last + context + 1])
                hits.append({
                    "file": entry["file"], "phrase": " ".join(phrase),
                    "start": words[first].start, "context": snippet,
                })
    return hits
