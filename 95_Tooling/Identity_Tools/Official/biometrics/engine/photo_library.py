"""
File: biometrics/engine/photo_library.py

Purpose
-------
Keep the pictures behind a profile, sealed, and show them back the way a
person thinks of them: one folder per part of the body, and inside it the
pictures numbered in the order they were taken -- ear-1, ear-2, ear-3 -- under
the profile's name.

A picture is kept as an attachment on the profile's own record, sealed with
the keyring's master key exactly like a template (biometrics/engine/
attachments.py), so it is encrypted on disk and can be opened only with the
unlocked keyring. The original file is never touched or deleted. The stored
names are internal (``pic-<part>-<date>-<time>-<n>.<ext>``); the numbered
labels are worked out from the order each time the library is listed, so a
picture's label moves up when an older one is removed, and nothing has to be
renamed or re-sealed.

Three things put pictures here: enrolling from files, importing photos into
automatic profiles, and (already, before this module) the camera in Live
View. When an automatic "Profile N" turns out to be an enrolled person, the
existing merge (enrollment.merge_identities) moves the pictures across with
the rest; their capture times travel in their names, so they fall into place
in the other profile's numbering.

Public interface:
- class PhotoLibraryError(ValueError) -- Raised when a picture cannot be
  kept, listed or exported.
- PHOTOS_PER_PART, MAX_PICTURE_BYTES, MAX_LIBRARY_BYTES -- The limits.
- PICTURE_EXTENSIONS -- The only extensions a library picture may have.
- parse_name(attachment_name) -> dict or None -- The part, order and
  extension an attachment name stands for; None for any other attachment.
- list_parts(record) -> list -- ``[{"part", "count", "pictures": [{"number",
  "label", "name", "size", "taken"}]}]``, parts in name order, pictures in
  the order taken.
- count_pictures(record) -> int; library_bytes(record) -> int.
- find_picture(record, part, number) -> str -- The stored name of a picture.
- keep_picture(record, part, data, master_key, clock=time.time) ->
  (record, kept) -- Seal one picture; kept is False for one already kept.
- keep_files(record, modality, paths, master_key, clock=time.time) ->
  (record, kept, notes) -- Seal the pictures among some files.
- keep_sources(record, sources, master_key, clock=time.time) ->
  (record, kept, notes) -- keep_files() for a {modality: paths} mapping.
- open_picture(record, name, master_key) -> bytes -- One picture, opened.
- preview_pgm(data, max_side=360) -> bytes -- A small grey PGM of a picture,
  for a window to show.
- export(record, master_key, out_dir, parts=None) -> list -- Write the
  pictures, opened, to <out_dir>/<name>/<part>/<part>-<n>.<ext>.
- summary_lines(record) -> list -- The library as printable lines.
- tree_rows(record) -> list; parse_row_id(iid) -> (kind, value); part_of(record,
  iid) -> part or None -- The library as rows for a window's tree, and what a
  row's iid stands for.
- export_notice(written) -> str -- What to tell the user after an export.

Design notes:

Sorting. Within a part, pictures the camera kept before 1.55.0 (``live-``
names, a slot number that cycles) come first in slot order; pictures kept
since (``pic-`` names, a UTC date, time and counter) follow in time order.
The two cannot be interleaved because the older names hold no time. Labels
count across both.

Dedup and limits. A picture whose SHA-256 matches one already kept for the
part is not kept twice. Each part keeps its newest PHOTOS_PER_PART pictures
of this module's kind; the camera's own ``live-`` pictures have their own
40-slot cycle (gui/widgets/live_view.py), so a part the camera also fills can
hold up to twice as many. A picture above MAX_PICTURE_BYTES is not kept, and
neither is one that would take a profile's pictures past MAX_LIBRARY_BYTES.
The pictures live inside the profile's record file, which every verify and
every identify loads whole; these limits are what keeps that file a usable
size.

Exporting is the only time a picture is written unencrypted. It refuses to
write into a folder that already holds something, gives every file owner-only
permissions where the platform supports them, and writes nothing besides the
pictures.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader, pgm (biometrics/codecs/)
- biometrics.engine.attachments (biometrics/engine/attachments.py)
- biometrics.identity.identity_record (remove_attachment)
- common.atomic_io (atomic_write_bytes, SENSITIVE_FILE_MODE)
Standard library: hashlib, math, os, pathlib, re, time.
Imported by:
- biometrics/app.py (``photos`` commands; ``enroll``)
- biometrics/engine/auto_profiles.py (apply)
- gui/widgets/photo_library_window.py, gui/tabs/tab_biometrics.py (Enroll)
Covered by tests: biometrics/tests/test_photo_library.py.

Settings / parameters
---------------------
- PHOTOS_PER_PART = 40 -- Pictures kept per part (oldest dropped); the same
  number the camera keeps.
- MAX_PICTURE_BYTES = 2 MiB -- Largest single picture kept, as a file.
- MAX_LIBRARY_BYTES = 64 MiB -- Most picture bytes (as files, before
  sealing) one profile may hold.
- Picture formats kept: whatever image_loader.sniff() names -- PNG, JPEG,
  BMP, TIFF and the netpbm family -- stored as PICTURE_EXTENSIONS (pgm, ppm,
  pbm, png, jpg, bmp, tif). An attachment with any other extension is not a
  library picture, so an export can never write an executable or a script.
- The switch for keeping pictures lives in biometrics/engine/profile_storage.py
  (``keep_pictures``, off until a lab turns it on); this module keeps what it
  is asked to.

Edge cases
----------
- keep_picture() raises PhotoLibraryError for a part name with nothing
  usable in it, data that is not bytes or is empty, a picture over
  MAX_PICTURE_BYTES, data that is not a picture, or a profile at
  MAX_LIBRARY_BYTES; a failed sealing is reported the same way.
- keep_files() decides what a file is from its first bytes, before its size:
  a file that is not a picture is skipped without a note however large (a
  voice recording or a video is not expected to be one); a picture that
  cannot be read or is too large is noted and the rest carry on; and it
  stops after PHOTOS_PER_PART pictures with a note saying how many were left
  out.
- A part name is reduced to letters, digits and underscores (spaces and
  anything else become "_"), at most 40 characters.
- A picture in a profile's attachments whose name this module did not make,
  or that a merge renamed past the attachment name limit, is not part of the
  library: list_parts() ignores it and nothing removes it.
- A name a merge prefixed with ``merged-`` is read as the name without it.
- export() raises PhotoLibraryError if the person's folder already exists and
  is not empty, if a part asked for has no pictures, or if a picture will not
  open (wrong keyring, damaged record); pictures already written stay.
- A profile name that is empty, is a reserved Windows device name, or holds
  characters a folder cannot have is turned into a usable folder name; two
  profiles with the same name share one folder name, so the second export
  needs another folder.
- preview_pgm() raises PhotoLibraryError for a picture this tool cannot
  decode. Colour pictures are shown in grey.

Known limitations
-----------------
- Pictures live inside the record file (KI-058): a profile with many large
  pictures makes every load of it slower. A separate picture store would fix
  that; it would change where data lives and is not part of this release.
- The names, counts, sizes and, for pictures kept since 1.55.0, the capture
  times of the pictures are stored in the clear in the record, as attachment
  names and sizes always have been; only the picture itself is encrypted.
- Order inside a part is capture order only for pictures kept since 1.55.0;
  older camera pictures are in slot order, which loses the true order once the
  camera has gone round its 40 slots.
- The camera's Live View still names its own pictures ``live-<part>-<slot>``
  and is not limited by MAX_LIBRARY_BYTES.
- Pictures are held as files, not as what a sensor produced: a photo
  edited, cropped or re-encoded before import is kept as it was given.
- Security rests on BSR2, a custom research construction that has not been
  independently audited (see docs/SECURITY.md); do not treat it as a
  replacement for vetted, audited cryptography.

Examples
--------
Call shapes only, not a runnable script: record, key and paths stand for
values the caller supplies.

::

    from biometrics.engine import photo_library
    record, kept, notes = photo_library.keep_files(record, "ear", paths, key)
    for part in photo_library.list_parts(record):
        print(part["part"], part["count"])       # ear 3
    photo_library.export(record, key, "pictures_out")
    # pictures_out/Ana Lopez/ear/ear-1.pgm, ear-2.pgm, ear-3.pgm
"""

