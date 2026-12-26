"""
Brisart File Organizer — the rename/sort plan, applying it, and undoing it.

Purpose:
    Builds plan.csv (one row per recording: where it goes and what it will be
    called), lets you edit it in any spreadsheet, then carries it out by
    copying (default) or moving files, journaling every operation so the last
    apply can be reversed exactly.

Communication / relationships:
    plan_rows() is called by library/scan.py with analysed recordings.
    read_plan(), apply_plan() and undo_last() are called by cli.py.
    Journal lives at the workspace undo.json (name from version.py).

Settings / parameters:
    Columns: source, folder, new_name, suggested_title, title_from, voices,
    groups, topic, keywords. Only source, folder and new_name are acted on; the
    rest explain the suggestion. Leave new_name empty to skip a row. Folder
    uses "/" for nesting.
    Names: "012 - <title>.mp3" when a number (ep 12, #12, part 12, 012 …) is in the old
    filename (or, failing that, the track tag), otherwise "<title>.mp3"; no
    title keeps the original name. A file whose content is a different format
    than its extension says (a FLAC named .m4a) gets the correct extension.
    folders mode (from scan): auto (first matching group, else topic, else
    Unsorted) | groups | topics | none.

Edge cases:
    Illegal filename characters and Windows reserved names (CON, NUL, …) are
    neutralised; ".." in folders is dropped, so nothing lands outside the
    destination. Existing targets are never overwritten — " (2)", " (3)" are
    added. Sources missing or outside the recording folder are skipped and
    reported. Undo skips any file changed or recreated since apply, and
    removes folders it emptied. Dates in filenames (2024-05-01) are not
    mistaken for recording numbers.

Known limitations:
    Undo reverses only the most recent apply each time it runs (run it again
    for earlier ones). Plan rows refer to paths at scan time; rescan after
    reorganising by hand.

Examples:
    rows = read_plan(".../_brisart_organizer/plan.csv")
    apply_plan(root, rows, os.path.join(root, "_sorted"), move=False, journal_path=...)
    undo_last(journal_path)
"""

import csv
import json
import os
import re
import shutil

from library.workspace import write_atomic

COLUMNS = ("source", "folder", "new_name", "suggested_title", "title_from", "voices", "groups", "topic", "keywords")
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
_NUMBER = re.compile(r"(?i)(?:(?<![a-z])(?:ep(?:isode)?|part|pt|no|vol(?:ume)?|track)\.?|#)[\s._-]*(\d{1,4})(?!\d)")
_LEADING = re.compile(r"\s*(\d{1,4})(?!\d|[-_.]\d)")


def safe_component(text, limit=120):
    text = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", text or "")
    text = re.sub(r"\s+", " ", text).strip().strip(".").strip()
    if text.split(".")[0].upper() in RESERVED:
        text = "_" + text
    return text[:limit].rstrip(" .")


def safe_folder(text):
    parts = [safe_component(part) for part in re.split(r"[\\/]+", text or "")]
    return "/".join(part for part in parts if part)


def number_in_name(filename):
    stem = os.path.splitext(os.path.basename(filename))[0]
    match = _NUMBER.search(stem) or _LEADING.match(stem)
    return int(match.group(1)) if match else None


def _track_number(tags):
    match = re.match(r"\s*(\d{1,4})", tags.get("track", ""))
    return int(match.group(1)) if match else None


FORMAT_EXTENSIONS = {"MP3": ".mp3", "FLAC": ".flac", "WAV": ".wav", "AIFF": ".aiff"}
EXTENSION_FAMILIES = {".wave": ".wav", ".aif": ".aiff", ".aifc": ".aiff"}


def suggested_name(recording):
    base, ext = os.path.splitext(os.path.basename(recording.rel))
    real = FORMAT_EXTENSIONS.get((getattr(recording, "profile", None) or {}).get("format"))
    if real and EXTENSION_FAMILIES.get(ext.lower(), ext.lower()) != real:
        ext = real
    if not recording.title:
        return base + ext.lower()
    number = number_in_name(base)
    if number is None:
        number = _track_number(getattr(recording, "tags", {}) or {})
    title = safe_component(recording.title, 100)
    return (f"{number:03d} - {title}" if number is not None else title) + ext.lower()


