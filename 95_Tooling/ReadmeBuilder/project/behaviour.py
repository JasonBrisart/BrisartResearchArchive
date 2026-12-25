"""
File: project/behaviour.py

Purpose
-------
Read what a project's Python code does when it runs, from the syntax tree and without running it:
  the files it reads, writes, lists, copies, and deletes, the SQLite databases and tables it uses,
  the web addresses it calls, the servers and web routes it answers, the programs it starts, the
  environment variables it reads and their defaults, which functions call which, which
  command-line option guards each call, and the TODO and FIXME notes its authors left. A README
  written from these facts says what the program actually does even when its documentation is
  missing, thin, or out of date.

Communication / relationships
-----------------------------
Imports only the standard library (ast, bisect, io, re, sys, tokenize). project/python_code.py
  calls read_behaviour with the nodes its own walk of the module already collected, so a module is
  parsed and walked once, and stores the result on ModuleInfo (actions, calls, defs, notes);
  project/cache.py remembers them with the rest of ModuleInfo. project/scan.py keeps trace and
  touches for the run (ProjectScan.steps and touches); documents/narrative.py turns them into
  sentences (and asks effects_of about a web route's handler); documents/claims.py compares them
  with what a README claims. tests/test_behaviour.py checks both halves.

Settings / parameters
---------------------
read_behaviour(tree, source, texts, nodes=None) returns Behaviour(actions, calls, defs, notes) for
  one module. texts are the module-level names bound to a static text (project/python_code.py
  _module_texts); nodes are the module's nodes of the types in READ_KINDS, in any order (walked
  here when not given). Which function a node sits in, and which options guard it, come from line
  ranges worked out once, so nothing is walked twice.
  - Action(kind, target, detail, function, line). kind is one of KINDS. target is what is touched,
    written as found: a literal ("report.html", "*.log", "http://lab.local/upload", "git"), a
    parameter of the enclosing function ("@path"), a command-line option ("@args.db"), or a
    constant the module cannot work out on its own ("$README_FILENAME"). A name built from parts
    keeps the parts it knows, with {…} for the rest: f"{name}.csv" and out + ".sha256" give
    "{…}.csv" and "{…}.sha256"; folder / "name" gives the name. detail is the direction
    or format ("reads", "writes CSV", "POST"), the folder a glob looks in after a bar ("|@folder"),
    the environment variable that changes a request's address after a semicolon ("POST;VAR"), or
    an environment variable's default. function is the top-level function or Class.method the
    action sits in, "__main__" in a main block, "" elsewhere at module level.
  - Call(function, callee, args, keywords, when, line): a call from function to a name the module
    imported from outside the standard library, to one of its own top-level functions or classes
    (".name"), or to a method of a local holding an instance of a project class (thing = Packer();
    thing.pack() gives "tool.work.Packer.pack"). args and keywords are written like targets. when
    is the argparse dest names whose truth guards the call: inside `if args.report:` a call has
    when ("report",). A name bound to parse_args() counts like args, as do ARGS_NAMES.
  - defs: (name, parameters) for every top-level function and every method, private ones too, so
    a call's arguments can be matched to the callee's parameters.
  - notes: (line, tag, text) for every TODO, FIXME, XXX, HACK, or BUG comment (NOTE_TAGS), and
    (line, "UNFINISHED", name) for a public top-level function that raises NotImplementedError.
trace(modules, entry) follows the program from the entry point's main block (or its main
  function) through the project's own functions and returns the Steps it takes, in source order,
  at most MAX_STEPS (40). Each Step names the function and its file, its effective actions (its
  own and those of the project functions it calls, up to MAX_DEPTH deep, with parameters replaced
  by the caller's arguments and options by their defaults: "@args.db=readings.sqlite3"), near
  (the same, only NEAR_DEPTH deep: what the step does itself rather than housekeeping far below),
  its docstring sentence, and the options that guard it. When the entry point only hands over to
  one function (run.py calling cli.main), the trace continues inside it, up to MAX_HANDOVERS times.
  touches(modules, entry, is_test) is every action of every non-test module once, with the
  targets the trace resolved where it reached them. effects_of(modules, path, function) is what
  one function does, with the project functions it calls.

Edge cases
----------
Only calls whose meaning is fixed by name are read (NAMED: open, json, csv, sqlite3, urllib,
  requests, http.server, flask, subprocess, shutil, os, glob, zipfile, tarfile, hashlib, threading,
  logging, ...), plus methods whose name says what they do on any object (METHODS: read_text,
  write_text, glob, rglob, unlink, mkdir, ...), so a project's own write_text method counts as
  writing a file. Most calls are methods of local objects (items.append) and are skipped before
  any other work (_Reader.wanted). SQL is read from string literals passed to execute,
  executemany, and executescript: CREATE TABLE, INSERT, REPLACE, UPDATE, and DELETE write a table,
  SELECT ... FROM reads one. urlopen(request) is not counted again after the Request call. An if
  test that negates an option (`if not args.quiet:`) guards nothing. Comments are read with
  tokenize only when the source holds "# TODO" or a like tag (NOTE_COMMENT), so a tag inside a
  string is never a note.

Known limitations
-----------------
A target built at run time (a path joined from variables, a URL from user input) is reported
  without its value. Calls through objects other than locals holding a project class, through
  self, callbacks, or registries are not followed, so a program built around such objects yields
  fewer steps. Effects inside third-party code are not seen. The trace follows calls in source
  order and does not know which branch runs, so the steps of an if and its else both appear.

Examples
--------
From the folder containing run.py:

    import ast
    from project.behaviour import read_behaviour
    source = open("labsync/store.py", encoding="utf-8").read()
    found = read_behaviour(ast.parse(source), source, {})
    print([(action.kind, action.target, action.detail) for action in found.actions])
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from pathlib import PurePosixPath
import ast
import io
import re
import sys
import tokenize

KINDS = ("reads", "writes", "lists", "deletes", "copies", "moves", "folder", "database", "table", "request",
         "serves", "route", "email", "runs", "browser", "env", "archive", "hashes", "parallel", "format", "log")
NOTE_TAGS = ("TODO", "FIXME", "XXX", "HACK", "BUG")
NOTE_COMMENT = re.compile(r"#[ \t]*(?:TODO|FIXME|XXX|HACK|BUG)\b")
NOTE_LINE = re.compile(r"#\s*(TODO|FIXME|XXX|HACK|BUG)\b[\s:(\-]*(?:\w+\)\s*:?\s*)?(.*)")
ARGS_NAMES = frozenset({"args", "arguments", "options", "opts", "ns", "parsed", "params", "cli_args"})
STDLIB = frozenset(sys.stdlib_module_names) | {"__future__"}
MAX_DEPTH = 4
NEAR_DEPTH = 2
MAX_HANDOVERS = 3
MAX_TARGET_CHARS = 160
MAX_STEPS = 40
SQL = re.compile(r"\b(CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?|INSERT(?:\s+OR\s+\w+)?\s+INTO|REPLACE\s+INTO|UPDATE|"
                 r"DELETE\s+FROM|FROM|JOIN)\s+[\"'`\[]?([A-Za-z_][\w]*)", re.IGNORECASE)
SQL_START = re.compile(r"^\s*(?:CREATE|INSERT|REPLACE|UPDATE|DELETE|SELECT|WITH|DROP|ALTER)\b", re.IGNORECASE)
HTML_TEXT = re.compile(r"<(?:!DOCTYPE|html|table|tr|td|div|body|h1|ul|p)\b", re.IGNORECASE)

# Calls whose meaning is fixed by their dotted name: name -> (kind, detail). The target is the first argument.
NAMED = {
    "open": ("reads", ""), "io.open": ("reads", ""), "codecs.open": ("reads", ""),
    "json.load": ("format", "reads JSON"), "json.dump": ("format", "writes JSON"),
    "csv.reader": ("format", "reads CSV"), "csv.DictReader": ("format", "reads CSV"),
    "csv.writer": ("format", "writes CSV"), "csv.DictWriter": ("format", "writes CSV"),
    "tomllib.load": ("format", "reads TOML"), "pickle.load": ("format", "reads pickle"),
    "pickle.dump": ("format", "writes pickle"), "xml.etree.ElementTree.parse": ("format", "reads XML"),
    "yaml.safe_load": ("format", "reads YAML"), "yaml.load": ("format", "reads YAML"),
    "yaml.dump": ("format", "writes YAML"), "yaml.safe_dump": ("format", "writes YAML"),
    "sqlite3.connect": ("database", "SQLite"),
    "urllib.request.urlopen": ("request", "GET"), "urllib.request.Request": ("request", "GET"),
    "urllib.request.urlretrieve": ("request", "GET"),
    "http.client.HTTPConnection": ("request", ""), "http.client.HTTPSConnection": ("request", ""),
    "requests.get": ("request", "GET"), "requests.post": ("request", "POST"), "requests.put": ("request", "PUT"),
    "requests.delete": ("request", "DELETE"), "requests.patch": ("request", "PATCH"), "requests.head": ("request", "HEAD"),
    "requests.request": ("request", ""), "httpx.get": ("request", "GET"), "httpx.post": ("request", "POST"),
    "socket.create_connection": ("request", "socket"),
    "http.server.HTTPServer": ("serves", "HTTP"), "http.server.ThreadingHTTPServer": ("serves", "HTTP"),
    "socketserver.TCPServer": ("serves", "TCP"), "socketserver.ThreadingTCPServer": ("serves", "TCP"),
    "socketserver.UDPServer": ("serves", "UDP"), "flask.Flask": ("serves", "HTTP"), "fastapi.FastAPI": ("serves", "HTTP"),
    "uvicorn.run": ("serves", "HTTP"), "wsgiref.simple_server.make_server": ("serves", "HTTP"),
    "smtplib.SMTP": ("email", ""), "smtplib.SMTP_SSL": ("email", ""),
    "subprocess.run": ("runs", ""), "subprocess.call": ("runs", ""), "subprocess.check_call": ("runs", ""),
    "subprocess.check_output": ("runs", ""), "subprocess.Popen": ("runs", ""), "os.system": ("runs", ""),
    "os.startfile": ("runs", "opens"), "webbrowser.open": ("browser", ""), "webbrowser.open_new_tab": ("browser", ""),
    "os.remove": ("deletes", ""), "os.unlink": ("deletes", ""), "shutil.rmtree": ("deletes", "folder"),
    "os.rmdir": ("deletes", "folder"),
    "shutil.copy": ("copies", ""), "shutil.copy2": ("copies", ""), "shutil.copyfile": ("copies", ""),
    "shutil.copytree": ("copies", "folder"), "shutil.move": ("moves", ""), "os.rename": ("moves", ""),
    "os.makedirs": ("folder", ""), "os.mkdir": ("folder", ""),
    "os.listdir": ("lists", ""), "os.scandir": ("lists", ""), "os.walk": ("lists", "recursive"),
    "glob.glob": ("lists", ""), "glob.iglob": ("lists", ""),
    "zipfile.ZipFile": ("archive", "ZIP"), "tarfile.open": ("archive", "TAR"), "shutil.make_archive": ("archive", "writes"),
    "gzip.open": ("archive", "gzip"),
    "threading.Thread": ("parallel", "threads"), "concurrent.futures.ThreadPoolExecutor": ("parallel", "threads"),
    "concurrent.futures.ProcessPoolExecutor": ("parallel", "processes"), "multiprocessing.Pool": ("parallel", "processes"),
    "multiprocessing.Process": ("parallel", "processes"),
    "logging.FileHandler": ("log", ""), "logging.handlers.RotatingFileHandler": ("log", ""),
}
# Methods read by name whatever the object: name -> (kind, detail). The target is the object the method is called on.
METHODS = {
    "read_text": ("reads", ""), "read_bytes": ("reads", ""), "write_text": ("writes", ""), "write_bytes": ("writes", ""),
    "glob": ("lists", ""), "rglob": ("lists", "recursive"), "iterdir": ("lists", ""), "unlink": ("deletes", ""),
    "rmdir": ("deletes", "folder"), "mkdir": ("folder", ""), "serve_forever": ("serves", ""),
}
ATTRIBUTES = frozenset(METHODS) | {"open", "execute", "executemany", "executescript", "write", "run", "listen"}
ROUTES = frozenset({"route", "get", "post", "put", "delete", "patch", "websocket"})
HASHES = frozenset({"md5", "sha1", "sha224", "sha256", "sha384", "sha512", "blake2b", "blake2s", "sha3_256", "sha3_512"})
HTTP_METHODS = frozenset({"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD"})
BINDS = (ast.Assign, ast.AnnAssign, ast.With, ast.AsyncWith)
READ_KINDS = frozenset({ast.Call, ast.Assign, ast.AnnAssign, ast.With, ast.AsyncWith, ast.If, ast.Import, ast.ImportFrom,
                        ast.Raise})


@dataclass(frozen=True)
class Action:
    kind: str
    target: str = ""
    detail: str = ""
    function: str = ""
    line: int = 0


@dataclass(frozen=True)
class Call:
    function: str
    callee: str
    args: tuple[str, ...] = ()
    keywords: tuple[tuple[str, str], ...] = ()
    when: tuple[str, ...] = ()
    line: int = 0


@dataclass(frozen=True)
class Behaviour:
    actions: tuple[Action, ...] = ()
    calls: tuple[Call, ...] = ()
    defs: tuple[tuple[str, tuple[str, ...]], ...] = ()
    notes: tuple[tuple[int, str, str], ...] = ()


def _aliases(nodes) -> dict[str, str]:
    """Local name -> dotted name, from every import in the module (inside functions too)."""
    found: dict[str, str] = {}
    for node in nodes:
        kind = type(node)
        if kind is ast.Import:
            for alias in node.names:
                if alias.asname:
                    found[alias.asname] = alias.name
                else:
                    found.setdefault(alias.name.split(".")[0], alias.name.split(".")[0])
        elif kind is ast.ImportFrom and node.module and node.level == 0:
            for alias in node.names:
                if alias.name != "*":
                    found[alias.asname or alias.name] = f"{node.module}.{alias.name}"
    return found


def _dotted(node: ast.AST, aliases: dict[str, str]) -> str:
    """The dotted name a call's function is written as, through the module's imports; "" when it is not a plain name."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return ""
    parts.append(aliases.get(node.id, node.id))
    return ".".join(reversed(parts))


