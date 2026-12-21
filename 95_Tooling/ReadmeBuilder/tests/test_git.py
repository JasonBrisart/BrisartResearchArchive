"""
File: tests/test_git.py

Purpose
-------
Verify project/git.py and the optional .gitignore filter in project/files.py: each pattern rule
  of gitignore(5) that project/git.py implements (anchoring, names at any depth, folders only,
  *, ?, character classes, **, negation, escapes, comments), nested .gitignore files applying
  only below their folder, rules from the repository root and .git/info/exclude reaching a
  project inside the repository, the filter being off unless asked for, and repository_root.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase), project/git.py (IgnoreRules, parse_rule,
  repository_root), and project/files.py (list_project). Run by unittest discovery, or by pytest
  when it is installed.

Settings / parameters
---------------------
Every test works in its own temporary project (support.ProjectCase). matches(rules, path,
  is_dir) applies a rule text written at the project root to one path.

Edge cases
----------
A file inside an ignored folder stays out even when a later rule re-includes it, as in Git.

Known limitations
-----------------
Git itself is not run, so the expected answers are written from gitignore(5), not compared with
  git check-ignore.

Examples
--------
From the folder containing run.py:
    python -m unittest discover -s tests -p test_git.py -v
"""

from pathlib import PurePosixPath
import unittest

from support import ProjectCase

from project.files import list_project
from project.git import IgnoreRules, parse_rule, repository_root


def matches(text, path, is_dir=False):
    rules = IgnoreRules()
    rules.add_text(text, ())
    return rules.ignored(tuple(path.split("/")), is_dir)


class PatternTests(unittest.TestCase):
    def test_pattern_rules(self):
        cases = (
            ("*.log", "a/b/x.log", False, True), ("/build", "build", True, True), ("/build", "src/build", True, False),
            ("build/", "build", True, True), ("build/", "build", False, False), ("doc/*.txt", "doc/a.txt", False, True),
            ("doc/*.txt", "doc/x/a.txt", False, False), ("**/cache", "a/b/cache", True, True), ("**/cache", "cache", True, True),
            ("out/**", "out/x/y.txt", False, True), ("a/**/b", "a/b", False, True), ("a/**/b", "a/x/y/b", False, True),
            ("file?.txt", "file1.txt", False, True), ("file?.txt", "file/.txt", False, False),
            ("[!a]b", "cb", False, True), ("[!a]b", "ab", False, False), ("[0-9].dat", "7.dat", False, True),
            ("\\#notes", "#notes", False, True), ("\\!bang", "!bang", False, True), ("name\\ ", "name ", False, True),
            ("*.log\n!keep.log", "keep.log", False, False), ("*.log\n!keep.log", "drop.log", False, True),
        )
        for text, path, is_dir, wanted in cases:
            with self.subTest(pattern=text, path=path):
                self.assertEqual(matches(text, path, is_dir), wanted)

    def test_comments_blanks_and_bad_classes(self):
        self.assertIsNone(parse_rule("# comment", ()))
        self.assertIsNone(parse_rule("   ", ()))
        self.assertTrue(matches("[abc", "[abc"), "an unterminated class is literal text")


class WalkTests(ProjectCase):
    def test_filter_is_off_unless_asked_and_nested_rules_stay_in_their_folder(self):
        self.write({".gitignore": "*.tmp\n/secret/\n", "a.py": "", "b.tmp": "", "secret/key.py": "",
                    "lib/.gitignore": "generated/\n!keep.tmp\n", "lib/generated/x.py": "", "lib/keep.tmp": "",
                    "lib/drop.tmp": "", "other/generated/y.py": ""})
        self.assertIn(PurePosixPath("b.tmp"), list_project(self.root).files)
        listing = list_project(self.root, gitignore=True)
        names = {path.as_posix() for path in listing.files}
        self.assertEqual(names, {".gitignore", "a.py", "lib/.gitignore", "lib/keep.tmp", "other/generated/y.py"})
        self.assertEqual(listing.gitignored, 4, "b.tmp, secret/, lib/generated/, lib/drop.tmp")

    def test_rules_from_the_repository_reach_a_project_inside_it(self):
        repository = self.base / "archive"
        project = repository / "tools" / "notes"
        (project / "cache").mkdir(parents=True)
        (repository / ".git" / "info").mkdir(parents=True)
        (repository / ".gitignore").write_text("cache/\n/tools/notes/local.txt\n", encoding="utf-8")
        (repository / ".git" / "info" / "exclude").write_text("*.bak\n", encoding="utf-8")
        for name in ("run.py", "local.txt", "old.bak", "cache/x.py"):
            (project / name).write_text("", encoding="utf-8")
        self.assertEqual(repository_root(project), repository)
        self.assertEqual([path.as_posix() for path in list_project(project, gitignore=True).files], ["run.py"])

    def test_an_ignored_folder_cannot_be_reincluded(self):
        self.write({".gitignore": "logs/\n!logs/keep.txt\n", "logs/keep.txt": "", "a.py": ""})
        self.assertEqual([path.as_posix() for path in list_project(self.root, gitignore=True).files], [".gitignore", "a.py"])


if __name__ == "__main__":
    unittest.main()
