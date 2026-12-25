"""
File: documents/folders.py

Purpose
-------
Write a README draft for each folder of a project, describing only that folder: what it holds,
  one line per file, and how it connects to the rest of the project (what its code uses, what
  uses it, and which tests exercise it). Large projects keep one README per folder; these drafts
  give each one the same shape.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/files.py (visible),
  project/python_code.py (is_test_path, first_sentence, shorten), project/metadata.py (readme_lead,
  read_text), project/kinds.py (file_role, for files with no header or title), documents/keep.py
  (kept_blocks, for text kept from a folder's README.md), project/parallel.py (ordered_map, so
  each folder's draft is written on its own thread and returned in folder order), and
  documents/markdown.py, documents/wording.py (described), and documents/narrative.py
  (module_summary, so a module with no docstring is described from its code; verb_led and
  first_clause, for a composed lead). Imported by
  documents/build.py (folder_drafts, folder_analysis, folder_manifest), documents/readme.py
  (file_summary and folder_summary for Project Structure and Where to go next, folder_role for
  Features and How It Works, module_links for How It Works).

Settings / parameters
---------------------
folder_drafts(scan) returns {folder: FolderDraft} for every folder that holds at least one listed
  file, directly or below it; the root is left out, since the main README covers it. A
  FolderDraft holds the text and the facts it was written from: lead_source, contents, uses,
  used_by, tests, and kept. Each draft has a title (the folder's path), an overview, and the
  sections Contents, How It Connects, and (when any exist) Tests.
  - Overview: the lead paragraph of the folder's own README.md, unless ReadmeBuilder composed it;
    else composed_lead; else a To do. A composed lead is written under the GUESSED comment
    (<!-- readmebuilder:guessed-lead -->), so the next run composes it again from the code as it
    is then instead of quoting its own old guess as if a person had written it (_is_guess). A lead
    in a README.md an earlier version wrote counts as a guess too when it equals one of the
    folder's module summaries, the fallback those versions used.
  - Contents: one row per subfolder (its folder_summary) and per file other than the folder's
    own README.md (file_summary).
  - How It Connects (only when the folder holds Python or is imported): Uses lists the project's
    modules outside the folder that code in the folder imports; Used by lists modules outside the
    folder that import code in it. Both come from import statements, matched to the project's own
    .py files by dotted name.
  - Tests: test files outside the folder that import code in it.
  - Kept text: every keep block in the folder's own README.md (documents/keep.py), unchanged, at
    the end of the draft.
folder_analysis(scan, draft) is that folder's README_ANALYSIS.md (where each part came from,
  the contents as scanned, connections, and what to review), and folder_manifest(scan, draft) its
  README_BUILDER_MANIFEST.json data; both are written only when publishing with artifacts.
file_summary(scan, path) is a Python module's or a BCC file's summary, a Markdown file's title, or
  the role project/kinds.py gives its name; a README.md is "This README." at the root and its
  kinds.py role in a folder, since its title only repeats a name; a module's summary is
  documents/narrative.py module_summary, its docstring or, without one, what its code does.
  composed_lead(scan, folder) is one sentence for a folder with no lead of its own: for a folder of
  test files, how many there are ("Holds the automated tests: 20 test files and the setup they
  share."); else the summary of its one described module; with several, "Holds the code that" and
  the first clauses of up to SAID_MODULES (3) verb-led summaries ("collects readings from `*.log`
  files, ..."), the modules the rest of the project imports most first, kept under LEAD_CHARS
  (115), ending ", and more" when some are left out. A summary that only says the module holds or
  is something (WEAK_VERBS: "Holds the setup the files share") adds nothing to "Holds the code
  that" and is skipped. When no summary is left, how many modules it holds and the MAIN_MODULES (2)
  imported most, each with its summary in brackets cut to LEAD_PART_CHARS (90); with no modules, up to
  MAX_NAMED (4) of its files with what each is ("Holds `docs/CHANGELOG.md` (ReadmeBuilder
  Changelog) and ..."), every path written from the project root, as the README check reads them.
  A name keeps its capital letter in brackets ("ReadmeBuilder Changelog"), and an ordinary first
  word is lower-cased ("the Brisart README Standard"). folder_summary(scan, folder, counts=True) is the first sentence of the folder's own
  lead, else composed_lead, else the number of files and up to MAX_NAMED of their names; with
  counts=False it is empty when there is no lead. folder_role(scan, folder) is what a top-level
  folder is for: its own lead, else composed_lead, else "". module_links(scan) maps each Python file to the project
  files it imports.

Edge cases
----------
A folder with only subfolders still gets a draft listing them. Imports of a name inside a module
  (from project.files import list_project) count as importing that module. A module imported by
  its top-level folder name alone (import project) counts for no file.

Known limitations
-----------------
A composed lead says what a folder holds and which of its modules matter most, which is close to,
  but not always the same as, why the folder exists; a lead a person writes in the folder's own
  README.md always wins. A person who edits a composed lead must also delete the GUESSED comment
  above it, or the next run replaces the edit.
  Connections are only those visible in import statements; files loaded by path, run as
  subprocesses, or reached through plug-in registries are not seen. Non-Python files are listed
  without a description, except Markdown files, which show their title.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.folders import folder_drafts
    from project.scan import scan_project, validate_root
    scan = scan_project(validate_root(Path("/path/to/project")))
    for folder, draft in folder_drafts(scan).items():
        print(folder, draft.lead_source or "To do", len(draft.text))
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath

from documents.keep import kept_blocks
from documents.markdown import TODO_MARKER, code, table, todo
from documents.narrative import first_clause, module_summary, verb_led
from documents.wording import described
from project.files import visible
from project.kinds import file_role
from project.metadata import read_text, readme_lead
from project.parallel import ordered_map
from project.python_code import first_sentence, is_test_path, shorten
from project.scan import ProjectScan
from version import APP_NAME, APP_VERSION

MAX_NAMED = 4


GUESSED = "<!-- readmebuilder:guessed-lead -->"      # marks a lead ReadmeBuilder composed, so the next run composes it again
WRITTEN_BY = ("<!-- Written by " + APP_NAME + " ", "<!-- Draft written by " + APP_NAME + " ")
MAIN_MODULES = 2        # modules named in a composed folder lead
LEAD_CHARS = 115        # the longest composed lead, so a table cell (documents/readme.py brief) keeps it whole
SAID_MODULES = 3        # modules whose verb-led summaries make up a composed lead ("Holds the code that ...")
LEAD_PART_CHARS = 90    # each module's or file's part of a composed lead
WEAK_VERBS = frozenset({"holds", "is", "has", "contains"})    # "Holds the code that holds ..." says nothing; skipped


def _folder_lead(scan: ProjectScan, folder: PurePosixPath) -> str:
    """The lead of the folder's own README.md, unless ReadmeBuilder composed it (see _is_guess)."""
    readme = next((path for path in scan.listing.files if path.parent == folder and path.name.lower() == "readme.md"), None)
    if readme is None:
        return ""
    text = read_text(scan.root.joinpath(*readme.parts))
    lead = readme_lead(text)
    return "" if lead and _is_guess(scan, folder, text, lead) else lead


