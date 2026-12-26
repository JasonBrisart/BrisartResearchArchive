"""
Brisart File Organizer — the scan: listen, recognise, analyse, sort, and write results.

Purpose:
    Runs the whole pipeline over a recording folder: find the recordings, listen
    to each one (or reuse what was heard before), recognise the voices you
    supplied clips for, read any transcripts and tags, work out titles,
    groups and topics, list what needs doing for each file, then write the
    catalog, index and the editable rename/sort plan. Nothing here moves or
    renames audio; that only happens in `apply`.

Communication / relationships:
    Called by cli.py (`scan`) and therefore run.py. Uses library/workspace.py
    for discovery and caches; Brisart Audio Analyzer's listening/listen.py (in
    worker processes when jobs > 1), listening/voices.py and
    listening/problems.py; transcription/sidecar.py, analysis/*,
    organize/plan.py and report/catalog.py. todos() adds this program's own
    notes (duplicates, unreadable files, missing titles, no matching group)
    to the Analyzer's audio problems.

Settings / parameters:
    coverage — percent of every minute listened to (default 25; 100 = all).
    jobs — recordings listened to in parallel (separate processes).
    similarity — topic clustering threshold for transcribed recordings (0–1).
    min_mentions — transcript mentions needed for a word rule.
    folders — how plan.csv picks folders: "auto" (your group, else topic,
    else Unsorted), "groups", "topics", or "none".
    voice_threshold — see listening/voices.py THRESHOLD.
    HOST_SHARE — a voice heard in at least 60 % of the recordings where anyone
    was recognised (3 or more such recordings) is treated as the host and left
    out of "With …" titles.

Edge cases:
    Files that cannot be decoded are listed with the reason and kept by name in
    the plan. A decoder crash on one file is recorded for that file and the
    scan continues. Byte-identical files are listened to once; the copy kept
    is the one with a transcript, else the one with the shortest path
    ("ep02.mp3" over "ep02 copy.mp3"). Ctrl+C keeps every profile and
    transcript finished so far. A missing groups.txt is created as a
    commented template and the voices/ folder is created empty.

Known limitations:
    Speed depends on format and coverage. Measured in testing at the default
    25 %: about 2.5 minutes of CPU per hour of 44.1 kHz stereo MP3 on one core,
    about four times that at --listen 100; WAV is much faster. --jobs spreads
    recordings over several cores.

Examples:
    scan("D:/Audio", coverage=25, jobs=4)
"""

from __future__ import annotations

import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime

from analysis.groups import cluster, label_clusters, match_rules, parse_rules, unit_vector
from analysis.highlights import highlights
from analysis.keywords import inverse_document_frequency, suggest_title, term_counts, top_terms, weigh
from analysis.text import tokenize
from audio.source import AudioError
from library.workspace import Workspace, content_id, find_audio, write_atomic
from listening.listen import listen
from listening.problems import format_clock, problems
from listening.voices import THRESHOLD, build_models, match, reference_files
from organize.plan import choose_folder, plan_rows, write_plan
from report.catalog import write_catalog, write_index
from transcription.sidecar import cache_tag, find_sidecar, read_sidecar
from transcription.transcript import Transcript
from version import CATALOG_FILENAME, GROUPS_FILENAME, INDEX_FILENAME, PLAN_FILENAME

LONG_TRANSCRIPT_TOKENS = 500
HOST_SHARE = 0.6
GROUPS_TEMPLATE = """\
# Brisart File Organizer groups. One group per line:   Group name: term, term, ...
#
#   voice:Name   the recording contains this person's voice (Name = a clip or folder in voices/)
#   tag:text     the text appears in the file's tags (title, artist, album, comment, ...)
#   word/phrase  in the filename or tags, or said in a transcript at least --min-mentions times
#                (transcripts are .srt/.vtt/.txt files saved next to the audio)
#
# "/" in a group name makes nested folders. The first matching line decides the folder.
# Remove the leading "# " from an example to use it, then scan again.
#
# Guests/Sarah Chen: voice:Sarah Chen, sarah chen
# Series/Lab Diaries: tag:lab diaries, lab diary
# Topics/Compilers: compiler, parser, bytecode
"""