import hashlib
import math
import os
import re
import time
from pathlib import Path

from biometrics.codecs import image_loader, pgm
from biometrics.engine import attachments
from biometrics.identity import identity_record
from common.atomic_io import SENSITIVE_FILE_MODE, atomic_write_bytes

PHOTOS_PER_PART = 40
MAX_PICTURE_BYTES = 2 * 1024 * 1024
MAX_LIBRARY_BYTES = 64 * 1024 * 1024
MAX_PART_LENGTH = 40
MAX_FOLDER_LENGTH = 80
_NEW_PICTURE = 1
_CAMERA_PICTURE = 0

PICTURE_EXTENSIONS = ("pgm", "ppm", "pbm", "png", "jpg", "bmp", "tif")
_EXT = "(?P<ext>" + "|".join(PICTURE_EXTENSIONS) + ")"
_PIC = re.compile(r"^pic-(?P<part>[A-Za-z0-9_]{1,40})-(?P<day>\d{8})-(?P<time>\d{6})-(?P<k>\d{1,4})\." + _EXT + "$")
_LIVE = re.compile(r"^live-(?P<part>[^/\\\x00]{1,80})-(?P<slot>\d{1,4})\." + _EXT + "$")
_MERGED = "merged-"
_RESERVED = {"con", "prn", "aux", "nul"} | {f"com{i}" for i in range(1, 10)} | {f"lpt{i}" for i in range(1, 10)}
_EXTENSIONS = {"png": "png", "jpeg": "jpg", "bmp": "bmp", "tiff": "tif"}
_NETPBM = {b"P1": "pbm", b"P4": "pbm", b"P2": "pgm", b"P5": "pgm", b"P3": "ppm", b"P6": "ppm"}


