"""
File: gui/widgets.py

Purpose
-------
Hold the generic Tk building blocks the tabs share: labels whose text wraps to whatever width the
    window gives them (wrapping_label, fit_wraplength), a vertically scrollable content area whose
  scrollbar appears only when the content is taller than the window and which the mouse wheel
  scrolls wherever the pointer is inside it, a text box synced to a StringVar, the muted text
  color, opening a folder in the system file manager (open_folder), and opening one of an export's
  own text files in the program the system uses for it (open_output_file). Messages that belong to one tab live
  in that tab (the Build Complete message is gui/build_tab.py's).

Communication / relationships
-----------------------------
Imports tkinter and application/identity.py (the output file names open_output_file accepts). Imported by gui/build_tab.py (open_folder, MUTED, wrapping_label),
  gui/options_tab.py (create_scrollable_area, create_text_field, MUTED, wrapping_label),
  gui/extras_tab.py and gui/exports_tab.py (create_scrollable_area, MUTED, open_folder,
  open_output_file, wrapping_label), and gui/view_tab.py, gui/about_tab.py, and gui/window.py (MUTED, wrapping_label).

Settings / parameters
---------------------
wrapping_label(parent, **options) is a tk.Label whose wraplength follows its width: it starts at
  INITIAL_WRAP (400) and, on every <Configure>, becomes the label's width less WRAP_MARGIN (8),
  never below MIN_WRAP (60). create_scrollable_area(parent) returns the frame to fill; the frame stretches to the canvas
  width. The scroll region is the content's requested height (never less than the view), and
  scrollbar_needed() decides whether the scrollbar is packed: only when that height exceeds
  the visible height. The wheel is one application-wide handler (on_wheel, bound with bind_all
  to MouseWheel on Windows and macOS and Button-4/5 on Linux each time an area is made, which
  rebinds the same function). It finds the widget under the pointer (winfo_containing on the
  event's screen position, not the widget Tk delivered the event to), walks up its masters to
  the nearest scrollable area, and scrolls it by wheel_units(event): one unit per 120 of delta,
  and at least one for any nonzero delta. An area whose scrollbar is hidden does not move.

Edge cases
----------
The pointer is almost always over the content's labels and frames, not the canvas itself, so
  the wheel must not depend on the canvas's Enter and Leave events: Tk sends the canvas a
  Leave whenever the pointer moves onto one of its children, and versions before 4.5.1 dropped
  the wheel binding there, so the page scrolled only with the pointer on the scrollbar. A text
  box, list, or tree (SELF_SCROLLING_CLASSES) under the pointer that can scroll itself (its yview is not the whole
  content) keeps the wheel and the page stays put; one that shows everything passes it on. A
  pointer over no widget of this program, or over a Tk-internal window that winfo_containing
  cannot name (a combobox's drop-down), uses the widget the event arrived at. Only the area
  under the pointer moves, so hidden notebook tabs never scroll.
  The layout is recomputed when the content resizes (a section is hidden or shown), when the
  area resizes, and when the area is mapped, so a tab that was hidden while sections changed
  is correct the moment it is shown. When the scrollbar goes away the view returns to the
  top. An area Tk has not sized yet (height 1 or less) never shows a scrollbar. Showing the
  scrollbar narrows the area by its own width, which cannot change the content's height
  because the labels use fixed wrap widths, so the layout settles in one step.
  open_folder uses os.startfile; where that does not exist (macOS, Linux) it shows the path in
  a message instead, and any other failure shows an error. open_output_file hands os.startfile
  only a regular file (not a link) named PROJECT_CONTEXT.md, PROJECT_CONTEXT_<n>.md,
  PROJECT_MANIFEST.json, PROJECT_SUMMARY.txt, or PROJECT_CONTEXT_SETTINGS.json, because the path
  comes from the editable history file; anything else, the ZIP included, is refused with an error.

Known limitations
-----------------
A text box changed by code (a profile loaded) replaces its content and clears its undo history,
  so Ctrl+Z cannot bring back the previous profile's list. The wheel handler is bound with
  bind_all, so it replaces any other application-wide wheel handler (this program has none).
  A text box at its last line keeps the wheel instead of handing it to the page. Areas are
  remembered for the life of the process (one window). Not verified on a real display: the
  tests drive this code through a recording stand-in for tkinter, so how the scrollbar and
  wheel feel needs a manual check on each platform.

Examples
--------
Usage from the directory containing run.py:

    import tkinter as tk
    from gui.widgets import create_scrollable_area

    window = tk.Tk()
    content = create_scrollable_area(window)
    for index in range(40):
        tk.Label(content, text=f"Row {index}").pack(anchor="w")
    window.mainloop()
"""

