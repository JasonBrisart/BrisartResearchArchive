"""
File: biometrics/engine/attempt_guard.py

Purpose
-------
Stop an attacker from simply trying again and again. Two attacks depend on
unlimited attempts against one identity: guessing (presenting many
different people or samples until one scores high enough) and hill-climbing
(changing a probe a little at a time and keeping each change that raises the
printed score). This module counts verification attempts per identity and
locks the identity out after too many failures in a short time, doubling the
lockout each time it happens again. It also remembers a keyed fingerprint of
every probe file presented, so the exact same file presented twice -- a
recorded capture played back -- is caught even when its features differ
slightly from the enrolment.

An attempt is charged BEFORE it is judged. ``begin()`` checks the lockout and
writes the attempt down as a failure in one locked step; ``finish()`` erases
those failures if the attempt matched. Counting after the verdict, as this
module did before 1.54.0, let an attacker start many verifications at once:
every one passed the lockout check before any of them was counted, and
killing a process after it had seen its score left the attempt uncounted.

Public interface:
- class LockedOut(Exception) -- Raised by check() and begin() while an
  identity is locked; ``seconds_left`` says for how long (None: the state
  cannot be trusted).
- class AttemptGuard(path, clock=time.time) -- The guard over one state
  file.
  - check(identity_id) -- Raise LockedOut if the identity is locked;
    changes nothing.
  - begin(identity_id) -- Raise LockedOut if the identity is locked,
    otherwise charge one attempt; returns the state after the charge
    (``failures``, ``locked_until``, ``lockouts``).
  - finish(identity_id, matched, digests) -- Settle the attempt begin()
    charged: a match clears the failure count and the lockout doubling, a
    failure locks the identity if it was the last allowed one. Remembers the
    probe fingerprints; returns the state after it.
  - probe_digests(master_key, probe_sources) -- Modality -> keyed SHA-256
    of each probe file.
  - repeated(identity_id, digests) -- Modalities whose probe file was
    presented before for this identity.
  - reset(identity_id) -- Forget an identity's failures and lockout (an
    administrator unlocking it); the probe history is kept.
- FORMAT -- The state file's format string.
- MAX_FAILURES, WINDOW_SECONDS, LOCKOUT_SECONDS, MAX_LOCKOUT_SECONDS,
  HISTORY_SIZE, LOCK_WAIT_SECONDS, STALE_LOCK_SECONDS -- Policy.

Probe fingerprints are HMAC-SHA256 of the file bytes with a key derived from
the keyring's master key, so the state file holds no biometric data and
cannot be used to test a guessed file without the key.

Communication / relationships
-----------------------------
Depends on (project modules): common.atomic_io (atomic_write_json).
Standard library: contextlib, hashlib, hmac, json, math, os, time, pathlib.
Imported by: biometrics/app.py (``verify`` and ``unlock`` commands),
gui/tabs/tab_biometrics.py (Verify), and by biometrics/engine/verification.py
callers through verify_guarded (the guard is passed in).
Covered by tests: biometrics/tests/test_attempt_guard.py,
biometrics/tests/test_verify_command.py.

Settings / parameters
---------------------
- MAX_FAILURES = 5 -- Attempts within WINDOW_SECONDS that trigger a lockout;
  the sixth is refused.
- WINDOW_SECONDS = 900 -- 15 minutes.
- LOCKOUT_SECONDS = 900 -- First lockout; each further lockout without a
  success in between doubles it, up to MAX_LOCKOUT_SECONDS = 86,400 (a day).
- HISTORY_SIZE = 200 -- Probe fingerprints kept per identity.
- LOCK_WAIT_SECONDS = 10 -- How long a caller waits for the state file's
  lock before giving up; STALE_LOCK_SECONDS = 30 -- age after which a lock
  left by a killed process is removed.
- The state file is written atomically with owner-only permissions where
  the platform supports them (KI-020). Its lock is a sibling file
  ``<name>.lock`` created exclusively.

Edge cases
----------
- A missing state file is an empty state. A state file that is not valid
  JSON, not the expected shape, or holding a lockout time or failure time
  that is not a finite number, is treated as locking that identity (or every
  identity, for a file that cannot be read at all): ``LockedOut`` with
  seconds_left None. Deleting or corrupting the file is how an attacker would
  reset the count, so it refuses rather than silently starting afresh;
  ``unlock`` rewrites it, starting a fresh file in which every other
  identity's count and lockout are also cleared when the whole file was
  unreadable.
- A lock that cannot be taken within LOCK_WAIT_SECONDS also refuses the
  attempt (``LockedOut`` with seconds_left None): the attempt is never
  allowed through uncounted.
- A successful verification clears the failure count and the lockout
  doubling.
- An attempt that never reaches finish() (the process was killed, or the
  verification raised) stays counted as a failure.
- A clock that moves backwards never shortens a lockout below what was
  recorded.

Known limitations
-----------------
- Someone who can delete the state file and the data folder's other files
  can reset the guard; it protects against repeated attempts through the
  tool, not against an attacker with write access to the data folder.
- Lockouts are per identity, so one attacker can lock a real user out
  (denial of service); ``unlock`` exists for that.
- The lock is a file, so it works between processes on one machine but not
  across machines sharing a network folder.

Examples
--------
::

    guard = AttemptGuard("data/verification_attempts.json")
    digests = guard.probe_digests(master_key, {"face": "probe.pgm"})
    guard.begin("alice")                      # raises LockedOut if locked
    ...                                       # verify the probe
    guard.finish("alice", matched=False, digests=digests)
"""

