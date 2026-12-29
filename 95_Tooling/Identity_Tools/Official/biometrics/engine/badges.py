"""
File: biometrics/engine/badges.py

Purpose
-------
Links badge codes (barcodes, QR codes, card numbers) to enrolled identities,
so a person can scan their badge and then present biometrics instead of
typing an identity ID. The badge says who someone claims to be; the
biometrics decide whether it is them. A badge alone never verifies anyone.

Codes are never stored. Each is kept as HMAC-SHA256 under the keyring
master key, so the badge file reveals neither badge numbers nor which code
belongs to whom without the passphrase, and cannot be used to look a badge
up offline.

Public interface:
- class BadgeError(ValueError) -- Bad code, unknown identity, badge already
  linked elsewhere, or a damaged badge file.
- class BadgeMap(path) -- link(identity_id, code, master_key),
  unlink(identity_id), lookup(code, master_key), counts().
- normalise(code) -- The form a code is compared in.

Communication / relationships
-----------------------------
Standard library: hashlib, hmac, json, os, pathlib.
Imported by: biometrics/app.py (badge link/unlink/list, verify --badge-*).
Covered by tests: biometrics/tests/test_badges.py.

Settings / parameters
---------------------
- MAX_CODE_LENGTH = 4096 -- Longer codes are refused.
- MAX_BADGES_PER_IDENTITY = 16

Edge cases
----------
- Codes are compared after trimming surrounding whitespace; case is kept,
  because many badge formats are case-sensitive.
- Linking a code already linked to the same identity is a no-op; to a
  different identity it is refused.
- The file is written to a temporary name and renamed, so a crash leaves
  the old or the new file, never half of one.
- A file that does not parse, or holds the wrong shapes, raises BadgeError
  rather than being silently replaced.

Known limitations
-----------------
- Changing the keyring master key makes existing links unreadable; badges
  must then be linked again.
- A badge is something you have, not something you are: copying a barcode
  is easy, which is why it only selects the identity.

Examples
--------
::

    badges = BadgeMap(settings.DATA_DIR / "badges.json")
    badges.link("alice", "]C1EMP-00042", master_key)
    badges.lookup("]C1EMP-00042", master_key)   # -> "alice"
"""

import hashlib
import hmac
import json
import os
from pathlib import Path

MAX_CODE_LENGTH = 4096
MAX_BADGES_PER_IDENTITY = 16
FORMAT = "brisart-identity-badges-v1"


class BadgeError(ValueError):
    """Raised for an unusable badge code or badge file."""


def normalise(code: str) -> str:
    if not isinstance(code, str):
        raise BadgeError("badge code must be text.")
    code = code.strip()
    if not code:
        raise BadgeError("badge code is empty.")
    if len(code) > MAX_CODE_LENGTH:
        raise BadgeError(f"badge code is longer than {MAX_CODE_LENGTH} characters.")
    if any(ord(c) < 32 or ord(c) == 127 for c in code):
        raise BadgeError("badge code contains control characters.")
    return code


def _tag(code: str, master_key: bytes) -> str:
    if not isinstance(master_key, (bytes, bytearray)) or len(master_key) < 16:
        raise BadgeError("a master key of at least 16 bytes is needed.")
    return hmac.new(bytes(master_key), b"identity-tools badge v1\x00" + normalise(code).encode("utf-8"),
                    hashlib.sha256).hexdigest()


class BadgeMap:
    """Badge links stored in one JSON file."""

    def __init__(self, path):
        self.path = Path(path)

    def _load(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise BadgeError(f"{self.path.name} cannot be read: {exc}") from exc
        links = data.get("links") if isinstance(data, dict) and data.get("format") == FORMAT else None
        if not isinstance(links, dict) or not all(
                isinstance(k, str) and len(k) == 64 and isinstance(v, str) for k, v in links.items()):
            raise BadgeError(f"{self.path.name} is not a badge file of this version or is damaged.")
        return links

    def _save(self, links: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        temp.write_text(json.dumps({"format": FORMAT, "links": links}, indent=1, sort_keys=True),
                        encoding="utf-8")
        os.replace(temp, self.path)

    def link(self, identity_id: str, code: str, master_key: bytes) -> bool:
        """Link ``code`` to ``identity_id``. Returns False if it was already linked to it."""
        if not isinstance(identity_id, str) or not identity_id:
            raise BadgeError("identity ID is empty.")
        links = self._load()
        tag = _tag(code, master_key)
        owner = links.get(tag)
        if owner == identity_id:
            return False
        if owner is not None:
            raise BadgeError("this badge is already linked to another identity; unlink it there first.")
        if sum(1 for v in links.values() if v == identity_id) >= MAX_BADGES_PER_IDENTITY:
            raise BadgeError(f"{identity_id!r} already has {MAX_BADGES_PER_IDENTITY} badges.")
        links[tag] = identity_id
        self._save(links)
        return True

    def unlink(self, identity_id: str) -> int:
        """Remove every badge of ``identity_id``; returns how many were removed."""
        links = self._load()
        kept = {k: v for k, v in links.items() if v != identity_id}
        removed = len(links) - len(kept)
        if removed:
            self._save(kept)
        return removed

    def lookup(self, code: str, master_key: bytes):
        """The identity ID linked to ``code``, or None."""
        return self._load().get(_tag(code, master_key))

    def counts(self) -> dict:
        """``{identity_id: number of badges}``; codes are not recoverable."""
        result = {}
        for owner in self._load().values():
            result[owner] = result.get(owner, 0) + 1
        return result
