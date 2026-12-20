"""
File: export/render.py

Purpose
-------
Turn a finished scan into the export's text files: PROJECT_CONTEXT.md (streamed to an open
  file one embedded file at a time, with its table of contents, overview sections, and archive
  section), the PROJECT_MANIFEST.json dictionary, PROJECT_SUMMARY.txt, and the
  source-completeness report. Also owns the text handling only
  rendering needs: reading captured text with optional secret-line redaction, Markdown
  escaping and fences, and fence language hints. The ZIP is export/snapshot.py's job.

Communication / relationships
-----------------------------
Imports application/identity.py (attribution and manifest name), export/archives.py (ArchiveReport,
  archive_tree), export/git_state.py (GitState), export/scan.py
  (ScanResult, build_tree, visible_name, SOURCE_COMPLETENESS_FAILURE_REASONS), and export/settings.py
  (ScanSettings, AUTO_WORKERS, resolve_workers). Imported only by export/pipeline.py, which hands
  write_context_markdown a ContextParts (export/context_parts.py) and writes the returned manifest
  and summary. write_context_markdown calls boundary(handle) before every ## section, embedded file,
  archive, and archive file; a ContextParts starts a new part only at those places (or, for one
  piece longer than a part, at a line break), and any other handle ignores them.

Settings / parameters
---------------------
Sections follow the ScanSettings toggles, in this order: Table of Contents, Export Summary, Export
  Settings, Git State, Source Completeness Check, Skip Reason Summary, Skipped File Details, File Type
  Summary, Largest Files, Folder Tree, File Index, Included File Contents, Archive Contents.
  planned_sections is the one place that decides which exist; the table of contents and the
  manifest's sections list both come from it, and tests/test_export.py checks that the headings of a
  real export equal it. Export Summary, Source Completeness Check, and Skip Reason Summary follow the
  expert switches include_export_summary, include_completeness_check, and include_skip_summary
  (on by default). The Folder Tree's fence is source_fence(tree), so a name holding ``` cannot close
  it. Skipped File Details with a limit of 0 writes only its note, which names the manifest only
  when write_manifest is on. build_manifest and build_summary_text take the context part files
  when a character limit is set (context_files: name and characters per part). The header is a bullet list (consecutive plain lines run together into one
  paragraph in every Markdown renderer). File Type Summary and Largest Files (LARGEST_FILES_LIMIT, 10)
  come from the included files' records, so they add no read of any file; the Lines column follows
  include_line_counts. When archive scanning is on, an Archive Contents section
  (write_archives_markdown) is written last, after the embedded files: for each archive, a
  folder tree (nested archives shown as folders), a table of what is listed without contents,
  and the full text of every captured file under a #### heading whose path joins layers with
  "!/". It is streamed from the spool one file at a time. The manifest gains an archives list
  (per entry: path, kind, bytes, status, note, and the hash and line count when those settings
  are on) and the summary an Archive Contents count. The headings are written so that a reader
  splitting the file on "### `" still finds only the project's own files. With it off, none of
  those appear and the outputs are unchanged. A binary file (FileRecord.binary) is written under
  Included File Contents as one binary_note line, never as text. File contents come from
  ScanResult.captured_paths when present (always, under the pipeline), otherwise from the
  original files. The manifest keeps settings.workers as requested and adds
  summary.capture_workers, the count actually used; the Markdown and summary show both, for
  example "8 (auto)" or "4 (requested 16, limited to available CPU cores)"; when the memory limit
  cut the count below what the cores allow, the reason says so instead ("2 (auto, limited by the
  memory limit)"). Given the export's MemoryGuard (memory), the manifest gains a memory block
  (limit_percent or limit_mb, whichever was set, the other null; limit_bytes; total_bytes;
  usage_measured; peak_bytes_so_far; throttled) and the summary a Memory line; the Export Settings
  table lists the memory limit as a percentage or in MB. Redaction replaces
  any line where password, passwd, pwd, secret, secret_key, token, api_key, access_key, private_key,
  client_secret, or authorization is followed by : or = (with an optional closing quote between, so JSON
  and YAML keys such as "password": match; before v4.7.0 they did not). Text that came from a Git
  repository (branch, HEAD, warnings), the project root, and every archive note go through
  escape_table_cell like every other name, and escape_table_cell passes text through visible_name,
  so control and bidirectional characters show as \\uXXXX. Redaction (v4.8.0) also replaces a
  line holding a secret recognised by its value (_SECRET_VALUES: AWS access key ids, GitHub,
  Slack, Google, Stripe, and OpenAI-style keys, JSON Web Tokens, and a password written into a URL
  as scheme://user:password@, unless the password is a {placeholder}, $VARIABLE, %(name)s, or
  <placeholder>), and replaces each PEM private key block, BEGIN line to END line (or to the end
  when END is missing), with one [[REDACTED PRIVATE KEY BLOCK]] line.
  For speed, one whole-text search decides whether any line can match, and ASCII text is
  searched lowercased with a case-sensitive copy of the pattern (has_secret); both give
  exactly the line-by-line result. source_fence finds backtick runs with a regex. language_hint
  fences .bcc, .bccdoc, .bccv, and .bccpkg as bcc, bccdoc, bccv, and bccpkg; the recorded BCC
  files (.args, .exit, .expected, .input, .seal, .sha256) are plain text.

Edge cases
----------
An empty scan renders "No files were included." instead of an index table. The Markdown
  skipped-details table is capped at skipped_details_limit (negative values count as zero);
  the manifest always lists every skip. Unreadable text renders a diagnostic line instead of
  raising, and invalid UTF-8 is replaced. Git sections distinguish disabled, not a
  repository, and partially readable.

Known limitations
-----------------
Redaction is heuristic, can miss secrets or hide harmless lines, and applies only to rendered
  text: ZIP members and hashes are the original bytes. Escaping protects Markdown structure; it
  is not a general sanitizer.

Examples
--------
Usage from the directory containing run.py:

    from pathlib import Path
    from export.settings import settings_for_profile
    from export.scan import collect_included_files
    from export.render import build_manifest

    root = Path("/path/to/project").resolve()
    settings = settings_for_profile("archive")
    scan = collect_included_files(root, settings)
    manifest = build_manifest(root, scan, settings, "example build")
    print(manifest["source_completeness"]["status"], manifest["summary"]["capture_workers"])
"""