def _short(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= MAX_TARGET_CHARS else text[:MAX_TARGET_CHARS - 1] + "…"


def _is_main_block(node: ast.AST) -> bool:
    if not isinstance(node, ast.If):
        return False
    test = node.test
    if not isinstance(test, ast.Compare) or len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq):
        return False
    sides = (test.left, test.comparators[0])
    return (any(isinstance(side, ast.Name) and side.id == "__name__" for side in sides)
            and any(isinstance(side, ast.Constant) and side.value == "__main__" for side in sides))


class _Reader:
    """One pass over a module's nodes, in source order."""

    def __init__(self, tree: ast.Module, nodes: list, texts: dict[str, str]):
        self.aliases = _aliases(nodes)
        self.roots = {value.split(".")[0] for value in self.aliases.values()}
        self.texts = texts
        self.own = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        self.env_names: dict[str, tuple[str, str]] = {}      # module-level NAME = os.environ.get("VAR", "default")
        self.actions: list[Action] = []
        self.calls: list[Call] = []
        self.defs: list[tuple[str, tuple[str, ...]]] = []
        self.ranges: list[tuple[int, int, str]] = []          # (first line, last line, function) at the top of the module
        self.params: dict[str, set[str]] = {"": set()}
        self.locals: dict[str, dict[str, list[tuple[int, str]]]] = {}
        self.types: dict[str, dict[str, str]] = {}           # function -> local name -> the project class it holds
        self.args_names: dict[str, set[str]] = {}
        self.guards: list[tuple[int, int, str, tuple[str, ...]]] = []   # (first, last, function, options) of if bodies
        self.function, self.line = "", 0
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.define(node, node.name)
            elif isinstance(node, ast.ClassDef):
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self.define(child, f"{node.name}.{child.name}")
            elif _is_main_block(node):
                self.ranges.append((node.lineno, node.end_lineno or node.lineno, "__main__"))
            elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                value = node.value
                if isinstance(value, ast.Call) and _dotted(value.func, self.aliases) in ("os.environ.get", "os.getenv") \
                        and value.args and isinstance(value.args[0], ast.Constant) and isinstance(value.args[0].value, str):
                    default = self.value(value.args[1]) if len(value.args) > 1 else ""
                    self.env_names[node.targets[0].id] = (value.args[0].value, default)
        self.ranges.sort()
        self.starts = [first for first, _last, _name in self.ranges]

    def define(self, node, name: str) -> None:
        for decorator in node.decorator_list:       # @app.route("/hook", methods=["POST"]), @app.get("/items")
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute) and decorator.func.attr in ROUTES \
                    and decorator.args and isinstance(decorator.args[0], ast.Constant) and isinstance(decorator.args[0].value, str):
                verb = decorator.func.attr.upper()
                if verb == "ROUTE":
                    methods = next((keyword.value for keyword in decorator.keywords if keyword.arg == "methods"), None)
                    names = [item.value for item in getattr(methods, "elts", ()) if isinstance(item, ast.Constant)]
                    verb = "/".join(str(item).upper() for item in names) or "GET"
                self.actions.append(Action("route", decorator.args[0].value, verb, name, decorator.lineno))
        arguments = node.args
        params = [arg.arg for arg in arguments.posonlyargs + arguments.args + arguments.kwonlyargs]
        params += [arg.arg for arg in (arguments.vararg, arguments.kwarg) if arg is not None]
        self.defs.append((name, tuple(params)))
        self.params[name] = set(params)
        first = min([node.lineno] + [decorator.lineno for decorator in node.decorator_list])
        self.ranges.append((first, node.end_lineno or node.lineno, name))

    def where(self, line: int) -> str:
        index = bisect_right(self.starts, line) - 1
        if index >= 0:
            first, last, name = self.ranges[index]
            if first <= line <= last:
                return name
        return ""

    def local(self, name: str) -> str | None:
        bound = self.locals.get(self.function, {}).get(name)
        if not bound:
            return None
        found = None
        for line, value in bound:
            if line > self.line:
                break
            found = value
        return found

    # Values -----------------------------------------------------------------------------------------------
    def value(self, node: ast.AST | None) -> str:
        """A call argument written as a target: a literal, @param, @args.dest, $CONSTANT, or "" when unknown."""
        if node is None:
            return ""
        kind = type(node)
        if kind is ast.Constant:
            return _short(node.value) if isinstance(node.value, str) else (str(node.value) if type(node.value) in (int, float) else "")
        if kind is ast.Name:
            bound = self.local(node.id)
            if bound is not None:
                return bound
            if node.id in self.params.get(self.function, ()):
                return "@" + node.id
            if node.id in self.env_names:
                return self.env_names[node.id][1]
            if node.id in self.texts:
                return _short(self.texts[node.id])
            if node.id.isupper() or (node.id[:1].isupper() and "_" in node.id):
                return "$" + node.id
            return ""
        if kind is ast.Attribute and isinstance(node.value, ast.Name) and node.value.id in self.args_names.get(self.function, ARGS_NAMES):
            return "@args." + node.attr
        if kind is ast.BinOp and isinstance(node.op, ast.Add):   # out + ".sha256": a file named after another
            left, right = self.value(node.left), self.value(node.right)
            if not any(text and not text.startswith(("@", "$")) for text in (left, right)):
                return left or right       # nothing literal to keep: the parameter alone, so a caller can resolve it
            return "".join(text if text and not text.startswith(("@", "$")) else "{…}" for text in (left, right))
        if kind is ast.BinOp and isinstance(node.op, ast.Div):    # folder / "name": the name is what is touched
            right = self.value(node.right)
            return right if right and not right.startswith(("@", "$")) else (right or self.value(node.left))
        if kind is ast.Call:
            name = _dotted(node.func, self.aliases)
            if name in ("pathlib.Path", "Path", "os.path.join", "pathlib.PurePath") and node.args:
                return self.value(node.args[-1])
            if name in ("os.environ.get", "os.getenv") and len(node.args) > 1:
                return self.value(node.args[1])
            if isinstance(node.func, ast.Attribute) and node.func.attr == "joinpath" and node.args:
                return self.value(node.args[-1])
        if kind is ast.JoinedStr:
            parts = []
            for part in node.values:
                if isinstance(part, ast.Constant) and isinstance(part.value, str):
                    parts.append(part.value)
                else:
                    inner = self.value(part.value) if isinstance(part, ast.FormattedValue) else ""
                    parts.append(inner if inner and not inner.startswith(("@", "$")) else "{…}")
            text = "".join(parts)
            return _short(text) if text.replace("{…}", "").strip() else ""
        return ""

    def mode(self, node: ast.Call, position: int) -> str:
        """The mode text of an open()-style call, from its position or mode= keyword."""
        given = node.args[position] if len(node.args) > position else next(
            (keyword.value for keyword in node.keywords if keyword.arg == "mode"), None)
        return given.value if isinstance(given, ast.Constant) and isinstance(given.value, str) else ""

    def add(self, kind: str, target: str = "", detail: str = "", line: int = 0) -> None:
        self.actions.append(Action(kind, target, detail, self.function, line))

    # Calls ------------------------------------------------------------------------------------------------
    def wanted(self, node: ast.Call) -> bool:
        """False for a call that can be neither an action nor a call to remember: most calls are methods of local
        objects (items.append, text.split), and are skipped before any other work."""
        func = node.func
        if type(func) is ast.Attribute:
            if func.attr in ATTRIBUTES or self.types:
                return True
            base = func.value
            while type(base) is ast.Attribute:
                base = base.value
            return type(base) is ast.Name and base.id in self.aliases
        if type(func) is ast.Name:
            return func.id in self.aliases or func.id in self.own or func.id in NAMED
        return False

    def call(self, node: ast.Call, when: tuple[str, ...]) -> None:
        name = _dotted(node.func, self.aliases)
        first = node.args[0] if node.args else None
        line = node.lineno
        if name in NAMED:
            kind, detail = NAMED[name]
            target = self.value(first)
            if name in ("open", "io.open", "codecs.open", "gzip.open"):
                if any(flag in self.mode(node, 1) for flag in "wax+"):
                    kind = "writes"
                if name == "gzip.open":
                    kind, detail = ("archive", "writes gzip" if kind == "writes" else "reads gzip")
            elif name in ("zipfile.ZipFile", "tarfile.open"):
                detail = ("writes " if any(flag in self.mode(node, 1) for flag in "wax") else "reads ") + detail
            elif kind == "request":
                method = next((self.value(k.value) for k in node.keywords if k.arg == "method"), "")
                if name == "requests.request" and first is not None:
                    method, target = self.value(first), self.value(node.args[1]) if len(node.args) > 1 else ""
                if name == "urllib.request.Request" and any(k.arg == "data" for k in node.keywords) and not method:
                    method = "POST"
                detail = method.upper() if method.upper() in HTTP_METHODS else detail
                if isinstance(first, ast.Name) and first.id in self.env_names:
                    detail += ";" + self.env_names[first.id][0]     # the environment variable that can change the address
                if name == "urllib.request.urlopen" and isinstance(first, ast.Name) and target == "":
                    self.record_call(node, name, when)
                    return      # urlopen(request): the Request call already said where it goes
            elif kind == "serves":
                if isinstance(first, ast.Tuple) and len(first.elts) == 2:
                    host, port = self.value(first.elts[0]), self.value(first.elts[1])
                    target = f"{host or 'localhost'}:{port}" if port else host
                elif name in ("flask.Flask", "fastapi.FastAPI"):
                    target = ""
            elif kind in ("runs", "browser"):
                if isinstance(first, (ast.List, ast.Tuple)) and first.elts:
                    target = self.value(first.elts[0])
                elif target and not target.startswith(("@", "$")) and kind == "runs":
                    target = target.split()[0]
            elif kind in ("copies", "moves"):
                target = self.value(node.args[1]) if len(node.args) > 1 else target
            self.add(kind, target, detail, line)
        elif name.startswith("hashlib."):
            algorithm = name.split(".", 1)[1]
            if algorithm == "new" and first is not None:
                algorithm = self.value(first)
            if algorithm in HASHES:
                self.add("hashes", "", algorithm, line)
        elif name == "logging.basicConfig":
            target = next((self.value(k.value) for k in node.keywords if k.arg == "filename"), "")
            if target:
                self.add("log", target, "", line)
        elif name in ("os.environ.get", "os.getenv"):
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                default = self.value(node.args[1]) if len(node.args) > 1 else ""
                self.add("env", first.value, default if not default.startswith(("@", "$")) else "", line)
        elif type(node.func) is ast.Attribute:
            method = node.func.attr
            receiver = node.func.value
            if method in METHODS:
                kind, detail = METHODS[method]
                target = self.value(receiver)
                if method in ("glob", "rglob") and first is not None:
                    pattern = self.value(first)
                    detail = "recursive" if method == "rglob" or "**" in pattern else ""
                    self.add("lists", pattern, detail + ("|" + target if target else ""), line)
                else:
                    self.add(kind, target, detail, line)
            elif method == "open":
                target = self.value(receiver)
                if target and _dotted(receiver, self.aliases) != "webbrowser":
                    self.add("writes" if any(flag in self.mode(node, 0) for flag in "wax+") else "reads", target, "", line)
            elif method in ("execute", "executemany", "executescript") and first is not None:
                sql = self.value(first)
                if sql and SQL_START.match(sql):
                    self.sql(sql, line)
            elif method == "write" and first is not None and HTML_TEXT.search(self.value(first) or ""):
                self.add("format", "", "writes HTML", line)
            elif method in ("run", "listen") and _dotted(receiver, self.aliases).split(".")[-1] in ("app", "server"):
                keywords = {keyword.arg: self.value(keyword.value) for keyword in node.keywords if keyword.arg}
                host, port = keywords.get("host", ""), keywords.get("port", "")
                self.add("serves", f"{host or 'localhost'}:{port}" if port else host, "HTTP", line)
        self.record_call(node, name, when)

    def sql(self, sql: str, line: int) -> None:
        verb = sql.lstrip().split(None, 1)[0].upper()
        for keyword, table in SQL.findall(sql):
            word = keyword.split()[0].upper()
            if word in ("FROM", "JOIN") and verb not in ("SELECT", "WITH"):
                continue
            self.add("table", table, "reads" if word in ("FROM", "JOIN") else "writes", line)

    def record_call(self, node: ast.Call, name: str, when: tuple[str, ...]) -> None:
        func = node.func
        held = self.types.get(self.function, {}).get(func.value.id) \
            if type(func) is ast.Attribute and type(func.value) is ast.Name else None
        if held:        # thing = Packer(...); thing.pack(): a method of the project's own class
            callee = held + "." + func.attr
        elif type(func) is ast.Name and func.id in self.own and func.id not in self.aliases:
            callee = "." + func.id
        elif not name or "." not in name or name.split(".")[0] in STDLIB or name.split(".")[0] not in self.roots:
            return
        else:
            callee = name
        args = tuple(self.value(arg) for arg in node.args)
        keywords = tuple((keyword.arg, self.value(keyword.value)) for keyword in node.keywords if keyword.arg)
        self.calls.append(Call(self.function, callee, args, keywords, when, node.lineno))

    # The pass ---------------------------------------------------------------------------------------------
    def guard(self, test: ast.AST, names) -> tuple[str, ...]:
        """The options an if test depends on being set: args.x and args.x and ..., not a negation."""
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            return ()
        if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.And):
            return tuple(name for value in test.values for name in self.guard(value, names))
        if isinstance(test, ast.Attribute) and isinstance(test.value, ast.Name) and test.value.id in names:
            return (test.attr,)
        if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], (ast.IsNot, ast.NotEq)):
            return self.guard(test.left, names)
        return ()

    def guarded(self, line: int, function: str) -> tuple[str, ...]:
        when: list[str] = []
        for first, last, owner, names in self.guards:
            if owner == function and first <= line <= last:
                when += [name for name in names if name not in when]
        return tuple(when)

    def read(self, calls: list, binds: list, ifs: list) -> None:
        for node in binds:      # names bound to parse_args() are the parsed options in that function
            if type(node) is ast.Assign and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) \
                    and node.value.func.attr == "parse_args" and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                self.args_names.setdefault(self.where(node.lineno), set(ARGS_NAMES)).add(node.targets[0].id)
        for node in ifs:
            if node.body and not _is_main_block(node):
                owner = self.where(node.lineno)
                names = self.guard(node.test, self.args_names.get(owner, ARGS_NAMES))
                if names:
                    self.guards.append((node.body[0].lineno, node.body[-1].end_lineno or node.body[-1].lineno, owner, names))
        for node in sorted(binds, key=lambda item: (item.lineno, item.col_offset)):
            self.function, self.line = self.where(node.lineno), node.lineno
            if not self.function or self.function == "__main__":
                continue
            bound = self.locals.setdefault(self.function, {})
            if type(node) in (ast.With, ast.AsyncWith):
                for item in node.items:
                    if isinstance(item.optional_vars, ast.Name) and isinstance(item.context_expr, ast.Call) and item.context_expr.args:
                        found = self.value(item.context_expr.args[0])
                        if found:
                            bound.setdefault(item.optional_vars.id, []).append((node.lineno, found))
                continue
            targets = node.targets if type(node) is ast.Assign else [node.target]
            if len(targets) != 1 or not isinstance(targets[0], ast.Name) or node.value is None:
                continue
            value = node.value
            if isinstance(value, ast.Call) and type(value.func) is ast.Name and value.func.id[:1].isupper() \
                    and (value.func.id in self.own or value.func.id in self.aliases):
                made = value.func.id
                self.types.setdefault(self.function, {})[targets[0].id] = (
                    "." + made if made in self.own and made not in self.aliases else self.aliases[made])
            found = self.value(value) if type(value) in (ast.Constant, ast.BinOp, ast.Call, ast.JoinedStr) else ""
            bound.setdefault(targets[0].id, []).append((node.lineno + 1 if found else node.lineno, found))
        wanted = [node for node in calls if self.wanted(node)]
        for node in sorted(wanted, key=lambda item: (item.lineno, item.col_offset)):
            self.function, self.line = self.where(node.lineno), node.lineno
            self.call(node, self.guarded(node.lineno, self.function) if self.guards else ())


