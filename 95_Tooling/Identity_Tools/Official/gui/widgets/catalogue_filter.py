"""
Brisart Research Archive -- Identity Tools: the biometric catalogue's filter bar.

Purpose
-------
One row of controls that narrows and orders the fifty biometrics so a
long list stays usable: "Show" (everything, only what this camera reads,
only what needs its own device, established or experimental readers, or one
kind of file), "Area" (a body area or signal), "Sort" (by body area, name,
file kind, or established first) and a search box. Both Live View's "Scan
for" box and the Biometrics enroll and verify dialog use it, and
``place_rows`` re-lays their per-modality rows under headings each time the
filter changes; rows that are filtered out are hidden, not destroyed, so
their ticks and chosen files are kept.

Communication / relationships
-----------------------------
- Reads biometrics.engine.catalogue (view, grouped, labels, options).
- Used by gui.widgets.live_view and gui.widgets.dialogs.

Settings / parameters
---------------------
- CatalogueFilter(parent, on_change, show="all") -- on_change() is called
  after every change.
- row_label(modality) -- the biometric's plain name, with no mark; which
  readers are experimental is shown by the Show filter ("Experimental
  readers"), not by a symbol on each row.

Edge cases
----------
- A filter that matches nothing shows "Nothing matches" in place of rows.

Known limitations
-----------------
- Needs a display; the ordering and grouping it shows are tested through
  biometrics.engine.catalogue, which holds that logic.

Examples
--------
::

    bar = CatalogueFilter(frame, on_change=redraw)
    bar.pack(fill="x")
    shown = bar.ids()
"""

import tkinter as tk
from tkinter import ttk

from biometrics.engine import catalogue

_ANY_AREA = "Every area"
_NOTHING = "\0nothing"


def row_label(modality: str) -> str:
    return catalogue.ENTRIES[modality].label


class CatalogueFilter(ttk.Frame):
    def __init__(self, parent, on_change, show: str = "all"):
        super().__init__(parent)
        self._on_change = on_change
        self._show_keys = list(catalogue.SHOW_OPTIONS)
        self._sort_keys = list(catalogue.SORT_OPTIONS)
        self._show = tk.StringVar(value=catalogue.SHOW_OPTIONS[show])
        self._area = tk.StringVar(value=_ANY_AREA)
        self._sort = tk.StringVar(value=catalogue.SORT_OPTIONS["category"])
        self._text = tk.StringVar(value="")
        for column, (caption, var, values, width) in enumerate((
                ("Show", self._show, list(catalogue.SHOW_OPTIONS.values()), 24),
                ("Area", self._area, [_ANY_AREA] + list(catalogue.CATEGORIES), 18),
                ("Sort", self._sort, list(catalogue.SORT_OPTIONS.values()), 17))):
            ttk.Label(self, text=caption).grid(row=0, column=2 * column, sticky="w", padx=(0 if column == 0 else 8, 2))
            box = ttk.Combobox(self, textvariable=var, values=values, state="readonly", width=width)
            box.grid(row=0, column=2 * column + 1, sticky="w")
            box.bind("<<ComboboxSelected>>", lambda _event: self._changed())
        ttk.Label(self, text="Search").grid(row=1, column=0, sticky="w", pady=(4, 0))
        search = ttk.Entry(self, textvariable=self._text, width=30)
        search.grid(row=1, column=1, columnspan=3, sticky="w", pady=(4, 0))
        search.bind("<KeyRelease>", lambda _event: self._changed())
        ttk.Button(self, text="Clear", command=self.reset).grid(row=1, column=4, sticky="w", padx=(8, 0), pady=(4, 0))
        self._count = ttk.Label(self, text="")
        self._count.grid(row=1, column=5, sticky="w", padx=(8, 0), pady=(4, 0))

    def selection(self) -> dict:
        show = self._show_keys[list(catalogue.SHOW_OPTIONS.values()).index(self._show.get())]
        sort = self._sort_keys[list(catalogue.SORT_OPTIONS.values()).index(self._sort.get())]
        area = self._area.get()
        return {"show": show, "category": "" if area == _ANY_AREA else area, "sort": sort,
                "text": self._text.get()}

    def ids(self) -> list:
        return catalogue.view(**self.selection())

    def reset(self):
        self._show.set(catalogue.SHOW_OPTIONS["all"])
        self._area.set(_ANY_AREA)
        self._sort.set(catalogue.SORT_OPTIONS["category"])
        self._text.set("")
        self._changed()

    def _changed(self):
        self._count.configure(text=f"showing {len(self.ids())} of {len(catalogue.ENTRIES)}")
        self._on_change()


def place_rows(container, rows: dict, shown: list, sort: str, columns: int, headings: dict) -> int:
    """Grid ``rows`` (modality -> widget, or tuple of widgets for one line)
    inside ``container``: the ``shown`` ids under their group headings, the
    rest hidden. ``columns`` > 1 lays single widgets across that many
    columns; tuples take one line each. ``headings`` caches heading labels
    between calls. Returns the next free grid row."""
    for widgets in rows.values():
        for widget in (widgets if isinstance(widgets, tuple) else (widgets,)):
            widget.grid_remove()
    for label in headings.values():
        label.grid_remove()
    row = 0
    if not shown:
        label = headings.get(_NOTHING)
        if label is None:
            label = headings[_NOTHING] = ttk.Label(container, text="Nothing matches.")
        label.grid(row=row, column=0, columnspan=max(columns, 1), sticky="w")
        return row + 1
    for heading, members in catalogue.grouped(shown, sort):
        if heading:
            label = headings.get(heading)
            if label is None:
                label = headings[heading] = ttk.Label(container, text=heading, font=("TkDefaultFont", 9, "bold"))
            label.grid(row=row, column=0, columnspan=max(columns, 1), sticky="w", pady=(6, 0))
            row += 1
        for n, modality in enumerate(members):
            widgets = rows[modality]
            if isinstance(widgets, tuple):
                for column, widget in enumerate(widgets):
                    widget.grid(row=row, column=column, sticky="w" if column == 0 else "ew", pady=2,
                                padx=(0 if column == 0 else 4, 0))
                row += 1
            else:
                widgets.grid(row=row + n // columns, column=n % columns, sticky="w", padx=(0, 8))
        if members and not isinstance(rows[members[0]], tuple):
            row += (len(members) + columns - 1) // columns
    return row