from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import TextIO
import re

from application.identity import AFFILIATION, APP_NAME, APP_VERSION, AUTHOR, CONTEXT_STEM, CONTEXT_SUFFIX, MANIFEST_FILENAME
from export.archives import ArchiveReport, archive_tree
from export.git_state import GitState
from export.scan import SOURCE_COMPLETENESS_FAILURE_REASONS, FileRecord, ScanResult, build_tree, visible_name
from export.settings import AUTO_WORKERS, UNLIMITED_DEPTH, ScanSettings, resolve_workers

# A key name, then (optionally) the quote that closes it, then : or =. The closing quote is what lets
# {"password": "x"} and 'api_key': x match; before v4.7.0 only password: x and password = x did.
_SECRET_KEYS = (
    r"(?:password|passwd|pwd|secret[_-]?key|secret|token|api[_-]?key|access[_-]?key|private[_-]?key"
    r"|client[_-]?secret|authorization)[\"']?\s*[:=]"
)
_SECRET_PATTERN = re.compile(r"(?i)" + _SECRET_KEYS)
# The same pattern without (?i), for ASCII text that has been lowercased. For ASCII the
# two are equivalent, and Python's re runs this one about nine times faster.
_SECRET_PATTERN_LOWER = re.compile(_SECRET_KEYS)


# Secrets recognised by their value rather than a key name: access keys and tokens whose format is published by
# their issuer (AWS, GitHub, Slack, Google, Stripe, OpenAI-style sk- keys, JSON Web Tokens), and a user name and
# password written into a URL (scheme://user:password@host). A password that starts with {, $, %, or < is a
# template placeholder ({password}, $PASS, %(pw)s, <password>), not a password, and is left alone.
_SECRET_VALUES = re.compile(
    r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"
    r"|\bgh[pousr]_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{22,}"
    r"|\bxox[abposr]-[A-Za-z0-9-]{10,}"
    r"|\bAIza[0-9A-Za-z_\-]{35}"
    r"|\b[sr]k_live_[0-9A-Za-z]{16,}"
    r"|\bsk-[A-Za-z0-9_\-]{32,}"
    r"|\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"
    r"|[A-Za-z][A-Za-z0-9+.\-]*://[^\s/:@]+:(?![{$%<])[^\s/@]+@"
)
# A PEM private key: every line from its BEGIN line to its END line is one secret.
_PRIVATE_KEY_BEGIN = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY( BLOCK)?-----")
_PRIVATE_KEY_END = re.compile(r"-----END [A-Z0-9 ]*PRIVATE KEY( BLOCK)?-----")
REDACTED_LINE = "[[REDACTED POSSIBLE SECRET LINE]]"
REDACTED_KEY_BLOCK = "[[REDACTED PRIVATE KEY BLOCK]]"


def has_secret(text: str) -> bool:
    if _SECRET_VALUES.search(text) is not None:
        return True
    if text.isascii():
        return _SECRET_PATTERN_LOWER.search(text.lower()) is not None
    return _SECRET_PATTERN.search(text) is not None


def safe_read(path: Path, redact_sensitive_lines: bool = True) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            return f"[[Could not read file: {exc}]]"
    except Exception as exc:
        return f"[[Could not read file: {exc}]]"
    return redact_text(text) if redact_sensitive_lines else text


def redact_text(text: str) -> str:
    """
    Replace each line that looks like a password, token, or key with a placeholder line, and each
    PEM private key block (BEGIN line to END line, or to the end of the text when the END line is
    missing) with one placeholder line.
    """
    lines = text.splitlines()
    if "PRIVATE KEY" in text and _PRIVATE_KEY_BEGIN.search(text):
        kept: list[str] = []
        inside = False
        for line in lines:
            if inside:
                inside = _PRIVATE_KEY_END.search(line) is None
                continue
            begin = _PRIVATE_KEY_BEGIN.search(line)
            if begin is None:
                kept.append(line)
                continue
            kept.append(REDACTED_KEY_BLOCK)
            inside = _PRIVATE_KEY_END.search(line, begin.end()) is None
        lines = kept
    # One search over the whole text rules out nearly every file; any line that matches
    # on its own also matches here, so only files with a hit are checked line by line.
    if has_secret(text):
        lines = [REDACTED_LINE if has_secret(line) else line for line in lines]
    return "\n".join(lines)


