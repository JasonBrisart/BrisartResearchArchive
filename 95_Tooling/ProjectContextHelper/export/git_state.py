"""
File: export/git_state.py

Purpose
-------
Read optional Git context for an export (branch, HEAD commit, clean or dirty working tree,
  modified and untracked files, recent first-parent commits) straight from the .git folder
  using the standard library, without running a git executable.

Communication / relationships
-----------------------------
Imports application/identity.py (is_export_output_name, for the output folder). Imported by
  export/pipeline.py (build_git_state) and export/render.py (GitState). The working-tree walk uses os.walk and prunes .git and
  excluded folders, so a large node_modules is never entered.

Settings / parameters
---------------------
build_git_state takes the project root, the export's directory and file exclusions (so the
  output folder and excluded folders are not reported as untracked), and a commit limit
  (default 5), and the output folder, inside which only what this tool wrote is left out. Working
  files are compared to HEAD by Git blob SHA-1 (hash_working_file): a link by its target text, as
  Git stores it, without ever opening what it points to, and a regular file in HASH_CHUNK (1 MiB)
  pieces, never whole in memory. Every file read from .git goes through read_small: it must be a
  regular file within MAX_REF_BYTES (64 KiB) for HEAD, refs, and a .git pointer file,
  MAX_PACKED_REFS_BYTES (32 MiB) for packed-refs, and MAX_OBJECT_BYTES (64 MiB) for a loose
  object, which also caps how far one object is inflated. walk_tree keeps its own stack, skips a
  tree found among its own ancestors, and stops after MAX_TREE_ENTRIES (1,000,000) entries.

Edge cases
----------
Supports a .git folder or a gitdir: pointer file at the selected root. A detached HEAD has no
  branch. Missing or packed objects add warnings, and dirty status becomes None (unverified)
  when no tree data is readable. A repeated commit in the parent chain stops the history walk
  with a warning. Unexpected parser errors return a GitState carrying the error as a warning,
  never an exception. Excluded tracked files are reported as deleted. A HEAD or ref that is a
  named pipe, a device, or larger than its limit counts as unreadable instead of blocking or
  filling memory; an object that inflates past MAX_OBJECT_BYTES counts as missing. A tree that
  names itself (directly or further down) adds a warning and is walked once; the same subtree
  under two names (identical folders) is walked under both.

Known limitations
-----------------
Does not search parent folders, read packfiles, apply .gitignore, compare the index, or
  support linked-worktree common directories or SHA-256 repositories. Raw-byte comparison
  ignores Git filters and file modes; links compare by target text, which matches Git on POSIX
  but not where Git stores links as plain files (core.symlinks=false on Windows). Treat the result as supplementary
  context, not Git verification.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from export.git_state import build_git_state

    state = build_git_state(Path("/path/to/repository"), commit_limit=5)
    print(state.branch, state.head_commit_short, state.is_dirty, state.warnings)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import os
import stat
import zlib

from application.identity import is_export_output_name

GIT_DIRNAME = ".git"
HEAD_FILENAME = "HEAD"
PACKED_REFS_FILENAME = "packed-refs"
TREE_DIR_MODES = ("40000", "040000")
TREE_SUBMODULE_MODE = "160000"
TREE_SYMLINK_MODE = "120000"
# Every file read from .git is size-checked first and must be a regular file: a HEAD that is a named pipe would
# block the export forever, and one that is a link to a device (/dev/zero) would never end.
MAX_REF_BYTES = 64 * 1024                 # HEAD, a loose ref, a .git file
MAX_PACKED_REFS_BYTES = 32 * 1024 * 1024  # packed-refs
MAX_OBJECT_BYTES = 64 * 1024 * 1024       # one loose object, compressed and decompressed
# A tree may name a tree above it (a cycle) or name one subtree many times at each level (2**40 paths from 40
# small objects). The walk stops at a cycle and after MAX_TREE_ENTRIES entries, with a warning either way.
MAX_TREE_ENTRIES = 1_000_000
HASH_CHUNK = 1 << 20


def read_small(path: Path, limit: int) -> bytes | None:
    """The bytes of a regular file of at most limit bytes, or None (missing, not a regular file, too large, unreadable)."""
    try:
        info = os.stat(path)
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            return None
        with open(path, "rb") as handle:
            data = handle.read(limit + 1)
    except OSError:
        return None
    return data if len(data) <= limit else None


def read_small_text(path: Path, limit: int = MAX_REF_BYTES) -> str | None:
    data = read_small(path, limit)
    return None if data is None else data.decode("utf-8", errors="replace")


@dataclass(frozen=True, slots=True)
class GitState:
    is_git_repo: bool
    branch: str | None = None
    head_commit: str | None = None
    head_commit_short: str | None = None
    is_dirty: bool | None = None
    dirty_status: str = "unknown"
    modified_files: tuple[str, ...] = field(default_factory=tuple)
    untracked_files: tuple[str, ...] = field(default_factory=tuple)
    recent_commits: tuple[str, ...] = field(default_factory=tuple)
    detection_method: str = "loose_object_parse"
    warnings: tuple[str, ...] = field(default_factory=tuple)


def find_git_dir(root: Path) -> Path | None:
    candidate = root / GIT_DIRNAME
    if candidate.is_dir():
        return candidate
    if candidate.is_file():
        text = (read_small_text(candidate) or "").strip()
        if text.startswith("gitdir:"):
            linked = text.split(":", 1)[1].strip()
            linked_path = (root / linked).resolve()
            if linked_path.is_dir():
                return linked_path
    return None


HEADS_REF_PREFIX = "refs/heads/"


_BRANCH_FORBIDDEN = frozenset(" ~^:?*[\\")


def is_valid_branch(name: str) -> bool:
    """
    Git's own rules for a ref name (git check-ref-format): no control characters, spaces, or any of ~ ^ : ? * [ \\,
    no '..' or '@{', no leading or trailing '/', no trailing '.', and no component that starts with '.' or ends
    with '.lock'. HEAD is a plain text file, so a crafted one must not be able to put anything else (a newline
    and a Markdown heading, say) into the export through the branch name.
    """
    if not name or len(name) > 255 or name.startswith("/") or name.endswith(("/", ".")):
        return False
    if ".." in name or "@{" in name or "//" in name:
        return False
    if any(char in _BRANCH_FORBIDDEN or not char.isprintable() for char in name):
        return False
    return not any(part.startswith(".") or part.endswith(".lock") for part in name.split("/"))


def read_head_ref(git_dir: Path) -> tuple[str | None, str | None]:
    """
    Return (branch, None) for a symbolic HEAD or (None, sha) when detached, and (None, None) when HEAD is
    missing, empty, or names something Git would not accept (a branch that fails is_valid_branch, or a
    detached value that is not a hex object id). Only the first line is read. The refs/heads/ prefix is
    stripped rather than split on '/', so feature/login keeps its full name and still resolves to its ref file.
    """
    head_text = read_small_text(git_dir / HEAD_FILENAME)
    if head_text is None:
        return None, None
    lines = head_text.strip().splitlines()
    text = lines[0].strip() if lines else ""
    if text.startswith("ref:"):
        ref_path = text.split(":", 1)[1].strip()
        if ref_path.startswith(HEADS_REF_PREFIX):
            branch = ref_path[len(HEADS_REF_PREFIX):]
        else:
            # An unusual ref namespace (not a normal local branch) --
            # fall back to the full ref path rather than guessing at
            # a single path segment.
            branch = ref_path
        return (branch, None) if is_valid_branch(branch) else (None, None)
    if text and is_valid_sha(text):
        return None, text
    return None, None


def is_valid_sha(value: str) -> bool:
    """
    Accept only 4-40 hex characters. Object paths are built from this value, so
    a crafted packed-refs entry such as ../../etc/passwd must never reach a path.
    """
    if not value:
        return False
    if len(value) < 4 or len(value) > 40:
        return False
    return all(char in "0123456789abcdefABCDEF" for char in value)


def resolve_branch_sha(git_dir: Path, branch: str) -> str | None:
    sha = (read_small_text(git_dir / "refs" / "heads" / branch) or "").strip()
    if sha and is_valid_sha(sha):
        return sha
    packed = read_small_text(git_dir / PACKED_REFS_FILENAME, MAX_PACKED_REFS_BYTES)
    if packed is not None:
        try:
            target_ref = f"refs/heads/{branch}"
            for line in packed.splitlines():
                line = line.strip()
                if not line or line.startswith("#") or line.startswith("^"):
                    continue
                parts = line.split(" ", 1)
                if len(parts) == 2 and parts[1].strip() == target_ref:
                    candidate_sha = parts[0].strip()
                    if is_valid_sha(candidate_sha):
                        return candidate_sha
        except Exception:
            pass
    return None


def read_loose_object(git_dir: Path, sha: str) -> tuple[str, bytes] | None:
    if not is_valid_sha(sha) or len(sha) < 3:
        return None
    compressed = read_small(git_dir / "objects" / sha[:2] / sha[2:], MAX_OBJECT_BYTES)
    if compressed is None:
        return None
    try:
        # Bounded: a crafted object of a few kilobytes can inflate to gigabytes.
        inflater = zlib.decompressobj()
        raw = inflater.decompress(compressed, MAX_OBJECT_BYTES)
    except zlib.error:
        return None
    if inflater.unconsumed_tail:
        return None
    header, _, content = raw.partition(b"\x00")
    try:
        obj_type = header.split(b" ", 1)[0].decode("ascii")
    except Exception:
        return None
    return obj_type, content


def parse_commit_object(content: bytes) -> dict:
    text = content.decode("utf-8", errors="replace")
    header_part, _, message = text.partition("\n\n")
    tree_sha = None
    parents: list[str] = []
    author_line = ""
    committer_line = ""
    for line in header_part.splitlines():
        if line.startswith("tree "):
            tree_sha = line[len("tree "):].strip()
        elif line.startswith("parent "):
            parents.append(line[len("parent "):].strip())
        elif line.startswith("author "):
            author_line = line[len("author "):].strip()
        elif line.startswith("committer "):
            committer_line = line[len("committer "):].strip()
    return {"tree": tree_sha, "parents": parents, "author": author_line,
            "committer": committer_line, "message": message.strip()}


def parse_tree_object(content: bytes) -> list[tuple[str, str, str]]:
    entries: list[tuple[str, str, str]] = []
    i = 0
    length = len(content)
    while i < length:
        try:
            space_index = content.index(b" ", i)
            mode = content[i:space_index].decode("ascii")
            null_index = content.index(b"\x00", space_index)
            name = content[space_index + 1:null_index].decode("utf-8", errors="replace")
            sha_bytes = content[null_index + 1:null_index + 21]
            if len(sha_bytes) < 20:
                break
            entries.append((mode, name, sha_bytes.hex()))
            i = null_index + 21
        except ValueError:
            break
    return entries


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def walk_tree(git_dir: Path, tree_sha: str, prefix: str = "") -> tuple[dict[str, str], list[str]]:
    """
    Every blob under a tree as {path: sha}, plus warnings. Uses its own stack, so depth costs no recursion; a
    tree that appears among its own ancestors is a cycle and is not entered again, and the walk stops after
    MAX_TREE_ENTRIES entries. The same subtree under two names (identical folders) is walked under both.
    """
    blob_paths: dict[str, str] = {}
    warnings: list[str] = []
    stack: list[tuple[str, str, frozenset[str]]] = [(tree_sha, prefix, frozenset())]
    seen_entries = 0
    while stack:
        sha, folder, ancestors = stack.pop()
        if sha in ancestors:
            warnings.append(f"tree object {sha[:12]} at '{folder or '.'}' contains itself; the repeated tree was not walked again.")
            continue
        object_result = read_loose_object(git_dir, sha)
        if object_result is None:
            warnings.append(
                f"tree object {sha[:12]} at '{folder or '.'}' is not "
                "stored as a loose object (likely packed); its contents "
                "were skipped for the dirty-tree comparison."
            )
            continue
        _, content = object_result
        inner = ancestors | {sha}
        for mode, name, sha_hex in reversed(parse_tree_object(content)):
            seen_entries += 1
            if seen_entries > MAX_TREE_ENTRIES:
                warnings.append(f"HEAD's tree has more than {MAX_TREE_ENTRIES} entries; the comparison stopped there.")
                return blob_paths, warnings
            relative_name = f"{folder}{name}"
            if mode in TREE_DIR_MODES:
                stack.append((sha_hex, f"{relative_name}/", inner))
            elif mode == TREE_SUBMODULE_MODE:
                warnings.append(f"'{relative_name}' is a submodule (gitlink); excluded from the dirty-tree comparison.")
            else:
                blob_paths[relative_name] = sha_hex
    return blob_paths, warnings


def hash_working_file(path: str) -> str | None:
    """
    Git's blob id for what is at path without following a link: a link's id is that of its target text, as Git
    stores it; a regular file is hashed in HASH_CHUNK pieces, never read whole. None for anything else, or when
    the file cannot be read or changes size while it is read.
    """
    info = os.lstat(path)
    if stat.S_ISLNK(info.st_mode):
        return git_blob_sha1(os.fsencode(os.readlink(path)))
    if not stat.S_ISREG(info.st_mode):
        return None
    digest = hashlib.sha1(f"blob {info.st_size}\0".encode("ascii"))
    remaining = info.st_size
    with open(path, "rb") as handle:
        while remaining > 0:
            chunk = handle.read(min(HASH_CHUNK, remaining))
            if not chunk:
                return None
            digest.update(chunk)
            remaining -= len(chunk)
        if handle.read(1):
            return None
    return digest.hexdigest()


def compute_working_tree_status(
    root: Path, git_dir: Path, tree_sha: str, exclude_dirs: set[str], exclude_files: set[str],
    output_dir: Path | None = None,
) -> tuple[bool | None, str, list[str], list[str], list[str]]:
    """
    Compare the working tree against HEAD's tree. Excluded folders and .git are pruned
    from the walk, never entered. Exclusions are case-insensitive, matching
    export/scan.py, so a Node_Modules folder is not listed as untracked. Links are compared
    as links (hash_working_file) and never followed, so a link out of the project is never
    read; inside the output folder, what this tool wrote is left out.
    """
    output_key = os.path.normcase(os.path.realpath(output_dir)) if output_dir is not None else None
    tracked_blobs, warnings = walk_tree(git_dir, tree_sha)
    if not tracked_blobs and warnings:
        return None, "could not be verified (repository objects are packed)", [], [], warnings
    modified: list[str] = []
    seen_relative_paths: set[str] = set()
    exclude_dirs_lower = {d.lower() for d in exclude_dirs}
    exclude_files_lower = {f.lower() for f in exclude_files}
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        in_output = output_key is not None and os.path.normcase(os.path.realpath(directory)) == output_key
        # A link to a folder is listed among the folders but is a link, which Git tracks as a file.
        links = [d for d in dirnames if os.path.islink(os.path.join(directory, d))]
        # Prune .git and excluded folders instead of walking every file beneath them.
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in links and d != GIT_DIRNAME and d.lower() not in exclude_dirs_lower
            and not (in_output and is_export_output_name(d))
        )
        relative_dir = os.path.relpath(directory, root)
        prefix = "" if relative_dir == os.curdir else relative_dir.replace(os.sep, "/") + "/"
        for name in sorted(filenames + links):
            if name == GIT_DIRNAME or name.lower() in exclude_files_lower or (in_output and is_export_output_name(name)):
                continue
            full = os.path.join(directory, name)
            try:
                if not (os.path.islink(full) or stat.S_ISREG(os.lstat(full).st_mode)):
                    continue
            except OSError:
                continue
            relative_posix = prefix + name
            seen_relative_paths.add(relative_posix)
            expected_sha = tracked_blobs.get(relative_posix)
            if expected_sha is None:
                continue
            try:
                actual_sha = hash_working_file(full)
            except OSError:
                actual_sha = None
            if actual_sha is None:
                warnings.append(f"could not read '{relative_posix}' to verify against HEAD.")
                continue
            if actual_sha != expected_sha:
                modified.append(relative_posix)
    missing = sorted(set(tracked_blobs) - seen_relative_paths)
    for path in missing:
        modified.append(f"{path} (deleted)")
    untracked = sorted(p for p in seen_relative_paths if p not in tracked_blobs)
    is_dirty = bool(modified or untracked)
    status = "uncommitted changes present" if is_dirty else "clean (matches HEAD)"
    return is_dirty, status, sorted(modified), untracked, warnings


def collect_recent_commits(git_dir: Path, head_sha: str, limit: int = 5) -> tuple[list[str], list[str]]:
    commits: list[str] = []
    warnings: list[str] = []
    current_sha: str | None = head_sha
    seen_shas: set[str] = set()
    while current_sha and len(commits) < limit:
        if current_sha in seen_shas:
            warnings.append(
                f"detected a repeated commit sha ({current_sha[:12]}) while "
                "walking history; stopped to avoid an infinite loop on a "
                "corrupted parent chain."
            )
            break
        seen_shas.add(current_sha)
        object_result = read_loose_object(git_dir, current_sha)
        if object_result is None:
            warnings.append(f"stopped walking commit history at {current_sha[:12]} (not stored as a loose object, likely packed).")
            break
        obj_type, content = object_result
        if obj_type != "commit":
            warnings.append(f"object {current_sha[:12]} was not a commit; stopped walking commit history.")
            break
        parsed = parse_commit_object(content)
        message = parsed["message"]
        subject = message.splitlines()[0] if message else "(no commit message)"
        commits.append(f"{current_sha[:10]} {subject}")
        parents = parsed["parents"]
        current_sha = parents[0] if parents else None
    return commits, warnings


def build_git_state(
    root: Path,
    exclude_dirs: set[str] | None = None,
    exclude_files: set[str] | None = None,
    commit_limit: int = 5,
    output_dir: Path | None = None,
) -> GitState:
    warnings: list[str] = []
    try:
        git_dir = find_git_dir(root)
        if git_dir is None:
            return GitState(is_git_repo=False, warnings=("no .git directory was found under the project root.",))
        branch, detached_sha = read_head_ref(git_dir)
        head_sha = detached_sha
        if branch and head_sha is None:
            head_sha = resolve_branch_sha(git_dir, branch)
            if head_sha is None:
                warnings.append(f"branch '{branch}' could not be resolved to a commit sha via loose refs or packed-refs.")
        if head_sha is None:
            return GitState(is_git_repo=True, branch=branch,
                             warnings=tuple(warnings) or ("HEAD commit could not be determined (HEAD is missing, empty, or names a branch or commit that Git would not accept).",))
        is_dirty: bool | None = None
        dirty_status = "unknown"
        modified_files: tuple[str, ...] = ()
        untracked_files: tuple[str, ...] = ()
        commit_object = read_loose_object(git_dir, head_sha)
        if commit_object is not None and commit_object[0] == "commit":
            parsed_head = parse_commit_object(commit_object[1])
            tree_sha = parsed_head.get("tree")
            if tree_sha:
                (is_dirty, dirty_status, modified_list, untracked_list, dirty_warnings) = compute_working_tree_status(
                    root, git_dir, tree_sha, exclude_dirs or set(), exclude_files or set(), output_dir,
                )
                modified_files = tuple(modified_list)
                untracked_files = tuple(untracked_list)
                warnings.extend(dirty_warnings)
        else:
            warnings.append(f"HEAD commit {head_sha[:12]} is not stored as a loose object (likely packed); the dirty-tree comparison was skipped.")
        recent_commits, commit_warnings = collect_recent_commits(git_dir, head_sha, limit=commit_limit)
        warnings.extend(commit_warnings)
        return GitState(
            is_git_repo=True, branch=branch, head_commit=head_sha,
            head_commit_short=head_sha[:10], is_dirty=is_dirty, dirty_status=dirty_status,
            modified_files=modified_files, untracked_files=untracked_files,
            recent_commits=tuple(recent_commits), warnings=tuple(warnings),
        )
    except Exception as exc:
        return GitState(is_git_repo=True, warnings=(f"git state detection failed unexpectedly: {exc}",))
