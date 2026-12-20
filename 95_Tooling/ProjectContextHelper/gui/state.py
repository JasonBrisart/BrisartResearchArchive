"""
File: gui/state.py

Purpose
-------
Hold the window's shared state (GuiState: the Tk variables behind every control, the build
  runner, the detected CPU core count, which optional sections are shown, and whether Expert
  Mode is on) and translate
  between it and ScanSettings in both directions. Every ScanSettings field has a control, so
  build_settings_from_state needs nothing but the window and a saved profile or last-used file
  restores everything. Also converts the window half of a custom profile (open-after-build,
  View choices, Expert Mode, project folder) in both directions, owns the list of hideable
  sections (SECTIONS) and the helpers tabs use to show and hide them (bind_visibility,
  optional_section, expert_section, has_visible_sections), owns the four Advanced Filters'
  comparison with, and reset to, the selected profile's defaults (advanced_filters_differ,
  reset_advanced_filters) and the expert output switches' comparison (EXPERT_OUTPUT_VARS,
  expert_outputs_differ), reads and writes the Memory Limit and nested-archive depth fields
  (memory_fields, parse_memory_limit, convert_memory_text, depth_text, parse_depth_fields), restores the preferences and last-used settings at startup, and autosaves the
  preferences. Also holds the hooks tabs register for each other: history_refresh,
  activity_refresh, start_automatic, and automatic_tick.

Communication / relationships
-----------------------------
Imports application/identity.py (EXPORTS_DIRNAME), export/settings.py (presets, ScanSettings,
  normalize_extension, core detection), export/memory.py (the memory limit's range), gui/jobs.py (JobRunner), and application/storage.py
  (preferences, last-used settings, ProfileWindow). Imported by gui/build_tab.py,
  gui/options_tab.py, gui/extras_tab.py (GuiState, the conversions each needs, the profile
  window helpers, and the visibility helpers), gui/view_tab.py (SECTIONS), and gui/window.py
  (make_gui_state, SECTIONS, has_visible_sections). Running a build lives in gui/build_tab.py,
  the only place that starts one.

Settings / parameters
---------------------
Size fields are decimal MB (1 MB = 1000000 bytes) and convert with rounding, so a saved byte
  count survives a round trip exactly. The Advanced filters boxes hold comma- or
  line-separated names (names_to_text / parse_names): extensions and suffixes are lowercased
  with a leading dot, folder and file names are kept as typed. The CPU Cores selector text is
  "Auto (N cores)", "1 core", or "N cores"; worker_choices lists Auto plus 1 through this
  machine's limit (capped at 32). Open Export Folder After Build, Expert Mode, and every View
  checkbox autosave to app_settings.json on every change. optional_section and expert_section
  put a section in a permanent holder frame so it returns to its original place when shown
  again, and keep a 1-pixel placeholder in the holder while the section is hidden, because Tk
  does not shrink a frame whose last child was removed. The Advanced Filters are the four
  settings in ADVANCED_FILTER_VARS (included extensions, excluded folders, files, and
  suffixes); the box that holds them is shown only while Expert Mode is on, and is not one of
  the View tab's SECTIONS. Required completeness (require_complete_var) was a fifth until
  v4.8.0 and is now an everyday control in Export Settings, so Reset to Default Settings
  leaves it alone. EXPERT_OUTPUT_VARS pairs the five expert-only output switches with their
  ScanSettings fields (export summary, completeness section, skip summary, manifest, summary
  file); they are on in both profiles. max_chars_var is Max Characters per Context File:
  parse_context_chars reads blank or 0 as no limit, accepts thousands separators (25,000 and
  25_000), and refuses anything else below MIN_CONTEXT_CHARS. The Memory Limit is memory_value_var
  (typed) and memory_unit_var ("%" or "MB"): parse_memory_limit accepts 1 to 100 in %, or at least
  MIN_MEMORY_MB (64) in MB, thousands separators and a trailing % or MB included, and refuses
  anything else with a ValueError naming the field. An MB limit leaves max_memory_percent at
  memory_percent_kept, the percent of the settings last applied, so a profile saved with MB keeps
  its percent. The nested-archive depth is archive_depth_var (typed, 1 to MAX_ARCHIVE_DEPTH) and
  archive_unlimited_var; parse_depth_fields refuses a number outside that range unless Unlimited is
  ticked, and depth_text keeps the number shown when unlimited settings are applied.
  SECTIONS includes extras_automatic (Automatic Exports and Activity Log) on the Extras tab. The Git history limit (git_limit_var)
  is not one of them: it sits under Include Git State on the Extras tab, and picking a profile
  or loading one sets it with the other export settings. The four overview output sections
  (include_toc_var, include_settings_var, include_types_var, include_largest_var) are ordinary
  checkboxes on the Options tab. SECTIONS lists Recent Exports under the Exports tab;
  FULLY_OPTIONAL_TABS names the tabs (Extras, Exports) that disappear when all of their sections
  are hidden, and LEGACY_SECTION_KEYS maps the key v4.6.0 and earlier saved for Recent Exports
  (extras_history) to its new one, so a hidden Recent Exports stays hidden after the upgrade.

Edge cases
----------
Size fields reject non-numeric, infinite, NaN, and nonpositive values with a labelled
  ValueError; a negative skipped-details or Git history limit counts as 0. An empty extension
  list is rejected (nothing would be exported), and a folder or file name containing a path separator is
  rejected because the scanner compares one entry name at a time. A saved worker count above
  this machine's limit is shown (and next saved) as the limit. Setting profile_var fires the
  Build tab's preset reset, so apply_custom_profile_to_state sets the profile first and then
  reapplies the loaded values. apply_profile_window applies the saved View choices,
  open-after-build, and Expert Mode, and sets the stored project folder only if it exists on
  this computer, returning a note otherwise. The project folder is never restored at startup.
  advanced_filters_differ treats text that cannot be read as filters (a path in a folder
  name) as different from the defaults. reset_advanced_filters
  changes only the five Advanced filters settings and nothing else, and the defaults it
  restores are those of the profile selected on the Build tab. Hiding the Advanced filters
  (Expert Mode off) never changes them: they still apply to every build.

Known limitations
-----------------
Removing an entry from Excluded files or Excluded folders removes its protection: clearing
  .env from the files list exports it. The built-in presets always restore the default lists.
  A folder or file name that itself contains a comma (possible only through --exclude-dir or a
  hand-edited profile) is shown and read back as two names, because commas separate entries.
  A profile's window half records which sections were hidden by key; sections added by a
  newer release show as visible when an older profile is loaded.

Examples
--------
Usage from the directory containing run.py:

    import tkinter as tk
    from gui.state import build_settings_from_state, make_gui_state

    window = tk.Tk()
    state = make_gui_state()
    settings = build_settings_from_state(state)
    print(settings.profile, settings.max_file_bytes, settings.workers)
    window.destroy()
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
import re
import tkinter as tk

from application.identity import EXPORTS_DIRNAME
from export.settings import (
    AUTO_WORKERS,
    DEFAULT_ARCHIVE_DEPTH,
    DEFAULT_PROFILE,
    MAX_ARCHIVE_DEPTH,
    MIN_CONTEXT_CHARS,
    NO_CONTEXT_LIMIT,
    ScanSettings,
    UNLIMITED_DEPTH,
    detect_cpu_cores,
    normalize_extension,
    settings_for_profile,
    worker_limit,
)
from export.memory import MAX_MEMORY_PERCENT, MIN_MEMORY_MB, MIN_MEMORY_PERCENT, NO_MEMORY_MB
from gui.jobs import JobRunner
from application import storage


@dataclass(slots=True)
class GuiState:
    selected_folder: tk.StringVar
    profile_var: tk.StringVar
    output_dir_var: tk.StringVar
    max_file_mb_var: tk.StringVar
    max_total_mb_var: tk.StringVar
    max_chars_var: tk.StringVar
    memory_value_var: tk.StringVar
    memory_unit_var: tk.StringVar
    skipped_limit_var: tk.StringVar
    workers_var: tk.StringVar
    include_zip_var: tk.BooleanVar
    redact_var: tk.BooleanVar
    include_hashes_var: tk.BooleanVar
    include_line_counts_var: tk.BooleanVar
    include_tree_var: tk.BooleanVar
    include_index_var: tk.BooleanVar
    include_contents_var: tk.BooleanVar
    include_skipped_details_var: tk.BooleanVar
    include_toc_var: tk.BooleanVar
    include_settings_var: tk.BooleanVar
    include_types_var: tk.BooleanVar
    include_largest_var: tk.BooleanVar
    include_export_summary_var: tk.BooleanVar
    include_completeness_var: tk.BooleanVar
    include_skip_summary_var: tk.BooleanVar
    write_manifest_var: tk.BooleanVar
    write_summary_var: tk.BooleanVar
    scan_archives_var: tk.BooleanVar
    archive_depth_var: tk.StringVar
    archive_unlimited_var: tk.BooleanVar
    include_git_state_var: tk.BooleanVar
    timestamped_folder_var: tk.BooleanVar
    open_after_build_var: tk.BooleanVar
    expert_mode_var: tk.BooleanVar
    extensions_var: tk.StringVar
    exclude_dirs_var: tk.StringVar
    exclude_files_var: tk.StringVar
    exclude_suffixes_var: tk.StringVar
    require_complete_var: tk.BooleanVar
    git_limit_var: tk.StringVar
    custom_profile_var: tk.StringVar
    profile_folder_var: tk.BooleanVar
    status_text: tk.StringVar
    last_export_dir: Path | None = None
    jobs: JobRunner | None = None
    history_refresh: Callable[[], None] | None = None
    activity_refresh: Callable[[], None] | None = None
    start_automatic: Callable[[Path, ScanSettings], bool] | None = None
    automatic_tick: Callable[[], None] | None = None
    closing: bool = False
    # The percent an MB memory limit leaves in the settings, so a profile saved with MB keeps its percent.
    memory_percent_kept: int = 60
    cpu_cores: int = 1
    section_vars: dict[str, tk.BooleanVar] = field(default_factory=dict)


# The variables behind the four Advanced Filters, which the Options tab shows only while Expert
# Mode is on. Every one of them is a ScanSettings field with a default per profile. (The Git history
# limit lives on the Extras tab, under Include Git State; since v4.8.0 the completeness switch is in
# Export Settings, beside the limits it enforces.)
ADVANCED_FILTER_VARS: tuple[str, ...] = (
    "extensions_var", "exclude_dirs_var", "exclude_files_var", "exclude_suffixes_var",
)

# The output switches shown only in Expert Mode (Options tab, More Output Sections): (GuiState variable,
# ScanSettings field). All are on in both profiles.
EXPERT_OUTPUT_VARS: tuple[tuple[str, str], ...] = (
    ("include_export_summary_var", "include_export_summary"),
    ("include_completeness_var", "include_completeness_check"),
    ("include_skip_summary_var", "include_skip_summary"),
    ("write_manifest_var", "write_manifest"),
    ("write_summary_var", "write_summary_file"),
)

# Optional parts of the window the View tab can hide: (key, tab, label). Hiding changes
# only what is on screen; every setting behind a hidden section still applies to builds.
SECTIONS: tuple[tuple[str, str, str], ...] = (
    ("build_profile_help", "Build", "Profile description"),
    ("build_outputs", "Build", "List of generated files"),
    ("options_help", "Options", "Option descriptions"),
    ("extras_git", "Extras", "Git State"),
    ("extras_performance", "Extras", "Performance (CPU cores)"),
    ("extras_profiles", "Extras", "Custom Profiles"),
    ("extras_automatic", "Extras", "Automatic Exports and Activity Log"),
    ("exports_history", "Exports", "Recent Exports"),
)

# Tabs whose whole content is optional: with every one of their sections hidden the tab itself is hidden
# (gui/window.py), and it returns as soon as one is shown.
FULLY_OPTIONAL_TABS: tuple[str, ...] = ("Extras", "Exports")

# Section keys that older releases saved (in app_settings.json and in a profile's window half) and the
# key that replaced them: v4.7.0 moved Recent Exports from the Extras tab to its own Exports tab.
LEGACY_SECTION_KEYS = {"extras_history": "exports_history"}


def current_section_key(key: str) -> str:
    return LEGACY_SECTION_KEYS.get(key, key)


def has_visible_sections(state: GuiState, tab: str) -> bool:
    """True when at least one optional section of the named tab is currently shown."""
    return any(state.section_vars[key].get() for key, section_tab, _label in SECTIONS if section_tab == tab)


def follow_variable(variable: tk.BooleanVar, show: Callable[[], None], hide: Callable[[], None]) -> None:
    """Call show or hide now, and again whenever the variable changes."""

    def apply(*_args) -> None:
        (show if variable.get() else hide)()

    variable.trace_add("write", apply)
    apply()


def bind_visibility(state: GuiState, key: str, show: Callable[[], None], hide: Callable[[], None]) -> None:
    """Call show or hide now and whenever the section's View checkbox changes."""
    follow_variable(state.section_vars[key], show, hide)


