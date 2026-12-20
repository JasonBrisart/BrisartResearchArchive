"""
File: gui/options_tab.py

Purpose
-------
Build the scrollable Options tab: Export Settings (the output folder, size limits, the most
  characters one context file may hold, the Memory Limit, and Stop the Export If an Eligible File
  Cannot Be Captured);
  the Included Output Sections, grouped by what they add (Overview, Listings, File Contents, Export
  Files), each checkbox with a short description beside it; the Expert Mode button; and what it shows:
  More Output Sections (five switches most exports never change) and the Advanced Filters (included
  extensions, excluded folders, files, and suffixes) with their Reset to Default Settings button. Together with the Build and Extras tabs, every export setting has a control here or there,
  which is what lets a custom profile hold all of them. CPU Cores and the Git history limit are on the
  Extras tab.

Communication / relationships
-----------------------------
Imports gui/state.py (GuiState, ADVANCED_FILTER_VARS, EXPERT_OUTPUT_VARS, bind_visibility,
  expert_section, advanced_filters_differ, expert_outputs_differ, reset_advanced_filters, MEMORY_PERCENT_UNIT,
  MEMORY_MB_UNIT, convert_memory_text), gui/widgets.py (create_scrollable_area, create_text_field,
  wrapping_label, MUTED), export/settings.py (MAX_ARCHIVE_DEPTH), and export/memory.py
  (the memory ranges and total_memory_bytes for the note and the unit conversion). Imported by gui/window.py. The
  Expert Mode choice itself (state.expert_mode_var) is remembered by gui/state.py and
  application/storage.py.

Settings / parameters
---------------------
OUTPUT_GROUPS is the one table of the output-section checkboxes: (group title, (label, GuiState
  variable name, description)). A new section is one row there plus its ScanSettings field. Overview:
  Table of Contents, Export Settings, File Type Summary, Largest Files. Listings: Folder Tree, File
  Index, Skipped File Details. File Contents: File Contents, Redact Secret Lines, SHA256 Hashes, Line
  Counts, Scan Inside Archives. Export Files: ZIP Snapshot, Timestamp Export Folder, Open Export Folder
  After Build. "Unpack Nested Archives Down To" (create_archive_depth_row) is a typed number of layers
  (archive_depth_var, 1 to 99, default 10) with an Unlimited checkbox (archive_unlimited_var) beside it,
  under Scan Inside Archives; both are disabled while that box is off, because the depth does nothing
  then, and the number is disabled while Unlimited is ticked (it keeps its value for when Unlimited is
  unticked). Memory Limit is a typed number (memory_value_var) with two radio buttons, "% of memory"
  and "MB" (memory_unit_var): 1 to 100 percent, or at least 64 MB. Switching the unit converts the
  number to the same limit in the other unit (convert_memory_text, using this computer's size), and
  a note (memory_note_text) gives the computer's size, or says only an MB limit can be applied when
  the size cannot be read. Since v4.9.0 the Options tab has no drop-downs. Max Characters
  per Context File (max_chars_var) and the completeness checkbox sit in Export Settings with a note each (CONTEXT_CHARS_NOTE,
  REQUIRE_COMPLETE_NOTE); the completeness checkbox moved there from the Advanced Filters in v4.8.0,
  because it decides whether an export is published at all and belongs beside the limits it
  enforces, visible without Expert Mode. EXPERT_OUTPUTS is the table of the More Output Sections
  checkboxes, drawn with the same create_output_group as OUTPUT_GROUPS.
  The descriptions beside the checkboxes are the optional section options_help, which the View tab can
  hide. Every description wraps to the width the window gives it (wrapping_label) and the page grows
  taller instead of cutting text off. The Advanced Filters box is not a View section: it is shown while
  Expert Mode is on (off by default) and hidden otherwise, and hiding never changes a setting. The
  Expert Mode button toggles state.expert_mode_var and reads "Expert Mode: On" or "Expert Mode: Off";
  beside it a note says what the button does, or, while it is off and the Advanced Filters or the
  expert output switches are not the selected profile's defaults, that custom expert settings are
  active. The four lists are word-wrapped text
  boxes bound to GuiState's extensions_var, exclude_dirs_var, exclude_files_var, and
  exclude_suffixes_var; the text is parsed (and rejected if invalid) when a build or profile save
  starts, by gui/state.py. Reset to Default Settings restores the four Advanced Filters to the
  defaults of the profile selected on the Build tab and
  puts a line in the status bar; it asks first, and says so instead when they already are the defaults.

Edge cases
----------
Typed size values and list contents are validated when a build starts, not while typing. Hiding the
  descriptions removes them from the grid and restores them in the same row. The Reset button
  changes nothing outside the Advanced Filters: sizes, output sections (the expert ones included),
  required completeness, the profile, CPU Cores, the Git history limit, and Git State are left as
  they are. Because the defaults are the selected
  profile's, resetting after picking standard gives the standard lists.

Known limitations
-----------------
The output folder is checked for safety only when a build starts. The lists are shown as sorted
  comma-separated text, so a hand-written order or layout is not preserved. Reset restores the
  profile's defaults, not the values a custom profile or the last build held before they were edited,
  and a reset cannot be undone. Expert Mode is a view choice, not a protection: it does not lock the
  filters while off, and it never changes one. Wrapping is checked through a recording stand-in for
  tkinter, not a real display.

Examples
--------
Usage from the directory containing run.py:

    import tkinter as tk
    from gui.options_tab import create_options_tab
    from gui.state import make_gui_state

    window = tk.Tk()
    frame = tk.Frame(window)
    frame.pack(fill="both", expand=True)
    create_options_tab(frame, make_gui_state())
    window.mainloop()
"""

