"""
File: documents/standard.py

Purpose
-------
Define the Brisart README Standard, the one README layout ReadmeBuilder writes, checks, and
  documents: the fourteen project sections in order, what belongs in each and where ReadmeBuilder
  finds it, the shorter folder layout, the collection layout for several projects in one
  document, and the version.py identity block every Brisart Research Archive project shares.
  Every other module reads the layout from here, so the writer, the check, and
  docs/README_STANDARD.md cannot drift apart.

Communication / relationships
-----------------------------
Imports documents/markdown.py (table, TODO_MARKER). Imported by documents/readme.py (slug),
  documents/template.py and documents/preferences.py (PROJECT_SECTIONS), documents/collection.py
  (slug), documents/check.py and documents/manifest.py (README_SECTIONS), cli.py
  (render_standard, for --standard), and tests/test_documents.py and tests/test_metadata.py.
  docs/README_STANDARD.md is render_standard()'s output, and a test keeps the two identical.

Settings / parameters
---------------------
Section(title, alternatives, belongs, source): one project section. alternatives are the other
  headings an existing README may use for it, lower case; belongs says what a reader finds there;
  source says where ReadmeBuilder takes it from. PROJECT_SECTIONS is the fourteen, in order:
  Overview, Quick Start, Features, Requirements, Installation, Usage, Configuration, Project
  Structure, How It Works, Testing, Known Limitations, Version History, Author, License.
  README_SECTIONS is the same list as (title, alternatives) pairs, the form the check and the
  manifest use. FOLDER_SECTIONS and COLLECTION_PARTS describe the other two layouts.
  IDENTITY_BLOCK lists the version.py constants in order with what each holds.
render_standard() also describes the keep markers (documents/keep.py), templates
  (documents/template.py), and every rule of the README check (documents/check.py and the claims
  it checks against the code, documents/claims.py).
slug(title) is the anchor a Markdown viewer gives a heading ("Quick Start" -> "quick-start").
  render_standard() returns the whole standard as Markdown.

Edge cases
----------
No alternative heading belongs to two sections, so an existing README's heading counts for at
  most one of them. Headings are compared in lower case.

Known limitations
-----------------
slug() follows the common GitHub rule (lower case, spaces to hyphens, punctuation dropped);
  viewers with other rules may not follow the contents links.

Examples
--------
From the folder containing run.py:

    from documents.standard import PROJECT_SECTIONS, render_standard
    print([section.title for section in PROJECT_SECTIONS])
    print(render_standard()[:200])
"""

from __future__ import annotations

from dataclasses import dataclass
import re

from documents.markdown import TODO_MARKER, table


@dataclass(frozen=True)
class Section:
    title: str
    alternatives: tuple[str, ...]
    belongs: str
    source: str