def optional_section(state: GuiState, key: str, parent: tk.Widget, **pack_options) -> tk.Frame:
    """A hideable section the View tab's checkbox for key shows and hides (see hideable_frame)."""
    return hideable_frame(state.section_vars[key], parent, **pack_options)


def expert_section(state: GuiState, parent: tk.Widget, **pack_options) -> tk.Frame:
    """A section shown only while Expert Mode is on (see hideable_frame)."""
    return hideable_frame(state.expert_mode_var, parent, **pack_options)


def hideable_frame(variable: tk.BooleanVar, parent: tk.Widget, **pack_options) -> tk.Frame:
    """
    Return a frame that is shown while the variable is true. It sits in a permanent holder so
    it comes back in its original place when shown again, and hiding it gives its space back.

    Tk stops managing a frame's size the moment its last child is removed: the frame keeps
    its old height, which would leave an empty gap where the hidden section was (and a
    scrollbar that never goes away). So the holder always keeps one child: the section while
    it is shown, a 1-pixel placeholder while it is hidden. The placeholder is added before the
    section is removed and removed after it is added, so the holder is never empty and adds no
    pixels while the section is visible.
    """
    holder = tk.Frame(parent)
    holder.pack(fill="x")
    section = tk.Frame(holder)
    placeholder = tk.Frame(holder, width=1, height=1)

    def show() -> None:
        section.pack(fill="x", **pack_options)
        placeholder.pack_forget()

    def hide() -> None:
        placeholder.pack(fill="x")
        section.pack_forget()

    follow_variable(variable, show, hide)
    return section


