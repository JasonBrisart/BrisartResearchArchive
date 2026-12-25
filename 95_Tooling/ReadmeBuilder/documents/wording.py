"""
File: documents/wording.py

Purpose
-------
Set how technical a README draft sounds, at one of 201 positions from 0 (plain terms, for someone
  who has never used a terminal) to 200 (technical terms, for a developer). It works like the
  detail slider in documents/guide.py: five 40-position bands, each with its own voice for the
  draft's fixed sentences, and within the bands a word-by-word change, so moving one tick can add
  or remove one explanation or one technical note. Position 100, the default, writes the standard
  wording with nothing added.

Communication / relationships
-----------------------------
Imports version.py (APP_NAME, APP_VERSION), project/scan.py (ProjectScan), project/files.py
  (EXCLUDED_DIRS), project/python_code.py (limits and is_test_path), documents/purpose.py
  (detect_purposes), documents/markdown.py (code, table), and, when technical notes are written,
  documents/narrative.py (description, imported at call time because narrative.py imports this
  module). Imported by documents/readme.py
  (say, glossary, technical_notes, described), documents/folders.py and documents/guide.py
  (described), documents/narrative.py (described, third_person, IMPERATIVES, COORDINATED),
  gui/window.py (describe_level), and
  tests/test_wording.py.

Settings / parameters
---------------------
band_of(level): (level - 1) // BAND for 1-200, capped at 4; level 0 counts as the first band.
  VOICES: 0 Plain, 1 Everyday, 2 Balanced, 3 Technical, 4 Specialist.
say(key, level, **values) returns the PHRASES entry for that key in the level's voice, with the
  values filled in. Every voice is written as ordinary sentences for a reader; how a fact was found
  (which file, which syntax-tree rule) belongs in the Technical notes and README_ANALYSIS.md, never in
  the sections themselves, so the Technical and Specialist voices use exact terms without reading
  like a scan log. Every voice states the same fact with the same certainty: a plainer voice may
  drop a detail, but never makes a claim stronger than the scan supports (the offline
  phrases say the code is made to work without a network, not that it cannot reach one, and
  test_count says the tests were counted, not run). An empty string adds nothing.
glossary(text, level) returns a "Words used in this README" table, or "" at 100 and above. It
  lists, alphabetically, every TERMS entry whose rank is at or above the level and whose pattern
  occurs in the prose of text (fenced code blocks are left out, since a word that only appears in a
  command or the folder tree is not one the reader has to understand), so sliding left explains
  more words, the most technical ones first. The table sits in a collapsed <details> block under
  its heading, so it does not push Quick Start down the page. Ranks run
  from 10 to 98.
technical_notes(scan, level) returns a "Technical notes" list, or "" at 100 and below. It holds
  every NOTES entry whose threshold is at or below the level and that has something to say for
  this project; thresholds are 101, 105, 110, ... 200.
describe_level(level) is the line the window shows under the slider.
described(text) turns a summary written as an instruction, as module docstrings often are ("Run
  ReadmeBuilder from the command line."), into a description ("Runs ReadmeBuilder from the command
  line."), for tables that say what a file is. Only a first word in IMPERATIVES or IRREGULAR (be,
  have, do, go) is changed, and not when "of" or "and" follows it ("Set of helpers"). In a
  summary whose first word changed, a verb from the same lists joined on by "and", "or", or
  "then" (COORDINATED) changes with it, so "Decide which files ..., and draw the tree" reads
  "Decides ..., and draws the tree", never half one voice and half the other; so does a verb opening
  the clause after a colon. Such a verb needs a
  word after it other than "of", "and", or "or", so nouns such as "its path and name." stay.

Edge cases
----------
A level outside 0-200 raises ValueError. Terms are matched case-insensitively as whole words in
  the finished draft outside fenced code blocks; inline code and tables count. A note with nothing to report for a project (no environment variables, no changelog) is
  left out, so neighbouring positions can give the same draft. Crossing into a plainer voice can
  shorten the word list by a word or two, because the plainer sentences stop using those words.

Known limitations
-----------------
Only the draft's fixed sentences change voice; text taken from the project's own files (module
  summaries, Known limitations, option help) is quoted as written. The word list has 45 terms and
  there are 21 notes, so not every position differs: small or sparsely documented projects reach
  plateaus, as with the detail slider.

Examples
--------
From the folder containing run.py:
    from documents.wording import describe_level, say
    print(describe_level(30))
    print(say("no_tests", 30))
"""