PROJECT_SECTIONS: tuple[Section, ...] = (
    Section("Overview", ("about", "introduction", "description", "what it does", "summary"),
            "Two or three sentences on what the project is for and who uses it, then an at-a-glance table: "
            "version, Python, dependencies, interface, tests, and license.",
            "The opening paragraph of the existing README.md, then the description in pyproject.toml or "
            "package.json, then the Purpose section of the main entry point, leaving out any sentence the code "
            "contradicts. A placeholder or one-word description gives way to one written from the code: what the "
            "program does when it runs, what a web service answers, or what a library's functions do. A short "
            "description is followed by one sentence of what the code does. The table comes from the scan."),
    Section("Quick Start", ("getting started", "quickstart", "quick-start", "first steps"),
            "Numbered steps from nothing to a running program: Python, getting the code, dependencies, "
            "the first command, and how to check it works.",
            "The required Python version, REPOSITORY_URL and the project's folder inside that repository, "
            "the install file, the main entry point and its "
            "Examples section, and the test command."),
    Section("Features", ("highlights", "capabilities", "what's inside"),
            "What the project does for its user.",
            "One line per on/off command-line option, from its own help text, then one line per thing the code "
            "does when it runs (a web service's routes, a library's public functions), then what the scan can "
            "see (a window, a command line, standard library only, no network access, tests). A project with "
            "fewer than three such lines gets one line per top-level part as well, from its folder README or its "
            "modules' Purpose, else from their code."),
    Section("Requirements", ("prerequisites", "dependencies", "system requirements"),
            "What must be present to run it.",
            "A sys.version_info check or requires-python, plus requirements.txt, pyproject.toml, or the "
            "third-party imports found."),
    Section("Installation", ("install", "setup", "installing"),
            "How to install it.",
            "requirements.txt, pyproject.toml, or package.json. A standard-library-only project needs "
            "nothing beyond Python."),
    Section("Usage", ("how to use", "running", "examples", "commands"),
            "How to run it, with its options and examples.",
            "The main entry point (a package's `__main__.py` runs as `python -m`), the entry point's Examples "
            "section, the options declared with argparse and their help text (help built from the project's own "
            "constants is worked out; an option with none is described from how the code uses it, such as \"The "
            "SQLite database it saves to\"), the import line for a library, and npm scripts. Examples come before "
            "the options table; below wording 100 the table is folded."),
    Section("Configuration", ("settings", "options", "environment variables", "environment"),
            "Environment variables and settings files.",
            "os.environ and os.getenv lookups with literal names and their defaults, configuration files in the "
            "root, and settings files the code names in a SETTINGS or CONFIG constant."),
    Section("Project Structure", ("structure", "layout", "contents", "files", "folder structure"),
            "One line per root file and top-level folder, then the folder tree.",
            "Module summaries, Markdown titles, and folder READMEs."),
    Section("How It Works", ("architecture", "design", "internals", "how it is built"),
            "How the parts fit together: where the program starts and what each module does.",
            "The entry point and the project modules it imports, each non-test module's Purpose (or, without one, "
            "what its code does), the steps the program takes when it runs and the option each needs, what it "
            "reads, writes, and connects to with the place in the code, and the standard-library and "
            "third-party modules used. All of it is read from the code without running it."),
    Section("Testing", ("tests", "running tests", "running the tests"),
            "The command that runs the tests and how many there are.",
            "The test files and their test functions. pytest is used when any test imports it, otherwise "
            "unittest."),
    Section("Known Limitations", ("limitations", "known issues", "caveats"),
            "What the project does not do or does not handle.",
            "The entry point's Known limitations section, one bullet per statement, then the TODO, FIXME, and "
            "similar notes left in the code, each with its file and line."),
    Section("Version History", ("changelog", "changes", "release notes", "history", "versions"),
            "The current version, where the changelog is, and its most recent entries.",
            "The version constants and the level-2 headings of CHANGELOG.md, in the root or in docs/."),
    Section("Author", ("authors", "credits", "maintainer", "maintainers", "contact"),
            "The author or maintainer, their affiliation, and where the code is kept.",
            "AUTHOR, AFFILIATION, and REPOSITORY_URL, then pyproject.toml or package.json."),
    Section("License", ("licence", "licensing", "copyright"),
            "The license file or the terms.",
            "LICENSE, LICENSE.md, LICENSE.txt, or COPYING in the root, else the Git repository root's; when "
            "there is none, the README says so, and a copy outside its repository says the license could "
            "not be checked and names REPOSITORY_URL."),
)

README_SECTIONS: tuple[tuple[str, tuple[str, ...]], ...] = tuple(
    (section.title, section.alternatives) for section in PROJECT_SECTIONS
)

FOLDER_SECTIONS: tuple[tuple[str, str], ...] = (
    ("Contents", "One row per subfolder and per file, each saying what it is."),
    ("How It Connects", "The project modules outside the folder that its code uses, and the modules outside it "
                        "that use it."),
    ("Tests", "The test files that import its code. Present only when such tests exist."),
)

COLLECTION_PARTS: tuple[tuple[str, str], ...] = (
    ("Title and byline", "The collection's name, then how many projects it holds and their shared affiliation."),
    ("Overview", "One sentence on the collection, then a table with one row per project: its name, version, "
                 "what it is, and the command that starts it."),
    ("One section per project", "Each project's full README in the project layout, one heading level down, "
                                "so every project reads the same way."),
)

IDENTITY_BLOCK: tuple[tuple[str, str], ...] = (
    ("APP_NAME", "The program's name as shown to its user."),
    ("APP_VERSION", "The release, as MAJOR.MINOR.PATCH."),
    ("AUTHOR", "The author or maintainer."),
    ("AFFILIATION", "`Brisart Research Archive`."),
    ("REPOSITORY_NAME", "`github.com/JasonBrisart/BrisartResearchArchive`."),
    ("REPOSITORY_URL", "`https://github.com/JasonBrisart/BrisartResearchArchive`."),
)


def slug(title: str) -> str:
    return re.sub(r"[^\w\- ]", "", title.lower()).strip().replace(" ", "-")