def names_to_text(values) -> str:
    """A set of names as the sorted, comma-separated text the Advanced filters boxes show."""
    return ", ".join(sorted(values))


NAME_SEPARATORS = re.compile(r"[,\n]")


def parse_names(text: str, label: str, kind: str) -> set[str]:
    """
    Turn comma- or line-separated text into a set of names. Extensions and suffixes are
    normalized like the command line (lowercase, leading dot); folder and file names are kept
    as typed and must be bare names, because the scanner compares one entry name at a time.
    """
    names: set[str] = set()
    for piece in NAME_SEPARATORS.split(text):
        item = piece.strip()
        if not item:
            continue
        if kind == "extension":
            item = normalize_extension(item)
            if item == ".":
                raise ValueError(f"{label}: '.' is not an extension.")
        elif "/" in item or "\\" in item:
            raise ValueError(f"{label}: '{item}' must be a single name, not a path.")
        names.add(item)
    return names


def bytes_to_mb_text(value: int) -> str:
    mb_value = value / 1_000_000
    if mb_value.is_integer():
        return str(int(mb_value))
    return str(mb_value).rstrip("0").rstrip(".")


def make_bool_var(value: bool) -> tk.BooleanVar:
    return tk.BooleanVar(value=bool(value))


def current_preferences(state: GuiState) -> storage.AppPreferences:
    return storage.AppPreferences(
        open_after_build=state.open_after_build_var.get(),
        hidden_sections=tuple(key for key, variable in state.section_vars.items() if not variable.get()),
        expert_mode=state.expert_mode_var.get(),
    )


