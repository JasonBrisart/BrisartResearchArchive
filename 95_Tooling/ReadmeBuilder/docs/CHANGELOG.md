# ReadmeBuilder Changelog

## [2.0.0] - 2026-12-19 - Rebuilt around one scan and the Python syntax tree

ReadmeBuilder 2.0.0 is a rebuild of 1.0.0. It still writes the same three files under the same names, `README_DRAFT.md`, `README_ANALYSIS.md`, and `README_BUILDER_MANIFEST.json`, into the project folder, and it still never changes a project's own `README.md`. Everything behind those files was rewritten: the project is scanned once instead of once per document, every Python signal now comes from the syntax tree rather than from searching the text, and each file is written atomically.

The visible effect is a more accurate draft. Version 1.0.0 reported its own `analysis.py` as the project's entry point because that file contains the words `sys.argv`, `tkinter`, and `__main__` in strings. Version 2.0.0 reports `readme_builder.py` for the same project, and takes the README description from the entry point's own module documentation instead of generic wording.

The source layout changed from six flat modules to `run.py`, `cli.py`, and `version.py` at the root, with `project/` for scanning and Python analysis, `documents/` for the three generated files, `gui/` for the window, and `tests/` for the test suite. Start the tool with `python run.py` instead of `python readme_builder.py`. The command line and the window behave as before: a folder argument writes the files, and no argument opens the window.

The manifest format changed. The top-level keys from 1.0.0 remain, but the `traits` object and the `python_analysis` object use new keys, listed under Changed. Tools that read those two objects from 1.0.0 manifests need updating. Python 3.10 or newer is now required. This release adds no configurable settings, no new output files, and no network access.

### Added

- `cli.py`: `--output-dir DIR` writes the three files to another existing folder instead of the project folder; `--version` prints `ReadmeBuilder v2.0.0`; `--help` lists the options.
- `gui/window.py`: an **Open Output Folder** button after a successful build, and text that rewraps when the window is resized.
- `README_BUILDER_MANIFEST.json`: new top-level keys `affiliation`, `entry_point`, `description`, and `skipped` (symbolic links, unreadable folders, and whether the tree was truncated). `python_analysis.modules_not_analyzed` counts Python files beyond the 400-file analysis limit.
- `README_ANALYSIS.md`: a **Not Analyzed** section listing each Python file that was too large, unreadable, unparsable, or nested too deeply, with the reason.
- `README_DRAFT.md`: a `python run.py --help` hint when the entry point has a command line, and a License section that names the license file or says that none was found.
- Tests: 30 tests in `tests/test_files.py`, `tests/test_python_code.py`, `tests/test_documents.py`, and `tests/test_cli.py`, covering the scanner, the syntax-tree analysis, all three documents, atomic writes, and the command line run as a separate process. One test runs ReadmeBuilder on its own folder and checks that it reports `run.py` as the entry point, a window, a command line, and no third-party imports.

### Changed

- `project/python_code.py`: classes, functions, imports, `if __name__ == "__main__":` blocks (in either operand order), `sys.argv`, `argparse`, and `tkinter` are read from the syntax tree. Words in strings and comments no longer count. Only top-level classes and functions are listed, now including `async def` functions.
- `project/python_code.py`: entry points exclude test files and are ranked by main block, conventional name (`run.py`, `main.py`, `app.py`, and similar), and folder depth. A main block alone no longer makes a project count as having a command line; that requires `argparse` or `sys.argv`.
- `project/python_code.py`: standard-library imports are recognized with Python's own `sys.stdlib_module_names` instead of the approximate list `PYTHON_STDLIB_APPROX`. Relative imports and the project's own modules are counted as internal.
- `project/python_code.py`: module summaries come from the Purpose section of six-section headers, or the first paragraph of other docstrings. A Purpose shorter than five words falls back to the first substantive paragraph outside the other header sections.
- `project/scan.py`: one `ProjectScan` is built per run and shared by all three documents. Version 1.0.0 repeated the analysis for each document.
- `project/files.py`: the walk uses an explicit stack instead of recursion and does not follow symbolic links; a test walks 1,100 nested folders. Unreadable folders are marked in the tree and counted in the manifest's `skipped` object.
- `project/files.py`: exclusions now also cover `.hg`, `.svn`, `.ruff_cache`, `.tox`, and `PROJECT_CONTEXT_EXPORTS` folders; `.netrc`, `_netrc`, `.npmrc`, `.pypirc`, `.pgpass`, `.git-credentials`, and `.htpasswd` files; and `.ppk`, `.kdbx`, `.pyc`, and `.pyo` files. Exclusions from 1.0.0 are unchanged.
- `documents/markdown.py`: code spans and code fences are made longer than any run of backticks in the text, so a file name containing backticks can no longer break the project tree in `README_DRAFT.md`.
- `documents/build.py`: each file is written to a hidden `.readmebuilder-*.tmp` file in the same folder and moved into place with `os.replace`, so an interrupted write never leaves half a file. All three documents are built before the first one is written, so a failed scan writes nothing. The three replacements are still sequential, so a write failure can leave earlier files from the same run updated.
- `gui/window.py`: the build runs on a background thread, so the window stays responsive while a large project is scanned. Errors are shown in the window and a dialog.
- The `created` timestamp is local time on a 12-hour clock with the zone name, such as `2026-12-19 08:06:11 PM EST`. On Windows the zone usually appears as its full name, such as `Eastern Standard Time`.
- Manifest `traits`: `has_window`, `has_command_line`, `has_readme`, `has_requirements_file`, `has_pyproject`, `has_package_json`, `license_file`, `version_file`, and `project_type`. The 1.0.0 keys `uses_python`, `uses_json`, `uses_csv`, `uses_markdown`, `uses_web_files`, `has_gui_signals`, `has_cli_signals`, and `has_license` are no longer written; `extension_counts` carries the file-type information.
- Manifest `python_analysis`: `modules_analyzed`, `modules_not_analyzed`, `standard_library_imports`, `internal_imports`, `possible_external_imports`, `entry_points`, and `modules`. Each module records `path`, `summary`, `classes`, `functions`, `has_main_block`, `uses_argparse`, `uses_sys_argv`, `uses_tkinter`, and `error`. The 1.0.0 keys `python_files_scanned`, `all_imports`, `entrypoints`, `module_summaries`, and the project-wide `uses_*` and `has_main_guard` flags are no longer written.

### Fixed

- The entry point was chosen by searching source text, so a file that mentions `__main__` or `sys.argv` in a string could be reported as the entry point. In ReadmeBuilder's own folder, 1.0.0 reported `analysis.py`.
- A missing project folder, or a file given in place of one, printed a Python traceback on the command line. It now prints `Error: ...` to standard error and exits with code 1.
- The window froze while a build ran because the scan ran on the window's own thread.
- A file name containing backticks could close the Markdown fence around the project tree early.

### Removed

- `readme_builder.py`, `constants.py`, `filesystem.py`, `analysis.py`, `generators.py`, and `gui.py`. Their responsibilities moved to `run.py`, `cli.py`, `version.py`, `project/`, `documents/`, and `gui/window.py`.
- `tests/test_project_scan_boundaries.py`, replaced by the four test files listed under Added.
- `PYTHON_STDLIB_APPROX`, replaced by `sys.stdlib_module_names`.