@dataclass
class Recording:
    path: str
    rel: str
    content_id: str
    profile: dict | None = None
    error: str | None = None
    duplicate_of: str | None = None
    transcript: Transcript | None = None
    tokens: list = field(default_factory=list)
    scores: dict = field(default_factory=dict)
    keywords: list = field(default_factory=list)
    title: str = ""
    title_source: str = ""
    highlights: list = field(default_factory=list)
    voices: list = field(default_factory=list)
    unmatched: float | None = None
    guests: list = field(default_factory=list)
    groups: list = field(default_factory=list)
    topic: str | None = None
    folder: str = ""
    folder_reason: str = ""
    todos: list = field(default_factory=list)

    @property
    def tags(self):
        return (self.profile or {}).get("tags", {})


def scan(root, coverage=25, jobs=1, similarity=0.18, min_mentions=2, folders="auto",
         voice_threshold=THRESHOLD, log=print):
    workspace = Workspace(root)
    workspace.ensure()
    rules = _load_rules(workspace, log)
    recordings = [Recording(path, os.path.relpath(path, workspace.root), content_id(path))
                for path in find_audio(workspace.root)]
    live = _mark_duplicates(recordings)
    log(f"Found {len(recordings)} audio file(s), {len(recordings) - len(live)} duplicate(s). Listening to "
        f"{coverage}% of every minute.")

    pending = []
    for recording in live:
        recording.profile = workspace.load_profile(recording.content_id, coverage)
        if recording.profile is None:
            pending.append(recording)
    if len(live) - len(pending):
        log(f"{len(live) - len(pending)} recording(s) already listened to.")
    _listen_all(pending, coverage, jobs, workspace, log)
    _read_transcripts(live, workspace)
    have_references = _recognise_voices(workspace, live, voice_threshold, log)
    analyze(recordings, rules, similarity, min_mentions)
    _name_and_place(live, folders)
    for recording in recordings:
        recording.todos = todos(recording, have_references, bool(rules))

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows = plan_rows(recordings)
    write_catalog(workspace.path(CATALOG_FILENAME), recordings, workspace.root, stamp)
    write_index(workspace.path(INDEX_FILENAME), recordings, rows, stamp)
    write_plan(workspace.path(PLAN_FILENAME), rows)
    log(f"Catalog: {workspace.path(CATALOG_FILENAME)}")
    log(f"Rename plan (edit, then run apply): {workspace.path(PLAN_FILENAME)}")
    return recordings


def todos(recording, have_references, have_rules):
    """Everything that needs doing for one file, in plain words."""
    if recording.duplicate_of:
        return [f"Duplicate of {recording.duplicate_of}; delete one copy"]
    if recording.profile is None:
        return [f"Can't be read: {recording.error or 'unknown problem'}"]
    items = [item.replace("; rename it to", "; the plan renames it to")
             for item in problems(recording.profile, recording.rel, recording.unmatched, have_references)]
    if not recording.title:
        items.append("No title found (no title tag, transcript or known voice); name it in plan.csv")
    if have_rules and not recording.folder_reason:
        items.append("Fits none of your groups; it goes to Unsorted unless you add a rule or edit plan.csv")
    return items


def _mark_duplicates(recordings):
    kept = {}
    for recording in recordings:
        current = kept.get(recording.content_id)
        if current is None:
            kept[recording.content_id] = recording
            continue
        mine, theirs = bool(find_sidecar(recording.path)), bool(find_sidecar(current.path))
        if (mine, -len(recording.rel)) > (theirs, -len(current.rel)):
            kept[recording.content_id] = recording
    for recording in recordings:
        if kept[recording.content_id] is not recording:
            recording.duplicate_of = kept[recording.content_id].rel
    return [e for e in recordings if not e.duplicate_of]


def _listen_one(path, coverage):
    try:
        return listen(path, coverage), None
    except AudioError as exc:
        return None, str(exc)
    except Exception as exc:  # one bad file must not end a long scan
        return None, f"decoder failure ({type(exc).__name__}: {exc})"


def _listen_all(pending, coverage, jobs, workspace, log):
    if not pending:
        return
    began = time.monotonic()

    def finish(number, recording, profile, error):
        if profile is None:
            recording.error = error
            log(f"[{number}/{len(pending)}] {recording.rel}: can't be read ({error})")
            return
        recording.profile = profile
        workspace.save_profile(recording.content_id, profile)
        log(f"[{number}/{len(pending)}] {recording.rel}: {format_clock(profile['duration'])}, "
            f"{profile['format']} ({format_clock(time.monotonic() - began)} elapsed)")

    if jobs > 1 and len(pending) > 1:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            futures = {pool.submit(_listen_one, e.path, coverage): e for e in pending}
            for number, future in enumerate(as_completed(futures), 1):
                finish(number, futures[future], *future.result())
        return
    for number, recording in enumerate(pending, 1):
        finish(number, recording, *_listen_one(recording.path, coverage))


