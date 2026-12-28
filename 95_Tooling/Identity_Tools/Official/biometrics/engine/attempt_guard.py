"""
File: biometrics/engine/attempt_guard.py

Purpose
-------
Stop an attacker from simply trying again and again. Two attacks depend on
unlimited attempts against one identity: guessing (presenting many
different people or samples until one scores high enough) and hill-climbing
(changing a probe a little at a time and keeping each change that raises the
printed score). This module counts failed verifications per identity and
locks the identity out after too many in a short time, doubling the lockout
each time it happens again. It also remembers a keyed fingerprint of every
probe file presented, so the exact same file presented twice -- a recorded
capture played back -- is caught even when its features differ slightly
from the enrolment.

Public interface:
- class LockedOut(Exception) -- Raised by check() while an identity is
  locked; ``seconds_left`` says for how long.
- class AttemptGuard(path, clock=time.time) -- The guard over one state
  file.
  - check(identity_id) -- Raise LockedOut if the identity is locked.
  - probe_digests(master_key, probe_sources) -- Modality -> keyed SHA-256
    of each probe file.
  - repeated(identity_id, digests) -- Modalities whose probe file was
    presented before for this identity.
  - record(identity_id, matched, digests) -- Count the attempt; returns the
    state after it (``failures``, ``locked_until``, ``lockouts``).
  - reset(identity_id) -- Forget an identity's failures and lockout (an
    administrator unlocking it); the probe history is kept.
- MAX_FAILURES, WINDOW_SECONDS, LOCKOUT_SECONDS, MAX_LOCKOUT_SECONDS,
  HISTORY_SIZE -- Policy.

Probe fingerprints are HMAC-SHA256 of the file bytes with a key derived from
the keyring's master key, so the state file holds no biometric data and
cannot be used to test a guessed file without the key.

Communication / relationships
-----------------------------
Depends on (project modules): common.atomic_io (atomic_write_json).
Standard library: hashlib, hmac, json, time, pathlib.
Imported by: biometrics/app.py (``verify`` and ``unlock`` commands).
Covered by tests: biometrics/tests/test_attempt_guard.py.

Settings / parameters
---------------------
- MAX_FAILURES = 5 -- Failed verifications within WINDOW_SECONDS that
  trigger a lockout.
- WINDOW_SECONDS = 900 -- 15 minutes.
- LOCKOUT_SECONDS = 900 -- First lockout; each further lockout without a
  success in between doubles it, up to MAX_LOCKOUT_SECONDS = 86,400 (a day).
- HISTORY_SIZE = 200 -- Probe fingerprints kept per identity.
- The state file is written atomically with owner-only permissions where
  the platform supports them (KI-020).

Edge cases
----------
- A missing state file is an empty state. A state file that is not valid
  JSON, or not the expected shape, is treated as locking every identity
  (``LockedOut`` with seconds_left None) rather than silently starting
  afresh, because deleting or corrupting the file is how an attacker would
  reset the count; ``unlock`` rewrites it, starting a fresh file in which
  every other identity's count and lockout are also cleared.
- A successful verification clears the failure count and the lockout
  doubling.
- A clock that moves backwards never shortens a lockout below what was
  recorded.

Known limitations
-----------------
- Someone who can delete the state file and the data folder's other files
  can reset the guard; it protects against repeated attempts through the
  tool, not against an attacker with write access to the data folder.
- The desktop does not use the guard yet (KI-034).
- Lockouts are per identity, so one attacker can lock a real user out
  (denial of service); ``unlock`` exists for that.

Examples
--------
::

    guard = AttemptGuard("data/verification_attempts.json")
    guard.check("alice")                      # raises LockedOut if locked
    digests = guard.probe_digests(master_key, {"face": "probe.pgm"})
    if guard.repeated("alice", digests): ...  # same file presented before
    guard.record("alice", matched=False, digests=digests)
"""

import hashlib
import hmac
import json
import time
from pathlib import Path

from common.atomic_io import atomic_write_json

FORMAT = "brisart-identity-tools/verification-attempts/v1"
MAX_FAILURES = 5
WINDOW_SECONDS = 900
LOCKOUT_SECONDS = 900
MAX_LOCKOUT_SECONDS = 86400
HISTORY_SIZE = 200
_DIGEST_LABEL = b"brisart-identity-tools/probe-fingerprint/v1"


