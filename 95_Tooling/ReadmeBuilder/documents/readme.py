"""
File: documents/readme.py

Purpose
-------
Write README_DRAFT.md for one project in the Brisart README Standard (documents/standard.py): the
  fourteen standard sections, filled from the project's own files so the draft reads as a finished
  README, in the order, at the detail, and in the wording the person chose, laid out in the
  standard layout or in the person's template. Text the author kept by hand in the existing
  README.md (documents/keep.py) is carried into the same section unchanged. Only what the files
  cannot answer is marked "To do"; a fact that is genuinely absent is stated instead. The author
  reviews the draft and saves it as README.md. Where the documentation is missing or thin, what
  the code does fills the gap (documents/narrative.py): a description written from the steps the
  program takes, features from those steps, a run command built from the positional options, the
  files, databases, and addresses it touches, and the TODO notes left in the code; the author's
  own words always come first where they exist. ReadmeBuilder's own sentences are written for a
  reader, not as a log of the scan: a section says what is true of the project ("It reads these
  environment variables", "Written by ..."), and how each fact was found is left to the technical
  notes and README_ANALYSIS.md.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/files.py (visible),
  project/python_code.py (statements, is_test_path, shorten), project/metadata.py (read_text),
  documents/folders.py (file_summary, folder_summary, folder_role, module_links), documents/standard.py (slug),
  documents/preferences.py (ReadmeOptions, TITLES), documents/guide.py (reading_guide, BAND,
  VERSION_REQUIREMENT),
  documents/wording.py (say, glossary, technical_notes, described), documents/purpose.py (kind_of_project),
  documents/narrative.py (description, overview_addition, feature_lines, run_steps, touched,
  network_line, env_defaults, example_from_options, import_example, module_summary, code_notes,
  option_uses, SHORT_DESCRIPTION), documents/claims.py (NETWORK_KINDS),
  documents/keep.py (kept_blocks, place), documents/template.py (load_template, placed_sections,
  render), and documents/markdown.py. Imported by documents/build.py (build_readme),
  documents/collection.py (build_readme, DraftReadme), documents/manifest.py and
  documents/analysis.py (DraftReadme), and the tests.

Settings / parameters
---------------------
build_readme(scan, options=None) returns DraftReadme: text, todo (the sections left with a To do
  marker, which README_ANALYSIS.md and the manifest repeat), and derived (sections filled from the
  scan rather than from the author's own words, which the analysis asks the author to review),
  both in the order written, kept (the names of blocks carried over from README.md), and
  keep_problems (markers not used and blocks not placed). options (documents/preferences.py)
  picks the sections, their order, the template, the
  detail level (the code guide, documents/guide.py), and the wording level (the voice of the
  fixed sentences, a word list below 100, technical notes above it; documents/wording.py); None
  means every section in standard order at 100 and 100. The page opens with an HTML comment
  naming the tool, the title, a byline (version, author, affiliation), and a contents line linking
  every included section in order. Where each section's content comes from:
  - Overview: the description (documents/narrative.py description: the existing README.md,
    package description, or entry point Purpose, without any sentence the code contradicts, else
    one written from the code, else a short module Purpose); an author's description of fewer than SHORT_DESCRIPTION (12) words is
    followed by overview_addition, one sentence of what the code does. Then an at-a-glance table
    of version, Python, dependencies, kind of project (documents/purpose.py kind_of_project: what it
    does, without the interfaces the next row names), interface, network (the offline phrase, else
    what the code sends, fetches, or serves: network_line), tests, and license, and, below wording
    100, "Words used in this README" (placed before the first section when Overview is left out).
    A description written from the code is listed in DraftReadme.derived, not as a To do.
  - Quick Start: numbered steps: Python, getting the code (REPOSITORY_URL and the project's folder
    inside the repository, ProjectScan.repository_path, so a draft written from a copy still names
    the published folder; or, without a URL, the folder),
    dependencies, the first command (the window, or the first python command in the entry point's
    Examples, else a command built from the positional options with what each one is,
    _where_clause), an import line for a library, and the test command.
  - Features: first what the program can do (_merged_capabilities). When at least MIN_FEATURES
    on/off options have help text, those lines (below) come first and the code adds only the
    steps it always takes that name a concrete file or address; otherwise the steps the code takes
    (documents/narrative.py feature_lines) come first, and the on/off options no step covers follow.
    The on/off option lines: one per on/off option (Option.switch), at most
    MAX_CAPABILITIES (12): its own help text without a leading "Also", a closing bracketed note,
    or its exit status (TRAILING_DETAIL), with argparse placeholders such as FOLDER in lower case
    (METAVAR), turned from an instruction into a description ("Writes a README ...", wording.py
    described), cut to CAPABILITY_CHARS (110), then the option in brackets. Options whose help starts "With --" (a modifier of another option) or "Ignore",
    "Do not", or "Disable" (an off switch) are not features (NOT_A_FEATURE). A project with fewer
    than MIN_FEATURES such lines also gets one line per top-level folder, from folder_role.
    Then what the scan can see (window, "Runs from the command line", standard library only, no
    network modules imported and no network calls, tests), except that these are left out when the Overview's at-a-glance table, which
    already says them, is included and at least MIN_FEATURES lines were found without them. A To
    do is added only when fewer than MIN_FEATURES lines were found.
  - Usage: the run command (built from the positional options when the entry point has no
    Examples, with what each placeholder is), the entry point's Examples section, an import example
    for a library, then the options table, where an option with no help text says what the code
    uses it as (documents/narrative.py option_uses) and its default;
    below wording 100 the table is folded into a <details> block so the examples stay in the
    reader's path. The README check reads the folded table like any other.
  - Requirements, Installation, Project Structure: the Python version check or requires-python,
    the install file, and the folder tree; the root README.md is described as "This README.".
  - Configuration: environment variables the code reads (with the default the code gives each),
    configuration files in the root, and
    settings files the code names (project/python_code.py, settings_files: "Saved settings go in
    ..."), each with the constant and module naming it. "There is nothing to configure" is written
    only when all three are empty, so a project that saves settings is never described as having
    none.
  - How It Works: at detail 1-40, the Tour first (documents/guide.py, without "What it is" when the
    Overview is included), then where to go next and the technical notes, and nothing else. From
    detail 41: the entry point and the project modules it imports; from detail 41 to
    MODULE_TABLE_FROM (120) a "How it fits together" paragraph (_fits_together: the start file,
    how it is used, each top-level folder's role from folder_role, cut to FITS_CHARS (90), and
    where the tests are, leaving out TEST_FOLDERS' own roles); above
    MODULE_TABLE_FROM a table of every non-test module with its summary (up to
    MAX_MODULES_LISTED; a module with no docstring described from its code, module_summary), which
    the Orientation and Task map guides would only repeat; above detail 40, "What happens when you
    run it" (run_steps) and "What it reads, writes, and connects to" (touched), both from the code;
    the standard-library and third-party modules used (above detail 40); where to go next, each
    document described by its own title or folder lead; the code guide; and, above wording 100,
    the technical notes. At detail 0 there is no guide, and How It Works keeps the entry point
    sentence.
  - Testing: the command, the counts (say "test_count", which states that the tests were counted
    from the source, not run), and the test files.
  - Known Limitations: the entry point's Known limitations section, one bullet per statement,
    leaving out a Python version requirement (documents/guide.py VERSION_REQUIREMENT) when
    Requirements is included and states the version, so the README does not say it twice; then
    the TODO and FIXME comments in the code and the public functions that raise
    NotImplementedError (code_notes), which also keep the section from being a To do.
  - Version History: the version, the changelog's path, and its recent entries.
  - Author: one sentence, "Written by author at affiliation. The source is at URL." License: the license file, the repository root's
    license when the project has none of its own, or a statement that there is none. When nothing is
    found, the project names a REPOSITORY_URL, and the copy scanned is not inside a Git repository,
    the draft says the license could not be checked from this copy instead of saying there is
    none (_license_unverified).
  plural(count, word) writes
  "1 test" and "2 tests". brief(text) shortens a summary for a table cell to under BRIEF_CHARS
  (120) characters with project/python_code.py shorten: the longest whole leading clause, and an
  ellipsis only when no clause fits.

Edge cases
----------
An included section with nothing found is still written, so drafts with the same settings have
  the same shape. The offline line is written only when no non-test module imports one of
  NETWORK_MODULES (urllib counts even for urllib.parse) and none makes, serves, or answers
  network requests in the code, so the claim errs toward silence. The byline gives the version number found, even when the project's own README links to
  version.py instead. A draft with every section left out has only its title, byline, and an
  empty contents line. A kept block goes at the end of the section it sat under; one whose section
  is left out is not placed and is listed in DraftReadme.keep_problems; one under a heading that
  is not a standard section keeps that heading at the end of the draft; one before the first
  section goes after the contents line. An option whose help text is built at run time shows
  DYNAMIC_HELP instead of an empty cell. With a template, the contents line links only the
  sections the template places.

Known limitations
-----------------
The draft describes what the files say and what the code visibly does. A docstring that is no
  longer true is still quoted; the README check (documents/check.py) catches the claims the code
  contradicts, not every stale sentence. What the code cannot show, such as why the project exists
  and who it is for, still needs the author. The wording level changes ReadmeBuilder's own
  sentences, not text quoted from the project.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.preferences import ReadmeOptions
    from documents.readme import build_readme
    from project.scan import scan_project, validate_root
    scan = scan_project(validate_root(Path("/path/to/project")))
    print(build_readme(scan, ReadmeOptions(detail=60, wording=30)).text)
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from pathlib import PurePosixPath

from documents.preferences import ReadmeOptions
from documents.guide import BAND, VERSION_REQUIREMENT, reading_guide
from documents.wording import described, glossary, say, technical_notes
from documents.purpose import kind_of_project
from documents.claims import NETWORK_KINDS
from documents.narrative import (SHORT_DESCRIPTION, code_notes, env_defaults, example_from_options,
                                 feature_lines, import_example, module_summary, network_line, option_uses,
                                 overview_addition, run_steps, touched)
from documents.narrative import description as describe
from documents.folders import file_summary, folder_role, folder_summary, module_links
from documents.markdown import code, fenced, section_blocks, table, todo
from documents.keep import kept_blocks, place
from documents.preferences import TITLES
from documents.standard import slug
from documents.template import load_template, placed_sections, render
from project.metadata import read_text
from project.files import visible
from project.python_code import is_test_path, shorten, statements
from project.scan import ProjectScan
from version import APP_NAME, APP_VERSION

CONFIG_SUFFIXES = (".ini", ".cfg", ".toml", ".yaml", ".yml", ".json", ".env.example")
NOT_CONFIG = {"pyproject.toml", "package.json", "package-lock.json"}
NETWORK_MODULES = frozenset({"socket", "ssl", "http", "urllib", "urllib3", "ftplib", "smtplib", "poplib", "imaplib",
                             "xmlrpc", "requests", "httpx", "aiohttp", "websocket", "websockets"})
SKIPPED_FOLDERS = {"tests", "test", "docs", "doc"}
MIN_FEATURES = 3
TRAILING_DETAIL = re.compile(r"(?:\s*\([^()]*\)|[;,]?\s*(?:and |then )?exits?\b.*)$")
METAVAR = re.compile(r"\b(?:FOLDERS?|PATHS?|FILES?|DIR|NAMES?)\b")    # argparse placeholders written in help text
NOT_A_FEATURE = re.compile(r"^(?:With\s+--|Ignore\b|Do not\b|Don't\b|Disable\b)")    # a modifier of another option, or an off switch
MAX_MODULES_LISTED = 40
FITS_CHARS = 90
TEST_FOLDERS = ("tests", "test")
MODULE_TABLE_FROM = 3 * BAND     # How It Works lists every module only above the Task map band
BRIEF_CHARS = 120
CAPABILITY_CHARS = 110
MAX_CAPABILITIES = 12
DYNAMIC_HELP = "(help text built when the program runs; see --help)"


@dataclass(frozen=True)
class DraftReadme:
    text: str
    todo: tuple[str, ...]
    derived: tuple[str, ...] = ()
    kept: tuple[str, ...] = ()            # names of the blocks carried over from README.md
    keep_problems: tuple[str, ...] = ()   # markers that could not be used, and blocks not placed


def brief(text: str) -> str:
    """A summary short enough for a table cell: its longest whole leading clause under BRIEF_CHARS (shorten)."""
    return shorten(text, BRIEF_CHARS)


def plural(count: int, word: str) -> str:
    return f"{count} {word}{'' if count == 1 else 's'}"


def _test_count(scan: ProjectScan) -> str:
    meta = scan.metadata
    return f"{plural(meta.test_functions, 'test')} in {plural(meta.test_files, 'file')}"


def _python_line(scan: ProjectScan) -> str:
    requires = scan.metadata.python_requires
    if requires:
        return f"{requires} or newer" if requires[0].isdigit() else requires
    return "3" if ".py" in scan.extension_counts else ""


def _dependencies(scan: ProjectScan) -> str:
    if "requirements.txt" in scan.root_files:
        return "listed in requirements.txt"
    if "pyproject.toml" in scan.root_files:
        return "declared in pyproject.toml"
    if scan.python.external_imports:
        return "third-party: " + ", ".join(scan.python.external_imports)
    return "standard library only" if ".py" in scan.extension_counts else ""


def _interface(scan: ProjectScan) -> str:
    if scan.has_window and scan.has_command_line:
        return "desktop window and command line"
    if scan.has_window:
        return "desktop window"
    if scan.has_command_line:
        return "command line"
    return "Python library" if ".py" in scan.extension_counts and not scan.entry_point else ""


def _offline(scan: ProjectScan) -> bool:
    """True when no non-test module imports a network module (NETWORK_MODULES) and none makes, serves, or answers network
    requests or sends email (project/behaviour.py), so a Flask app is never called offline."""
    return (".py" in scan.extension_counts and not (scan.python.app_imports & NETWORK_MODULES)
            and not any(action.kind in NETWORK_KINDS for action in scan.touches))


def _glance(scan: ProjectScan, words: int = 100) -> str:
    meta = scan.metadata
    rows = [(label, value) for label, value in (
        ("Version", meta.version),
        ("Python", _python_line(scan)),
        ("Dependencies", _dependencies(scan)),
        ("Kind of project", kind_of_project(scan)),
        ("Interface", _interface(scan)),
        ("Network", say("network_glance", words) if _offline(scan) else network_line(scan)),
        ("Tests", _test_count(scan) if meta.test_files else "none found"),
        ("License", scan.license_file or ("not found in this copy" if _license_unverified(scan) else "no license file")),
    ) if value]
    return table(("At a glance", ""), rows)


def _quick_start(scan: ProjectScan, words: int = 100) -> list[str]:
    meta = scan.metadata
    steps = []
    if ".py" in scan.extension_counts:
        steps.append(f"Install Python {_python_line(scan)}.")
    folder = visible(scan.repository_path or scan.root.name)
    if meta.repository_url and scan.repository_path == "":
        steps.append(f"Get the code from {meta.repository_url}.")
    elif meta.repository_url:
        steps.append(f"Get the code from {meta.repository_url} and open the {code(folder)} folder.")
    else:
        steps.append(f"Copy the {code(folder)} folder anywhere and open a terminal in it.")
    install = {"requirements.txt": "pip install -r requirements.txt", "pyproject.toml": "pip install .",
               "package.json": "npm install"}.get(meta.install)
    if install:
        steps.append(f"Install the dependencies: {code(install)}.")
    elif ".py" in scan.extension_counts and not scan.python.external_imports:
        steps.append(say("install_nothing", words))
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    library = import_example(scan) if not entry and scan.python.modules else ""
    if library:
        steps.append(f"Import it from your own Python code, for example {code(library.splitlines()[0])}.")
    if entry:
        run = scan.run_command
        if scan.has_window and scan.has_command_line:
            steps.append(say("window_and_cli_step", words, command=code(run)))
        elif scan.has_window:
            steps.append(f"Run {code(run)}; the window opens.")
        else:
            example = scan.example_command
            built, placeholders = example_from_options(scan)
            if example:
                steps.append(f"Run {code(example)}.")
            elif built:
                steps.append(f"Run {code(built)}{_where_clause(placeholders)}.")
            else:
                steps.append(f"Run {code(run + (' --help' if scan.python.options else ''))}.")
    if meta.test_command:
        steps.append(say("check_works", words, command=code(meta.test_command)))
    return ["\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1))] if entry or meta.test_command or library else []


def _where_clause(placeholders: list[tuple[str, str]]) -> str:
    """", where `<source>` is the folder with ..." for a command built from the positional options."""
    explained = [f"{code(name)} is {what}" for name, what in placeholders if what]
    return (", where " + _and(explained)) if explained else ""


def _and(items) -> str:
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + (", and " if len(items) > 2 else " and ") + items[-1]


def _top_folders(scan: ProjectScan) -> list[str]:
    return sorted({path.parts[0] for path in scan.listing.files if len(path.parts) > 1}, key=str.lower)


def _capability(help_text: str) -> str:
    """An option's help text as a feature line: "Also write X" reads "Write X", without a closing bracketed note or
    exit status; "" for a modifier or an off switch."""
    text = help_text.strip().rstrip(".")
    if not text or NOT_A_FEATURE.match(text):
        return ""
    text = re.sub(r"^Also\s+", "", text)
    text = TRAILING_DETAIL.sub("", text).strip()     # "(README_DRAFT.md, or ...)", "; exit 1 if ...", ", then exit"
    text = METAVAR.sub(lambda match: match.group(0).lower(), text)     # "each FOLDER" reads "each folder"
    text = text[:1].upper() + text[1:]
    return described(text)      # "Write a README ..." reads "Writes a README ...": a feature says what the program does


def _capabilities(scan: ProjectScan) -> list[str]:
    """What the program can do, from its on/off options: their own help text, with the option that turns each on."""
    lines = []
    for option in scan.python.options:
        what = _capability(option.help) if option.switch and option.help else ""
        if what:
            lines.append(f"{shorten(what, CAPABILITY_CHARS).rstrip('.')} ({code(option.flags[-1])})")
    return lines[:MAX_CAPABILITIES]


def _merged_capabilities(scan: ProjectScan) -> list[str]:
    """What the program does. When at least MIN_FEATURES on/off options say it in their own help text, those come first
    and the code adds only the steps it always takes that name a concrete file or address; otherwise the steps the code
    takes (documents/narrative.py feature_lines) come first, then the on/off options no step covers."""
    own = _capabilities(scan)
    lines = feature_lines(scan)
    if len(own) >= MIN_FEATURES:
        extra = [line for line in lines if not re.search(r"\(`--?[\w-]+`\)$", line) and "`" in line]
        return (own + extra)[:MAX_CAPABILITIES]
    named = {match for line in lines for match in re.findall(r"\(`(--?[\w-]+)`\)$", line)}
    lines += [line for line in own if not any(line.endswith(f"({code(flag)})") for flag in named)]
    return lines[:MAX_CAPABILITIES]


def _features(scan: ProjectScan, words: int = 100, glance: bool = False) -> list[str]:
    capabilities = _merged_capabilities(scan)
    if glance:      # the at-a-glance table already gives the interface, dependencies, network, and tests
        found = list(capabilities) + (_folder_features(scan) if len(capabilities) < MIN_FEATURES else [])
        found += _other_files(scan)
        if len(found) >= MIN_FEATURES:
            return found
    items = list(capabilities)
    if scan.has_window:
        items.append("A desktop window")
    if scan.has_command_line:
        count = len(scan.python.options)
        items.append("Runs from the command line" + (f", with {plural(count, 'option')}" if count else ""))
    if ".py" in scan.extension_counts:
        items.append(say("stdlib_feature", words) if not scan.python.external_imports else "Written in Python")
    if _offline(scan):
        items.append(say("offline_feature", words))
    items += [] if len(capabilities) >= MIN_FEATURES else _folder_features(scan)
    items += _other_files(scan)
    if scan.metadata.test_files:
        items.append(f"{_test_count(scan)[:1].upper() + _test_count(scan)[1:]} that check it still works")
    return items


def _folder_features(scan: ProjectScan) -> list[str]:
    lines = []
    for folder in _top_folders(scan):
        if folder.lower() in SKIPPED_FOLDERS:
            continue
        summary = folder_role(scan, folder)
        if summary:
            lines.append(f"**{visible(folder)}/**: {brief(summary)}")
    return lines


def _other_files(scan: ProjectScan) -> list[str]:
    others = [suffix for suffix in scan.extension_counts if suffix not in (".py", ".md", ".txt", "(no extension)")]
    if not others:
        return []
    return ["Also contains " + ", ".join(code(suffix) for suffix in others[:8]) + (" and more" if len(others) > 8 else "") + " files"]


def _requirements(scan: ProjectScan) -> list[str]:
    lines = []
    requires = scan.metadata.python_requires
    if requires:
        lines.append(f"Python {requires} or newer" if requires[0].isdigit() else f"Python {code(requires)}")
    elif ".py" in scan.extension_counts:
        lines.append("Python 3")
    if "requirements.txt" in scan.root_files:
        lines.append(f"The packages listed in {code('requirements.txt')}")
    elif "pyproject.toml" in scan.root_files:
        lines.append(f"The dependencies declared in {code('pyproject.toml')}")
    elif scan.python.external_imports:
        lines.append("Third-party packages imported: " + ", ".join(code(name) for name in scan.python.external_imports))
    elif ".py" in scan.extension_counts:
        lines.append("No third-party packages")
    if scan.has_window:
        lines.append("tkinter, for the desktop window" + ("; the command line works without it" if scan.has_command_line else ""))
    if "package.json" in scan.root_files:
        lines.append(f"Node.js, with the packages in {code('package.json')}")
    return lines


def _installation(scan: ProjectScan, words: int = 100) -> list[str]:
    install = scan.metadata.install
    if install == "requirements.txt":
        return [fenced("pip install -r requirements.txt", "bash")]
    if install == "pyproject.toml":
        return [fenced("pip install .", "bash")]
    if install == "package.json":
        return [fenced("npm install", "bash")]
    if ".py" in scan.extension_counts and not scan.python.external_imports:
        return [say("installation_none", words)]
    return []      # third-party imports without a requirements file: only the author knows the packages


def _usage(scan: ProjectScan, words: int = 100) -> list[str]:
    out = []
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    built, placeholders = example_from_options(scan)
    if entry:
        out.append(say("usage_intro", words))
        out.append(fenced(built or scan.run_command, "bash"))
        if scan.has_window:
            out.append("Opens the window when run without arguments." if scan.has_command_line else "Opens the window.")
        elif built and _where_clause(placeholders):
            out.append("Here " + _where_clause(placeholders)[len(", where "):] + ".")
    for module in [entry] + [module for module in scan.python.modules if module.options and not is_test_path(module.path)]:
        examples = module.sections.get("Examples", "").strip("\n") if module else ""
        if examples:
            out.append("Examples:")
            out.append(section_blocks(examples))
            break
    options = scan.python.options
    if options:
        uses = option_uses(scan)
        rows = [(", ".join(code(flag) for flag in option.flags),
                 option.help or (DYNAMIC_HELP if option.help_dynamic else "")
                 or " ".join(filter(None, (uses.get(option.dest, ""),
                                           f"Default: {code(option.default)}." if option.default else ""))))
                for option in options]
        listing = table(("Option", "What it does"), rows)
        if words < 100:     # plainer drafts keep the full list one click away instead of in the reader's path
            out.append(f"<details>\n<summary>{say('options_summary', words, count=plural(len(options), 'option'))}</summary>\n\n"
                       + listing + "\n\n</details>")
        else:
            out.append("Command-line options:")
            out.append(listing)
    if not entry and scan.python.modules:
        example = import_example(scan)
        if example:
            out.append("Import it from your own Python code:")
            out.append(fenced(example, "python"))
    if scan.metadata.npm_scripts:
        out.append("npm scripts: " + ", ".join(code(f"npm run {name}") for name in scan.metadata.npm_scripts))
    return out


def _configuration(scan: ProjectScan) -> list[str]:
    out = []
    if scan.python.env_vars:
        defaults = env_defaults(scan)
        out.append("It reads these environment variables: " + ", ".join(
            code(name) + (f" (default {code(defaults[name])})" if name in defaults else "") for name in scan.python.env_vars) + ".")
    files = sorted(path.name for path in scan.listing.files
                   if len(path.parts) == 1 and path.name.lower() not in NOT_CONFIG and path.name.lower().endswith(CONFIG_SUFFIXES))
    if files:
        out.append("Configuration files in the project folder: " + ", ".join(code(name) for name in files) + ".")
    named = [(name, constant, path) for name, constant, path in scan.python.settings_files if name not in files]
    if named:
        out.append("Saved settings go in " + "; ".join(
            f"{code(name)} ({code(constant)} in {code(path)})" for name, constant, path in named)
            + " in the project folder. " + ("The file appears" if len(named) == 1 else "Each file appears")
            + " only once settings have been saved.")
    if not out:
        out.append("There is nothing to configure" + (" beyond the command-line options under Usage." if scan.python.options
                                                      else ": no environment variables or configuration files."))
    return out


def _structure(scan: ProjectScan, words: int = 100) -> list[str]:
    rows = [(code(visible(folder) + "/"), brief(folder_summary(scan, PurePosixPath(folder)))) for folder in _top_folders(scan)]
    rows += [(code(visible(path.name)), brief(file_summary(scan, path))) for path in scan.listing.files if len(path.parts) == 1]
    out = [say("structure_intro", words)] + ([table(("Path", "What it is"), rows)] if rows else [])
    out.append(fenced("\n".join(scan.listing.tree), "text"))
    return out


def _fits_together(scan: ProjectScan) -> str:
    """How It Works from detail 41 to 120: where the program starts, how it is used, what each top-level folder does."""
    sentences = []
    if scan.entry_point:
        how = ("which opens a window, or works on the command line when given arguments"
               if scan.has_window and scan.has_command_line else
               "which opens a window" if scan.has_window else
               "which you run from the command line" if scan.has_command_line else "")
        sentences.append(f"You start the program with {code(visible(scan.entry_point))}" + (f", {how}." if how else "."))
    folders = sorted({path.parts[0] for path in scan.listing.files if len(path.parts) > 1}, key=str.lower)
    parts = []
    for folder in folders:
        if folder.lower() in TEST_FOLDERS:
            continue
        role = shorten(folder_role(scan, folder), FITS_CHARS).rstrip(".")
        if role:
            parts.append(f"{code(visible(folder) + '/')} ({role[:1].lower() + role[1:]})")
    if parts:
        joined = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
        sentences.append(f"The work is split between {joined}.")
    tests = next((folder for folder in folders if folder.lower() in TEST_FOLDERS), "")
    if tests:
        sentences.append(f"The automated checks are in {code(visible(tests) + '/')}.")
    return ("**How it fits together:** " + " ".join(sentences)) if sentences else ""


def _how_it_works(scan: ProjectScan, detail: int = 100) -> list[str]:
    python = scan.python
    modules = [module for module in python.modules if not module.error and not is_test_path(module.path)]
    if not modules:
        return ["The project has no Python modules to describe; see Project Structure for its files."]
    out = []
    listed = detail > MODULE_TABLE_FROM      # below it, the guide already gives one row or bullet per file
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    if entry:
        uses = sorted(module_links(scan).get(entry.path, ()))
        sentence = f"The program starts in {code(entry.path)}"
        sentence += (", which imports " + ", ".join(code(path) for path in uses) + "." if uses else ".")
        out.append(sentence + (" The modules below do the rest of the work." if len(modules) > 1 and listed else ""))
    if BAND < detail <= MODULE_TABLE_FROM:   # the Tour below it says only what, how, and what for
        overview = _fits_together(scan)
        if overview:
            out.append(overview)
    if detail > BAND:       # what the code does, read from it: the steps of a run, then what it touches
        steps = run_steps(scan)
        if steps:
            out.append("### What happens when you run it\n\n" + steps)
        out.append(touched(scan))
    if detail <= BAND:      # broad READMEs: the guide's tour replaces the module and library lists
        return out or [f"The project has {plural(len(modules), 'Python module')}; raise the detail level for a file-by-file guide."]
    if listed:
        rows = [(code(visible(module.path)), brief(module_summary(scan, module))) for module in modules[:MAX_MODULES_LISTED]]
        out.append(table(("Module", "Role"), rows))
        if len(modules) > MAX_MODULES_LISTED:
            out.append(f"{len(modules) - MAX_MODULES_LISTED} more modules are listed in README_ANALYSIS.md.")
    stdlib = sorted(name for name in python.app_imports if name in set(python.stdlib_imports) and name != "__future__")
    if stdlib:
        out.append("From the standard library it uses " + _and(code(name) for name in stdlib) + ".")
    if python.external_imports:
        out.append("Outside the standard library it imports " + _and(code(name) for name in python.external_imports) + ".")
    return out


def _testing(scan: ProjectScan, words: int = 100) -> list[str]:
    meta = scan.metadata
    if not meta.test_command:
        return [say("no_tests", words)]
    files = [module.path for module in scan.python.modules if is_test_path(module.path) and module.test_count]
    out = [say("testing_intro", words), fenced(meta.test_command, "bash"),
           say("test_count", words, count=f"{plural(meta.test_functions, 'test')} in {plural(meta.test_files, 'test file')}")]
    if files:
        out.append(table(("Test file", "Tests"), [(code(visible(path)), str(scan.module(path).test_count)) for path in files]))
    return out


def _version_history(scan: ProjectScan) -> list[str]:
    meta = scan.metadata
    first = []
    if meta.version:
        first.append(f"This is version {code(meta.version)}.")
    first.append(f"Every release is described in {code(meta.changelog)}, newest first." if meta.changelog else "No changelog was found.")
    out = [" ".join(first)]
    if meta.changelog_recent:
        out.append("Recent releases:\n\n" + "\n".join(f"- {entry}" for entry in meta.changelog_recent))
    return out


def _author(scan: ProjectScan) -> list[str]:
    meta = scan.metadata
    if not meta.author:
        return []
    line = "Written by " + meta.author + (f" at {meta.affiliation}" if meta.affiliation else "") + "."
    if meta.repository_url:
        line += f" The source is at {meta.repository_url}."
    return [line]


def _navigation(scan: ProjectScan) -> str:
    """Real paths to consult next; do not invent support channels or external links."""
    rows = []
    if scan.entry_point:
        rows.append((code(scan.entry_point), "Start here to run the program; see Usage for arguments."))
    if scan.metadata.changelog:
        rows.append((code(scan.metadata.changelog), "Release history and changes."))
    for path in ("docs/README.md", "docs/README_STANDARD.md", "docs/CONTRIBUTING.md",
                 "CONTRIBUTING.md", "SECURITY.md", "docs/SECURITY.md"):
        found = next((item for item in scan.listing.files if item.as_posix() == path), None)
        if found is not None:
            what = (folder_summary(scan, found.parent, counts=False) if found.name.lower() == "readme.md"
                    else file_summary(scan, found))
            what = brief(what) if what else "Project documentation or guidance."
            rows.append((code(path), what if what.endswith((".", "…", "!", "?")) else what + "."))
    if scan.metadata.test_command:
        rows.append((code(scan.metadata.test_command), "Run the project's automated checks."))
    if not rows:
        return ""
    return "### Where to go next\n\n" + table(("Where", "Why"), rows)


def _license_unverified(scan: ProjectScan) -> bool:
    """No license was found, but the project names a repository this copy is not inside, so its license could not be read."""
    return not scan.license_file and bool(scan.metadata.repository_url) and scan.repository_path is None


def _license(scan: ProjectScan, words: int) -> list[str]:
    if _license_unverified(scan):
        return [say("license_unverified", words, url=scan.metadata.repository_url)]
    if not scan.license_file:
        return [say("no_license", words)]
    if scan.license_inherited:
        return [say("inherited_license", words, path=code(scan.license_file))]
    return [f"See {code(scan.license_file)}."]


def build_readme(scan: ProjectScan, options: ReadmeOptions | None = None) -> DraftReadme:
    options = options or ReadmeOptions()
    words = options.wording
    guide = reading_guide(scan, options.detail, describe="Overview" not in options.selected)
    notes = technical_notes(scan, words)
    meta = scan.metadata
    description, source = describe(scan)      # the project's own words, else what its code does
    composed = source == "code"
    if description and not composed and len(description.split()) < SHORT_DESCRIPTION:
        addition = overview_addition(scan)
        description = description + (" " + addition if addition else "")
    features = _features(scan, words, glance="Overview" in options.selected)
    quick = _quick_start(scan, words)
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    limits = statements(entry.sections.get("Known limitations", "")) if entry else []
    if meta.python_requires and "Requirements" in options.selected:
        limits = [limit for limit in limits if not VERSION_REQUIREMENT.search(limit)]     # Requirements says it
    unfinished = code_notes(scan)
    if unfinished:      # what the authors left unfinished, from their own TODO and FIXME comments
        limits = limits + unfinished
    if len(limits) > 1:
        limits = ["\n".join(f"- {item}" for item in limits)]
    installation = _installation(scan, words)
    usage = _usage(scan, words)
    requirements = _requirements(scan)
    author = _author(scan)
    navigation = _navigation(scan)
    content: dict[str, tuple[list[str], str]] = {       # title: (blocks, to-do text or "")
        "Overview": (([description] if description else []) + [_glance(scan, words)],
                     "" if description else "Say in two or three sentences what the project is for and who uses it."),
        "Quick Start": (quick, "" if quick else "List the steps from a fresh copy to a running program."),
        "Features": (["\n".join(f"- {item}" for item in features)] if features else [],
                     "" if len(features) >= MIN_FEATURES else "List what the project does for its user."),
        "Requirements": (["\n".join(f"- {item}" for item in requirements)] if requirements else [],
                         "" if requirements else "List what is needed to run the project."),
        "Installation": (installation, "" if installation else "Explain how to install the project."),
        "Usage": (usage, "" if usage else "Show how to run or use the project."),
        "Configuration": (_configuration(scan), ""),
        "Project Structure": (_structure(scan, words), ""),
        "How It Works": (([guide, navigation, notes] if guide and options.detail <= BAND      # the Tour comes first
                          else _how_it_works(scan, options.detail) + [navigation, guide, notes]), ""),
        "Testing": (_testing(scan, words), ""),
        "Known Limitations": (limits, "" if limits else "Record what the project does not do or does not handle."),
        "Version History": (_version_history(scan), ""),
        "Author": (author, "" if author else "Name the author or maintainer."),
        "License": (_license(scan, words), ""),
    }
    sections: list[tuple[str, list[str]]] = []
    todos = []
    for title in options.selected:
        blocks, todo_text = content[title]
        body = [block for block in blocks if block]
        if todo_text:
            body.append(todo(todo_text))
            todos.append(title)
        sections.append((title, body))
    words_used = glossary("\n".join(block for _title, body in sections for block in body), words)
    if words_used:
        overview = next((body for title, body in sections if title == "Overview"), None)
        if overview is not None:
            overview.append(words_used)
        else:
            sections.insert(0, ("", [words_used]))
    blocks, problems = kept_blocks(read_text(scan.root / "README.md")) if scan.has_readme else ((), ())
    problems = list(problems)
    dropped = set()
    for block in place(sections, blocks):
        if block.section in TITLES:
            dropped.add(block.name)
            problems.append(f"block {block.name}: its section, {block.section}, is left out of this draft")
        else:
            sections.append((block.section, [block.text]))
    header = f"<!-- Draft written by {APP_NAME} v{APP_VERSION} on {scan.created}. " \
             "Review it, fill in any To do, then save it as README.md. -->"
    byline = " · ".join(part for part in (f"Version {meta.version}" if meta.version else "", meta.author, meta.affiliation) if part)
    rendered = {title: "\n\n".join([f"## {title}"] + body) for title, body in sections if title}
    preamble = "\n\n".join(block for title, body in sections if not title for block in body)
    if options.template:
        template = load_template(options.template)
        placed = placed_sections(template, [title for title, _body in sections if title])
        contents = "**Contents:** " + " · ".join(f"[{title}](#{slug(title)})" for title in placed)
        text = header + "\n\n" + render(template, f"# {scan.name}", byline, contents + ("\n\n" + preamble if preamble else ""),
                                          rendered)
    else:
        listed = [title for title, _body in sections if title]
        out = [header, "", f"# {scan.name}", ""]
        if byline:
            out += [byline, ""]
        out += ["**Contents:** " + " · ".join(f"[{title}](#{slug(title)})" for title in listed), ""]
        if preamble:
            out += [preamble, ""]
        for title in listed:
            out += [rendered[title], ""]
        text = "\n".join(out)
    derived = tuple(title for title, made in (("Overview", composed and bool(description)), ("Quick Start", bool(quick)),
                                              ("Features", bool(features)), ("How It Works", entry is not None),
                                              ("Known Limitations", bool(unfinished))) if made)
    return DraftReadme(text, tuple(todos), tuple(title for title in options.selected if title in derived),
                       tuple(block.name for block in blocks if block.name not in dropped),
                       tuple(problems))