def _read_transcripts(live, workspace):
    for recording in live:
        sidecar = find_sidecar(recording.path)
        if not sidecar:
            continue
        tag = cache_tag(sidecar)
        recording.transcript = workspace.load_transcript(recording.content_id, tag)
        if recording.transcript is None:
            recording.transcript = read_sidecar(sidecar)
            workspace.save_transcript(recording.content_id, tag, recording.transcript)


def _recognise_voices(workspace, live, threshold, log):
    clips = reference_files(workspace.voices)
    if not clips:
        return False
    references = {}
    for name, paths in clips.items():
        for path in paths:
            cid = content_id(path)
            profile = workspace.load_profile(cid, 100)
            if profile is None:
                profile, error = _listen_one(path, 100)
                if profile is None:
                    log(f"voices/{name}: can't read {os.path.basename(path)} ({error})")
                    continue
                workspace.save_profile(cid, profile)
            references.setdefault(name, []).append(profile)
    models, problems = build_models(references, [e.profile for e in live if e.profile])
    for problem in problems:
        log(problem)
    if models is None:
        return False
    log(f"Recognising {len(models.people)} voice(s): {', '.join(sorted(models.people))}.")
    for recording in live:
        if recording.profile:
            recording.voices, recording.unmatched = match(recording.profile, models, threshold)
    return True


def analyze(recordings, rules, similarity=0.18, min_mentions=2):
    live = [e for e in recordings if not e.duplicate_of]
    spoken = [e for e in live if e.transcript is not None]
    for recording in spoken:
        recording.tokens = tokenize(recording.transcript.text())
    counts = [term_counts(e.tokens) for e in spoken]
    idf = inverse_document_frequency(counts)
    for recording, recording_counts in zip(spoken, counts):
        floor = 2 if len(recording.tokens) >= LONG_TRANSCRIPT_TOKENS else 1
        recording.scores = weigh(recording_counts, idf, min_count=floor)
        recording.keywords = top_terms(recording.scores, 8)
        recording.highlights = highlights(recording.transcript, recording.scores)
    vectors = [unit_vector(e.scores) for e in spoken]
    clusters = cluster(vectors, similarity)
    for members, label in zip(clusters, label_clusters(vectors, clusters)):
        for index in members:
            spoken[index].topic = label
    for recording in live:
        tag_text = " ".join(recording.tags.values())
        name_tokens = tokenize(os.path.splitext(os.path.basename(recording.rel))[0])
        recording.groups = match_rules(recording.tokens, rules, min_mentions, [v[0] for v in recording.voices],
                                     tag_text, name_tokens)


def _name_and_place(live, folders):
    counts = {}
    recognised = [e for e in live if e.voices]
    for recording in recognised:
        for name, _, _ in recording.voices:
            counts[name] = counts.get(name, 0) + 1
    hosts = {name for name, n in counts.items() if len(recognised) >= 3 and n / len(recognised) >= HOST_SHARE}
    for recording in live:
        recording.guests = [name for name, _, _ in recording.voices if name not in hosts]
        if recording.tags.get("title"):
            recording.title, recording.title_source = recording.tags["title"], "title tag"
        elif recording.keywords:
            recording.title, recording.title_source = suggest_title(recording.keywords), "transcript keywords"
        elif recording.guests:
            recording.title, recording.title_source = "With " + " & ".join(recording.guests), "recognised guests"
        recording.folder, recording.folder_reason = choose_folder(recording, folders)


def _load_rules(workspace, log):
    path = workspace.path(GROUPS_FILENAME)
    if not os.path.exists(path):
        write_atomic(path, GROUPS_TEMPLATE)
        log(f"Created {path}: add your own groups there (guests, series, topics).")
        log(f"Put a short clip of each regular voice in {workspace.voices} (e.g. 'Sarah Chen.mp3').")
    with open(path, encoding="utf-8-sig") as handle:
        rules, problems = parse_rules(handle.read())
    for problem in problems:
        log(f"{GROUPS_FILENAME} {problem}")
    return rules