def _is_guess(scan: ProjectScan, folder: PurePosixPath, text: str, lead: str) -> bool:
    """True when lead is one ReadmeBuilder composed rather than one a person wrote: marked GUESSED, or, in a README
    an earlier version wrote, one of the folder's module summaries (the fallback before 3.9.0)."""
    if GUESSED in text:
        return True
    if not text.lstrip().startswith(WRITTEN_BY):
        return False
    own = {described(module.summary) for module in scan.python.modules
           if module.summary and folder in PurePosixPath(module.path).parents}
    return lead in own or lead in {first_sentence(summary) for summary in own}


def _part(name: str, summary: str) -> str:
    """One file in a composed lead: its name, with what it is in brackets when known."""
    summary = shorten(summary.rstrip("."), LEAD_PART_CHARS).rstrip(".") if summary else ""
    first = summary.split(" ", 1)[0]
    keep = first[1:].lower() != first[1:]       # ReadmeBuilder, README, API: a name or acronym keeps its capital
    return code(name) + (f" ({summary if keep else summary[:1].lower() + summary[1:]})" if summary else "")


def _joined(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + (", and " if len(parts) > 2 else " and ") + parts[-1]


def composed_lead(scan: ProjectScan, folder: PurePosixPath) -> str:
    """A one-sentence lead for a folder with no README of its own to quote: its one documented module's summary;
    else how many modules it holds and the ones the rest of the project imports most; else the files it holds."""
    summaries = {module.path: module_summary(scan, module) for module in scan.python.modules
                 if folder in PurePosixPath(module.path).parents and not module.error}
    here = [module for module in scan.python.modules if module.path in summaries or
            (folder in PurePosixPath(module.path).parents and not module.error)]
    tests = [module for module in here if PurePosixPath(module.path).name.startswith("test_")
             or PurePosixPath(module.path).name.endswith("_test.py")]
    if tests and all(is_test_path(module.path) for module in here):     # a test folder: say so, with how many
        return (f"Holds the automated tests: {len(tests)} test file{'s' if len(tests) != 1 else ''}"
                + (" and the setup they share" if len(here) > len(tests) else "") + ".")
    modules = [module for module in scan.python.modules if summaries.get(module.path)]
    if len(modules) == 1:
        return first_sentence(summaries[modules[0].path])
    if modules:
        used = {}
        for path, targets in module_links(scan).items():
            for target in targets:
                used[target] = used.get(target, 0) + (path != target)
        ranked = sorted(modules, key=lambda module: (-used.get(module.path, 0), module.path))
        said = [summaries[module.path] for module in ranked if verb_led(summaries[module.path])
                and summaries[module.path].split(" ", 1)[0].lower() not in WEAK_VERBS][:SAID_MODULES]
        if said:      # what the code does, as one sentence a person would write
            clauses = []
            for clause in dict.fromkeys(first_clause(text) for text in said):
                if clauses and len("Holds the code that " + ", ".join(clauses + [clause, "and more"])) > LEAD_CHARS:
                    break
                clauses.append(clause)
            more = ["and more"] if len(modules) > len(clauses) else []
            return "Holds the code that " + (", ".join(clauses + more) if more else _joined(clauses)) + "."
        parts = [_part(module.path, summaries[module.path]) for module in ranked[:MAIN_MODULES]]
        return (f"Holds {len(modules)} Python modules; the ones the rest of the project relies on most are "
                + _joined(parts) + ".")
    files = [path for path in scan.listing.files if path.parent == folder and path.name.lower() != "readme.md"]
    if not files:
        return ""
    parts = [_part(path.as_posix(), file_summary(scan, path)) for path in files[:MAX_NAMED]]
    more = len(files) - MAX_NAMED
    return "Holds " + _joined(parts + ([f"{more} more file{'s' if more != 1 else ''}"] if more > 0 else [])) + "."


def file_summary(scan: ProjectScan, path: PurePosixPath) -> str:
    """A Python module's summary, a Markdown title, or the role its name implies (project/kinds.py)."""
    module = scan.module(path.as_posix())
    summary = module_summary(scan, module) if module else ""
    if summary:
        return summary
    bcc = scan.bcc_module(path.as_posix())
    if bcc and bcc.summary:
        return described(bcc.summary)
    if path.name.lower() == "readme.md":     # its title is the project's or folder's name, which says nothing
        return "This README." if len(path.parts) == 1 else file_role(path)
    if path.suffix.lower() == ".md":
        text = read_text(scan.root.joinpath(*path.parts))
        return next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), "")
    return file_role(path)