def language_hint(path: Path) -> str:
    suffix = path.suffix.lower()
    mapping = {
        ".py": "python", ".json": "json", ".csv": "csv", ".txt": "text",
        ".md": "markdown", ".rst": "rst", ".toml": "toml", ".ini": "ini",
        ".cfg": "ini", ".yaml": "yaml", ".yml": "yaml", ".html": "html",
        ".css": "css", ".js": "javascript", ".jsx": "jsx", ".ts": "typescript",
        ".tsx": "tsx", ".sql": "sql", ".xml": "xml", ".bat": "bat",
        ".ps1": "powershell", ".sh": "bash", ".java": "java", ".c": "c",
        ".cpp": "cpp", ".h": "c", ".hpp": "cpp", ".cs": "csharp", ".go": "go",
        ".rs": "rust", ".rb": "ruby", ".php": "php", ".swift": "swift",
        ".kt": "kotlin", ".kts": "kotlin", ".r": "r", ".pl": "perl", ".lua": "lua", ".bcc": "bcc",
        ".bccdoc": "bccdoc", ".bccv": "bccv", ".bccpkg": "bccpkg",
    }
    if path.name.lower() in {".gitignore", ".dockerignore"}:
        return "text"
    return mapping.get(suffix, "text")


def escape_table_cell(value: str) -> str:
    """
    Make a value safe inside a Markdown table cell or `code span`: backticks
    become apostrophes (a backtick would close the span early), pipes are
    escaped, newlines are flattened, and every other control or bidirectional
    character is written as \\uXXXX (visible_name), so it cannot change how the
    line reads.
    """
    value = value.replace("\r\n", " ").replace("\n", " ").replace("\r", "")
    return (
        visible_name(value).replace("`", "'")
        .replace("|", "\\|")
        .replace("\n", " ")
        .replace("\r", "")
    )


def source_completeness_report(scan: ScanResult, settings: ScanSettings) -> dict:
    failures = [r for r in scan.skipped_records if r.reason in SOURCE_COMPLETENESS_FAILURE_REASONS]
    included_count = len(scan.included_records)
    failed_count = len(failures)
    status = "PASS" if failed_count == 0 else "FAIL"
    return {
        "required": settings.require_complete_source, "status": status,
        "included_source_files": included_count, "missing_or_blocked_source_files": failed_count,
        "failure_reasons": sorted(SOURCE_COMPLETENESS_FAILURE_REASONS),
        "failures": [asdict(r) for r in failures],
    }


def describe_workers(scan: ScanResult, settings: ScanSettings) -> str:
    used = scan.workers_used
    # Fewer threads than the cores allow can only come from the memory limit (export/memory.py).
    memory = ", limited by the memory limit" if used < resolve_workers(settings.workers) else ""
    if settings.workers == AUTO_WORKERS:
        return f"{used} (auto{memory})"
    if memory:
        return f"{used} (requested {settings.workers}{memory})"
    if settings.workers != used:
        return f"{used} (requested {settings.workers}, limited to available CPU cores)"
    return f"{used} (requested {used})"


def git_state_report(git_state: GitState | None) -> dict | None:
    if git_state is None:
        return None
    return asdict(git_state)


def append_git_state_markdown(chunks: list[str], git_state: GitState | None) -> None:
    chunks.append("## Git State")
    chunks.append("")
    if git_state is None:
        chunks.append("_Git state detection was disabled for this build._")
        chunks.append("")
        return
    if not git_state.is_git_repo:
        chunks.append("_No `.git` directory was found under the project root; this project is not tracked by git, or the export was run against a subfolder that does not contain it._")
        chunks.append("")
        return
    chunks.append(f"- Branch: **{escape_table_cell(git_state.branch or '(detached HEAD)')}**")
    chunks.append(f"- HEAD commit: `{escape_table_cell(git_state.head_commit or 'unknown')}`")
    if git_state.is_dirty is None:
        dirty_display = f"**unknown** ({git_state.dirty_status})"
    elif git_state.is_dirty:
        dirty_display = f"**True** ({git_state.dirty_status})"
    else:
        dirty_display = f"**False** ({git_state.dirty_status})"
    chunks.append(f"- Working tree dirty: {dirty_display}")
    chunks.append(f"- Modified/deleted files vs HEAD: **{len(git_state.modified_files)}**")
    chunks.append(f"- Untracked files: **{len(git_state.untracked_files)}**")
    chunks.append("")
    if git_state.modified_files or git_state.untracked_files:
        if git_state.modified_files:
            chunks.append("**Modified or deleted since HEAD:**")
            chunks.append("")
            for path in git_state.modified_files:
                chunks.append(f"- `{escape_table_cell(path)}`")
            chunks.append("")
        if git_state.untracked_files:
            chunks.append("**Untracked:**")
            chunks.append("")
            for path in git_state.untracked_files:
                chunks.append(f"- `{escape_table_cell(path)}`")
            chunks.append("")
    if git_state.recent_commits:
        chunks.append("**Recent commits (HEAD first):**")
        chunks.append("")
        for commit_line in git_state.recent_commits:
            chunks.append(f"- `{escape_table_cell(commit_line)}`")
        chunks.append("")
    if git_state.warnings:
        chunks.append("> **Note:** git state detection was only partially possible for this repository:")
        for warning in git_state.warnings:
            chunks.append(f"> - {escape_table_cell(warning)}")
        chunks.append("")