def _notes(nodes, reader: _Reader, source: str) -> list[tuple[int, str, str]]:
    found = []
    if NOTE_COMMENT.search(source):
        try:
            for token in tokenize.generate_tokens(io.StringIO(source).readline):
                if token.type == tokenize.COMMENT:
                    match = NOTE_LINE.match(token.string)
                    if match:
                        found.append((token.start[0], match.group(1), _short(match.group(2).strip().rstrip(".")) or ""))
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass
    public = {name for name, _params in reader.defs if "." not in name and not name.startswith("_")}
    unfinished = set()
    for node in nodes:
        if type(node) is ast.Raise and node.exc is not None:
            exc = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            if isinstance(exc, ast.Name) and exc.id == "NotImplementedError":
                owner = reader.where(node.lineno)
                if owner in public and owner not in unfinished:
                    unfinished.add(owner)
                    found.append((next(first for first, _last, name in reader.ranges if name == owner), "UNFINISHED", owner))
    return sorted(found)


def read_behaviour(tree: ast.Module, source: str, texts: dict[str, str] | None = None, nodes=None) -> Behaviour:
    """What one module does; nodes are its nodes of the READ_KINDS types (walked here when not given)."""
    if nodes is None:
        nodes = [node for node in ast.walk(tree) if type(node) in READ_KINDS]
    reader = _Reader(tree, nodes, texts or {})
    reader.read([node for node in nodes if type(node) is ast.Call], [node for node in nodes if type(node) in BINDS],
                [node for node in nodes if type(node) is ast.If])
    return Behaviour(tuple(dict.fromkeys(reader.actions)), tuple(reader.calls), tuple(reader.defs),
                     tuple(_notes(nodes, reader, source)))


