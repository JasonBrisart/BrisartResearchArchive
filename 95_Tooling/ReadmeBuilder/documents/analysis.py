"""
File: documents/analysis.py

Purpose
-------
Write README_ANALYSIS.md, the record behind the draft: where every fact in README_DRAFT.md came
  from, which sections still need a person, what the check of the existing READMEs found, and the
  full detail of the scan (file types, components, entry points, command-line options, every
  Python module, imports, and anything that could not be analyzed), and what the code does: the
  steps the program takes, what it reads, writes, and connects to, the modules described from
  their code, and the notes left in it. It is for the author to work
  from, not for publishing.

Communication / relationships
-----------------------------
Imports version.py (attribution), project/scan.py (ProjectScan), project/files.py (visible),
  project/python_code.py (ENTRY_FILENAMES), documents/readme.py (DraftReadme),
  documents/preferences.py (ReadmeOptions), documents/narrative.py (description, code_notes,
  code_summary, option_uses, summary_source, touched_rows),
  documents/check.py (ReadmeCheck), and documents/markdown.py (code, table). Imported by
  documents/build.py and documents/collection.py (build_analysis); tests/test_documents.py reads
  what it writes.

Settings / parameters
---------------------
build_analysis(scan, draft, checks, folder_drafts, options=None) returns the page as text;
  documents/build.py writes it. Sections, in order: Scan, Project Facts, Detected,
  What the Code Does (steps from the entry point with the option each needs, what the code reads,
  writes, and connects to with every place in the code, the modules described from their code,
  and the TODO and FIXME notes; documents/narrative.py), README Draft, README Check, File Types,
  Components, Entry Points, Command-Line Options, Modules, BCC Files
  (only when the project has .bcc files), Imports, and Not Analyzed (only when something was
  skipped). Project Facts names the source of each fact (a file, or "not found"), including
  affiliation, repository, and a license inherited from the repository root, and says when a
  root README's opening was ignored as a copy of a folder README. README Draft names the
  sections still marked To do, the sections written from the scan (for the author to read before
  publishing), the blocks kept unchanged from README.md, keep markers that were not used, the
  template, and, when options are given, the audience, the detail and wording levels, and the
  sections in the order written. README Check has one subsection per README.md, including facts
  it states that the project no longer matches and broken keep markers, or says that none
  exists. Command-Line Options says "(help text built at run time)" for help the scan could not
  work out, and for an option with no help says what the code uses it as when it can tell
  (documents/narrative.py option_uses). BCC Files gives each .bcc file's Purpose and jobs. Names go through code() and
  visible(), so a backtick or control character in a file name cannot break the page. The page
  ends with one attribution line: name, version, author, and affiliation from version.py.

Edge cases
----------
Not Analyzed lists files over the size limit, unreadable or unparsable Python and BCC files,
  .py files past the module limit, symbolic links not followed, unreadable folders, files and
  folders left out by .gitignore rules, and a tree cut at its entry limit, so a reader knows what
  the draft could not see.

Known limitations
-----------------
Possibly third-party imports are a guess (see project/python_code.py) and are labelled as one.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.build import create_readme_draft
    create_readme_draft(Path("/path/to/project"))   # README_ANALYSIS.md is the second file written
"""

from __future__ import annotations

from documents.check import ReadmeCheck
from documents.markdown import code, table
from documents.narrative import code_notes, code_summary, option_uses, summary_source, touched_rows
from documents.narrative import description as describe
from documents.preferences import ReadmeOptions
from documents.readme import DraftReadme
from project.files import visible
from project.python_code import ENTRY_FILENAMES
from project.scan import ProjectScan
from version import AFFILIATION, APP_NAME, APP_VERSION, AUTHOR


def _names(names) -> str:
    return ", ".join(code(name) for name in names) if names else "none"


PLAIN_SOURCES = ("the folder name", "a sys.version_info check")


def _fact(value: str, source: str) -> str:
    if not value:
        return "not found"
    if not source:
        return code(value)
    return f"{code(value)} (from {source if source in PLAIN_SOURCES else code(source)})"