import tkinter as tk
from tkinter import messagebox

from gui.state import (
    ADVANCED_FILTER_VARS,
    EXPERT_OUTPUT_VARS,
    GuiState,
    advanced_filters_differ,
    bind_visibility,
    MEMORY_MB_UNIT,
    MEMORY_PERCENT_UNIT,
    convert_memory_text,
    expert_outputs_differ,
    expert_section,
    reset_advanced_filters,
)
from export.memory import MAX_MEMORY_PERCENT, MIN_MEMORY_MB, MIN_MEMORY_PERCENT, total_memory_bytes
from export.settings import MAX_ARCHIVE_DEPTH
from gui.widgets import MUTED, create_scrollable_area, create_text_field, wrapping_label

EXPERT_OFF_NOTE = (
    "Shows More Output Sections (the export summary, completeness check, skip reasons, manifest, and "
    "summary file) and the Advanced Filters (which extensions, folders, files, and suffixes are "
    "exported). The defaults suit most projects."
)
EXPERT_CUSTOM_NOTE = (
    "Custom expert settings are active and still apply to every build. Turn on Expert Mode to "
    "review or reset them."
)
EXPERT_ON_NOTE = "The expert settings are shown below. Turning Expert Mode off only hides them; they keep applying."

# (group title, ((checkbox label, GuiState variable name, description), ...)). One row per output section.
OUTPUT_GROUPS: tuple[tuple[str, tuple[tuple[str, str, str], ...]], ...] = (
    ("Overview", (
        ("Include Table of Contents", "include_toc_var", "Adds a linked list of the sections at the top of PROJECT_CONTEXT.md."),
        ("Include Export Settings", "include_settings_var", "Records every setting the export ran with, so the file describes itself."),
        ("Include File Type Summary", "include_types_var", "Files, bytes, and lines for each file type, biggest first."),
        ("Include Largest Files", "include_largest_var", "Lists the ten largest included files."),
    )),
    ("Listings", (
        ("Include Folder Tree", "include_tree_var", "Adds a readable project tree to PROJECT_CONTEXT.md."),
        ("Include File Index", "include_index_var", "Adds a file table with size, lines, and optional hashes."),
        ("Include Skipped File Details", "include_skipped_details_var", "Adds a capped skipped-file detail table to PROJECT_CONTEXT.md."),
    )),
    ("File Contents", (
        ("Include File Contents", "include_contents_var", "Embeds the actual file contents into PROJECT_CONTEXT.md."),
        ("Redact Secret Lines", "redact_var", "Replaces likely password/token/API-key lines with a redaction placeholder."),
        ("Include SHA256 Hashes", "include_hashes_var", "Adds file checksums for integrity and archival verification."),
        ("Include Line Counts", "include_line_counts_var", "Counts lines for included text files."),
        (
            "Scan Inside Archives", "scan_archives_var",
            "Off by default. Opens every ZIP, TAR, 7z, RAR, and other archive in the project and adds an Archive "
            "Contents section at the bottom of PROJECT_CONTEXT.md with each archive's folder tree and the full "
            "text of every file inside. Nothing is written to the project.",
        ),
    )),
    ("Export Files", (
        ("Create ZIP Snapshot", "include_zip_var", "Creates PROJECT_SNAPSHOT.zip with generated files and included source files."),
        ("Timestamp Export Folder", "timestamped_folder_var", "Creates a new timestamped export folder each run."),
        ("Open Export Folder After Build", "open_after_build_var", "Opens the completed export folder when the build finishes."),
    )),
)
ARCHIVE_DEPTH_NOTE = (
    f"Used only when Scan Inside Archives is on: how many layers of archives inside archives are opened, "
    f"1 to {MAX_ARCHIVE_DEPTH}, or tick Unlimited to open every layer."
)

