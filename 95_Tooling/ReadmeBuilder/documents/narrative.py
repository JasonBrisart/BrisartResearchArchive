"""
File: documents/narrative.py

Purpose
-------
Turn what the code does (project/behaviour.py) into sentences a person would write. For every
  module and for the project, the author's own words are used when they say something, and the
  code's facts are used where they do not: a missing, placeholder, or one-word description, a
  module with no docstring, an option with no help text, a feature list with nothing to list. A
  sentence of the author's that the code contradicts ("Works offline." over a web request) is left
  out of the description rather than repeated. The code also adds what documentation usually
  leaves out: which files, which database, which web address, which option turns a step on. Every
  sentence is built from a fact found in the code, so nothing is invented: a function called
  save_readings that writes to an SQLite table reads "Saves readings to an SQLite database", and a
  function with neither a telling name nor a visible effect gets no sentence at all.

Communication / relationships
-----------------------------
Imports project/behaviour.py (Action, Step, effects_of), project/scan.py (ProjectScan: steps and
  touches, the trace and the resolved actions it keeps for the run), project/python_code.py
  (ModuleInfo, is_test_path), project/metadata.py (is_placeholder), documents/claims.py
  (NETWORK_KINDS, uncontradicted), documents/wording.py (COORDINATED, IMPERATIVES, described,
  third_person), and documents/markdown.py (code, table). Imported by documents/readme.py
  (Overview, Quick Start, Features, Usage and its options table, Configuration, How It Works,
  Known Limitations), documents/guide.py (the Tour and every file row), documents/folders.py (file
  and folder descriptions), documents/analysis.py (What the Code Does, and the options table),
  documents/manifest.py and documents/collection.py (the description), documents/wording.py (the
  overview's source, read at call time), and tests/test_narrative.py.

Settings / parameters
---------------------
description(scan) is (text, source) the README opens with, the first of: the project's own
  description (project/scan.py) without the sentences the code contradicts (claims.py
  uncontradicted; when only an instruction such as "Run ..." is left, none of it), unless it is a
  single word (is_vague); overview_sentence (source "code"); that single word; the entry point's
  short Purpose (ProjectScan.short_description), unless it too is one word; and last,
  overview_sentence with names, which names a library's public functions ("provides
  `moving_average` and `normalize`") when their names do not all say what they do.
module_summary(scan, module) is the author's docstring summary whenever there is one that is not a
  placeholder or a single word, else code_summary, else the single word; a test module is
  described only by its author. code_summary is built from the module's public functions
  (function_phrase): a name that starts with a verb (VERBS) gives the verb and its object
  ("save_readings" gives "Saves readings"), a verb with no object takes its first parameter
  ("normalize(values)" gives "Normalizes values"), and its effects give where from and where to
  ("to an SQLite database", "into `bundle.zip`" for INTO_VERBS); up to MAX_PARTS (3) are joined,
  and an object repeated in the next clause, or a verb that writes with no object of its own right
  after one, becomes "them" or "it". When only some names say what they do, the module "Provides"
  them all by name. The entry point's summary is "Starts the program, which" and its steps in
  short; a module of classes is "Defines `Name`, which ..." from its public methods, else their
  effects.
what_it_does(scan) is (always, optional): what the program does every run and what options add.
  Steps come from chosen_steps: every step of a main of at most SMALL_MAIN (6) calls; of a longer
  one, those that touch something (near actions) and have a telling name or docstring, and those an
  option with its own help text turns on, the first step per help text only. A step an option turns
  on is said in that option's help text, with the file or address the code adds (_place_suffix).
  A web service adds what it serves and each route it answers, with what the route's handler does.
overview_sentence(scan) is "<name> is a command-line tool that ... It can also ...", or a web
  service, desktop program, Python program, or Python library; a project with no steps uses what
  its public functions do. public_functions(scan) is every public top-level function of the
  non-test modules with its parameters; library_lines(scan) is one Features line per function,
  its call shape and what it does ("`normalize(values)`: normalizes values"), leaving out, in a
  project with an entry point, functions whose names say nothing. overview_addition(scan) is the same facts as one "It ..." sentence, which
  documents/readme.py adds to an author's description of fewer than SHORT_DESCRIPTION (12) words.
run_steps(scan) is the numbered "What happens when you run it" list, at most MAX_RUN_STEPS (8):
  what each step does, which option turns it on, and where it is in the code; written only with at
  least MIN_STEPS (2) lines. feature_lines(scan) is one line per step for Features (or per public
  function for a library, up to MAX_FEATURES). touched(scan) is the "What it reads, writes, and
  connects to" table, MAX_TOUCHED (14) rows with up to MAX_WHERE (3) code locations each;
  touched_line the Tour's one-sentence version; network_line the at-a-glance Network row. A
  pattern that matches every file (ALL_FILES: *, **/*) is "every file in", not "`*` files"; a
  function's unnamed read is left out when another row names its files; and a server created in
  one place and started in another (Flask(...) and app.run(port=...)) is one row, the one with its
  address. option_uses(scan) says what each option without help text is, from the step that
  uses it ("The SQLite database it saves to."), for the options tables of the README and the
  analysis.
  code_notes(scan) is the TODO and FIXME comments and unfinished functions, for Known Limitations;
  env_defaults(scan) each environment variable's default; example_from_options(scan) a command
  built from the positional options (python run.py <source>) with what each placeholder is;
  import_example(scan) an import line per library module.
A target is written for a reader (_place): a literal as code; an option with a default as
  "`readings.sqlite3` (change it with `--db`)", or without the note where a sentence must stay
  short; a positional option as the thing its help names ("the folder you give it") or as
  `<name>`; another option as "the file given with `--csv`"; a value only known at run time not at
  all.

Edge cases
----------
A function name that is only a verb ("upload") takes its object from what it reads ("a file"),
  or, in a library, from its first parameter. A
  verb in VERBS but too vague alone (NOT_VERBS: main, run, init, ...) gives no sentence; the
  function's effects or docstring speak instead. Articles are added to a one-word singular object
  ("writes a report") but not to a plural, a capitalised word, a word ending in -ed, -ing, or -ly,
  or a word in UNCOUNTED. A format word the verb already names is not repeated ("exports CSV", not
  "exports CSV to a CSV file").

Known limitations
-----------------
Verbs are recognised from a fixed list, so a function named in another language or with an
  uncommon verb is described by its effects alone. What the code cannot show, such as why the
  project exists and who it is for, still has to come from the author; a description written
  from the code says what the program does, which is where an author can start.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.narrative import description, run_steps
    from project.scan import scan_project, validate_root
    scan = scan_project(validate_root(Path("/path/to/project")))
    print(description(scan)[0])
    print(run_steps(scan))
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
import re

from documents.claims import NETWORK_KINDS, uncontradicted
from documents.markdown import code, table
from documents.wording import COORDINATED, IMPERATIVES, described, third_person
from project.behaviour import Action, Step, effects_of
from project.metadata import is_placeholder
from project.python_code import ModuleInfo, is_test_path
from project.scan import ProjectScan

MAX_PARTS = 3
MAX_FEATURES = 8
ALL_FILES = frozenset({"*", "**/*", "**", "*.*"})     # a pattern that matches everything: "every file", not "`*` files"
INTO_VERBS = frozenset({"pack", "bundle", "zip", "archive", "compress", "load", "insert", "merge"})
MIN_STEPS = 2
MAX_RUN_STEPS = 8
SMALL_MAIN = 6
SHORT_DESCRIPTION = 12
MAX_TOUCHED = 14
MAX_WHERE = 3
VERBS = IMPERATIVES | frozenset("""
    aggregate analyse analyze append archive authenticate average backup broadcast calculate classify clean clear
    close cluster compile compress connect convert crawl decode decompress decrypt delete deploy detect dispatch
    display download dump edit encode encrypt enqueue evaluate execute expand export fetch fit flush gather get group
    hash import index insert kill launch lex log login logout lookup map migrate modify monitor normalise normalize
    notify pack paint play plot poll post predict prepare preprocess process publish pull push query queue receive
    reduce refresh rename reset resize restart rotate sanitize sanitise scale schedule score scrape seed serialize
    serialise sign simulate spawn submit summarise summarize sum sync test tokenize train transform translate trim
    unpack unzip upload visualize visualise zip""".split())
NOT_VERBS = frozenset({"main", "init", "setup", "run", "test", "handle", "process", "do", "go"})   # too vague alone
WORDS = {"db": "database", "dir": "folder", "dirs": "folders", "cfg": "settings", "config": "settings", "img": "image",
         "imgs": "images", "msg": "message", "msgs": "messages", "info": "information", "csv": "CSV", "json": "JSON",
         "html": "HTML", "xml": "XML", "pdf": "PDF", "url": "URL", "urls": "URLs", "api": "API", "sql": "SQL",
         "id": "ID", "ids": "IDs", "ui": "UI", "gui": "GUI", "cli": "CLI", "http": "HTTP", "tsv": "TSV", "yaml": "YAML",
         "toml": "TOML", "ini": "INI", "zip": "ZIP", "md": "Markdown", "txt": "text", "args": "arguments",
         "stats": "statistics", "num": "number", "nums": "numbers", "tmp": "temporary", "src": "source"}
UNCOUNTED = frozenset({"data", "information", "output", "input", "text", "code", "metadata", "settings", "content",
                       "everything", "all", "progress", "history", "state", "status", "statistics", "evidence",
                       "markdown", "logging", "documentation", "help", "work", "it", "them", "music", "audio",
                       "feedback", "weather", "software", "traffic", "more"})
OUTPUT_VERBS = frozenset({"save", "write", "export", "store", "dump", "upload", "send", "post", "publish", "put",
                          "insert", "record", "log", "push", "submit", "notify", "archive", "backup", "persist", "emit"})
INPUT_VERBS = frozenset({"read", "load", "collect", "fetch", "get", "scan", "import", "parse", "gather", "find",
                         "download", "pull", "receive", "crawl", "scrape", "query", "lookup", "search", "open"})
FORMATS = {".csv": "a CSV file", ".tsv": "a TSV file", ".json": "a JSON file", ".html": "an HTML page", ".htm": "an HTML page",
           ".md": "a Markdown file", ".txt": "a text file", ".xml": "an XML file", ".toml": "a TOML file", ".yaml": "a YAML file",
           ".yml": "a YAML file", ".log": "a log file", ".sqlite": "an SQLite database", ".sqlite3": "an SQLite database",
           ".db": "a database file", ".zip": "a ZIP archive", ".png": "a PNG image", ".pdf": "a PDF"}
QUIET_KINDS = frozenset({"folder", "parallel", "env", "format", "table", "hashes", "route"})
_BASE = {third_person(verb): verb for verb in VERBS}
_THIRD = frozenset(_BASE)


# Targets ---------------------------------------------------------------------------------------------------------

def _options(scan: ProjectScan) -> dict:
    return {option.dest: option for option in scan.python.options}


def _flag(option) -> str:
    return next((flag for flag in option.flags if flag.startswith("--")), option.flags[0])


def _known(target: str) -> bool:
    return bool(target) and not target.startswith(("@", "$"))


def _literal(target: str) -> str:
    return target.replace("{…}", "*")


def _place(scan: ProjectScan, target: str, plain: bool = False, noun: str = "file") -> str:
    """target written for a reader, or "" when nothing useful can be said about it."""
    if not target:
        return ""
    if target.startswith("@args."):
        dest, _equals, default = target[6:].partition("=")
        option = _options(scan).get(dest)
        if option is None:
            return code(_literal(default)) if default else ""
        if option.positional:
            words = (option.help or "").lower().split()
            thing = next((word for word in words[:3] if word in ("folder", "directory", "file", "path", "url", "address")), "")
            if plain and thing:
                return f"the {'folder' if thing == 'directory' else thing} you give it"
            return code(f"<{option.dest}>")
        if default:
            return code(_literal(default)) + ("" if plain else f" (change it with {code(_flag(option))})")
        return f"the {noun} given with {code(_flag(option))}"
    if not _known(target):
        return ""
    return code(_literal(target))


def _kind_of_file(target: str, actions=()) -> str:
    """"a CSV file", "an HTML page", ... from the formats the same function writes, else from the file name."""
    for action in actions:
        if action.kind == "format" and action.detail.startswith("writes "):
            word = action.detail.split(" ", 1)[1]
            return {"HTML": "an HTML page", "JSON": "a JSON file", "CSV": "a CSV file"}.get(word, f"a {word} file")
    name = target.rpartition("=")[2] if target.startswith("@args.") else target
    return FORMATS.get(PurePosixPath(name).suffix.lower(), "") if _known(name) or target.startswith("@args.") else ""


# Phrases ---------------------------------------------------------------------------------------------------------

def _words(name: str) -> list[str]:
    name = name.split(".")[-1].strip("_")
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name)
    return [word.lower() for word in spaced.split("_") if word]


def _article(phrase: str) -> str:
    words = phrase.split()
    if len(words) != 1:
        return phrase
    word = words[0]
    if (word.lower() in UNCOUNTED or word.endswith("s") and not word.endswith("ss") or word.isupper() or word[:1].isupper()
            or word.endswith(("ed", "ing", "ly"))):
        return phrase
    return ("an " if word[:1].lower() in "aeiou" else "a ") + word


@dataclass(frozen=True)
class Phrase:
    verb: str          # base form: "save"
    rest: str          # "readings to an SQLite database"
    obj: str = ""      # the object alone, for pronouns: "readings"

    def third(self) -> str:
        """The phrase after "it": the first verb and any verb joined on by "and", "or", or "then" take an -s."""
        rest = COORDINATED.sub(lambda match: match.group(1) + third_person(match.group(2))
                               if match.group(2).lower() in VERBS else match.group(0), self.rest) if self.rest else ""
        return (third_person(self.verb) + (" " + rest if rest else "")).strip()

    def base(self) -> str:
        return (self.verb + (" " + self.rest if self.rest else "")).strip()


def verb_led(text: str) -> bool:
    """True when text starts with a verb in the form that follows "it": "Saves readings ...", "Runs ..."."""
    return text.split(" ", 1)[0].lower().strip(",.;:") in _THIRD


def first_clause(text: str) -> str:
    """A verb-led summary up to its second verb, without the full stop: "Saves X and exports Y." gives "saves X"."""
    words = text.rstrip(".").split(" ")
    for index in range(1, len(words) - 1):
        if words[index] in ("and", "then") and words[index + 1].lower().strip(",") in _THIRD:
            words = words[:index]
            break
    clause = " ".join(words).rstrip(",;:")
    return clause[:1].lower() + clause[1:]


def as_description(text: str) -> str:
    """An instruction turned into a description, for any verb in VERBS: "upload the report" reads "Uploads the report"."""
    text = text.strip()
    if not text:
        return ""
    first, _space, rest = text.partition(" ")
    if first.lower() in VERBS:
        text = Phrase(first.lower(), rest).third()
    else:
        text = described(text[:1].upper() + text[1:])
    return text[:1].upper() + text[1:]


def _name_phrase(name: str) -> tuple[str, str] | None:
    """(verb, object) from a function name that starts with a verb: save_readings gives ("save", "readings")."""
    words = _words(name)
    if not words or words[0] not in VERBS or words[0] in NOT_VERBS:
        return None
    obj = " ".join(WORDS.get(word, word) for word in words[1:])
    return words[0], _article(obj) if obj else ""


def _input(scan: ProjectScan, actions, plain: bool) -> str:
    for action in actions:
        if action.kind == "lists" and _known(action.target):
            folder = action.detail.partition("|")[2]
            where = _place(scan, folder, plain=True) if folder else ""
            pattern = _literal(action.target)
            sub = " and its subfolders" if action.detail.startswith("recursive") else ""
            if pattern in ALL_FILES:
                return f"every file in {where or 'a folder'}{sub}"
            return f"the {code(pattern)} files in {where}{sub}" if where else f"{code(pattern)} files"
    tables = sorted({action.target for action in actions if action.kind == "table" and action.detail == "reads"})
    database = next((action for action in actions if action.kind == "database"), None)
    if tables and database is not None:
        where = _place(scan, database.target, plain=plain)
        return f"the {_and([code(name) for name in tables])} table{'s' if len(tables) > 1 else ''}" + (f" in {where}" if where else "")
    for action in actions:
        if action.kind == "request" and not action.detail.startswith(("POST", "PUT", "PATCH")) and _known(action.target):
            return code(action.target)
    for action in actions:
        if action.kind == "reads" and (_known(action.target) or action.target.startswith("@args.")):
            return _place(scan, action.target, plain=plain)
    for action in actions:
        if action.kind == "format" and action.detail.startswith("reads "):
            return "a " + action.detail.split(" ", 1)[1] + " file"
    return ""


def _output(scan: ProjectScan, actions, plain: bool) -> str:
    for action in actions:
        if action.kind == "request" and action.detail.startswith(("POST", "PUT", "PATCH")) and _known(action.target):
            return code(action.target)
    database = next((action for action in actions if action.kind == "database"), None)
    if database is not None and any(action.kind == "table" and action.detail == "writes" for action in actions):
        where = _place(scan, database.target, plain=plain)
        return f"the SQLite database {where}" if where else "an SQLite database"
    for action in actions:
        if action.kind in ("writes", "archive", "log") and (action.kind != "archive" or action.detail.startswith("writes")):
            return _place(scan, action.target, plain=plain) or _kind_of_file(action.target, actions)
    return ""


def _effects_phrase(scan: ProjectScan, actions, plain: bool) -> Phrase | None:
    """What a function does from its effects alone, for one with no verb in its name."""
    output, source = _output(scan, actions, plain), _input(scan, actions, plain)
    request = next((action for action in actions if action.kind == "request" and _known(action.target)), None)
    if request is not None and request.detail.startswith(("POST", "PUT", "PATCH")):
        return Phrase("send", f"data to {code(request.target)}", "data")
    if any(action.kind == "table" and action.detail == "writes" for action in actions):
        return Phrase("save", f"data to {output}" if output else "data to an SQLite database", "data")
    if output and any(action.kind in ("writes", "archive") for action in actions):
        return Phrase("write", output, output)
    if any(action.kind == "copies" for action in actions):
        return Phrase("copy", source or "files", source or "files")
    if request is not None:
        return Phrase("fetch", code(request.target), "")
    if source:
        return Phrase("read", source, source)
    runs = [code(action.target) for action in actions if action.kind == "runs" and _known(action.target)]
    if runs:
        return Phrase("run", _and(list(dict.fromkeys(runs))), "")
    serves = next((action for action in actions if action.kind == "serves"), None)
    if serves is not None:
        return Phrase("serve", (serves.detail or "network") + " requests" + (f" on {code(serves.target)}" if _known(serves.target) else ""), "")
    return None


def phrase(scan: ProjectScan, name: str, actions, plain: bool = False) -> Phrase | None:
    """What one function does, from its name and its effects; None when neither says anything."""
    named = _name_phrase(name)
    if named is None:
        return _effects_phrase(scan, actions, plain)
    verb, obj = named
    source, output = _input(scan, actions, plain), _output(scan, actions, plain)
    if not obj:
        if any(action.kind == "reads" for action in actions) and verb in OUTPUT_VERBS:
            obj = "a file"
        elif source and verb not in INPUT_VERBS:
            obj, source = source, ""
    seen = obj.lower()
    if output and not output.startswith(("`", "the ")) and {word.lower() for word in obj.split()} & (
            set(output.lower().split()) - {"a", "an", "file", "page"}):
        output = ""     # "exports CSV" already says "a CSV file"
    parts = [obj] if obj else []
    if verb in OUTPUT_VERBS:
        if output and output.lower() not in seen:
            parts.append(("into " if verb in INTO_VERBS else "to ") + output)
    elif verb in INPUT_VERBS:
        if source and source.lower() not in seen:
            parts.append("from " + source)
    else:
        if source and source.lower() not in seen and not plain:
            parts.append("from " + source)
        if output and output.lower() not in seen:
            parts.append(("into " if verb in INTO_VERBS else "to ") + output)
    return Phrase(verb, " ".join(parts), obj)


def plural_word(count: int, word: str) -> str:
    return f"{count} {word}{'' if count == 1 else 's'}"


def _and(items) -> str:
    items = [item for item in items if item]
    if not items:
        return ""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + (", and " if len(items) > 2 else " and ") + items[-1]


def _pronoun(previous: str) -> str:
    return "them" if previous.endswith("s") and not previous.endswith("ss") else "it"


def _joined(phrases: list[Phrase], third: bool = True) -> str:
    """Phrases joined into one clause, with an object repeated right after itself turned into "them" or "it"."""
    out, previous = [], ""
    for item in phrases:
        text = item.third() if third else item.base()
        if previous and item.obj and item.obj.lower() == previous.lower():
            text = text.replace(item.obj, _pronoun(previous), 1)
        elif previous and not item.obj and item.verb in OUTPUT_VERBS and item.rest.startswith(("to ", "into ")):
            verb = text.split(" ", 1)[0]
            text = f"{verb} {_pronoun(previous)} {text[len(verb) + 1:]}"     # "collects readings and saves them to ..."
        out.append(text)
        previous = item.obj
    return _and(out)


# Modules ---------------------------------------------------------------------------------------------------------

def _module_actions(module: ModuleInfo, function: str) -> tuple[Action, ...]:
    return tuple(action for action in module.actions if action.function == function or action.function.startswith(function + "."))


def code_summary(scan: ProjectScan, module: ModuleInfo) -> str:
    """What the code of module does, in one sentence; "" when the code does not say."""
    if module is None or module.error:
        return ""
    if module.path == scan.entry_point and scan.steps:
        short = [item for item in (phrase(scan, step.function, step.near, plain=True) for step in scan.steps) if item]
        names = [Phrase(item.verb, item.obj, item.obj) for item in short[:MAX_PARTS]]
        if names:
            more = [Phrase("do", "more", "more")] if len(short) > MAX_PARTS else []
            return f"Starts the program, which {_joined(names + more).replace('does more', 'more')}."
    public = [(name, tuple(param for param in params if param not in ("self", "cls")))
              for name, params in module.defs if not name.startswith("_") and "." not in name]
    found = [function_phrase(scan, module, name, params) for name, params in public]
    if found and all(found):
        text = _joined(found[:MAX_PARTS])
        return text[:1].upper() + text[1:] + ("; it does more besides." if len(found) > MAX_PARTS else ".")
    if any(found):  # some names say nothing ("moving_average"): name them all rather than describe half
        names = [code(name) for name, _params in public[:MAX_PARTS + 1]]
        more = len(public) - len(names)
        return f"Provides {_and(names)}" + (f" and {plural_word(more, 'other function')}" if more else "") + "."
    classes = [name for name in module.classes if not name.startswith("_")]
    if classes:
        methods = [function_phrase(scan, module, name, tuple(param for param in params if param not in ("self", "cls")))
                   for name, params in module.defs
                   if name.split(".")[0] in classes and "." in name and not name.split(".")[-1].startswith("_")]
        said = [item for item in methods if item]
        effects = (None if said else
                   _effects_phrase(scan, tuple(action for action in module.actions
                                               if action.function.split(".")[0] in classes), plain=True))
        which = _joined(said[:MAX_PARTS]) if said else effects.third() if effects else ""
        return f"Defines {_and([code(name) for name in classes[:MAX_PARTS]])}" + (f", which {which}." if which else ".")
    if module.identity:
        return "Holds the project's name, version, and other identity details."
    return ""


def is_vague(text: str) -> bool:
    """True for a description of one word ("Helpers.", "Utilities."): it names a topic without saying what the code
    does, so it gives way to what the code shows, and stays only when the code shows nothing."""
    return len(re.findall(r"[\w'-]+", text)) == 1 and not text.lstrip().startswith(("`", "http"))


def _own_summary(module: ModuleInfo) -> str:
    return described(module.summary) if module.summary and not is_placeholder(module.summary) else ""


def module_summary(scan: ProjectScan, module: ModuleInfo) -> str:
    """The author's summary when there is one, else what the code shows. A test module is described only by its
    author: what a test does is in its name, not its effects. A one-word summary (is_vague) gives way to the code."""
    own = _own_summary(module)
    if is_test_path(module.path):
        return own
    if own and not is_vague(own):
        return own
    return code_summary(scan, module) or own


def summary_source(scan: ProjectScan, module: ModuleInfo) -> str:
    """Where module_summary came from: "docstring", "code", or ""."""
    own = _own_summary(module)
    if is_test_path(module.path):
        return "docstring" if own else ""
    if own and not is_vague(own):
        return "docstring"
    return "code" if code_summary(scan, module) else ("docstring" if own else "")


# The program -----------------------------------------------------------------------------------------------------

def _when(scan: ProjectScan, when: tuple[str, ...]) -> str:
    options = _options(scan)
    return _and([code(_flag(options[name])) for name in when if name in options])


def _capability(text: str) -> str:
    """An option's help text as a clause: "also export a CSV file here" reads "export a CSV file"."""
    text = " ".join(text.split()).rstrip(".")
    text = re.sub(r"^(?:also|and)\s+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+(?:here|there|too|as well)$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\([^()]*\)$", "", text)
    text = re.sub(r"[;,]?\s*(?:and |then )?exits?\b.*$", "", text)
    return text[:1].lower() + text[1:] if text[:2] != text[:2].upper() else text