def context_files_report(context_files: list[tuple[Path, int]] | None) -> list[dict] | None:
    """The context part files as the manifest lists them: name and characters, in order."""
    if context_files is None:
        return None
    return [{"name": path.name, "characters": characters} for path, characters in context_files]


def build_manifest(root: Path, scan: ScanResult, settings: ScanSettings, created: str, git_state: GitState | None = None, archives: tuple[ArchiveReport, ...] | None = None, context_files: list[tuple[Path, int]] | None = None, memory=None) -> dict:
    manifest = {
        "created": created, "app_name": APP_NAME, "version": APP_VERSION, "author": AUTHOR,
        "affiliation": AFFILIATION, "root": str(root),
        "settings": settings.to_jsonable(),
        "summary": {
            "included_count": len(scan.included_records), "skipped_count": len(scan.skipped_records),
            "included_bytes": scan.total_included_bytes, "capture_workers": scan.workers_used,
        },
        "source_completeness": source_completeness_report(scan, settings),
        "git_state": git_state_report(git_state),
        "sections": planned_sections(scan, settings, archives),
        "included_files": [asdict(r) for r in scan.included_records],
        "skipped_files": [asdict(r) for r in scan.skipped_records],
    }
    if memory is not None:
        manifest["memory"] = {"limit_percent": None if memory.megabytes else memory.percent,
                              "limit_mb": memory.megabytes or None, "limit_bytes": memory.budget, "total_bytes": memory.total,
                              "usage_measured": memory.measured,
                              "peak_bytes_so_far": memory.peak, "throttled": memory.throttled}
    if context_files is not None:
        manifest["context_files"] = context_files_report(context_files)
    if archives is not None:
        manifest["archives"] = [archive_manifest(report, settings) for report in archives]
    return manifest


def append_source_completeness_markdown(chunks: list[str], scan: ScanResult, settings: ScanSettings) -> None:
    report = source_completeness_report(scan, settings)
    chunks.append("## Source Completeness Check")
    chunks.append("")
    chunks.append(f"- Requirement enabled: **{report['required']}**")
    chunks.append(f"- Status: **{report['status']}**")
    chunks.append(f"- Included source files: **{report['included_source_files']}**")
    chunks.append(f"- Missing or blocked source files: **{report['missing_or_blocked_source_files']}**")
    chunks.append("")
    if report["status"] == "PASS":
        chunks.append("Result: **PASS** — every eligible source/text file that matched the active profile was included.")
        chunks.append("")
        return
    chunks.append("Result: **FAIL** — one or more eligible source/text files could not be preserved.")
    chunks.append("")
    chunks.append("| File | Reason | Bytes |")
    chunks.append("|---|---|---:|")
    for failure in report["failures"]:
        size = failure.get("size_bytes")
        size_display = "" if size is None else str(size)
        path_cell = escape_table_cell(failure['relative_path'])
        reason_cell = escape_table_cell(failure['reason'])
        chunks.append(f"| `{path_cell}` | `{reason_cell}` | {size_display} |")
    chunks.append("")


def archive_manifest(report: ArchiveReport, settings: ScanSettings) -> dict:
    entries = []
    for entry in report.entries:
        item: dict = {"path": entry.path, "kind": entry.kind, "bytes": entry.size, "status": entry.status}
        if entry.note:
            item["note"] = entry.note
        if settings.include_hashes and entry.sha256:
            item["sha256"] = entry.sha256
        if settings.include_line_counts and entry.lines is not None:
            item["lines"] = entry.lines
        entries.append(item)
    return {
        "relative_path": report.relative_path, "kind": report.kind, "size_bytes": report.size_bytes,
        "note": report.note, "archives_opened": report.archives_opened, "entries": entries,
    }


def depth_text(settings: ScanSettings) -> str:
    depth = settings.archive_depth
    return "no limit" if depth == UNLIMITED_DEPTH else f"{depth} layer{'s' if depth != 1 else ''}"


def write_archives_markdown(handle: TextIO, archives: tuple[ArchiveReport, ...] | None, settings: ScanSettings) -> None:
    """The Archive Contents section, written last: a tree and every captured file for each archive. Streams one file at a time."""
    if archives is None:
        return
    out = handle.write
    out("\n")
    boundary(handle)
    out("## Archive Contents\n\n")
    if not archives:
        out(f"_Archive scanning was on (unpacking down to {depth_text(settings)}), and no archives were found in the project._\n")
        return
    shown = sum(report.captured for report in archives)
    hidden = sum(report.listed_only for report in archives)
    opened = sum(report.archives_opened for report in archives)
    out(
        f"Archives found: **{len(archives)}**. Archives opened, including archives inside archives: **{opened}**. "
        f"Unpacking depth: **{depth_text(settings)}**. Files captured in full: **{shown}**. "
        f"Files listed without contents: **{hidden}**. Nothing was written to the project.\n"
    )
    for report in archives:
        size = "" if report.size_bytes is None else f", {report.size_bytes} bytes"
        out("\n")
        boundary(handle)
        out(f"### Archive: `{escape_table_cell(report.relative_path)}`\n\n")
        out(f"{report.kind} archive{size}. Files inside: {report.files}. Archives opened: {report.archives_opened}.\n\n")
        if report.note:
            out(f"_{escape_table_cell(report.note)}_\n\n")
        if report.entries:
            tree = archive_tree(report)
            fence = source_fence(tree)
            out(f"{fence}text\n{tree}\n{fence}\n")
        unshown = [e for e in report.entries if e.kind != "folder" and e.status not in ("shown", "opened")]
        if unshown:
            out("\n| Not shown | Bytes | Why |\n|---|---:|---|\n")
            for entry in unshown:
                out(f"| `{escape_table_cell(entry.path)}` | {'' if entry.size is None else entry.size} | {escape_table_cell(entry.note or entry.status)} |\n")
        if not settings.include_file_contents:
            continue
        for entry in report.entries:
            if entry.status != "shown" or entry.spool is None:
                continue
            try:
                text = entry.spool.read_text(encoding="utf-8")
            except OSError as exc:
                text = f"[[Could not read file: {exc}]]"
            fence = source_fence(text)
            out("\n")
            boundary(handle)
            out(f"#### `{escape_table_cell(entry.path)}`\n\n{fence}{language_hint(Path(entry.path))}\n{text}\n{fence}\n")