def folder_summary(scan: ProjectScan, folder: PurePosixPath, counts: bool = True) -> str:
    lead = _folder_lead(scan, folder)
    if lead:
        return first_sentence(lead)
    if not counts:
        return ""
    composed = composed_lead(scan, folder)
    if composed:
        return composed
    inside = [path for path in scan.listing.files if folder in path.parents]
    names = [path.name for path in inside if path.parent == folder][:MAX_NAMED]
    more = len(inside) - len(names)
    listed = (", ".join(names) + (f", and {more} more" if more else "")) if names else "all in subfolders"
    return f"{len(inside)} file{'s' if len(inside) != 1 else ''}: {listed}"


def folder_role(scan: ProjectScan, folder: str) -> str:
    """What a top-level folder is for: its README lead, else the summary of its first documented module; "" when neither exists."""
    summary = folder_summary(scan, PurePosixPath(folder), counts=False)
    return summary or composed_lead(scan, PurePosixPath(folder))


def _module_index(scan: ProjectScan) -> dict[str, str]:
    """Dotted module name to file path, for the project's own .py files."""
    index = {}
    for module in scan.python.modules:
        parts = PurePosixPath(module.path).with_suffix("").parts
        index[".".join(parts)] = module.path
    return index


def _resolve(name: str, index: dict[str, str]) -> str:
    parts = name.split(".")
    while parts:
        candidate = ".".join(parts)
        if candidate in index:
            return index[candidate]
        parts.pop()
    return ""