# Across the project --------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Step:
    module: str                       # the file the function is in
    function: str                     # "collect_readings", "Packer.pack"
    actions: tuple[Action, ...]       # its own and its callees', targets resolved where the caller says
    when: tuple[str, ...] = ()        # the option dest names that guard it
    doc: str = ""                     # the first sentence of its docstring, when it has one
    near: tuple[Action, ...] = ()     # the same, only NEAR_DEPTH deep: what the step does itself


def _dotted_module(path: str) -> str:
    return ".".join(PurePosixPath(path).with_suffix("").parts)


class _Project:
    def __init__(self, modules):
        self.modules = {module.path: module for module in modules if not module.error}
        self.by_name = {_dotted_module(path): module for path, module in self.modules.items()}
        for path, module in list(self.modules.items()):     # a package's __init__.py answers to the folder's name
            if PurePosixPath(path).name == "__init__.py":
                self.by_name[".".join(PurePosixPath(path).parent.parts)] = module
        self.options = {}
        for module in modules:
            for option in getattr(module, "options", ()):
                self.options.setdefault(option.dest, option)

    @staticmethod
    def _defined(module, name: str) -> str:
        names = {defined for defined, _params in module.defs}
        return name if name in names else name + ".__init__" if name + ".__init__" in names else ""

    def locate(self, module, callee: str):
        """(module, function name) for a call's callee, or (None, "") when it is not the project's own."""
        if callee.startswith("."):
            found = self._defined(module, callee[1:])
            return (module, found) if found else (None, "")
        parts = callee.split(".")
        for cut in range(len(parts) - 1, 0, -1):
            target = self.by_name.get(".".join(parts[:cut]))
            if target is not None:
                found = self._defined(target, ".".join(parts[cut:]))
                return (target, found) if found else (None, "")
        return None, ""

    def constant(self, module, name: str) -> str:
        if name in module.constants:
            return module.constants[name]
        for local, source, original in module.imported_names:
            if local == name and source in self.by_name:
                return self.by_name[source].constants.get(original, "")
        return ""

    def resolve(self, module, target: str, bindings: dict[str, str]) -> str:
        if target.startswith("@args."):
            option = self.options.get(target[6:].partition("=")[0])
            if option is None or "=" in target:
                return target
            return target + ("=" + option.default if option.default else "")
        if target.startswith("@"):
            return bindings.get(target[1:], "") or target
        if target.startswith("$"):
            return self.constant(module, target[1:]) or target
        return target

    def resolved(self, module, action: Action, bindings: dict[str, str], where: str) -> Action:
        detail = action.detail
        if "|" in detail:
            head, folder = detail.split("|", 1)
            detail = head + "|" + self.resolve(module, folder, bindings)
        return Action(action.kind, self.resolve(module, action.target, bindings), detail, where, action.line)

    def effects(self, module, function: str, bindings: dict[str, str], depth: int, seen: frozenset,
                limit: int = MAX_DEPTH) -> list[Action]:
        out = [self.resolved(module, action, bindings, f"{module.path}:{function}")
               for action in module.actions if action.function == function]
        if depth >= limit:
            return out
        for call in module.calls:
            if call.function != function:
                continue
            target, name = self.locate(module, call.callee)
            if target is None or (target.path, name) in seen:
                continue
            out += self.effects(target, name, self.bind(module, target, name, call, bindings), depth + 1,
                                seen | {(target.path, name)}, limit)
        return out

    def bind(self, caller, module, name: str, call, bindings: dict[str, str]) -> dict[str, str]:
        params = next((params for defined, params in module.defs if defined == name), ())
        if params and params[0] in ("self", "cls"):
            params = params[1:]
        bound = {}
        for param, value in zip(params, call.args):
            if value:
                bound[param] = self.resolve(caller, value, bindings)
        for key, value in call.keywords:
            if value and key in params:
                bound[key] = self.resolve(caller, value, bindings)
        return bound


