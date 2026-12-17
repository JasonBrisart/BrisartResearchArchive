"""
File: engine/retention.py

Purpose
-------
Decide which old snapshots to delete under a retention policy, show that plan without deleting
  anything, and carry it out on request. It is the only code in ArchiveSnapshot that deletes
  snapshots, so every safeguard against deleting the wrong thing lives here.

Communication / relationships
-----------------------------
Called by the CLI (prune) and automation/daily_snapshot_runner.py (optional per-job retention
  after a successful snapshot). Takes the snapshot list from snapshot_index.discover_snapshots,
  which returns only folders that match the dated layout, and rewrites the store index through
  snapshot_index.write_store_index after an applied prune. Imports files.py for link detection.

Settings / parameters
---------------------
RetentionPolicy(keep_last=10, keep_within_days=0). keep_last keeps that many of the most recent
  snapshots (0 disables the rule); keep_within_days keeps every snapshot newer than that many days
  (0 disables it). A snapshot is kept if either rule keeps it. plan_retention evaluates a policy;
  apply_retention evaluates it and deletes; build_retention_report prints either.

Edge cases
----------
Both rules disabled keeps everything. The newest snapshot is always kept, even when the rules
  would remove it (for example --keep-within-days 1 when every snapshot is older); before 3.0.0
  that combination could delete the last snapshot. A snapshot whose time cannot be read is kept. A
  folder is deleted only if, after resolving, it lies inside the store, is not a link, and is
  not the store itself; a manifest placed in the store root, a year folder or a month folder can no
  longer make a prune target that folder, which before 3.0.0 it could (a stray manifest in the
  store root planned the removal of the whole store). Deleting a read-only file or folder is retried after
  making it and its parent writable. A snapshot that cannot be deleted is listed in failed, not in
  removed, and is not counted as freed space. Empty month and year folders left behind are removed.

Known limitations
-----------------
Deletion is permanent: nothing is moved to a recycle bin. The space a dry run reports is measured when the plan is
  computed; an applied prune reports what it actually deleted. Ages use the
  created time written in each manifest, not the folder's modification time.

Examples
--------
    from engine.retention import RetentionPolicy, apply_retention, plan_retention

    plan = plan_retention(root, RetentionPolicy(keep_last=30))   # nothing is deleted
    plan = apply_retention(root, RetentionPolicy(keep_last=30))  # deletes
    print(len(plan.removed), "removed,", len(plan.failed), "failed")
"""

from __future__ import annotations

import datetime
import os
import shutil
import stat
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .files import is_link
from .settings import StoredSnapshot
from .snapshot_index import discover_snapshots, store_root_for, write_store_index


@dataclass(slots=True)
class RetentionPolicy:
    """
    How many snapshots to keep.

    A snapshot is kept if it satisfies EITHER rule, so the two settings
    are protections that add together rather than fight each other:

    - keep_last: always keep this many of the most recent snapshots.
      0 disables the count rule.
    - keep_within_days: always keep snapshots created within this many
      days of now. 0 disables the age rule.

    If both rules are disabled, nothing is ever removed (fail-safe). The newest
    snapshot is always kept regardless of the rules.
    """
    keep_last: int = 10
    keep_within_days: int = 0


@dataclass(slots=True)
class RetentionPlan:
    """
    The result of evaluating a policy against a source folder.

    `applied` is False for a dry run (nothing deleted) and True once the
    kept/removed split has actually been carried out on disk. After an applied
    prune, `removed` holds only what was really deleted and `failed` what could not be.
    """
    source_root: str
    keep_last: int
    keep_within_days: int
    total_snapshots: int
    kept: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    freed_bytes: int = 0
    applied: bool = False
    failed: list[str] = field(default_factory=list)
    newest_protected: bool = False


def parse_created(snapshot: StoredSnapshot) -> datetime.datetime | None:
    """
    Best-effort parse of a snapshot's recorded creation time.

    Falls back to the date_key (local midnight) when the full timestamp
    cannot be parsed, so age-based retention still has something to work
    with. Returns None only when neither can be interpreted.
    """
    created = snapshot.created.strip()
    if created:
        try:
            return datetime.datetime.strptime(created, "%Y-%m-%d %H:%M:%S %z")
        except ValueError:
            pass
    try:
        return datetime.datetime.strptime(snapshot.date_key, "%Y-%m-%d").astimezone()
    except ValueError:
        return None


def within_age(
    snapshot: StoredSnapshot,
    keep_within_days: int,
    now: datetime.datetime,
) -> bool:
    """
    Return True if a snapshot is young enough to keep under the age rule.

    When a snapshot cannot be dated it is treated as protected, so an
    unreadable timestamp never causes a deletion.
    """
    if keep_within_days <= 0:
        return False
    created = parse_created(snapshot)
    if created is None:
        return True
    cutoff = now - datetime.timedelta(days=keep_within_days)
    return created >= cutoff


def directory_size(path: Path) -> int:
    """
    Total size in bytes of every file under a snapshot directory.
    """
    total = 0
    for item in path.rglob("*"):
        try:
            if item.is_file() and not item.is_symlink():
                total += item.stat().st_size
        except OSError:
            continue
    return total