class PhotoLibraryError(ValueError):
    """Raised when a picture cannot be kept, listed or exported."""


# ---------------------------------------------------------------- names
def _part_name(part) -> str:
    if not isinstance(part, str):
        raise PhotoLibraryError("a picture's part must be text.")
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", part.strip()).strip("_")[:MAX_PART_LENGTH].strip("_")
    if not cleaned:
        raise PhotoLibraryError(f"{part!r} has no letters or digits to name a part with.")
    return cleaned


def parse_name(attachment_name: str):
    """What an attachment name stands for, or None when it is not a picture of this library.

    ``{"part", "group", "key", "ext", "taken"}``: group is 0 for a picture the
    camera kept before 1.55.0 and 1 for one kept since; key sorts pictures of
    a part into the order taken; taken is ``"YYYY-MM-DD HH:MM:SS UTC"`` for
    the newer pictures and "" for the older.
    """
    if not isinstance(attachment_name, str):
        return None
    name = attachment_name
    while name.startswith(_MERGED):
        name = name[len(_MERGED):]
    found = _PIC.match(name)
    if found:
        day, clock = found.group("day"), found.group("time")
        taken = f"{day[:4]}-{day[4:6]}-{day[6:]} {clock[:2]}:{clock[2:4]}:{clock[4:]} UTC"
        return {"part": found.group("part"), "group": _NEW_PICTURE,
                "key": (day, clock, int(found.group("k"))), "ext": found.group("ext"), "taken": taken}
    found = _LIVE.match(name)
    if found:
        return {"part": found.group("part"), "group": _CAMERA_PICTURE,
                "key": (int(found.group("slot")),), "ext": found.group("ext"), "taken": ""}
    return None


