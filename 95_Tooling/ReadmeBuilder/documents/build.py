"""
File: documents/build.py

Purpose
-------
Produce a run's files the way both the command line and the window do: check the folders, scan
  each project once, check its existing READMEs, build README_DRAFT.md, README_ANALYSIS.md,
  README_BUILDER_MANIFEST.json, and (when asked) one README_DRAFT.md per folder, or, when
  publishing, README.md itself, then either hand them back unwritten for a preview or write them
  all-or-nothing through documents/write.py. One folder gives one project's files; several folders give one collection
  describing them all. An existing README.md is replaced only with explicit permission.

Communication / relationships
-----------------------------
Imports version.py (APP_NAME, output names, PUBLISHED_FILENAME, and SETTINGS_FILENAME),
  documents/write.py (commit, preflight, atomic_write),
  project/scan.py (validate_root, scan_project), and documents/readme.py, documents/folders.py
  (folder_drafts, folder_analysis, folder_manifest),
  documents/check.py, documents/analysis.py, documents/manifest.py, documents/collection.py, and
  documents/preferences.py (ReadmeOptions, settings_data). Imported by cli.py (ExistingReadme,
  plan_drafts, write_plan, save_settings, target_folder), gui/window.py (plan_drafts,
  existing_readmes, write_plan, save_settings, target_folder), and the tests.

Settings / parameters
---------------------
plan_drafts(roots, output_dir=None, folders=False, title=None, options=None, publish=False,
  artifacts=False) scans and builds everything and returns [(path, text), ...] without writing:
  the main folder's files first, then each folder's in folder order.
  - publish=False: README_DRAFT.md, README_ANALYSIS.md, README_BUILDER_MANIFEST.json, and with
    folders=True a README_DRAFT.md in every folder.
  - publish=True: README.md, and with folders=True a README.md in every folder; nothing else.
    published(text) turns the draft's first-line comment into "Written by ...", which
    documents/check.py still recognises.
  - publish=True, artifacts=True: as above, plus the three review files beside the main
    README.md and README_DRAFT.md, README_ANALYSIS.md (folder_analysis), and
    README_BUILDER_MANIFEST.json (folder_manifest) in every folder, each describing only that
    folder. The main analysis and manifest list the folder README.md paths.
write_plan(plan, overwrite=False) checks the plan (documents/write.py preflight), then, when it
  would replace README.md files (existing_readmes(plan)) and overwrite is False, raises
  ExistingReadme (a FileExistsError whose paths lists them) before writing anything; otherwise it
  writes the plan with documents/write.py commit and returns the paths written.
  create_drafts(..., publish=False, artifacts=False, overwrite=False) plans and writes in one
  call. Folders given twice count once. Each project is scanned with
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
Every file is UTF-8 with \\n line endings.

Edge cases
----------
A missing project folder raises FileNotFoundError, a file given as the folder NotADirectoryError,
  and an output path that is not an existing folder FileNotFoundError, all before anything is
  scanned or written. Folders with no shared parent (on different Windows drives) and no output
  folder raise ValueError. Everything is built before the first file is written, so a scan that
  fails writes nothing, and a preview never writes. Drafts never touch a README.md; publishing
  replaces one only with overwrite=True, and a refused publish writes no file at all.
  README_DRAFT.md and the other outputs are excluded from scans at every depth
  (project/files.py), so running twice describes the same files.

Known limitations
-----------------
A run that fails while writing is undone; one stopped by a power cut is finished or undone the
  next time ReadmeBuilder writes into the same folder (documents/write.py). A published README.md is part of the project, so the next scan
  lists it in Project Structure and the first regeneration after publishing can differ from it.
  Folder analysis and manifest files without folders=True are not written: artifacts is used
  only together with folder READMEs. A build after a preview scans again, so files changed in
  between appear in the build but not in the preview. When one chosen folder is inside another, the outer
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
    write_plan(plan_drafts([Path("/path/to/project")], publish=True), overwrite=False)
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath
import json
import os
import re

from documents.analysis import build_analysis
from documents.check import check_readmes
from documents.collection import ProjectPart, build_collection, collection_title
from documents.folders import folder_analysis, folder_drafts, folder_manifest
from documents.manifest import build_manifest
from documents.readme import build_readme
from documents.preferences import ReadmeOptions, settings_data
from documents.write import atomic_write, commit, preflight
from project.scan import scan_project, validate_root
from version import (ANALYSIS_FILENAME, APP_NAME, MANIFEST_FILENAME, PUBLISHED_FILENAME, README_FILENAME,
                     SETTINGS_FILENAME)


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

DRAFT_HEADER = re.compile(r"^<!-- Draft written by (.*? on [^.]*)\. .*-->$")


class ExistingReadme(FileExistsError):
    """Publishing would replace README.md files that already exist; paths lists them."""

    def __init__(self, paths: list[Path]):
        self.paths = tuple(paths)
        super().__init__(f"{len(paths)} README.md file{'s' if len(paths) != 1 else ''} already exist"
                         f"{'s' if len(paths) == 1 else ''} and would be replaced: " + ", ".join(str(path) for path in paths))


def published(text: str) -> str:
    """A draft as README.md: its first-line comment says it was written, not that it waits to be saved."""
    first, _newline, rest = text.partition("\n")
    match = DRAFT_HEADER.match(first)
    if not match:
        return text
    return (f"<!-- Written by {match.group(1)}. Regenerate it with {APP_NAME} instead of editing it by hand; "
            "text inside readmebuilder:keep blocks is carried into the next version. -->\n" + rest)


def _folder_documents(scan, base: Path, publish: bool, artifacts: bool) -> tuple[Plan, tuple[str, ...]]:
    """Each folder's files under base, and the folder README paths the main analysis and manifest list."""
    documents: Plan = []
    name = PUBLISHED_FILENAME if publish else README_FILENAME
    drafts = folder_drafts(scan)
    for folder, draft in drafts.items():
        place = base.joinpath(*PurePosixPath(folder).parts)
        if publish:
            documents.append((place / PUBLISHED_FILENAME, published(draft.text)))
        if not publish or artifacts:
            documents.append((place / README_FILENAME, draft.text))
        if publish and artifacts:
            documents += [(place / ANALYSIS_FILENAME, folder_analysis(scan, draft)),
                          (place / MANIFEST_FILENAME, _json(folder_manifest(scan, draft)))]
    return documents, tuple(f"{folder}/{name}" for folder in drafts)


