"""
File: engine/change_report.py

Purpose
-------
Compare two snapshots by their manifests and say what was added, removed, modified or moved, and
  how sure the comparison is. It never touches the source folder or the archived files; it
  reads two ARCHIVE_MANIFEST.json files.

Communication / relationships
-----------------------------
Called by snapshot_builder.py (the CHANGES_SINCE_PREVIOUS.md written with each snapshot), the CLI
  (compare) and the Compare tab. Reads manifests through manifest.py. The report text is
  Markdown built by build_diff_markdown.

Settings / parameters
---------------------
compare_manifests(old, new) takes two manifest dictionaries and returns a dictionary:
  added, removed, modified (lists of paths), moved (list of {"from", "to"}), the matching
  *_count values, unchanged_count, old_created, new_created and hash_comparison. A file is
  modified when its SHA-256 differs, or its size differs, or - when either snapshot has no hash for
  that file - when its size differs.

Edge cases
----------
When either snapshot was made without hashes the comparison for that file falls back to size
  alone and the report says so in a warning; before 3.0.0 a hashed snapshot compared with an
  unhashed one listed every file as modified. Paths are compared with / as the separator so a
  snapshot made on Windows and one made on Linux line up. moved lists a file that disappeared
  from one path and appeared at another with the same non-empty content, only when exactly one
  removed and one added file share that SHA-256; it is information, and the same files also
  stay in added and removed.

Known limitations
-----------------
A comparison by size alone can miss an edit that keeps the size. moved cannot be found without
  hashes and does not detect a file that was moved and edited. Modification times are recorded
  in the manifests but not compared.

Examples
--------
    from engine.change_report import build_diff_markdown, compare_snapshot_dirs

    diff = compare_snapshot_dirs(old_snapshot_dir, new_snapshot_dir)
    print(build_diff_markdown(diff))
"""

from __future__ import annotations

from pathlib import Path

from .manifest import file_map, load_manifest, manifest_has_hashes


def compare_manifests(old_manifest: dict, new_manifest: dict) -> dict:
    """
    Compare two archive manifests.
    """
    old_files = file_map(old_manifest)
    new_files = file_map(new_manifest)

    old_paths = set(old_files)
    new_paths = set(new_files)

    added = sorted(new_paths - old_paths)
    removed = sorted(old_paths - new_paths)
    shared = sorted(old_paths.intersection(new_paths))

    modified = []
    unchanged = []

    for path in shared:
        old_item = old_files[path]
        new_item = new_files[path]

        old_hash = old_item.get("sha256")
        new_hash = new_item.get("sha256")
        old_size = old_item.get("size_bytes")
        new_size = new_item.get("size_bytes")

        if old_size != new_size:
            changed = True
        elif old_hash and new_hash:
            changed = old_hash != new_hash
        else:
            changed = False

        if changed:
            modified.append(path)
        else:
            unchanged.append(path)

    hash_comparison = (
        manifest_has_hashes(old_manifest) and manifest_has_hashes(new_manifest)
    )

    removed_by_hash: dict[str, list[str]] = {}
    added_by_hash: dict[str, list[str]] = {}
    for path in removed:
        item = old_files[path]
        if item.get("sha256") and item.get("size_bytes"):
            removed_by_hash.setdefault(item["sha256"], []).append(path)
    for path in added:
        item = new_files[path]
        if item.get("sha256") and item.get("size_bytes"):
            added_by_hash.setdefault(item["sha256"], []).append(path)
    moved = [
        {"from": removed_by_hash[digest][0], "to": added_by_hash[digest][0]}
        for digest in sorted(removed_by_hash)
        if len(removed_by_hash[digest]) == 1 and len(added_by_hash.get(digest, [])) == 1
    ]

    return {
        "old_created": old_manifest.get("created", ""),
        "new_created": new_manifest.get("created", ""),
        "added": added,
        "removed": removed,
        "modified": modified,
        "moved": moved,
        "unchanged_count": len(unchanged),
        "added_count": len(added),
        "removed_count": len(removed),
        "modified_count": len(modified),
        "moved_count": len(moved),
        "hash_comparison": hash_comparison,
    }


def compare_snapshot_dirs(old_snapshot_dir: Path, new_snapshot_dir: Path) -> dict:
    """
    Compare two snapshot directories.
    """
    old_manifest = load_manifest(old_snapshot_dir)
    new_manifest = load_manifest(new_snapshot_dir)
    result = compare_manifests(old_manifest, new_manifest)
    result["old_snapshot_dir"] = str(old_snapshot_dir)
    result["new_snapshot_dir"] = str(new_snapshot_dir)
    return result


def build_diff_markdown(diff: dict) -> str:
    """
    Build Markdown diff report.
    """
    lines: list[str] = []
    lines.append("# Archive Snapshot Change Report")
    lines.append("")
    lines.append(f"Old snapshot: `{diff.get('old_snapshot_dir', '')}`")
    lines.append(f"New snapshot: `{diff.get('new_snapshot_dir', '')}`")
    lines.append("")

    if not diff.get("hash_comparison", True):
        lines.append(
            "> WARNING: Hash comparison unavailable for one or both "
            "snapshots. Changes were detected by file size only, so an edit "
            "that leaves a file's size unchanged may not appear as modified. "
            "Re-create the snapshots with SHA256 hashes enabled for a "
            "byte-level comparison."
        )
        lines.append("")

    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Added files: `{diff.get('added_count', 0)}`")
    lines.append(f"- Removed files: `{diff.get('removed_count', 0)}`")
    lines.append(f"- Modified files: `{diff.get('modified_count', 0)}`")
    lines.append(f"- Unchanged files: `{diff.get('unchanged_count', 0)}`")
    lines.append(
        f"- Comparison method: "
        f"`{'sha256 + size' if diff.get('hash_comparison', True) else 'size only'}`"
    )
    lines.append("")

    lines.append("## Added Files")
    lines.append("")
    if diff.get("added"):
        for path in diff["added"]:
            lines.append(f"- `{path}`")
    else:
        lines.append("- No added files.")
    lines.append("")

    lines.append("## Removed Files")
    lines.append("")
    if diff.get("removed"):
        for path in diff["removed"]:
            lines.append(f"- `{path}`")
    else:
        lines.append("- No removed files.")
    lines.append("")

    lines.append("## Modified Files")
    lines.append("")
    if diff.get("modified"):
        for path in diff["modified"]:
            lines.append(f"- `{path}`")
    else:
        lines.append("- No modified files.")

    if diff.get("moved"):
        lines.append("")
        lines.append("## Possible Moves")
        lines.append("")
        lines.append(
            "These files also appear above as removed and added; their content is "
            "identical, so each is most likely one file that was moved or renamed."
        )
        lines.append("")
        for move in diff["moved"]:
            lines.append(f"- `{move['from']}` -> `{move['to']}`")

    return "\n".join(lines)
