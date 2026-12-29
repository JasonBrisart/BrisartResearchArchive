"""
File: hardware/cameras/folder_watch.py

Purpose
-------
Captures from any device whose own software saves images into a folder:
fingerprint, palm-vein and iris scanner SDK demo tools, document and flatbed
scanners, tethered DSLRs, thermal cameras, and phones syncing photos through
OneDrive or a shared folder. Identity Tools waits for the next new image to
appear there, waits until the device has finished writing it, checks it
decodes, and hands back its path.

Public interface:
- class FolderWatchError(HardwareError) -- Timeout, missing folder, or a
  new file that never became a readable image.
- snapshot(folder) -- ``{name: (size, mtime_ns)}`` of the image files now there.
- wait_for_new_image(folder, timeout=120, settle=1.0, poll=0.25, before=None)
  -- Path of the first image that is new or rewritten since ``before``.

Communication / relationships
-----------------------------
Depends on: biometrics.codecs.image_loader (READ_SUFFIXES, load_image),
hardware.exceptions. Standard library: time, pathlib.
Imported by: biometrics/app.py (capture --from-folder).
Covered by tests: hardware/tests/test_cameras.py.

Settings / parameters
---------------------
- timeout -- Seconds to wait for a new file (1 to 3600).
- settle -- Seconds a file's size and time must stay unchanged before it is
  treated as finished.
- poll -- Seconds between folder checks.

Edge cases
----------
- Files already present when waiting starts are ignored unless rewritten.
- Hidden and temporary names (leading ``.`` or ``~``) are ignored.
- A new file that is still not a readable image after settling is reported
  by name rather than skipped, so a wrong device setting is visible.

Known limitations
-----------------
- Polls rather than using operating-system change notifications, so a file
  is noticed up to ``poll`` seconds late.
- Only formats image_loader reads are picked up; set the device software to
  save JPEG (baseline), PNG, BMP or PGM.

Examples
--------
::

    from hardware.cameras import folder_watch
    path = folder_watch.wait_for_new_image(r"C:\\ScannerOutput", timeout=60)
"""

import time
from pathlib import Path

from biometrics.codecs import image_loader
from hardware.exceptions import HardwareError


class FolderWatchError(HardwareError):
    """Raised when no usable new image appears in the watched folder."""


def _images(folder: Path):
    for entry in folder.iterdir():
        if (entry.is_file() and entry.suffix.lower() in image_loader.READ_SUFFIXES
                and not entry.name.startswith((".", "~"))):
            yield entry


def snapshot(folder) -> dict:
    """Current image files in ``folder`` with their size and modification time."""
    folder = Path(folder)
    if not folder.is_dir():
        raise FolderWatchError(f"{folder} is not a folder.")
    result = {}
    for entry in _images(folder):
        try:
            stat = entry.stat()
        except OSError:
            continue
        result[entry.name] = (stat.st_size, stat.st_mtime_ns)
    return result


def wait_for_new_image(folder, timeout: float = 120, settle: float = 1.0, poll: float = 0.25,
                       before: dict = None, clock=time.monotonic, sleep=time.sleep) -> Path:
    """Wait for an image that is new (or rewritten) since ``before`` and finished writing."""
    if not 1 <= timeout <= 3600:
        raise FolderWatchError("timeout must be from 1 to 3600 seconds.")
    folder = Path(folder)
    known = snapshot(folder) if before is None else dict(before)
    deadline = clock() + timeout
    candidates = {}
    while clock() < deadline:
        now = snapshot(folder)
        for name, state in now.items():
            if known.get(name) == state:
                continue
            seen = candidates.get(name)
            if seen is None or seen[0] != state:
                candidates[name] = (state, clock())
            elif clock() - seen[1] >= settle and state[0] > 0:
                path = folder / name
                try:
                    image_loader.load_image(path, max_pixels=64)
                except (OSError, ValueError) as exc:
                    raise FolderWatchError(f"{name} appeared but is not a readable image: {exc}") from exc
                return path
        sleep(poll)
    raise FolderWatchError(f"no new image appeared in {folder} within {timeout:g} s.")
