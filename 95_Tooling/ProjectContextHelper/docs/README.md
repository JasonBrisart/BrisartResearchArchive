# Project Context Helper

Project Context Helper is a Brisart Research Archive tool that packages a project folder into a readable context file, a machine-readable manifest, a summary, a settings record, and an optional ZIP of the included source files. It is pure Python with no third-party packages, never connects to the network, and runs from the command line or a desktop window, so it suits offline and air-gapped machines.

## Before you share an export

- **The ZIP is not redacted.** Redaction only affects the rendered text. ZIP members and hashes are the original bytes.
- **Completeness is scoped.** PASS means every *eligible* file (matching extension, not excluded) was captured. It does not mean every file in the folder was preserved, or that the program works.
- **An export is not an atomic snapshot.** Each file is read once, so its hash, text, and ZIP copy always agree, but different files are read at slightly different moments.

## Requirements

- Python 3 with the standard library. tkinter and a display are needed only for the desktop window; command-line exports never load tkinter.
- Read access to the project, and write access to it (exports go inside it) and to the application folder (or `PCH_STATE_DIR`) for remembered settings and history.

## Quick start

Run from the folder containing `run.py`:

```bash
python run.py                                   # open the desktop window
python run.py "/path/to/project"                # export with the archive profile
python run.py "/path/to/project" --no-zip       # export without the ZIP
python run.py "/path/to/project" --workers 4 --progress
python run.py "/path/to/project" --max-context-chars 500000   # split the context file
python run.py "/path/to/project" --every-hours 6              # export again every 6 hours until Ctrl+C
python run.py --show-log 20                                   # the last 20 activity log lines, newest first
python run.py --help
```

## Output

