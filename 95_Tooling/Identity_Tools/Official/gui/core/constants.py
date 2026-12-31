"""
File: gui/core/constants.py

Purpose
-------
Shared constants and the repo-root bootstrap for the GUI package.

Design notes:

This module is imported first by every other ``gui`` module, so putting the
``sys.path`` bootstrap here makes the repository root importable from each
supported entry point (``python app.py``, ``python cli.py gui``) and when a
single tab/widget module is opened directly in an editor.

The root is located by walking UP to the directory that contains ``version.py``
(the single source of truth for the ecosystem version), rather than assuming a
fixed number of parent directories. That is deliberate: this file lives at
``gui/core/constants.py`` -- two levels below the root -- and using a hardcoded
``parent.parent`` would break the moment the file's depth changed.

Communication / relationships
-----------------------------
Standard library: pathlib, sys.
Imported by:
- app.py
- gui/core/busy.py
- gui/tabs/tab_biometrics.py
- gui/tabs/tab_packages.py
- gui/tabs/tab_vault.py
- gui/widgets/dialogs.py
Covered by tests: no test file imports this module directly.

Settings / parameters
---------------------
- _REPO_ROOT = _find_repo_root(Path(__file__)) -- The first ancestor directory
  that contains version.py. It is put at the front of sys.path the first time
  any gui module is imported, so every tool package resolves.
- APP_TITLE = "BrisartIdentityTools"
- _MODALITY_FILETYPES -- File-dialog filters for the Biometrics enroll and
  verify pickers, one per modality: WAV for voice; JPEG, PNG, BMP, TIFF and
  Netpbm images for fingerprint,
  iris, face, periocular, ear, palmprint, finger_vein, palm_vein, knuckle and
  hand_geometry; BRVID for video and gait; CSV
  for signature, keystroke, dna, saliva, breath and ecg.
- KIND_FILETYPES -- Filters by file kind (image, sound, video, recording)
  for the experimental modalities, which have no entry of their own.

Edge cases
----------
Defines no error paths of its own: it raises nothing and catches nothing, so
any exception from the standard library or a dependency reaches the caller
unchanged.

Known limitations
-----------------
- The walk is the same pattern the test runner uses, so moving a GUI file to a
  different depth does not require editing a hardcoded parent count. It still
  requires version.py to remain at the repository root.
- Nothing in this module imports a tool package, so importing it can never
  trigger a ``vault``/``biometrics``/``packages`` import before the path is
  set.
- No test module imports this file directly; it is exercised only through its
  callers' tests, so check changes manually.

Examples
--------
::

    # Importing any gui module also puts the repository root on sys.path.
    from gui.core.constants import APP_TITLE
"""

import sys
from pathlib import Path


def _find_repo_root(start: Path) -> Path:
    """Return the first ancestor of ``start`` (including its own directory)
    that contains ``version.py``. Falls back to the walk's top if none match."""
    current = start.resolve().parent
    for candidate in (current, *current.parents):
        if (candidate / "version.py").is_file():
            return candidate
    return current


# --- repo-root bootstrap (runs on first import of any gui module) ---------
_REPO_ROOT = _find_repo_root(Path(__file__))
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

APP_TITLE = "BrisartIdentityTools"

# File-type filters offered by the biometrics enroll/verify file pickers, keyed
# by modality name. A modality without an entry simply gets no filter (all
# files), so adding a new modality to biometrics.engine.modalities does not
# require editing this table for the dialog to keep working.
_MODALITY_FILETYPES = {
    "voice": [("WAV audio", "*.wav")],
    "fingerprint": [("Fingerprint images", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "video": [("BRVID clips", "*.brvid")],
    "iris": [("Eye images", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "face": [("Face crops", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "ear": [("Ear crops", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "palmprint": [("Palm images", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "hand_geometry": [("Hand silhouettes", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "gait": [("BRVID walking clips", "*.brvid")],
    "signature": [("Signature recordings", "*.csv")],
    "keystroke": [("Keystroke timings", "*.csv")],
    "dna": [("STR profiles", "*.csv")],
    "saliva": [("Saliva spectra", "*.csv")],
    "breath": [("Breath recordings", "*.csv")],
    "periocular": [("Periocular crops", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "finger_vein": [("Finger-vein images", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "palm_vein": [("Palm-vein images", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "knuckle": [("Knuckle crops", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "ecg": [("ECG recordings", "*.csv")],
}
# Filters for a modality with no entry above (the experimental ones), by the
# kind of file biometrics.engine.catalogue says it is read from.
KIND_FILETYPES = {
    "image": [("Pictures", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.pgm *.pbm *.ppm")],
    "sound": [("WAV audio", "*.wav")],
    "video": [("BRVID clips", "*.brvid")],
    "recording": [("CSV recordings", "*.csv")],
}


class _Cancelled(Exception):
    """Raised internally when a nested sub-dialog (e.g. a payload editor
    opened from within another dialog) is cancelled by the user."""
