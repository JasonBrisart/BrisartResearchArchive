"""
File: documents/build.py

Purpose
-------
Produce a run's files the way both the command line and the window do: check the folders, scan
  each project once, check its existing READMEs, build README_DRAFT.md, README_ANALYSIS.md,
  README_BUILDER_MANIFEST.json, and (when asked) one README_DRAFT.md per folder, then either hand
  them back unwritten for a preview or write each file atomically. One folder gives one project's
  files; several folders give one collection describing them all.

Communication / relationships
-----------------------------
Imports version.py (output names and SETTINGS_FILENAME), project/files.py (TEMPORARY_PREFIX),
  project/scan.py (validate_root, scan_project), and documents/readme.py, documents/folders.py,
  documents/check.py, documents/analysis.py, documents/manifest.py, documents/collection.py, and
  documents/preferences.py (ReadmeOptions, settings_data). Imported by cli.py and gui/window.py
  (create_drafts, plan_drafts, save_settings, target_folder) and by the tests.

Settings / parameters
---------------------
plan_drafts(roots, output_dir=None, folders=False, title=None, options=None) scans and builds
  everything and returns [(path, text), ...] without writing: the three main files first, then the
  folder drafts in folder order. create_drafts(...) with the same arguments writes that plan and
  returns the paths written. Folders given twice count once. Each project is scanned with
  options.gitignore, so .gitignore rules apply only when asked for.
create_readme_draft(root, output_dir=None, folders=False, options=None) and
  create_collection_draft(roots, output_dir=None, folders=False, title=None, options=None) write
  one project's files or one collection's. A project's files go into output_dir, or into the
  project folder when it is None; with folders=True each folder's draft is README_DRAFT.md inside
  that folder, or the project's layout is recreated under output_dir. A collection's files go
  into output_dir, or into the folder the projects share; its folder drafts go into each project,
  or under output_dir/<project folder name>/ (a repeated name gets -2, -3).
target_folder(roots, output_dir=None) is the folder the three main files will be written to,
  worked out without scanning, so the window can ask before a build starts and --diff knows
  which README.md the draft would replace.
save_settings(folder, options, folders=False) writes SETTINGS_FILENAME into a project folder from
  documents/preferences.py settings_data and returns its path.
atomic_write(path, text) writes one file: UTF-8 with \\n line endings, first to a hidden
  .readmebuilder-*.tmp file in the same folder, then moved into place with os.replace, so a reader
  never sees half a file; a failed write removes its temporary file and re-raises.

Edge cases
----------
A missing project folder raises FileNotFoundError, a file given as the folder NotADirectoryError,
  and an output path that is not an existing folder FileNotFoundError, all before anything is
  scanned or written. Folders with no shared parent (on different Windows drives) and no output
  folder raise ValueError. Everything is built before the first file is written, so a scan that
  fails writes nothing, and a preview never writes. A project's own README.md files are never
  touched. README_DRAFT.md and the other outputs are excluded from scans at every depth
  (project/files.py), so running twice describes the same files.

Known limitations
-----------------
The files are replaced one after another, not together: if a later write fails, the earlier ones
  are already the new version. A build after a preview scans again, so files changed in between
  appear in the build but not in the preview. When one chosen folder is inside another, the outer
  project's scan includes the inner one's files.

Examples
--------
From the folder containing run.py:
    from pathlib import Path
    from documents.build import create_drafts, plan_drafts
    for path, text in plan_drafts([Path("/path/to/project")]):
        print(path, len(text))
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
from documents.preferences import ReadmeOptions, settings_data
from project.files import TEMPORARY_PREFIX
from project.scan import scan_project, validate_root
from version import ANALYSIS_FILENAME, MANIFEST_FILENAME, README_FILENAME, SETTINGS_FILENAME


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


Plan = list[tuple[Path, str]]


def _project_plan(root: Path, output_dir: Path | None, folders: bool, options: ReadmeOptions | None) -> Plan:
    root = validate_root(root)
    target = _output_folder(output_dir) or root
    scan = scan_project(root, bool(options and options.gitignore))
    checks = check_readmes(scan)
    draft = build_readme(scan, options)
    folder_texts = folder_readmes(scan) if folders else {}
    folder_paths = tuple(f"{folder}/{README_FILENAME}" for folder in folder_texts)
    documents = [
        (target / README_FILENAME, draft.text),
        (target / ANALYSIS_FILENAME, build_analysis(scan, draft, checks, folder_paths, options)),
        (target / MANIFEST_FILENAME, _json(build_manifest(scan, draft, checks, folder_paths, options))),
    ]
    documents += [(target.joinpath(*PurePosixPath(folder).parts, README_FILENAME), text) for folder, text in folder_texts.items()]
    return documents


def create_readme_draft(root: Path, output_dir: Path | None = None, folders: bool = False, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    return _write_all(_project_plan(root, output_dir, folders, options))


def _unique_roots(roots) -> list[Path]:
    seen: dict[Path, None] = {}
    for root in roots:
        seen.setdefault(validate_root(root), None)
    return list(seen)


def _common(roots: list[Path]) -> Path | None:
    try:
        return Path(os.path.commonpath([str(root) for root in roots]))
    except ValueError:
        return None


def _collection_plan(roots, output_dir: Path | None, folders: bool, title: str | None, options: ReadmeOptions | None) -> Plan:
    roots = _unique_roots(roots)
    target = _output_folder(output_dir)
    common = _common(roots)
    if target is None:
        if common is None:
            raise ValueError("The folders share no parent folder; choose an output folder for the collection.")
        target = common
    parts, folder_documents, used = [], [], set()
    for root in roots:
        scan = scan_project(root, bool(options and options.gitignore))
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
    return [(target / README_FILENAME, readme), (target / ANALYSIS_FILENAME, analysis),
            (target / MANIFEST_FILENAME, _json(manifest))] + folder_documents


def create_collection_draft(roots, output_dir: Path | None = None, folders: bool = False,
                            title: str | None = None, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    return _write_all(_collection_plan(roots, output_dir, folders, title, options))


def plan_drafts(roots, output_dir: Path | None = None, folders: bool = False, title: str | None = None,
                options: ReadmeOptions | None = None) -> Plan:
    roots = _unique_roots(roots)
    if not roots:
        raise FileNotFoundError("No project folder was given.")
    if len(roots) == 1:
        return _project_plan(roots[0], output_dir, folders, options)
    return _collection_plan(roots, output_dir, folders, title, options)


def create_drafts(roots, output_dir: Path | None = None, folders: bool = False, title: str | None = None,
                  options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    return _write_all(plan_drafts(roots, output_dir, folders, title, options))


def publication_plan(roots, output_dir=None, folders=False, title=None, options=None,
                     folder_artifacts=False):
    """Plan publication as README.md, optionally for every subfolder.

    The default publication contains only README.md. Supporting artifacts are
    opt-in and never replace the published README.
    """
    plan = plan_drafts(roots, output_dir, folders, title, options)
    root = plan[0][0].parent
    result = [(root / "README.md", plan[0][1])]
    if folders:
        for path, text in plan[3:]:
            result.append((path.with_name("README.md"), text))
            if folder_artifacts:
                result.append((path, text))
                result.append((path.with_name(ANALYSIS_FILENAME),
                               "# Folder README analysis\n\nGenerated from the folder's scanned project files.\n"))
                result.append((path.with_name(MANIFEST_FILENAME), _json({
                    "readme": str(path.with_name("README.md")),
                    "source": "folder scan", "draft": str(path)})))
    if folder_artifacts:
        result.extend(plan[1:3])
    return result


def publish_readmes(roots, output_dir=None, folders=False, title=None, options=None,
                    overwrite=False, folder_artifacts=False):
    """Publish atomically per file; refuse to touch existing README.md by default."""
    plan = publication_plan(roots, output_dir, folders, title, options, folder_artifacts)
    existing = [path for path, _ in plan if path.exists()]
    if existing and not overwrite:
        raise FileExistsError("Existing files would be replaced; enable overwrite: " +
                              ", ".join(str(path) for path in existing))
    return _write_all(plan)


def target_folder(roots, output_dir: Path | None = None) -> Path:
    """Where the three main files will go, without scanning; raises as a build would."""
    roots = _unique_roots(roots)
    if not roots:
        raise FileNotFoundError("No project folder was given.")
    target = _output_folder(output_dir)
    if target is not None:
        return target
    if len(roots) == 1:
        return roots[0]
    common = _common(roots)
    if common is None:
        raise ValueError("The folders share no parent folder; choose an output folder for the collection.")
    return common


def save_settings(folder: Path, options: ReadmeOptions, folders: bool = False) -> Path:
    """Write options to folder/SETTINGS_FILENAME atomically and return its path."""
    folder = validate_root(folder)
    path = folder / SETTINGS_FILENAME
    atomic_write(path, _json(settings_data(options, folders, folder)))
    return path
