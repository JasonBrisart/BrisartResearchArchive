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
Imports project/scan.py (ProjectScan, including touches: what the code reads, writes, and
  connects to, from project/behaviour.py) and project/python_code.py (is_test_path). Imported by
  documents/readme.py (kind_of_project, the at-a-glance "Kind of project" row), documents/wording.py (the project-type
  evidence note), and tests/test_purpose.py.

Settings / parameters
---------------------
RULES is an ordered tuple of (label, modules, supporting modules, name words, suffixes). A rule
  matches when any listed module is imported by non-test code, any word appears in a non-test file
  stem, or any suffix is present. A supporting module (shutil for archiving, struct for low-level
  work, hashlib for security) never makes a rule match on its own, because nearly every tool copies
  files, packs bytes, or fingerprints files for a cache;
  it is added to the evidence only when another signal already matched. detect_purposes(scan) returns Purpose(label, evidence) items in RULES order; scans with a
  window or command line add those interfaces first. kind_of_project(scan) joins up to MAX_KINDS
  (2) labels that are not interfaces into one phrase ("Documentation generator"), or the
  interfaces when nothing else was found; labels the code's own actions back (BACKED_BY, from
  ProjectScan.touches) come first, and the web label is narrowed to "Web service" when the code
  serves or answers requests and to "HTTP client" when it only makes them.

Edge cases
----------
Test files never count as evidence, so a project that only tests an HTTP client is not a web
  service. A project that copies files with shutil is not called an archiver unless it also imports
  zipfile, tarfile, or a compression module, or has a file named for archiving; likewise a project
  that only hashes files (to name a cache entry or check a download) is not called a security tool
  unless it also imports hmac, secrets, ssl, or cryptography, or has a file named for security.
  kind_of_project(scan) leaves the interfaces out when anything else was found, because the
  README's Interface row already names them.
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

# (label, modules, supporting modules, name words, suffixes). A supporting module is too general to
# say what a project is for on its own (shutil copies files for nearly every tool; struct packs
# bytes for any binary format), so it is listed as evidence only beside a signal from another column.
RULES = (
    ("Web service or HTTP client", {"flask", "fastapi", "django", "aiohttp", "http", "urllib", "requests", "socketserver"}, set(), {"server", "api", "routes"}, set()),
    ("Data analysis", {"pandas", "numpy", "scipy", "statistics", "matplotlib"}, set(), {"dataset", "stats", "plot"}, {".csv", ".tsv", ".ipynb", ".parquet"}),
    ("Compiler, interpreter, or language tool", set(), set(), {"lexer", "parser", "tokenizer", "compiler", "codegen", "interpreter", "ast"}, {".bcc", ".asm"}),
    ("Archiving, backup, or packaging", {"zipfile", "tarfile", "gzip", "lzma", "bz2"}, {"shutil"}, {"archive", "backup", "snapshot", "export", "pack"}, set()),
    ("Security, hashing, or encryption", {"hmac", "secrets", "ssl", "cryptography"}, {"hashlib"}, {"crypto", "encrypt", "security", "auth", "hash", "warden"}, {".sha256"}),
    ("Database-backed application", {"sqlite3", "sqlalchemy"}, set(), {"database", "db", "models", "schema"}, {".sqlite", ".db", ".sql"}),
    ("Game or interactive simulation", {"pygame", "turtle"}, set(), {"game", "simulation", "sim", "world", "engine", "npc"}, set()),
    ("Documentation generator", set(), set(), {"markdown", "manual", "docgen", "readmebuilder"}, set()),
    ("Operating-system or low-level tool", {"ctypes", "mmap"}, {"struct"}, {"kernel", "boot", "framebuffer", "driver"}, {".exe", ".dll"}),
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
    for label, modules, supporting, words, suffixes in RULES:
        evidence = [f"{imports[m]} imports {m}" for m in sorted(modules) if m in imports]
        evidence += [f"file {stems[w]}" for w in sorted(words) if w in stems]
        evidence += [f"{scan.extension_counts[s]} {s} file(s)" for s in sorted(suffixes) if s in scan.extension_counts]
        if evidence:
            evidence += [f"{imports[m]} imports {m}" for m in sorted(supporting) if m in imports]
            found.append(Purpose(label, tuple(evidence[:4])))
    if code and not scan.entry_point:
        found.append(Purpose("Reusable library", ("Python modules with no entry point",)))
    tests = [m for m in scan.python.modules if is_test_path(m.path) and m.test_count]
    if tests and len(tests) >= max(1, len(code)):
        found.append(Purpose("Test-heavy project", (f"{len(tests)} test files for {len(code)} source modules",)))
    return tuple(found)


INTERFACES = ("Desktop application", "Command-line tool")


# What the code itself does that backs a label (project/behaviour.py action kinds), so the kinds the
# program demonstrably does come first and an import used once does not lead the description.
BACKED_BY = {
    "Web service or HTTP client": ("request", "serves", "route"), "Database-backed application": ("database", "table"),
    "Archiving, backup, or packaging": ("archive",), "Security, hashing, or encryption": ("hashes",),
}
MAX_KINDS = 2


def _label(scan: ProjectScan, label: str) -> str:
    """A label narrowed by what the code does: the web label becomes "Web service" or "HTTP client"."""
    if label != "Web service or HTTP client":
        return label
    kinds = {action.kind for action in scan.touches}
    if kinds & {"serves", "route"}:
        return "Web service"
    return "HTTP client" if "request" in kinds else label


def kind_of_project(scan: ProjectScan) -> str:
    """What the project is, as one phrase for the at-a-glance table: what it does, without the interfaces the
    Interface row already names; the interfaces only when nothing else was found. At most MAX_KINDS kinds, those
    the code's own actions back first (BACKED_BY), so the phrase stays short and leads with what the program does."""
    labels = [purpose.label for purpose in detect_purposes(scan)]
    kinds = [label for label in labels if label not in INTERFACES] or labels
    if not kinds:
        return ""
    counts: dict[str, int] = {}
    for action in scan.touches:
        for label, backing in BACKED_BY.items():
            if action.kind in backing:
                counts[label] = counts.get(label, 0) + 1
    kinds = [_label(scan, label) for label in sorted(kinds, key=lambda label: -counts.get(label, 0))[:MAX_KINDS]]
    words = [kinds[0]] + [label if label[1:2].isupper() else label[:1].lower() + label[1:] for label in kinds[1:]]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]