def module_links(scan: ProjectScan) -> dict[str, set[str]]:
    """File path to the set of project files it imports."""
    index = _module_index(scan)
    return {module.path: {target for target in (_resolve(name, index) for name in module.imported_modules)
                          if target and target != module.path}
            for module in scan.python.modules}


@dataclass(frozen=True)
class FolderDraft:
    """One folder's draft and the facts it was written from, for the folder's analysis and manifest."""
    folder: str
    text: str
    lead_source: str                          # "README.md", "composed" (composed_lead), or "" (a To do)
    contents: tuple[tuple[str, str], ...]     # (path inside the folder, what it is)
    uses: tuple[str, ...]
    used_by: tuple[str, ...]
    tests: tuple[str, ...]
    kept: tuple[str, ...]


def folder_drafts(scan: ProjectScan) -> dict[str, FolderDraft]:
    folders = sorted({str(parent) for path in scan.listing.files for parent in path.parents if str(parent) != "."},
                     key=lambda text: text.lower())
    links = module_links(scan)

    def draft(name: str) -> FolderDraft:
        folder = PurePosixPath(name)
        inside = lambda path: folder in PurePosixPath(path).parents
        lead, source = _folder_lead(scan, folder), "README.md"
        if not lead:
            lead, source = composed_lead(scan, folder), "composed"
        if not lead:
            source = ""
        out = [f"<!-- Draft written by {APP_NAME} v{APP_VERSION} on {scan.created}. "
               "Fill in every To do, then save it as README.md in this folder. -->", "",
               f"# {visible(name)}/", ""]
        if lead:
            out += ([GUESSED] if source == "composed" else []) + [lead, ""]
        else:
            out += [todo("Say what this folder holds and why it is a folder of its own."), ""]
        contents = []
        children = sorted({path.relative_to(folder).parts[0] for path in scan.listing.files
                           if inside(path) and path.parent != folder}, key=str.lower)
        for child in children:
            contents.append((visible(child) + "/", folder_summary(scan, folder / child)))
        for path in scan.listing.files:
            if path.parent == folder and path.name.lower() != "readme.md":
                contents.append((visible(path.name), file_summary(scan, path)))
        rows = [(code(path), summary) for path, summary in contents]
        out += ["## Contents", "", table(("Path", "What it is"), rows) or "Only a README.", ""]
        mine = [path for path in links if inside(path)]
        uses = sorted({target for path in mine for target in links[path] if not inside(target)})
        users = sorted({path for path, targets in links.items()
                        if not inside(path) and not is_test_path(path) and any(inside(target) for target in targets)})
        tests = sorted({path for path, targets in links.items()
                        if not inside(path) and is_test_path(path) and any(inside(target) for target in targets)})
        if mine or users:
            out += ["## How It Connects", ""]
            out += [f"- Uses: {', '.join(code(path) for path in uses) if uses else 'no other project modules'}",
                    f"- Used by: {', '.join(code(path) for path in users) if users else 'no other project modules'}", ""]
        if tests:
            out += ["## Tests", "", "Exercised by " + ", ".join(code(path) for path in tests) + ".", ""]
        own = next((path for path in scan.listing.files if path.parent == folder and path.name.lower() == "readme.md"), None)
        blocks = kept_blocks(read_text(scan.root.joinpath(*own.parts)))[0] if own is not None else ()
        out += [block.text + "\n" for block in blocks]
        return FolderDraft(name, "\n".join(out), source, tuple(contents), tuple(uses), tuple(users),
                           tuple(tests), tuple(block.name for block in blocks))
    return dict(zip(folders, ordered_map(draft, folders)))      # each folder on its own thread, in folder order