def _option_help(scan: ProjectScan, when: tuple[str, ...]) -> str:
    option = _options(scan).get(when[-1]) if when else None
    help_text = _capability(option.help) if option is not None and option.help else ""
    return help_text if help_text.split(" ", 1)[0].lower() in VERBS else ""


def _doc_phrase(doc: str) -> Phrase | None:
    """A function's own docstring sentence as a phrase, when it starts with a verb."""
    text = described(doc.strip()) if doc else ""
    if not verb_led(text):
        return None
    verb, _space, rest = first_clause(text).partition(" ")
    return Phrase(_BASE.get(verb.lower(), verb.lower()), rest, "")


def _does_something(step: Step) -> bool:
    return any(action.kind not in QUIET_KINDS for action in step.near)


def chosen_steps(scan: ProjectScan) -> list[Step]:
    """The steps worth telling a reader: every step of a short main; of a longer one, those that touch files,
    databases, or the network and have a telling name or docstring, and the first step each option with its own
    help text turns on."""
    found = list(scan.steps)
    chosen, helped = [], set()
    for step in found:
        help_text = _option_help(scan, step.when) if step.when else ""
        if help_text:
            if help_text in helped:     # the option's words describe its first step; later ones are its housekeeping
                continue
            helped.add(help_text)
        elif len(found) > SMALL_MAIN and not (_does_something(step) and (_name_phrase(step.function) or step.doc)):
            continue
        chosen.append(step)
    return chosen