# Output switches shown only in Expert Mode. Same shape as one OUTPUT_GROUPS group; the variables are
# gui/state.py's EXPERT_OUTPUT_VARS, in the same order.
EXPERT_OUTPUTS: tuple[tuple[str, str, str], ...] = (
    ("Include Export Summary", "include_export_summary_var", "The counts and limits near the top of PROJECT_CONTEXT.md."),
    ("Include Source Completeness Check", "include_completeness_var",
     "The PASS or FAIL section listing eligible files that were not captured. Turning it off hides the section only; "
     "Stop the Export If an Eligible File Cannot Be Captured still applies."),
    ("Include Skip Reason Summary", "include_skip_summary_var", "How many files were skipped for each reason."),
    ("Write PROJECT_MANIFEST.json", "write_manifest_var",
     "The machine-readable record of every included and skipped file. Off: no manifest is written or zipped."),
    ("Write PROJECT_SUMMARY.txt", "write_summary_var", "The short plain-text summary. Off: no summary is written or zipped."),
)
CONTEXT_CHARS_NOTE = (
    "0 writes one PROJECT_CONTEXT.md of any length. Any other number (at least 10,000) is the most characters "
    "one file may hold: the rest continues in PROJECT_CONTEXT_2.md, PROJECT_CONTEXT_3.md, and so on, split "
    "between sections and files where possible. Joined in order, the parts are the whole file."
)
REQUIRE_COMPLETE_NOTE = (
    "If any file that matches the filters is too large, over the total limit, unreadable, or changes while it "
    "is read, nothing is published and the files are listed. Off: the export is published and the "
    "Source Completeness Check says FAIL."
)


def memory_note_text(total: int | None = None) -> str:
    total = total if total is not None else total_memory_bytes()
    size = (
        f"This computer has {total / 1e6:,.0f} MB. " if total
        else "This computer's memory size could not be read, so only a limit in MB can be applied. "
    )
    return (
        f"{size}Type {MIN_MEMORY_PERCENT} to {MAX_MEMORY_PERCENT} with % selected, or at least {MIN_MEMORY_MB} with MB "
        "selected; switching keeps the same limit in the other unit. An export plans its threads and ZIP buffers to "
        "stay under the limit, slows to one thread if it goes over, and stops (publishing nothing) only if that is not "
        "enough. The default is 60%."
    )


