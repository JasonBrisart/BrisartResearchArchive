"""
File: project/git.py

Purpose
-------
Answer the two questions ReadmeBuilder asks about Git without running Git: which folder at or
  above a project is the repository root, and which files the project's .gitignore rules leave
  out. The answers come from reading .git and the ignore files as text, so a scan works offline,
  on machines without Git, and on copies of a repository.

Communication / relationships
-----------------------------
Imports nothing from the application. Imported by project/files.py (IgnoreRules, for the
  optional .gitignore filter during the walk) and project/scan.py (repository_root, for a
  license inherited from the repository root). tests/test_git.py exercises it directly and
  through list_project.

Settings / parameters
---------------------
repository_root(root) is the nearest folder at or above root that holds .git (a folder, or a
  file for a worktree), at most MAX_PARENT_LEVELS (64) levels up, else None.
IgnoreRules.for_project(root) starts the rules a walk of root applies: every .gitignore in the
  folders from the repository root down to (not including) root, then .git/info/exclude, each
  applied as Git applies it, relative to the folder that holds it. add_folder(relative, text)
  adds the .gitignore of a folder inside the project as the walk reaches it; ignored(parts,
  is_dir) answers for one path given as its parts relative to root. MAX_IGNORE_BYTES (256 KB)
  caps each ignore file read.
Pattern rules follow gitignore(5): blank lines and lines starting with # are skipped; \\# and
  \\! escape a leading # or !; trailing spaces are dropped unless escaped; a leading ! re-includes;
  a trailing / matches folders only; a pattern with a / before its end is anchored to its
  file's folder, otherwise it matches a name at any depth; * and ? never match /; [...] is a
  character class ([!...] negated); a leading **/ matches in any folder, a trailing /** matches
  everything inside, and /**/ matches zero or more folders. The last matching rule wins.

Edge cases
----------
A file inside an ignored folder cannot be re-included, because the walk never enters that
  folder, which is also Git's rule. A pattern that cannot be compiled (an unterminated
  character class, for example) is treated as literal text instead of stopping the scan. An
  unreadable or oversized ignore file adds no rules.

Known limitations
-----------------
The global excludes file (core.excludesFile) and the repository's index are not read, so a
  file Git tracks despite a matching rule is still left out here. Case-insensitive matching
  (core.ignoreCase) is not applied.

Examples
--------
From the folder containing run.py:
    from pathlib import Path
    from project.git import IgnoreRules, repository_root
    print(repository_root(Path(".")))
    rules = IgnoreRules.for_project(Path("."))
    print(rules.ignored(("build", "out.txt"), False))
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import re

MAX_PARENT_LEVELS = 64
MAX_IGNORE_BYTES = 256_000


def repository_root(root: Path) -> Path | None:
    """The nearest folder at or above root that holds .git (a folder, or a file for a worktree), or None."""
    folder = Path(root)
    for _ in range(MAX_PARENT_LEVELS):
        if (folder / ".git").exists():
            return folder
        if folder.parent == folder:
            return None
        folder = folder.parent
    return None


@dataclass(frozen=True)
class Rule:
    base: tuple[str, ...]        # the folder holding the rule, relative to the project root ("..", parts above it)
    pattern: re.Pattern
    negate: bool
    folders_only: bool


def _class(pattern: str, start: int) -> tuple[str, int] | None:
    end = start + 1
    if end < len(pattern) and pattern[end] in "!^":
        end += 1
    if end < len(pattern) and pattern[end] == "]":
        end += 1
    while end < len(pattern) and pattern[end] != "]":
        end += 1
    if end >= len(pattern):
        return None
    body = pattern[start + 1:end]
    if body[:1] in "!^":
        body = "^" + body[1:]
    return "[" + body.replace("\\", "\\\\").replace("/", "") + "]", end + 1


def _translate(pattern: str) -> str:
    out, index = [], 0
    while index < len(pattern):
        if pattern.startswith("**/", index) and (index == 0 or pattern[index - 1] == "/"):
            out.append("(?:.*/)?")
            index += 3
        elif pattern.startswith("**", index) and index + 2 == len(pattern) and (index == 0 or pattern[index - 1] == "/"):
            out.append(".*")
            index += 2
        elif pattern[index] == "*":
            out.append("[^/]*")
            index += 1
        elif pattern[index] == "?":
            out.append("[^/]")
            index += 1
        elif pattern[index] == "[" and _class(pattern, index):
            text, index = _class(pattern, index)
            out.append(text)
        elif pattern[index] == "\\" and index + 1 < len(pattern):
            out.append(re.escape(pattern[index + 1]))
            index += 2
        else:
            out.append(re.escape(pattern[index]))
            index += 1
    return "".join(out)


def parse_rule(line: str, base: tuple[str, ...]) -> Rule | None:
    """One gitignore line as a Rule, or None for a blank line or comment."""
    text = line.rstrip("\n\r")
    while text.endswith(" ") and not text.endswith("\\ "):
        text = text[:-1]
    if not text or text.startswith("#"):
        return None
    negate = text.startswith("!")
    if negate:
        text = text[1:]
    elif text.startswith(("\\#", "\\!")):
        text = text[1:]
    folders_only = text.endswith("/")
    text = text.rstrip("/")
    if not text:
        return None
    anchored = "/" in text
    text = text.lstrip("/")
    body = _translate(text)
    try:
        compiled = re.compile(("" if anchored else "(?:.*/)?") + body + r"\Z", re.S)
    except re.error:
        compiled = re.compile(("" if anchored else "(?:.*/)?") + re.escape(text) + r"\Z", re.S)
    return Rule(base, compiled, negate, folders_only)


def _read(path: Path) -> str:
    try:
        if path.stat().st_size > MAX_IGNORE_BYTES:
            return ""
        return path.read_bytes().decode("utf-8-sig", errors="replace")
    except OSError:
        return ""


class IgnoreRules:
    """The .gitignore rules that apply to one project, added folder by folder as a walk reaches them."""

    def __init__(self, prefix: tuple[str, ...] = ()) -> None:
        self.rules: list[Rule] = []
        self.prefix = prefix      # folder names from the repository root down to the project

    @classmethod
    def for_project(cls, root: Path) -> "IgnoreRules":
        root = Path(root).resolve()
        repository = repository_root(root)
        above = root.relative_to(repository.resolve()).parts if repository is not None else ()
        rules = cls(above)
        if repository is not None and repository != root:
            for depth in range(len(above)):
                base = ("..",) * (len(above) - depth)
                rules.add_text(_read(repository.joinpath(*above[:depth], ".gitignore")), base)
        if repository is not None:
            level = len(above)
            rules.add_text(_read(repository / ".git" / "info" / "exclude"), ("..",) * level)
        return rules

    def add_text(self, text: str, base: tuple[str, ...]) -> None:
        for line in text.splitlines():
            rule = parse_rule(line, base)
            if rule is not None:
                self.rules.append(rule)

    def add_folder(self, folder: tuple[str, ...], root: Path) -> None:
        """Read root/folder/.gitignore, if it exists, as rules for that folder."""
        self.add_text(_read(Path(root).joinpath(*folder, ".gitignore")), folder)

    def ignored(self, parts: tuple[str, ...], is_dir: bool) -> bool:
        result = False
        for rule in self.rules:
            ups = sum(1 for part in rule.base if part == "..")
            if ups:
                if len(self.prefix) < ups:
                    continue
                relative = self.prefix[len(self.prefix) - ups:] + parts
            else:
                if parts[:len(rule.base)] != rule.base or len(parts) == len(rule.base):
                    continue
                relative = parts[len(rule.base):]
            if rule.folders_only and not is_dir:
                continue
            if rule.pattern.match("/".join(relative)):
                result = not rule.negate
        return result
