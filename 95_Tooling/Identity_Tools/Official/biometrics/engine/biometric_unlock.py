"""
File: biometrics/engine/biometric_unlock.py

Purpose
-------
Face unlock for the vault: the vault opens when the camera sees the one
enrolled person it was set up for. Setting it up (with the vault already
unlocked by passphrase) seals a copy of the vault's master key under the
biometrics master key, bound to that vault and that identity. Unlocking
needs the biometrics keyring unlocked -- the sealed copy cannot be opened
without it -- and then REQUIRED_MATCHES camera checks in a row in which
that person, and nobody else, matches their face template with room to
spare, from pictures that change between checks.

A face is not a secret: a good photo or video of the person can be shown
to a camera. Face unlock therefore never replaces the passphrase as the
thing that protects the vault on disk; it saves typing the vault
passphrase once the biometrics keyring is open, and the passphrase and
recovery code keep working.

Public interface:
- class FaceUnlockError(ValueError).
- path() -> Path of the face-unlock file.
- vault_id(vault_path) -> stable id of a vault file (hash of its full path).
- status(vault_path) -> {"identity_id", "label"} or None.
- enable(vault_path, vault_master_key, identity_id, label, biometrics_key).
- disable(vault_path) -> bool (whether it was set up).
- open_key(vault_path, biometrics_key) -> the vault master key; call it only
  after FaceCheck says "unlocked".
- class FaceCheck(identity_id, required=REQUIRED_MATCHES) -- feed(result,
  crop) with each live_identify.identify() result and the crop it scored;
  returns "unlocked", "waiting" or a short reason the check was reset;
  .count is the number of agreeing checks so far.

Communication / relationships
-----------------------------
Depends on: crypto.envelope (seal_bytes, open_bytes), crypto.context
(face_unlock_context), crypto.rng, common/atomic_io.py,
biometrics.config.settings (DATA_DIR).
Standard library: hashlib, json, os, pathlib.
Imported by: gui/widgets/face_unlock.py, gui/tabs/tab_vault.py.
Covered by tests: biometrics/tests/test_biometric_unlock.py.

Settings / parameters
---------------------
- File: DATA_DIR/face_unlock.json (owner-only), or BRISART_FACE_UNLOCK.
  One entry per vault: identity id, label and the sealed vault key.
- REQUIRED_MATCHES = 3 checks in a row.
- UNLOCK_MARGIN = 0.02 -- each score must clear the face threshold by this.
- MIN_CHANGE = 0.5 -- least average grey-level change between the crops of
  two checks; an unchanging picture (a still image fed in) resets.

Edge cases
----------
- A check of someone else, a too-close-to-call face, a photo/screen flag,
  a locked keyring or no face resets the count.
- The vault key sealed for one vault or identity cannot be opened for
  another (the context binds both); a changed vault keyring is reported by
  VaultService.unlock_with_master_key, and face unlock must be set up
  again.
- A damaged or hand-edited file is treated as "not set up".

Known limitations
-----------------
- Not resistant to a good photo, video or mask of the person: the
  photo/screen screen catches regular screen and print patterns only
  (KI-021), and MIN_CHANGE only stops an unchanging picture.
- Uses the fixed Live View guide box; the face must fill it.
- Thresholds are calibrated on synthetic faces only (KI-013).

Examples
--------
::

    check = FaceCheck("jason")
    if check.feed(live_identify.identify(frame, records, key), crop) == "unlocked":
        service.unlock_with_master_key(open_key(vault_path, key))
"""

import hashlib
import json
import os
from pathlib import Path

from common.atomic_io import atomic_write_json

REQUIRED_MATCHES = 3
UNLOCK_MARGIN = 0.02
MIN_CHANGE = 0.5


class FaceUnlockError(ValueError):
    """Face unlock is not set up, or its sealed key cannot be opened."""


def path() -> Path:
    override = os.environ.get("BRISART_FACE_UNLOCK")
    if override:
        return Path(override)
    from biometrics.config import settings
    return settings.DATA_DIR / "face_unlock.json"


def vault_id(vault_path) -> str:
    full = os.path.normcase(os.path.abspath(str(vault_path)))
    return hashlib.sha256(full.encode("utf-8")).hexdigest()[:32]


def _load() -> dict:
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    entries = data.get("vaults") if isinstance(data, dict) else None
    if not isinstance(entries, dict):
        return {}
    return {k: v for k, v in entries.items() if isinstance(v, dict) and isinstance(v.get("identity_id"), str)
            and isinstance(v.get("sealed_key"), dict)}


def _save(entries: dict) -> None:
    path().parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(path(), {"vaults": entries}, file_mode=0o600)


def status(vault_path):
    entry = _load().get(vault_id(vault_path))
    return {"identity_id": entry["identity_id"], "label": entry.get("label", entry["identity_id"])} if entry else None


def enable(vault_path, vault_master_key: bytes, identity_id: str, label: str, biometrics_key: bytes) -> None:
    from crypto.context import face_unlock_context
    from crypto.envelope import seal_bytes
    from crypto.rng import new_generator
    vid = vault_id(vault_path)
    sealed = seal_bytes(biometrics_key, bytes(vault_master_key), face_unlock_context(vid, identity_id),
                        new_generator("face-unlock"))
    entries = _load()
    entries[vid] = {"identity_id": identity_id, "label": label, "sealed_key": sealed}
    _save(entries)


def disable(vault_path) -> bool:
    entries = _load()
    if entries.pop(vault_id(vault_path), None) is None:
        return False
    _save(entries)
    return True


def open_key(vault_path, biometrics_key: bytes) -> bytes:
    from crypto.context import face_unlock_context
    from crypto.envelope import open_bytes
    vid = vault_id(vault_path)
    entry = _load().get(vid)
    if entry is None:
        raise FaceUnlockError("face unlock is not set up for this vault.")
    try:
        return open_bytes(biometrics_key, entry["sealed_key"], face_unlock_context(vid, entry["identity_id"]))
    except Exception as exc:                                # noqa: BLE001 - wrong keyring or damaged entry
        raise FaceUnlockError("the face-unlock key cannot be opened with this biometrics keyring; "
                              "set face unlock up again.") from exc


def _change(a: bytes, b: bytes) -> float:
    if len(a) != len(b) or not a:
        return 255.0
    step = max(1, len(a) // 4096)
    samples = range(0, len(a), step)
    return sum(abs(a[i] - b[i]) for i in samples) / len(samples)


class FaceCheck:
    def __init__(self, identity_id: str, required: int = REQUIRED_MATCHES):
        self.identity_id, self.required = identity_id, required
        self.count, self._last = 0, None

    def reset(self, reason: str) -> str:
        self.count, self._last = 0, None
        return reason

    def feed(self, result: dict, crop: bytes) -> str:
        best = result.get("best") or {}
        if any((r.get("presentation_attack") or {}).get("is_attack") for r in result.get("results", [])):
            return self.reset("looks like a photo or screen")
        if result.get("decision") == "ambiguous":
            return self.reset("too close to two profiles")
        if result.get("decision") != "match" or best.get("identity_id") != self.identity_id:
            return self.reset("not recognised" if result.get("decision") != "match"
                              else f"that is {best.get('label', 'someone else')}")
        if best["score"] < best["threshold"] + UNLOCK_MARGIN:
            return self.reset("match too weak to unlock")
        if self._last is not None and _change(self._last, crop) < MIN_CHANGE:
            return self.reset("the picture is not changing")
        self._last = crop
        self.count += 1
        return "unlocked" if self.count >= self.required else "waiting"