```text
<project>/PROJECT_CONTEXT_EXPORTS/project_context_YYYYMMDD_HHMMSS/
|-- PROJECT_CONTEXT.md            readable context, optionally with file contents
|-- PROJECT_CONTEXT_2.md ...      only with a character limit: the rest of the context, in order
|-- PROJECT_MANIFEST.json         settings, every included and skipped file, completeness, Git, memory
|-- PROJECT_SUMMARY.txt           short overview
|-- PROJECT_CONTEXT_SETTINGS.json the settings used
`-- PROJECT_SNAPSHOT.zip          optional: the four files above plus project_files/... (each file keeps its original modification time)
```

Each export is assembled in a hidden `.pch-build-*` folder and moved into place only when finished, so a failed or cancelled export leaves nothing half-written. A second export in the same second gets a `_2` suffix. `--flat-output` writes straight into the output folder, overwriting the previous files. The output folder must be inside the project, and what the tool wrote there is always left out of later exports (project files you keep in a folder of the same name are exported).

### Sections of PROJECT_CONTEXT.md

In this order, each only when its switch is on:

| Section | Switch (window / command line) | standard | archive |
|---|---|---|---|
| Table of Contents | Overview / `--toc` | off | on |
| Export Summary | More Output Sections (Expert Mode) / `--export-summary` | on | on |
| Export Settings | Overview / `--export-settings` | off | on |
| Git State | Extras → Include Git State / `--git-state` | off | off |
| Source Completeness Check | More Output Sections / `--completeness-check` | on | on |
| Skip Reason Summary | More Output Sections / `--skip-summary` | on | on |
| Skipped File Details | Listings / `--no-skipped-details` | off | on |
| File Type Summary | Overview / `--type-summary` | on | on |
| Largest Files | Overview / `--largest-files` | off | on |
| Folder Tree | Listings / `--no-tree` | on | on |
| File Index | Listings / `--no-index` | on | on |
| Included File Contents | File Contents / `--no-contents` | off | on |
| Archive Contents | File Contents → Scan Inside Archives / `--scan-archives` | off | off |

Under Scan Inside Archives, **Unpack Nested Archives Down To** takes a number of layers (1 to 99, default 10) or, with **Unlimited** ticked, opens every layer (`--archive-depth N|unlimited`). The number is greyed out while Unlimited is ticked and keeps its value for when you untick it; both are greyed out while Scan Inside Archives is off.

`PROJECT_MANIFEST.json` and `PROJECT_SUMMARY.txt` can be turned off under More Output Sections (`--no-manifest`, `--no-summary-file`); the settings file is always written. Hiding the Source Completeness Check section does not turn the check off: with **Stop the export if an eligible file cannot be captured** on, a missing file still stops the export.

### Character limit

**Max Characters per Context File** (Options → Export Settings, `--max-context-chars N`) caps each context file. 0 (the default) writes one file. Any other value must be at least 10,000: when a file reaches the limit, the context continues in `PROJECT_CONTEXT_2.md`, then `_3.md`, and so on. Files are split only between sections, embedded files, and archive entries, or at a line break inside one file that is longer than the limit, so no line is cut in half. Characters are counted as they are on disk (a Windows line break counts as two). Every part goes into the ZIP, the manifest lists each part with its character count, and the summary and Build Complete message name them.

### Memory limit

An export plans to stay within a memory limit you type under **Options → Export Settings → Memory Limit**: a number with **% of memory** (1 to 100, default 60) or **MB** (at least 64; 1 MB = 1,000,000 bytes) selected. Switching between the two shows the same limit in the other unit (50% of a 32,000 MB computer becomes 16000 MB). On the command line use `--max-memory-percent N` or `--max-memory-mb MB` (not both); a percent flag clears an MB limit from remembered settings or a profile. An MB limit is never more than the computer has. Before it starts, the export cuts capture threads until their file buffers fit and caps the ZIP writer's buffered data (8 MB to 256 MB). During the export it checks its own use; if it goes over, it frees memory and slows to one thread, and only if it is still over does it stop with **Memory limit reached** and publish nothing. The highest use seen is in the Build Complete message, the summary, and the command line (each a `Memory:` line, for example `peak 41 MB of a 20333 MB limit (60% of 33889 MB)`), the manifest (`memory`), and the activity log.

A typical export uses well under 100 MB: 70 MB peak was measured for a 5,000-file, 34 MB project. The most an export can plan for is about four buffers of Max File MB per thread plus the ZIP buffer, so 32 threads at 2 MB come to roughly 500 MB before the limit cuts the thread count. Python cannot hard-cap its own memory, so between two checks an export can briefly go over by one batch of files or one ZIP block. When the computer's memory size cannot be read, a percent limit is not applied (an MB limit still is), and the export says so. When this process's own use cannot be read, the export sizes its threads and ZIP buffer but cannot check during the run, and says *could not be measured* rather than showing a peak of 0 MB.

## Automatic exports and the activity log

**Extras → Automatic Exports** exports one project folder again every few hours while the window is open: tick **Export Automatically**, enter **Every (hours)** (0.25 to 720, decimals allowed, so 0.5 is every half hour and 24 is daily), choose the folder (a full path; **Use Build Tab Folder** copies the Build tab's), and click **Save Automatic Exports**. The first export runs within a minute; **Run Automatic Export Now** starts one at once. Each export uses the settings the window shows when it starts, is a new timestamped folder, appears under Exports, and reports in the status bar only (no dialogs). An export due while another is running waits for the next check.

For exports with the window closed, run the command line in a terminal you leave open, or from the operating system's scheduler (Task Scheduler on Windows, cron or a systemd timer elsewhere):

```bash
python run.py "/path/to/project" --every-hours 6                 # until Ctrl+C
python run.py "/path/to/project" --every-hours 1 --max-runs 24   # stop after 24 exports
```

A run that stops or fails is printed and logged, and the loop goes on. Automatic exports never delete older exports; remove those you no longer need yourself.

The **activity log** (`pch_activity.log` beside the remembered settings) has one line per export started, finished, stopped, cancelled, or failed, from the window, an automatic export, or the command line, with the file count, bytes, parts, seconds, and memory peak, plus a line for each change to automatic exports. Each line starts with the local time, AM or PM, and the time zone's letters, for example `2026-12-19 10:53:34 PM EST  EXPORT_DONE  ...`. Windows names zones in words, so their initials are used (Eastern Standard Time is EST, Central Daylight Time CDT). Read it under **Extras → Activity Log** or with `python run.py --show-log [N]`; both show the newest line first. The file itself is written oldest first, one line appended at a time, and lines written by v4.8.0 keep their `-0500`-style offset. At 1 MB it is renamed to `pch_activity.log.1` and a new one starts. It holds folder paths of this computer, never file contents.

## Profiles

| | standard | archive (default) |
|---|---|---|
| Max file / total size | 350000 / 5000000 bytes | 2000000 / 100000000 bytes |
| Hashes, line counts, file contents, skipped details | off | on |
| Required completeness (stop if an eligible file is missing) | off | on |
| ZIP, redaction, folder tree, file index | on | on |
| Git State | off | off |
| CPU cores (`workers`) | auto | auto |
| Brisart Custom Code language files (`.bcc`, `.bccdoc`, `.bccv`, `.bccpkg`) | on | on |
| BCC recorded files (`.args`, `.exit`, `.expected`, `.input`, `.seal`, `.sha256`) | off | on |
| BCC test results (`.out`, `.err`, read from `build/` in a BCC repository) | off | on |
| Windows programs (`.exe`) | off | on |

Command-line limits are bytes. The window uses decimal MB (1 MB = 1000000 bytes).

A binary file (a NUL byte, or mostly bytes that are not UTF-8, in its first 8 KB), such as an `.exe`, is exported byte for byte in the ZIP with its hash and size in the manifest (`"binary": true`, no line count), and `PROJECT_CONTEXT.md` lists it under Included File Contents as *Binary file, N bytes; its contents are not shown*, never as garbled text. Like any file, a program larger than Max File MB is skipped as too large, which stops an archive-profile export; raise Max File MB, or remove `.exe` from Included extensions (Expert Mode) if you do not want programs in the export. Intentional exclusions, other extensions, and symlinks (never followed) do not fail completeness.

### CPU cores

`auto` (the default) uses one thread per logical CPU core the system reports, up to 32, both to read and hash files and to compress the ZIP. An explicit count (`--workers 1` to `32`, or **Extras → Performance → CPU Cores**) is limited to the cores the current computer has. The thread count never changes which files are included. Settings files store what was requested. Each export reports what was used, for example `Capture workers: 8 (auto)` or `4 (requested 16, limited to available CPU cores)`, and as `summary.capture_workers` in the manifest.

### Brisart Custom Code

Both profiles export a BCC repository's language files. The archive profile also exports the files BCC records beside its source: what each command test runs (`.args`, `.input`), what it must print and return (`.expected`, `.exit`), and the seed's hash and seal (`seed/bcc.exe.sha256`, `bcc.exe.seal`). They are archive only because names such as `.input` and `.sha256` also turn up in projects that are not BCC. Run the export from the repository root (the folder that contains `seed`).

The archive profile also exports what `bcc verify` wrote, so a failed run can be read from the export: in a BCC repository root (a `cli.bcc` and a `seed` folder), the `.out`, `.err`, `.txt`, and `.bccdoc` files directly in `build/` (each test's `NAME-tests.out`, `command.out` and `command.err`, `studio-launch.txt`, crash reports) and in the newest `build/output/runs/<run>/` folder that `BCC Studio.bat` keeps. They are listed under the folder tree as BCC results.

Since v4.9.0 the archive profile also exports `seed/bcc.exe` (as a binary file: its bytes in the ZIP, a listing in the context file), so check that it fits in Max File MB. Never exported: the rest of `build/` (executables, `build/cache`, older runs), compiled `.bccbin` files, and the folders `bcc` generates beside a repository (`.bcc-runlog`, `.bcc-revisions`, `.bcc-lease`, `.bcc-tmp`). BCC signing keys are `.key` files in a keyring outside the repository and `.key` is an excluded suffix. Settings saved by v4.3.0 or earlier (last-used settings and custom profiles) are upgraded automatically the first time v4.4.0 starts: the Brisart Custom Code names are added once, nothing is removed, and a line on stderr says so. Names you remove afterwards stay removed. v4.5.0 does the same once more for `.out` and `.err`, in archive entries only. v4.9.0 adds `.exe` to archive entries' included extensions and removes `.exe` from every entry's excluded suffixes, once; the one time an upgrade removes a name, because an excluded `.exe` would cancel the new extension.

## Desktop window

- **Build:** choose the project and profile, build, and open the last export. Builds run in the background with progress in the status bar. Closing the window during a build cancels it after asking first.
- **Exports:** the last 50 exports with their project, profile, file count, size, and Git commit. Type in **Filter** to narrow the list. Selecting an export shows its folder, its counts, and which files it holds (every context part, the manifest, the summary, the ZIP). **Open Selected Export Folder** (or a double-click), **Open Context File**, **Copy Folder Path**, **Use This Project Folder** (sets the Build tab's project), **Remove From List** (the folder itself is kept), **Refresh**, and **Clear History**.
- **Options:** **Export Settings** (output folder, size limits, Max Characters per Context File, Memory Limit, and *Stop the export if an eligible file cannot be captured*), the **Included Output Sections** in four groups, and an **Expert Mode** button. Expert Mode is off by default; clicking it shows **More Output Sections** (Export Summary, Source Completeness Check section, Skip Reason Summary, PROJECT_MANIFEST.json, PROJECT_SUMMARY.txt) and the **Advanced Filters**: included extensions and excluded folders, files, and suffixes (comma- or line-separated). **Reset to Default Settings** in that box puts the four lists back to the defaults of the profile selected on the Build tab (after asking) and changes nothing else. Turning Expert Mode off only hides these: they keep applying to builds, and a note beside the button says when they are not the defaults. Every export setting has a control, on Build, Options, or Extras.
- **Extras:** opt-in Git State with its history limit, **Performance** (a CPU Cores selector listing Auto plus only the counts this computer can run, with a core meter and a readout such as *Using 3 of 8 cores*), named custom profiles, and **Automatic Exports** with the **Activity Log**.
- **View:** *What do you want to see?* Unselect any optional section (profile description, list of generated files, option descriptions, Recent Exports, or any Extras section; the Advanced Filters have their own Expert Mode button on the Options tab) to remove it: everything below it moves up to fill the space, and a tab only shows a scrollbar while its content is taller than the window. The mouse wheel scrolls a tab wherever the pointer is inside it; a text box that has more lines than it shows scrolls itself first. If you hide all four Extras sections, the Extras tab itself disappears, and the Exports tab does the same when Recent Exports is hidden; each returns as soon as you show one of its sections. Hiding never changes a setting (a hidden Automatic Exports section keeps running), and the choice is remembered. The window keeps the size you gave it, and every note wraps to the width it is given.
- **About:** attribution.

The window remembers the settings from your last successful build. Picking `standard` or `archive` resets every export setting to that preset, including the Advanced Filters lists and CPU Cores (back to Auto). To restore only the Advanced Filters, use Options → Expert Mode → Reset to Default Settings.

### Custom profiles

A custom profile (Extras tab) saves **everything**: every export setting on all three tabs, the Advanced Filters lists, Open Export Folder After Build, which sections the View tab shows, whether Expert Mode is on, and, if *Include the project folder when saving* is ticked (it is by default), the project folder. Loading a profile sets the whole window, so on a computer several people share, each person can keep a profile and load it instead of changing settings one by one. Untick the folder box for a profile meant to be shared across projects.

- A profile saved by the command line, or by v4.2.0 or earlier, has no window half. Loading it changes the export settings and leaves the View choices, Expert Mode, and Open Export Folder After Build as they are, and says so.
- A stored project folder that does not exist on the computer loading the profile is skipped, with a note.
- Saving over a profile from the command line replaces its settings and keeps the window half the window stored.
- Removing an entry from Excluded files or Excluded folders removes its protection: clearing `.env` from the files list exports it.

## Command-line settings and profiles

```bash
python run.py "/path/to/project" --remember-settings      # store these settings as last-used
python run.py "/path/to/project" --use-last-settings
python run.py "/path/to/project" --save-profile "Review"
python run.py "/path/to/project" --load-profile "Review"
python run.py --list-profiles
python run.py --delete-profile "Review"
python run.py "/path/to/repository" --git-state
python run.py "/path/to/project" --max-memory-percent 40
python run.py "/path/to/project" --max-memory-mb 4000
python run.py "/path/to/project" --scan-archives --archive-depth unlimited
python run.py "/path/to/project" --no-manifest --no-summary-file --no-export-summary
```

Later sources win: preset, then last-used, then named profile, then explicit flags. The command line never loads remembered settings unless asked to. Every successful export, from either interface or an automatic export, is added to Recent Exports and the activity log.

## Remembered state

`app_settings.json`, `last_export_settings.json`, `custom_profiles.json`, `build_history.json`, `automatic_exports.json`, and `pch_activity.log` live in a per-user folder shared with other Brisart Research Archive tools: `%APPDATA%\Brisart Research Archive\Project Context Helper` on Windows, `~/Library/Application Support/Brisart Research Archive/Project Context Helper` on macOS, and `~/.config/Brisart Research Archive/Project Context Helper` (or under `$XDG_CONFIG_HOME`) elsewhere. Set `PCH_STATE_DIR` to use any other folder, for example one beside the program on a USB drive. Releases up to v4.2.0 kept these files beside `run.py`; the first run of a newer release moves them (see below). Writes are atomic and locked, so several windows or processes can save at once. A lock left by a crashed process clears after 30 seconds. An unreadable `custom_profiles.json` is reported and left untouched. Clearing history never deletes export folders. Settings saved by v4.7.0 or earlier gain the credential file names and key-store suffixes added to the default exclusions in v4.8.0 once, the first time v4.8.0 starts; names you remove afterwards stay removed. They load with no character limit, every expert output on, and a 60% memory limit.

## Updates

The program has no built-in updater and makes no network connections. To update, replace the application folder with the new release. Your settings, profiles, and history are not in the application folder, so replacing it never touches them. Replace the folder rather than copying new files over it, so files a release removed do not linger and end up in exports of the tool's own folder. The first run after upgrading from v4.2.0 or earlier moves any state files from beside `run.py` into the per-user folder; if that cannot be done, a warning names both folders and the originals stay put. If a file already exists in the new folder, the older copy is left alone for you to delete.

## Tests

```bash
python -m unittest discover -s tests -v
```

| File | Covers |
|---|---|
| `test_export.py` | The engine end to end (outputs, hash agreement, a whole BCC repository exported by each profile, thread-count parity, worker resolution, cleanup, output safety, redaction including value-recognised tokens and private key blocks, Git including hardened `HEAD`, refs, objects, and tree walks), the character limit and context parts, binary files (`.exe` and binary content under a text extension) listed but not embedded, the expert output switches, the parallel ZIP writer (including forced ZIP64 records), deep folders, settings rules, and that `export/` loads without storage, the GUI, tkinter, or `urllib.request` |
| `test_archives.py` | Archive scanning: every supported format, nesting depth, budgets, damaged members, secret files withheld inside archives, the entry limit, pipes and devices, and the `bsdtar` lookup never using the current folder |
| `test_automation.py` | The memory limit (thread sizing, ZIP buffer bounds, slow then stop, unknown memory size, 1% to 100% and limits in MB, use that cannot be measured, a stopped export publishing nothing, threads cut by memory reported as such, the manifest and summary), the activity log (events, history, one-line values, rotation, an unwritable log), and the automatic export schedule (interval bounds, damaged files, when the next export is due) |
| `test_storage.py` | Concurrent saves, corruption protection, preferences parsing, stale locks, history (including mistyped entries and removing one), the window half of custom profiles, the per-user folder on each platform, the one-time move from beside `run.py` (including four processes racing), the one-time upgrades of saved settings (including v4.9.0's `.exe` change), a v4.8.0 memory percent kept, and that `application/storage.py` does not load the scanner, renderer, or pipeline |
| `test_cli.py` | Real `run.py` runs (which hand off to `cli.py`), including history recording, `--workers` handling, the character limit and expert output flags, `--max-memory-percent` and `--max-memory-mb`, `--every-hours` with `--max-runs`, `--show-log`, the first-run move and upgrades of saved settings from an older release, a window-saved profile loading from the command line, and that the command line loads no GUI or network module |
| `test_gui.py` | The real window modules against a recording tkinter stand-in (`fake_tk.py`), including the CPU Cores selector on 1-, 4-, and 64-core machines, which tab owns each section, the View tab hiding and restoring sections, every setting having a control, the Expert Mode button, More Output Sections, and its note, Export Settings (character limit, the memory limit in % or MB with unit conversion, completeness), the typed nested-archive depth and its Unlimited checkbox, the Activity Log newest first, the Exports tab, Automatic Exports and the Activity Log, Reset to Default Settings, profiles saving and restoring the whole window, layout reflow, scrollbars that exist only when needed, the mouse wheel scrolling the tab under the pointer, the Extras tab disappearing when empty, random settings surviving the window and a saved profile, plus the background job runner |

`support.py` holds the setup the test files share. The GUI tests do not draw a window, so check the interface by eye on your platform.

## Troubleshooting

| Symptom | Check |
|---|---|
| Window does not open | tkinter is installed and a display is available |
| Archive export stops | The blocking files listed, the size limits, and file permissions |
| A file is missing despite PASS | Its extension and the exclusions; PASS covers eligible files only |
| Folder tree shows files not in the index | The tree applies exclusions only, not extensions or size limits |
| "Build failed: ... must be a single name" or "include_extensions is empty" | Exclusions are bare folder or file names (not paths), extensions start with a dot, and at least one extension must be included; these used to be accepted and silently do nothing |
| BCC test results (`build/*-tests.out`) missing from an export | Pick archive and export from the repository root (the folder with `cli.bcc` and `seed`). Only `build/` itself and the newest `build/output/runs/<run>/` are read |
| BCC `.expected`, `.args`, `.seal`, or `.sha256` files missing from an export | Those are archive-profile files: pick archive. If the Included files count still does not show them, they are not in the folder you exported (check the Skipped File Details table: a file skipped for its extension is listed there) |
| Settings reset | Picking a built-in profile resets everything; last-used settings save only after a successful build |
| Advanced Filters changed by mistake | Options → Expert Mode → Reset to Default Settings restores them to the selected profile's defaults |
| Advanced Filters not on the Options tab | Click Expert Mode; they are hidden while it is off, and still apply |
| Where did "Stop the export if an eligible file cannot be captured" go? | Options → Export Settings, visible without Expert Mode (it was in the Advanced Filters before v4.8.0) |
| CPU Cores shows "4 cores" after upgrading | Settings saved by v4.0.x store 4; pick Auto once |
| A `.pch-build-*` folder remains | A process was killed mid-export; delete it when no export is running |
| "Settings folder is busy" | Another copy is saving; retry |
| "MEMORY LIMIT REACHED" | Lower Max File MB, turn off the ZIP or Scan Inside Archives, or raise the Memory Limit |
| Archive export stops on an `.exe` "file_too_large" | Raise Max File MB above the program's size, or remove `.exe` from Included extensions |
| Unpack Nested Archives Down To is greyed out | Tick Scan Inside Archives; the number is also greyed out while Unlimited is ticked |
| Capture workers say "limited by the memory limit" | The threads' file buffers did not fit in the memory limit; lower Max File MB or raise the limit for more threads |
| Automatic exports did not run | The window (or the `--every-hours` command) must be running; check Extras → Activity Log and that the folder still exists |
| Many `PROJECT_CONTEXT_n.md` files | Max Characters per Context File is set; raise it or set 0 for one file |
| A `credentials.json`, `.netrc`, or `.kdbx` file is missing | v4.8.0 excludes credential files by default; remove the name from Excluded files or suffixes (Expert Mode) to export it |