def _code_section(scan: ProjectScan) -> list[str]:
    """What the code does, as ReadmeBuilder read it: the steps from the entry point, everything it touches, the modules
    described from their code because they have no docstring, and the notes the authors left."""
    flags = {option.dest: next((flag for flag in option.flags if flag.startswith("--")), option.flags[0])
             for option in scan.python.options}
    out = ["## What the Code Does", "",
           "Read from the syntax tree without running anything (project/behaviour.py). The README uses these facts "
           "where the project's own documentation is missing or leaves them out.", ""]
    if scan.steps:
        rows = [(str(index), code(f"{step.module}:{step.function}"),
                 ", ".join(code(flags.get(name, name)) for name in step.when) or "always", str(len(step.actions)))
                for index, step in enumerate(scan.steps, 1)]
        out += ["### Steps from the entry point", "", table(("#", "Function", "Only with", "Actions"), rows), ""]
    rows = touched_rows(scan)
    if rows:
        out += ["### Reads, writes, and connects to", "",
                table(("What it does", "Where in the code"), [(text, ", ".join(code(place) for place in where))
                                                              for text, where in rows]), ""]
    described = [(module, code_summary(scan, module)) for module in scan.python.modules
                 if not module.error and summary_source(scan, module) == "code"]
    if described:
        out += ["### Modules described from their code", "",
                "These modules have no docstring summary, so the README says what their code does. A Purpose section "
                "in the module's header replaces it.", ""]
        out += [f"- {code(visible(module.path))}: {text}" for module, text in described] + [""]
    notes = code_notes(scan)
    if notes:
        out += ["### Notes left in the code", ""] + [f"- {note}" for note in notes] + [""]
    if len(out) == 4:
        out += ["Nothing was found that the code reads, writes, or connects to.", ""]
    return out


