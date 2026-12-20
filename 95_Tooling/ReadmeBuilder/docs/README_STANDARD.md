# The Standard README Layout

ReadmeBuilder writes every README draft in this layout, and checks existing READMEs against it. The layout can also be followed by hand. Every project README has the same sections in the same order, so a reader always knows where to look. A folder README is shorter and describes only its own folder.

## Project README

Below the title, a single line gives the version and author when they are known, for example `Version 1.4.0 · Jane Doe`. A project that writes its version in one file can link to that file instead of repeating the number, as in ``Version [`version.py`](version.py) · Jane Doe``; ReadmeBuilder recognises both forms as the byline. The twelve sections follow, in this order.

| Section | What belongs in it | Where ReadmeBuilder gets it |
|---|---|---|
| Overview | Two or three sentences on what the project is for and who uses it. | The opening paragraph of the existing README.md, then the `description` in pyproject.toml or package.json, then the Purpose section of the main entry point. |
| Features | What the project does for its user. | Only what the scan can see: a desktop window, a command line, standard library only, other file types, and tests. This section always has a To do, because what a program does for its user cannot be read from its code. |
| Requirements | What must be present to run it. | A `sys.version_info` check or `requires-python`, plus requirements.txt, pyproject.toml, or the third-party imports found. |
| Installation | How to install it. | requirements.txt, pyproject.toml, or package.json. A standard-library-only project needs nothing beyond Python. |
| Usage | How to run it, with its options and examples. | The main entry point, the options declared with argparse and their help text, the entry point's Examples section, and npm scripts. |
| Configuration | Environment variables and settings files. | `os.environ` and `os.getenv` lookups with literal names, plus configuration files in the root. |
| Project Structure | One line per root file and top-level folder, then the folder tree. | Module summaries, Markdown titles, and folder READMEs. |
| Testing | The command that runs the tests and how many there are. | The test files and their `test_*` functions. pytest is used when any test imports it, otherwise unittest. |
| Known Limitations | What the project does not do or does not handle. | The entry point's Known limitations section, one bullet per statement. |
| Version History | The current version, where the changelog is, and its latest entry. | The version constants and the first level-2 heading of CHANGELOG.md, in the root or in docs/. |
| Author | The author or maintainer. | `AUTHOR` or `__author__`, then pyproject.toml or package.json. |
| License | The license file or the terms. | LICENSE, LICENSE.md, LICENSE.txt, or COPYING in the root. |

## Folder README

A folder README begins with the folder's path as its title, such as `# documents/`, followed by one paragraph on what the folder holds and why it is a folder of its own. After that:

- **Contents** has one row per subfolder and per file, each saying what it is.
- **How It Connects** lists the project modules outside the folder that its code uses, and the modules outside it that use it.
- **Tests** lists the test files that import its code. This section appears only when such tests exist.

## The identity file

Every Brisart Research Archive project keeps its identity in a root `version.py`, the one place its version is written. Code imports these constants, and documents link to the file instead of repeating the values. The identity block is the same in every project, in this order:

| Constant | What it holds |
|---|---|
| `APP_NAME` | The program's name as shown to its user. |
| `APP_VERSION` | The release, as MAJOR.MINOR.PATCH. |
| `AUTHOR` | The author or maintainer. |
| `AFFILIATION` | `Brisart Research Archive`. |
| `REPOSITORY_NAME` | `github.com/JasonBrisart/BrisartResearchArchive`. |
| `REPOSITORY_URL` | `https://github.com/JasonBrisart/BrisartResearchArchive`. |

Constants that belong to one project, such as ReadmeBuilder's output file names, follow the identity block. Every value is a plain string, so it can be read without running the code. ReadmeBuilder reads `APP_NAME`, `APP_VERSION`, and `AUTHOR` from a root `version.py` before any other source.

## To do markers

A section the author must write contains a line beginning `> **To do:**` that says what belongs there. ReadmeBuilder writes this marker only where the files cannot supply the answer. When a fact is genuinely absent, such as when a project has no tests, the draft says so instead. When a README is checked, every marker left in it is counted, so a draft published unfinished is easy to spot.

## The README check

Every README.md in a project is checked for:

- **Missing sections:** for the root README only, any of the twelve sections not found under its own name or an accepted alternative heading, such as `Install` for Installation or `Changelog` for Version History. An opening paragraph before the first level-2 heading counts as the Overview.
- **Paths that do not exist:** code spans and relative links that look like paths, looked up from the README's own folder and from the root. Fenced code blocks are skipped.
- **Other versions:** mentions such as `v1.2.3` or `version 1.2.3` that differ from the project's current version.
- **To do markers:** how many are left in the file.
