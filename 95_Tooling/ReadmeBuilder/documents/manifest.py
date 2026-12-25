"""
File: documents/manifest.py

Purpose
-------
Build README_BUILDER_MANIFEST.json, the machine-readable form of a run: what was scanned, the
  project's facts and where they came from, what the draft still needs, what the README check
  found, and the full Python analysis, so other tools (or a later run) can compare results
  without reading Markdown.

Communication / relationships
-----------------------------
Imports version.py (identity and output names), project/files.py (the exclusion lists),
  project/scan.py (ProjectScan), documents/readme.py (DraftReadme), documents/standard.py
  (README_SECTIONS), documents/preferences.py (ReadmeOptions), documents/check.py
  (ReadmeCheck), and documents/narrative.py (description, code_summary, summary_source,
  option_uses, touched_rows, code_notes). Imported by documents/build.py and documents/collection.py (build_manifest).

Settings / parameters
---------------------
build_manifest(scan, draft, checks, folder_drafts, options=None) returns a dict; documents/build.py
  writes it as UTF-8 JSON with an indent of 2 and non-ASCII characters kept as written. Top-level
  keys: created, kind ("project"), app_name, version, author, affiliation, repository_name,
  repository_url, root, output_readme, output_analysis, output_manifest, files_scanned,
  extension_counts, components, traits (including license_file and license_inherited), entry_point,
  description, description_source (a file, or "code" for one written from the code), metadata,
  readme_draft, readme_check, folder_drafts, python_analysis, code_behaviour, skipped, bcc_analysis, excluded_dirs, excluded_files, excluded_suffixes.
  - metadata: name, version, author, affiliation, repository_url, description, python_requires,
    install, test_files, test_functions, test_command, changelog, changelog_latest,
    changelog_recent, npm_scripts, and sources (the file each fact came from).
  - readme_draft: sections (the standard layout, in order), todo (those left with a To do),
    derived (those written from the scan, for the author to review), selected (the sections
    included, in the order written), order (all fourteen in the chosen order), detail and
    wording (the two 0-200 levels), audience (the matching preset name, or "Custom"), gitignore
    and template (the scan filter and layout used), kept (blocks carried over from README.md),
    and keep_problems.
  - readme_check: one object per README.md with path, missing_sections, missing_references,
    other_versions, todo_markers, written_by_readmebuilder, drifted_facts, and keep_problems.
  - folder_drafts: the folder drafts written, relative to the output folder; empty unless asked.
  - python_analysis: modules_analyzed, modules_not_analyzed, the three import lists, entry_points,
    options (flags, help, help_dynamic, and used_as: what the code uses an option as, or null),
    env_vars, settings_files (file, constant, module), and one object per module (path, summary,
    summary_from_code (for a module with no docstring summary of its own, what its code does;
    otherwise null), classes, functions, has_main_block, uses_argparse, uses_sys_argv, uses_tkinter, test_count,
    error).
  - code_behaviour: what the code does, read without running it (project/behaviour.py): steps
    (module, function, only_with: the options that guard it, and actions: kind, target, detail,
    where, line), touches (what: one sentence, where: up to three file:line places), and notes
    (the TODO and FIXME comments, as Known Limitations words them).
  - skipped: symbolic_links, unreadable_folders, tree_truncated, and gitignored.
  - bcc_analysis: modules, one object per .bcc file with path, summary, jobs (name, parameters,
    line), and error.
  Lists are sorted where order carries no meaning. Paths use forward slashes. repository_name
  and repository_url at the top level come from version.py and identify the Brisart Research
  Archive repository that holds ReadmeBuilder; metadata.repository_url is the scanned project's.
  A collection's manifest (documents/collection.py) holds one of these per project under projects.

Edge cases
----------
Keys are only ever added, never renamed or removed, and a key keeps its meaning. A value that
  was not found is null (or an empty list), never left out, so every manifest has the same keys.
  The changelog (docs/CHANGELOG.md) records which release added each key.

Known limitations
-----------------
There is no schema version field; a consumer tells formats apart by the version key, and a
  project manifest from a collection by kind.

Examples
--------
From the folder containing run.py:

    import json
    from pathlib import Path
    from documents.build import create_readme_draft
    paths = create_readme_draft(Path("/path/to/project"))
    print(json.loads(paths[2].read_text(encoding="utf-8"))["readme_draft"]["todo"])
"""

from __future__ import annotations

from dataclasses import asdict

from documents.check import ReadmeCheck
from documents.narrative import code_notes, code_summary, option_uses, summary_source, touched_rows
from documents.narrative import description as describe
from documents.readme import DraftReadme
from documents.preferences import ReadmeOptions
from documents.standard import README_SECTIONS
from project.files import EXCLUDED_DIRS, EXCLUDED_FILES, EXCLUDED_SUFFIXES
from project.scan import ProjectScan
from version import AFFILIATION, ANALYSIS_FILENAME, APP_NAME, APP_VERSION, AUTHOR, MANIFEST_FILENAME, README_FILENAME, REPOSITORY_NAME, REPOSITORY_URL