def boundary(handle) -> None:
    """Tell a ContextParts (export/context_parts.py) that a new part may start here; a plain file ignores it."""
    mark = getattr(handle, "boundary", None)
    if mark is not None:
        mark()


_BACKTICK_RUN = re.compile(r"`+")


def source_fence(text: str) -> str:
    """
    Return a backtick fence longer than any backtick run in the text (minimum
    three), so an embedded file containing ``` cannot close its block early.
    """
    longest = max((len(run) for run in _BACKTICK_RUN.findall(text)), default=0)
    return "`" * max(3, longest + 1)


LARGEST_FILES_LIMIT = 10


def planned_sections(scan: ScanResult, settings: ScanSettings, archives: tuple[ArchiveReport, ...] | None) -> list[str]:
    """
    The titles of the ## sections write_context_markdown writes after the header, in order (the table of
    contents itself is not listed). This is the one place that decides which sections exist, and
    tests/test_export.py checks that the headings of a real export equal it, so the table of
    contents cannot drift from the file.
    """
    sections = ["Export Summary"] if settings.include_export_summary else []
    if settings.include_export_settings:
        sections.append("Export Settings")
    if settings.include_git_state:
        sections.append("Git State")
    if settings.include_completeness_check:
        sections.append("Source Completeness Check")
    if scan.skipped_records:
        if settings.include_skip_summary:
            sections.append("Skip Reason Summary")
        if settings.include_skipped_details:
            sections.append("Skipped File Details")
    if scan.included_records and settings.include_type_summary:
        sections.append("File Type Summary")
    if scan.included_records and settings.include_largest_files:
        sections.append("Largest Files")
    if settings.include_folder_tree:
        sections.append("Folder Tree")
    if settings.include_file_index:
        sections.append("File Index")
    if settings.include_file_contents:
        sections.append("Included File Contents")
    if archives is not None:
        sections.append("Archive Contents")
    return sections


_ANCHOR_DROP = re.compile(r"[^\w\- ]")


def heading_anchor(title: str) -> str:
    """The id Markdown renderers (GitHub's rules) give a ## heading: lowercase, punctuation dropped, spaces to hyphens."""
    return _ANCHOR_DROP.sub("", title.lower()).strip().replace(" ", "-")


def append_table_of_contents_markdown(
    chunks: list[str], sections: list[str], scan: ScanResult, archives: tuple[ArchiveReport, ...] | None,
) -> None:
    notes = {"Included File Contents": f"{len(scan.included_records)} files"}
    if archives is not None:
        notes["Archive Contents"] = f"{len(archives)} archives"
    chunks.append("## Table of Contents")
    chunks.append("")
    for title in sections:
        note = f" \u2014 {notes[title]}" if title in notes else ""
        chunks.append(f"- [{title}](#{heading_anchor(title)}){note}")
    chunks.append("")


def _names_cell(values) -> str:
    return f"`{escape_table_cell(', '.join(sorted(values)))}`" if values else "_none_"


