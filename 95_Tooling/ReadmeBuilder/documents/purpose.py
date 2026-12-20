"""
File: documents/purpose.py

Purpose
-------
Infer what kind of project a scan describes (desktop app, command-line tool, web service, data
  analysis, compiler, archiver, security tool, game, simulation, library, documentation generator,
  test suite) from the imports, file names, and file types it actually contains, and record the
  evidence for each guess so the README can say why.

Communication / relationships
-----------------------------
Imports project/scan.py (ProjectScan) and project/python_code.py (is_test_path). Imported by
  documents/readme.py (the at-a-glance "Project type" row), documents/wording.py (the project-type
  evidence note), and tests/test_purpose.py.

Settings / parameters
---------------------
RULES is an ordered tuple of (label, modules, name words, suffixes). A rule matches when any listed
  module is imported by non-test code, any word appears in a non-test file stem, or any suffix is
  present. detect_purposes(scan) returns Purpose(label, evidence) items in RULES order; scans with a
  window or command line add those interfaces first.

Edge cases
----------
Test files never count as evidence, so a project that only tests an HTTP client is not a web
  service.
  A project with Python modules but no entry point is reported as a library. No match returns ().

Known limitations
-----------------
Heuristic: a file named parser.py suggests a language tool even in a project that parses CSV. The
  README labels these as detected, and README_ANALYSIS.md lists the evidence.

Examples
--------
    from pathlib import Path
    from project.scan import scan_project
    from documents.purpose import detect_purposes
    print(detect_purposes(scan_project(Path("."))))
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath

from project.python_code import is_test_path
from project.scan import ProjectScan

RULES = (
    ("Web service or HTTP client", {"flask", "fastapi", "django", "aiohttp", "http", "urllib", "requests", "socketserver"}, {"server", "api", "routes"}, set()),
    ("Data analysis", {"pandas", "numpy", "scipy", "statistics", "matplotlib"}, {"dataset", "stats", "plot"}, {".csv", ".tsv", ".ipynb", ".parquet"}),
    ("Compiler, interpreter, or language tool", set(), {"lexer", "parser", "tokenizer", "compiler", "codegen", "interpreter", "ast"}, {".bcc", ".asm"}),
    ("Archiving, backup, or packaging", {"zipfile", "tarfile", "shutil", "gzip", "lzma", "bz2"}, {"archive", "backup", "snapshot", "export", "pack"}, set()),
    ("Security, hashing, or encryption", {"hashlib", "hmac", "secrets", "ssl", "cryptography"}, {"crypto", "encrypt", "security", "auth", "hash", "warden"}, {".sha256"}),
    ("Database-backed application", {"sqlite3", "sqlalchemy"}, {"database", "db", "models", "schema"}, {".sqlite", ".db", ".sql"}),
    ("Game or interactive simulation", {"pygame", "turtle"}, {"game", "simulation", "sim", "world", "engine", "npc"}, set()),
    ("Documentation generator", set(), {"markdown", "manual", "docgen", "readmebuilder"}, set()),
    ("Operating-system or low-level tool", {"ctypes", "mmap", "struct"}, {"kernel", "boot", "framebuffer", "driver"}, {".exe", ".dll"}),
)


@dataclass(frozen=True)
class Purpose:
    label: str
    evidence: tuple[str, ...]


def detect_purposes(scan: ProjectScan) -> tuple[Purpose, ...]:
    code = [m for m in scan.python.modules if not is_test_path(m.path)]
    imports = {}
    for module in code:
        for name in module.imports:
            imports.setdefault(name, module.path)
    stems = {}
    for path in scan.listing.files:
        if not is_test_path(path.as_posix()):
            for word in PurePosixPath(path).stem.lower().replace("-", "_").split("_"):
                stems.setdefault(word, path.as_posix())
    found = []
    if scan.has_window:
        found.append(Purpose("Desktop application", ("imports tkinter",)))
    if scan.has_command_line:
        found.append(Purpose("Command-line tool", ("parses command-line arguments",)))
    for label, modules, words, suffixes in RULES:
        evidence = [f"{imports[m]} imports {m}" for m in sorted(modules) if m in imports]
        evidence += [f"file {stems[w]}" for w in sorted(words) if w in stems]
        evidence += [f"{scan.extension_counts[s]} {s} file(s)" for s in sorted(suffixes) if s in scan.extension_counts]
        if evidence:
            found.append(Purpose(label, tuple(evidence[:4])))
    if code and not scan.entry_point:
        found.append(Purpose("Reusable library", ("Python modules with no entry point",)))
    tests = [m for m in scan.python.modules if is_test_path(m.path) and m.test_count]
    if tests and len(tests) >= max(1, len(code)):
        found.append(Purpose("Test-heavy project", (f"{len(tests)} test files for {len(code)} source modules",)))
    return tuple(found)