def _place_suffix(text: str, place: str) -> str:
    """How a concrete file or address joins words that leave it out: " at `URL`", " to `file`", or ", `file`" when the
    words already say where ("into a ZIP archive, `thumbs.zip`")."""
    if "://" in place:
        return " at " + place
    if re.search(r"\b(?:into|to|in|at|as)\b", text):
        return f", {place}"
    return " to " + place


def step_phrase(scan: ProjectScan, step: Step, plain: bool = False) -> Phrase | None:
    """What one step does: an option's help text when the option turns it on (the author's words), else the function's
    name and effects, else its docstring; with the file or address the code adds when the words leave it out."""
    help_text = _option_help(scan, step.when) if step.when else ""
    if help_text:
        verb, _space, rest = help_text.partition(" ")
        place = _output(scan, step.near, plain=True)
        if place.startswith("`") and place.strip("`") not in rest and not plain:
            rest += _place_suffix(rest, place)
        return Phrase(verb.lower(), rest, "")
    named = phrase(scan, step.function, step.near, plain=plain)
    if named is not None and (_does_something(step) or not step.doc):
        return named
    return _doc_phrase(step.doc) or named


def serves(scan: ProjectScan) -> bool:
    return any(action.kind in ("serves", "route") for action in scan.touches)


def _effects_list(scan: ProjectScan, actions) -> str:
    """Several effects in one clause, in the order the code does them: "runs `git` and writes `deploy.log`"."""
    parts: list[str] = []
    for action in actions:
        place = _place(scan, action.target, plain=True)
        if action.kind == "runs" and place:
            text = f"runs {place}"
        elif action.kind == "writes":
            text = f"writes {place}" if place else ""
        elif action.kind == "request" and _known(action.target):
            text = ("sends data to " if action.detail.startswith(("POST", "PUT", "PATCH")) else "fetches ") + place
        elif action.kind == "table":
            text = ("writes to" if action.detail == "writes" else "reads") + f" the {code(action.target)} table"
        elif action.kind == "deletes":
            text = f"deletes {place}" if place else "deletes files"
        elif action.kind == "email":
            text = "sends email"
        else:
            text = ""
        if text and text not in parts:
            parts.append(text)
    return _and(parts[:MAX_PARTS])