def trace(modules, entry: str) -> tuple[Step, ...]:
    """The steps the program takes from entry's main block, through the project's own functions."""
    project = _Project(modules)
    module = project.modules.get(entry)
    if module is None:
        return ()
    function, handovers = "__main__", 0
    calls = [call for call in module.calls if call.function == function]
    if not calls:       # no main block: a module that runs at import, or one with a main() that is called at module level
        function = "main" if any(name == "main" for name, _params in module.defs) else ""
        calls = [call for call in module.calls if call.function == function]
    bindings: dict[str, str] = {}
    while True:
        located = [(call, *project.locate(module, call.callee)) for call in calls]
        located = [(call, target, name) for call, target, name in located if target is not None]
        own = [action for action in module.actions if action.function == function]
        if len(located) == 1 and not own and handovers < MAX_HANDOVERS:
            call, target, name = located[0]
            bindings = project.bind(module, target, name, call, bindings)
            module, function, handovers = target, name, handovers + 1
            calls = [call for call in module.calls if call.function == function]
            continue
        break
    steps, seen = [], set()
    for call, target, name in located:
        if (target.path, name) in seen:
            continue
        seen.add((target.path, name))
        bound = project.bind(module, target, name, call, bindings)
        start = frozenset({(target.path, name)})
        actions = project.effects(target, name, bound, 1, start)
        near = project.effects(target, name, bound, 1, start, NEAR_DEPTH)
        doc = next((symbol.doc for symbol in getattr(target, "symbols", ()) if symbol.name == name), "")
        steps.append(Step(target.path, name, tuple(dict.fromkeys(actions)), call.when, doc, tuple(dict.fromkeys(near))))
        if len(steps) >= MAX_STEPS:
            break
    return tuple(steps)


def effects_of(modules, path: str, function: str) -> tuple[Action, ...]:
    """What one function does, with the project functions it calls (a web route's handler, say), once each."""
    project = _Project(modules)
    module = project.modules.get(path)
    if module is None:
        return ()
    return tuple(dict.fromkeys(project.effects(module, function, {}, 1, frozenset({(path, function)}))))


def touches(modules, entry: str = "", is_test=lambda path: False) -> tuple[Action, ...]:
    """Every action of every non-test module, once each: as the trace from entry resolved it where it reached it,
    else with constants and option defaults resolved where the module says them."""
    project = _Project(modules)
    reached: dict[tuple[str, int, str], Action] = {}
    for step in trace(modules, entry) if entry else ():
        for action in step.actions:
            key = (action.function, action.line, action.kind)
            if key not in reached or reached[key].target.startswith(("@", "$")):
                reached[key] = action
    out = []
    for module in project.modules.values():
        if is_test(module.path):
            continue
        for action in module.actions:
            where = f"{module.path}:{action.function}"
            found = reached.get((where, action.line, action.kind))
            out.append(found if found is not None else project.resolved(module, action, {}, where))
    return tuple(dict.fromkeys(out))