def create_options_tab(
    parent: tk.Frame,
    state: GuiState,
) -> None:
    content = create_scrollable_area(parent)

    settings_frame = tk.LabelFrame(content, text="Export Settings", padx=12, pady=12)
    settings_frame.pack(fill="x", padx=16, pady=(16, 8))
    tk.Label(settings_frame, text="Output Folder:").grid(row=0, column=0, sticky="w", pady=4)
    tk.Entry(settings_frame, textvariable=state.output_dir_var, width=34).grid(row=0, column=1, sticky="w", pady=4)
    tk.Label(settings_frame, text="Max File MB:").grid(row=1, column=0, sticky="w", pady=4)
    tk.Entry(settings_frame, textvariable=state.max_file_mb_var, width=12).grid(row=1, column=1, sticky="w", pady=4)
    tk.Label(settings_frame, text="Max Total MB:").grid(row=2, column=0, sticky="w", pady=4)
    tk.Entry(settings_frame, textvariable=state.max_total_mb_var, width=12).grid(row=2, column=1, sticky="w", pady=4)
    tk.Label(settings_frame, text="Skipped Details Limit:").grid(row=3, column=0, sticky="w", pady=4)
    tk.Entry(settings_frame, textvariable=state.skipped_limit_var, width=12).grid(row=3, column=1, sticky="w", pady=4)
    settings_frame.columnconfigure(2, weight=1)
    tk.Label(settings_frame, text="Max Characters per Context File:").grid(row=4, column=0, sticky="w", pady=4)
    tk.Entry(settings_frame, textvariable=state.max_chars_var, width=12).grid(row=4, column=1, sticky="w", pady=4)
    chars_note = wrapping_label(settings_frame, text=CONTEXT_CHARS_NOTE, fg=MUTED, anchor="w", justify="left")
    bind_visibility(
        state, "options_help",
        lambda: chars_note.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(0, 4)), chars_note.grid_remove,
    )
    total = total_memory_bytes()
    tk.Label(settings_frame, text="Memory Limit:").grid(row=6, column=0, sticky="w", pady=4)
    memory_row = tk.Frame(settings_frame)
    memory_row.grid(row=6, column=1, columnspan=2, sticky="w", pady=4)
    tk.Entry(memory_row, textvariable=state.memory_value_var, width=10).pack(side="left")

    for text, unit in (("% of memory", MEMORY_PERCENT_UNIT), ("MB", MEMORY_MB_UNIT)):
        tk.Radiobutton(memory_row, text=text, value=unit, variable=state.memory_unit_var).pack(side="left", padx=(8, 0))
    shown = {"unit": state.memory_unit_var.get()}

    def switch_unit(*_args) -> None:
        # A new unit shows the same limit converted (50% <-> 16000 MB on a 32000 MB computer). When settings
        # are applied, the unit is set before the value, so the value set next replaces this conversion.
        unit = state.memory_unit_var.get()
        if unit != shown["unit"]:
            state.memory_value_var.set(convert_memory_text(state.memory_value_var.get(), unit, total))
            shown["unit"] = unit

    state.memory_unit_var.trace_add("write", switch_unit)
    memory_note = wrapping_label(settings_frame, text=memory_note_text(total), fg=MUTED, anchor="w", justify="left")
    bind_visibility(
        state, "options_help",
        lambda: memory_note.grid(row=7, column=0, columnspan=3, sticky="ew", pady=(0, 4)), memory_note.grid_remove,
    )
    tk.Checkbutton(
        settings_frame, text="Stop the Export If an Eligible File Cannot Be Captured", variable=state.require_complete_var,
    ).grid(row=8, column=0, columnspan=3, sticky="w", pady=(6, 2))
    complete_note = wrapping_label(settings_frame, text=REQUIRE_COMPLETE_NOTE, fg=MUTED, anchor="w", justify="left")
    bind_visibility(
        state, "options_help",
        lambda: complete_note.grid(row=9, column=0, columnspan=3, sticky="ew", pady=(0, 4)), complete_note.grid_remove,
    )

    outputs = tk.LabelFrame(content, text="Included Output Sections", padx=8, pady=6)
    outputs.pack(fill="x", padx=16, pady=(8, 8))
    for title, options in OUTPUT_GROUPS:
        group = create_output_group(outputs, state, title, options)
        if title == "File Contents":
            create_archive_depth_row(group, state, row=len(options))

    create_expert_mode_controls(content, state)
    expert = expert_section(state, content, padx=16, pady=(0, 16))
    create_expert_outputs_section(expert, state)
    create_advanced_section(expert, state)