def routes(scan: ProjectScan) -> list[tuple[str, str, str, str, Phrase | None]]:
    """(methods, path, module, function, what it does) for every web route the code declares."""
    found = []
    for action in scan.touches:
        if action.kind != "route":
            continue
        module, _colon, function = action.function.partition(":")
        effects = tuple(item for item in effects_of(scan.python.modules, module, function) if item.kind != "route")
        verb, _space, rest = _effects_list(scan, effects).partition(" ")
        found.append((action.detail, action.target, module, function, Phrase(_BASE.get(verb, verb), rest, "") if verb else None))
    return found


def _server_phrase(scan: ProjectScan) -> Phrase | None:
    server = next((action for action in scan.touches if action.kind == "serves" and _known(action.target)), None) \
        or next((action for action in scan.touches if action.kind == "serves"), None)
    if server is None and not routes(scan):
        return None
    where = f" on {code(server.target)}" if server is not None and _known(server.target) else ""
    return Phrase("serve", f"{server.detail if server is not None and server.detail else 'HTTP'} requests{where}", "")


def _route_phrases(scan: ProjectScan) -> list[Phrase]:
    return [Phrase("answer", f"{methods.replace('/', ' and ')} requests to {code(path)}"
                   + (f", where it {does.third()}" if does else ""), "")
            for methods, path, _module, _function, does in routes(scan)]


