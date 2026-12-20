"""
File: documents/preferences.py

Purpose
-------
Hold the choices a person makes for one draft: which standard sections it contains, the order
  they appear in, how much code detail the guide shows (0-200), and how technical the wording is
  (0-200). The Brisart README Standard itself (documents/standard.py) never changes; these choices
  shape only the draft being written.

Communication / relationships
-----------------------------
Imports documents/standard.py (PROJECT_SECTIONS). Imported by documents/readme.py (the draft),
  documents/build.py and documents/collection.py (passed through to every project),
  documents/manifest.py (recorded in readme_draft), cli.py (--detail, --wording,
  --exclude-section, --section-order), gui/window.py (the Sections and Detail & Wording tabs),
  and tests/test_documents.py.

Settings / parameters
---------------------
ReadmeOptions(sections=None, detail=100, wording=100, order=None):
  - sections: None for every section, else the titles to include.
  - detail: 0 (broad) to 200 (specific); see documents/guide.py.
  - wording: 0 (plain terms) to 200 (technical terms); see documents/wording.py.
  - order: None for the standard order, else all fourteen titles, each once, in the order the
    draft should use.
  audience is the AUDIENCES name matching detail and wording, else "Custom".
  ordered is every title in the chosen order; selected is the included ones in that order.
TITLES is the fourteen standard titles in standard order. arrange(names) returns a full order
  with the given titles first, in the order given, and every other title after them in standard
  order, so a command line can name only the sections it wants to move.
DEFAULT_LEVEL (100) is the default for both sliders.
AUDIENCES pairs the two sliders for a reader: (name, detail, wording, who it is for), from
  Newcomer (20, 20) through Standard (100, 100) to Maintainer (200, 200). audience_levels(name)
  returns its (detail, wording); audience_of(detail, wording) returns the name whose pair matches,
  or CUSTOM ("Custom") for any other combination. ReadmeOptions.audience is that name.

Edge cases
----------
An unknown audience name raises ValueError; names match case-insensitively. Unknown or repeated
  titles, an order that is not all fourteen titles, and a level outside 0-200
  or not an int (a bool or a float is refused too) raise ValueError. Every section, Overview
  included, may be left out.

Known limitations
-----------------
A level cannot reveal detail or terms the scanned project does not contain; see the plateau notes
  in documents/guide.py and documents/wording.py.

Examples
--------
From the folder containing run.py:
    from documents.preferences import ReadmeOptions, arrange, audience_levels
    options = ReadmeOptions(detail=150, wording=40, order=arrange(["Usage", "Overview"]))
    print(options.selected[:3], options.audience)
    detail, wording = audience_levels("Newcomer")
    print(ReadmeOptions(detail=detail, wording=wording).audience)
"""

from __future__ import annotations

from dataclasses import dataclass

from documents.standard import PROJECT_SECTIONS

TITLES = tuple(section.title for section in PROJECT_SECTIONS)
MAX_LEVEL = 200
DEFAULT_LEVEL = 100
CUSTOM = "Custom"
AUDIENCES = (
    ("Newcomer", 20, 20, "Someone who has never used a terminal: a short tour in plain words, with a word list."),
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

    def __post_init__(self):
        _check_level("Detail", self.detail)
        _check_level("Wording", self.wording)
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
