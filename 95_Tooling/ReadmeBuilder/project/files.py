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
  scanned) and project/git.py (IgnoreRules). Imported by project/scan.py (list_project,
  ProjectFiles), documents/write.py (TEMPORARY_PREFIX), documents/manifest.py (EXCLUDED_DIRS,
  EXCLUDED_FILES, EXCLUDED_SUFFIXES, recorded in the manifest), documents/analysis.py,
  documents/readme.py, documents/folders.py, and documents/collection.py (visible, for names
  written into Markdown), cli.py (discover_projects, for --discover), gui/window.py (subfolders
  and discover_projects), and tests/test_files.py and tests/test_git.py.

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
discover_projects(folder) returns every project at or below folder: a folder directly holding
  one of PROJECT_MARKERS (version.py, pyproject.toml, package.json, setup.py, run.py, main.py,
  app.py) is a project, and its own subfolders are not searched further. folder itself is
  returned alone when it is a project. The search follows subfolders' rules, goes at most
  MAX_DISCOVER_DEPTH (12) levels down, stops at MAX_DISCOVERED (500) projects, and returns them
  sorted by path.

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
  asked for, with the limits listed in project/git.py. discover_projects recognises Python and
  Node.js projects by their marker files; a project with none of them, such as a folder of BCC
  sources, is not discovered and has to be given by its own folder.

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
import unicodedata

from project.git import IgnoreRules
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
PROJECT_MARKERS = frozenset({"version.py", "pyproject.toml", "package.json", "setup.py", "run.py", "main.py", "app.py"})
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


def is_project_folder(folder: Path) -> bool:
    """True when folder directly holds one of PROJECT_MARKERS."""
    try:
        with os.scandir(folder) as iterator:
            names = {entry.name.lower() for entry in iterator if entry.is_file(follow_symlinks=False)}
    except OSError:
        return False
    return bool(names & PROJECT_MARKERS)


def discover_projects(folder: Path) -> list[Path]:
    """Every project at or below folder: a project's own subfolders are not searched for more projects."""
    folder = Path(folder)
    if is_project_folder(folder):
        return [folder]
    found: list[Path] = []
    queue = [(folder, 0)]
    while queue and len(found) < MAX_DISCOVERED:
        current, depth = queue.pop(0)
        for child in subfolders(current):
            if len(found) >= MAX_DISCOVERED:
                break
            if is_project_folder(child):
                found.append(child)
            elif depth + 1 < MAX_DISCOVER_DEPTH:
                queue.append((child, depth + 1))
    return sorted(found, key=lambda path: str(path).lower())