def wire_preference_autosave(state: GuiState) -> None:
    def persist(*_args) -> None:
        storage.save_preferences(current_preferences(state))
    state.open_after_build_var.trace_add("write", persist)
    state.expert_mode_var.trace_add("write", persist)
    for variable in state.section_vars.values():
        variable.trace_add("write", persist)


def core_label(count: int) -> str:
    return "1 core" if count == 1 else f"{count} cores"


def worker_choices(cores: int) -> list[str]:
    limit = worker_limit(cores)
    return [f"Auto ({core_label(limit)})"] + [core_label(count) for count in range(1, limit + 1)]


def workers_to_label(value: int | str, cores: int) -> str:
    if value == AUTO_WORKERS:
        return worker_choices(cores)[0]
    return core_label(max(1, min(int(value), worker_limit(cores))))


def label_to_workers(label: str) -> int | str:
    if label.startswith("Auto"):
        return AUTO_WORKERS
    return int(label.split()[0])


MEMORY_PERCENT_UNIT = "%"
MEMORY_MB_UNIT = "MB"


def memory_fields(settings: ScanSettings) -> tuple[str, str]:
    """The Memory Limit entry and unit for settings: ("4000", "MB") when a limit in MB is set, else ("60", "%")."""
    if settings.max_memory_mb:
        return str(settings.max_memory_mb), MEMORY_MB_UNIT
    return str(settings.max_memory_percent), MEMORY_PERCENT_UNIT


