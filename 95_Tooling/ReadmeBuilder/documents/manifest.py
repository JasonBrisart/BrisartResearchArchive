"""
File: documents/manifest.py

Purpose
-------
Build README_BUILDER_MANIFEST.json, the machine-readable form of the scan, so other tools (or a
  later run) can compare what was detected without reading Markdown.

Communication / relationships
-----------------------------
Imports version.py (identity and output names), project/files.py (the exclusion lists), and
  project/scan.py (ProjectScan). Imported by documents/build.py (build_manifest).

Settings / parameters
---------------------
Top-level keys: created, app_name, version, author, affiliation, repository_name,
  repository_url, root, output_readme, output_analysis, output_manifest, files_scanned, extension_counts, components, traits,
  entry_point, description, python_analysis, skipped, excluded_dirs, excluded_files,
  excluded_suffixes. python_analysis holds modules_analyzed, modules_not_analyzed, the three
  import lists, entry_points, and one object per module (path, summary, classes, functions,
  has_main_block, uses_argparse, uses_sys_argv, uses_tkinter, error). Lists are sorted where order
  carries no meaning. Paths use forward slashes.

Edge cases
----------
Compared with version 1.0.0: repository_name and repository_url are gone (the tool no longer
  names a repository), affiliation, entry_point, description, and skipped are new, traits uses
  has_window and has_command_line instead of has_gui_signals and has_cli_signals, and the
  per-module has_main_guard is has_main_block.

Known limitations
-----------------
There is no schema version field; a consumer tells formats apart by the version key.

Examples
--------
From the folder containing run.py:

    import json
    from pathlib import Path
    from documents.manifest import build_manifest
    from project.scan import scan_project, validate_root

    print(json.dumps(build_manifest(scan_project(validate_root(Path("/path/to/project")))), indent=2))
"""

from __future__ import annotations

from dataclasses import asdict

from project.files import EXCLUDED_DIRS, EXCLUDED_FILES, EXCLUDED_SUFFIXES
from project.scan import ProjectScan
from version import AFFILIATION, ANALYSIS_FILENAME, APP_NAME, APP_VERSION, AUTHOR, MANIFEST_FILENAME, README_FILENAME, REPOSITORY_NAME, REPOSITORY_URL


def build_manifest(scan: ProjectScan) -> dict:
    python = scan.python
    return {
        "created": scan.created,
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
            "version_file": scan.version_file or None,
        },
        "entry_point": scan.entry_point or None,
        "description": scan.description,
        "python_analysis": {
            "modules_analyzed": len(python.modules),
            "modules_not_analyzed": python.not_analyzed,
            "standard_library_imports": list(python.stdlib_imports),
            "internal_imports": list(python.internal_imports),
            "possible_external_imports": list(python.external_imports),
            "entry_points": list(python.entry_points),
            "modules": [
                {
                    "path": module.path, "summary": module.summary, "classes": list(module.classes),
                    "functions": list(module.functions), "has_main_block": module.has_main_block,
                    "uses_argparse": module.uses_argparse, "uses_sys_argv": module.uses_sys_argv,
                    "uses_tkinter": module.uses_tkinter, "error": module.error or None,
                }
                for module in python.modules
            ],
        },
        "skipped": {
            "symbolic_links": scan.listing.skipped_links,
            "unreadable_folders": scan.listing.unreadable_folders,
            "tree_truncated": scan.listing.tree_truncated,
        },
        "excluded_dirs": sorted(EXCLUDED_DIRS),
        "excluded_files": sorted(EXCLUDED_FILES),
        "excluded_suffixes": sorted(EXCLUDED_SUFFIXES),
    }