def create_output_group(
    parent: tk.Frame, state: GuiState, title: str, options: tuple[tuple[str, str, str], ...],
) -> tk.LabelFrame:
    """One labelled group of output-section checkboxes. The description column stretches and wraps."""
    group = tk.LabelFrame(parent, text=title, padx=10, pady=6)
    group.pack(fill="x", padx=6, pady=(4, 6))
    group.columnconfigure(1, weight=1)
    for row, (label, variable_name, help_text) in enumerate(options):
        tk.Checkbutton(group, text=label, variable=getattr(state, variable_name)).grid(row=row, column=0, sticky="w", pady=2)
        note = wrapping_label(group, text=help_text, fg=MUTED, anchor="w", justify="left")
        bind_visibility(
            state, "options_help",
            lambda note=note, row=row: note.grid(row=row, column=1, sticky="ew", padx=(12, 0), pady=2), note.grid_remove,
        )
    return group


def create_archive_depth_row(group: tk.LabelFrame, state: GuiState, row: int) -> None:
    """
    The nesting depth under Scan Inside Archives: a number of layers and an Unlimited checkbox. The number is
    disabled while Unlimited is ticked, and both are disabled while the scan is off, because they do nothing then.
    """
    tk.Label(group, text="Unpack Nested Archives Down To:").grid(row=row, column=0, sticky="w", padx=(24, 0), pady=2)
    controls = tk.Frame(group)
    controls.grid(row=row, column=1, sticky="w", padx=(12, 0), pady=2)
    depth = tk.Entry(controls, textvariable=state.archive_depth_var, width=6)
    depth.pack(side="left")
    tk.Label(controls, text="layers").pack(side="left", padx=(4, 0))
    unlimited = tk.Checkbutton(controls, text="Unlimited", variable=state.archive_unlimited_var)
    unlimited.pack(side="left", padx=(12, 0))
    note = wrapping_label(group, text=ARCHIVE_DEPTH_NOTE, fg=MUTED, anchor="w", justify="left")
    bind_visibility(
        state, "options_help",
        lambda: note.grid(row=row + 1, column=1, sticky="ew", padx=(12, 0), pady=(0, 2)), note.grid_remove,
    )

    def follow(*_args) -> None:
        scanning = state.scan_archives_var.get()
        unlimited.config(state="normal" if scanning else "disabled")
        depth.config(state="normal" if scanning and not state.archive_unlimited_var.get() else "disabled")

    state.scan_archives_var.trace_add("write", follow)
    state.archive_unlimited_var.trace_add("write", follow)
    follow()


def expert_note(state: GuiState) -> str:
    if state.expert_mode_var.get():
        return EXPERT_ON_NOTE
    return EXPERT_CUSTOM_NOTE if advanced_filters_differ(state) or expert_outputs_differ(state) else EXPERT_OFF_NOTE