def _whole_number(text: str) -> int | None:
    cleaned = text.strip().replace(",", "").replace("_", "").rstrip("%").strip()
    if cleaned.upper().endswith("MB"):
        cleaned = cleaned[:-2].strip()
    return int(cleaned) if cleaned.isdigit() else None


def parse_memory_limit(text: str, unit: str, kept_percent: int) -> tuple[int, int]:
    """
    The Memory Limit entry as (max_memory_percent, max_memory_mb). In %, a whole number from 1 to 100
    (MB 0); in MB, a whole number of at least MIN_MEMORY_MB, and the percent is the one kept from the
    loaded settings. Anything else raises a ValueError naming the field.
    """
    number = _whole_number(text)
    if unit == MEMORY_MB_UNIT:
        if number is None or number < MIN_MEMORY_MB:
            raise ValueError(f"Memory Limit in MB must be a whole number of at least {MIN_MEMORY_MB} (got {text.strip()!r}).")
        return kept_percent, number
    if number is None or not MIN_MEMORY_PERCENT <= number <= MAX_MEMORY_PERCENT:
        raise ValueError(
            f"Memory Limit in % must be a whole number from {MIN_MEMORY_PERCENT} to {MAX_MEMORY_PERCENT} (got {text.strip()!r})."
        )
    return number, NO_MEMORY_MB


def convert_memory_text(text: str, to_unit: str, total_bytes: int | None) -> str:
    """
    The entry's value in the other unit, so switching between % and MB keeps the same limit: 50% of a
    32000 MB computer becomes 16000 MB and back. Text that is not a number, or an unknown computer size,
    is left as it is.
    """
    number = _whole_number(text)
    if number is None or not total_bytes:
        return text
    total_mb = total_bytes / 1_000_000
    if to_unit == MEMORY_MB_UNIT:
        return str(max(MIN_MEMORY_MB, round(total_mb * min(number, MAX_MEMORY_PERCENT) / 100)))
    return str(max(MIN_MEMORY_PERCENT, min(MAX_MEMORY_PERCENT, round(number * 100 / total_mb))))


def depth_text(value: int | str, current: str = "") -> str:
    """The depth entry for a setting: the number, or for unlimited the number already shown (else the default)."""
    if value == UNLIMITED_DEPTH:
        return current if _whole_number(current) is not None else str(DEFAULT_ARCHIVE_DEPTH)
    return str(value)


def parse_depth_fields(text: str, unlimited: bool) -> int | str:
    """Unpack Nested Archives Down To: Unlimited ticked, or a whole number from 1 to MAX_ARCHIVE_DEPTH layers."""
    if unlimited:
        return UNLIMITED_DEPTH
    number = _whole_number(text)
    if number is None or not 1 <= number <= MAX_ARCHIVE_DEPTH:
        raise ValueError(
            f"Unpack Nested Archives Down To must be a whole number from 1 to {MAX_ARCHIVE_DEPTH} layers, "
            f"or tick Unlimited (got {text.strip()!r})."
        )
    return number