def what_it_does(scan: ProjectScan) -> tuple[list[Phrase], list[Phrase]]:
    """(always, optional): what the program does every run, and what options add, as phrases."""
    always, optional = [], []
    for step in chosen_steps(scan):
        found = step_phrase(scan, step, plain=True)
        if found is not None:
            (optional if step.when else always).append(found)
    server = _server_phrase(scan)
    if server is not None:
        always = [server] + _route_phrases(scan)[:MAX_PARTS] + always
    return always, optional


def _noun(scan: ProjectScan) -> str:
    if serves(scan):
        return "a web service"
    if scan.has_window and scan.has_command_line:
        return "a desktop program that also runs from the command line"
    if scan.has_window:
        return "a desktop program"
    if scan.has_command_line:
        return "a command-line tool"
    if scan.entry_point:
        return "a Python program"
    return "a Python library" if scan.python.modules else "a project"


def _library_phrases(scan: ProjectScan, limit: int = MAX_PARTS) -> list[Phrase]:
    """What the public functions of the non-test modules do, in file order, for a project with no program to trace."""
    found = []
    for module in scan.python.modules:
        if module.error or is_test_path(module.path):
            continue
        for name, params in module.defs:
            if "." in name or name.startswith("_"):
                continue
            item = function_phrase(scan, module, name, tuple(param for param in params if param not in ("self", "cls")))
            if item is not None:
                found.append(item)
            if len(found) >= limit:
                return found
    return found


