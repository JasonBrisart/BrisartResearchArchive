"""
File: project/python_code.py

Purpose
-------
Read a project's Python files the way Python itself does, through the ast module, and report
  what a README needs from each one: its documented purpose and the other sections of its header,
  its top-level classes and functions, what it imports, whether it can be run, the command-line
  options it declares, the environment variables it reads, the settings files it names, the Python
  version it insists on, its identity constants (version, author, name), how many tests it
  holds, and, through project/behaviour.py on the same parse, what its code does when it runs.
  Across the project it
  sorts the imports into standard library, internal, and possibly third-party, and ranks the
  likely entry points.

Communication / relationships
-----------------------------
Imports project/parallel.py (ordered_map, so modules are read and parsed on several threads, in
  file order) and project/behaviour.py (read_behaviour, given the calls, assignments, ifs, imports,
  and raises this module's own walk collects, so the tree is walked once; Action and Call, which
  ModuleInfo holds; READ_KINDS). analyze_python takes a cache from project/cache.py through project/scan.py and uses
  only its get, put, and save methods, so this module does not import it. Imported by
  project/cache.py (ModuleInfo, Option, Symbol, which it stores), project/scan.py (analyze_python, PythonSummary,
  ModuleInfo), project/bcc_code.py (first_sentence, header_sections), project/metadata.py
  (PythonSummary, is_test_path, paragraphs), documents/readme.py (is_test_path, statements),
  documents/folders.py (first_sentence, is_test_path), documents/collection.py (first_sentence),
  documents/readme.py and documents/guide.py (shorten),
  documents/analysis.py (ENTRY_FILENAMES), and tests/test_python_code.py.

Settings / parameters
---------------------
analyze_python(root, files, cache=None) returns PythonSummary for the .py files among files,
  reading them on project/parallel.py threads and keeping them in file order; with a cache, a
  module whose size and modification time match what was remembered is taken from it (_cached),
  and the cache is saved once the scan is done;
  analyze_module(root, path) returns one ModuleInfo. MAX_SOURCE_BYTES (2,000,000) is the largest
  file parsed; MAX_MODULES (400) the most modules analyzed; MAX_LISTED (12) the most classes and
  functions kept per module; MAX_SUMMARY_CHARS (200) the longest one-sentence summary.
  shorten(text, limit) fits a summary into limit characters: the longest leading clause (ended by
  one of CLAUSE_BREAKS, at least three words, brackets closed) that fits, ending in a full stop;
  an opening bracket ends a clause only when its aside runs past limit, so "Code (.bcc) files"
  is never cut to "Code.". When no clause fits, a comma may end the text if the part before it is
  at least half the limit, the phrase before the comma and the one after it are each at least
  three words long, and the one after does not start with "and" or "or" (so a list such as
  "writes, checks, and documents" is never split). Next, a text that closes a bracketed aside at
  least two thirds of the way to limit ends after that aside, with a full stop ("... a house
  layout (a journal's page, a department's format)."). Only when nothing fits is the text cut at a
  word and marked with an ellipsis, and the cut never leaves a bracket open: it moves back to
  before the opening bracket instead.
  STDLIB_MODULES is sys.stdlib_module_names plus __future__. ENTRY_FILENAMES ranks conventional
  entry-point names (run.py, main.py, app.py, cli.py, __main__.py, launcher.py). IDENTITY_NAMES are
  the top-level string constants kept as identity: __version__, VERSION, APP_VERSION, __author__,
  AUTHOR, APP_NAME, __title__, AFFILIATION, REPOSITORY_NAME, and REPOSITORY_URL.
  PythonSummary.app_imports is the set of top-level names imported by non-test modules.

A header section is a line of text over a line of at least three dashes, as in the six-section
  headers (Purpose; Communication / relationships; Settings / parameters; Edge cases; Known
  limitations; Examples). ModuleInfo.sections keeps every such section with its line breaks and
  indentation as written, so an Examples section can be shown as code (lines indented four or more
  spaces) and a list of limitations as separate statements (lines starting at the margin). A
  module's purpose is its Purpose section; when that is shorter than MIN_PURPOSE_WORDS (5) words,
  such as a bare project name, it is the first paragraph of at least five words outside the other
  standard sections, and a docstring without sections uses its first paragraph. The summary is the
  first sentence.

Command-line options are the arguments of every <parser>.add_argument(...) call that static_text can
  work out, with the help= text worked out the same way. static_text(node, names) gives the text an
  expression always produces without running it: a string literal, + between texts, an f-string
  whose parts are all texts, "sep".join of a literal list or tuple of texts, or a name bound at
  module level to such a text (the last binding wins; a binding to anything else forgets the name).
  A module whose help uses a text imported from another project module (from version import
  SETTINGS_FILENAME) is read a second time with those texts known (_resolve_imported_help), so
  f"Ignore a saved {SETTINGS_FILENAME}." is worked out too. Help that still cannot be worked out
  leaves Option.help empty and sets Option.help_dynamic, so a README can say it is built at run
  time instead of showing nothing. Option.action keeps a literal action=, and Option.switch is
  true for store_true and store_false options: things the program can do, which README Features
  lists. Option.default is a literal default= (a text, or a number written as text), and
  Option.dest the name argparse stores the value under (dest=, else the first long flag with
  dashes as underscores), which project/behaviour.py uses to tie args.db back to --db and its
  default. Environment variables are the literal
  names in os.environ[...], os.environ.get(...), and os.getenv(...). A settings file is a
  module-level NAME = "file" whose NAME contains SETTINGS or CONFIG and whose text is a bare file
  name ending in one of SETTINGS_SUFFIXES (SETTINGS_FILENAME = ".readmebuilder.json");
  PythonSummary.settings_files lists them once per file name. The required Python version
  comes from a comparison of sys.version_info with a literal tuple, such as sys.version_info < (3,
  10); the highest tuple in a module wins, and across the project the highest among non-test
  modules. is_test_path(path) is true for a file under a tests or test folder, or named test_*.py or
  *_test.py. In such a file, every function whose name starts with "test", at any depth and async
  included, counts as a test; other files report no tests.

Each module is parsed once. _walk visits every node in the order ast.walk does (breadth first,
  fields in order) but reads the fields directly and skips the Load, Store, and Del markers, and
  the checks dispatch on the node's type, so a large module costs about half what it did. The
  same parse gives ModuleInfo.symbols: Symbol(kind, name, line, signature, doc) for every public
  top-level class and function and the public methods of those classes, which documents/guide.py
  uses for the code guide instead of parsing the file again. ModuleInfo.actions, calls, defs, and
  notes are project/behaviour.py's reading of the same parse; a module nested too deeply for it
  keeps everything else and has none of them. is_test_path is memoised.
Edge cases
----------
Every signal comes from the syntax tree, not from text: a file that merely contains the words
  "sys.argv", "tkinter", or "__main__" in a string or comment does not count. Only top-level
  classes and functions are listed, async ones included. Relative imports (from . import x) are
  internal. A file that is too large, cannot be read, does not parse, or is nested too deeply for
  Python's parser (which raises RecursionError or MemoryError rather than SyntaxError) is listed
  with the reason in error and contributes nothing else. Files are decoded as UTF-8 (a
  byte-order mark is dropped and invalid bytes replaced). Control characters in docstrings are
  replaced by spaces before they reach a document.

Known limitations
-----------------
Imports inside functions and conditional imports count like any other. Whether an import is
  third-party is a guess: anything that is neither standard library nor a module or top-level
  folder of the project. Options added through a loop, a helper, or a non-argparse library
  (click, typer) are not found, and help text that calls a function, reads a variable inside a
  function, or formats a number is marked as built at run time rather than read. A program started
  some other way (a console_scripts entry, python -m package) is found only if it has a main block
  or a conventional name.

Examples
--------
From the folder containing run.py:

    from pathlib import Path, PurePosixPath
    from project.python_code import analyze_python
    summary = analyze_python(Path("/path/to/project"), [PurePosixPath("run.py")])
    print(summary.entry_points, summary.external_imports)
"""

