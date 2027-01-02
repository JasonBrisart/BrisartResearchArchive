# GUI

Tkinter desktop interface for Vault, Biometrics, Packages and Hardware.

The GUI uses the application services for storage, matching, and cryptographic
operations. It is not a separate implementation of those services.

## Launch

From the selected application root:

```bash
python app.py
```

Or through the dispatcher:

```bash
python cli.py gui
```

Both run the same executable shell: the root-level `app.py`. There is no
`gui/app.py`, so `python -m gui.app` is not a launch command.

A working Tkinter installation and graphical display are required.

## Layout

```text
app.py
gui/
├── core/
│   ├── constants.py
│   ├── busy.py
│   └── preferences.py
├── widgets/
│   ├── dialogs.py
│   ├── live_view.py
│   └── path_panel.py
├── tabs/
│   ├── tab_vault.py
│   ├── tab_biometrics.py
│   ├── tab_packages.py
│   └── tab_hardware.py
└── tests/
```

### Application shell

`app.py` creates the main window, assembles the tabs, creates the menus, and
starts the Tkinter event loop.

### Shared core

`gui/core/constants.py` provides shared constants, file-type filters, and the
application-root import bootstrap.

`gui/core/busy.py` provides the busy dialog and background-operation runner.

`gui/core/preferences.py` remembers desktop choices between runs (the
Hardware tab's options, devices added by address, the last save folder and
the last connected camera); it never stores passphrases, keys or biometric
data.

### Shared widgets

`gui/widgets/dialogs.py` contains reusable dialogs; the Enroll and Verify
dialog has a Camera button for image modalities.

`gui/widgets/face_unlock.py` is the camera window for vault face unlock
(Vault tab > Unlock with Face, and the confirmation step of Face Unlock
Setup...), and the picker for the person face unlock is set up for.

`gui/widgets/live_view.py` is the Live View window opened from the Hardware
tab: camera picture with a box on every face followed, in their profile's
colour with name and match percentage, coloured boxes on the parts read
(eye area, irises, ears; nose and mouth marked), one row per person, and
"Scan for" ticks choosing which parts are identified and enrolled. With
Hand shape or Palm print ticked it also finds each hand (a ring on the palm and
a line to each fingertip), reads it, and names it by its own print or by the face
beside it (see biometrics/README.md, "Hands in Live View"). With "Read appearance"
ticked it also reads each face's look -- eye and hair colour, glasses, height once the
camera is calibrated and the rest -- and keeps it on the profile (see "Appearance
traits, height and a weight guess").
Enrolment is automatic while a vault is unlocked. Its
FrameReader is the camera reader face unlock uses too.

What Live View draws is worked out by `gui/widgets/overlay.py` as plain data (no window in it, so it is tested without a display): corner
brackets round each face and hand, one name chip attached to each, small unlabelled markers on the parts that were read, and a short column
of readings beside each face or hand, never on it. Colour means a state -- green matched, red matched nobody, amber too close to call, grey
not read -- every stroke has a dark halo so it shows on a dark room and on a bright window, and a readings column is outlined in its owner's
colour so one that lands in the gap between two faces is still read as that face's (KI-067). The faces are found by
`biometrics/engine/face_detector.py` on a worker thread: a full search about every 0.8 s and a follow of the known eyes in between.
`gui/widgets/typing_window.py` (Live View > Typing profile...) learns and recognises a person's typing from free text in its own box
(biometrics/README.md, "Typing profile").

`gui/widgets/path_panel.py` contains the file, folder, and drive-root selection
panel.

### Application tabs

- `tab_vault.py`: record and file/bundle workflows, Unlock with Face and
  Face Unlock Setup...
- `tab_biometrics.py`: enrollment, verification and attachments.
- `tab_packages.py`: recipient-bound package workflows.
- `tab_hardware.py`: the Brisart Auto Detector -- when Scan for Devices is
  pressed, finds this computer's cameras, Brisart Stream devices (optionally
  on the local network) and serial scanners, connects to them after the
  connection checks pass, and reads one frame, scan, card or recording per
  click. Its options, devices added by address and last save folder are
  remembered (`core/preferences.py`).

## Background operations

The shared runner executes supplied work in a background thread and delivers
completion handling through the GUI's polling mechanism.

Worker functions must not access Tkinter widgets. Widget values should be
captured on the main thread before starting work, and widget updates should
occur in completion callbacks.

The existence of a background runner does not establish that every GUI action
is non-blocking or that every call site is thread-safe.

## File selection

The path panel uses Tkinter file and directory pickers. It supports selecting
files, folders, and drive roots for the relevant bundle workflows.

Native drag-and-drop is not supplied by this layout.

Selecting a drive root means selecting its readable directory contents. It
does not create a sector-level image or preserve every filesystem attribute.

## Security and usability boundaries

- The GUI inherits BSR2's research-cryptography limitations.
- Biometric results are research matching results, not validated identity
  probabilities.
- Video motion checks are not general anti-spoofing.
- Package text-to-key prompts use a single demonstration BSR2-S64 hash, not a
  slow password KDF.
- Bulk operations remain constrained by memory, temporary disk space, storage
  space, and throughput.
- Closing or interrupting a workflow is not a guarantee of transactional
  rollback or secure removal of temporary data.

## Testing

`gui/tests/` contains regression tests for shared GUI helpers and tab behavior.

The presence of these tests does not establish full visual, platform,
accessibility, hardware, or end-to-end GUI validation.

See [known issues](../docs/KNOWN_ISSUES.md) and
[file and bundle encryption](../docs/FILE_AND_BUNDLE_ENCRYPTION.md).

### Attachment list

The Biometrics attachment list shows each bundle once, by its name, and hides
only the internal `<bundle>.chunkN` entries of a bundle that has a manifest.
Before 1.3.15, 1.4.6, and 1.10.6 it hid every name containing `.chunk`, so an
attachment such as `notes.chunked.txt` was stored but not listed (KI-007, now
resolved).