from __future__ import annotations

import re

from documents.markdown import code, table
from documents.purpose import detect_purposes
from project.files import EXCLUDED_DIRS
from project.python_code import MAX_MODULES, MAX_SOURCE_BYTES, is_test_path
from project.scan import ProjectScan
from version import APP_NAME, APP_VERSION

MAX_LEVEL = 200
FENCE = re.compile(r"^(`{3,})[^\n]*\n.*?^\1[ \t]*$", re.MULTILINE | re.DOTALL)
BAND = 40
DEFAULT = 100

VOICES = (
    ("Plain", "Everyday words with explanations, for someone who has never used a terminal."),
    ("Everyday", "Plain sentences with the common technical words kept and explained."),
    ("Balanced", "The standard wording: short, exact, and readable by most people."),
    ("Technical", "Exact terms in ordinary sentences, with technical notes on how each fact was found, for a developer."),
    ("Specialist", "Every detail and limit spelled out, for someone auditing the project."),
)

# key: (Plain, Everyday, Balanced, Technical, Specialist). Balanced is the original wording.
PHRASES = {
    "install_nothing": (
        "There is nothing else to download: everything it needs comes with Python.",
        "Nothing else to install: it only uses what comes with Python.",
        "Nothing else to install: the code uses only the standard library.",
        "Nothing else to install: it uses only the Python standard library.",
        "Nothing else to install: it uses only the Python standard library, with no third-party packages.",
    ),
    "installation_none": (
        "There is nothing to set up beyond Python itself. Copy the project folder anywhere on your computer and start it from there.",
        "Nothing to install beyond Python. Copy the project folder anywhere and run it from there.",
        "Nothing to install beyond Python. Copy the project folder and run it from there.",
        "There is no install step. It uses only the standard library, so it runs from wherever the folder is.",
        "There is no install step and nothing to pip install. It uses only the standard library, so it runs from wherever the folder is.",
    ),
    "stdlib_feature": (
        "Needs only Python itself; there is nothing extra to download",
        "Written in Python, using only what comes with Python; nothing extra to install",
        "Written in Python with the standard library only; nothing to install",
        "Pure Python on the standard library; no third-party packages",
        "Pure Python on the standard library, with no third-party packages to install or audit",
    ),
    "offline_feature": (
        "Made to work without the internet: none of its code brings in Python's networking tools by name",
        "Made to work without an internet connection: none of its code imports a network module by name",
        "Works offline: none of its code imports a network module",
        "Works offline: its code imports no network modules",
        "Works offline: its code imports no network modules (socket, ssl, http, urllib, and the like)",
    ),
    "network_glance": (
        "made to work offline (no networking tools named in its code)",
        "works offline (imports no network module)",
        "works offline (imports no network module)",
        "works offline (imports no network module)",
        "works offline (imports no network module)",
    ),
    "window_and_cli_step": (
        "Start it with {command}. A window opens; or, to skip the window, type the extra words shown under Usage after the command.",
        "Run {command} to open the window, or add the options under Usage to use it without the window.",
        "Run {command} to open the window, or give it arguments to use the command line (see Usage).",
        "Run {command} with no arguments to open the window, or pass arguments to use it from the command line (see Usage).",
        "Run {command} with no arguments to open the window, or pass arguments to use it from the command line (see Usage).",
    ),
    "check_works": (
        "To make sure everything works, type {command}. It runs the project's own checks and reports any problems.",
        "Check that everything works by running {command}.",
        "Check that everything works: {command}.",
        "Run the test suite with {command}.",
        "Run the test suite with {command}; it exits with status 0 when every test passes.",
    ),
    "no_tests": (
        "This project does not come with automatic checks of its own.",
        "No automated tests come with this project.",
        "No automated tests were found.",
        "No test files were found.",
        "No test files were found (nothing under tests/ or test/, and no test_*.py or *_test.py).",
    ),
    "no_license": (
        "This project does not include a license, which is the document saying how you may use and share it.",
        "No license file is included with this project, so the terms of use are not stated here.",
        "No license file is included with this project.",
        "No license file is included with this project, so its terms of use are not stated.",
        "No license file is included with this project or its repository, so its terms of use are not stated.",
    ),
    "inherited_license": (
        "See {path}. That license covers the whole collection of projects this one belongs to.",
        "See {path}, the license for the repository this project is part of.",
        "See {path}, the license of the repository this project is part of.",
        "The project has no license file of its own; the repository's license, {path}, covers it.",
        "The project has no license file of its own; the repository's license, {path}, covers it.",
    ),
    "test_count": (
        "The project comes with {count}. They were counted by reading the files, not run; the command above runs them and shows whether they pass.",
        "{count}, counted from the source and not run; the command above runs them and reports whether they pass.",
        "{count}, counted from the source, not run here.",
        "{count}. This README counts them but does not record a run; the command above runs them.",
        "{count}. This README counts them but does not record a run; the command above runs them.",
    ),
    "license_unverified": (
        "No license file was found in this copy of the project. The license may be in the main repository at {url}.",
        "No license file was found in this copy; the repository at {url} may hold one.",
        "No license file was found in this copy, which is not inside its repository; see {url}.",
        "This copy has no license file and is not inside its repository, so the repository's license could not be checked; see {url}.",
        "This copy has no license file and is not inside its repository, so the repository's license could not be checked; see {url}.",
    ),
    "options_summary": (
        "All {count} (click to show)",
        "All {count}",
        "All {count}",
        "All {count}",
        "All {count}",
    ),
    "glossary_summary": (
        "Show the {count} words this README explains",
        "Show {count} explained words",
        "{count} words",
        "{count} words",
        "{count} words",
    ),
    "usage_intro": (
        "Open a terminal (the window where you type commands) in the project folder, then type:",
        "In a terminal opened in the project folder, run:",
        "",
        "",
        "",
    ),
    "testing_intro": (
        "The project can check itself. To run those checks, type this in a terminal in the project folder:",
        "To run the project's automated tests, use:",
        "",
        "",
        "",
    ),
    "structure_intro": (
        "Here is what each file and folder is for. To use the project you only need the ones named in Quick Start.",
        "What each file and folder is for:",
        "",
        "",
        "",
    ),
}