from __future__ import annotations

from collections import deque
from functools import lru_cache
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
import ast
import json
import sys

from project.behaviour import READ_KINDS, Action, Call, read_behaviour
from project.parallel import ordered_map

MAX_SOURCE_BYTES = 2_000_000
MAX_MODULES = 400
MAX_LISTED = 12
MAX_SUMMARY_CHARS = 200
CLAUSE_BREAKS = (": ", "; ", " (", " — ", ", so ", ", which ")
SETTINGS_WORDS = ("SETTINGS", "CONFIG")
SETTINGS_SUFFIXES = (".json", ".toml", ".ini", ".cfg", ".yaml", ".yml", ".conf", ".rc")
MIN_PURPOSE_WORDS = 5
STDLIB_MODULES = frozenset(sys.stdlib_module_names) | {"__future__"}
ENTRY_FILENAMES = ("run.py", "main.py", "app.py", "cli.py", "__main__.py", "launcher.py")
IDENTITY_NAMES = ("__version__", "VERSION", "APP_VERSION", "__author__", "AUTHOR", "APP_NAME", "__title__",
                  "AFFILIATION", "REPOSITORY_NAME", "REPOSITORY_URL")
STANDARD_SECTIONS = ("Purpose", "Communication / relationships", "Settings / parameters", "Edge cases",
                     "Known limitations", "Examples")


