# tests/

The automated test suite. Every test builds its own small project in a temporary folder, runs ReadmeBuilder's code against it, and removes it afterwards, so the suite never depends on or changes files outside that folder. It uses only the standard library's `unittest`.

## Contents

| Path | What it is |
|---|---|
| `support.py` | Shared setup: puts the folder containing `run.py` on `sys.path` and provides `ProjectCase`, which gives each test a temporary project and a `write` helper. |
| `test_cli.py` | 10 tests that start `run.py` as a separate process: written files, `--output-dir`, `--folders`, several folders into one collection, `--standard`, `--preview` with `--wording` and `--section-order`, `--audience` and the levels that override it, `--check` exit statuses and no-write behavior, error exits, `--version`, and that a command-line run loads neither tkinter nor a network module. |
| `test_documents.py` | 27 tests of everything a run writes: the project README in the standard, a fully documented project getting a draft with no To do, a custom section order, the five audiences, a preview that writes nothing, a license inherited from the repository root, collections of several projects, folder drafts, the README check, the analysis and manifest, repeat runs, failed writes, the standard document matching the program, and ReadmeBuilder describing itself. |
| `test_files.py` | 8 tests of which files a scan lists and how the tree is drawn, including exclusions, symbolic links, escaped names, very deep folders, and the project folders inside a folder. |
| `test_guide.py` | 8 tests of the reading guide: all 201 detail levels differ on a large project, each band's voice, the file-role, line-number, and docstring steps, growing findings, hidden private names, the small-project plateau, refused levels, and the line shown under the slider. |
| `test_kinds.py` | 4 tests covering every exact name, name prefix, and extension in `project/kinds.py`, plus case and precedence rules. |
| `test_metadata.py` | 7 tests of the facts a project states about itself: identity constants including affiliation and repository, pyproject.toml and package.json fields, README title and lead, a root README copied from a folder README, Python version, test command, and changelog entries. |
| `test_purpose.py` | 4 tests: every project-type rule fires from its signal, interface/library/test-heavy detection, test files never counting as evidence, and the type appearing in the README. |
| `test_python_code.py` | 14 tests of the Python analysis: syntax-tree signals, entry points, header sections, options, environment variables, and files that cannot be analyzed. |
| `test_window.py` | 5 tests of the window's helpers with a stand-in tkinter: moving a section to a position, the Sections list lines, the question before a build, the audience line, and the message after it. |
| `test_wording.py` | 6 tests of the wording slider: 100 adds nothing, moving left explains more of the words the draft uses, moving right adds technical notes in order, each band's voice, the line shown under the slider, and refused levels. |

## How It Connects

- Uses: `project/kinds.py`, `documents/guide.py`, `documents/wording.py`, `documents/preferences.py`, `gui/window.py` (helpers only), `documents/purpose.py`, `project/files.py`, `project/python_code.py`, `project/metadata.py`, `project/scan.py`, `documents/build.py`, `documents/readme.py`, `documents/standard.py`, `version.py`, and `run.py` (as a process)
- Used by: no other project modules

Run every test from the folder containing `run.py`:

```bash
python -m unittest discover -s tests
```

Run one file:

```bash
python -m unittest discover -s tests -p test_files.py -v
```

Tests that need symbolic links or enforced folder permissions skip themselves where the platform does not provide them, such as Windows without developer mode or a run as root.
