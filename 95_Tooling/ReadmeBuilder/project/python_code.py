"""
File: project/python_code.py

Purpose
-------
Read a project's Python files the way Python itself does, through the ast module, and report
  what a README needs: each module's purpose, its top-level classes and functions, what it
  imports, whether it can be run (an if __name__ == "__main__": block), and whether it uses
  argparse, sys.argv, or tkinter; then sort the imports into standard library, internal, and
  possibly third-party, and rank the likely entry points.

Communication / relationships
-----------------------------
Imports nothing from the application. Imported by project/scan.py (analyze_python, PythonSummary,
  ModuleInfo).

Settings / parameters
---------------------
MAX_SOURCE_BYTES (2,000,000) is the largest file parsed; MAX_MODULES (400) the most modules
  analyzed; MAX_LISTED (12) the most classes and functions kept per module. STDLIB_MODULES is
  sys.stdlib_module_names plus __future__. ENTRY_FILENAMES ranks conventional entry-point names
  (run.py, main.py, app.py, cli.py, __main__.py, launcher.py). A module is an entry point when it
  has a main block or one of those names, and is not a test (under tests/ or test/, or named
  test_*.py or *_test.py). Entry points are ranked by: main block, conventional name, closeness to
  the root, then path. A module's purpose is the Purpose section of a six-section header
  docstring; when that is shorter than MIN_PURPOSE_WORDS (5) words, such as a bare project name,
  it is the first paragraph of at least five words outside the other five standard sections, and
  without sections the docstring's first paragraph. Its summary is the first sentence of that,
  at most 200 characters.

Edge cases
----------
Every signal comes from the syntax tree, not from text: a file that merely contains the words
  "sys.argv", "tkinter", or "__main__" in a string or comment does not count (version 1.0.0
  searched the text, so its own analysis.py, which tests for those words, was reported as the
  project's GUI entry point). Only top-level classes and functions are listed, async ones
  included; methods and nested functions are not. Relative imports (from . import x) are
  internal. A file that is too large, cannot be read, does not parse, or is nested too deeply for Python's
  parser (which raises RecursionError or MemoryError rather than SyntaxError) is listed with the
  reason in error and contributes nothing else. Files are decoded as UTF-8 (a byte-order mark is
  dropped and invalid bytes replaced).

Known limitations
-----------------
Imports inside functions and conditional imports count like any other. Whether an import is
  third-party is a guess: anything that is neither standard library nor a module or top-level
  folder of the project. A program started some other way (a console_scripts entry, python -m
  package) is found only if it has a main block or a conventional name.

Examples
--------
From the folder containing run.py:

    from pathlib import Path, PurePosixPath
    from project.python_code import analyze_python

    summary = analyze_python(Path("/path/to/project"), [PurePosixPath("run.py")])
    print(summary.entry_points, summary.external_imports)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import ast
import sys

MAX_SOURCE_BYTES = 2_000_000
MAX_MODULES = 400
MAX_LISTED = 12
MAX_SUMMARY_CHARS = 200
STDLIB_MODULES = frozenset(sys.stdlib_module_names) | {"__future__"}
ENTRY_FILENAMES = ("run.py", "main.py", "app.py", "cli.py", "__main__.py", "launcher.py")


@dataclass(frozen=True)
class ModuleInfo:
    path: str
    summary: str = ""
    purpose: str = ""
    classes: tuple[str, ...] = ()
    functions: tuple[str, ...] = ()
    imports: frozenset[str] = frozenset()
    has_main_block: bool = False
    uses_argparse: bool = False
    uses_sys_argv: bool = False
    uses_tkinter: bool = False
    error: str = ""


@dataclass(frozen=True)
class PythonSummary:
    modules: tuple[ModuleInfo, ...]
    not_analyzed: int                  # .py files past MAX_MODULES
    stdlib_imports: tuple[str, ...]
    internal_imports: tuple[str, ...]
    external_imports: tuple[str, ...]
    entry_points: tuple[str, ...]      # best first

    @property
    def uses_tkinter(self) -> bool:
        return any(module.uses_tkinter for module in self.modules if not is_test_path(module.path))

    @property
    def uses_command_line(self) -> bool:
        return any(module.uses_argparse or module.uses_sys_argv for module in self.modules if not is_test_path(module.path))


def is_test_path(path: str) -> bool:
    parts = PurePosixPath(path).parts
    name = parts[-1].lower() if parts else ""
    return bool({"tests", "test"} & {part.lower() for part in parts[:-1]}) or name.startswith("test_") or name.endswith("_test.py")


def header_sections(docstring: str) -> dict[str, str]:
    """The sections of a docstring written as 'Title' over a line of dashes, each joined into one paragraph."""
    lines = docstring.splitlines()
    sections: dict[str, list[str]] = {}
    current = None
    skip = -1
    for index, line in enumerate(lines):
        if index == skip:
            continue
        following = lines[index + 1].strip() if index + 1 < len(lines) else ""
        if line.strip() and len(following) >= 3 and set(following) == {"-"}:
            current = line.strip()
            sections[current] = []
            skip = index + 1
        elif current is not None:
            sections[current].append(line.strip())
    return {title: " ".join(part for part in parts if part) for title, parts in sections.items()}


STANDARD_SECTIONS = ("Purpose", "Communication / relationships", "Settings / parameters", "Edge cases",
                     "Known limitations", "Examples")
MIN_PURPOSE_WORDS = 5


def _paragraphs(docstring: str) -> list[tuple[str, str]]:
    """(section title or "", paragraph) for every paragraph, headings, their underlines, and File: lines left out."""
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
        if text and len(following) >= 3 and set(following) == {"-"}:
            flush()
            section = text
        elif not text or (len(text) >= 3 and set(text) == {"-"}):
            flush()
        elif not text.startswith(("File:", "#!")):
            paragraph.append(text)
    flush()
    return found


def describe_docstring(docstring: str) -> tuple[str, str]:
    """
    (summary, purpose) from a module docstring. The purpose is the Purpose section of a six-section
    header, or, when that is shorter than MIN_PURPOSE_WORDS words (a bare name), the first paragraph
    of at least that many words outside the other five standard sections; without sections it is
    the first paragraph.
    """
    clean = "".join(char if char.isprintable() or char in "\n\t" else " " for char in docstring)
    purpose = header_sections(clean).get("Purpose", "")
    if len(purpose.split()) < MIN_PURPOSE_WORDS:
        fallback = next((text for section, text in _paragraphs(clean)
                         if section not in STANDARD_SECTIONS[1:] and len(text.split()) >= MIN_PURPOSE_WORDS), "")
        purpose = fallback or purpose or next((text for _section, text in _paragraphs(clean)), "")
    sentence = purpose.split(". ")[0].strip()
    if sentence and not sentence.endswith((".", "!", "?")):
        sentence += "."
    if len(sentence) > MAX_SUMMARY_CHARS:
        sentence = sentence[: MAX_SUMMARY_CHARS - 1].rstrip() + "…"
    return sentence, purpose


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


def analyze_module(root: Path, relative: PurePosixPath) -> ModuleInfo:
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
    except (SyntaxError, ValueError) as exc:
        line = getattr(exc, "lineno", None)
        return ModuleInfo(name, error=f"does not parse (line {line})" if line else "does not parse")
    except (RecursionError, MemoryError):
        return ModuleInfo(name, error="nested too deeply to analyze")
    summary, purpose = describe_docstring(ast.get_docstring(tree) or "")
    imports: set[str] = set()
    uses_sys_argv = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Attribute) and node.attr == "argv" and isinstance(node.value, ast.Name) and node.value.id == "sys":
            uses_sys_argv = True
    classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]
    functions = [node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return ModuleInfo(
        name, summary, purpose, tuple(classes[:MAX_LISTED]), tuple(functions[:MAX_LISTED]), frozenset(imports),
        has_main_block=any(_is_main_block(node) for node in tree.body),
        uses_argparse="argparse" in imports, uses_sys_argv=uses_sys_argv, uses_tkinter="tkinter" in imports,
    )


def _entry_rank(module: ModuleInfo) -> tuple:
    path = PurePosixPath(module.path)
    name = path.name.lower()
    named = ENTRY_FILENAMES.index(name) if name in ENTRY_FILENAMES else len(ENTRY_FILENAMES)
    return (not module.has_main_block, named, len(path.parts), module.path.lower())


def analyze_python(root: Path, files: list[PurePosixPath] | tuple[PurePosixPath, ...]) -> PythonSummary:
    python_files = [path for path in files if path.suffix.lower() == ".py"]
    modules = tuple(analyze_module(root, path) for path in python_files[:MAX_MODULES])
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