@dataclass(frozen=True)
class Option:
    flags: tuple[str, ...]      # ("root",) for a positional, ("-o", "--output-dir") for an option
    help: str = ""
    help_dynamic: bool = False  # help= was given but is built when the program runs
    action: str = ""            # the literal action= given ("store_true", "version", ...), "" when none
    default: str = ""           # a literal default= (text or number), "" when none or built at run time
    dest_given: str = ""        # a literal dest=, "" when argparse derives it from the flags

    @property
    def dest(self) -> str:
        """The attribute argparse stores the value under: dest=, else the first long flag (or the positional's name)
        with dashes turned into underscores."""
        if self.dest_given:
            return self.dest_given
        long = next((flag for flag in self.flags if flag.startswith("--")), self.flags[0])
        return long.lstrip("-").replace("-", "_")

    @property
    def switch(self) -> bool:
        """An on/off option (store_true or store_false): something the program can do, not a value it takes."""
        return self.action in ("store_true", "store_false")

    @property
    def positional(self) -> bool:
        return not self.flags[0].startswith("-")


@dataclass(frozen=True)
class Symbol:
    kind: str            # Class, Function, or Method
    name: str            # "Class.method" for a method
    line: int
    signature: str       # name(arguments), or Class(bases)
    doc: str = ""        # the first sentence of its docstring


@dataclass(frozen=True)
class ModuleInfo:
    path: str
    summary: str = ""
    purpose: str = ""
    classes: tuple[str, ...] = ()
    functions: tuple[str, ...] = ()
    imports: frozenset[str] = frozenset()            # top-level names: "project" for project.files
    imported_modules: frozenset[str] = frozenset()   # dotted names: "project.files"
    sections: dict[str, str] = field(default_factory=dict)
    options: tuple[Option, ...] = ()
    env_vars: frozenset[str] = frozenset()
    python_requires: tuple[int, ...] = ()
    identity: dict[str, str] = field(default_factory=dict)
    settings_files: tuple[tuple[str, str], ...] = ()   # (constant, file name) for a settings file named in code
    constants: dict[str, str] = field(default_factory=dict)   # module-level names bound to a static text
    imported_names: tuple[tuple[str, str, str], ...] = ()     # (local name, module, name) from top-level from-imports
    test_count: int = 0
    has_main_block: bool = False
    uses_argparse: bool = False
    uses_sys_argv: bool = False
    uses_tkinter: bool = False
    uses_pytest: bool = False
    uses_unittest: bool = False
    error: str = ""
    symbols: tuple[Symbol, ...] = ()    # public top-level classes and functions and the public methods of those classes
    actions: tuple[Action, ...] = ()    # what the code does when it runs (project/behaviour.py)
    calls: tuple[Call, ...] = ()        # calls to the project's own functions and to imported non-standard names
    defs: tuple[tuple[str, tuple[str, ...]], ...] = ()     # (function or Class.method, parameter names)
    notes: tuple[tuple[int, str, str], ...] = ()           # (line, TODO/FIXME/.../UNFINISHED, text)


