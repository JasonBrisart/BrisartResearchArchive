"""
File: export/pipeline.py

Purpose
-------
Run one export from start to finish: validate the project folder, settings, and output
  folder; optionally read Git state; scan and capture into a hidden staging folder; write the
  context, manifest, summary, settings, and optional ZIP there; then publish the finished
  folder in one step and return a BuildResult. This is the single entry point both interfaces
  call, and it has no knowledge of app state, the GUI, or the network.

Communication / relationships
-----------------------------
Imports application/identity.py (output names, staging prefix, context part names), export/archives.py
  (scan_archives), export/context_parts.py (ContextParts), export/events.py, export/git_state.py,
  export/render.py, export/scan.py, export/snapshot.py, export/settings.py, and export/memory.py
  (MemoryGuard). Imported by application/activity.py (create_context, BuildResult), which both
  interfaces call, and by gui/build_tab.py for BuildResult; application/storage.py names BuildResult
  in type annotations only. Export history and the activity log are written by
  application/activity.py, not here.

Settings / parameters
---------------------
  With scan_archives on, every archive is opened after capture and before rendering (archive_depth
  layers deep); the text of each file inside is spooled under captured_archives in the staging
  folder, streamed into PROJECT_CONTEXT.md by the renderer, and removed before publishing, so the
  published folder holds only the usual files. Nothing is written to the project.
create_context(root, settings=None, cancel=None, progress=None). Omitted settings mean the
  archive preset. cancel is a threading.Event checked between folders, capture batches, and
  phases; progress receives export.events.Progress. Exports go to
  <root>/<output_dir_name>/project_context_<YYYYMMDD_HHMMSS>, with _2, _3, ... added when
  that name is taken, or straight into the output folder when timestamped_export_folder is
  off (flat output). BuildResult.capture_workers is the thread count actually used, for
  capture and for compressing the ZIP. PROJECT_CONTEXT.md is streamed through a ContextParts:
  with max_context_chars 0 that is one file, as before; with a limit, the context continues in
  PROJECT_CONTEXT_2.md, PROJECT_CONTEXT_3.md, ..., BuildResult.context_paths lists every part in
  order (context_path is the first), the manifest gains context_files and the summary a Context
  Files block, and every part goes into the ZIP. write_manifest and write_summary_file off skip
  those files (their BuildResult paths are None, and the ZIP leaves them out); the settings file
  is always written. The Git state is told the output folder, so only what this tool wrote there
  is left out of the working-tree comparison (before v4.8.0, every folder anywhere that had the
  output folder's name was). One MemoryGuard (settings.max_memory_mb, or when that is 0
  settings.max_memory_percent of physical memory) is
  created per export and handed to capture, the archive scan, and the ZIP writer, and checked between
  rendering steps; BuildResult.memory_budget, memory_peak, and memory_percent report it, the manifest
  gains a memory block, and the summary a Memory line. An export over its limit even after slowing
  to one thread stops with MemoryLimitExceeded and publishes nothing, like any other stop.

Edge cases
----------
Invalid settings, a missing root, or an unsafe output folder raise before anything is
  written. A completeness stop, cancellation, or any error before publication deletes the
  staging folder (the output folder itself may remain, empty). Staging is deleted with
  remove_tree, which holds no open handle per level, so a project nested deeper than the
  open-file limit no longer leaves its staged copy in the published folder. Flat output
  overwrites the generated files and deletes continuation parts (PROJECT_CONTEXT_<n>.md) that
  this export did not write, so a shorter context never leaves a longer one's tail beside it;
  with the ZIP, manifest, or summary off, an older one of those is left alone. The caller's settings
  object is never modified.

Known limitations
-----------------
Publication is a directory rename (or per-file replace for flat output), not a durable
  transaction: a hard kill or power loss can leave a .pch-build-* folder, which later scans
  skip and which can be deleted. Two separate processes reserving the same folder name in the
  same instant are not fully excluded.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from export.pipeline import create_context
    from export.settings import settings_for_profile

    settings = settings_for_profile("archive")
    settings.include_snapshot_zip = False
    settings.workers = 8          # or "auto" (the default): every detected CPU core
    result = create_context(Path("/path/to/project"), settings)
    print(result.context_path, result.included_count, result.capture_workers)
"""

from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from threading import Event
from typing import Callable
import datetime
import json
import os
import tempfile