def _main_documents(target: Path, readme: str, analysis: str, manifest: dict, publish: bool, artifacts: bool) -> Plan:
    documents: Plan = [(target / PUBLISHED_FILENAME, published(readme))] if publish else []
    if not publish or artifacts:
        documents += [(target / README_FILENAME, readme), (target / ANALYSIS_FILENAME, analysis),
                      (target / MANIFEST_FILENAME, _json(manifest))]
    return documents


def _project_plan(root: Path, output_dir: Path | None, folders: bool, options: ReadmeOptions | None,
                  publish: bool = False, artifacts: bool = False) -> Plan:
    root = validate_root(root)
    target = _output_folder(output_dir) or root
    scan = scan_project(root, bool(options and options.gitignore))
    checks = check_readmes(scan)
    draft = build_readme(scan, options)
    folder_documents, folder_paths = _folder_documents(scan, target, publish, artifacts) if folders else ([], ())
    return _main_documents(target, draft.text, build_analysis(scan, draft, checks, folder_paths, options),
                           build_manifest(scan, draft, checks, folder_paths, options), publish, artifacts) + folder_documents


def create_readme_draft(root: Path, output_dir: Path | None = None, folders: bool = False, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    return commit(_project_plan(root, output_dir, folders, options))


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


def _collection_plan(roots, output_dir: Path | None, folders: bool, title: str | None, options: ReadmeOptions | None,
                     publish: bool = False, artifacts: bool = False) -> Plan:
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
        base = root
        if output_dir is not None:
            name, number = root.name, 1
            while name.lower() in used:
                number += 1
                name = f"{root.name}-{number}"
            used.add(name.lower())
            base = target / name
        documents, folder_paths = _folder_documents(scan, base, publish, artifacts) if folders else ([], ())
        folder_documents += documents
        parts.append(ProjectPart(scan, build_readme(scan, options), check_readmes(scan), folder_paths))
    heading = title.strip() if title and title.strip() else collection_title(common.name if common else "")
    readme, analysis, manifest = build_collection(parts, heading, parts[0].scan.created, str(common) if common else None, options)
    return _main_documents(target, readme, analysis, manifest, publish, artifacts) + folder_documents


def create_collection_draft(roots, output_dir: Path | None = None, folders: bool = False,
                            title: str | None = None, options: ReadmeOptions | None = None) -> tuple[Path, ...]:
    return commit(_collection_plan(roots, output_dir, folders, title, options))


def plan_drafts(roots, output_dir: Path | None = None, folders: bool = False, title: str | None = None,
                options: ReadmeOptions | None = None, publish: bool = False, artifacts: bool = False) -> Plan:
    roots = _unique_roots(roots)
    if not roots:
        raise FileNotFoundError("No project folder was given.")
    if len(roots) == 1:
        return _project_plan(roots[0], output_dir, folders, options, publish, artifacts)
    return _collection_plan(roots, output_dir, folders, title, options, publish, artifacts)


def existing_readmes(plan: Plan) -> list[Path]:
    """The README.md files a plan would replace."""
    return [path for path, _text in plan if path.name == PUBLISHED_FILENAME and path.exists()]


def write_plan(plan: Plan, overwrite: bool = False) -> tuple[Path, ...]:
    """Write a plan all-or-nothing (documents/write.py); raise ExistingReadme, writing nothing, when it
    would replace a README.md without overwrite."""
    preflight(plan)
    existing = existing_readmes(plan)
    if existing and not overwrite:
        raise ExistingReadme(existing)
    return commit(plan)


def create_drafts(roots, output_dir: Path | None = None, folders: bool = False, title: str | None = None,
                  options: ReadmeOptions | None = None, publish: bool = False, artifacts: bool = False,
                  overwrite: bool = False) -> tuple[Path, ...]:
    return write_plan(plan_drafts(roots, output_dir, folders, title, options, publish, artifacts), overwrite)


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