@dataclass(frozen=True)
class PythonSummary:
    modules: tuple[ModuleInfo, ...]
    not_analyzed: int                  # .py files past MAX_MODULES
    stdlib_imports: tuple[str, ...]
    internal_imports: tuple[str, ...]
    external_imports: tuple[str, ...]
    entry_points: tuple[str, ...]      # best first

    def _app_modules(self):
        return (module for module in self.modules if not module.error and not is_test_path(module.path))

    @property
    def app_imports(self) -> frozenset[str]:
        return frozenset().union(*(module.imports for module in self._app_modules()))

    @property
    def uses_tkinter(self) -> bool:
        return any(module.uses_tkinter for module in self._app_modules())

    @property
    def uses_command_line(self) -> bool:
        return any(module.uses_argparse or module.uses_sys_argv for module in self._app_modules())

    @property
    def options(self) -> tuple[Option, ...]:
        seen: dict[tuple[str, ...], Option] = {}
        for module in self._app_modules():
            for option in module.options:
                seen.setdefault(option.flags, option)
        return tuple(seen.values())

    @property
    def env_vars(self) -> tuple[str, ...]:
        return tuple(sorted(set().union(*(module.env_vars for module in self._app_modules()))))

    @property
    def settings_files(self) -> tuple[tuple[str, str, str], ...]:
        """(file name, constant, module path) for every settings file a non-test module names, by file name."""
        found = {}
        for module in self._app_modules():
            for constant, name in module.settings_files:
                found.setdefault(name, (name, constant, module.path))
        return tuple(found[name] for name in sorted(found))

    @property
    def python_requires(self) -> tuple[int, ...]:
        return max((module.python_requires for module in self._app_modules()), default=())


@lru_cache(maxsize=65536)
def is_test_path(path: str) -> bool:
    parts = PurePosixPath(path).parts
    name = parts[-1].lower() if parts else ""
    return bool({"tests", "test"} & {part.lower() for part in parts[:-1]}) or name.startswith("test_") or name.endswith("_test.py")


def _is_underline(text: str) -> bool:
    return len(text) >= 3 and set(text) == {"-"}


def header_sections(docstring: str) -> dict[str, str]:
    """Every 'Title' over a line of dashes, with its text: line breaks and indentation kept, blank edges trimmed."""
    lines = docstring.splitlines()
    sections: dict[str, list[str]] = {}
    current = None
    skip = -1
    for index, line in enumerate(lines):
        if index == skip:
            continue
        following = lines[index + 1].strip() if index + 1 < len(lines) else ""
        if line.strip() and _is_underline(following):
            current = line.strip()
            sections[current] = []
            skip = index + 1
        elif current is not None:
            sections[current].append(line)
    return {title: "\n".join(body).strip("\n") for title, body in sections.items()}


def as_paragraph(text: str) -> str:
    """Section text joined into one line, for a summary or a table cell."""
    return " ".join(line.strip() for line in text.splitlines() if line.strip())


def statements(text: str) -> list[str]:
    """
    Separate statements of six-section header text: a line at the margin starts one, lines indented
    less than four spaces continue it, and a blank line or a code line (four or more spaces) ends it.
    """
    found: list[str] = []
    current: list[str] = []
    for line in text.splitlines() + [""]:
        indent = len(line) - len(line.lstrip())
        if not line.strip() or indent >= 4:
            if current:
                found.append(" ".join(current))
                current = []
        elif indent == 0 and current:
            found.append(" ".join(current))
            current = [line.strip()]
        else:
            current.append(line.strip())
    return found


def paragraphs(text: str) -> list[str]:
    """Blank-line-separated paragraphs of section text, each joined into one line."""
    found, current = [], []
    for line in text.splitlines() + [""]:
        if line.strip():
            current.append(line.strip())
        elif current:
            found.append(" ".join(current))
            current = []
    return found


