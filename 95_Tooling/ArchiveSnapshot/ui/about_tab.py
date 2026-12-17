"""
File: ui/about_tab.py

Purpose
-------
The About tab: what ArchiveSnapshot is for, how the program is organised, and how it differs from
  Project Context Helper.

Communication / relationships
-----------------------------
Built by ui/app.py. Reads the name, version, author and repository from engine/app_info.py. It has
  no behaviour and calls nothing else.

Settings / parameters
---------------------
None. The text wraps to the width of the window.

Edge cases
----------
The wrapping width follows the tab: it is recomputed whenever the tab is resized, with a floor of
  200 pixels, so no line is cut off in a narrow window. Before 3.0.0 the width was fixed at 820
  pixels.

Known limitations
-----------------
The text is plain; it does not link to the documentation.

Examples
--------
    Open the About tab from the window.
"""

from __future__ import annotations

import tkinter as tk

from engine.app_info import APP_NAME, APP_VERSION, AUTHOR, REPOSITORY_NAME

MIN_WRAP = 200
WRAP_MARGIN = 44


def wrap_width(widget_width: int) -> int:
    """Return the label wrap length for a tab that is widget_width pixels wide."""
    return max(MIN_WRAP, widget_width - WRAP_MARGIN)


class AboutTab:
    """
    The About tab.
    """

    def __init__(self, app, notebook) -> None:
        self.app = app
        self.frame = tk.Frame(notebook)
        notebook.add(self.frame, text="About")

        self.build()

    def build(self) -> None:
        """
        Build the About tab content.
        """
        text = (
            f"{APP_NAME} v{APP_VERSION}\n\n"
            "ArchiveSnapshot is a local-first calendar-based archival "
            "snapshot tool for preserving the state of important digital "
            "collections over time.\n\n"
            "It is designed to answer:\n\n"
            "What existed here on this date?\n"
            "How was it organized?\n"
            "What changed over time?\n"
            "Can the preserved files be verified?\n\n"
            "Architecture:\n\n"
            "run.py, cli.py \u2014 start the program and the command line\n"
            "engine/        \u2014 scanning, snapshot creation, index, diff, verify, check, retention\n"
            "automation/    \u2014 headless daily snapshot runner (no GUI required)\n"
            "ui/            \u2014 this calendar interface\n\n"
            "How this differs from Project Context Helper:\n\n"
            "Project Context Helper explains a software project.\n"
            "ArchiveSnapshot preserves a historical record.\n\n"
            "Project Context Helper asks:\n"
            "What does this codebase look like right now?\n\n"
            "ArchiveSnapshot asks:\n"
            "What existed here on this date, and how did it change over "
            "time?\n\n"
            f"Created by {AUTHOR}\n"
            f"Part of {REPOSITORY_NAME}"
        )

        label = tk.Label(
            self.frame,
            text=text,
            justify="left",
            anchor="nw",
            wraplength=820,
        )
        label.pack(fill="both", expand=True, padx=22, pady=22)
        label.bind(
            "<Configure>",
            lambda event: label.configure(wraplength=wrap_width(event.width)),
        )
