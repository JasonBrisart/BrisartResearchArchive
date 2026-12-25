"""
File: documents/collection.py

Purpose
-------
Describe several projects in one document. Given the scans of the chosen folders, write one
  README_DRAFT.md in the collection layout of the Brisart README Standard: the collection's title
  and byline, an overview with one table row per project, and then each project's full README
  one heading level down, so a folder of tools reads as one handbook. The analysis and the
  manifest are combined the same way.

Communication / relationships
-----------------------------
Imports version.py (identity), project/scan.py (ProjectScan and its run_command, for the Start
  with column; readable_name), project/files.py (visible), project/python_code.py
  (first_sentence), documents/narrative.py (description, for each project's "what it is"),
  documents/readme.py (DraftReadme), documents/check.py (ReadmeCheck), documents/analysis.py (build_analysis),
  documents/manifest.py (build_manifest), documents/standard.py (slug), documents/preferences.py
  (ReadmeOptions), and documents/markdown.py (code, table). Imported by documents/build.py
  (build_collection); tests/test_documents.py reads what it writes.

Settings / parameters
---------------------
ProjectPart(scan, draft, checks, folder_drafts) is one project's share of a collection.
  build_collection(parts, title, created, root, options=None) returns (readme, analysis,
  manifest): two Markdown texts and a dict. title is the collection's heading, created the time
  shown in the opening comment, root the folder the projects share (None when they share none),
  and options the ReadmeOptions each project's analysis and manifest record. demote(text) moves
  every heading outside a code fence one level down and drops the project draft's opening comment
  and contents line, so a project README can sit under the collection's own headings.
  collection_title(common_folder) is the readable name of the folder the projects share.
The manifest has kind "collection", the identity keys of a project manifest, title, root, projects
  (one full project manifest each, in the order the folders were given), and output_readme,
  output_analysis, and output_manifest.

Edge cases
----------
The byline names the affiliation only when every project gives the same one. Two projects with
  the same name get the same heading; the contents links point to the first. A project with no
  entry point shows "none" under Start with.

Known limitations
-----------------
Every project's README is written in full, so a collection of many large projects makes a long
  document. Headings repeated across projects (every project has a Usage section) share an anchor
  name, which viewers number in order.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from documents.build import create_drafts
    for path in create_drafts([Path("/path/to/one"), Path("/path/to/two")]):
        print(path)
"""

from __future__ import annotations

from dataclasses import dataclass
import re

from documents.analysis import build_analysis
from documents.check import ReadmeCheck
from documents.manifest import build_manifest
from documents.preferences import ReadmeOptions
from documents.markdown import code, table
from documents.narrative import description as describe
from documents.readme import DraftReadme
from documents.standard import slug
from project.files import visible
from project.python_code import first_sentence
from project.scan import ProjectScan, readable_name
from version import AFFILIATION, ANALYSIS_FILENAME, APP_NAME, APP_VERSION, AUTHOR, MANIFEST_FILENAME, README_FILENAME, \
    REPOSITORY_NAME, REPOSITORY_URL


@dataclass(frozen=True)
class ProjectPart:
    scan: ProjectScan
    draft: DraftReadme
    checks: tuple[ReadmeCheck, ...]
    folder_drafts: tuple[str, ...] = ()


def demote(text: str) -> str:
    out, fence = [], ""
    for line in text.splitlines():
        stripped = line.strip()
        marker = re.match(r"^(`{3,}|~{3,})", stripped)
        if marker and (not fence or marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence)):
            fence = "" if fence else marker.group(1)
        elif not fence and (line.startswith("<!-- Draft written by") or line.startswith("**Contents:**")):
            continue
        elif not fence and re.match(r"^#{1,5} ", line):
            line = "#" + line
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip("\n")


def collection_title(common_folder: str) -> str:
    return readable_name(common_folder) if common_folder else "Project Collection"


def build_collection(parts: list[ProjectPart], title: str, created: str, root: str | None, options: ReadmeOptions | None = None) -> tuple[str, str, dict]:
    affiliations = {part.scan.metadata.affiliation for part in parts}
    shared = next(iter(affiliations)) if len(affiliations) == 1 else ""
    rows = []
    for part in parts:
        scan = part.scan
        start = code(scan.run_command) if scan.entry_point else "none"
        rows.append((f"[{scan.name}](#{slug(scan.name)})", code(scan.metadata.version) if scan.metadata.version else "",
                     first_sentence(describe(scan)[0]) if describe(scan)[0] else "", start))
    names = ", ".join(part.scan.name for part in parts)
    readme = [f"<!-- Draft written by {APP_NAME} v{APP_VERSION} on {created}. "
              "Review it, fill in any To do, then save it as README.md. -->", "", f"# {title}", "",
              f"{len(parts)} projects" + (f" · {shared}" if shared else ""), "",
              "**Contents:** [Overview](#overview) · " + " · ".join(f"[{part.scan.name}](#{slug(part.scan.name)})" for part in parts), "",
              "## Overview", "",
              f"This collection holds {len(parts)} projects: {names}. Each one is described below in the same "
              "sections, in the same order, so they can be read and compared side by side.", "",
              table(("Project", "Version", "What it is", "Start with"), rows), ""]
    analysis = [f"# {title}: README Analysis", "",
                f"What {APP_NAME} found for each project in the collection. Work from it while editing the draft; "
                "it is not meant to be published.", ""]
    for part in parts:
        readme += [demote(part.draft.text), ""]
        project_analysis = build_analysis(part.scan, part.draft, part.checks, part.folder_drafts, options)
        analysis += [f"## {part.scan.name}", "", f"Project folder: {code(visible(str(part.scan.root)))}", "",
                     demote(project_analysis.split("\n", 1)[1] if project_analysis.startswith("# ") else project_analysis), ""]
    manifest = {
        "created": created, "kind": "collection", "app_name": APP_NAME, "version": APP_VERSION, "author": AUTHOR,
        "affiliation": AFFILIATION, "repository_name": REPOSITORY_NAME, "repository_url": REPOSITORY_URL,
        "title": title, "root": root, "output_readme": README_FILENAME, "output_analysis": ANALYSIS_FILENAME,
        "output_manifest": MANIFEST_FILENAME,
        "projects": [build_manifest(part.scan, part.draft, part.checks, part.folder_drafts, options) for part in parts],
    }
    return "\n".join(readme), "\n".join(analysis), manifest
