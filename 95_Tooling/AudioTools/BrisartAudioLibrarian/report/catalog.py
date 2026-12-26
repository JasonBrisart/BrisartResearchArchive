"""
Brisart File Organizer — catalog.md and index.json.

Purpose:
    Writes the human-readable catalog — a to-do list for the whole folder
    first, then who is in which recordings, your groups, topics, duplicates and
    unreadable files, then one entry per recording with its suggested title,
    format, length, tags, voices, speech level, to-dos and (when a transcript
    exists) keywords and timestamped highlights — plus the machine-readable
    index that search and other tools read.

Communication / relationships:
    Called by library/scan.py after everything is known. index.json is read by
    library/search.py. Uses version.py for the generator line and
    transcription/transcript.py for clock formatting.

Settings / parameters:
    HIGHLIGHT_WORDS — highlight passages are cut to 40 words in the catalog.

Edge cases:
    Recordings without a title show their filename as the heading. Unreadable
    files appear under "Can't be read" with the reason. Duplicates are listed
    once under "Duplicates" and not repeated as recordings.

Known limitations:
    The catalog is regenerated on each scan; edits to it are not kept. Put
    lasting decisions in plan.csv, groups.txt or voices/.

Examples:
    write_catalog(".../catalog.md", recordings, root, "2026-12-25 16:30")
"""

import json
import os
from collections import defaultdict

from library.workspace import write_atomic
from listening.problems import format_clock
from version import NAME, VERSION

HIGHLIGHT_WORDS = 40


def _excerpt(text):
    words = text.split()
    return " ".join(words[:HIGHLIGHT_WORDS]) + (" …" if len(words) > HIGHLIGHT_WORDS else "")


def _section(lines, title, items):
    if items:
        lines += [f"## {title}", ""] + items + [""]


def write_catalog(path, recordings, root, stamp):
    live = [e for e in recordings if not e.duplicate_of]
    heard = [e for e in live if e.profile]
    total = sum(e.profile["duration"] or 0 for e in heard)
    lines = [
        f"# Recording catalog — {os.path.basename(root)}", "",
        f"{len(recordings)} audio files · {len(heard)} listened to · {format_clock(total)} of audio · "
        f"generated {stamp} by {NAME} {VERSION}", "",
    ]
    work = [f"- `{e.rel}` — {item}" for e in recordings for item in e.todos]
    _section(lines, f"What needs doing ({len(work)})", work)
    people, groups, topics = defaultdict(list), defaultdict(list), defaultdict(list)
    for recording in live:
        for name, share, _ in recording.voices:
            people[name].append(f"`{recording.rel}` ({share * 100:.0f}%)")
        for name, reason in recording.groups:
            groups[name].append(f"`{recording.rel}` ({reason})")
        if recording.topic:
            topics[recording.topic].append(f"`{recording.rel}`")
    _section(lines, "Voices", [f"- **{n}** — {len(v)}: {', '.join(v)}" for n, v in sorted(people.items())])
    _section(lines, "Your groups", [f"- **{n}** — {len(v)}: {', '.join(v)}" for n, v in sorted(groups.items())])
    _section(lines, "Topic clusters", [f"- **{n}** — {len(v)}: {', '.join(v)}"
                                       for n, v in sorted(topics.items(), key=lambda kv: (-len(kv[1]), kv[0]))])
    lines += ["## Recordings", ""]
    for recording in live:
        lines += [f"### {recording.title or os.path.basename(recording.rel)}", "", f"`{recording.rel}`", ""]
        profile = recording.profile
        if profile is None:
            lines += [f"- Can't be read: {recording.error}", ""]
            continue
        facts = [f"{profile['format']}", f"{format_clock(profile['duration'])}",
                 f"{profile['sample_rate']} Hz", f"{profile['channels']} ch"]
        lines.append("- " + " · ".join(facts) + f" · heard {profile['coverage']}%")
        if recording.title:
            lines.append(f"- Title from: {recording.title_source}")
        if profile.get("tags"):
            lines.append("- Tags: " + "; ".join(f"{k}: {v}" for k, v in sorted(profile["tags"].items())))
        level = profile.get("speech_level_db")
        lines.append(f"- Speech: {profile['speech_ratio'] * 100:.0f}% of heard audio"
                     + (f", level {level:.0f} dBFS" if level is not None else ""))
        if recording.voices:
            lines.append("- Voices: " + ", ".join(f"{n} ({s * 100:.0f}%, first at {format_clock(t)})"
                                                 for n, s, t in recording.voices))
        if recording.groups:
            lines.append("- Your groups: " + ", ".join(f"{n} ({r})" for n, r in recording.groups))
        if recording.topic:
            lines.append(f"- Topic: {recording.topic}")
        lines.append(f"- Goes to: {recording.folder or '(folder root)'}")
        if recording.keywords:
            lines.append(f"- Keywords: {', '.join(recording.keywords)}")
        if recording.todos:
            lines += ["", "To do:", ""] + [f"- {item}" for item in recording.todos]
        if recording.highlights:
            lines += ["", "Highlights:", ""]
            for item in recording.highlights:
                where = f"`{format_clock(item['start'])}` " if item["start"] is not None else ""
                lines.append(f"- {where}{_excerpt(item['text'])}")
        lines.append("")
    write_atomic(path, "\n".join(lines))


def write_index(path, recordings, rows, stamp):
    plan = {row["source"]: row for row in rows}
    entries = []
    for recording in recordings:
        profile = recording.profile or {}
        row = plan.get(recording.rel.replace(os.sep, "/"), {})
        entries.append({
            "file": recording.rel.replace(os.sep, "/"),
            "content_id": recording.content_id,
            "duplicate_of": recording.duplicate_of,
            "error": recording.error,
            "format": profile.get("format"),
            "duration": profile.get("duration"),
            "coverage": profile.get("coverage"),
            "tags": profile.get("tags", {}),
            "speech_ratio": profile.get("speech_ratio"),
            "speech_level_db": profile.get("speech_level_db"),
            "dead_air": profile.get("dead_air", []),
            "voices": [{"name": n, "share": s, "first_heard": t} for n, s, t in recording.voices],
            "unmatched_speech": recording.unmatched,
            "transcript": recording.transcript is not None,
            "title": recording.title,
            "title_from": recording.title_source,
            "keywords": recording.keywords,
            "groups": [{"name": n, "because": r} for n, r in recording.groups],
            "topic": recording.topic,
            "highlights": recording.highlights,
            "todo": recording.todos,
            "suggested_folder": row.get("folder"),
            "suggested_name": row.get("new_name"),
        })
    payload = {"generator": f"{NAME} {VERSION}", "generated": stamp, "recordings": entries}
    write_atomic(path, json.dumps(payload, indent=1, ensure_ascii=False))
