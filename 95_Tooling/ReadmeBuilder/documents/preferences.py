"""
File: documents/preferences.py

Purpose
-------
Hold the user-selected README sections and evidence detail setting, without changing the
  shared Brisart README Standard.

Communication / relationships
-----------------------------
Imports documents/standard.py. Used by the README writer, build orchestration, CLI, and GUI.

Settings / parameters
---------------------
ReadmeOptions.sections is None for all sections; otherwise it lists selected section titles.
  detail ranges from 0 (broad) to 200 (specific), in integer steps.

Edge cases
----------
Unknown section titles and out-of-range detail values raise ValueError. Overview is optional.

Known limitations
-----------------
A detail step cannot reveal evidence that is absent from the scanned project.

Examples
--------
    from documents.preferences import ReadmeOptions
    print(ReadmeOptions(detail=150))
"""
from __future__ import annotations
from dataclasses import dataclass
from documents.standard import PROJECT_SECTIONS

TITLES = tuple(s.title for s in PROJECT_SECTIONS)

@dataclass(frozen=True)
class ReadmeOptions:
    sections: tuple[str, ...] | None = None
    detail: int = 100

    def __post_init__(self):
        if type(self.detail) is not int or not 0 <= self.detail <= 200:
            raise ValueError("Detail must be an integer from 0 to 200")
        if self.sections is not None:
            if len(self.sections) != len(set(self.sections)) or any(s not in TITLES for s in self.sections):
                raise ValueError("Sections must be unique names from the Brisart README Standard")

    @property
    def selected(self) -> tuple[str, ...]:
        return tuple(s for s in TITLES if self.sections is None or s in self.sections)