def build_manifest(scan: ProjectScan, draft: DraftReadme, checks, folder_drafts, options: ReadmeOptions | None = None) -> dict:
    uses = option_uses(scan)
    meta = scan.metadata
    python = scan.python
    chosen = options or ReadmeOptions()
    return {
        "created": scan.created,
        "kind": "project",
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "author": AUTHOR,
        "affiliation": AFFILIATION,
        "repository_name": REPOSITORY_NAME,
        "repository_url": REPOSITORY_URL,
        "root": str(scan.root),
        "output_readme": README_FILENAME,
        "output_analysis": ANALYSIS_FILENAME,
        "output_manifest": MANIFEST_FILENAME,
        "files_scanned": len(scan.listing.files),
        "extension_counts": scan.extension_counts,
        "components": [asdict(component) for component in scan.components],
        "traits": {
            "project_type": scan.project_type,
            "has_window": scan.has_window,
            "has_command_line": scan.has_command_line,
            "has_readme": scan.has_readme,
            "has_requirements_file": "requirements.txt" in scan.root_files,
            "has_pyproject": "pyproject.toml" in scan.root_files,
            "has_package_json": "package.json" in scan.root_files,
            "license_file": scan.license_file or None,
            "license_inherited": scan.license_inherited,
            "version_file": scan.version_file or None,
        },
        "entry_point": scan.entry_point or None,
        "description": describe(scan)[0],
        "description_source": describe(scan)[1] or None,
        "metadata": {
            "name": scan.name, "version": meta.version or None, "author": meta.author or None,
            "affiliation": meta.affiliation or None, "repository_url": meta.repository_url or None,
            "description": meta.description or None, "python_requires": meta.python_requires or None,
            "install": meta.install or None, "test_files": meta.test_files, "test_functions": meta.test_functions,
            "test_command": meta.test_command or None, "changelog": meta.changelog or None,
            "changelog_latest": meta.changelog_latest or None, "changelog_recent": list(meta.changelog_recent),
            "npm_scripts": list(meta.npm_scripts),
            "sources": dict(sorted(meta.sources.items())),
        },
        "readme_draft": {"sections": [title for title, _others in README_SECTIONS], "todo": list(draft.todo),
                         "derived": list(draft.derived), "selected": list(chosen.selected),
                         "detail": chosen.detail, "wording": chosen.wording, "audience": chosen.audience, "order": list(chosen.ordered),
                         "gitignore": chosen.gitignore, "template": chosen.template,
                         "kept": list(draft.kept), "keep_problems": list(draft.keep_problems)},
        "readme_check": [
            {"path": check.path, "missing_sections": list(check.missing_sections),
             "missing_references": list(check.missing_references), "other_versions": list(check.other_versions),
             "todo_markers": check.todo_markers, "written_by_readmebuilder": check.written_by_readmebuilder,
             "drifted_facts": list(check.drifted_facts), "keep_problems": list(check.keep_problems)}
            for check in checks
        ],
        "folder_drafts": list(folder_drafts),
        "python_analysis": {
            "modules_analyzed": len(python.modules),
            "modules_not_analyzed": python.not_analyzed,
            "standard_library_imports": list(python.stdlib_imports),
            "internal_imports": list(python.internal_imports),
            "possible_external_imports": list(python.external_imports),
            "entry_points": list(python.entry_points),
            "options": [{"flags": list(option.flags), "help": option.help, "help_dynamic": option.help_dynamic,
                         "used_as": uses.get(option.dest)} for option in python.options],
            "env_vars": list(python.env_vars),
            "settings_files": [{"file": name, "constant": constant, "module": path}
                               for name, constant, path in python.settings_files],
            "modules": [
                {
                    "path": module.path, "summary": module.summary, "summary_from_code": (code_summary(scan, module) if summary_source(scan, module) == "code" else None),
                    "classes": list(module.classes),
                    "functions": list(module.functions), "has_main_block": module.has_main_block,
                    "uses_argparse": module.uses_argparse, "uses_sys_argv": module.uses_sys_argv,
                    "uses_tkinter": module.uses_tkinter,
                    "test_count": module.test_count, "error": module.error or None,
                }
                for module in python.modules
            ],
        },
        "code_behaviour": {
            "steps": [{"module": step.module, "function": step.function, "only_with": list(step.when),
                       "actions": [{"kind": action.kind, "target": action.target, "detail": action.detail,
                                    "where": action.function, "line": action.line} for action in step.actions]}
                      for step in scan.steps],
            "touches": [{"what": text, "where": list(where)} for text, where in touched_rows(scan)],
            "notes": code_notes(scan),
        },
        "skipped": {
            "symbolic_links": scan.listing.skipped_links,
            "unreadable_folders": scan.listing.unreadable_folders,
            "tree_truncated": scan.listing.tree_truncated,
            "gitignored": scan.listing.gitignored,
        },
        "bcc_analysis": {
            "modules": [{"path": module.path, "summary": module.summary,
                         "jobs": [{"name": job.name, "parameters": job.parameters, "line": job.line} for job in module.jobs],
                         "error": module.error or None} for module in scan.bcc],
        },
        "excluded_dirs": sorted(EXCLUDED_DIRS),
        "excluded_files": sorted(EXCLUDED_FILES),
        "excluded_suffixes": sorted(EXCLUDED_SUFFIXES),
    }
