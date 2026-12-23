"""
File: tests/test_files.py

Purpose
-------
Verify which files a scan describes and how the tree is drawn (project/files.py): excluded
  folders are never entered, secret, output, and temporary files are never listed, symbolic links
  are neither listed nor followed, entries are ordered folders first, the tree stops at its limit
  while every file is still listed, names with control characters are escaped, an unreadable
  folder is marked, folders deeper than Python's recursion limit are walked, and subfolders
  lists the project folders inside a folder without hidden or excluded ones, and
  find_projects finds projects by their marker files: run.py or main.py below a project is a
  helper, not a project; a monorepo root that is a project still has its projects found; tests and
  docs folders are never searched; BCC folders count; and nested projects come only when asked
  for, each naming the project it sits in.

Communication / relationships
-----------------------------
Imports tests/support.py and project/files.py. Run by unittest discovery, or by pytest when it
  is installed.

Settings / parameters
---------------------
Every test works in its own temporary project (support.ProjectCase).

Edge cases
----------
The deep-folder test builds 1,100 nested one-letter folders, more than the default recursion
  limit of 1,000.

Known limitations
-----------------
The symbolic-link and unreadable-folder tests skip where links cannot be created or permissions
  are not enforced (Windows without developer mode, or running as root).

Examples
--------
From the folder containing run.py:

    python -m unittest discover -s tests -p test_files.py -v
"""

from pathlib import PurePosixPath
from unittest import mock
import os
import sys
import unittest

from support import ProjectCase

from project import files as files_module
from project.files import list_project, subfolders, visible