class LockedOut(Exception):
    """Raised while an identity is locked out."""

    def __init__(self, identity_id: str, seconds_left):
        self.identity_id = identity_id
        self.seconds_left = seconds_left
        if seconds_left is None:
            message = (f"verification attempts for {identity_id!r} cannot be counted: the attempt "
                       "record is damaged. An administrator must run unlock.")
        else:
            message = (f"{identity_id!r} is locked after repeated failed verifications; "
                       f"try again in {int(seconds_left) + 1} s, or an administrator can run unlock.")
        super().__init__(message)


class AttemptGuard:
    """Failed-attempt counting, lockout and probe history over one state file."""

    def __init__(self, path, clock=time.time):
        self.path = Path(path)
        self.clock = clock

    # ------------------------------------------------------------ state
    def _load(self):
        if not self.path.exists():
            return {"format": FORMAT, "identities": {}}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if (not isinstance(data, dict) or data.get("format") != FORMAT
                or not isinstance(data.get("identities"), dict)):
            return None
        return data

    def _save(self, data: dict) -> None:
        atomic_write_json(self.path, data, file_mode=0o600)

    @staticmethod
    def _entry(data: dict, identity_id: str) -> dict:
        entry = data["identities"].setdefault(identity_id, {})
        entry.setdefault("failures", [])
        entry.setdefault("locked_until", 0.0)
        entry.setdefault("lockouts", 0)
        entry.setdefault("probes", [])
        return entry

    # ------------------------------------------------------------ API
    def check(self, identity_id: str) -> None:
        data = self._load()
        if data is None:
            raise LockedOut(identity_id, None)
        entry = data["identities"].get(identity_id)
        if not isinstance(entry, dict):
            return
        left = float(entry.get("locked_until", 0.0)) - self.clock()
        if left > 0:
            raise LockedOut(identity_id, left)

    @staticmethod
    def probe_digests(master_key: bytes, probe_sources: dict) -> dict:
        key = hmac.new(master_key, _DIGEST_LABEL, hashlib.sha256).digest()
        digests = {}
        for modality, path in probe_sources.items():
            mac = hmac.new(key, modality.encode("utf-8") + b"\0", hashlib.sha256)
            with open(path, "rb") as handle:
                for block in iter(lambda: handle.read(1 << 16), b""):
                    mac.update(block)
            digests[modality] = mac.hexdigest()
        return digests

    def repeated(self, identity_id: str, digests: dict) -> list:
        data = self._load()
        if data is None:
            return []
        entry = data["identities"].get(identity_id)
        seen = set(entry.get("probes", [])) if isinstance(entry, dict) else set()
        return sorted(m for m, d in digests.items() if d in seen)

    def record(self, identity_id: str, matched: bool, digests: dict = None) -> dict:
        data = self._load()
        if data is None:
            raise LockedOut(identity_id, None)
        now = self.clock()
        entry = self._entry(data, identity_id)
        if matched:
            entry["failures"], entry["lockouts"] = [], 0
        else:
            recent = [t for t in entry["failures"] if isinstance(t, (int, float)) and now - t < WINDOW_SECONDS]
            recent.append(now)
            entry["failures"] = recent
            if len(recent) >= MAX_FAILURES:
                lock = min(MAX_LOCKOUT_SECONDS, LOCKOUT_SECONDS * (2 ** entry["lockouts"]))
                entry["locked_until"] = max(float(entry["locked_until"]), now + lock)
                entry["lockouts"] += 1
                entry["failures"] = []
        if digests:
            probes = [p for p in entry["probes"] if p not in digests.values()]
            probes.extend(digests.values())
            entry["probes"] = probes[-HISTORY_SIZE:]
        self._save(data)
        return {"failures": len(entry["failures"]), "locked_until": entry["locked_until"],
                "lockouts": entry["lockouts"]}

    def reset(self, identity_id: str) -> None:
        data = self._load()
        if data is None:
            data = {"format": FORMAT, "identities": {}}
        entry = self._entry(data, identity_id)
        entry["failures"], entry["locked_until"], entry["lockouts"] = [], 0.0, 0
        self._save(data)
