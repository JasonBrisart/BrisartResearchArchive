"""
File: project/kinds.py

Purpose
-------
Name what a file is from its name and extension alone, so README tables can describe files that
  have no docstring or heading (configuration, data, scripts, assets, build files, and BCC sources).

Communication / relationships
-----------------------------
Standard library only (pathlib). Imported by documents/folders.py (file_summary, for files with
  no header or title), documents/guide.py (the role of files in the code guide), and
  tests/test_kinds.py.

Settings / parameters
---------------------
EXACT_NAMES maps lower-case file names to roles and is checked first; NAME_PREFIXES matches the
  start of a name; EXTENSION_ROLES maps lower-case suffixes. file_role(path) returns "" when
  nothing matches.

Edge cases
----------
Matching is case-insensitive. A name match wins over its extension, so conftest.py is a pytest
  fixture file rather than generic Python. Double suffixes such as .tar.gz use the last suffix.

Known limitations
-----------------
Roles come from names, not contents: a file named config.json is reported as configuration even if
  it holds something else. Unknown extensions return "".

Examples
--------
    from pathlib import PurePosixPath
    from project.kinds import file_role
    print(file_role(PurePosixPath("Dockerfile")))
"""

from __future__ import annotations

from pathlib import PurePosixPath

EXACT_NAMES = {
    "dockerfile": "Docker image build recipe", "makefile": "Make build targets",
    "pyproject.toml": "Python packaging and tool configuration", "setup.py": "Python package install script",
    "setup.cfg": "Python packaging configuration", "conftest.py": "pytest fixtures shared by the tests",
    "__main__.py": "Run-as-module entry point (python -m)", "version.py": "Version and identity constants",
    "run.py": "Program launcher", "cli.py": "Command-line interface", "main.py": "Program entry point",
    "changelog.md": "Release history", "contributing.md": "Contribution guidelines",
    "security.md": "Security policy and reporting", "known_issues.md": "Known issues and bug reports",
    ".gitignore": "Files Git should not track", ".gitattributes": "Git per-path settings",
    ".editorconfig": "Editor formatting rules", "tox.ini": "tox test-environment configuration",
    "pytest.ini": "pytest configuration", "manifest.in": "Files included in a source distribution",
    "package.json": "Node.js package manifest and scripts", "cargo.toml": "Rust crate manifest",
    "go.mod": "Go module definition", "cmakelists.txt": "CMake build configuration",
    "codeowners": "Review ownership rules", "readme.md": "Documentation for this folder",
}
NAME_PREFIXES = (
    ("license", "License or redistribution terms"), ("copying", "License or redistribution terms"),
    ("requirements", "Python dependency list"), ("test_", "Automated test module"),
    ("bench_", "Benchmark script"), ("migrate", "Data or schema migration"),
)
EXTENSION_ROLES = {
    ".py": "Python source", ".pyw": "Python windowed program", ".bcc": "BCC (Brisart Custom Code) source",
    ".bccpkg": "BCC package manifest", ".sha256": "SHA-256 checksum", ".args": "Recorded program arguments",
    ".input": "Recorded program input", ".expected": "Expected output for a test", ".exit": "Expected exit code",
    ".json": "JSON data or configuration", ".toml": "TOML configuration", ".yaml": "YAML configuration or data",
    ".yml": "YAML configuration or data", ".ini": "INI settings", ".cfg": "Configuration", ".env": "Environment variables",
    ".csv": "Tabular CSV data", ".tsv": "Tabular TSV data", ".xlsx": "Excel workbook", ".parquet": "Parquet columnar data",
    ".sqlite": "SQLite database", ".db": "Database file", ".sql": "SQL statements or schema",
    ".sh": "Shell script", ".bat": "Windows batch script", ".cmd": "Windows command script", ".ps1": "PowerShell script",
    ".html": "HTML page", ".css": "Stylesheet", ".js": "JavaScript source", ".ts": "TypeScript source",
    ".c": "C source", ".h": "C header", ".cpp": "C++ source", ".rs": "Rust source", ".go": "Go source",
    ".java": "Java source", ".cs": "C# source", ".asm": "Assembly source",
    ".png": "PNG image", ".jpg": "JPEG image", ".jpeg": "JPEG image", ".gif": "GIF image", ".ico": "Icon",
    ".svg": "SVG vector image", ".wav": "WAV audio", ".mp3": "MP3 audio", ".ttf": "Font",
    ".md": "Markdown document", ".txt": "Plain-text document", ".pdf": "PDF document", ".docx": "Word document",
    ".ipynb": "Jupyter notebook", ".log": "Log output", ".zip": "ZIP archive", ".gz": "Gzip archive",
    ".exe": "Windows executable", ".dll": "Windows library", ".whl": "Python wheel",
}


def file_role(path: PurePosixPath) -> str:
    name = path.name.lower()
    if name in EXACT_NAMES:
        return EXACT_NAMES[name]
    for prefix, role in NAME_PREFIXES:
        if name.startswith(prefix):
            return role
    return EXTENSION_ROLES.get(path.suffix.lower(), "")