from pathlib import Path
from typing import Callable
import os
import stat
import tkinter as tk
from tkinter import messagebox

from application.identity import (
    CONTEXT_FILENAME, MANIFEST_FILENAME, SETTINGS_FILENAME, SUMMARY_FILENAME, is_context_part_filename,
)

TEXT_OUTPUT_FILENAMES = frozenset({CONTEXT_FILENAME, MANIFEST_FILENAME, SUMMARY_FILENAME, SETTINGS_FILENAME})

MUTED = "#666666"

# Every scrollable area's canvas and the function that scrolls it by a number of units.
_SCROLL_AREAS: dict[object, Callable[[int], None]] = {}


def scrollbar_needed(content_height: int, view_height: int) -> bool:
    """
    True when the content is taller than the visible area. A view of 1 pixel or less is a
    window Tk has not sized yet (a tab that has never been shown), where no scrollbar should
    appear.
    """
    return view_height > 1 and content_height > view_height


def wheel_units(event) -> int:
    """
    How many units one wheel event scrolls, down positive. Linux reports Button-4 (up) and
    Button-5 (down); Windows reports a delta of 120 per notch; macOS and precision trackpads
    report smaller deltas, which scroll one unit instead of rounding to none.
    """
    number = getattr(event, "num", None)
    if number == 4:
        return -1
    if number == 5:
        return 1
    delta = getattr(event, "delta", 0) or 0
    units = int(-delta / 120)
    if units == 0 and delta:
        units = -1 if delta > 0 else 1
    return units


WRAP_MARGIN = 8
INITIAL_WRAP = 400
MIN_WRAP = 60


def fit_wraplength(label: tk.Label, margin: int = WRAP_MARGIN) -> None:
    """
    Keep a label's wrap width equal to the width its container gives it. A fixed wraplength is wider than
    the window once the window is narrowed, and the text is then cut off at the edge instead of wrapping.
    Tk sends <Configure> when the label is resized; the handler sets wraplength to that width less a small
    margin (the label's own padding and border), which changes the label's height and so pushes everything
    below it down. Widths of 1 (a label Tk has not placed yet) are ignored. The label must be allowed to
    stretch (pack fill="x", or grid sticky="ew" in a column with weight), or it never gets wider than its text.
    """
    def fit(event) -> None:
        width = int(getattr(event, "width", 0) or 0)
        if width <= 1:
            return
        wanted = max(width - margin, MIN_WRAP)
        if str(label.cget("wraplength")) != str(wanted):
            label.configure(wraplength=wanted)

    label.bind("<Configure>", fit)


def wrapping_label(parent: tk.Widget, **options) -> tk.Label:
    """A tk.Label whose text wraps to the width it is given (see fit_wraplength). Place it to stretch."""
    options.setdefault("wraplength", INITIAL_WRAP)
    label = tk.Label(parent, **options)
    fit_wraplength(label)
    return label


SELF_SCROLLING_CLASSES = frozenset({"Text", "Listbox", "Treeview"})


def scrolls_itself(widget) -> bool:
    """True for a text box, list, or tree whose own content is longer than it shows."""
    try:
        if widget.winfo_class() not in SELF_SCROLLING_CLASSES:
            return False
        first, last = widget.yview()
    except (AttributeError, TypeError, ValueError, tk.TclError):
        return False
    return (float(first), float(last)) != (0.0, 1.0)


def area_under(widget) -> Callable[[int], None] | None:
    """The scroll function of the nearest scrollable area that holds widget, or None."""
    while widget is not None:
        scroll = _SCROLL_AREAS.get(widget)
        if scroll is not None:
            return scroll
        if scrolls_itself(widget):
            return None
        widget = getattr(widget, "master", None)
    return None


def on_wheel(event) -> None:
    """Scroll the area under the pointer, wherever inside it the pointer is."""
    origin = event.widget
    try:
        widget = origin.winfo_containing(event.x_root, event.y_root) or origin
    except (AttributeError, KeyError, tk.TclError):
        widget = origin
    scroll = area_under(widget)
    units = wheel_units(event)
    if scroll is not None and units:
        scroll(units)


