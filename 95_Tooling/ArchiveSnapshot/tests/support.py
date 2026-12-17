"""
File: tests/support.py

Purpose
-------
Shared setup for the ArchiveSnapshot tests: put the application folder on sys.path, build small
  project folders, run run.py as a real process, and detect whether this machine lets a test create
  symbolic links.

Communication / relationships
-----------------------------
Imported by every test file. It imports engine/ only through the tests that need it. Nothing in the
  application imports this file.

Settings / parameters
---------------------
APP_ROOT is the folder holding run.py. run_cli(*args) starts `python run.py <args>` with
  ARCHIVE_SNAPSHOT_STATE_DIR pointing at a temporary folder so no test reads or writes the real
  per-user settings.

Edge cases
----------
symlink_skip(testcase) skips a test, instead of failing it, when the operating system refuses to create a
  link (Windows without Developer Mode, some containers). Tests that need a particular time stamp
  patch engine.snapshot_builder.time_slug_now and date_key_now themselves.

Known limitations
-----------------
Tests that start run.py take a fraction of a second each because they start a new Python.

Examples
--------
    from support import TempDirTestCase, make_project, run_cli
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))


class TempDirTestCase(unittest.TestCase):
    """A test case with a fresh temporary folder in self.base."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()


def make_project(base: Path, name: str = "proj", files: dict[str, str] | None = None) -> Path:
    """Create base/name holding the given {relative path: text} files and return its path."""
    project = base / name
    project.mkdir(parents=True, exist_ok=True)
    for relative, text in (files or {"a.txt": "hello", "docs/b.txt": "world"}).items():
        target = project / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return project


def run_cli(*args: str, cwd: Path | None = None, state_dir: Path | None = None) -> subprocess.CompletedProcess:
    """Run python run.py with the arguments and return the finished process (text output)."""
    env = dict(os.environ)
    env["ARCHIVE_SNAPSHOT_STATE_DIR"] = str(state_dir or Path(tempfile.gettempdir()) / "as-test-state")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, str(APP_ROOT / "run.py"), *args],
        cwd=str(cwd or APP_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


def symlink_skip(testcase: unittest.TestCase, base: Path) -> None:
    """Skip the running test unless symbolic links can be created under base."""
    target = base / "_link_target"
    target.write_text("x")
    link = base / "_link_probe"
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError):
        testcase.skipTest("this system does not allow creating symbolic links")
    finally:
        for path in (link, target):
            try:
                path.unlink()
            except OSError:
                pass