def make_gui_state() -> GuiState:
    cpu_cores = detect_cpu_cores()
    settings = settings_for_profile(DEFAULT_PROFILE)
    preferences = storage.load_preferences()
    remembered_settings = storage.load_last_settings()
    active_settings = remembered_settings or settings
    state = GuiState(
        selected_folder=tk.StringVar(value=""),
        profile_var=tk.StringVar(value=active_settings.profile),
        output_dir_var=tk.StringVar(value=active_settings.output_dir_name or EXPORTS_DIRNAME),
        max_file_mb_var=tk.StringVar(value=bytes_to_mb_text(active_settings.max_file_bytes)),
        max_total_mb_var=tk.StringVar(value=bytes_to_mb_text(active_settings.max_total_bytes)),
        max_chars_var=tk.StringVar(value=str(active_settings.max_context_chars)),
        memory_value_var=tk.StringVar(value=memory_fields(active_settings)[0]),
        memory_unit_var=tk.StringVar(value=memory_fields(active_settings)[1]),
        skipped_limit_var=tk.StringVar(value=str(active_settings.skipped_details_limit)),
        workers_var=tk.StringVar(value=workers_to_label(active_settings.workers, cpu_cores)),
        include_zip_var=make_bool_var(active_settings.include_snapshot_zip),
        redact_var=make_bool_var(active_settings.redact_sensitive_lines),
        include_hashes_var=make_bool_var(active_settings.include_hashes),
        include_line_counts_var=make_bool_var(active_settings.include_line_counts),
        include_tree_var=make_bool_var(active_settings.include_folder_tree),
        include_index_var=make_bool_var(active_settings.include_file_index),
        include_contents_var=make_bool_var(active_settings.include_file_contents),
        include_skipped_details_var=make_bool_var(active_settings.include_skipped_details),
        include_toc_var=make_bool_var(active_settings.include_table_of_contents),
        include_settings_var=make_bool_var(active_settings.include_export_settings),
        include_types_var=make_bool_var(active_settings.include_type_summary),
        include_largest_var=make_bool_var(active_settings.include_largest_files),
        include_export_summary_var=make_bool_var(active_settings.include_export_summary),
        include_completeness_var=make_bool_var(active_settings.include_completeness_check),
        include_skip_summary_var=make_bool_var(active_settings.include_skip_summary),
        write_manifest_var=make_bool_var(active_settings.write_manifest),
        write_summary_var=make_bool_var(active_settings.write_summary_file),
        scan_archives_var=make_bool_var(active_settings.scan_archives),
        archive_depth_var=tk.StringVar(value=depth_text(active_settings.archive_depth)),
        archive_unlimited_var=make_bool_var(active_settings.archive_depth == UNLIMITED_DEPTH),
        include_git_state_var=make_bool_var(active_settings.include_git_state),
        timestamped_folder_var=make_bool_var(active_settings.timestamped_export_folder),
        open_after_build_var=tk.BooleanVar(value=preferences.open_after_build),
        expert_mode_var=tk.BooleanVar(value=preferences.expert_mode),
        extensions_var=tk.StringVar(value=names_to_text(active_settings.include_extensions)),
        exclude_dirs_var=tk.StringVar(value=names_to_text(active_settings.exclude_dirs)),
        exclude_files_var=tk.StringVar(value=names_to_text(active_settings.exclude_files)),
        exclude_suffixes_var=tk.StringVar(value=names_to_text(active_settings.exclude_suffixes)),
        require_complete_var=make_bool_var(active_settings.require_complete_source),
        git_limit_var=tk.StringVar(value=str(active_settings.git_state_commit_limit)),
        custom_profile_var=tk.StringVar(value=""),
        profile_folder_var=tk.BooleanVar(value=True),
        status_text=tk.StringVar(value="Select a project folder."),
        cpu_cores=cpu_cores,
        section_vars={
            key: tk.BooleanVar(value=key not in {current_section_key(name) for name in preferences.hidden_sections})
            for key, _tab, _label in SECTIONS
        },
    )
    state.memory_percent_kept = active_settings.max_memory_percent
    state.jobs = JobRunner()
    wire_preference_autosave(state)
    return state


def apply_settings_to_state(state: GuiState, settings: ScanSettings) -> None:
    state.output_dir_var.set(settings.output_dir_name or EXPORTS_DIRNAME)
    state.max_file_mb_var.set(bytes_to_mb_text(settings.max_file_bytes))
    state.max_total_mb_var.set(bytes_to_mb_text(settings.max_total_bytes))
    state.max_chars_var.set(str(settings.max_context_chars))
    state.memory_percent_kept = settings.max_memory_percent
    value, unit = memory_fields(settings)
    state.memory_unit_var.set(unit)
    state.memory_value_var.set(value)
    state.skipped_limit_var.set(str(settings.skipped_details_limit))
    state.workers_var.set(workers_to_label(settings.workers, state.cpu_cores))
    state.include_zip_var.set(settings.include_snapshot_zip)
    state.redact_var.set(settings.redact_sensitive_lines)
    state.include_hashes_var.set(settings.include_hashes)
    state.include_line_counts_var.set(settings.include_line_counts)
    state.include_tree_var.set(settings.include_folder_tree)
    state.include_index_var.set(settings.include_file_index)
    state.include_contents_var.set(settings.include_file_contents)
    state.include_skipped_details_var.set(settings.include_skipped_details)
    state.include_toc_var.set(settings.include_table_of_contents)
    state.include_settings_var.set(settings.include_export_settings)
    state.include_types_var.set(settings.include_type_summary)
    state.include_largest_var.set(settings.include_largest_files)
    for variable, name in EXPERT_OUTPUT_VARS:
        getattr(state, variable).set(getattr(settings, name))
    state.require_complete_var.set(settings.require_complete_source)
    state.git_limit_var.set(str(settings.git_state_commit_limit))
    state.scan_archives_var.set(settings.scan_archives)
    state.archive_depth_var.set(depth_text(settings.archive_depth, state.archive_depth_var.get()))
    state.archive_unlimited_var.set(settings.archive_depth == UNLIMITED_DEPTH)
    state.include_git_state_var.set(settings.include_git_state)
    state.timestamped_folder_var.set(settings.timestamped_export_folder)
    apply_advanced_filters(state, settings)