def create_expert_outputs_section(parent: tk.Frame, state: GuiState) -> None:
    """More Output Sections: output switches that most exports never need to change, shown only in Expert Mode."""
    frame = tk.LabelFrame(parent, text="More Output Sections", padx=8, pady=6)
    frame.pack(fill="x", pady=(0, 8))
    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text="On by default in both profiles. Picking standard or archive on the Build tab turns them all back on.",
    ).pack(fill="x", padx=6, pady=(0, 4))
    create_output_group(frame, state, "Report Sections and Files", EXPERT_OUTPUTS)


def create_expert_mode_controls(parent: tk.Frame, state: GuiState) -> None:
    """The Expert Mode button and a note beside it. The button's text and the note follow the settings, so a loaded profile updates them."""
    row = tk.Frame(parent)
    row.pack(fill="x", padx=16, pady=(0, 8))
    button = tk.Button(row, width=18, command=lambda: state.expert_mode_var.set(not state.expert_mode_var.get()))
    button.pack(side="left")
    note = wrapping_label(row, fg=MUTED, anchor="w", justify="left")
    note.pack(side="left", fill="x", expand=True, padx=(12, 0))

    def refresh(*_args) -> None:
        button.config(text="Expert Mode: On" if state.expert_mode_var.get() else "Expert Mode: Off")
        note.config(text=expert_note(state))

    state.expert_mode_var.trace_add("write", refresh)
    state.profile_var.trace_add("write", refresh)
    for name in (*ADVANCED_FILTER_VARS, *(variable for variable, _field in EXPERT_OUTPUT_VARS)):
        getattr(state, name).trace_add("write", refresh)
    refresh()


def create_advanced_section(parent: tk.Frame, state: GuiState) -> None:
    """Every filter setting without an everyday control: what is included, what is left out, and the strictness."""
    frame = tk.LabelFrame(parent, text="Advanced Filters", padx=12, pady=12)
    frame.pack(fill="x")
    frame.columnconfigure(1, weight=1)
    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text=(
            "Separate items with commas or new lines. Everything here is saved in custom profiles "
            "and in your remembered settings. Reset to Default Settings restores just these; "
            "picking standard or archive on the Build tab restores every setting."
        ),
    ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
    fields = (
        ("Included extensions:", state.extensions_var, 4),
        ("Excluded folders:", state.exclude_dirs_var, 3),
        ("Excluded files:", state.exclude_files_var, 3),
        ("Excluded suffixes:", state.exclude_suffixes_var, 3),
    )
    for row, (label, variable, height) in enumerate(fields, start=1):
        tk.Label(frame, text=label).grid(row=row, column=0, sticky="nw", pady=4, padx=(0, 12))
        create_text_field(frame, variable, height).grid(row=row, column=1, sticky="ew", pady=4)
    wrapping_label(
        frame, fg=MUTED, anchor="w", justify="left",
        text=(
            "Removing an entry from Excluded files or Excluded folders removes its protection: "
            "clearing .env from the files list exports it."
        ),
    ).grid(row=len(fields) + 1, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def reset() -> None:
        profile = state.profile_var.get()
        if not advanced_filters_differ(state):
            messagebox.showinfo("Already Default", f"The Advanced Filters already match the defaults of the '{profile}' profile.")
            return
        if not messagebox.askyesno(
            "Reset to Default Settings",
            f"Restore the Advanced Filters to the defaults of the '{profile}' profile?\n\n"
            "Your changes to them will be lost. No other setting is changed.",
        ):
            return
        state.status_text.set(f"Advanced Filters reset to the '{reset_advanced_filters(state)}' defaults.")

    reset_row = tk.Frame(frame)
    reset_row.grid(row=len(fields) + 2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
    tk.Button(reset_row, text="Reset to Default Settings", command=reset).pack(side="left")
    wrapping_label(
        reset_row, fg=MUTED, anchor="w", justify="left",
        text="Restores the settings in this section to the selected profile's defaults. Nothing else changes.",
    ).pack(side="left", fill="x", expand=True, padx=(12, 0))