def _docstring_paragraphs(docstring: str) -> list[tuple[str, str]]:
    """(section title or "", paragraph) for every paragraph; headings, underlines, and File: lines left out."""
    lines = docstring.splitlines()
    found: list[tuple[str, str]] = []
    section, paragraph = "", []

    def flush() -> None:
        if paragraph:
            found.append((section, " ".join(paragraph)))
            paragraph.clear()

    for index, line in enumerate(lines):
        text = line.strip()
        following = lines[index + 1].strip() if index + 1 < len(lines) else ""
        if text and _is_underline(following):
            flush()
            section = text
        elif not text or _is_underline(text):
            flush()
        elif not text.startswith(("File:", "#!")):
            paragraph.append(text)
    flush()
    return found


def shorten(text: str, limit: int) -> str:
    """text, or its longest leading clause that fits in limit and closes its brackets; else the text up to a
    closing bracket; else cut at a word, outside any bracket, with an ellipsis."""
    if len(text) <= limit:
        return text
    heads = []
    for mark in CLAUSE_BREAKS:
        if mark in text:
            head = text.split(mark, 1)[0].rstrip(" .,;:")
            if mark == " (" and -1 < text.find(")", len(head)) < limit:
                continue    # a short aside such as "(.bcc)" belongs to the clause; only a long trailing list may be cut
            if len(head) < limit and len(head.split()) >= 3 and head.count("(") == head.count(")"):
                heads.append(head)
    if heads:
        return max(heads, key=len) + "."
    pieces = text.split(", ")
    for count in range(len(pieces) - 1, 0, -1):     # last resort before an ellipsis: a comma that ends a phrase
        head, following = ", ".join(pieces[:count]), pieces[count]
        if (len(head) < limit and len(head) >= limit // 2 and len(following.split()) >= 3
                and not following.startswith(("and ", "or ")) and len(pieces[count - 1].split()) >= 3
                and head.count("(") == head.count(")")):
            return head.rstrip(" .,;:") + "."
    closing = [index + 1 for index, char in enumerate(text[:limit - 1]) if char == ")"]
    for end in reversed(closing):       # an aside that closes is a natural place to stop
        head = text[:end]
        if end >= 2 * limit // 3 and head.count("(") == head.count(")"):
            return head + "."
    head = text[: limit - 1].rsplit(" ", 1)[0]
    if head.count("(") > head.count(")"):   # never leave a bracket open: stop before the aside instead
        head = head[: head.rfind("(")]
    return head.rstrip(" .,;:(") + "…"


def first_sentence(text: str) -> str:
    sentence = text.split(". ")[0].strip()
    if sentence and not sentence.endswith((".", "!", "?", ":")):
        sentence += "."
    return shorten(sentence, MAX_SUMMARY_CHARS)


def describe_docstring(docstring: str) -> tuple[str, str, dict[str, str]]:
    """(summary, purpose, sections) from a module docstring; see Settings / parameters above."""
    clean = docstring
    if not docstring.replace("\n", "").replace("\t", "").isprintable():   # the common case skips the per-character pass
        clean = "".join(char if char.isprintable() or char in "\n\t" else " " for char in docstring)
    sections = header_sections(clean)
    purpose = as_paragraph(sections.get("Purpose", ""))
    if len(purpose.split()) < MIN_PURPOSE_WORDS:
        found = _docstring_paragraphs(clean)
        fallback = next((text for section, text in found
                         if section not in STANDARD_SECTIONS[1:] and len(text.split()) >= MIN_PURPOSE_WORDS), "")
        purpose = fallback or purpose or next((text for _section, text in found), "")
    return first_sentence(purpose), purpose, sections


def _is_main_block(node: ast.stmt) -> bool:
    if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
        return False
    test = node.test
    if len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq):
        return False
    sides = (test.left, test.comparators[0])
    has_name = any(isinstance(side, ast.Name) and side.id == "__name__" for side in sides)
    has_main = any(isinstance(side, ast.Constant) and side.value == "__main__" for side in sides)
    return has_name and has_main


def _is_dotted(node: ast.AST, first: str, second: str) -> bool:
    return isinstance(node, ast.Attribute) and node.attr == second and isinstance(node.value, ast.Name) and node.value.id == first