# (rank, word, pattern, plain explanation). A term is explained at every level at or below its rank.
TERMS = (
    (98, "syntax tree", r"syntax tree|\bast\b", "The structure Python builds when it reads code, used to find things without running it."),
    (96, "signature", r"\bsignatures?\b", "The name of a function together with the inputs it takes."),
    (94, "method", r"\bmethods?\b", "A function that belongs to a class."),
    (92, "class", r"\bclass(?:es)?\b", "A blueprint in the code that groups related data and functions."),
    (90, "argparse", r"\bargparse\b", "The part of Python that reads the extra words typed after a command."),
    (88, "sys.argv", r"sys\.argv", "The list of words typed after a command, as the program sees them."),
    (86, "docstring", r"\bdocstrings?\b", "A description written at the top of a file or function in Python code."),
    (84, "tkinter", r"\btkinter\b", "The part of Python that draws windows, buttons, and menus."),
    (82, "unittest", r"\bunittest\b", "Python's built-in tool for running automated tests."),
    (80, "pytest", r"\bpytest\b", "A popular add-on tool for running automated tests in Python."),
    (78, "standard library", r"standard[- ]library", "The collection of tools that comes with every Python installation."),
    (76, "entry point", r"entry point", "The file you start to run the program."),
    (74, "environment variable", r"environment variables?", "A setting stored by the operating system that a program can read."),
    (72, "network module", r"network modules?", "Code that lets a program send or receive data over a network or the internet."),
    (70, "third-party", r"third-party", "Made by someone else and installed separately, not part of Python."),
    (68, "dependency", r"\bdependenc(?:y|ies)\b", "Another piece of software a program needs in order to run."),
    (66, "module", r"\bmodules?\b", "One Python file, holding part of a program."),
    (64, "function", r"\bfunctions?\b", "A named set of instructions in the code that does one job."),
    (62, "JSON", r"\bjson\b", "A plain-text file format for structured data that programs can read easily."),
    (60, "manifest", r"\bmanifest\b", "A file listing facts about something, written for other programs to read."),
    (58, "pip", r"\bpip\b", "The command that downloads and installs Python add-ons."),
    (56, "requirements.txt", r"requirements\.txt", "A file listing the Python add-ons a project needs."),
    (54, "pyproject.toml", r"pyproject\.toml", "A settings file describing a Python project and what it needs."),
    (52, "repository", r"\brepositor(?:y|ies)\b", "The online or shared place where a project's files and history are kept."),
    (50, "changelog", r"\bchangelog\b", "A file recording what changed in each version."),
    (48, "version", r"\bversions?\b", "A number such as 1.4.0 that identifies one release of the project."),
    (46, "option", r"\boptions?\b", "An extra word, usually starting with --, that changes what a command does."),
    (44, "argument", r"\barguments?\b", "Extra words typed after a command, such as a folder name."),
    (42, "Markdown", r"\bmarkdown\b", "A simple way of formatting text with symbols such as # for headings; README files use it."),
    (40, "README", r"\breadme\b", "The first document to read about a project, explaining what it is and how to use it."),
    (38, "license", r"\blicen[cs]e\b", "The document that says how you may use, change, and share a project."),
    (36, "test", r"\btests?\b", "An automatic check that part of the program still does what it should."),
    (34, "command line", r"command[- ]line", "Using a program by typing commands instead of clicking."),
    (32, "terminal", r"\bterminal\b", "The window where you type commands (Command Prompt or PowerShell on Windows)."),
    (30, "Python", r"\bpython\b", "The programming language this project is written in; it must be installed to run it."),
    (28, "script", r"\bscripts?\b", "A file of instructions a computer can run."),
    (26, "folder tree", r"folder tree", "A drawing of which files are inside which folders."),
    (24, "configuration", r"\bconfiguration\b", "Settings that change how a program behaves."),
    (22, "offline", r"\boffline\b", "Without an internet connection."),
    (20, "install", r"\binstall\b", "To put a program or add-on on your computer so it can be used."),
    (18, "window", r"\bwindow\b", "The program's on-screen view with buttons, used with the mouse."),
    (16, "code", r"\bcode\b", "The written instructions that make up a program."),
    (14, "draft", r"\bdraft\b", "A first version of a document, meant to be checked and edited."),
    (12, "folder", r"\bfolders?\b", "A container for files on your computer, also called a directory."),
    (10, "file", r"\bfiles?\b", "A single document or piece of data saved on your computer."),
)


