"""
File: project/cache.py

Purpose
-------
Remember what ReadmeBuilder learned from each Python file, so a file that has not changed since
  the last scan is not read and parsed again. A repeat scan of a large monorepo, a Write after a
  Preview, and a --check after a build then only parse the files that changed.

Communication / relationships
-----------------------------
Imports version.py (APP_VERSION, part of every key) and project/python_code.py (ModuleInfo,
  Option, Symbol, which it turns into JSON and back). Imported by project/scan.py: scan_project
  asks for_root(root) and hands the cache to project/python_code.py analyze_python, which knows
  only its get, put, and save methods. cli.py (--no-cache, set_enabled) and gui/window.py (Remember
  scans between runs, Clear Remembered Scans: set_enabled and clear) switch it, and tests/support.py
  points it at a temporary folder so tests never touch a real cache.

Settings / parameters
---------------------
An entry is reused only when the file's relative path, size, and modification time (st_mtime_ns)
  all match what was stored, and the cache was written by this ReadmeBuilder version
  (APP_VERSION) in this format (FORMAT). Entries live in memory for the whole process, so the
  window reuses them between Preview and Write without touching the disk, and on disk in one JSON
  file per project folder, named from a SHA-256 of the folder's full path, under folder():
  %LOCALAPPDATA%\\ReadmeBuilder\\scans on Windows, else $XDG_CACHE_HOME/readmebuilder/scans, else
  ~/.cache/readmebuilder/scans. save(current) rewrites a project's file only when something
  changed, keeps only the files still in the project, and writes through a temporary file and
  os.replace, so a crash leaves the old file or the new one, never half of one.
  set_enabled(False) turns both layers off for the rest of the process; clear() forgets everything
  in memory and deletes the files on disk. ScanCache.hits and misses count what one scan reused.

Edge cases
----------
A cache file that is missing, unreadable, not JSON, from another version, or that does not
  describe a ModuleInfo is ignored and rebuilt; a single bad entry is treated as a miss. A
  folder that cannot be created or written leaves the memory layer working and the disk layer
  silent. Modules that could not be read or parsed are never stored, so a file locked by another
  program is read again next time. A file modified less than SETTLE_NS (2 seconds) before it was
  read is not stored either: on file systems whose clock ticks every few milliseconds, a second
  edit of the same size in the same tick would otherwise go unnoticed (Git guards its index the
  same way).

Known limitations
-----------------
A file changed without its size or modification time changing (possible when a tool restores
  timestamps) is not noticed until one of them changes; clear() or --no-cache forces a full
  read. The cache stores summaries and names taken from docstrings in the user's own profile
  folder; it holds no file contents beyond those.

Examples
--------
From the folder containing run.py:
    from pathlib import Path
    from project.cache import for_root
    cache = for_root(Path("/path/to/project").resolve())
    print(cache.hits, cache.misses)
"""

from __future__ import annotations

from dataclasses import fields
from pathlib import Path
import hashlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time

from project.python_code import ModuleInfo, Option, Symbol
from version import APP_VERSION

FORMAT = 1
SETTLE_NS = 2_000_000_000     # files modified less than this long ago are read every time
_FROZEN = {"imports", "imported_modules", "env_vars"}
_PAIRS = {"settings_files", "imported_names"}
_TEXTS = {"classes", "functions"}

_lock = threading.Lock()
_memory: dict[tuple[str, str], tuple[int, int, ModuleInfo]] = {}
_loaded: set[str] = set()
_state = {"enabled": True}


def set_enabled(enabled: bool) -> None:
    _state["enabled"] = bool(enabled)


def enabled() -> bool:
    return _state["enabled"]


def folder() -> Path:
    """Where the scan files are kept on this computer."""
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "ReadmeBuilder" / "scans"
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "readmebuilder" / "scans"


def _file_for(root: str) -> Path:
    return folder() / (hashlib.sha256(root.encode("utf-8")).hexdigest()[:24] + ".json")


def encode(module: ModuleInfo) -> dict:
    out = {}
    for item in fields(ModuleInfo):
        value = getattr(module, item.name)
        if item.name in _FROZEN:
            value = sorted(value)
        elif item.name == "options":
            value = [[list(option.flags), option.help, option.help_dynamic, option.action] for option in value]
        elif item.name == "symbols":
            value = [[symbol.kind, symbol.name, symbol.line, symbol.signature, symbol.doc] for symbol in value]
        elif isinstance(value, tuple):
            value = [list(part) if isinstance(part, tuple) else part for part in value]
        out[item.name] = value
    return out