from application.identity import (
    EXPORT_FOLDER_PREFIX,
    INTERNAL_NAME_PREFIX,
    MANIFEST_FILENAME,
    OUTPUT_FILENAMES,
    SETTINGS_FILENAME,
    SNAPSHOT_FILENAME,
    SUMMARY_FILENAME,
    is_context_part_filename,
)
from export.archives import scan_archives
from export.context_parts import ContextParts
from export.events import Progress, checkpoint
from export.memory import MemoryGuard
from export.git_state import build_git_state
from export.render import build_manifest, build_summary_text, redact_text, write_context_markdown
from export.scan import collect_included_files
from export.snapshot import create_snapshot_zip
from export.settings import DEFAULT_PROFILE, ScanSettings, settings_for_profile, validate_settings

STAGING_PREFIX = f"{INTERNAL_NAME_PREFIX}build-"


@dataclass(frozen=True, slots=True)
class BuildResult:
    created: str
    root: Path
    export_dir: Path
    context_path: Path
    manifest_path: Path | None
    summary_path: Path | None
    settings_path: Path
    snapshot_path: Path | None
    included_count: int
    skipped_count: int
    total_included_bytes: int
    capture_workers: int
    git_branch: str | None = None
    git_commit_short: str | None = None
    git_is_dirty: bool | None = None
    # Every context file in order: (PROJECT_CONTEXT.md,) without a character limit, or the parts with one.
    context_paths: tuple[Path, ...] = ()
    # Memory: the limit in force (None when physical memory is unknown) and the highest use any check saw.
    memory_budget: int | None = None
    memory_peak: int = 0
    memory_percent: int = 60
    # guard.describe(): the one wording of the peak and limit, shown by the summary, the window, the CLI, and the log.
    memory_report: str = ""


def timestamp_now() -> str:
    return datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def timestamp_slug() -> str:
    return datetime.datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")


def validate_root(root: Path) -> Path:
    root = root.expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Project folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Selected path is not a folder: {root}")
    return root


def resolve_output_dir(root: Path, name: str) -> Path:
    """
    Return the output folder inside root. Absolute, drive-qualified, and '..'
    names are rejected, as is anything that resolves outside the project or to
    the project itself.
    """
    windows = PureWindowsPath(name)
    relative = Path(name)
    if relative.is_absolute() or windows.drive or windows.root or ".." in relative.parts or ".." in windows.parts:
        raise ValueError(f"Output folder must be a relative path inside the project (got {name!r}).")
    output = (root / relative).resolve()
    if output == root or not output.is_relative_to(root):
        raise ValueError(f"Output folder must resolve to a subfolder of the project (got {name!r}).")
    return output


def reserve_export_dir(base_export_dir: Path) -> Path:
    stem = f"{EXPORT_FOLDER_PREFIX}{timestamp_slug()}"
    candidate = base_export_dir / stem
    counter = 2
    while candidate.exists():
        candidate = base_export_dir / f"{stem}_{counter}"
        counter += 1
    return candidate


def remove_tree(folder: Path) -> None:
    """
    Delete a staging folder and everything in it, ignoring what cannot be deleted. shutil.rmtree keeps one
    open handle per folder level on POSIX, so a project nested deeper than the open-file limit left its
    staged copy (captured/) inside the published export; this lists each level, closes it, and deletes
    bottom-up. Links are deleted, never followed.
    """
    folders: list[str] = []
    stack = [str(folder)]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as iterator:
                entries = list(iterator)
        except OSError:
            continue
        folders.append(current)
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    stack.append(entry.path)
                else:
                    os.unlink(entry.path)
            except OSError:
                pass
    for current in reversed(folders):
        try:
            os.rmdir(current)
        except OSError:
            pass


def publish(stage: Path, base_export_dir: Path, timestamped: bool) -> Path:
    if timestamped:
        while True:
            final_dir = reserve_export_dir(base_export_dir)
            try:
                stage.rename(final_dir)
                return final_dir
            except FileExistsError:
                continue
    produced = {entry.name for entry in os.scandir(stage) if entry.is_file(follow_symlinks=False)}
    # A shorter context leaves no continuation file of a longer earlier export behind to be read as part of it.
    for entry in os.scandir(base_export_dir):
        if is_context_part_filename(entry.name) and entry.name not in produced and entry.is_file(follow_symlinks=False):
            os.unlink(entry.path)
    for name in sorted(produced):
        if name in OUTPUT_FILENAMES or is_context_part_filename(name):
            os.replace(stage / name, base_export_dir / name)
    stage.rmdir()
    return base_export_dir