def public_functions(scan: ProjectScan) -> list[tuple[ModuleInfo, str, tuple[str, ...]]]:
    """(module, name, parameters) for every public top-level function of the non-test modules, in file order."""
    return [(module, name, tuple(param for param in params if param not in ("self", "cls")))
            for module in scan.python.modules if not module.error and not is_test_path(module.path)
            for name, params in module.defs if "." not in name and not name.startswith("_")]


def _library_covered(scan: ProjectScan) -> bool:
    """True when a verb phrase can be said for every public function, so the overview can say what they do."""
    functions = public_functions(scan)
    return bool(functions) and all(phrase(scan, name, _module_actions(module, name), plain=True) for module, name, _p in functions)


def function_phrase(scan: ProjectScan, module: ModuleInfo, name: str, params: tuple[str, ...] = ()) -> Phrase | None:
    """What one function does; a verb with no object in the name takes its first parameter: normalize(values) gives
    "normalize values"."""
    item = phrase(scan, name, _module_actions(module, name), plain=True)
    if item is not None and not item.obj and params:
        obj = " ".join(_words(params[0]))
        item = Phrase(item.verb, obj + (" " + item.rest if item.rest else ""), obj)
    return item


def library_lines(scan: ProjectScan, limit: int = MAX_FEATURES) -> list[str]:
    """One feature line per public function: its call shape, and what it does when its name or effects say."""
    out = []
    for module, name, params in public_functions(scan)[:limit]:
        item = function_phrase(scan, module, name, params)
        if item is None and scan.entry_point:
            continue        # a program's helpers are features only when their names say what they do
        out.append(code(f"{name}({', '.join(params)})") + (f": {third_person(item.verb)}" + (f" {item.rest}" if item.rest else "")
                                                            if item else ""))
    return out


def overview_sentence(scan: ProjectScan, names: bool = False) -> str:
    """A description of the project written from its code, for a project whose own description is missing. With
    names, a library whose function names do not all say what they do is described by naming them."""
    always, optional = what_it_does(scan)
    if not always and not optional and not _library_covered(scan):
        functions = public_functions(scan)
        if not names:
            return ""
        if functions:      # name the functions rather than describe only the ones whose names are verbs
            names = [code(name) for _module, name, _params in functions[:MAX_PARTS + 1]]
            more = len(functions) - len(names)
            return (f"{scan.name} is {_noun(scan)} that provides {_and(names)}"
                    + (f" and {plural_word(more, 'other function')}" if more else "") + ".")
    if not always and not optional:
        always = _library_phrases(scan)
    if not always and not optional:
        return ""
    noun = _noun(scan)
    if not always:
        return f"{scan.name} is {noun} that can {_joined(optional[:MAX_PARTS + 1], third=False)}."
    text = f"{scan.name} is {noun} that {_joined(always[:MAX_PARTS])}."
    if optional:
        text += f" It can also {_joined(optional[:MAX_PARTS + 1], third=False)}."
    return text


def description(scan: ProjectScan) -> tuple[str, str]:
    """(text, source) the README opens with: the project's own description (project/scan.py), else one written from
    the code (source "code"), else a module Purpose too short to stand alone; ("", "") when there is none."""
    text, source = scan.description_and_source
    if text:
        kept = uncontradicted(scan, text)     # "Works offline." is not repeated over a web request
        if kept != text and kept.split(" ", 1)[0].lower() in IMPERATIVES:
            kept = ""                         # what is left is an instruction ("Run ..."), not a description
        text = kept
    if text and not is_vague(text):
        return text, source
    composed = overview_sentence(scan)          # what the code does, in verbs
    if composed:
        return composed, "code"
    if text:
        return text, source
    if scan.short_description[0] and not is_vague(scan.short_description[0]):   # the author's few words beat a list of names
        return scan.short_description
    composed = overview_sentence(scan, names=True)
    return (composed, "code") if composed else scan.short_description


def overview_addition(scan: ProjectScan) -> str:
    """The code's facts as one "It ..." sentence, to follow a short description the author wrote."""
    always, optional = what_it_does(scan)
    if not always and not optional:
        always = _library_phrases(scan)
    if not always:
        return f"It can {_joined(optional[:MAX_PARTS + 1], third=False)}." if optional else ""
    text = f"It {_joined(always[:MAX_PARTS])}"
    return text + (f", and can also {_joined(optional[:MAX_PARTS], third=False)}." if optional else ".")