def _string(node: ast.AST | None) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _is_settings_file(constant: str, value: str) -> bool:
    """True for a module-level NAME = "file" whose NAME says settings or config and whose text is a bare settings-file name."""
    return (any(word in constant.upper() for word in SETTINGS_WORDS) and value.lower().endswith(SETTINGS_SUFFIXES)
            and len(value) <= 80 and not any(char in value for char in "/\\ {}"))


def _version_tuple(node: ast.AST) -> tuple[int, ...]:
    if isinstance(node, ast.Tuple) and node.elts and all(isinstance(item, ast.Constant) and type(item.value) is int for item in node.elts):
        return tuple(item.value for item in node.elts)
    return ()


def static_text(node: ast.AST | None, names: dict[str, str] | None = None) -> str | None:
    """The text an expression always produces, without running it, or None when that needs the program to run.

    Handled: string literals, + between texts, f-strings whose parts are all texts, "sep".join of a
    literal list or tuple of texts, and names bound at module level to such a text.
    """
    names = names or {}
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.Name):
        return names.get(node.id)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = static_text(node.left, names), static_text(node.right, names)
        return left + right if left is not None and right is not None else None
    if isinstance(node, ast.JoinedStr):
        parts = []
        for value in node.values:
            if isinstance(value, ast.FormattedValue):
                if value.conversion not in (-1, 115) or value.format_spec is not None:
                    return None
                text = static_text(value.value, names)
            else:
                text = static_text(value, names)
            if text is None:
                return None
            parts.append(text)
        return "".join(parts)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "join"
            and len(node.args) == 1 and not node.keywords and isinstance(node.args[0], (ast.List, ast.Tuple))):
        separator = static_text(node.func.value, names)
        items = [static_text(item, names) for item in node.args[0].elts]
        if separator is None or any(item is None for item in items):
            return None
        return separator.join(items)
    return None


def _module_texts(tree: ast.Module) -> dict[str, str]:
    """Module-level names bound once to a text static_text can work out, in order of assignment."""
    names: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            text = static_text(node.value, names)
            if text is not None:
                names[node.targets[0].id] = text
            else:
                names.pop(node.targets[0].id, None)
    return names


def _option(node: ast.Call, names: dict[str, str]) -> Option | None:
    flags = tuple(text for text in (static_text(arg, names) for arg in node.args) if text is not None)
    if not flags or len(flags) != len(node.args):
        return None
    help_node = next((keyword.value for keyword in node.keywords if keyword.arg == "help"), None)
    help_text = static_text(help_node, names) if help_node is not None else ""
    action = next((_string(keyword.value) or "" for keyword in node.keywords if keyword.arg == "action"), "")
    default_node = next((keyword.value for keyword in node.keywords if keyword.arg == "default"), None)
    default = static_text(default_node, names) if default_node is not None else None
    if default is None and isinstance(default_node, ast.Constant) and type(default_node.value) in (int, float):
        default = str(default_node.value)
    dest = next((_string(keyword.value) or "" for keyword in node.keywords if keyword.arg == "dest"), "")
    return Option(flags, " ".join((help_text or "").split()), help_node is not None and help_text is None, action,
                  " ".join((default or "").split())[:160], dest)


def _imported_names(tree: ast.Module) -> tuple[tuple[str, str, str], ...]:
    """(local name, module, name) for every top-level 'from module import name [as local]'."""
    return tuple((alias.asname or alias.name, node.module, alias.name) for node in tree.body
                 if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module
                 for alias in node.names if alias.name != "*")


_CONTEXTS = (ast.Load, ast.Store, ast.Del)


def _walk(tree: ast.AST):
    """Every node of tree in the order ast.walk gives (breadth first, fields in order), skipping the Load, Store,
    and Del markers that every name carries; faster than ast.walk because it reads the fields directly."""
    todo = deque([tree])
    AST = ast.AST
    while todo:
        node = todo.popleft()
        yield node
        for field_name in node._fields:
            value = getattr(node, field_name, None)
            if type(value) is list:
                todo.extend(item for item in value if isinstance(item, AST) and not isinstance(item, _CONTEXTS))
            elif isinstance(value, AST) and not isinstance(value, _CONTEXTS):
                todo.append(value)


