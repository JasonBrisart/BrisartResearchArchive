"""
File: documents/preferences.py

Purpose
-------
Hold the choices a person makes for one draft: which standard sections it contains, the order
  they appear in, how much code detail the guide shows (0-200), how technical the wording is
  (0-200), whether .gitignore rules apply to the scan, and which template lays the draft out; and
  keep those choices in a project's settings file when asked. The Brisart README Standard itself
  (documents/standard.py) never changes; these choices shape only the draft being written.

Communication / relationships
-----------------------------
Imports version.py (SETTINGS_FILENAME), documents/standard.py (PROJECT_SECTIONS), and
  documents/template.py (load_template, to check a template a settings file names). Imported by
  documents/readme.py (the draft), documents/build.py (passed through to every project, and
  settings_data for save_settings), documents/collection.py, documents/manifest.py (recorded in
  readme_draft), cli.py (every draft option, read_settings, with_levels), gui/window.py (the
  Sections and Detail & Wording tabs, Load Settings), and tests/test_documents.py.

Settings / parameters
---------------------
ReadmeOptions(sections=None, detail=100, wording=100, order=None, gitignore=False, template=None):
  - sections: None for every section, else the titles to include.
  - detail: 0 (broad) to 200 (specific); see documents/guide.py.
  - wording: 0 (plain terms) to 200 (technical terms); see documents/wording.py.
  - order: None for the standard order, else all fourteen titles, each once, in the order the
    draft should use.
  - gitignore: True to leave out what the project's .gitignore rules ignore (project/git.py).
  - template: None for the standard layout, else the path of a template (documents/template.py).
  audience is the AUDIENCES name matching detail and wording, else "Custom".
  ordered is every title in the chosen order; selected is the included ones in that order.
TITLES is the fourteen standard titles in standard order. arrange(names) returns a full order
  with the given titles first, in the order given, and every other title after them in standard
  order, so a command line can name only the sections it wants to move. with_levels(options,
  detail, wording) replaces either level when it is not None.
DEFAULT_LEVEL (100) is the default for both sliders.
AUDIENCES pairs the two sliders for a reader: (name, detail, wording, who it is for), from
  Newcomer (20, 20) through Standard (100, 100) to Maintainer (200, 200). audience_levels(name)
  returns its (detail, wording); audience_of(detail, wording) returns the name whose pair matches,
  or CUSTOM ("Custom") for any other combination. ReadmeOptions.audience is that name.
Saved settings live in SETTINGS_FILENAME (.readmebuilder.json) in a project folder, written only
  when asked. settings_data(options, folders, folder) is its JSON object: readmebuilder_settings
  (SETTINGS_FORMAT, 1), detail, wording, sections, order, folders, gitignore, and template (stored
  relative to the folder). read_settings(folder) returns SavedSettings(options, folders, path), or
  None when there is no file; parse_settings(data, folder) validates an object already read.
  MAX_SETTINGS_BYTES (64 KB) caps the file.

Edge cases
----------
An unknown audience name raises ValueError; names match case-insensitively. Unknown or repeated
  titles, an order that is not all fourteen titles, a level outside 0-200 or not an int (a bool
  or a float is refused too), a gitignore that is not a bool, and an empty template path raise
  ValueError. Every section, Overview included, may be left out. A settings file that is not
  JSON, is too large, has another format number, has a key it does not know, or has a value
  ReadmeOptions refuses raises ValueError naming the file. A settings file is part of the scanned
  project and is not trusted: the template it names must resolve inside the project folder, so
  a settings file cannot copy a file from elsewhere on the machine into a draft, and saving a
  template from outside the folder is refused for the same reason.

Known limitations
-----------------
A level cannot reveal detail or terms the scanned project does not contain; see the plateau notes
  in documents/guide.py and documents/wording.py.

Examples
--------
From the folder containing run.py:
    from pathlib import Path
    from documents.preferences import ReadmeOptions, arrange, audience_levels, read_settings
    options = ReadmeOptions(detail=150, wording=40, order=arrange(["Usage", "Overview"]))
    print(options.selected[:3], options.audience)
    detail, wording = audience_levels("Newcomer")
    print(ReadmeOptions(detail=detail, wording=wording, gitignore=True).audience)
    print(read_settings(Path("/path/to/project")))
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
import json

from documents.standard import PROJECT_SECTIONS
from documents.template import load_template
from version import SETTINGS_FILENAME

TITLES = tuple(section.title for section in PROJECT_SECTIONS)
MAX_LEVEL = 200
DEFAULT_LEVEL = 100
CUSTOM = "Custom"
AUDIENCES = (
    ("Newcomer", 20, 20, "Someone who has never used a terminal: what it is, how to use it, what it is for, and what to keep in mind, in plain words, with a word list."),
    ("User", 60, 60, "Someone who wants to run it: what each file is, in everyday words."),
    ("Standard", 100, 100, "Most readers: the standard README, as written before the sliders existed."),
    ("Contributor", 140, 140, "Someone about to change the code: each file's public API, with technical notes."),
    ("Maintainer", 200, 200, "Someone responsible for the code: every public symbol, every note, exact terms."),
)


def audience_levels(name: str) -> tuple[int, int]:
    for audience, detail, wording, _who in AUDIENCES:
        if audience.lower() == str(name).strip().lower():
            return detail, wording
    raise ValueError(f"Audience must be one of: {', '.join(a[0] for a in AUDIENCES)}")


def audience_of(detail: int, wording: int) -> str:
    return next((name for name, d, w, _who in AUDIENCES if (d, w) == (detail, wording)), CUSTOM)


def _check_level(name: str, value) -> None:
    if type(value) is not int or not 0 <= value <= MAX_LEVEL:
        raise ValueError(f"{name} must be an integer from 0 to {MAX_LEVEL}")


def _check_titles(names, what: str) -> None:
    if len(names) != len(set(names)) or any(name not in TITLES for name in names):
        raise ValueError(f"{what} must be unique names from the Brisart README Standard: {', '.join(TITLES)}")


def arrange(names) -> tuple[str, ...]:
    """A full section order: the given titles first, as given, then the rest in standard order."""
    names = tuple(names)
    _check_titles(names, "Section order")
    return names + tuple(title for title in TITLES if title not in names)


@dataclass(frozen=True)
class ReadmeOptions:
    sections: tuple[str, ...] | None = None
    detail: int = DEFAULT_LEVEL
    wording: int = DEFAULT_LEVEL
    order: tuple[str, ...] | None = None
    gitignore: bool = False
    template: str | None = None

    def __post_init__(self):
        _check_level("Detail", self.detail)
        _check_level("Wording", self.wording)
        if type(self.gitignore) is not bool:
            raise ValueError("gitignore must be true or false")
        if self.template is not None and (not isinstance(self.template, str) or not self.template.strip()):
            raise ValueError("template must be a file path")
        if self.sections is not None:
            _check_titles(tuple(self.sections), "Sections")
        if self.order is not None:
            _check_titles(tuple(self.order), "Section order")
            if len(self.order) != len(TITLES):
                raise ValueError("Section order must list all fourteen sections once each")

    @property
    def ordered(self) -> tuple[str, ...]:
        return tuple(self.order) if self.order is not None else TITLES

    @property
    def audience(self) -> str:
        return audience_of(self.detail, self.wording)

    @property
    def selected(self) -> tuple[str, ...]:
        return tuple(title for title in self.ordered if self.sections is None or title in self.sections)


SETTINGS_FORMAT = 1
MAX_SETTINGS_BYTES = 64_000
SETTINGS_KEYS = {"readmebuilder_settings", "detail", "wording", "sections", "order", "folders", "gitignore", "template"}


@dataclass(frozen=True)
class SavedSettings:
    options: ReadmeOptions
    folders: bool = False
    path: Path | None = None


def settings_data(options: ReadmeOptions, folders: bool, folder: Path) -> dict:
    """The JSON object SETTINGS_FILENAME holds; a template inside folder is stored relative to it."""
    template = options.template
    if template:
        full = Path(template).expanduser().resolve()
        base = Path(folder).resolve()
        if base not in full.parents:
            raise ValueError(f"The template {full} is outside {base}; copy it into the project folder to save it")
        template = full.relative_to(base).as_posix()
    return {"readmebuilder_settings": SETTINGS_FORMAT, "detail": options.detail, "wording": options.wording,
            "sections": list(options.sections) if options.sections is not None else None,
            "order": list(options.order) if options.order is not None else None,
            "folders": folders, "gitignore": options.gitignore, "template": template}


def parse_settings(data, folder: Path) -> SavedSettings:
    """Validate a settings object read from folder/SETTINGS_FILENAME; raise ValueError naming the problem."""
    where = Path(folder) / SETTINGS_FILENAME
    if not isinstance(data, dict) or data.get("readmebuilder_settings") != SETTINGS_FORMAT:
        raise ValueError(f"{where} is not a ReadmeBuilder settings file (format {SETTINGS_FORMAT})")
    unknown = sorted(set(data) - SETTINGS_KEYS)
    if unknown:
        raise ValueError(f"{where} has unknown settings: {', '.join(unknown)}")
    def titles(key):
        value = data.get(key)
        if value is not None and not (isinstance(value, list) and all(isinstance(item, str) for item in value)):
            raise ValueError(f"{where}: {key} must be a list of section names or null")
        return tuple(value) if value is not None else None
    folders = data.get("folders", False)
    if type(folders) is not bool:
        raise ValueError(f"{where}: folders must be true or false")
    template = data.get("template")
    if template is not None:
        if not isinstance(template, str):
            raise ValueError(f"{where}: template must be a path or null")
        base = Path(folder).resolve()
        full = (base / template).resolve()
        if full != base and base not in full.parents:
            raise ValueError(f"{where}: template must be inside the project folder, not {template}")
        load_template(full)
        template = str(full)
    try:
        options = ReadmeOptions(titles("sections"), data.get("detail", DEFAULT_LEVEL), data.get("wording", DEFAULT_LEVEL),
                                titles("order"), data.get("gitignore", False), template)
    except ValueError as exc:
        raise ValueError(f"{where}: {exc}") from None
    return SavedSettings(options, folders, where)


def read_settings(folder: Path) -> SavedSettings | None:
    """The settings saved in folder, or None when it has no settings file."""
    path = Path(folder) / SETTINGS_FILENAME
    if not path.is_file():
        return None
    try:
        if path.stat().st_size > MAX_SETTINGS_BYTES:
            raise ValueError(f"{path} is larger than {MAX_SETTINGS_BYTES:,} bytes")
        data = json.loads(path.read_bytes().decode("utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path} cannot be read as JSON ({exc})") from None
    return parse_settings(data, folder)


def with_levels(options: ReadmeOptions, detail: int | None, wording: int | None) -> ReadmeOptions:
    """options with either level replaced when it is given."""
    return replace(options, detail=options.detail if detail is None else detail,
                   wording=options.wording if wording is None else wording)
