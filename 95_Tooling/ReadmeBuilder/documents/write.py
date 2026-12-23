"""
File: documents/write.py

Purpose
-------
Put a planned set of files on disk so that a run either changes every file it planned or none of
  them, even when a write fails part way or the program is stopped in the middle. Every file is
  written to a hidden temporary file first; only when all of them exist are they moved into place,
  with a copy of each file they replace kept until the end. A journal beside the files records the
  run, so an interrupted run is finished or undone the next time ReadmeBuilder writes there.

Communication / relationships
-----------------------------
Imports project/files.py (TEMPORARY_PREFIX, so every temporary, backup, and journal file is left
  out of scans). Imported by documents/build.py (commit, atomic_write, preflight, recover), which
  decides what to write and whether an existing README.md may be replaced; tests/test_write.py
  exercises it directly.

Settings / parameters
---------------------
commit(plan) writes [(path, text), ...] and returns the paths written. Steps:
  1. preflight(plan): refuses an empty plan, two entries for one path, text that is not a string,
     a symbolic link, a target that is a folder, and a parent path that is a file, before anything
     is written.
  2. recover(root) for the plan's root (the folder every target shares): an earlier run's journal is
     finished or undone first.
  3. Stage: each text goes to a hidden temporary file (TEMPORARY_PREFIX ... .tmp) beside its target,
     flushed and synced to disk; each existing target is copied to a backup (... .bak).
  4. The journal JOURNAL_NAME is written in the root with phase "staged" and every entry's target,
     temporary file, and backup.
  5. Each temporary file is moved over its target with os.replace, one by one.
  6. The journal's phase becomes "committed"; backups and then the journal are removed.
  Any error or interruption during steps 3-5 (including Ctrl+C) restores every target already
  replaced from its backup, removes targets that did not exist before, deletes every temporary
  file and backup, removes the journal, and re-raises.
recover(root) returns what it did: "" when there is no journal; "finished" when the journal says
  "committed" (only backups and the journal are left, so they are removed); "undone" when the
  journal says "staged" (the same restore as above). A journal that cannot be read is renamed to
  JOURNAL_NAME + ".unreadable" and left for a person to inspect; recover then returns "unreadable".
atomic_write(path, text) writes one file the same way as one entry of a commit, without a journal.

Edge cases
----------
A target replaced by a person between staging and moving is still replaced; the backup holds the
  version that existed at staging. Backups are copies, so the target never disappears even for a
  moment. Missing parent folders are created during staging and left in place if the run is
  undone; they are empty unless something else was put in them.

Known limitations
-----------------
os.replace is atomic for one file; a set of files is made all-or-nothing by the journal and the
  backups, which recovery uses on the next write into the same root, not immediately after a
  power cut. A crash while the journal itself is being written leaves temporary files that scans
  ignore and the next commit into that root does not know about; they are harmless and can be
  deleted. Files on different drives than the root are journaled with their full path.

Examples
--------
From the folder containing run.py:
    from pathlib import Path
    from documents.write import commit
    commit([(Path("/path/to/project/README.md"), "# Project\\n")])
"""

from __future__ import annotations

from pathlib import Path
import json
import os
import shutil
import tempfile

from project.files import TEMPORARY_PREFIX

JOURNAL_NAME = TEMPORARY_PREFIX + "journal.json"


def _sync_write(handle: int, text: str) -> None:
    with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())


def _unlink(path: str | Path | None) -> None:
    if path:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass


def atomic_write(path: Path, text: str) -> None:
    handle, temporary = tempfile.mkstemp(prefix=TEMPORARY_PREFIX, suffix=".tmp", dir=path.parent)
    try:
        _sync_write(handle, text)
        os.replace(temporary, path)
    except BaseException:
        _unlink(temporary)
        raise