def _entries(record: dict) -> list:
    """Every picture of the library as (part, sort key, stored name, info, attachment entry)."""
    found = []
    for name, entry in (record.get("attachments") or {}).items():
        info = parse_name(name)
        if info is not None and isinstance(entry, dict):
            found.append((info["part"], (info["group"], info["key"]), name, info, entry))
    found.sort(key=lambda row: (row[0], row[1], row[2]))
    return found


def list_parts(record: dict) -> list:
    """The library: parts in name order, each with its pictures in the order taken."""
    parts = {}
    for part, _key, name, info, entry in _entries(record):
        pictures = parts.setdefault(part, [])
        number = len(pictures) + 1
        size = entry.get("original_size_bytes")
        pictures.append({"number": number, "label": f"{part}-{number}.{info['ext']}", "name": name,
                         "size": size if isinstance(size, int) and not isinstance(size, bool) else 0,
                         "taken": info["taken"]})
    return [{"part": part, "count": len(pictures), "pictures": pictures}
            for part, pictures in sorted(parts.items())]


def count_pictures(record: dict) -> int:
    return len(_entries(record))


def library_bytes(record: dict) -> int:
    total = 0
    for _part, _key, _name, _info, entry in _entries(record):
        size = entry.get("original_size_bytes")
        total += size if isinstance(size, int) and not isinstance(size, bool) else 0
    return total


def find_picture(record: dict, part: str, number: int) -> str:
    """The stored name of picture ``number`` (from 1) of ``part``."""
    for group in list_parts(record):
        if group["part"] == part:
            if isinstance(number, int) and not isinstance(number, bool) and 1 <= number <= group["count"]:
                return group["pictures"][number - 1]["name"]
            raise PhotoLibraryError(f"{part} has {group['count']} picture(s); there is no number {number!r}.")
    raise PhotoLibraryError(f"there are no pictures of {part!r}.")


# ---------------------------------------------------------------- keeping
def _extension(data: bytes) -> str:
    kind = image_loader.sniff(data)
    if kind == "netpbm":
        return _NETPBM[data[:2]]
    if kind in _EXTENSIONS:
        return _EXTENSIONS[kind]
    raise PhotoLibraryError("this is not a picture in a format this tool reads.")


def _new_name(record: dict, part: str, ext: str, clock) -> str:
    now = time.gmtime(clock())
    stamp = time.strftime("%Y%m%d-%H%M%S", now)
    taken = record.get("attachments") or {}
    for k in range(1, 10000):
        name = f"pic-{part}-{stamp}-{k}.{ext}"
        if name not in taken:
            return name
    raise PhotoLibraryError("too many pictures of this part were kept in one second.")


def keep_picture(record: dict, part: str, data, master_key: bytes, clock=time.time) -> tuple:
    """Seal one picture onto the profile. Returns (new record, kept); kept is
    False when the same picture is already kept for the part."""
    part = _part_name(part)
    if not isinstance(data, (bytes, bytearray)) or not data:
        raise PhotoLibraryError("a picture must be non-empty bytes.")
    data = bytes(data)
    if len(data) > MAX_PICTURE_BYTES:
        raise PhotoLibraryError(f"{len(data)} bytes is over the {MAX_PICTURE_BYTES}-byte limit for one picture.")
    ext = _extension(data)
    digest = hashlib.sha256(data).hexdigest()
    same_part = [row for row in _entries(record) if row[0] == part]
    if any(row[4].get("sha256") == digest for row in same_part):
        return record, False
    newer = [row for row in same_part if row[3]["group"] == _NEW_PICTURE]
    for row in newer[:max(0, len(newer) - (PHOTOS_PER_PART - 1))]:
        record = identity_record.remove_attachment(record, row[2])
    if library_bytes(record) + len(data) > MAX_LIBRARY_BYTES:
        raise PhotoLibraryError(f"this profile's pictures would pass the {MAX_LIBRARY_BYTES}-byte limit.")
    try:
        record = attachments.attach_bytes(record, _new_name(record, part, ext, clock), data, master_key)
    except attachments.AttachmentError as exc:
        raise PhotoLibraryError(str(exc)) from exc
    return record, True