def append_export_settings_markdown(chunks: list[str], settings: ScanSettings) -> None:
    """Every setting the export ran with, so the context file describes itself without the JSON beside it."""
    yes = lambda value: "on" if value else "off"
    rows = [
        ("Profile", f"`{settings.profile}`"),
        ("Output folder", f"`{escape_table_cell(settings.output_dir_name)}`"),
        ("Timestamped export folder", yes(settings.timestamped_export_folder)),
        ("Max file bytes", str(settings.max_file_bytes)),
        ("Max total bytes", str(settings.max_total_bytes)),
        ("Max characters per context file", "no limit" if not settings.max_context_chars else str(settings.max_context_chars)),
        ("Complete source required", yes(settings.require_complete_source)),
        ("Snapshot ZIP", yes(settings.include_snapshot_zip)),
        ("Redact secret lines", yes(settings.redact_sensitive_lines)),
        ("SHA-256 hashes", yes(settings.include_hashes)),
        ("Line counts", yes(settings.include_line_counts)),
        ("Table of contents", yes(settings.include_table_of_contents)),
        ("Export settings", yes(settings.include_export_settings)),
        ("File type summary", yes(settings.include_type_summary)),
        ("Largest files", yes(settings.include_largest_files)),
        ("Export summary", yes(settings.include_export_summary)),
        ("Source completeness check", yes(settings.include_completeness_check)),
        ("Skip reason summary", yes(settings.include_skip_summary)),
        ("Manifest file", yes(settings.write_manifest)),
        ("Summary file", yes(settings.write_summary_file)),
        ("Folder tree", yes(settings.include_folder_tree)),
        ("File index", yes(settings.include_file_index)),
        ("File contents", yes(settings.include_file_contents)),
        ("Skipped file details", f"{yes(settings.include_skipped_details)} (up to {max(0, settings.skipped_details_limit)})"),
        ("Git state", f"{yes(settings.include_git_state)} (history limit {settings.git_state_commit_limit})"),
        ("Scan inside archives", f"{yes(settings.scan_archives)} (depth {depth_text(settings)})"),
        ("CPU cores requested", f"`{settings.workers}`"),
        ("Memory limit", f"{settings.max_memory_mb} MB" if settings.max_memory_mb else f"{settings.max_memory_percent}% of physical memory"),
    ]
    chunks.append("## Export Settings")
    chunks.append("")
    chunks.append("| Setting | Value |")
    chunks.append("|---|---|")
    chunks.extend(f"| {name} | {value} |" for name, value in rows)
    chunks.append("")
    chunks.append(f"- Included extensions: {_names_cell(settings.include_extensions)}")
    chunks.append(f"- Excluded folders: {_names_cell(settings.exclude_dirs)}")
    chunks.append(f"- Excluded files: {_names_cell(settings.exclude_files)}")
    chunks.append(f"- Excluded suffixes: {_names_cell(settings.exclude_suffixes)}")
    chunks.append("")