def create_scrollable_area(parent: tk.Frame) -> tk.Frame:
    container = tk.Frame(parent)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container, highlightthickness=0, borderwidth=0)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    content = tk.Frame(canvas)
    content_window_id = canvas.create_window((0, 0), window=content, anchor="nw")
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar_shown = False

    def update_layout(_event=None) -> None:
        """Fit the scroll region to the content, and show the scrollbar only if it is needed."""
        nonlocal scrollbar_shown
        view = canvas.winfo_height()
        wanted = content.winfo_reqheight()
        canvas.configure(scrollregion=(0, 0, canvas.winfo_width(), max(wanted, view)))
        needed = scrollbar_needed(wanted, view)
        if needed and not scrollbar_shown:
            scrollbar.pack(side="right", fill="y", before=canvas)
            scrollbar_shown = True
        elif not needed and scrollbar_shown:
            scrollbar.pack_forget()
            scrollbar_shown = False
            canvas.yview_moveto(0)

    def on_canvas_configure(event) -> None:
        canvas.itemconfig(content_window_id, width=event.width)
        update_layout()

    content.bind("<Configure>", update_layout)
    canvas.bind("<Configure>", on_canvas_configure)
    # A tab that was hidden while sections changed has no Configure to report that; showing it does.
    canvas.bind("<Map>", update_layout)

    def scroll(units: int) -> None:
        if scrollbar_shown:
            canvas.yview_scroll(units, "units")

    _SCROLL_AREAS[canvas] = scroll
    for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        canvas.bind_all(sequence, on_wheel)

    return content


def create_text_field(parent: tk.Widget, variable: tk.StringVar, height: int = 3) -> tk.Text:
    """
    A small word-wrapped text box kept in step with a StringVar in both directions, for lists
    too long for one line. Tk raises <<Modified>> for every change however it was made (typing,
    paste, cut, undo), and the flag is cleared after each sync so the event fires again.
    """
    # width=20 (characters) keeps the box's requested width small, so a grid column with weight and
    # sticky="ew" stretches it to the window instead of the default 80 characters forcing the page wider.
    box = tk.Text(parent, width=20, height=height, wrap="word", undo=True)

    def show(*_args) -> None:
        if box.get("1.0", "end-1c") != variable.get():
            box.delete("1.0", "end")
            box.insert("1.0", variable.get())
            box.edit_reset()

    def store(_event=None) -> None:
        if box.edit_modified():
            variable.set(box.get("1.0", "end-1c"))
            box.edit_modified(False)

    variable.trace_add("write", show)
    box.bind("<<Modified>>", store)
    show()
    box.edit_modified(False)
    return box


def open_output_file(path: Path) -> None:
    """
    Open one of an export's own text files (PROJECT_CONTEXT.md and its parts, PROJECT_SUMMARY.txt,
    PROJECT_MANIFEST.json, PROJECT_CONTEXT_SETTINGS.json) in the program the system uses for its type. Like
    open_folder, it refuses anything else: the path comes from the editable history file, so only a regular
    file (not a link) with one of those names is ever handed to os.startfile.
    """
    path = Path(path)
    allowed = path.name in TEXT_OUTPUT_FILENAMES or is_context_part_filename(path.name)
    try:
        regular = stat.S_ISREG(os.lstat(path).st_mode)
    except OSError:
        regular = False
    if not allowed or not regular:
        messagebox.showerror("Open File Failed", f"This is not one of the export's files, so it was not opened:\n{path}")
        return
    startfile = getattr(os, "startfile", None)
    if startfile is None:
        messagebox.showinfo("Open File", f"Export file:\n{path}")
        return
    try:
        startfile(path)
    except Exception as exc:
        messagebox.showerror("Open File Failed", str(exc))


def open_folder(path: Path) -> None:
    """
    Open a folder in the system file manager. Only a folder is opened: os.startfile runs whatever it is given,
    and an export path comes from build_history.json, which sits in a roaming profile and can be edited, so a
    path that is not a folder (an .exe or a script) is refused instead of launched.
    """
    path = Path(path)
    if not path.is_dir():
        messagebox.showerror("Open Folder Failed", f"This is not a folder, so it was not opened:\n{path}")
        return
    startfile = getattr(os, "startfile", None)
    if startfile is None:
        messagebox.showinfo("Open Folder", f"Export folder:\n{path}")
        return
    try:
        startfile(path)
    except Exception as exc:
        messagebox.showerror("Open Folder Failed", str(exc))