def apply_advanced_filters(state: GuiState, settings: ScanSettings) -> None:
    """Show the four Advanced Filters of settings in their controls, and nothing else."""
    state.extensions_var.set(names_to_text(settings.include_extensions))
    state.exclude_dirs_var.set(names_to_text(settings.exclude_dirs))
    state.exclude_files_var.set(names_to_text(settings.exclude_files))
    state.exclude_suffixes_var.set(names_to_text(settings.exclude_suffixes))


def expert_outputs_differ(state: GuiState) -> bool:
    """True when an expert-only output switch is not the selected profile's default (all of them are on by default)."""
    try:
        defaults = settings_for_profile(state.profile_var.get())
    except ValueError:
        return True
    return any(getattr(state, variable).get() != getattr(defaults, name) for variable, name in EXPERT_OUTPUT_VARS)


def advanced_filters_differ(state: GuiState) -> bool:
    """
    True when the four Advanced Filters are not the defaults of the selected profile.
    Text that cannot be read as filters (a path in a folder name) counts as different, because
    it is not the default.
    """
    try:
        defaults = settings_for_profile(state.profile_var.get())
        shown = (
            parse_names(state.extensions_var.get(), "Included extensions", "extension"),
            parse_names(state.exclude_dirs_var.get(), "Excluded folders", "name"),
            parse_names(state.exclude_files_var.get(), "Excluded files", "name"),
            parse_names(state.exclude_suffixes_var.get(), "Excluded suffixes", "extension"),
        )
    except ValueError:
        return True
    return shown != (defaults.include_extensions, defaults.exclude_dirs, defaults.exclude_files, defaults.exclude_suffixes)


def reset_advanced_filters(state: GuiState) -> str:
    """Put the four Advanced Filters back to the selected profile's defaults, change nothing else, and return the profile's name."""
    profile = state.profile_var.get()
    apply_advanced_filters(state, settings_for_profile(profile))
    return profile


def apply_profile_defaults(state: GuiState) -> None:
    settings = settings_for_profile(state.profile_var.get())
    apply_settings_to_state(state, settings)


def apply_custom_profile_to_state(state: GuiState, settings: ScanSettings) -> None:
    state.profile_var.set(settings.profile)
    apply_settings_to_state(state, settings)


def parse_mb_to_bytes(value: str, label: str) -> int:
    try:
        parsed = float(value)
    except ValueError:
        raise ValueError(f"{label} must be numeric.")
    if parsed != parsed or parsed in (float("inf"), float("-inf")):
        raise ValueError(f"{label} must be a finite number.")
    try:
        # round, not int: 0.489 * 1_000_000 is 488999.99999999994, which int() would cut to 488999.
        result = round(parsed * 1_000_000)
    except (ValueError, OverflowError):
        raise ValueError(f"{label} must be numeric.")
    if result <= 0:
        raise ValueError(f"{label} must be greater than zero.")
    return result


def parse_context_chars(value: str) -> int:
    """The Max Characters field: blank or 0 means no limit; anything else must be a whole number of at least MIN_CONTEXT_CHARS."""
    text = value.strip().replace(",", "").replace("_", "")
    if not text:
        return NO_CONTEXT_LIMIT
    try:
        number = int(text)
    except ValueError:
        raise ValueError("Max Characters per Context File must be a whole number (0 for no limit).") from None
    if number != NO_CONTEXT_LIMIT and number < MIN_CONTEXT_CHARS:
        raise ValueError(f"Max Characters per Context File must be 0 (no limit) or at least {MIN_CONTEXT_CHARS:,} (got {number:,}).")
    return number


