"""
File: documents/build.py

Purpose
-------
Produce a run's files in one call, the way both the command line and the window do: check the
  folders, scan the project once, check its existing READMEs, build README_DRAFT.md,
  README_ANALYSIS.md, README_BUILDER_MANIFEST.json, and (when asked) one README_DRAFT.md per
  folder, and write each file atomically.

Communication / relationships
-----------------------------
Imports version.py (output names), project/files.py (TEMPORARY_PREFIX), project/scan.py
  (validate_root, scan_project), and documents/readme.py, documents/folders.py,
  documents/check.py, documents/analysis.py, and documents/manifest.py. Imported by cli.py and
  gui/window.py (create_readme_draft), and by tests/test_documents.py.

Settings / parameters
---------------------
create_readme_draft(root, output_dir=None, folders=False) writes into output_dir, or into the
  project folder when it is None, and returns every path written: README_DRAFT.md,
  README_ANALYSIS.md, and README_BUILDER_MANIFEST.json first, then the folder drafts in folder
  order. With folders=True each folder's draft is README_DRAFT.md inside that folder; with an
  output folder as well, the project's folder layout is recreated under it, so the project itself
  is not touched. atomic_write(path, text) writes one file: UTF-8 with \\n line endings, first to
  a hidden .readmebuilder-*.tmp file in the same folder, then moved into place with os.replace, so
  a reader never sees half a file; a failed write removes its temporary file and re-raises.

Edge cases
----------
A missing project folder raises FileNotFoundError, a file given as the folder NotADirectoryError,
  and an output path that is not an existing folder FileNotFoundError, all before anything is
  scanned or written. Everything is built before the first file is written, so a scan that fails
  writes nothing. A project's own README.md files are never touched. README_DRAFT.md and the other
  outputs are excluded from scans at every depth (project/files.py), so running twice describes
  the same files.

Known limitations
-----------------
The files are replaced one after another, not together: if a later write fails, the earlier ones
  are already the new version.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.build import create_readme_draft
    for path in create_readme_draft(Path("/path/to/project"), folders=True):
        print(path)
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath
import json
import os
import tempfile

from documents.analysis import build_analysis
from documents.check import check_readmes
from documents.folders import folder_readmes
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


def create_readme_draft(root: Path, output_dir: Path | None = None, folders: bool = False) -> tuple[Path, ...]:
    root = validate_root(root)
    target = Path(output_dir).expanduser() if output_dir is not None else root
    if not target.is_dir():
        raise FileNotFoundError(f"Output folder does not exist: {target}")
    scan = scan_project(root)
    checks = check_readmes(scan)
    draft = build_readme(scan)
    folder_texts = folder_readmes(scan) if folders else {}
    folder_paths = tuple(f"{folder}/{README_FILENAME}" for folder in folder_texts)
    documents = [
        (target / README_FILENAME, draft.text),
        (target / ANALYSIS_FILENAME, build_analysis(scan, draft, checks, folder_paths)),
        (target / MANIFEST_FILENAME,
         json.dumps(build_manifest(scan, draft, checks, folder_paths), indent=2, ensure_ascii=False) + "\n"),
    ]
    documents += [(target.joinpath(*PurePosixPath(folder).parts, README_FILENAME), text) for folder, text in folder_texts.items()]
    for path, text in documents:
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(path, text)
    return tuple(path for path, _text in documents)