def _check(level: int) -> None:
    if type(level) is not int or not 0 <= level <= MAX_LEVEL:
        raise ValueError(f"wording level must be an integer from 0 to {MAX_LEVEL}")


def band_of(level: int) -> int:
    _check(level)
    return 0 if level == 0 else min((level - 1) // BAND, len(VOICES) - 1)


def say(key: str, level: int = DEFAULT, **values) -> str:
    return PHRASES[key][band_of(level)].format(**values)


def glossary(text: str, level: int) -> str:
    _check(level)
    if level >= DEFAULT:
        return ""
    prose = FENCE.sub("", text)     # words only inside code blocks are commands, not reading the draft asks of anyone
    rows = sorted(((word, meaning) for rank, word, pattern, meaning in TERMS
                   if rank >= level and re.search(pattern, prose, flags=re.IGNORECASE)), key=lambda row: row[0].lower())
    if not rows:
        return ""
    return ("### Words used in this README\n\n<details>\n<summary>" + say("glossary_summary", level, count=len(rows))
            + "</summary>\n\n" + table(("Word", "What it means"), rows) + "\n\n</details>")


def _list(names) -> str:
    return ", ".join(code(name) for name in names)


def _notes(scan: ProjectScan) -> list[tuple[int, str]]:
    python, meta = scan.python, scan.metadata
    app = [module for module in python.modules if not module.error and not is_test_path(module.path)]
    from documents.narrative import description as describe     # narrative.py imports this module; read it at call time
    description, source = describe(scan)
    entry = scan.module(scan.entry_point) if scan.entry_point else None
    stdlib = sorted(name for name in python.app_imports if name in set(python.stdlib_imports) and name != "__future__")
    declaring = sorted({module.path for module in app if module.options})
    purposes = detect_purposes(scan)
    reasons = []
    if entry:
        reasons = (["it has a main block"] if entry.has_main_block else []) + \
                  (["its name is a conventional entry-point name"] if not entry.has_main_block else [])
    return [
        (101, "Nothing was run: every statement here comes from reading the project's files."),
        (105, "The overview is written from what the code does: no file describes the project." if source == "code"
              else f"The overview comes from {code(source)}." if description and source else ""),
        (110, f"Entry point: {code(scan.entry_point)}, chosen because {' and '.join(reasons)}"
              + (f"; other candidates: {_list(python.entry_points[1:])}." if len(python.entry_points) > 1 else ".")
              if entry else ""),
        (115, "The window is detected from a tkinter import in non-test code, the command line from argparse "
              "or sys.argv; a main block alone does not count." if app else ""),
        (120, f"The Python requirement ({meta.python_requires}) comes from {meta.sources.get('python_requires', 'the project')}."
              if meta.python_requires else ""),
        (125, f"{len(scan.listing.files)} files were described; folders named {_list(sorted(EXCLUDED_DIRS)[:6])} "
              "and similar were not entered."),
        (130, f"{len(python.modules)} Python modules were parsed" + (f" and {python.not_analyzed} were past the limit."
              if python.not_analyzed else "; none were past the limit.") if python.modules else ""),
        (135, f"Standard-library modules imported by non-test code: {_list(stdlib)}." if stdlib else ""),
        (140, f"Internal imports (the project's own modules and folders): {_list(python.internal_imports)}."
              if python.internal_imports else ""),
        (145, "Third-party imports are a guess: anything neither standard library nor internal"
              + (f" ({_list(python.external_imports)})." if python.external_imports else "; none were found.") if app else ""),
        (150, f"Tests are functions whose names start with test in test files: {meta.test_functions} in "
              f"{meta.test_files} files." if meta.test_files else ""),
        (155, "Identity: " + ", ".join(f"{key} from {code(value)}" for key, value in sorted(meta.sources.items())
                                       if key in ("name", "version", "author", "affiliation", "repository_url")) + "."
              if any(key in meta.sources for key in ("name", "version", "author")) else ""),
        (160, f"Version history is read from the level-2 headings of {code(meta.changelog)} "
              f"({len(meta.changelog_recent)} shown)." if meta.changelog else ""),
        (165, f"{len(python.options)} command-line options were read from literal add_argument calls in "
              f"{_list(declaring)}." if python.options else ""),
        (170, f"Environment variables read by literal name: {_list(python.env_vars)}." if python.env_vars else ""),
        (175, f"Skipped while scanning: {scan.listing.skipped_links} symbolic links, {scan.listing.unreadable_folders} "
              "unreadable folders." if scan.listing.skipped_links or scan.listing.unreadable_folders else ""),
        (180, f"The offline statement is based on imports written by name; a module loaded with {code('__import__')} "
              f"or {code('importlib')}, or code run through {code('exec')}, is not seen." if app else ""),
        (185, "Module roles come from the Purpose section of each module's header, else its docstring's first "
              "paragraph." if app else ""),
        (190, f"Limits: files over {MAX_SOURCE_BYTES:,} bytes are not parsed, at most {MAX_MODULES} modules are "
              "analyzed, and files are read as UTF-8 with invalid bytes replaced." if python.modules else ""),
        (195, "Project type evidence: " + "; ".join(f"{purpose.label} ({', '.join(purpose.evidence)})"
                                                    for purpose in purposes) + "." if purposes else ""),
        (200, f"Scanned {scan.created} by {APP_NAME} {APP_VERSION}."),
    ]


NOTE_THRESHOLDS = (101,) + tuple(range(105, MAX_LEVEL + 1, 5))


def technical_notes(scan: ProjectScan, level: int) -> str:
    _check(level)
    if level <= DEFAULT:
        return ""
    lines = [f"- {text}" for threshold, text in _notes(scan) if threshold <= level and text]
    return "### Technical notes\n\n" + "\n".join(lines) if lines else ""


def describe_level(level: int) -> str:
    """The line under the wording slider: the voice and what the position adds."""
    _check(level)
    name, intent = VOICES[band_of(level)]
    if level < DEFAULT:
        count = sum(1 for rank, *_rest in TERMS if rank >= level)
        extra = f"Explains up to {count} common words where they appear."
    elif level > DEFAULT:
        count = sum(1 for threshold in NOTE_THRESHOLDS if threshold <= level)
        extra = f"Adds up to {count} of {len(NOTE_THRESHOLDS)} technical notes."
    else:
        extra = "Standard wording; no word list and no technical notes."
    return f"{level}: {name}. {intent} {extra}"


IMPERATIVES = frozenset("""add answer apply ask build call carry check choose collect compare compute convert
    copy count create decide define describe draw emit explain extract fetch filter find format generate give
    hand handle hold infer keep lay list load make manage mark match measure merge move name open parse pass
    print produce provide put rank read record refuse register remove render replace report resolve restore
    return run save scan select send serve set show sort split stage start stop store track turn update use
    validate verify watch wrap write treat read search skip leave omit include exclude publish discover
    reuse""".split())
IRREGULAR = {"be": "is", "have": "has", "do": "does", "go": "goes"}


def third_person(verb: str) -> str:
    """verb as it reads after \"it\": run -> runs, do -> does, copy -> copies; capitalised when verb was."""
    lowered = verb.lower()
    if lowered in IRREGULAR:
        word = IRREGULAR[lowered]
    elif lowered.endswith(("s", "sh", "ch", "x", "z", "o")):
        word = lowered + "es"
    elif lowered.endswith("y") and lowered[-2:-1] not in "aeiou":
        word = lowered[:-1] + "ies"
    else:
        word = lowered + "s"
    return word[:1].upper() + word[1:] if verb[:1].isupper() else word


COORDINATED = re.compile(r"(,? (?:and|or|then) |: )([A-Za-z]+)(?= [\w(\"'`])")


def described(text: str) -> str:
    """A summary written as an instruction ("Run the tool.") turned into a description ("Runs the tool.").

    Only a first word in IMPERATIVES (or be, have, do, go) followed by something other than "of" or
    "and" is changed (or by "and" and a second such verb: "Read and parse X" reads "Reads and parses X"), so a noun phrase such as "Set of helpers" or "Python source" is left alone.
    In a summary that was changed, a verb from the same lists joined on by "and", "or", or "then",
    or opening the clause after a colon ("Treat X as Y: use every Z"), is changed too, so "Decide which files ..., and draw the tree" reads "Decides ..., and draws
    the tree" instead of mixing the two voices. Only a word with another word after it is changed,
    and not when that word is "of", "and", or "or", so the nouns in "its path and name." and "a
    path and list of files" are left alone.
    """
    words = text.split(" ", 2)
    first = words[0]
    paired = (len(words) == 3 and words[1] == "and"      # "Read and parse X": two verbs, not a noun pair
              and words[2].split(" ", 1)[0].lower() in IMPERATIVES and " " in words[2]
              and words[2].split(" ", 2)[1].lower().strip(",.;:") not in ("of", "and", "or"))
    if (len(words) < 2 or not first[:1].isupper() or first.lower() not in IMPERATIVES | set(IRREGULAR)
            or (words[1].lower().strip(",.;:") in ("of", "and") and not paired)):
        return text
    if paired:
        second, rest = words[2].split(" ", 1)
        words = [first, "and", third_person(second) + " " + rest]
    changed = " ".join([third_person(first)] + words[1:])

    def coordinated(match: re.Match) -> str:
        verb = match.group(2)
        after = changed[match.end():].lstrip().split(" ", 1)[0].lower()
        if verb.lower() not in IMPERATIVES | set(IRREGULAR) or after in ("of", "and", "or"):
            return match.group(0)
        return match.group(1) + third_person(verb)
    return COORDINATED.sub(coordinated, changed)
