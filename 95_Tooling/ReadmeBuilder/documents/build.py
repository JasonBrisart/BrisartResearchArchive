"""
File: documents/build.py

Purpose
-------
Produce a run's files in one call, the way both the command line and the window do: check the
  folders, scan each project once, check its existing READMEs, build README_DRAFT.md,
  README_ANALYSIS.md, README_BUILDER_MANIFEST.json, and (when asked) one README_DRAFT.md per
  folder, and write each file atomically. One folder gives one project's files; several folders
  give one collection describing them all.

Communication / relationships
-----------------------------
Imports version.py (output names), project/files.py (TEMPORARY_PREFIX), project/scan.py
  (validate_root, scan_project), and documents/readme.py, documents/folders.py,
  documents/check.py, documents/analysis.py, documents/manifest.py, and documents/collection.py.
  Imported by cli.py and gui/window.py (create_drafts), and by tests/test_documents.py.

Settings / parameters
---------------------
create_drafts(roots, output_dir=None, folders=False, title=None) is the one entry point: with one
  folder it calls create_readme_draft, with several create_collection_draft. Folders given twice
  count once.
create_readme_draft(root, output_dir=None, folders=False) writes into output_dir, or into the
  project folder when it is None, and returns every path written: README_DRAFT.md,
  README_ANALYSIS.md, and README_BUILDER_MANIFEST.json first, then the folder drafts in folder
  order. With folders=True each folder's draft is README_DRAFT.md inside that folder; with an
  output folder as well, the project's folder layout is recreated under it, so the project itself
  is not touched.
create_collection_draft(roots, output_dir=None, folders=False, title=None) writes the three files
  for the whole collection into output_dir, or into the folder the projects share (their common
  parent) when it is None. title defaults to the readable name of that shared folder. With
  folders=True each project's folder drafts go into the project itself, or under
  output_dir/<project folder name>/ when an output folder is given (a repeated name gets -2, -3).
atomic_write(path, text) writes one file: UTF-8 with \\n line endings, first to a hidden
  .readmebuilder-*.tmp file in the same folder, then moved into place with os.replace, so a reader
  never sees half a file; a failed write removes its temporary file and re-raises.

Edge cases
----------
A missing project folder raises FileNotFoundError, a file given as the folder NotADirectoryError,
  and an output path that is not an existing folder FileNotFoundError, all before anything is
  scanned or written. Folders with no shared parent (on different Windows drives) and no output
  folder raise ValueError. Everything is built before the first file is written, so a scan that
  fails writes nothing. A project's own README.md files are never touched. README_DRAFT.md and the
  other outputs are excluded from scans at every depth (project/files.py), so running twice
  describes the same files.

Known limitations
-----------------
The files are replaced one after another, not together: if a later write fails, the earlier ones
  are already the new version. When one chosen folder is inside another, the outer project's scan
  includes the inner one's files.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.build import create_drafts
    for path in create_drafts([Path("/path/to/project")], folders=True):
        print(path)
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath
import json
import os
import tempfile

from documents.analysis import build_analysis
from documents.check import check_readmes
from documents.collection import ProjectPart, build_collection, collection_title
from documents.folders import folder_readmes
from documents.manifest import build_manifest
from documents.readme import build_readme
from documents.preferences import ReadmeOptions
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


def _write_all(documents: list[tuple[Path, str]]) -> tuple[Path, ...]:
    for path, text in documents:
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(path, text)
    return tuple(path for path, _text in documents)


def _output_folder(output_dir: Path | None) -> Path | None:
    if output_dir is None:
        return None
    target = Path(output_dir).expanduser()
    if not target.is_dir():
        raise FileNotFoundError(f"Output folder does not exist: {target}")
    return target


def _json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def create_readme_draft(root: Path, output_dir: Path | None = None, folders: bool = False, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    root = validate_root(root)
    target = _output_folder(output_dir) or root
    scan = scan_project(root)
    checks = check_readmes(scan)
    draft = build_readme(scan, options)
    folder_texts = folder_readmes(scan) if folders else {}
    folder_paths = tuple(f"{folder}/{README_FILENAME}" for folder in folder_texts)
    documents = [
        (target / README_FILENAME, draft.text),
        (target / ANALYSIS_FILENAME, build_analysis(scan, draft, checks, folder_paths)),
        (target / MANIFEST_FILENAME, _json(build_manifest(scan, draft, checks, folder_paths, options))),
    ]
    documents += [(target.joinpath(*PurePosixPath(folder).parts, README_FILENAME), text) for folder, text in folder_texts.items()]
    return _write_all(documents)


def _unique_roots(roots) -> list[Path]:
    seen: dict[Path, None] = {}
    for root in roots:
        seen.setdefault(validate_root(root), None)
    return list(seen)


def create_collection_draft(roots, output_dir: Path | None = None, folders: bool = False,
                            title: str | None = None, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    roots = _unique_roots(roots)
    target = _output_folder(output_dir)
    try:
        common = Path(os.path.commonpath([str(root) for root in roots]))
    except ValueError:
        common = None
    if target is None:
        if common is None:
            raise ValueError("The folders share no parent folder; choose an output folder for the collection.")
        target = common
    parts, folder_documents, used = [], [], set()
    for root in roots:
        scan = scan_project(root)
        texts = folder_readmes(scan) if folders else {}
        base = root
        if output_dir is not None:
            name, number = root.name, 1
            while name.lower() in used:
                number += 1
                name = f"{root.name}-{number}"
            used.add(name.lower())
            base = target / name
        folder_paths = tuple(f"{folder}/{README_FILENAME}" for folder in texts)
        folder_documents += [(base.joinpath(*PurePosixPath(folder).parts, README_FILENAME), text) for folder, text in texts.items()]
        parts.append(ProjectPart(scan, build_readme(scan, options), check_readmes(scan), folder_paths))
    heading = title.strip() if title and title.strip() else collection_title(common.name if common else "")
    readme, analysis, manifest = build_collection(parts, heading, parts[0].scan.created, str(common) if common else None, options)
    documents = [(target / README_FILENAME, readme), (target / ANALYSIS_FILENAME, analysis),
                 (target / MANIFEST_FILENAME, _json(manifest))] + folder_documents
    return _write_all(documents)


def create_drafts(roots, output_dir: Path | None = None, folders: bool = False, title: str | None = None, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    roots = _unique_roots(roots)
    if not roots:
        raise FileNotFoundError("No project folder was given.")
    if len(roots) == 1:
        return create_readme_draft(roots[0], output_dir, folders, options)
    return create_collection_draft(roots, output_dir, folders, title, options)