def folder_analysis(scan: ProjectScan, draft: FolderDraft) -> str:
    """README_ANALYSIS.md for one folder: where each part of that folder's README came from."""
    lead = {"README.md": "the lead paragraph of this folder's existing README.md",
            "composed": ("composed by ReadmeBuilder from this folder's module summaries and the imports between "
                         "modules (or, with no modules, its files); write a README lead to replace it")}.get(
        draft.lead_source, "nothing; the overview is a To do")
    out = [f"# README analysis: {visible(draft.folder)}/", "",
           f"Written by {APP_NAME} v{APP_VERSION} on {scan.created} for the folder `{visible(draft.folder)}` "
           f"of {scan.name}. Work from it while reviewing this folder's README; it is not meant to be published.", "",
           "## Where each part came from", "",
           f"- Overview: {lead}.",
           "- Contents: each file's own header or title, a subfolder's README lead or file count, "
           "or the role its name implies.",
           "- How It Connects and Tests: import statements in the project's Python files.", ""]
    if draft.contents:
        out += ["## Contents as scanned", "", table(("Path", "What it is"),
                                                      [(code(path), summary or "no description found")
                                                       for path, summary in draft.contents]), ""]
    out += ["## Connections", "",
            "- Uses: " + (", ".join(code(path) for path in draft.uses) or "none"),
            "- Used by: " + (", ".join(code(path) for path in draft.used_by) or "none"),
            "- Tests: " + (", ".join(code(path) for path in draft.tests) or "none"), ""]
    missing = [path for path, summary in draft.contents if not summary]
    todos = draft.text.count(TODO_MARKER)
    out += ["## To review", ""]
    out += [f"- {todos} To do marker{'s' if todos != 1 else ''} left in the draft."] if todos else ["- No To do markers."]
    out += [f"- No description was found for {code(path)}." for path in missing]
    out += [f"- Kept text carried over: {', '.join(code(name) for name in draft.kept)}."] if draft.kept else []
    return "\n".join(out) + "\n"


def folder_manifest(scan: ProjectScan, draft: FolderDraft) -> dict:
    """README_BUILDER_MANIFEST.json for one folder: the same facts as data."""
    return {"app_name": APP_NAME, "version": APP_VERSION, "created": scan.created, "project": scan.name,
            "folder": draft.folder, "overview_source": draft.lead_source or None,
            "contents": [{"path": path, "summary": summary} for path, summary in draft.contents],
            "uses": list(draft.uses), "used_by": list(draft.used_by), "tests": list(draft.tests),
            "kept_blocks": list(draft.kept), "todo_markers": draft.text.count(TODO_MARKER)}