def _as_list(paths) -> list:
    if isinstance(paths, (str, os.PathLike)):
        return [paths]
    return list(paths)


def keep_files(record: dict, modality: str, paths, master_key: bytes, clock=time.time) -> tuple:
    """Seal the pictures among ``paths`` onto the profile as the part named
    ``modality``. Returns (record, number kept, notes); notes say in words what
    was left out and why. Files that are not pictures are skipped silently."""
    kept, notes, files = 0, [], _as_list(paths)
    for index, path in enumerate(files):
        base = os.path.basename(str(path))
        if kept >= PHOTOS_PER_PART:
            notes.append(f"{len(files) - index} more {modality} file(s) not kept: {PHOTOS_PER_PART} pictures "
                         "are kept per part.")
            break
        try:
            with open(path, "rb") as handle:
                if not image_loader.sniff(handle.read(16)):
                    continue                          # a recording or a table: not expected to be a picture
            size = os.path.getsize(path)
            if size > MAX_PICTURE_BYTES:
                notes.append(f"{base}: picture not kept -- {size} bytes is over the {MAX_PICTURE_BYTES}-byte limit.")
                continue
            data = Path(path).read_bytes()
        except OSError as exc:
            notes.append(f"{base}: picture not kept -- {exc}")
            continue
        try:
            record, added = keep_picture(record, modality, data, master_key, clock)
        except PhotoLibraryError as exc:
            notes.append(f"{base}: picture not kept -- {exc}")
            continue
        kept += added
    return record, kept, notes


def keep_sources(record: dict, sources: dict, master_key: bytes, clock=time.time) -> tuple:
    """keep_files() for every modality of a {modality: path or paths} mapping."""
    total, notes = 0, []
    for modality, paths in sources.items():
        record, kept, more = keep_files(record, modality, paths, master_key, clock)
        total += kept
        notes += more
    return record, total, notes


# ---------------------------------------------------------------- opening
def open_picture(record: dict, name: str, master_key: bytes) -> bytes:
    """One stored picture, opened. Raises PhotoLibraryError if it will not open."""
    if parse_name(name) is None:
        raise PhotoLibraryError(f"{name!r} is not a picture of this library.")
    try:
        return attachments.extract_attachment_bytes(record, name, master_key)
    except attachments.AttachmentError as exc:
        raise PhotoLibraryError(str(exc)) from exc


def preview_pgm(data: bytes, max_side: int = 360) -> bytes:
    """A grey PGM of the picture, shrunk by whole steps to fit ``max_side``,
    for a window to show. Raises PhotoLibraryError if it cannot be decoded."""
    if isinstance(max_side, bool) or not isinstance(max_side, int) or max_side < 16:
        raise PhotoLibraryError("max_side must be a whole number of at least 16.")
    try:
        image = image_loader.decode_image(data)
    except ValueError as exc:
        raise PhotoLibraryError(f"this picture cannot be shown: {exc}") from exc
    width, height, pixels = image["width"], image["height"], image["pixels"]
    step = max(1, math.ceil(max(width, height) / max_side))
    if step > 1:
        small_w, small_h = width // step, height // step
        pixels = bytes(pixels[(y * step) * width + x * step] for y in range(small_h) for x in range(small_w))
        width, height = small_w, small_h
    try:
        return pgm.encode(width, height, pixels)
    except ValueError as exc:
        raise PhotoLibraryError(f"this picture cannot be shown: {exc}") from exc