def build_analysis(scan: ProjectScan, draft: DraftReadme, checks: tuple[ReadmeCheck, ...], folder_drafts: tuple[str, ...],
                   options: ReadmeOptions | None = None) -> str:
    python = scan.python
    meta = scan.metadata
    description, description_source = describe(scan)
    out = [f"# {scan.name}: README Analysis", "",
           f"What {APP_NAME} found when it wrote README_DRAFT.md, and where each part came from. "
           "Work from it while editing the draft; it is not meant to be published.", ""]
    out += ["## Scan", "",
            f"- Created: {code(scan.created)}",
            f"- Project folder: {code(visible(str(scan.root)))}",
            f"- Files described: {len(scan.listing.files)}", ""]
    out += ["## Project Facts", "",
            f"- Name: {_fact(scan.name, meta.sources.get('name', 'the folder name'))}",
            f"- Version: {_fact(meta.version, meta.sources.get('version', ''))}",
            f"- Author: {_fact(meta.author, meta.sources.get('author', ''))}",
            f"- Affiliation: {_fact(meta.affiliation, meta.sources.get('affiliation', ''))}",
            f"- Repository: {_fact(meta.repository_url, meta.sources.get('repository_url', ''))}",
            f"- Description: {'written from the code' if description_source == 'code' else 'from ' + code(description_source) if description else 'not found'}",
            f"- Python version: {_fact(meta.python_requires, meta.sources.get('python_requires', ''))}",
            f"- Install file: {code(meta.install) if meta.install else 'none'}",
            f"- Tests: {f'{meta.test_functions} tests in {meta.test_files} files, run with {code(meta.test_command)}' if meta.test_command else 'none found'}",
            f"- Changelog: {code(meta.changelog) if meta.changelog else 'not found'}"
            + (f", latest entry {code(meta.changelog_latest)}" if meta.changelog_latest else ""),
            f"- Existing README.md: {'yes' if scan.has_readme else 'no'}",
            f"- License file: {code(scan.license_file) if scan.license_file else 'none'}"
            + (" (from the repository root)" if scan.license_inherited else ""),
            ] + ([f"- Overview source: {meta.sources['readme_lead']}"] if "readme_lead" in meta.sources else []) + [""]
    out += ["## Detected", "",
            f"- Kind of project: {scan.project_type}",
            f"- Desktop window: {'yes (a non-test module imports tkinter)' if scan.has_window else 'no'}",
            f"- Command line: {'yes (a non-test module uses argparse or sys.argv)' if scan.has_command_line else 'no'}",
            f"- Main entry point: {code(scan.entry_point) if scan.entry_point else 'none'}",
            f"- Environment variables read: {_names(python.env_vars)}",
            "- Settings files named in the code: " + (", ".join(f"{code(name)} ({code(constant)} in {code(path)})"
                                                         for name, constant, path in python.settings_files) or "none"), ""]
    out += _code_section(scan)
    out += ["## README Draft", "",
            "Sections still marked To do: " + (", ".join(draft.todo) if draft.todo else "none") + "."]
    if options is not None:
        out += ["", f"Settings: {options.audience} audience (detail {options.detail}, wording {options.wording}); sections, in order: "
                + ", ".join(options.selected) + "."]
    if draft.kept:
        out += ["", "Kept unchanged from README.md: " + ", ".join(code(name) for name in draft.kept) + "."]
    if draft.keep_problems:
        out += ["", "Keep markers not used: " + "; ".join(draft.keep_problems) + "."]
    if options is not None and options.template:
        out += ["", f"Laid out with the template {code(visible(options.template))}."]
    if draft.derived:
        out += ["", "Written from the scan rather than from the project's own words, so read them before publishing: "
                + ", ".join(draft.derived) + "."]
    if folder_drafts:
        out += ["", f"Folder drafts written ({len(folder_drafts)}): " + ", ".join(code(path) for path in folder_drafts) + "."]
    out += ["", "## README Check", ""]
    if not checks:
        out += ["The project has no README.md yet.", ""]
    for check in checks:
        out += [f"### {code(visible(check.path))}", ""]
        if check.clean:
            out += ["No problems found.", ""]
            continue
        if check.written_by_readmebuilder:
            out += ["- Published from a ReadmeBuilder draft."]
        if check.missing_sections:
            out += ["- Standard sections missing: " + ", ".join(check.missing_sections)]
        if check.missing_references:
            out += ["- Mentions paths that do not exist: " + ", ".join(code(visible(item)) for item in check.missing_references)]
        if check.other_versions:
            out += [f"- Mentions versions other than the current {code(meta.version)}: " + ", ".join(code(item) for item in check.other_versions)]
        if check.todo_markers:
            out += [f"- To do markers left: {check.todo_markers}"]
        out += [f"- No longer true: {fact}" for fact in check.drifted_facts]
        out += [f"- Keep marker problem: {problem}" for problem in check.keep_problems]
        out += [""]
    out += ["## File Types", ""]
    out += [f"- {code(suffix)}: {count}" for suffix, count in scan.extension_counts.items()] or ["- none"]
    out += ["", "## Components", ""]
    for component in scan.components:
        out += [f"### {code(visible(component.name))}", "",
                f"- Files: {component.file_count}",
                "- Types: " + ", ".join(f"{code(suffix)} ({count})" for suffix, count in component.extensions.items()),
                "- Examples: " + ", ".join(code(visible(example)) for example in component.examples), ""]
    if not scan.components:
        out += ["No files were found.", ""]
    out += ["## Entry Points", "",
            "Modules with an `if __name__ == \"__main__\":` block or a conventional name (run.py, main.py, app.py, ...), "
            "tests left out, best first.", ""]
    for path in python.entry_points:
        module = scan.module(path)
        reasons = (["main block"] if module.has_main_block else []) + (["conventional name"] if path.split("/")[-1].lower() in ENTRY_FILENAMES else [])
        out.append(f"- {code(visible(path))} ({', '.join(reasons)})")
    if not python.entry_points:
        out.append("- none")
    out += ["", "## Command-Line Options", ""]
    uses = option_uses(scan)
    rows = [(", ".join(option.flags), option.help or ("(help text built at run time)" if option.help_dynamic else
                                                      f"(no help text; the code uses it as: {uses[option.dest]})"
                                                      if option.dest in uses else "(no help text)"))
            for option in python.options]
    out += [table(("Option", "Help"), rows) if rows else "None declared with argparse.", ""]
    out += ["## Modules", ""]
    for module in python.modules:
        if module.error:
            continue
        out += [f"### {code(visible(module.path))}", ""]
        if module.summary:
            out += [module.summary, ""]
        if module.classes:
            out += ["- Classes: " + _names(module.classes)]
        if module.functions:
            out += ["- Functions: " + _names(module.functions)]
        flags = [label for label, on in (("main block", module.has_main_block), ("argparse", module.uses_argparse),
                                         ("sys.argv", module.uses_sys_argv), ("tkinter", module.uses_tkinter)) if on]
        if flags:
            out += ["- Uses: " + ", ".join(flags)]
        if module.test_count:
            out += [f"- Tests: {module.test_count}"]
        out += [""]
    if not python.modules:
        out += ["No Python modules were found.", ""]
    if scan.bcc:
        out += ["## BCC Files", ""]
        for module in scan.bcc:
            if module.error:
                continue
            out += [f"- {code(visible(module.path))}: " + (module.summary or "no Purpose header")
                    + (f"; jobs: {_names([job.name for job in module.jobs])}" if module.jobs else "; no jobs")]
        out += [""]
    out += ["## Imports", "",
            f"- Standard library: {_names(python.stdlib_imports)}",
            f"- Internal (the project's own modules and folders): {_names(python.internal_imports)}",
            f"- Possibly third-party (neither of the above; check by hand): {_names(python.external_imports)}", ""]
    skipped = [f"- {code(visible(module.path))}: {module.error}" for module in python.modules + scan.bcc if module.error]
    if python.not_analyzed:
        skipped.append(f"- {python.not_analyzed} more .py files past the limit of {len(python.modules)} modules")
    if scan.listing.skipped_links:
        skipped.append(f"- {scan.listing.skipped_links} symbolic links, not followed")
    if scan.listing.unreadable_folders:
        skipped.append(f"- {scan.listing.unreadable_folders} folders that could not be read")
    if scan.listing.gitignored:
        skipped.append(f"- {scan.listing.gitignored} files and folders left out by .gitignore rules")
    if scan.listing.tree_truncated:
        skipped.append("- The folder tree in the draft stops at its entry limit; every file is still described here")
    if skipped:
        out += ["## Not Analyzed", ""] + skipped + [""]
    out += ["---", "", f"{APP_NAME} v{APP_VERSION} · {AUTHOR} · {AFFILIATION}", ""]
    return "\n".join(out)
