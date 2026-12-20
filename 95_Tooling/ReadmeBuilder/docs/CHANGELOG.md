# ReadmeBuilder Changelog

## [2.1.0] - 2026-12-20 - Standard README layout, folder drafts, and README checks

ReadmeBuilder 2.1.0 turns the draft into a standard README. Every project draft now has the same twelve sections in the same order: Overview, Features, Requirements, Installation, Usage, Configuration, Project Structure, Testing, Known Limitations, Version History, Author, and License. Each section is filled from what the project's files already say: the name, version, and author constants; the module headers' Purpose, Examples, and Known limitations sections; the argparse options and their help text; the environment variables read; the required Python version; the test suite; and the changelog. A section the scan cannot fill is marked `> **To do:**` with a note on what belongs there. A fact that is genuinely absent, such as having no tests, is stated instead of marked.

Two capabilities are new. `--folders` (or the matching check box in the window) writes a `README_DRAFT.md` into every folder. Each folder draft describes only that folder: its contents, what its code uses, what uses it, and which tests exercise it. Every run also checks the README.md files the project already has, and reports missing standard sections, paths that no longer exist, version numbers that differ from the current version, and To do markers left unfilled. The layout and the check rules are documented in `docs/README_STANDARD.md`.

Output file names, the command-line arguments from 2.0.0, and every manifest key from 2.0.0 are unchanged; the manifest only gains keys. The draft no longer describes itself as GitHub-facing or assumes a hosting service, and nothing is fetched or run from the scanned project. Python 3.10 remains the minimum. On 3.10, pyproject.toml counts as an install file but its fields are not read, because `tomllib` arrived in 3.11. This release adds no configuration file and no network access.

### Added

- `project/metadata.py`: `read_metadata` and `ProjectMetadata`, covering the project's own name, version, author, and description, from identity constants (with a root `version.py` first), then `pyproject.toml`, then `package.json`; the name can also come from the existing README's title. It also finds the required Python version, the install file, the test command (`python -m pytest` when any test imports pytest, otherwise `python -m unittest discover -s tests`), the changelog in the root or `docs/` with its latest entry, the existing README's opening paragraph, and npm scripts. Each fact records its source in `sources`.
- `documents/folders.py`: `folder_readmes`, which writes one draft per folder with Contents, How It Connects, and Tests sections. Connections are read from import statements and matched to the project's own `.py` files by dotted name. `file_summary` and `folder_summary` are shared with the project draft's structure table.
- `documents/check.py`: `check_readmes` and `ReadmeCheck`, which check every README.md for missing sections (root README only, with accepted alternative headings), code-span and link paths that do not exist, `v1.2.3` and `version 1.2.3` mentions that differ from the current version, and leftover To do markers. Fenced code, URLs, placeholders, options, and paths outside the project are ignored.
- `project/python_code.py`: each `ModuleInfo` now carries `sections` (every header section with its line breaks and indentation), `options` (`Option` objects from literal `add_argument` calls, with help text), `env_vars`, `python_requires`, `identity`, `test_count`, `imported_modules` (dotted names), `uses_pytest`, and `uses_unittest`. New helpers: `statements`, `paragraphs`, `as_paragraph`, and `first_sentence`.
- `documents/markdown.py`: `table` (pipe-escaped cells), `todo` and `TODO_MARKER`, and `section_blocks`, which turns a header's Examples section into prose and fenced code labelled `bash` or `python`.
- `cli.py`: the `--folders` option, and help text for `--version`. `gui/window.py`: an **Also write a README draft for every folder** check box.
- `README_ANALYSIS.md`: Project Facts (each fact with its source), README Draft (the sections still marked To do and the folder drafts written), README Check (one subsection per README.md), and Command-Line Options sections, plus environment variables and per-module test counts.
- `README_BUILDER_MANIFEST.json`: new keys `description_source`, `metadata`, `readme_draft`, `readme_check`, and `folder_drafts`, plus `options`, `env_vars`, and each module's `test_count` under `python_analysis`.
- `docs/README_STANDARD.md`: the standard layout, the folder layout, the To do convention, and the check rules, written for anyone who writes a README by hand.
- Tests: 45 tests, up from 30. `tests/test_metadata.py` is new (6 tests), `tests/test_python_code.py` has 14 (up from 11), `tests/test_documents.py` 13 (up from 8), `tests/test_cli.py` 5 (up from 4), and `tests/test_files.py` 7 (unchanged). The self-description test now runs with folder drafts and checks the name, version, and To do sections that ReadmeBuilder reports for itself.

### Changed

- `documents/readme.py`: `build_readme` returns `DraftReadme` (the text and the To do sections) and writes the twelve standard sections listed in `README_SECTIONS`. Requirements gives the detected Python version (such as Python 3.10 or newer) instead of always saying Python 3. Usage adds the options table and the entry point's examples. Project Structure adds a table of root files and top-level folders above the tree. Testing gives the command and the test count. Features counts test functions instead of test files.
- `project/scan.py`: `ProjectScan` holds `metadata`. The project name prefers the project's own name over the folder name. The description now comes first from the existing README.md's opening paragraph, then from the package description, then from the entry point's Purpose; `description_and_source` reports which.
- `project/python_code.py`: `describe_docstring` returns `(summary, purpose, sections)`. A summary may end with a colon without gaining a period.
- `documents/build.py`: `create_readme_draft(root, output_dir=None, folders=False)` returns every path written: the three main files first, then the folder drafts. With `--output-dir`, folder drafts recreate the project's layout under the output folder, so the project itself is not touched. The existing README files are checked before anything is written.
- `documents/analysis.py` and `documents/manifest.py`: take the draft, the check results, and the folder-draft paths along with the scan.
- `run.py`: its Purpose, Known limitations, and Examples now describe the product, because the draft's Overview, Known Limitations, and Usage sections are taken from the entry point.
- The draft's opening comment says to fill in every To do and then save the draft as README.md.

### Fixed

- `documents/manifest.py`: the module documentation said `repository_name` and `repository_url` were no longer written, but 2.0.0 writes them. The documentation now says what they are: where ReadmeBuilder itself is kept, shown only in the manifest.
- `documents/readme.py`: the module documentation described the draft as GitHub-facing and said GitHub hides its opening comment. It now describes a README for any destination.

### Removed

- The `features` and `requirements` functions in `documents/readme.py`, replaced by the section builders behind `build_readme`.
- The sentence "Run from the project folder; ..." under Usage, replaced by the run command, the window note, the options table, and the examples.
- The 1.0.0 comparisons in the documentation of `cli.py` and `gui/window.py`. The changelog keeps that history.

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
