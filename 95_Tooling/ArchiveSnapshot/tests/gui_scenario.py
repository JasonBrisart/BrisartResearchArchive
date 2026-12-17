"""
File: tests/gui_scenario.py

Purpose
-------
Drive the real ui/ modules against tests/fake_tk.py: build the whole window, press its buttons, and check
  what the program does. It is a script, not a test module: tests/test_gui.py starts it in its own process
  so the stand-in tkinter never leaks into other tests, and fails if it does not print OK.

Communication / relationships
-----------------------------
Imports tests/fake_tk.py and tests/support.py, then ui/app.py and the engine. Started by tests/test_gui.py
  with ARCHIVE_SNAPSHOT_STATE_DIR set to a temporary folder. Exit status 0 and the last line OK mean every
  check passed.

Settings / parameters
---------------------
Takes no arguments. ARCHIVE_SNAPSHOT_STATE_DIR is used if set (tests/test_gui.py sets it) and otherwise
  points at a fresh temporary folder. Slow engine calls are replaced where a scenario needs to hold work open.

Edge cases
----------
Covers a snapshot started from the window, a second task refused while one runs, invalid and valid
  settings, the verify and check buttons, daily mode (start, record, not repeated, failure and retry delay),
  an engine failure, the Compare tab with too few snapshots, and the About tab's wrapping.

Known limitations
-----------------
Runs on a recorder, not on real Tk; it cannot catch layout or focus problems.

Examples
--------
    python tests/gui_scenario.py
"""

import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

os.environ.setdefault("ARCHIVE_SNAPSHOT_STATE_DIR", tempfile.mkdtemp(prefix="as-gui-state-"))

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import fake_tk  # noqa: E402

fake_tk.install()

from engine.app_info import APP_NAME, APP_VERSION  # noqa: E402
from engine.snapshot_index import discover_snapshots  # noqa: E402
from ui import app as app_module  # noqa: E402
from ui import about_tab, path_actions, settings_tab, snapshot_tab  # noqa: E402
from ui.app_settings import app_settings_path, daily_state_path, load_app_settings  # noqa: E402

CHECKS = []


def check(condition, label):
    CHECKS.append(label)
    if not condition:
        print(f"FAILED: {label}")
        raise SystemExit(1)


def pump(app, until, timeout=15.0):
    deadline = time.time() + timeout
    while not until() and time.time() < deadline:
        app.window.run_pending()
        time.sleep(0.01)
    return until()


def last_message():
    return fake_tk.MESSAGES[-1] if fake_tk.MESSAGES else None