import contextlib
import hashlib
import hmac
import json
import math
import os
import time
from pathlib import Path

from common.atomic_io import atomic_write_json

FORMAT = "brisart-identity-tools/verification-attempts/v1"
MAX_FAILURES = 5
WINDOW_SECONDS = 900
LOCKOUT_SECONDS = 900
MAX_LOCKOUT_SECONDS = 86400
HISTORY_SIZE = 200
LOCK_WAIT_SECONDS = 10.0
STALE_LOCK_SECONDS = 30.0
_LOCK_POLL_SECONDS = 0.01
_DIGEST_LABEL = b"brisart-identity-tools/probe-fingerprint/v1"


class LockedOut(Exception):
    """Raised while an identity is locked."""

    def __init__(self, identity_id: str, seconds_left):
        self.identity_id = identity_id
        self.seconds_left = seconds_left
        if seconds_left is None:
            message = (f"verification attempts for {identity_id!r} cannot be counted: the attempt "
                       "record is damaged or busy. An administrator must run unlock.")
        else:
            message = (f"{identity_id!r} is locked after repeated failed verifications; "
                       f"try again in {int(seconds_left) + 1} s, or an administrator can run unlock.")
        super().__init__(message)


def _finite(value):
    """``value`` as a float, or None when it is not a finite number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


class AttemptGuard:
    """Attempt counting, lockout and probe history over one state file."""

    def __init__(self, path, clock=time.time):
        self.path = Path(path)
        self.clock = clock

    # ------------------------------------------------------------ state
    @contextlib.contextmanager
    def _locked(self, identity_id: str):
        """Hold the state file's lock; an attempt that cannot get it is refused."""
        lock_path = self.path.with_name(self.path.name + ".lock")
        deadline = time.monotonic() + LOCK_WAIT_SECONDS
        handle = None
        while handle is None:
            try:
                handle = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                try:
                    if time.time() - lock_path.stat().st_mtime > STALE_LOCK_SECONDS:
                        lock_path.unlink()
                        continue
                except OSError:
                    continue
                if time.monotonic() >= deadline:
                    raise LockedOut(identity_id, None) from None
                time.sleep(_LOCK_POLL_SECONDS)
            except OSError:
                raise LockedOut(identity_id, None) from None
        try:
            yield
        finally:
            os.close(handle)
            try:
                lock_path.unlink()
            except OSError:
                pass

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
    def _entry(data: dict, identity_id: str):
        """The identity's entry with defaults filled in, or None when a value in it is not usable."""
        entry = data["identities"].setdefault(identity_id, {})
        if not isinstance(entry, dict):
            return None
        entry.setdefault("failures", [])
        entry.setdefault("locked_until", 0.0)
        entry.setdefault("lockouts", 0)
        entry.setdefault("probes", [])
        if (_finite(entry["locked_until"]) is None or not isinstance(entry["failures"], list)
                or not isinstance(entry["probes"], list)
                or isinstance(entry["lockouts"], bool) or not isinstance(entry["lockouts"], int)
                or not 0 <= entry["lockouts"] <= 64
                or any(_finite(t) is None for t in entry["failures"])):
            return None
        return entry

    @staticmethod
    def _recent(entry: dict, now: float) -> list:
        return [t for t in entry["failures"] if now - t < WINDOW_SECONDS]

    @staticmethod
    def _state(entry: dict) -> dict:
        return {"failures": len(entry["failures"]), "locked_until": entry["locked_until"],
                "lockouts": entry["lockouts"]}

    @staticmethod
    def _lock_now(entry: dict, now: float) -> None:
        lock = min(MAX_LOCKOUT_SECONDS, LOCKOUT_SECONDS * (2 ** entry["lockouts"]))
        entry["locked_until"] = max(float(entry["locked_until"]), now + lock)
        entry["lockouts"] += 1
        entry["failures"] = []

    # ------------------------------------------------------------ API
    def check(self, identity_id: str) -> None:
        data = self._load()
        if data is None:
            raise LockedOut(identity_id, None)
        if identity_id not in data["identities"]:
            return
        entry = self._entry(data, identity_id)
        if entry is None:
            raise LockedOut(identity_id, None)
        left = float(entry["locked_until"]) - self.clock()
        if left > 0:
            raise LockedOut(identity_id, left)

    def begin(self, identity_id: str) -> dict:
        """Refuse a locked identity; otherwise charge this attempt as a failure."""
        with self._locked(identity_id):
            data = self._load()
            if data is None:
                raise LockedOut(identity_id, None)
            entry = self._entry(data, identity_id)
            if entry is None:
                raise LockedOut(identity_id, None)
            now = self.clock()
            left = float(entry["locked_until"]) - now
            if left > 0:
                raise LockedOut(identity_id, left)
            recent = self._recent(entry, now)
            if len(recent) >= MAX_FAILURES:
                self._lock_now(entry, now)
                self._save(data)
                raise LockedOut(identity_id, float(entry["locked_until"]) - now)
            recent.append(now)
            entry["failures"] = recent
            self._save(data)
            return self._state(entry)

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

    def finish(self, identity_id: str, matched: bool, digests: dict = None) -> dict:
        """Settle the attempt begin() charged and remember the probe fingerprints."""
        with self._locked(identity_id):
            data = self._load()
            if data is None:
                raise LockedOut(identity_id, None)
            entry = self._entry(data, identity_id)
            if entry is None:
                raise LockedOut(identity_id, None)
            now = self.clock()
            if matched:
                entry["failures"], entry["lockouts"] = [], 0
            else:
                entry["failures"] = self._recent(entry, now)
                if len(entry["failures"]) >= MAX_FAILURES:
                    self._lock_now(entry, now)
            if digests:
                probes = [p for p in entry["probes"] if p not in digests.values()]
                probes.extend(digests.values())
                entry["probes"] = probes[-HISTORY_SIZE:]
            self._save(data)
            return self._state(entry)

    def reset(self, identity_id: str) -> None:
        with self._locked(identity_id):
            data = self._load()
            if data is None:
                data = {"format": FORMAT, "identities": {}}
            old = data["identities"].get(identity_id)
            probes = old.get("probes") if isinstance(old, dict) else None
            data["identities"][identity_id] = {
                "failures": [], "locked_until": 0.0, "lockouts": 0,
                "probes": probes if isinstance(probes, list) else [],
            }
            self._save(data)