def decode(data: dict) -> ModuleInfo:
    """A ModuleInfo from encode's form; raises (KeyError, TypeError, ValueError) when data is not one."""
    values = {}
    for item in fields(ModuleInfo):
        value = data[item.name]
        if item.name in _FROZEN:
            value = frozenset(str(part) for part in value)
        elif item.name == "options":
            value = tuple(Option(tuple(flags), str(help_text), bool(dynamic), str(action))
                          for flags, help_text, dynamic, action in value)
        elif item.name == "symbols":
            value = tuple(Symbol(str(kind), str(name), int(line), str(signature), str(doc))
                          for kind, name, line, signature, doc in value)
        elif item.name in _PAIRS:
            value = tuple(tuple(str(part) for part in pair) for pair in value)
        elif item.name in _TEXTS:
            value = tuple(str(part) for part in value)
        elif item.name == "python_requires":
            value = tuple(int(part) for part in value)
        elif item.name in ("sections", "identity", "constants"):
            if not isinstance(value, dict):
                raise TypeError(item.name)
            value = {str(key): str(text) for key, text in value.items()}
        elif item.name == "test_count":
            value = int(value)
        elif item.name in ("path", "summary", "purpose", "error"):
            value = str(value)
        else:
            value = bool(value)
        values[item.name] = value
    return ModuleInfo(**values)


class ScanCache:
    """The remembered modules of one project folder, for one scan."""

    def __init__(self, root: str):
        self.root = root
        self.hits = 0
        self.misses = 0
        self.changed = False

    def get(self, relative: str, size: int, mtime_ns: int) -> ModuleInfo | None:
        with _lock:
            entry = _memory.get((self.root, relative))
            found = entry is not None and entry[0] == size and entry[1] == mtime_ns
            if "\0" not in relative:     # a second reading with imported texts is not another file
                if found:
                    self.hits += 1
                else:
                    self.misses += 1
        return entry[2] if found else None

    def put(self, relative: str, size: int, mtime_ns: int, module: ModuleInfo) -> None:
        if module.error or time.time_ns() - mtime_ns < SETTLE_NS:
            return      # a file changed moments ago could change again within the same clock tick
        with _lock:
            _memory[(self.root, relative)] = (size, mtime_ns, module)
            self.changed = True

    def save(self, current) -> None:
        """Keep only the files in current (relative paths) and write the project's cache file if anything changed."""
        current = set(current)
        with _lock:
            stale = [key for key in _memory if key[0] == self.root and key[1].split("\0", 1)[0] not in current]
            for key in stale:
                del _memory[key]
            if not (self.changed or stale):
                return
            entries = {relative: [size, mtime_ns, encode(module)] for (root, relative), (size, mtime_ns, module)
                       in _memory.items() if root == self.root}
        data = {"format": FORMAT, "version": APP_VERSION, "root": self.root, "files": entries}
        try:
            target = _file_for(self.root)
            target.parent.mkdir(parents=True, exist_ok=True)
            handle, temporary = tempfile.mkstemp(prefix=".tmp-", suffix=".json", dir=target.parent)
            try:
                with os.fdopen(handle, "w", encoding="utf-8") as stream:
                    json.dump(data, stream, ensure_ascii=False, separators=(",", ":"))
                os.replace(temporary, target)
            except BaseException:
                try:
                    os.remove(temporary)
                except OSError:
                    pass
                raise
        except OSError:
            pass        # the memory layer still works; the next run reads the files again


class _Off(ScanCache):
    def get(self, relative, size, mtime_ns):
        self.misses += 1
        return None

    def put(self, relative, size, mtime_ns, module):
        pass

    def save(self, current):
        pass


def _load(root: str) -> None:
    """Read root's cache file into memory once per process; anything that is not a valid file is ignored."""
    with _lock:
        if root in _loaded:
            return
        _loaded.add(root)
    try:
        data = json.loads(_file_for(root).read_text(encoding="utf-8"))
        if data.get("format") != FORMAT or data.get("version") != APP_VERSION or data.get("root") != root:
            return
        files = data["files"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return
    loaded = {}
    for relative, entry in files.items() if isinstance(files, dict) else ():
        try:
            size, mtime_ns, module = entry
            loaded[(root, str(relative))] = (int(size), int(mtime_ns), decode(module))
        except (KeyError, TypeError, ValueError):
            continue
    with _lock:
        for key, value in loaded.items():
            _memory.setdefault(key, value)


def for_root(root: Path) -> ScanCache:
    """The cache for one project folder (an absolute, resolved path), loaded from disk the first time."""
    key = str(Path(root).resolve())
    if not _state["enabled"]:
        return _Off(key)
    _load(key)
    return ScanCache(key)


def clear() -> None:
    """Forget every remembered scan, in memory and on disk."""
    with _lock:
        _memory.clear()
        _loaded.clear()
    shutil.rmtree(folder(), ignore_errors=True)
