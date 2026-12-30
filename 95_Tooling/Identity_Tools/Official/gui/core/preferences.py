"""
File: gui/core/preferences.py

Purpose
-------
Remembers the choices made in the desktop between runs: the Hardware tab's
options, the devices added by address, the folder stills and recordings
were last saved to, the camera the Enroll/Verify Camera button uses,
and the vault file chosen on the Vault tab.
Nothing secret is stored -- no passphrases, keys, tag keys or biometric
data -- only these display choices.

Public interface:
- load() -> dict -- the saved choices, checked and merged over DEFAULTS; a
  missing or damaged file gives DEFAULTS.
- save(values) -- check and write the choices (owner-only, atomic).
- update(**changes) -- load, change the given keys, save; returns the result.
- path() -> Path -- where the file is.
- DEFAULTS.

Communication / relationships
-----------------------------
Depends on: common/atomic_io.py (atomic_write_json).
Standard library: json, os, pathlib.
Imported by: gui/tabs/tab_hardware.py, gui/tabs/tab_vault.py,
gui/widgets/dialogs.py, gui/widgets/live_view.py.
Covered by tests: gui/tests/test_preferences.py.

Settings / parameters
---------------------
- File: ~/.brisart/identity_tools/desktop.json, or the path in
  BRISART_IDENTITY_PREFERENCES.
- SCAN_PARTS -- every biometric modality, as listed under Live View's
  "Scan for"; scan_parts keeps the ones ticked, all by default, in that
  order; unknown names are dropped.
- device_limit -- how many devices the Hardware tab keeps connected at
  once: 1 to MAX_DEVICE_LIMIT (9999), or 0 for unlimited; 100 by default.
- DEFAULTS: include_network False, connect_automatically False,
  address_devices [], save_folder "", camera_source "", vault_path ""
  (the built-in vault file), camera_width/camera_height/camera_fps 0 (the
  camera's best; Live View's Camera picture choice).
- MAX_ADDRESS_DEVICES = 50; text values up to 400 characters.

Edge cases
----------
- Unknown keys, wrong types, over-long text and malformed device entries
  are dropped when loading and saving, so a hand-edited file cannot inject
  anything the tab does not expect.
- A file that cannot be written is ignored (the choice still applies for
  this run).

Known limitations
-----------------
- One set of choices per user account, shared by every copy of Identity
  Tools that user runs.

Examples
--------
::

    from gui.core import preferences
    preferences.update(include_network=True)
    print(preferences.load()["include_network"])
"""

import json
import os
from pathlib import Path

from common.atomic_io import atomic_write_json

MAX_DEVICE_LIMIT = 9999         # the highest device limit that can be typed; 0 means unlimited
KINDS = ("frame", "line", "card", "samples")
MAX_ADDRESS_DEVICES = 50
MAX_TEXT = 400
BOOLEANS = ("include_network", "connect_automatically")
NUMBERS = {"camera_width": (0, 16384), "camera_height": (0, 16384), "camera_fps": (0, 240),
           "device_limit": (0, MAX_DEVICE_LIMIT)}
SCAN_PARTS = ("face", "periocular", "iris", "ear", "fingerprint", "palmprint", "hand_geometry", "knuckle",
              "finger_vein", "palm_vein", "signature", "gait", "video", "voice", "keystroke", "ecg", "breath",
              "saliva", "dna")   # every modality, in the order Live View lists them
TEXTS = ("save_folder", "camera_source", "vault_path")
DEFAULTS = {"include_network": False, "connect_automatically": False, "address_devices": [],
            "save_folder": "", "camera_source": "", "vault_path": "", "camera_width": 0, "camera_height": 0,
            "camera_fps": 0, "scan_parts": list(SCAN_PARTS),
            "device_limit": 100}


def path() -> Path:
    override = os.environ.get("BRISART_IDENTITY_PREFERENCES")
    return Path(override) if override else Path.home() / ".brisart" / "identity_tools" / "desktop.json"


def _text(value) -> str:
    return value if isinstance(value, str) and len(value) <= MAX_TEXT and value.isprintable() else ""


def _clean(raw) -> dict:
    values = {key: (list(v) if isinstance(v, list) else v) for key, v in DEFAULTS.items()}
    if not isinstance(raw, dict):
        return values
    for key in BOOLEANS:
        if isinstance(raw.get(key), bool):
            values[key] = raw[key]
    for key, (low, high) in NUMBERS.items():
        value = raw.get(key)
        if isinstance(value, int) and not isinstance(value, bool) and low <= value <= high:
            values[key] = value
    if (values["camera_width"] == 0) != (values["camera_height"] == 0):
        values["camera_width"] = values["camera_height"] = 0
    for key in TEXTS:
        values[key] = _text(raw.get(key, ""))
    parts = raw.get("scan_parts")
    if isinstance(parts, list):
        values["scan_parts"] = [p for p in SCAN_PARTS if p in parts]
    devices = raw.get("address_devices")
    if isinstance(devices, list):
        seen = set()
        for entry in devices[:MAX_ADDRESS_DEVICES]:
            if not isinstance(entry, dict):
                continue
            source, kind, name = _text(entry.get("source")), entry.get("kind"), _text(entry.get("name"))
            if source and kind in KINDS and source not in seen:
                seen.add(source)
                values["address_devices"].append({"source": source, "kind": kind, "name": name or source})
    return values


def load() -> dict:
    try:
        return _clean(json.loads(path().read_text(encoding="utf-8")))
    except (OSError, ValueError, UnicodeDecodeError):
        return _clean(None)


def save(values: dict) -> dict:
    clean = _clean(values)
    try:
        atomic_write_json(path(), clean, file_mode=0o600)
    except Exception:                                      # noqa: BLE001 - a lost preference is not fatal
        pass
    return clean


def update(**changes) -> dict:
    values = load()
    values.update(changes)
    return save(values)
