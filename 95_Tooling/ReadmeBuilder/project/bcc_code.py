"""
File: project/bcc_code.py

Purpose
-------
Read Brisart Custom Code (.bcc) source files for the two things a README needs and that BCC
  files are known to contain: the "##" comment header at the top of each file, with its
  six-section layout (Purpose, Communication / relationships, and so on), and the job
  declarations, "job name(parameters):". Python projects are read through the syntax tree in
  project/python_code.py; BCC has no parser in Python's standard library, so this module reads
  lines and claims nothing beyond those two forms.

Communication / relationships
-----------------------------
Imports project/python_code.py (first_sentence, header_sections) and project/parallel.py
  (ordered_map, so .bcc files are read on several threads, in file order). Imported by
  project/scan.py (analyze_bcc, BccModule, stored on ProjectScan.bcc), documents/guide.py (jobs
  in the code guide), documents/folders.py (a .bcc file's Purpose as its summary), and
  documents/manifest.py (bcc_analysis). tests/test_bcc_code.py exercises it.

Settings / parameters
---------------------
analyze_bcc(root, files) returns one BccModule per .bcc file among files, up to MAX_BCC_FILES
  (400): path, summary (the first sentence of the Purpose section), sections (every header
  section, as project/python_code.py keeps them), jobs (BccJob: name, parameters as written,
  and line number, in file order), and error. The header is the run of lines starting with "##"
  before the first other non-blank line; "## Title:" starts a section and the text after the
  colon, if any, begins it. A job is a line matching JOB: optional indentation, the word job,
  a name, and a parenthesised parameter list on that line. MAX_BCC_BYTES (2,000,000) is the
  largest file read.

Edge cases
----------
Files are decoded as UTF-8 with invalid bytes replaced. Text inside a "##" comment or a string
  that looks like a job declaration is not a job, because only lines that start with "job" after
  indentation count. A file over the size limit or unreadable is listed with the reason in
  error. Test files (project/python_code.py is_test_path) are read but their jobs are not shown
  in the code guide.

Known limitations
-----------------
BCC's syntax is still changing. If the job keyword or the comment marker changes, this module
  must change with it; until then such files are listed with no jobs and no summary rather than
  with wrong ones. Types, constants, and calls between files are not read, so folder drafts do
  not show what a BCC file uses or what uses it.

Examples
--------
From the folder containing run.py:
    from pathlib import Path, PurePosixPath
    from project.bcc_code import analyze_bcc
    for module in analyze_bcc(Path("/path/to/BCC"), [PurePosixPath("compiler/arm64.bcc")]):
        print(module.path, module.summary, [job.name for job in module.jobs])
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
import re

from project.parallel import ordered_map
from project.python_code import first_sentence, header_sections

MAX_BCC_FILES = 400
MAX_BCC_BYTES = 2_000_000
JOB = re.compile(r"^\s*job\s+([A-Za-z_][\w]*)\s*\(([^)\n]*)\)")
SECTION = re.compile(r"^([A-Z][\w /]+):\s*(.*)$")


@dataclass(frozen=True)
class BccJob:
    name: str
    parameters: str
    line: int


@dataclass(frozen=True)
class BccModule:
    path: str
    summary: str = ""
    sections: dict[str, str] = field(default_factory=dict)
    jobs: tuple[BccJob, ...] = ()
    error: str = ""


def _header(lines: list[str]) -> dict[str, str]:
    """The leading ## comment block, rewritten in the Title / dashes layout header_sections reads."""
    rewritten: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if rewritten:
                break
            continue
        if not stripped.startswith("##"):
            break
        body = stripped[2:]
        body = body[1:] if body.startswith(" ") else body
        match = SECTION.match(body)
        if match and not body.startswith(" "):
            rewritten += [match.group(1), "-" * len(match.group(1))]
            if match.group(2):
                rewritten.append(match.group(2))
        else:
            rewritten.append(body)
    return header_sections("\n".join(rewritten))


def analyze_bcc_file(root: Path, relative: PurePosixPath) -> BccModule:
    path = root.joinpath(*relative.parts)
    name = relative.as_posix()
    try:
        if path.stat().st_size > MAX_BCC_BYTES:
            return BccModule(name, error=f"larger than {MAX_BCC_BYTES:,} bytes, not read")
        text = path.read_bytes().decode("utf-8-sig", errors="replace")
    except OSError as exc:
        return BccModule(name, error=f"could not be read ({exc.strerror or exc})")
    lines = text.splitlines()
    sections = _header(lines)
    purpose = " ".join(line.strip() for line in sections.get("Purpose", "").splitlines() if line.strip())
    jobs = tuple(BccJob(match.group(1), " ".join(match.group(2).split()), number)
                 for number, line in enumerate(lines, 1) for match in [JOB.match(line)] if match)
    return BccModule(name, first_sentence(purpose) if purpose else "", sections, jobs)


def analyze_bcc(root: Path, files) -> tuple[BccModule, ...]:
    paths = [path for path in files if path.suffix.lower() == ".bcc"][:MAX_BCC_FILES]
    return tuple(ordered_map(lambda path: analyze_bcc_file(root, path), paths))
