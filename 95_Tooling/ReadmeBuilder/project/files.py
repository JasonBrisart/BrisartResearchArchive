"""
File: project/files.py

Purpose
-------
Decide which files of a project ReadmeBuilder looks at, and draw the project's folder tree, in
  one walk of the folder: excluded folders are never entered, secret and generated files are
  never listed, symbolic links are never followed, and, when asked, what the project's .gitignore
  rules ignore is left out. Also find the projects inside a folder, for a monorepo.

Communication / relationships
-----------------------------
Imports version.py (OUTPUT_FILENAMES and SETTINGS_FILENAME, so the tool's own files are never
  scanned), project/git.py (IgnoreRules), and project/parallel.py (ordered_map, so a project
  search reads each level of folders on several threads; Progress; check_cancelled). Imported by project/scan.py (list_project,
  ProjectFiles), documents/write.py (TEMPORARY_PREFIX), documents/manifest.py (EXCLUDED_DIRS,
  EXCLUDED_FILES, EXCLUDED_SUFFIXES, recorded in the manifest), documents/analysis.py,
  documents/readme.py, documents/folders.py, and documents/collection.py (visible, for names
  written into Markdown), cli.py (find_projects and found_row, for --discover), gui/window.py
  (subfolders, find_projects, found_row, and FoundProject for Find Projects Inside), and
  tests/test_files.py, tests/test_git.py, and tests/test_window.py.

Settings / parameters
---------------------
EXCLUDED_DIRS: version-control, virtual-environment, cache, editor, build-output, and
  dependency folders, plus updates and PROJECT_CONTEXT_EXPORTS (Project Context Helper's
  exports). They are matched by exact name at any depth. EXCLUDED_FILES: ReadmeBuilder's outputs
  and its settings file (matched at any depth, so folder drafts are never scanned either) and
  files that hold secrets by convention (.env variants, credential stores, SSH private keys).
  EXCLUDED_SUFFIXES: key and certificate files and compiled Python. TEMPORARY_PREFIX
  (.readmebuilder-) marks the temporary files, backups, and journal documents/write.py keeps while
  it writes; one left by a crash is never described. is_excluded_file(name) applies the file rules.
list_project(root, gitignore=False) returns ProjectFiles: files (relative paths in tree order),
  tree (the drawn lines), tree_truncated, skipped_links, unreadable_folders, and gitignored (the
  files and folders the .gitignore rules left out; 0 when gitignore is False). With gitignore,
  the rules come from project/git.py IgnoreRules: the repository's ignore files above the
  project, then each folder's .gitignore as the walk enters it. MAX_TREE_ENTRIES (500) caps the
  entries drawn below the tree's root line; the file list itself is never capped. Entries are
  sorted folders first, then case-insensitively.
subfolders(folder) lists the folders directly inside one that a scan would enter, leaving out
  hidden folders (starting with a dot); the window uses it to add every folder at once.
find_projects(folder, nested=False) returns FoundProject(path, markers, inside) for every project
  at or below folder, sorted by path; markers are the files that make the folder a project, and
  found_row(base, project) writes one as "apps/tool   (run.py, version.py)" or, nested,
  "apps/tool/plugin   (pyproject.toml; inside apps/tool)". A folder is a project when it directly
  holds one of PROJECT_MARKERS: STRONG_MARKERS (version.py, pyproject.toml, setup.py, setup.cfg,
  package.json) or run.py, main.py, app.py, __main__.py; a folder of .bcc files counts too
  (BCC_MARKER). folder itself is returned when it is a project, and its subfolders are still
  searched, so a monorepo root with its own pyproject.toml does not hide the projects in it.
  Below any project, only strong markers and BCC sources count, because run.py or main.py there is
  usually a helper script, not a project of its own; a project below another project the search
  found is returned only with nested=True. NOT_PROJECT_DIRS (tests, test, examples, example,
  samples, sample, fixtures, docs, doc, demo, demos) are never searched, so a sample project in a
  test folder is not mistaken for a real one. The search follows subfolders' rules, reads one
  level of folders at a time on project/parallel.py threads, goes at most MAX_DISCOVER_DEPTH (12)
  levels down, and stops at MAX_DISCOVERED (500) projects. With progress, each level reports a
  project/parallel.py Progress ("Looking for projects", the projects found so far, and how many
  folders were searched). list_project checks project/parallel.py check_cancelled at every folder,
  so a cancelled run stops in the middle of a large walk. project_markers(folder) and
  is_project_folder(folder) test one folder.

Edge cases
----------
The walk keeps its own stack instead of recursing, so folder depth is limited by the file
  system, not by Python's recursion limit. A folder that cannot be read is drawn with
  "(unreadable)", counted in unreadable_folders, and the walk goes on. A symbolic link (to a file
  or a folder) is counted in skipped_links and neither listed nor followed, so a link cannot pull
  files from outside the project. visible() writes control and bidirectional characters in a name
  as \\uXXXX, so a crafted file name cannot break a Markdown line or disguise its extension.

Known limitations
-----------------
Exclusions are fixed; there is no setting to change them. A folder named like an excluded folder
  (a source folder called build, for example) is skipped too. .gitignore rules apply only when
  asked for, with the limits listed in project/git.py. find_projects recognises Python, Node.js, and
  BCC projects by their marker files; a project with none of them has to be added by its own
  folder. A BCC project whose .bcc files are all in a subfolder is found at that subfolder.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from project.files import list_project

    listing = list_project(Path("/path/to/project"))
    print(len(listing.files))
    print("\\n".join(listing.tree))
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import os
import time
import unicodedata

from project.git import IgnoreRules
from project.parallel import Progress, check_cancelled, ordered_map
from version import OUTPUT_FILENAMES, SETTINGS_FILENAME

EXCLUDED_DIRS = frozenset({
    ".git", ".hg", ".svn", ".venv", "venv", "env", "__pycache__", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".tox", "node_modules", "build", "dist", ".idea", ".vscode", "updates",
    "PROJECT_CONTEXT_EXPORTS",
})
EXCLUDED_FILES = frozenset({
    *OUTPUT_FILENAMES, SETTINGS_FILENAME,
    ".env", ".env.local", ".env.development", ".env.production", ".env.test",
    ".netrc", "_netrc", ".npmrc", ".pypirc", ".pgpass", ".git-credentials", ".htpasswd",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "credentials.json", "client_secret.json", "secrets.json",
})
EXCLUDED_SUFFIXES = frozenset({".pem", ".key", ".crt", ".pfx", ".p12", ".ppk", ".kdbx", ".pyc", ".pyo"})
MAX_TREE_ENTRIES = 500
STRONG_MARKERS = frozenset({"version.py", "pyproject.toml", "setup.py", "setup.cfg", "package.json"})
PROJECT_MARKERS = STRONG_MARKERS | {"run.py", "main.py", "app.py", "__main__.py"}
BCC_MARKER = "*.bcc sources"
NOT_PROJECT_DIRS = frozenset({"tests", "test", "examples", "example", "samples", "sample", "fixtures", "docs", "doc",
                              "demo", "demos"})
MAX_DISCOVER_DEPTH = 12
MAX_DISCOVERED = 500


@dataclass(frozen=True)
class ProjectFiles:
    files: tuple[PurePosixPath, ...]   # every listed file, relative to the root, in tree order
    tree: tuple[str, ...]              # the drawn tree, root line first
    tree_truncated: bool
    skipped_links: int
    unreadable_folders: int
    gitignored: int = 0                # files and folders left out by .gitignore rules


def visible(name: str) -> str:
    """name with control and bidirectional characters written as \\uXXXX."""
    if name.isascii() and name.isprintable():
        return name
    return "".join(
        char if char.isprintable() and unicodedata.category(char) not in ("Cf", "Zl", "Zp") else f"\\u{ord(char):04x}"
        for char in name
    )


TEMPORARY_PREFIX = ".readmebuilder-"


def is_excluded_file(name: str) -> bool:
    lowered = name.lower()
    return (name in EXCLUDED_FILES or lowered.startswith(TEMPORARY_PREFIX)
            or any(lowered.endswith(suffix) for suffix in EXCLUDED_SUFFIXES))


def subfolders(folder: Path) -> list[Path]:
    """The folders directly inside folder that a scan would enter, sorted by name; hidden ones left out."""
    try:
        with os.scandir(folder) as iterator:
            entries = [entry for entry in iterator if not entry.name.startswith(".") and entry.name not in EXCLUDED_DIRS
                       and not entry.is_symlink() and entry.is_dir(follow_symlinks=False)]
    except OSError:
        return []
    return [Path(entry.path) for entry in sorted(entries, key=lambda entry: (entry.name.lower(), entry.name))]


def list_project(root: Path, gitignore: bool = False) -> ProjectFiles:
    """Walk root once: the files to describe, and the tree to draw; with gitignore, .gitignore rules apply."""
    files: list[PurePosixPath] = []
    tree = [f"{visible(root.name) or str(root)}/"]
    truncated = False
    counts = {"links": 0, "unreadable": 0, "ignored": 0}
    rules = IgnoreRules.for_project(root) if gitignore else None

    def children(folder: str, relative: PurePosixPath) -> list[os.DirEntry] | None:
        check_cancelled()       # a long walk stops at the next folder once the run is cancelled
        try:
            with os.scandir(folder) as iterator:
                entries = list(iterator)
        except OSError:
            counts["unreadable"] += 1
            return None
        if rules is not None:
            rules.add_folder(relative.parts, root)
        folders, plain = [], []
        for entry in entries:
            try:
                if entry.is_symlink():
                    counts["links"] += 1
                    continue
                is_dir = entry.is_dir(follow_symlinks=False)
                if is_dir and entry.name in EXCLUDED_DIRS:
                    continue
                if not is_dir and (not entry.is_file(follow_symlinks=False) or is_excluded_file(entry.name)):
                    continue
                if rules is not None and rules.ignored((relative / entry.name).parts, is_dir):
                    counts["ignored"] += 1
                    continue
                (folders if is_dir else plain).append(entry)
            except OSError:
                continue
        order = lambda entry: (entry.name.lower(), entry.name)
        return sorted(folders, key=order) + sorted(plain, key=order)

    top = children(str(root), PurePosixPath())
    stack: list[tuple[list[os.DirEntry], int, str, PurePosixPath]] = [(top or [], 0, "", PurePosixPath())]
    while stack:
        entries, index, prefix, relative = stack[-1]
        if index >= len(entries):
            stack.pop()
            continue
        stack[-1] = (entries, index + 1, prefix, relative)
        entry = entries[index]
        last = index == len(entries) - 1
        is_folder = entry.is_dir(follow_symlinks=False)
        path = relative / entry.name
        nested = None
        if is_folder:
            nested = children(entry.path, path)
        if len(tree) <= MAX_TREE_ENTRIES:
            label = visible(entry.name) + ("/" if is_folder else "") + (" (unreadable)" if is_folder and nested is None else "")
            tree.append(prefix + ("└── " if last else "├── ") + label)
        else:
            truncated = True
        if is_folder:
            stack.append((nested or [], 0, prefix + ("    " if last else "│   "), path))
        else:
            files.append(path)
    if truncated:
        tree.append(f"... (tree stops at {MAX_TREE_ENTRIES} entries; every file is still described)")
    return ProjectFiles(tuple(files), tuple(tree), truncated, counts["links"], counts["unreadable"], counts["ignored"])


@dataclass(frozen=True)
class FoundProject:
    path: Path
    markers: tuple[str, ...]     # the marker files (or "*.bcc sources") that make it a project, as named on disk
    inside: Path | None = None   # the project it sits in, for a nested project; None at the top level

    @property
    def why(self) -> str:
        return ", ".join(self.markers)


def project_markers(folder: Path) -> tuple[str, ...]:
    """The PROJECT_MARKERS folder directly holds, with "*.bcc sources" for BCC files; () when it is not a project."""
    try:
        with os.scandir(folder) as iterator:
            names = sorted(entry.name for entry in iterator if entry.is_file(follow_symlinks=False))
    except OSError:
        return ()
    found = tuple(name for name in names if name.lower() in PROJECT_MARKERS)
    if not found and any(name.lower().endswith(".bcc") for name in names):
        found = (BCC_MARKER,)
    return found


def is_project_folder(folder: Path) -> bool:
    """True when folder directly holds one of PROJECT_MARKERS or BCC sources."""
    return bool(project_markers(folder))


def _searched(folder: Path) -> list[Path]:
    """The subfolders a project search looks into: what a scan enters, less tests, examples, and documentation."""
    return [child for child in subfolders(folder) if child.name.lower() not in NOT_PROJECT_DIRS]


def find_projects(folder: Path, nested: bool = False, progress=None) -> list[FoundProject]:
    """Every project at or below folder, with the markers that make each one a project, sorted by path.

    folder is the area searched: it is returned when it is a project itself, and its subfolders are
    searched all the same, so a monorepo root with its own pyproject.toml does not hide the
    projects inside it. Below any project, folder included, only strong markers (STRONG_MARKERS)
    count, because run.py or main.py there is usually a helper script, not a project of its own.
    A project below another project the search found is returned only with nested=True, with
    inside naming the outer one; the projects directly in a searched folder that is itself a
    project are returned as top-level projects. Folders are read level by level on
    project/parallel.py threads; progress, when given, receives a Progress after each level.
    """
    folder = Path(folder)
    found: list[FoundProject] = []
    own = project_markers(folder)
    if own:
        found.append(FoundProject(folder, own))
    # (folder to search, the project found by the search that holds it, whether only strong markers count)
    level: list[tuple[Path, Path | None, bool]] = [(folder, None, bool(own))]
    started, searched = time.monotonic(), 1
    for _depth in range(MAX_DISCOVER_DEPTH):
        if not level or len(found) >= MAX_DISCOVERED:
            break
        children = ordered_map(lambda entry: [(child, entry[1], entry[2]) for child in _searched(entry[0])], level)
        entries = [entry for group in children for entry in group]
        markers = ordered_map(lambda entry: project_markers(entry[0]), entries)
        level = []
        for (child, owner, strong_only), marks in zip(entries, markers):
            if strong_only:
                marks = tuple(mark for mark in marks if mark.lower() in STRONG_MARKERS or mark == BCC_MARKER)
            if not marks:
                level.append((child, owner, strong_only))
                continue
            if len(found) < MAX_DISCOVERED and (owner is None or nested):
                found.append(FoundProject(child, marks, owner))
            level.append((child, owner or child, True))
        searched += len(entries)
        if progress is not None:     # how many folders have been looked at and how many projects found so far
            progress(Progress("Looking for projects", len(found), 0, (f"{searched} folders searched",), (),
                              time.monotonic() - started))
    return sorted(found, key=lambda project: (str(project.path).lower(), str(project.path)))


def found_row(base: Path, project: FoundProject) -> str:
    """One found project as a line: its path relative to base, then why it counts and the project it sits in."""
    def relative(path: Path) -> str:
        try:
            text = path.relative_to(base).as_posix()
        except ValueError:
            return str(path)
        return "." if text == "." else text
    where = f"; inside {relative(project.inside)}" if project.inside is not None else ""
    return f"{visible(relative(project.path))}   ({project.why}{where})"