def run_steps(scan: ProjectScan) -> str:
    """"What happens when you run it": one numbered line per step, from the code."""
    lines = []
    server = _server_phrase(scan)
    if server is not None:
        lines.append(as_description(server.base()) + ".")
        for methods, path, module, function, does in routes(scan)[:MAX_RUN_STEPS]:
            lines.append(f"On {methods.replace('/', ' or ')} {code(path)}, it " + (does.third() if does else "answers")
                         + f" — {code(function)} in {code(module)}.")
    previous = ""
    for step in chosen_steps(scan)[:MAX_RUN_STEPS]:
        item = step_phrase(scan, step)
        if item is None:
            continue
        text = item.third()
        if previous and item.obj and item.obj.lower() == previous.lower():
            text = text.replace(item.obj, _pronoun(previous), 1)
        previous = item.obj
        where = f" — {code(step.function)} in {code(step.module)}"
        if step.when:
            lines.append(f"With {_when(scan, step.when)}, it {text}{where}.")
        else:
            lines.append(text[:1].upper() + text[1:] + where + ".")
    if len(lines) < MIN_STEPS:
        return ""
    return "\n".join(f"{index}. {line}" for index, line in enumerate(lines, 1))


def feature_lines(scan: ProjectScan) -> list[str]:
    """What the program does, one line per step: an optional step in its option's words, the rest from the code. A web
    service adds what it serves and each route; a library, what its public functions do."""
    lines, flags_used = [], set()
    server = _server_phrase(scan)
    if server is not None:
        lines += [as_description(item.base()) for item in [server] + _route_phrases(scan)]
    if not scan.steps and server is None:
        lines += library_lines(scan)
    options = _options(scan)
    for step in chosen_steps(scan):
        flag = _flag(options[step.when[-1]]) if step.when and step.when[-1] in options else ""
        if flag and flag in flags_used:
            continue
        item = step_phrase(scan, step, plain=True)
        if item is None:
            continue
        text = as_description(item.base())
        place = _output(scan, step.near, plain=True) if step.when else ""
        if place.startswith("`") and place.strip("`") not in text:
            text += _place_suffix(text, place)
        if flag:
            flags_used.add(flag)
            if code(flag) not in text:
                text += f" ({code(flag)})"
        lines.append(text)
    return lines


# What it touches -------------------------------------------------------------------------------------------------

def touched_rows(scan: ProjectScan) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """(sentence, code locations) for everything the program reads, writes, and connects to, once each."""
    by_function: dict[str, list[Action]] = {}
    for action in scan.touches:
        by_function.setdefault(action.function, []).append(action)
    rows: dict[str, list[str]] = {}

    def add(text: str, action: Action) -> None:
        where = f"{action.function.split(':')[0]}:{action.line}" if action.line else action.function.split(":")[0]
        rows.setdefault(text, [])
        if where not in rows[text]:
            rows[text].append(where)

    for group in by_function.values():
        tables = {detail: sorted({other.target for other in group if other.kind == "table" and other.detail == detail})
                  for detail in ("writes", "reads")}
        for action in group:
            kind, target = action.kind, action.target
            place = _place(scan, target, plain=True)
            if kind == "lists":
                where = _place(scan, action.detail.partition("|")[2], plain=True)
                sub = " and its subfolders" if action.detail.startswith("recursive") else ""
                if _literal(target) in ALL_FILES:
                    add(f"Lists every file in {where or 'a folder'}{sub}", action)
                else:
                    add(f"Reads the {code(_literal(target))} files in {where}{sub}" if where and _known(target) else
                        f"Lists the files in {where}{sub}" if where else "Lists files in folders", action)
            elif kind == "reads":
                if place:
                    add(f"Reads {place}", action)
                elif not any(other.kind in ("reads", "lists") and _place(scan, other.target, plain=True) for other in group):
                    add("Reads files", action)      # left out when the same function's files are named in another row
            elif kind == "writes":
                kind_name = _kind_of_file(target, group)
                add(f"Writes {place}" if place else f"Writes {kind_name}" if kind_name else "Writes files", action)
            elif kind == "deletes":
                add(f"Deletes {place}" if place else "Deletes files" + (" and folders" if action.detail == "folder" else ""), action)
            elif kind in ("copies", "moves"):
                add(f"{'Copies' if kind == 'copies' else 'Moves'} files" + (f" to {place}" if place else ""), action)
            elif kind == "database":
                used = list(dict.fromkeys(tables["writes"] + tables["reads"]))
                text = f"Uses the SQLite database {place}" if place else "Uses an SQLite database"
                if used:
                    text += f" (table{'s' if len(used) > 1 else ''} {_and([code(name) for name in used])})"
                add(text, action)
            elif kind == "request":
                method, _semi, variable = action.detail.partition(";")
                verb = ("Sends data to" if method in ("POST", "PUT", "PATCH")
                        else "Connects to" if not method or method == "socket" else "Fetches")
                text = f"{verb} {code(target)}" if _known(target) else f"{verb} a web address worked out at run time"
                add(text + (f" ({code(variable)} changes it)" if variable else ""), action)
            elif kind == "serves":
                add(f"Serves {action.detail or 'network'} requests" + (f" on {code(target)}" if _known(target) else ""), action)
            elif kind == "route":
                add(f"Answers {action.detail.replace('/', ' and ')} requests to {code(target)}", action)
            elif kind == "email":
                add("Sends email" + (f" through {code(target)}" if _known(target) else ""), action)
            elif kind == "runs":
                add(f"Runs {code(target)}" if _known(target) else "Runs other programs", action)
            elif kind == "browser":
                add("Opens pages in the web browser", action)
            elif kind == "archive":
                direction = "Writes" if action.detail.startswith("writes") else "Reads"
                label = action.detail.split()[-1] if action.detail else "archive"
                add(f"{direction} {label} archives" + (f" ({place})" if place else ""), action)
            elif kind == "log":
                add(f"Logs to {place}" if place else "Writes a log file", action)
    served = [text for text in rows if text.startswith("Serves ") and " on " in text]
    for text in served:     # Flask(...) and app.run(port=...) are one server; keep the row that says where
        rows.pop(text.split(" on ", 1)[0], None)
    return tuple((text, tuple(where)) for text, where in rows.items())