# ---------------------------------------------------------------- exporting
def _folder_name(text: str, fallback: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", str(text)).strip(" .")[:MAX_FOLDER_LENGTH].strip(" .")
    if not cleaned:
        cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", str(fallback)).strip(" .")[:MAX_FOLDER_LENGTH] or "profile"
    if cleaned.lower().split(".")[0] in _RESERVED:
        cleaned += "_"
    return cleaned


def export(record: dict, master_key: bytes, out_dir, parts=None) -> list:
    """Write the profile's pictures, opened, to ``out_dir``/<profile name>/<part>/<part>-<n>.<ext>.

    ``parts`` limits it to some parts. Returns the paths written. The files
    are unencrypted and owner-only where the platform supports it; nothing
    else is written.
    """
    library = list_parts(record)
    if parts is not None:
        wanted = [parts] if isinstance(parts, str) else list(parts)
        missing = [p for p in wanted if p not in {g["part"] for g in library}]
        if missing:
            raise PhotoLibraryError(f"there are no pictures of {', '.join(repr(p) for p in missing)}.")
        library = [g for g in library if g["part"] in wanted]
    if not library:
        raise PhotoLibraryError("this profile has no pictures to export.")
    root = Path(out_dir).resolve()
    person = root / _folder_name(record.get("label", ""), record.get("identity_id", "profile"))
    if person.exists() and (not person.is_dir() or any(person.iterdir())):
        raise PhotoLibraryError(f"{str(person)!r} already exists and is not empty; choose another folder.")
    written = []
    for group in library:
        for picture in group["pictures"]:
            target = (person / group["part"] / picture["label"]).resolve()
            if root not in target.parents:
                raise PhotoLibraryError(f"{picture['label']!r} would be written outside the chosen folder.")
            atomic_write_bytes(target, open_picture(record, picture["name"], master_key),
                               file_mode=SENSITIVE_FILE_MODE)
            written.append(target)
    return written


def _size_text(size: int) -> str:
    return f"{size} B" if size < 1024 else f"{size / 1024:.1f} KB" if size < 1024 * 1024 else f"{size / 1048576:.1f} MB"


def tree_rows(record: dict) -> list:
    """The library as rows for a tree a window shows: a row per part, then a row per
    picture under it -- ``{"iid", "parent", "text", "values": (taken, size)}`` --
    parents before their children. Read an iid back with parse_row_id()."""
    rows = []
    for group in list_parts(record):
        parent = f"part:{group['part']}"
        rows.append({"iid": parent, "parent": "", "text": f"{group['part']}  ({group['count']})", "values": ("", "")})
        for picture in group["pictures"]:
            rows.append({"iid": f"pic:{picture['name']}", "parent": parent, "text": picture["label"],
                         "values": (picture["taken"] or "before 1.55.0", _size_text(picture["size"]))})
    return rows


def parse_row_id(iid: str) -> tuple:
    """("part", part name), ("picture", stored name) or (None, None) for a tree_rows() iid."""
    if isinstance(iid, str):
        if iid.startswith("part:") and len(iid) > 5:
            return "part", iid[5:]
        if iid.startswith("pic:") and parse_name(iid[4:]) is not None:
            return "picture", iid[4:]
    return None, None


def part_of(record: dict, iid: str):
    """The part a tree_rows() iid belongs to (a part row, or a picture row), or None."""
    kind, value = parse_row_id(iid)
    if kind == "part":
        return value if any(g["part"] == value for g in list_parts(record)) else None
    if kind == "picture":
        info = parse_name(value)
        return info["part"] if info is not None and value in (record.get("attachments") or {}) else None
    return None


def export_notice(written: list) -> str:
    """What to tell the user after an export: how many, where, and that the files are not encrypted."""
    folder = written[0].parents[1] if written else ""
    return (f"Wrote {len(written)} picture(s) to {folder}\n"
            "These files are NOT encrypted: keep them somewhere you trust, or delete them when done.")


def summary_lines(record: dict) -> list:
    """The library as printable lines: the profile, each part, each picture."""
    library = list_parts(record)
    who = record.get("label") or record.get("identity_id", "")
    total = sum(group["count"] for group in library)
    lines = [f"{who} (id {record.get('identity_id', '')}): {total} picture(s) in {len(library)} part(s)"]
    for group in library:
        lines.append(f"  {group['part']}: {group['count']}")
        for picture in group["pictures"]:
            when = picture["taken"] or "taken before 1.55.0"
            lines.append(f"    {picture['label']}  {when}  {_size_text(picture['size'])}")
    return lines