class ListingTests(ProjectCase):
    def test_excluded_folders_and_files_are_not_listed(self):
        self.write({
            "app.py": "x = 1\n", "src/core.py": "y = 2\n", ".git/config": "x", "node_modules/a/index.js": "",
            "__pycache__/app.cpython-312.pyc": "", "PROJECT_CONTEXT_EXPORTS/old/PROJECT_CONTEXT.md": "",
            ".env": "SECRET=1", "id_rsa": "key", "server.PEM": "key", "README_DRAFT.md": "old draft",
            "README_ANALYSIS.md": "", "README_BUILDER_MANIFEST.json": "{}", ".readmebuilder-abc.tmp": "half",
        })
        listing = list_project(self.root)
        self.assertEqual(listing.files, (PurePosixPath("src/core.py"), PurePosixPath("app.py")))
        self.assertNotIn(".git", "\n".join(listing.tree))

    def test_subfolders_are_the_projects_a_scan_would_enter(self):
        self.write({"tool_b/run.py": "", "Tool_a/run.py": "", ".hidden/x.py": "", "__pycache__/x.pyc": "", "notes.txt": ""})
        self.assertEqual([path.name for path in subfolders(self.root)], ["Tool_a", "tool_b"])
        self.assertEqual(subfolders(self.root / "missing"), [])

    def test_discover_finds_projects_without_entering_them(self):
        from project.files import find_projects
        discover_projects = lambda folder: [found.path for found in find_projects(folder)]
        self.write({"tools/a/run.py": "", "tools/a/sub/main.py": "", "tools/b/version.py": "", "tools/deep/x/y/pyproject.toml": "",
                    "docs/readme.txt": "", "node_modules/c/package.json": "", ".hidden/d/run.py": ""})
        found = [path.relative_to(self.root).as_posix() for path in discover_projects(self.root)]
        self.assertEqual(found, ["tools/a", "tools/b", "tools/deep/x/y"])
        self.assertEqual(discover_projects(self.root / "tools" / "a"), [self.root / "tools" / "a"])

    def test_find_projects_in_a_monorepo(self):
        from project.files import find_projects, found_row
        self.write({"pyproject.toml": "", "apps/a/run.py": "", "apps/a/plugin/pyproject.toml": "", "apps/a/tools/main.py": "",
                    "apps/b/version.py": "", "lang/x.bcc": "", "tests/fixture/run.py": "", "docs/demo/app.py": "",
                    "shared/data.csv": ""})
        relative = lambda found: [(p.path.relative_to(self.root).as_posix(), p.why) for p in found]
        self.assertEqual(relative(find_projects(self.root)),
                         [(".", "pyproject.toml"), ("apps/a/plugin", "pyproject.toml"), ("apps/b", "version.py"),
                          ("lang", "*.bcc sources")],
                         "a project root does not hide the projects in it; below a project run.py alone is a helper")
        (self.root / "pyproject.toml").unlink()
        top = find_projects(self.root)
        self.assertEqual(relative(top), [("apps/a", "run.py"), ("apps/b", "version.py"), ("lang", "*.bcc sources")],
                         "tests, docs, and folders with no marker are not projects")
        nested = find_projects(self.root, nested=True)
        self.assertEqual([p.path.relative_to(self.root).as_posix() for p in nested],
                         ["apps/a", "apps/a/plugin", "apps/b", "lang"], "a helper main.py is never a project")
        self.assertEqual(found_row(self.root, nested[1]), "apps/a/plugin   (pyproject.toml; inside apps/a)")

    def test_tree_lists_folders_first_and_draws_branches(self):
        self.write({"b.py": "", "A.md": "", "zeta/x.py": "", "Alpha/y.py": ""})
        self.assertEqual(list_project(self.root).tree, (
            "sample_project/", "├── Alpha/", "│   └── y.py", "├── zeta/",
            "│   └── x.py", "├── A.md", "└── b.py",
        ))

    def test_tree_stops_at_its_limit_but_every_file_is_listed(self):
        self.write({f"f{index:02}.py": "" for index in range(30)})
        with mock.patch.object(files_module, "MAX_TREE_ENTRIES", 10):
            listing = list_project(self.root)
        self.assertEqual(len(listing.files), 30)
        self.assertTrue(listing.tree_truncated)
        self.assertEqual(len(listing.tree), 12)
        self.assertIn("tree stops at 10 entries", listing.tree[-1])

    def test_symbolic_links_are_neither_listed_nor_followed(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "secret.py").write_text("x", encoding="utf-8")
        self.write({"app.py": ""})
        try:
            os.symlink(outside, self.root / "linked", target_is_directory=True)
            os.symlink(outside / "secret.py", self.root / "linked.py")
        except (OSError, NotImplementedError):
            self.skipTest("symbolic links cannot be created here")
        listing = list_project(self.root)
        self.assertEqual(listing.files, (PurePosixPath("app.py"),))
        self.assertEqual(listing.skipped_links, 2)

    def test_control_and_bidirectional_characters_are_escaped(self):
        self.assertEqual(visible("plain.py"), "plain.py")
        self.assertEqual(visible("evil\u202etxt.py"), "evil\\u202etxt.py")
        self.assertEqual(visible("two\nlines.py"), "two\\u000alines.py")
        if sys.platform != "win32":
            self.write({"bell\x07.py": ""})
            self.assertIn("bell\\u0007.py", list_project(self.root).tree[-1])

    def test_an_unreadable_folder_is_marked_and_the_walk_continues(self):
        self.write({"locked/a.py": "", "open.py": ""})
        os.chmod(self.root / "locked", 0)
        self.addCleanup(os.chmod, self.root / "locked", 0o755)
        if os.access(self.root / "locked", os.R_OK):
            self.skipTest("permissions are not enforced here")
        listing = list_project(self.root)
        self.assertIn("├── locked/ (unreadable)", listing.tree)
        self.assertEqual(listing.files, (PurePosixPath("open.py"),))
        self.assertEqual(listing.unreadable_folders, 1)

    def test_folders_deeper_than_the_recursion_limit_are_walked(self):
        depth = sys.getrecursionlimit() + 100
        folder = self.root
        chain = []

        def remove_chain():
            # shutil.rmtree holds one open handle per level and runs out of them at this depth.
            for path in reversed(chain):
                for child in path.iterdir():
                    if not child.is_dir():
                        child.unlink()
                path.rmdir()

        self.addCleanup(remove_chain)
        try:
            for _ in range(depth):
                folder = folder / "d"
                os.mkdir(folder)
                chain.append(folder)
            (folder / "deep.py").write_text("x = 1\n", encoding="utf-8")
        except OSError:
            self.skipTest("the file system refuses paths this long")
        listing = list_project(self.root)
        self.assertEqual(listing.files, (PurePosixPath(*(["d"] * depth), "deep.py"),))


if __name__ == "__main__":
    unittest.main()