def create_context(
    root: Path,
    settings: ScanSettings | None = None,
    cancel: Event | None = None,
    progress: Callable[[Progress], None] | None = None,
) -> BuildResult:
    emit = progress or (lambda _event: None)
    root = validate_root(root)
    settings = validate_settings(settings if settings is not None else settings_for_profile(DEFAULT_PROFILE))
    base_export_dir = resolve_output_dir(root, settings.output_dir_name)
    checkpoint(cancel)
    created = timestamp_now()

    git_state = None
    if settings.include_git_state:
        git_state = build_git_state(
            root, exclude_dirs=settings.exclude_dirs, exclude_files=settings.exclude_files,
            commit_limit=settings.git_state_commit_limit, output_dir=base_export_dir,
        )

    guard = MemoryGuard(settings.max_memory_percent, settings.max_memory_mb)
    base_export_dir.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=STAGING_PREFIX, dir=base_export_dir))
    published = False
    try:
        spool = stage / "captured"
        scan = collect_included_files(
            root, settings, output_dir=base_export_dir, spool_dir=spool, cancel=cancel, progress=emit, guard=guard,
        )

        archives = None
        archive_spool = stage / "captured_archives"
        if settings.scan_archives:
            emit(Progress("archives", message="Opening archives"))
            archives = scan_archives(
                root, settings, output_dir=base_export_dir, cancel=cancel, progress=emit,
                spool_dir=archive_spool, redact=redact_text if settings.redact_sensitive_lines else None, guard=guard,
            )

        guard.check("rendering")
        emit(Progress("rendering", message="Writing context, manifest, summary, and settings"))
        writer = ContextParts(stage, settings.max_context_chars)
        try:
            write_context_markdown(
                writer, root=root, scan=scan, settings=settings, created=created, git_state=git_state, output_dir=base_export_dir,
                archives=archives,
            )
        finally:
            context_files = writer.close()
        # The manifest and summary list the parts only when a limit is set, so an export without one is unchanged.
        listed_parts = context_files if settings.max_context_chars else None
        guard.check("rendering")
        generated = [path for path, _characters in context_files]
        if settings.write_manifest:
            manifest = build_manifest(
                root=root, scan=scan, settings=settings, created=created, git_state=git_state, archives=archives, context_files=listed_parts,
                memory=guard,
            )
            (stage / MANIFEST_FILENAME).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            generated.append(stage / MANIFEST_FILENAME)
        if settings.write_summary_file:
            summary_text = build_summary_text(
                root=root, scan=scan, settings=settings, created=created, git_state=git_state, archives=archives, context_files=listed_parts,
                memory=guard,
            )
            (stage / SUMMARY_FILENAME).write_text(summary_text, encoding="utf-8")
            generated.append(stage / SUMMARY_FILENAME)
        (stage / SETTINGS_FILENAME).write_text(json.dumps(settings.to_jsonable(), indent=2), encoding="utf-8")
        generated.append(stage / SETTINGS_FILENAME)
        checkpoint(cancel)

        if settings.include_snapshot_zip:
            emit(Progress("zipping", message=f"Writing {SNAPSHOT_FILENAME}"))
            create_snapshot_zip(
                zip_path=stage / SNAPSHOT_FILENAME, generated=generated,
                scan=scan, root=root, workers=scan.workers_used, guard=guard,
            )
        guard.check("finishing")
        checkpoint(cancel)
        remove_tree(spool)
        remove_tree(archive_spool)

        emit(Progress("publishing", message="Publishing completed export"))
        export_dir = publish(stage, base_export_dir, settings.timestamped_export_folder)
        published = True
    finally:
        if not published:
            remove_tree(stage)

    snapshot_path = export_dir / SNAPSHOT_FILENAME if settings.include_snapshot_zip else None
    context_paths = tuple(export_dir / path.name for path, _characters in context_files)
    return BuildResult(
        created=created, root=root, export_dir=export_dir, context_path=context_paths[0],
        manifest_path=export_dir / MANIFEST_FILENAME if settings.write_manifest else None,
        summary_path=export_dir / SUMMARY_FILENAME if settings.write_summary_file else None,
        settings_path=export_dir / SETTINGS_FILENAME, snapshot_path=snapshot_path,
        included_count=len(scan.included_records), skipped_count=len(scan.skipped_records),
        total_included_bytes=scan.total_included_bytes, capture_workers=scan.workers_used,
        git_branch=(git_state.branch if git_state else None),
        git_commit_short=(git_state.head_commit_short if git_state else None),
        git_is_dirty=(git_state.is_dirty if git_state else None),
        context_paths=context_paths,
        memory_budget=guard.budget, memory_peak=guard.peak, memory_percent=guard.percent, memory_report=guard.describe(),
    )