def parse_nonnegative_int(value: str, label: str) -> int:
    try:
        return max(0, int(value))
    except ValueError:
        raise ValueError(f"{label} must be a whole number.")


def build_settings_from_state(state: GuiState) -> ScanSettings:
    """
    Every ScanSettings field comes from a control, so this builds the settings from the window
    alone and a saved profile or last-used settings file restores everything.
    """
    extensions = parse_names(state.extensions_var.get(), "Included extensions", "extension")
    if not extensions:
        raise ValueError("Included extensions cannot be empty: nothing would be exported.")
    memory_percent, memory_mb = parse_memory_limit(
        state.memory_value_var.get(), state.memory_unit_var.get(), state.memory_percent_kept,
    )
    return ScanSettings(
        profile=state.profile_var.get(),
        output_dir_name=state.output_dir_var.get().strip() or EXPORTS_DIRNAME,
        include_extensions=extensions,
        exclude_dirs=parse_names(state.exclude_dirs_var.get(), "Excluded folders", "name"),
        exclude_files=parse_names(state.exclude_files_var.get(), "Excluded files", "name"),
        exclude_suffixes=parse_names(state.exclude_suffixes_var.get(), "Excluded suffixes", "extension"),
        max_file_bytes=parse_mb_to_bytes(state.max_file_mb_var.get(), "Max File MB"),
        max_total_bytes=parse_mb_to_bytes(state.max_total_mb_var.get(), "Max Total MB"),
        include_snapshot_zip=state.include_zip_var.get(),
        redact_sensitive_lines=state.redact_var.get(),
        include_hashes=state.include_hashes_var.get(),
        include_line_counts=state.include_line_counts_var.get(),
        include_folder_tree=state.include_tree_var.get(),
        include_file_index=state.include_index_var.get(),
        include_file_contents=state.include_contents_var.get(),
        include_skipped_details=state.include_skipped_details_var.get(),
        include_table_of_contents=state.include_toc_var.get(),
        include_export_settings=state.include_settings_var.get(),
        include_type_summary=state.include_types_var.get(),
        include_largest_files=state.include_largest_var.get(),
        **{name: getattr(state, variable).get() for variable, name in EXPERT_OUTPUT_VARS},
        timestamped_export_folder=state.timestamped_folder_var.get(),
        skipped_details_limit=parse_nonnegative_int(state.skipped_limit_var.get(), "Skipped Details Limit"),
        require_complete_source=state.require_complete_var.get(),
        scan_archives=state.scan_archives_var.get(),
        archive_depth=parse_depth_fields(state.archive_depth_var.get(), state.archive_unlimited_var.get()),
        include_git_state=state.include_git_state_var.get(),
        git_state_commit_limit=parse_nonnegative_int(state.git_limit_var.get(), "Git History Limit"),
        workers=label_to_workers(state.workers_var.get()),
        max_context_chars=parse_context_chars(state.max_chars_var.get()),
        max_memory_percent=memory_percent,
        max_memory_mb=memory_mb,
    )


def current_profile_window(state: GuiState, include_folder: bool) -> storage.ProfileWindow:
    """The window half of a profile as the window is now: preferences, and optionally the folder."""
    folder = state.selected_folder.get().strip() if include_folder else ""
    return storage.ProfileWindow(current_preferences(state), folder)


def apply_profile_window(state: GuiState, window: storage.ProfileWindow) -> list[str]:
    """
    Apply a profile's window half. Returns notes for the person loading it: a stored project
    folder that does not exist on this computer is skipped and reported, never half-applied.
    """
    notes: list[str] = []
    state.open_after_build_var.set(window.preferences.open_after_build)
    state.expert_mode_var.set(window.preferences.expert_mode)
    hidden = {current_section_key(key) for key in window.preferences.hidden_sections}
    for key, variable in state.section_vars.items():
        variable.set(key not in hidden)
    if window.project_folder:
        if Path(window.project_folder).is_dir():
            state.selected_folder.set(window.project_folder)
        else:
            notes.append(f"The stored project folder was not found on this computer, so it was left alone: {window.project_folder}")
    return notes