def _option_dest(target: str) -> str:
    return target[len("@args."):].partition("=")[0] if target.startswith("@args.") else ""


def option_uses(scan: ProjectScan) -> dict[str, str]:
    """For each option the code uses as a file, folder, database, or address, what it is, in the words of the step that
    uses it: {"db": "The SQLite database it saves to.", "folder": "The folder whose `*.csv` files it reads."}. Help the
    author wrote always wins; this fills only the cells that would be empty."""
    out: dict[str, str] = {}
    for step in scan.steps:
        named = _name_phrase(step.function.rsplit(".", 1)[-1])
        verb = third_person(named[0]) if named else ""
        for action in step.near:
            folder = action.detail.partition("|")[2] if action.kind == "lists" else ""
            dest = _option_dest(folder) or _option_dest(action.target)
            if not dest or dest in out:
                continue
            if action.kind == "lists":
                pattern = _literal(action.target)
                text = (f"The folder whose {code(pattern)} files it reads." if _known(action.target) and dest == _option_dest(folder)
                        else "The folder it lists.")
            elif action.kind == "reads":
                text = f"The file it {verb if named and named[0] in INPUT_VERBS else 'reads'}."
            elif action.kind in ("writes", "log"):
                text = f"The file it {verb + ' to' if named and named[0] in OUTPUT_VERBS else 'writes'}."
            elif action.kind == "database":
                text = f"The SQLite database it {verb + ' to' if named and named[0] in OUTPUT_VERBS else 'uses'}."
            elif action.kind == "request":
                text = "The address it connects to."
            elif action.kind == "serves":
                text = "Where it listens for requests."
            elif action.kind == "runs":
                text = "The program it runs."
            else:
                continue
            out[dest] = text
    return out


def touched(scan: ProjectScan) -> str:
    rows = touched_rows(scan)
    if not rows:
        return ""
    shown = []
    for text, where in rows[:MAX_TOUCHED]:
        more = len(where) - MAX_WHERE
        shown.append((text, ", ".join(code(place) for place in where[:MAX_WHERE]) + (f", and {more} more" if more > 0 else "")))
    out = "### What it reads, writes, and connects to\n\n" + table(("What it does", "Where in the code"), shown)
    if len(rows) > MAX_TOUCHED:
        out += f"\n\n{len(rows) - MAX_TOUCHED} more are listed in README_ANALYSIS.md."
    return out


def touched_line(scan: ProjectScan) -> str:
    """The same facts as one sentence, for the Tour: concrete files and addresses only."""
    texts = [text for text, _where in touched_rows(scan) if "`" in text]
    if not texts:
        return ""
    sentence = _and([text[:1].lower() + text[1:] for text in texts[:4]])
    return sentence[:1].upper() + sentence[1:] + "."


def network_line(scan: ProjectScan) -> str:
    """What the program does on the network, in a few words, for the at-a-glance table; "" when nothing was found."""
    texts = [text for text, _where in touched_rows(scan)
             if text.startswith(("Sends data", "Fetches", "Connects", "Serves", "Answers", "Sends email"))]
    if not texts:
        return ""
    return texts[0][:1].lower() + texts[0][1:] + (f", and {len(texts) - 1} more" if len(texts) > 1 else "")


# Notes, configuration, and commands ------------------------------------------------------------------------------

def code_notes(scan: ProjectScan) -> list[str]:
    """TODO, FIXME, and similar comments, and unfinished functions, as statements for Known Limitations."""
    out = []
    for module in scan.python.modules:
        if module.error or is_test_path(module.path):
            continue
        for line, tag, text in module.notes:
            where = code(f"{module.path}:{line}")
            if tag == "UNFINISHED":
                out.append(f"{code(text)} is not finished yet: it raises NotImplementedError ({where}).")
            elif text:
                sentence = text[:1].upper() + text[1:]
                out.append(f"{sentence}{'' if sentence.endswith(('.', '?', '!')) else '.'} ({tag} in {where})")
    return out


def env_defaults(scan: ProjectScan) -> dict[str, str]:
    found: dict[str, str] = {}
    for module in scan.python.modules:
        if module.error or is_test_path(module.path):
            continue
        for action in module.actions:
            if action.kind == "env" and action.detail and action.target not in found:
                found[action.target] = action.detail
    return found


def with_article(text: str) -> str:
    """Help text as a noun phrase after "is": "folder with .log files" reads "the folder with .log files"."""
    first = text.split(" ", 1)[0].lower()
    if not text or first in ("a", "an", "the", "one", "each", "every", "any", "your", "all") or first in VERBS:
        return text
    return "the " + text


def example_from_options(scan: ProjectScan) -> tuple[str, list[tuple[str, str]]]:
    """A command built from the positional options, with what each placeholder is; ("", []) without positionals or
    when the entry point's Examples already give a command."""
    positional = [option for option in scan.python.options if option.positional]
    if not scan.run_command or not positional or scan.example_command:
        return "", []
    command = scan.run_command + " " + " ".join(f"<{option.dest}>" for option in positional)
    return command, [(f"<{option.dest}>", with_article(_capability(option.help)) if option.help else "") for option in positional]


def import_example(scan: ProjectScan) -> str:
    """For a library: an import line for each of up to MAX_PARTS modules with public functions that say what they do."""
    lines = []
    for module in scan.python.modules:
        if module.error or is_test_path(module.path) or PurePosixPath(module.path).name.startswith("_"):
            continue
        names = [name for name, _params in module.defs if "." not in name and not name.startswith("_")
                 and phrase(scan, name, _module_actions(module, name), plain=True) is not None]
        if names:
            lines.append(f"from {'.'.join(PurePosixPath(module.path).with_suffix('').parts)} import {', '.join(names[:4])}")
        if len(lines) >= MAX_PARTS:
            break
    return "\n".join(lines)
