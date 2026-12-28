# Common Utilities

Shared standard-library utilities for persistence, fingerprints, timestamps,
and integrity checkpoints.

These modules do not implement identity authorization or cryptographic
confidentiality.

## Atomic writes

`atomic_io.py` provides byte, text, and JSON writes through a temporary file followed
by `os.replace()`.

The temporary file is flushed and fsynced. Directory fsync is attempted where
supported.

This reduces exposure to partially written destination files. It does not
guarantee durability under every power failure, filesystem, storage device,
or operating-system condition.

It does not provide multi-file transactions, concurrent-writer locking,
lost-update prevention, or secure temporary-file erasure.

Vault files, biometrics keyrings and identity records, package files, reports,
and audit files are written through these helpers.

## File modes

`SENSITIVE_FILE_MODE` is `0o600`.

An optional `file_mode` sets POSIX permissions on the temporary file when it
is created, before any byte is written, and again after replacement.
Permission-setting failures after creation are swallowed.

The temporary file is created exclusively: an existing file, or a symbolic
link, at its name makes the write fail instead of being written through. Before
1.10.6 the temporary file used normal process creation permissions and was
tightened only after replacement (`LTS-2028-1.3-SEC-7`). Vault files,
keyrings, identity records, decrypted files, package files, audit entries,
biometric reports, and the integrity ledger are written with
`SENSITIVE_FILE_MODE`.
Windows POSIX-mode checks do not enforce Windows ACLs.

`warn_if_permissive()` is advisory, not access-control enforcement.

## Bundle restore

`bundle_extract.py` provides `extract_archive()` and `write_single_file()`,
which the Vault and Biometrics restores use to write a decrypted bundle back
to disk. Before anything is written, every entry is checked: an unsafe name,
a target that already exists, or a path through a symbolic link or junction
inside the output folder refuses the whole restore. On Windows a name Windows cannot store safely (`:`, device names such as `NUL`, trailing dots or spaces, `<>"|?*`) refuses it too. Each file is then created
exclusively and owner-only (`0o600`; folders `0o700`), and a failure partway
removes everything the restore wrote.

## SHA-256 fingerprints

`hashing.py` provides `sha256_bytes()` and incrementally read `sha256_file()`.

An unkeyed fingerprint detects differences relative to a trusted expected
value. It does not authenticate an author or protect a secret.

A plaintext fingerprint can reveal that data matches a known candidate.

## Integrity ledger

`integrity_ledger.py` records file checkpoints in an external JSON ledger.

Each checkpoint records a file fingerprint, size, timestamp, and associated
metadata. Entries are linked by unkeyed hashes.

The ledger can show a changed file state if a checkpoint captures that state.
It cannot observe a change and exact reversion entirely between checkpoints.

Chain verification checks internal consistency. It does not prove authorship,
completeness, or resistance to a party able to rewrite the ledger and recompute
its hashes. A valid-prefix truncation can remain internally consistent.

Store trusted checkpoints or ledger copies outside the same writable trust
boundary as the monitored files.

The module does not schedule itself. The standalone interface is
`tools/integrity_checkpoint.py`.

See [Integrity ledger](../docs/INTEGRITY_LEDGER.md).

## UTC timestamps

`timestamps.py` provides:

- `utc_now()`: ISO-8601 UTC timestamp to second precision.
- `utc_now_iso`: alias of `utc_now`.
- `filename_timestamp()`: filename-safe UTC timestamp to second precision.
- `microsecond_timestamp()`: filename-safe UTC timestamp with microseconds.

These use the local system clock. They are not trusted external time evidence
or a uniqueness guarantee.

## Design boundary

Shared utilities remain application-neutral.

Tool-specific validation, authorization, and storage rules belong in the
corresponding application modules.

## Tests

- `common/tests/test_common_utils.py`
- `common/tests/test_integrity_ledger.py`

Regression tests do not establish every filesystem's durability or turn an
unkeyed ledger into authenticated historical evidence.
