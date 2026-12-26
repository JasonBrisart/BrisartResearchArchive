"""
Brisart File Organizer — recording discovery and the per-folder workspace.

Purpose:
    Finds recording files under a folder, identifies each by content (so renamed
    or moved files keep their cached results), and owns the workspace folder
    that stores listening profiles, transcripts, your voice clips, your group
    rules and every generated file.

Communication / relationships:
    Uses AUDIO_EXTENSIONS from audio/source.py, names from version.py and the
    Transcript model. Used by library/scan.py, library/search.py and cli.py.

Settings / parameters:
    Workspace: <recording folder>/_brisart_organizer/ containing listening/ (profile
    cache), transcripts/ (transcript cache), voices/ (your reference clips),
    groups.txt, catalog.md, index.json, plan.csv and undo.json.
    content_id hashes file size + first and last 1 MiB (whole file if ≤ 2 MiB).
    A cached profile is reused when its version matches PROFILE_VERSION and it
    was made with at least the requested listening coverage.

Edge cases:
    Hidden folders, the workspace and the _sorted output folder are never
    scanned. Byte-identical files share one content_id and are reported as
    duplicates. Corrupt cache files are treated as missing. Writes are atomic
    (temp file + rename), so an interrupted run never leaves half a file.

Known limitations:
    Two different files with identical size, head and tail would collide;
    for encoded audio this does not happen in practice.

Examples:
    ws = Workspace("D:/Audio")
    for path in find_audio(ws.root):
        profile = ws.load_profile(content_id(path), coverage=25)
"""

import hashlib
import json
import os

from audio.source import AUDIO_EXTENSIONS
from listening.listen import PROFILE_VERSION
from transcription.transcript import Transcript
from version import (LISTENING_DIRNAME, SORTED_DIRNAME, TRANSCRIPTS_DIRNAME, VOICES_DIRNAME,
                     WORKSPACE_DIRNAME)

SAMPLE_BYTES = 1 << 20


def find_audio(root):
    found = []
    for here, folders, files in os.walk(root):
        folders[:] = sorted(
            name for name in folders if not name.startswith(".") and name not in (WORKSPACE_DIRNAME, SORTED_DIRNAME)
        )
        found.extend(
            os.path.join(here, name) for name in sorted(files)
            if os.path.splitext(name)[1].lower() in AUDIO_EXTENSIONS
        )
    return found


def content_id(path):
    size = os.path.getsize(path)
    digest = hashlib.sha1(str(size).encode())
    with open(path, "rb") as handle:
        if size <= 2 * SAMPLE_BYTES:
            digest.update(handle.read())
        else:
            digest.update(handle.read(SAMPLE_BYTES))
            handle.seek(-SAMPLE_BYTES, os.SEEK_END)
            digest.update(handle.read(SAMPLE_BYTES))
    return digest.hexdigest()[:20]


def write_atomic(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.replace(temporary, path)


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


class Workspace:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.dir = os.path.join(self.root, WORKSPACE_DIRNAME)
        self.transcripts = os.path.join(self.dir, TRANSCRIPTS_DIRNAME)
        self.listening = os.path.join(self.dir, LISTENING_DIRNAME)
        self.voices = os.path.join(self.dir, VOICES_DIRNAME)

    def path(self, filename):
        return os.path.join(self.dir, filename)

    def ensure(self):
        for folder in (self.transcripts, self.listening, self.voices):
            os.makedirs(folder, exist_ok=True)

    def load_profile(self, cid, coverage):
        data = _read_json(os.path.join(self.listening, f"{cid}.json"))
        if not data or data.get("version") != PROFILE_VERSION or data.get("coverage", 0) < coverage:
            return None
        return data

    def save_profile(self, cid, profile):
        write_atomic(os.path.join(self.listening, f"{cid}.json"), json.dumps(profile, separators=(",", ":")))

    def load_transcript(self, cid, tag=None):
        """Cached transcript, or None. With a tag, only an entry made with that tag."""
        data = _read_json(os.path.join(self.transcripts, f"{cid}.json"))
        if not data or (tag is not None and data.get("tag") != tag):
            return None
        return Transcript.from_dict(data)

    def save_transcript(self, cid, tag, transcript):
        data = dict(transcript.to_dict(), tag=tag)
        write_atomic(os.path.join(self.transcripts, f"{cid}.json"), json.dumps(data, separators=(",", ":")))