def _percent(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "0.0%"


def append_type_summary_markdown(chunks: list[str], scan: ScanResult, settings: ScanSettings) -> None:
    """Files, bytes, and (when line counts are on) lines for each extension, biggest first. Project files only."""
    totals: dict[str, list[int]] = {}
    for record in scan.included_records:
        row = totals.setdefault(record.extension or "(none)", [0, 0, 0])
        row[0] += 1
        row[1] += record.size_bytes
        row[2] += record.line_count or 0
    all_bytes = sum(row[1] for row in totals.values())
    headers = ["Type", "Files", "Bytes"] + (["Lines"] if settings.include_line_counts else []) + ["Share of bytes"]
    chunks.append("## File Type Summary")
    chunks.append("")
    chunks.append("| " + " | ".join(headers) + " |")
    chunks.append("|---|" + "---:|" * (len(headers) - 1))
    ordered = sorted(totals.items(), key=lambda item: (-item[1][1], item[0]))

    def line(name: str, files: int, size: int, lines: int) -> str:
        cells = [name, str(files), str(size)] + ([str(lines)] if settings.include_line_counts else []) + [_percent(size, all_bytes)]
        return "| " + " | ".join(cells) + " |"

    chunks.extend(line(f"`{escape_table_cell(name)}`", *row) for name, row in ordered)
    chunks.append(line("**Total**", sum(r[0] for r in totals.values()), all_bytes, sum(r[2] for r in totals.values())))
    chunks.append("")
    if settings.scan_archives:
        chunks.append("_Project files only; the files inside archives are listed under Archive Contents._")
        chunks.append("")


def append_largest_files_markdown(chunks: list[str], scan: ScanResult, settings: ScanSettings) -> None:
    ranked = sorted(scan.included_records, key=lambda record: (-record.size_bytes, record.relative_path))[:LARGEST_FILES_LIMIT]
    headers = ["#", "File", "Bytes"] + (["Lines"] if settings.include_line_counts else [])
    chunks.append("## Largest Files")
    chunks.append("")
    chunks.append(f"The {len(ranked)} largest of the {len(scan.included_records)} included files.")
    chunks.append("")
    chunks.append("| " + " | ".join(headers) + " |")
    chunks.append("|---:|---|---:|" + ("---:|" if settings.include_line_counts else ""))
    for rank, record in enumerate(ranked, start=1):
        cells = [str(rank), f"`{escape_table_cell(record.relative_path)}`", str(record.size_bytes)]
        if settings.include_line_counts:
            cells.append("" if record.line_count is None else str(record.line_count))
        chunks.append("| " + " | ".join(cells) + " |")
    chunks.append("")


def write_context_markdown(handle: TextIO, root: Path, scan: ScanResult, settings: ScanSettings, created: str, git_state: GitState | None = None, output_dir: Path | None = None, archives: tuple[ArchiveReport, ...] | None = None) -> None:
    """
    Write PROJECT_CONTEXT.md to handle; embedded file contents are streamed one file at a time. Before
    each ## section and each embedded file the handle is told a new part may start there (boundary), which
    a ContextParts uses to split the file at a character limit; the text written is the same either way.
    """
    chunks: list[str] = []
    skip_counts = Counter(r.reason for r in scan.skipped_records)
    chunks.append("# Project Context")
    chunks.append("")
    chunks.append(f"Generated by **{APP_NAME} v{APP_VERSION}**")
    chunks.append("")
    # A bullet list, because consecutive plain lines run together into one paragraph in every Markdown renderer.
    chunks.append(f"- Created: `{created}`")
    chunks.append(f"- Author: **{AUTHOR}**")
    chunks.append(f"- Affiliation: **{AFFILIATION}**")
    chunks.append(f"- Root: `{escape_table_cell(str(root))}`")
    chunks.append(f"- Profile: `{settings.profile}`")
    chunks.append(f"- Redaction enabled: `{settings.redact_sensitive_lines}`")
    chunks.append("")
    if settings.include_table_of_contents:
        append_table_of_contents_markdown(chunks, planned_sections(scan, settings, archives), scan, archives)
    if settings.include_export_summary:
        chunks.append("## Export Summary")
        chunks.append("")
        chunks.append(f"- Included files: **{len(scan.included_records)}**")
        chunks.append(f"- Skipped files: **{len(scan.skipped_records)}**")
        chunks.append(f"- Included bytes: **{scan.total_included_bytes}**")
        chunks.append(f"- Max file bytes: **{settings.max_file_bytes}**")
        chunks.append(f"- Max total bytes: **{settings.max_total_bytes}**")
        chunks.append(f"- Snapshot ZIP enabled: **{settings.include_snapshot_zip}**")
        chunks.append(f"- Hashes enabled: **{settings.include_hashes}**")
        chunks.append(f"- Line counts enabled: **{settings.include_line_counts}**")
        chunks.append(f"- Complete source required: **{settings.require_complete_source}**")
        chunks.append(f"- Capture workers: **{describe_workers(scan, settings)}**")
        if settings.max_context_chars:
            chunks.append(f"- Max characters per context file: **{settings.max_context_chars}** (continued in {CONTEXT_STEM}_2{CONTEXT_SUFFIX}, {CONTEXT_STEM}_3{CONTEXT_SUFFIX}, ... when longer)")
        chunks.append("")
    if settings.include_export_settings:
        append_export_settings_markdown(chunks, settings)
    if settings.include_git_state:
        append_git_state_markdown(chunks, git_state)
    if settings.include_completeness_check:
        append_source_completeness_markdown(chunks, scan, settings)
    if skip_counts and settings.include_skip_summary:
        chunks.append("## Skip Reason Summary")
        chunks.append("")
        for reason, count in sorted(skip_counts.items()):
            chunks.append(f"- `{escape_table_cell(reason)}`: {count}")
        chunks.append("")
    if settings.include_skipped_details and scan.skipped_records:
        chunks.append("## Skipped File Details")
        chunks.append("")
        limit = max(0, settings.skipped_details_limit)
        visible_records = scan.skipped_records[:limit]
        if visible_records:
            chunks.append("| File | Reason | Bytes |")
            chunks.append("|---|---|---:|")
        for record in visible_records:
            size_display = "" if record.size_bytes is None else str(record.size_bytes)
            path_cell = escape_table_cell(record.relative_path)
            reason_cell = escape_table_cell(record.reason)
            chunks.append(f"| `{path_cell}` | `{reason_cell}` | {size_display} |")
        remaining = len(scan.skipped_records) - len(visible_records)
        if remaining > 0:
            if visible_records:
                chunks.append("")
            where = f"are listed in {MANIFEST_FILENAME}" if settings.write_manifest else f"are not listed, because {MANIFEST_FILENAME} was turned off"
            chunks.append(f"_Skipped details truncated. {remaining} additional skipped files {where}._")
        chunks.append("")
    if settings.include_type_summary and scan.included_records:
        append_type_summary_markdown(chunks, scan, settings)
    if settings.include_largest_files and scan.included_records:
        append_largest_files_markdown(chunks, scan, settings)
    if settings.include_folder_tree:
        tree = build_tree(root, settings, output_dir)
        fence = source_fence(tree)
        chunks.append("## Folder Tree")
        chunks.append("")
        chunks.append(f"{fence}text")
        chunks.append(tree)
        chunks.append(fence)
        chunks.append("")
    if settings.include_file_index:
        chunks.append("## File Index")
        chunks.append("")
        if scan.included_records:
            headers = ["File", "Bytes"]
            if settings.include_line_counts:
                headers.append("Lines")
            if settings.include_hashes:
                headers.append("SHA256")
            chunks.append("| " + " | ".join(headers) + " |")
            alignment = ["---:" if h in {"Bytes", "Lines"} else "---" for h in headers]
            chunks.append("| " + " | ".join(alignment) + " |")
            for record in scan.included_records:
                path_cell = escape_table_cell(record.relative_path)
                cells = [f"`{path_cell}`", str(record.size_bytes)]
                if settings.include_line_counts:
                    cells.append("" if record.line_count is None else str(record.line_count))
                if settings.include_hashes:
                    cells.append(f"`{record.sha256}`" if record.sha256 else "")
                chunks.append("| " + " | ".join(cells) + " |")
            chunks.append("")
        else:
            chunks.append("_No files were included._")
            chunks.append("")
    if settings.include_file_contents:
        chunks.append("## Included File Contents")
        chunks.append("")
    write_chunks(handle, chunks)
    if settings.include_file_contents:
        sources = scan.captured_paths or scan.included_paths
        for path, source, record in zip(scan.included_paths, sources, scan.included_records):
            rel = path.relative_to(root)
            handle.write("\n")
            boundary(handle)
            heading = f"### `{escape_table_cell(str(rel))}`"
            if record.binary:
                handle.write("\n".join((heading, "", binary_note(record, settings), "")))
                continue
            text = safe_read(source, redact_sensitive_lines=settings.redact_sensitive_lines)
            fence = source_fence(text)
            handle.write("\n".join((heading, "", f"{fence}{language_hint(path)}", text, fence, "")))
    write_archives_markdown(handle, archives, settings)


def binary_note(record: FileRecord, settings: ScanSettings) -> str:
    """What Included File Contents says in place of a binary file's bytes (an .exe, an image)."""
    where = " Its exact bytes are in PROJECT_SNAPSHOT.zip." if settings.include_snapshot_zip else ""
    digest = f" SHA256 `{record.sha256}`." if record.sha256 else ""
    return f"_Binary file, {record.size_bytes} bytes; its contents are not shown.{digest}{where}_"


def write_chunks(handle: TextIO, chunks: list[str]) -> None:
    """Write the lines joined by newlines, marking a possible part start before each ## heading."""
    for index, chunk in enumerate(chunks):
        if index:
            handle.write("\n")
        if chunk.startswith("## "):
            boundary(handle)
        handle.write(chunk)


def build_summary_text(root: Path, scan: ScanResult, settings: ScanSettings, created: str, git_state: GitState | None = None, archives: tuple[ArchiveReport, ...] | None = None, context_files: list[tuple[Path, int]] | None = None, memory=None) -> str:
    extension_counts = Counter(r.extension for r in scan.included_records)
    skip_counts = Counter(r.reason for r in scan.skipped_records)
    report = source_completeness_report(scan, settings)
    lines: list[str] = []
    lines.append(f"{APP_NAME} v{APP_VERSION}")
    lines.append(f"Created: {created}")
    lines.append(f"Author: {AUTHOR}")
    lines.append(f"Affiliation: {AFFILIATION}")
    lines.append(f"Root: {root}")
    lines.append(f"Profile: {settings.profile}")
    lines.append("")
    lines.append("Settings")
    lines.append("--------")
    lines.append(f"Snapshot ZIP: {settings.include_snapshot_zip}")
    lines.append(f"Redaction: {settings.redact_sensitive_lines}")
    lines.append(f"Hashes: {settings.include_hashes}")
    lines.append(f"Line counts: {settings.include_line_counts}")
    lines.append(f"Folder tree: {settings.include_folder_tree}")
    lines.append(f"File index: {settings.include_file_index}")
    lines.append(f"File contents: {settings.include_file_contents}")
    lines.append(f"Table of contents: {settings.include_table_of_contents}")
    lines.append(f"Export settings: {settings.include_export_settings}")
    lines.append(f"File type summary: {settings.include_type_summary}")
    lines.append(f"Largest files: {settings.include_largest_files}")
    lines.append(f"Export summary: {settings.include_export_summary}")
    lines.append(f"Source completeness check: {settings.include_completeness_check}")
    lines.append(f"Skip reason summary: {settings.include_skip_summary}")
    lines.append(f"Manifest file: {settings.write_manifest}")
    lines.append(f"Complete source required: {settings.require_complete_source}")
    lines.append(f"Capture workers: {describe_workers(scan, settings)}")
    if memory is not None:
        lines.append(f"Memory: {memory.describe()}{', slowed to one thread' if memory.throttled else ''}")
    lines.append("")
    if settings.include_git_state:
        lines.append("Git State")
        lines.append("---------")
        if git_state is None or not git_state.is_git_repo:
            lines.append("Repository: not detected")
        else:
            lines.append(f"Branch: {git_state.branch or '(detached HEAD)'}")
            lines.append(f"HEAD commit: {git_state.head_commit or 'unknown'}")
            lines.append(f"Dirty: {git_state.is_dirty} ({git_state.dirty_status})")
            lines.append(f"Modified/deleted files: {len(git_state.modified_files)}")
            lines.append(f"Untracked files: {len(git_state.untracked_files)}")
        lines.append("")
    lines.append("Summary")
    lines.append("-------")
    lines.append(f"Included files: {len(scan.included_records)}")
    lines.append(f"Skipped files: {len(scan.skipped_records)}")
    lines.append(f"Included bytes: {scan.total_included_bytes}")
    lines.append("")
    if context_files is not None:
        lines.append("Context Files")
        lines.append("-------------")
        lines.append(f"Character limit: {settings.max_context_chars or 'none'}")
        for path, characters in context_files:
            lines.append(f"{path.name}: {characters} characters")
        lines.append("")
    if archives is not None:
        lines.append("Archive Contents")
        lines.append("----------------")
        lines.append(f"Archives found: {len(archives)}")
        lines.append(f"Archives opened (including nested): {sum(r.archives_opened for r in archives)}")
        lines.append(f"Files captured in full: {sum(r.captured for r in archives)}")
        lines.append(f"Unpacking depth: {depth_text(settings)}")
        lines.append("")
    lines.append("Source Completeness")
    lines.append("-------------------")
    lines.append(f"Status: {report['status']}")
    lines.append(f"Included source files: {report['included_source_files']}")
    lines.append(f"Missing or blocked source files: {report['missing_or_blocked_source_files']}")
    lines.append("")
    lines.append("Extensions")
    lines.append("----------")
    for ext, count in sorted(extension_counts.items()):
        lines.append(f"{ext}: {count}")
    lines.append("")
    lines.append("Skip Reasons")
    lines.append("------------")
    for reason, count in sorted(skip_counts.items()):
        lines.append(f"{reason}: {count}")
    return "\n".join(lines)
