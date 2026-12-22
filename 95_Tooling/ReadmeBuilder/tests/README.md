# tests/

The automated test suite. Every test builds its own small project in a temporary folder, runs ReadmeBuilder's code against it, and removes it afterwards, so the suite never depends on or changes files outside that folder. It uses only the standard library's `unittest`.

## Contents

| Path | What it is |
|---|---|
| `support.py` | Shared setup: puts the folder containing `run.py` on `sys.path` and provides `ProjectCase`, which gives each test a temporary project and a `write` helper. |
| `test_bcc_code.py` | 2 tests of the BCC reader: `##` header sections and `job` declarations with their lines, and BCC jobs reaching the code guide, the folder summaries, the structure, and the manifest. |
| `test_cli.py` | 14 tests that start `run.py` as a separate process: written files, `--output-dir`, `--folders`, several folders into one collection, `--standard`, `--preview` with `--wording` and `--section-order`, `--audience` and the levels that override it, `--check` exit statuses and no-write behavior, `--check --json` and `--discover`, `--diff` writing nothing, saved settings applying until a flag or `--no-settings` overrides them, error exits, `--version`, and that a command-line run loads neither tkinter nor a network module. |
| `test_documents.py` | 33 tests of everything a run writes: the project README in the standard, a settings file the code names described under Configuration and in the manifest, table cells ending on a whole clause, a fully documented project getting a draft with no To do, a custom section order, the five audiences, a preview that writes nothing, a license inherited from the repository root, collections of several projects, folder drafts, the README check, drift appearing only after the project changes, file types and machine-local folders not reported as missing paths, the diff leaving out the draft comment, saved settings round-tripping and bad settings files refused, the analysis and manifest, repeat runs, failed writes, the standard document matching the program, and ReadmeBuilder describing itself. |
| `test_files.py` | 9 tests of which files a scan lists and how the tree is drawn, including exclusions, symbolic links, escaped names, very deep folders, the project folders inside a folder, and project discovery that does not enter a project it found. |
| `test_git.py` | 5 tests of the `.gitignore` reader: pattern rules (anchoring, `*`, `?`, classes, `**`, directory-only, negation, escapes), comments and malformed classes, the filter being off unless asked, nested rules staying in their folder, repository rules reaching a project inside the repository, and an ignored folder never being re-included. |
| `test_guide.py` | 9 tests of the reading guide: all 201 detail levels differ on a large project, the Tour's "How it fits together" paragraph and short bullets, each band's voice, the file-role, line-number, and docstring steps, growing findings, hidden private names, the small-project plateau, refused levels, and the line shown under the slider. |
| `test_keep.py` | 4 tests of kept text: finding blocks and marker problems (markers in code fences ignored), kept text returning to its section exactly once across regenerations, a left-out section reported and folder drafts keeping their blocks, and the check reporting unclosed markers. |
| `test_kinds.py` | 4 tests covering every exact name, name prefix, and extension in `project/kinds.py`, plus case and precedence rules. |
| `test_metadata.py` | 7 tests of the facts a project states about itself: identity constants including affiliation and repository, pyproject.toml and package.json fields, README title and lead (never kept text or a later section), a root README copied from a folder README, Python version, test command, and changelog entries. |
| `test_purpose.py` | 4 tests: every project-type rule fires from its signal, interface/library/test-heavy detection, test files never counting as evidence, and the type appearing in the README. |
| `test_python_code.py` | 17 tests of the Python analysis: clause-preserving summaries (`shorten`), settings files named in constants, syntax-tree signals, entry points, header sections, options, help text worked out without running the code, environment variables, and files that cannot be analyzed. |
| `test_template.py` | 2 tests: a template laying out the draft with every placeholder and duplicate sections refused, and invalid, oversized, and non-UTF-8 templates refused. |
| `test_window.py` | 7 tests of the window with a stand-in tkinter: moving a section to a position, the Sections list lines, the question before a build, the audience line, the template and diff lines, the whole window building with every control wired, and the message after a build. |
| `test_wording.py` | 8 tests of the wording slider: no voice claiming more than the scan found (offline and test-count sentences), the test-count sentence in each voice, 100 adds nothing, moving left explains more of the words the draft uses, moving right adds technical notes in order, each band's voice, the line shown under the slider, and refused levels. |

## How It Connects

- Uses: `project/kinds.py`, `project/git.py`, `project/bcc_code.py`, `documents/keep.py`, `documents/template.py`, `documents/check.py`, `documents/guide.py`, `documents/wording.py`, `documents/preferences.py`, `gui/window.py` (helpers, and the window built on a stand-in tkinter), `documents/purpose.py`, `project/files.py`, `project/python_code.py`, `project/metadata.py`, `project/scan.py`, `documents/build.py`, `documents/readme.py`, `documents/standard.py`, `version.py`, and `run.py` (as a process)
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
