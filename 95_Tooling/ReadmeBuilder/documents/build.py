"""
File: documents/build.py

Purpose
-------
Create the three files in one call, the way both the command line and the window do: check the
  project folder, scan it once, build README_DRAFT.md, README_ANALYSIS.md, and
  README_BUILDER_MANIFEST.json from that scan, and write each one atomically.

Communication / relationships
-----------------------------
Imports version.py (output names), project/files.py (TEMPORARY_PREFIX), project/scan.py
  (validate_root, scan_project), and
  documents/readme.py, documents/analysis.py, and documents/manifest.py (the three builders).
  Imported by cli.py and gui/window.py (create_readme_draft).

Settings / parameters
---------------------
create_readme_draft(root, output_dir=None) writes into output_dir, or into the project folder when
  it is None, and returns the three paths. Files are UTF-8 with \\n line endings. Each is written
  to a hidden .readmebuilder-*.tmp file in the same folder and moved into place with os.replace,
  so a reader never sees half a file; a failed write removes its temporary file.

Edge cases
----------
A missing project folder raises FileNotFoundError, a file given as the folder NotADirectoryError,
  and an output folder that does not exist FileNotFoundError, all before anything is scanned or
  written. Everything is built before the first file is written, so a scan that fails writes
  nothing. A project's own README.md is never touched. The outputs are excluded from scans
  (project/files.py), so running twice describes the same files.

Known limitations
-----------------
The three files are replaced one after another, not together: if the second write fails, the
  first is already the new version.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.build import create_readme_draft

    for path in create_readme_draft(Path("/path/to/project")):
        print(path)
"""

from __future__ import annotations

from pathlib import Path
import json
import os
import tempfile

from documents.analysis import build_analysis
from documents.manifest import build_manifest
from documents.readme import build_readme
from project.files import TEMPORARY_PREFIX
from project.scan import scan_project, validate_root
from version import ANALYSIS_FILENAME, MANIFEST_FILENAME, README_FILENAME


def atomic_write(path: Path, text: str) -> None:
    handle, temporary = tempfile.mkstemp(prefix=TEMPORARY_PREFIX, suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def create_readme_draft(root: Path, output_dir: Path | None = None) -> tuple[Path, Path, Path]:
    root = validate_root(root)
    target = Path(output_dir).expanduser() if output_dir is not None else root
    if not target.is_dir():
        raise FileNotFoundError(f"Output folder does not exist: {target}")
    scan = scan_project(root)
    documents = (
        (target / README_FILENAME, build_readme(scan)),
        (target / ANALYSIS_FILENAME, build_analysis(scan)),
        (target / MANIFEST_FILENAME, json.dumps(build_manifest(scan), indent=2, ensure_ascii=False) + "\n"),
    )
    for path, text in documents:
        atomic_write(path, text)
    return tuple(path for path, _text in documents)