def render_standard() -> str:
    numbered = [(str(index), section.title, section.belongs, section.source)
                for index, section in enumerate(PROJECT_SECTIONS, 1)]
    out = [
        "# The Brisart README Standard", "",
        "The one README layout for every Brisart Research Archive project. ReadmeBuilder writes every draft in it, "
        "checks existing READMEs against it, and prints it with `python run.py --standard`, which is how this "
        "file is produced. Every project README has the same sections in the same order, so a reader always "
        "knows where to look.", "",
        "## Project README", "",
        "The README opens with the project's name as its title. Below it, one line gives the version, author, "
        "and affiliation when they are known, such as `Version 1.4.0 · Jane Doe · Brisart Research Archive`. "
        "A project that keeps its version in one file can link to that file instead of repeating the number, "
        "as in ``Version [`version.py`](version.py) · Jane Doe``. A contents line linking every section follows. "
        f"Then come the {len(PROJECT_SECTIONS)} sections, in this order.", "",
        table(("#", "Section", "What belongs in it", "Where ReadmeBuilder gets it"), numbered), "",
        "Other headings an existing README may use for a section:", "",
        table(("Section", "Also accepted"),
              [(section.title, ", ".join(section.alternatives)) for section in PROJECT_SECTIONS]), "",
        "## Folder README", "",
        "A folder README begins with the folder's path as its title, such as `# documents/`, followed by one "
        "paragraph on what the folder holds and why it is a folder of its own. After that:", "",
        table(("Section", "What belongs in it"), list(FOLDER_SECTIONS)), "",
        "## Collection README", "",
        "When several projects are described together, such as every tool in one folder of the archive, they "
        "share one document:", "",
        table(("Part", "What belongs in it"), list(COLLECTION_PARTS)), "",
        "## The identity file", "",
        "Every Brisart Research Archive project keeps its identity in a root `version.py`, the one place its "
        "version is written. Code imports these constants and documents link to the file instead of repeating "
        "the values. The identity block is the same in every project, in this order:", "",
        table(("Constant", "What it holds"), list(IDENTITY_BLOCK)), "",
        "Constants that belong to one project, such as ReadmeBuilder's output file names, follow the identity "
        "block. Every value is a plain string, so it can be read without running the code. ReadmeBuilder reads "
        "the identity constants from a root `version.py` before any other source.", "",
        "## To do markers", "",
        f"A section the author must write contains a line beginning `{TODO_MARKER}` that says what belongs there. "
        "ReadmeBuilder writes this marker only where the files cannot supply the answer. When a fact is genuinely "
        "absent, such as when a project has no tests or no license file, the draft says so instead. When a README "
        "is checked, every marker left in it is counted, so a draft published unfinished is easy to spot.", "",
        "## Kept text", "",
        "Text an author writes by hand can be kept through every regeneration. Put a line holding only "
        "`<!-- readmebuilder:keep NAME -->` before it and a line holding only `<!-- readmebuilder:end -->` after it; "
        "NAME is optional. The next draft carries the block, markers included, to the end of the same section. "
        "A block whose section is left out of a draft is reported rather than moved somewhere else.", "",
        "## Templates", "",
        "A project that must follow a house layout can give ReadmeBuilder a Markdown template with the placeholders "
        "`{{title}}`, `{{byline}}`, `{{contents}}`, `{{section: NAME}}`, and `{{sections}}`. The template decides "
        "where each part goes; the parts are still the ones this standard defines, and the README check still "
        "measures the result against this standard.", "",
        "## The README check", "",
        "Every README.md in a project is checked for:", "",
        "- **Missing sections:** for the root README only, any section above not found under its own name or "
        "an accepted alternative heading. An opening paragraph before the first level-2 heading counts as the "
        "Overview.",
        "- **Paths that do not exist:** code spans and relative links that look like paths, looked up from the "
        "README's own folder and from the root. Fenced code blocks are skipped.",
        "- **Other versions:** mentions such as `v1.2.3` or `version 1.2.3` that differ from the project's "
        "current version.",
        "- **Drifted facts:** for the root README only, statements the project no longer matches: a test count, a "
        "test file's count in a table, the flags in an options table, or the Python version. Claims the code "
        "contradicts count too: that the project works offline while its code makes or serves network requests, "
        "that it needs only the standard library while it imports other packages, an environment variable the "
        "code never reads, or a `--option` the command line does not declare.",
        "- **Keep markers:** a keep block that is never closed, opened inside another, or an end marker with none open.",
        "- **To do markers:** how many are left in the file.", "",
    ]
    return "\n".join(out)