def _symbols(tree: ast.Module) -> tuple[Symbol, ...]:
    """The public classes and functions at the top of a module, and the public methods of those classes."""
    out = []

    def add(node, kind: str, prefix: str = "") -> None:
        if node.name.startswith("_"):
            return
        if isinstance(node, ast.ClassDef):
            arguments = ", ".join(ast.unparse(base) for base in node.bases)
        else:
            arguments = ast.unparse(node.args)
        out.append(Symbol(kind, prefix + node.name, node.lineno, f"{prefix}{node.name}({arguments})",
                          first_sentence(ast.get_docstring(node) or "")))

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            add(node, "Class")
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    add(child, "Method", node.name + ".")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            add(node, "Function")
    return tuple(out)


def analyze_module(root: Path, relative: PurePosixPath, imported: dict[str, str] | None = None) -> ModuleInfo:
    path = root.joinpath(*relative.parts)
    name = relative.as_posix()
    try:
        if path.stat().st_size > MAX_SOURCE_BYTES:
            return ModuleInfo(name, error=f"larger than {MAX_SOURCE_BYTES:,} bytes, not read")
        source = path.read_bytes().decode("utf-8-sig", errors="replace")
    except OSError as exc:
        return ModuleInfo(name, error=f"could not be read ({exc.strerror or exc})")
    try:
        tree = ast.parse(source, filename=name)
        nodes = list(_walk(tree))
    except (SyntaxError, ValueError) as exc:
        line = getattr(exc, "lineno", None)
        return ModuleInfo(name, error=f"does not parse (line {line})" if line else "does not parse")
    except (RecursionError, MemoryError):
        return ModuleInfo(name, error="nested too deeply to analyze")
    summary, purpose, sections = describe_docstring(ast.get_docstring(tree) or "")
    texts = _module_texts(tree)
    names = {**(imported or {}), **texts}     # a module's own binding wins over an imported one
    imports: set[str] = set()
    dotted: set[str] = set()
    options: list[Option] = []
    env_vars: set[str] = set()
    requires: tuple[int, ...] = ()
    uses_sys_argv = False
    tests = 0
    behaviour_nodes = []
    for node in nodes:
        kind = type(node)
        if kind in READ_KINDS:
            behaviour_nodes.append(node)
        if kind is ast.Import:
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
                dotted.add(alias.name)
        elif kind is ast.ImportFrom:
            if node.level == 0 and node.module:
                imports.add(node.module.split(".")[0])
                dotted.add(node.module)
                dotted.update(f"{node.module}.{alias.name}" for alias in node.names if alias.name != "*")
        elif kind is ast.Attribute:
            if node.attr == "argv" and _is_dotted(node, "sys", "argv"):
                uses_sys_argv = True
        elif kind is ast.Call:
            func = node.func
            if type(func) is ast.Attribute:
                if func.attr == "add_argument":
                    option = _option(node, names)
                    if option:
                        options.append(option)
                elif node.args and (_is_dotted(func, "os", "getenv")
                                    or (func.attr == "get" and _is_dotted(func.value, "os", "environ"))):
                    if _string(node.args[0]):
                        env_vars.add(_string(node.args[0]))
        elif kind is ast.Subscript:
            if _is_dotted(node.value, "os", "environ") and _string(node.slice):
                env_vars.add(_string(node.slice))
        elif kind is ast.Compare:
            if len(node.comparators) == 1:
                sides = (node.left, node.comparators[0])
                if any(_is_dotted(side, "sys", "version_info") for side in sides):
                    requires = max(requires, *(_version_tuple(side) for side in sides))
        elif kind is ast.FunctionDef or kind is ast.AsyncFunctionDef:
            if node.name.startswith("test"):
                tests += 1
    identity = {}
    settings = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target, value = node.targets[0].id, _string(node.value)
            if target in IDENTITY_NAMES and value is not None:
                identity[target] = value
            if value and _is_settings_file(target, value):
                settings.append((target, value))
    classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]
    functions = [node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
    try:
        behaviour = read_behaviour(tree, source, names, behaviour_nodes)
    except RecursionError:
        behaviour = None
    return ModuleInfo(
        name, summary, purpose, tuple(classes[:MAX_LISTED]), tuple(functions[:MAX_LISTED]), frozenset(imports),
        frozenset(dotted), sections, tuple(options), frozenset(env_vars), requires, identity, tuple(settings),
        texts, _imported_names(tree),
        test_count=tests if is_test_path(name) else 0,
        has_main_block=any(_is_main_block(node) for node in tree.body),
        uses_argparse="argparse" in imports, uses_sys_argv=uses_sys_argv, uses_tkinter="tkinter" in imports,
        uses_pytest="pytest" in imports, uses_unittest="unittest" in imports, symbols=_symbols(tree),
        actions=behaviour.actions if behaviour else (), calls=behaviour.calls if behaviour else (),
        defs=behaviour.defs if behaviour else (), notes=behaviour.notes if behaviour else (),
    )


def _entry_rank(module: ModuleInfo) -> tuple:
    path = PurePosixPath(module.path)
    name = path.name.lower()
    named = ENTRY_FILENAMES.index(name) if name in ENTRY_FILENAMES else len(ENTRY_FILENAMES)
    return (not module.has_main_block, named, len(path.parts), module.path.lower())


def _cached(cache, root: Path, path: PurePosixPath, imported: dict[str, str] | None = None) -> ModuleInfo:
    """analyze_module, or its remembered result (project/cache.py) while the file's size and modification time
    match; a module read with imported texts is remembered under a key that also names those texts."""
    if cache is None:
        return analyze_module(root, path, imported)
    try:
        status = root.joinpath(*path.parts).stat()
    except OSError:
        return analyze_module(root, path, imported)
    key = path.as_posix()
    if imported:
        key += "\0" + json.dumps(imported, sort_keys=True, ensure_ascii=False)
    module = cache.get(key, status.st_size, status.st_mtime_ns)
    if module is None:
        module = analyze_module(root, path, imported)
        cache.put(key, status.st_size, status.st_mtime_ns, module)
    return module


def _resolve_imported_help(root: Path, modules: tuple[ModuleInfo, ...], cache=None) -> tuple[ModuleInfo, ...]:
    """Read again, once, each module whose option help was left dynamic, with the texts it imports from the project."""
    by_name = {".".join(PurePosixPath(module.path).with_suffix("").parts): module for module in modules if not module.error}

    def resolved(module: ModuleInfo) -> ModuleInfo:
        imported = {local: by_name[source].constants[name] for local, source, name in module.imported_names
                    if source in by_name and name in by_name[source].constants}
        if imported and any(option.help_dynamic for option in module.options):
            return _cached(cache, root, PurePosixPath(module.path), imported)
        return module
    return tuple(ordered_map(resolved, modules))


def analyze_python(root: Path, files: list[PurePosixPath] | tuple[PurePosixPath, ...], cache=None) -> PythonSummary:
    python_files = [path for path in files if path.suffix.lower() == ".py"]
    modules = tuple(ordered_map(lambda path: _cached(cache, root, path), python_files[:MAX_MODULES]))
    modules = _resolve_imported_help(root, modules, cache)
    if cache is not None:
        cache.save(path.as_posix() for path in python_files[:MAX_MODULES])
    # A project's own names: every module and every top-level folder that holds Python.
    internal_names = {path.stem for path in python_files} | {path.parts[0] for path in python_files if len(path.parts) > 1}
    imports = set().union(*(module.imports for module in modules)) if modules else set()
    entries = [
        module for module in modules
        if not module.error and not is_test_path(module.path)
        and (module.has_main_block or PurePosixPath(module.path).name.lower() in ENTRY_FILENAMES)
    ]
    return PythonSummary(
        modules=modules,
        not_analyzed=max(0, len(python_files) - MAX_MODULES),
        stdlib_imports=tuple(sorted(name for name in imports if name in STDLIB_MODULES)),
        internal_imports=tuple(sorted(name for name in imports if name in internal_names and name not in STDLIB_MODULES)),
        external_imports=tuple(sorted(name for name in imports if name not in STDLIB_MODULES and name not in internal_names)),
        entry_points=tuple(module.path for module in sorted(entries, key=_entry_rank)),
    )