def plan_retention(source_root: str | Path, policy: RetentionPolicy) -> RetentionPlan:
    """
    Build a retention plan without deleting anything.

    discover_snapshots returns snapshots oldest-first, so the most recent
    `keep_last` entries are simply the tail of that list.
    """
    root = Path(source_root).expanduser().resolve()
    snapshots = discover_snapshots(root)
    now = datetime.datetime.now().astimezone()

    protected_by_count: set[Path] = set()
    if policy.keep_last > 0:
        for snapshot in snapshots[-policy.keep_last:]:
            protected_by_count.add(snapshot.snapshot_dir)

    both_rules_disabled = policy.keep_last <= 0 and policy.keep_within_days <= 0
    newest = snapshots[-1].snapshot_dir if snapshots else None

    kept: list[str] = []
    removed: list[str] = []
    freed = 0
    newest_protected = False
    for snapshot in snapshots:
        keep = (
            both_rules_disabled
            or snapshot.snapshot_dir in protected_by_count
            or within_age(snapshot, policy.keep_within_days, now)
        )
        if not keep and snapshot.snapshot_dir == newest:
            keep = True
            newest_protected = True
        if keep:
            kept.append(str(snapshot.snapshot_dir))
        else:
            removed.append(str(snapshot.snapshot_dir))
            freed += directory_size(snapshot.snapshot_dir)

    return RetentionPlan(
        source_root=str(root),
        keep_last=policy.keep_last,
        keep_within_days=policy.keep_within_days,
        total_snapshots=len(snapshots),
        kept=kept,
        removed=removed,
        freed_bytes=freed,
        applied=False,
        newest_protected=newest_protected,
    )


def _make_writable_and_retry(function, path, _excinfo) -> None:
    """
    rmtree error handler for a file or folder that could not be removed: make it, and the folder
    holding it, writable and try the removal once more.

    Only removals are retried (unlink, remove, rmdir); a failure to list a folder is not fixed by
    asking again, so it is left to surface when the folder cannot be removed afterwards.
    """
    if getattr(function, "__name__", "") not in ("unlink", "remove", "rmdir"):
        return
    target = Path(path)
    for item in (target.parent, target):
        try:
            os.chmod(item, stat.S_IRWXU)
        except OSError:
            pass
    function(path)


def _remove_tree(path: Path) -> None:
    """Delete a folder tree, retrying read-only files and folders."""
    if sys.version_info >= (3, 12):
        shutil.rmtree(
            path,
            onexc=lambda function, target, _error: _make_writable_and_retry(function, target, None),
        )
    else:
        shutil.rmtree(path, onerror=_make_writable_and_retry)


def _is_removable_snapshot(snapshot_dir: Path, store_root: Path) -> bool:
    """A folder may be deleted only if it is a real folder strictly inside the store."""
    try:
        if is_link(snapshot_dir) or not snapshot_dir.is_dir():
            return False
        resolved = snapshot_dir.resolve()
        store = store_root.resolve()
        return resolved != store and store in resolved.parents
    except OSError:
        return False


def _remove_empty_parents(snapshot_dir: Path, store_root: Path) -> None:
    """Remove the month and year folders if deleting a snapshot left them empty."""
    for parent in (snapshot_dir.parent, snapshot_dir.parent.parent):
        if parent == store_root:
            break
        try:
            parent.rmdir()
        except OSError:
            break


def apply_retention(source_root: str | Path, policy: RetentionPolicy) -> RetentionPlan:
    """
    Evaluate the policy and actually remove the snapshots it selects.

    Each removed snapshot directory is deleted after its location is checked, then the store
    index is rewritten so it reflects only the surviving snapshots. A snapshot that cannot be
    deleted is reported in `failed` and stays in the store.
    """
    plan = plan_retention(source_root, policy)
    root = Path(plan.source_root)
    store_root = store_root_for(root)
    deleted: list[str] = []
    failed: list[str] = []
    freed = 0
    for snapshot_dir_text in plan.removed:
        snapshot_dir = Path(snapshot_dir_text)
        if not _is_removable_snapshot(snapshot_dir, store_root):
            failed.append(snapshot_dir_text)
            continue
        size = directory_size(snapshot_dir)
        try:
            _remove_tree(snapshot_dir)
        except OSError:
            failed.append(snapshot_dir_text)
            continue
        deleted.append(snapshot_dir_text)
        freed += size
        _remove_empty_parents(snapshot_dir, store_root)
    plan.freed_bytes = freed
    plan.removed = deleted
    plan.failed = failed
    if deleted:
        write_store_index(root)
    plan.applied = True
    return plan


def build_retention_report(plan: RetentionPlan) -> str:
    """
    Human-readable summary of a retention plan or an applied prune.
    """
    from .snapshot_writer import human_bytes

    heading = "Applied Prune" if plan.applied else "Retention Plan (dry run)"
    verb = "Removed" if plan.applied else "To Remove"
    space_label = "freed" if plan.applied else "to free"

    lines: list[str] = []
    lines.append(f"# Archive Snapshot {heading}")
    lines.append("")
    lines.append(f"Source folder: `{plan.source_root}`")
    lines.append(f"Keep last: `{plan.keep_last}`")
    lines.append(f"Keep within days: `{plan.keep_within_days}`")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Total snapshots: `{plan.total_snapshots}`")
    lines.append(f"- Keeping: `{len(plan.kept)}`")
    lines.append(f"- {'Removed' if plan.applied else 'Removing'}: `{len(plan.removed)}`")
    if plan.applied:
        lines.append(f"- Could not be removed: `{len(plan.failed)}`")
    lines.append(f"- Space {space_label}: `{human_bytes(plan.freed_bytes)}`")
    if plan.newest_protected:
        lines.append(
            "- The newest snapshot is kept even though the rules alone would remove it: a "
            "prune never deletes the last snapshot."
        )
    lines.append("")
    lines.append(f"## Snapshots {verb}")
    lines.append("")
    if plan.removed:
        for path in plan.removed:
            lines.append(f"- `{path}`")
    else:
        lines.append("- None. Every snapshot is protected by the current policy.")
    if plan.failed:
        lines.append("")
        lines.append("## Snapshots That Could Not Be Removed")
        lines.append("")
        for path in plan.failed:
            lines.append(f"- `{path}`")
    return "\n".join(lines)