def choose_folder(recording, mode):
    """(folder, reason); reason is empty when the recording fell through to Unsorted."""
    if mode == "none":
        return "", "no folders requested"
    group = recording.groups[0] if recording.groups and mode in ("auto", "groups") else None
    if group:
        return safe_folder(group[0]), f"group ({group[1]})"
    if recording.topic and mode in ("auto", "topics"):
        return safe_folder(recording.topic), "topic cluster"
    return "Unsorted", ""


def plan_rows(recordings):
    rows = []
    for recording in recordings:
        if recording.duplicate_of:
            continue
        rows.append({
            "source": recording.rel.replace(os.sep, "/"),
            "folder": recording.folder,
            "new_name": suggested_name(recording),
            "suggested_title": recording.title,
            "title_from": recording.title_source,
            "voices": "; ".join(f"{name} {share * 100:.0f}%" for name, share, _ in recording.voices),
            "groups": "; ".join(name for name, _ in recording.groups),
            "topic": recording.topic or "",
            "keywords": "; ".join(recording.keywords),
        })
    return rows


def write_plan(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def read_plan(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = {"source", "folder", "new_name"} - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"plan is missing column(s): {', '.join(sorted(missing))}")
        return list(reader)


def _inside(path, root):
    path, root = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(root))
    return os.path.commonpath([path, root]) == root


def _unique(path):
    if not os.path.exists(path):
        return path
    stem, ext = os.path.splitext(path)
    number = 2
    while os.path.exists(f"{stem} ({number}){ext}"):
        number += 1
    return f"{stem} ({number}){ext}"


def _load_journal(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return {"batches": []}


def apply_plan(root, rows, dest, move, journal_path, log=print):
    root, dest = os.path.abspath(root), os.path.abspath(dest)
    operations = []
    try:
        for row in rows:
            source = os.path.normpath(os.path.join(root, row.get("source", "")))
            name = safe_component(row.get("new_name", ""), 150)
            if not name:
                continue
            if not _inside(source, root) or not os.path.isfile(source):
                log(f"skipped (not found in the recording folder): {row.get('source')}")
                continue
            if not os.path.splitext(name)[1]:
                name += os.path.splitext(source)[1].lower()
            folder = safe_folder(row.get("folder", ""))
            target = _unique(os.path.join(dest, *folder.split("/"), name) if folder else os.path.join(dest, name))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if move:
                shutil.move(source, target)
            else:
                shutil.copy2(source, target)
            operations.append({"action": "move" if move else "copy", "source": source,
                               "target": target, "size": os.path.getsize(target)})
            log(f"{'moved' if move else 'copied'}: {row['source']} -> {os.path.relpath(target, dest)}")
    finally:
        if operations:
            journal = _load_journal(journal_path)
            journal["batches"].append({"dest": dest, "operations": operations})
            write_atomic(journal_path, json.dumps(journal, indent=1))
    return operations


def undo_last(journal_path, log=print):
    journal = _load_journal(journal_path)
    if not journal["batches"]:
        return None
    batch = journal["batches"].pop()
    undone = 0
    for op in reversed(batch["operations"]):
        target, source = op["target"], op["source"]
        if not os.path.isfile(target) or os.path.getsize(target) != op["size"]:
            log(f"left alone (missing or changed since apply): {target}")
            continue
        if op["action"] == "move":
            if os.path.exists(source):
                log(f"left alone (original location is occupied): {source}")
                continue
            os.makedirs(os.path.dirname(source), exist_ok=True)
            shutil.move(target, source)
        else:
            os.remove(target)
        undone += 1
        _prune(os.path.dirname(target), batch["dest"])
    if journal["batches"]:
        write_atomic(journal_path, json.dumps(journal, indent=1))
    else:
        os.remove(journal_path)
    return undone


def _prune(folder, stop):
    stop = os.path.abspath(stop)
    folder = os.path.abspath(folder)
    while _inside(folder, stop):
        try:
            os.rmdir(folder)
        except OSError:
            return
        if folder == stop:
            return
        folder = os.path.dirname(folder)