def main():
    work = Path(tempfile.mkdtemp())
    project = work / "proj"
    (project / "docs").mkdir(parents=True)
    (project / "a.txt").write_text("hello")
    (project / "docs" / "b.txt").write_text("world")

    app = app_module.ArchiveSnapshotApp()
    notebook = [w for w in fake_tk.REGISTRY if w.kind == "Notebook"][0]
    check(notebook.tabs == ["Calendar", "Create Snapshot", "Compare", "Verify", "Settings", "About"], "six tabs in order")
    check(app.window.title_text == f"{APP_NAME} v{APP_VERSION}", "window title shows the version")
    check(not app.busy, "starts idle")

    # --- a snapshot from the window --------------------------------------------------------
    app.selected_folder.set(str(project))
    button = app.snapshot_tab.create_button
    button.invoke()
    check(app.busy and button.options.get("state") == "disabled", "button disabled while the snapshot runs")
    check(app.status.get().startswith("Creating archive snapshot"), "status says a snapshot is running")
    check(pump(app, lambda: not app.busy), "the snapshot finishes")
    check(button.options.get("state") == "normal", "button enabled again")
    check(len(discover_snapshots(project)) == 1, "one snapshot exists")
    kind, title, text = last_message()
    check((kind, title) == ("info", "Snapshot Complete") and "Included files: 2" in text, "completion message")
    check(app.status.get().startswith("Snapshot complete:"), "status shows completion")
    check(load_app_settings().selected_archive_folder == str(project), "settings were saved to the state folder")
    check(app_settings_path().parent == Path(os.environ["ARCHIVE_SNAPSHOT_STATE_DIR"]).resolve(), "state folder is the chosen one")

    # --- a second task is refused while one runs --------------------------------------------
    gate = threading.Event()
    real_create = snapshot_tab.create_snapshot
    started = []

    def slow_create(folder, settings=None, progress=None):
        started.append(folder)
        progress("holding")
        gate.wait(10)
        return real_create(folder, settings=settings, progress=progress)

    snapshot_tab.create_snapshot = slow_create
    try:
        time.sleep(1.1)
        app.snapshot_tab.create_snapshot_from_gui()
        check(app.busy, "slow snapshot is running")
        pump(app, lambda: "holding" in app.status.get(), 5)
        check("holding" in app.status.get(), "progress text reaches the status bar")
        app.snapshot_tab.create_snapshot_from_gui()
        check("still running" in app.status.get(), "a second request is refused with a message")
        check(len(started) == 1, "only one snapshot was started")
        for tab_button in (app.verification_tab.verify_button, app.verification_tab.check_button):
            tab_button.invoke()
        check(len(started) == 1 and app.busy, "verify buttons do not start a second task")
        gate.set()
        check(pump(app, lambda: not app.busy), "the held snapshot finishes")
        check(len(discover_snapshots(project)) == 2, "two snapshots exist")
    finally:
        snapshot_tab.create_snapshot = real_create
        gate.set()

    # --- engine failure ---------------------------------------------------------------------
    def failing_create(folder, settings=None, progress=None):
        raise OSError("disk full")

    snapshot_tab.create_snapshot = failing_create
    try:
        app.snapshot_tab.create_snapshot_from_gui()
        check(pump(app, lambda: not app.busy), "a failing snapshot ends")
        kind, title, text = last_message()
        check((kind, title) == ("error", "Snapshot Failed") and "disk full" in text, "failure is shown")
        check(app.status.get() == "Snapshot failed: disk full", "failure in the status bar")
        check(app.snapshot_tab.create_button.options.get("state") == "normal", "button usable after failure")
    finally:
        snapshot_tab.create_snapshot = real_create

    # --- invalid settings -------------------------------------------------------------------
    before = len(discover_snapshots(project))
    for value, fragment in (("abc", "must be a number"), ("-1", "greater than zero"), ("0", "greater than zero"), ("nan", "finite")):
        app.max_file_mb.set(value)
        app.snapshot_tab.create_snapshot_from_gui()
        kind, title, text = last_message()
        check((kind, title) == ("error", "Invalid Setting") and fragment in text and "Max File MB" in text, f"max file MB {value!r} refused")
    app.max_file_mb.set("2000")
    check(len(discover_snapshots(project)) == before and not app.busy, "no snapshot started for invalid settings")

    app.selected_folder.set("")
    app.snapshot_tab.create_snapshot_from_gui()
    check(last_message()[1] == "Missing Folder", "missing folder refused")
    app.selected_folder.set(str(project))

    # --- saving settings ----------------------------------------------------------------------
    path = app_settings_path()
    path.unlink()
    app.daily_hour.set("25")
    app.settings_tab.save_settings_from_gui()
    check(last_message()[1] == "Invalid Setting" and "Run hour" in last_message()[2], "hour 25 refused")
    check(not path.exists(), "nothing saved for an invalid hour")
    app.daily_hour.set("3")
    app.daily_minute.set("15")
    app.settings_tab.save_settings_from_gui()
    check(last_message()[1] == "Settings Saved", "valid settings saved")
    saved = load_app_settings()
    check((saved.daily_run_hour, saved.daily_run_minute) == (3, 15), "saved time read back")
    app.daily_hour.set("0")
    app.daily_minute.set("0")

    # --- verify and check buttons -----------------------------------------------------------------
    app.verification_tab.verify_button.invoke()
    check(pump(app, lambda: not app.busy), "verify finishes")
    check("Archive Snapshot Verification Report" in app.verification_tab.verify_text.content, "verify report shown")
    app.verification_tab.check_button.invoke()
    check(pump(app, lambda: not app.busy), "check finishes")
    check("Archive Snapshot Integrity Check" in app.verification_tab.verify_text.content and "OK" in app.verification_tab.verify_text.content, "integrity report shown")
    check(app.verification_tab.verify_button.options.get("state") == "normal", "verify buttons enabled again")

    # --- compare tab ------------------------------------------------------------------------------
    app.comparison_tab.compare_latest_two()
    check("Archive Snapshot Change Report" in app.comparison_tab.compare_text.content, "compare shows a report")
    empty = work / "empty"
    empty.mkdir()
    app.selected_folder.set(str(empty))
    app.comparison_tab.compare_latest_two()
    check(last_message()[1] == "Not Enough Snapshots", "compare needs two snapshots")
    app.verification_tab.verify_latest_snapshot()
    check(last_message()[1] == "No Snapshots", "verify with no snapshots says so")
    app.selected_folder.set(str(project))

    # --- daily mode ---------------------------------------------------------------------------------
    app.daily_enabled.set(True)
    count = len(discover_snapshots(project))
    time.sleep(1.1)
    app.settings_tab.daily_check_loop()
    check(app.busy, "daily mode started a snapshot")
    check(pump(app, lambda: not app.busy), "the daily snapshot finishes")
    check(len(discover_snapshots(project)) == count + 1, "daily mode made one snapshot")
    check(app.status.get().startswith("Daily archive snapshot created for"), "daily success in the status bar")
    check(not any(m[1] == "Snapshot Complete" for m in fake_tk.MESSAGES[-2:]), "daily mode shows no pop-up")
    state = json.loads(daily_state_path().read_text(encoding="utf-8"))
    check(str(project) in state["last_run_by_folder"], "success recorded for this folder")
    app.settings_tab.daily_check_loop()
    check(not app.busy and len(discover_snapshots(project)) == count + 1, "not repeated the same day")

    other = work / "other"
    other.mkdir()
    (other / "x.txt").write_text("x")
    app.selected_folder.set(str(other))
    app.settings_tab.daily_check_loop()
    check(pump(app, lambda: not app.busy), "another folder is not blocked by this folder's run")
    check(len(discover_snapshots(other)) == 1, "daily mode runs per folder")

    other2 = work / "other2"
    other2.mkdir()
    app.selected_folder.set(str(other2))
    snapshot_tab.create_snapshot = failing_create
    try:
        app.settings_tab.daily_check_loop()
        check(pump(app, lambda: not app.busy), "a failing daily snapshot ends")
        check("failed" in app.status.get() and "retried in an hour" in app.status.get(), "daily failure says it will retry later")
        calls = []

        def counting(folder, settings=None, progress=None):
            calls.append(folder)
            return real_create(folder, settings=settings, progress=progress)

        snapshot_tab.create_snapshot = counting
        app.settings_tab.daily_check_loop()
        check(not app.busy and calls == [], "a failed folder is not retried at once")
    finally:
        snapshot_tab.create_snapshot = real_create

    app.daily_enabled.set(False)
    app.daily_hour.set("99")
    app.settings_tab.daily_check_loop()
    check(not app.busy, "disabled daily mode does nothing")
    app.daily_enabled.set(True)
    app.settings_tab.daily_check_loop()
    check("time is invalid" in app.status.get(), "daily mode reports an invalid time")
    app.daily_enabled.set(False)

    # --- the loop keeps itself scheduled ----------------------------------------------------------------
    app.window.queue.clear()
    app.settings_tab.daily_check_loop()
    check(len(app.window.queue) == 1, "the daily check schedules itself again")

    # --- small pure helpers --------------------------------------------------------------------------------
    check(about_tab.wrap_width(1000) == 956 and about_tab.wrap_width(100) == 200, "about text wrap width")
    label = [w for w in fake_tk.REGISTRY if w.kind == "Label" and "Architecture" in str(w.options.get("text", ""))][0]
    label.fire("<Configure>", width=600)
    check(label.options["wraplength"] == 556, "about label re-wraps when resized")
    check(path_actions.open_command(Path("/x y"), "darwin") in (["open", "/x y"], None), "macOS opener")
    check(path_actions.open_command(Path("/x y"), "linux") in (["xdg-open", "/x y"], None), "Linux opener")
    opened = []
    real_open_path = path_actions.open_path
    path_actions.open_path = opened.append
    try:
        path_actions.PathActions(app).open_project_context_inbox()
    finally:
        path_actions.open_path = real_open_path
    inbox = other2 / "SNAPSHOT_ACTIVE" / "PROJECT_CONTEXT_HELPER"
    check(inbox.is_dir() and opened == [inbox], "inbox created for the selected folder and opened")
    if not hasattr(os, "startfile"):
        real_popen = path_actions.subprocess.Popen
        started_commands = []

        def no_opener(command, **kwargs):
            started_commands.append(command)
            raise FileNotFoundError(command[0])

        path_actions.subprocess.Popen = no_opener
        try:
            path_actions.open_path(Path("/some folder/x y"))
        finally:
            path_actions.subprocess.Popen = real_popen
        check(started_commands and started_commands[0][1] == "/some folder/x y", "the path is one argument, not split")
        check(last_message() == ("info", "Path", "/some folder/x y"), "with no opener installed the path is shown instead")

    print(f"OK {len(CHECKS)} checks")


if __name__ == "__main__":
    main()