def preflight(plan) -> None:
    """Refuse a plan that cannot be written as a whole, before anything is written."""
    if not plan:
        raise ValueError("Nothing to write.")
    seen = set()
    for path, text in plan:
        path = Path(path)
        key = os.path.normcase(os.path.abspath(path))
        if key in seen:
            raise ValueError(f"Two outputs target the same file: {path}")
        seen.add(key)
        if not isinstance(text, str):
            raise TypeError(f"Output is not text: {path}")
        if path.is_symlink():
            raise ValueError(f"Refusing to replace a symbolic link: {path}")
        if path.exists() and not path.is_file():
            raise IsADirectoryError(f"Output path is not a file: {path}")
        ancestor = path.parent
        while not ancestor.exists() and ancestor != ancestor.parent:
            ancestor = ancestor.parent
        if not ancestor.is_dir():
            raise NotADirectoryError(f"Output parent is not a folder: {ancestor}")


def _root(plan) -> Path:
    parents = [str(Path(path).parent.absolute()) for path, _text in plan]
    try:
        root = Path(os.path.commonpath(parents))
    except ValueError:      # different drives: keep the journal beside the first file
        root = Path(parents[0])
    while not root.exists() and root != root.parent:
        root = root.parent
    return root


def _write_journal(root: Path, phase: str, entries: list[dict]) -> None:
    atomic_write(root / JOURNAL_NAME, json.dumps({"phase": phase, "entries": entries}, indent=2) + "\n")


def _undo(entries: list[dict]) -> None:
    for entry in entries:
        temporary, backup, target = entry.get("temporary"), entry.get("backup"), entry["target"]
        if temporary and os.path.exists(temporary):
            _unlink(temporary)          # never moved into place: the target is as it was
            _unlink(backup)
        elif backup and os.path.exists(backup):
            os.replace(backup, target)  # moved into place over an older file: put the older file back
        elif not entry.get("existed") and entry.get("moved"):
            _unlink(target)             # moved into place where nothing was: remove it


def _finish(entries: list[dict]) -> None:
    for entry in entries:
        _unlink(entry.get("temporary"))
        _unlink(entry.get("backup"))


def recover(root: Path) -> str:
    journal = Path(root) / JOURNAL_NAME
    if not journal.exists():
        return ""
    try:
        data = json.loads(journal.read_text(encoding="utf-8"))
        entries, phase = data["entries"], data["phase"]
    except (OSError, ValueError, KeyError, TypeError):
        os.replace(journal, journal.with_name(JOURNAL_NAME + ".unreadable"))
        return "unreadable"
    for entry in entries:     # a journal only says "staged"; whether each file was moved is on disk
        entry["moved"] = not (entry.get("temporary") and os.path.exists(entry["temporary"]))
    if phase == "committed":
        _finish(entries)
        result = "finished"
    else:
        _undo(entries)
        result = "undone"
    _unlink(journal)
    return result


def commit(plan) -> tuple[Path, ...]:
    preflight(plan)
    root = _root(plan)
    recover(root)
    entries: list[dict] = []
    journaled = False
    try:
        for path, text in plan:
            path = Path(path).absolute()
            path.parent.mkdir(parents=True, exist_ok=True)
            entry = {"target": str(path), "temporary": None, "backup": None, "existed": path.exists(), "moved": False}
            entries.append(entry)
            handle, temporary = tempfile.mkstemp(prefix=TEMPORARY_PREFIX, suffix=".tmp", dir=path.parent)
            entry["temporary"] = temporary
            _sync_write(handle, text)
            if entry["existed"]:
                handle, backup = tempfile.mkstemp(prefix=TEMPORARY_PREFIX, suffix=".bak", dir=path.parent)
                os.close(handle)
                entry["backup"] = backup
                shutil.copy2(path, backup)
        _write_journal(root, "staged", entries)
        journaled = True
        for entry in entries:
            os.replace(entry["temporary"], entry["target"])
            entry["moved"] = True
        _write_journal(root, "committed", entries)
    except BaseException:
        try:
            _undo(entries)
        finally:
            if journaled:
                _unlink(root / JOURNAL_NAME)
        raise
    _finish(entries)
    _unlink(root / JOURNAL_NAME)
    return tuple(Path(path) for path, _text in plan)
