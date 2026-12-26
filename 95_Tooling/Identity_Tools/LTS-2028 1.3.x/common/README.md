# Common Utilities

Shared standard-library utilities for application persistence, fingerprints,
and timestamps.

These modules do not implement identity authorization or cryptographic
confidentiality.

## Atomic writes

`atomic_io.py` provides:

- `atomic_write_text()`
- `atomic_write_json()`
- `warn_if_permissive()`
- `SENSITIVE_FILE_MODE`

Writes use a temporary file in the destination directory, flush and fsync that
file, then replace the destination with `os.replace()`.

Directory fsync is attempted where supported.

This reduces exposure to partially written destination files. It does not
guarantee durability under every power failure, filesystem, storage device,
or operating-system condition.

It also does not provide:

- Multi-file transactions.
- Concurrent-writer locking.
- Lost-update prevention.
- Secure temporary-file erasure.

Vault files, biometrics keyrings and identity records, package files, reports,
and audit files are written through these helpers.

## File modes

An optional `file_mode` sets POSIX permissions on the temporary file when it
is created, before any byte is written, and again after replacement.

`SENSITIVE_FILE_MODE` is `0o600`.

The temporary file is created exclusively: an existing file, or a symbolic
link, at its name makes the write fail instead of being written through. Before
1.3.15 and 1.4.6 the temporary file used the process's normal creation
permissions and was tightened only after replacement (`LTS-2028-1.3-SEC-7`).
Vault files, keyrings, and identity records are written with
`SENSITIVE_FILE_MODE`.

Windows POSIX-mode checks do not enforce Windows ACLs.

`warn_if_permissive()` prints an advisory for permissive POSIX modes. It is not
an access-control enforcement mechanism.

## SHA-256 fingerprints

`hashing.py` provides:

- `sha256_bytes()`
- `sha256_file()`

File hashing reads incrementally rather than loading the complete file.

An unkeyed fingerprint can detect a mismatch against a trusted expected value.
It does not authenticate an author or protect a secret.

A plaintext fingerprint can also reveal that data matches a known candidate.
Do not assume fingerprints are always non-sensitive.

## UTC timestamps

`timestamps.py` provides:

- `utc_now()`: ISO-8601 UTC timestamp to second precision.
- `utc_now_iso`: alias of `utc_now`.
- `filename_timestamp()`: filename-safe UTC timestamp to second precision.
- `microsecond_timestamp()`: filename-safe UTC timestamp with microseconds.

Timestamps come from the local system clock. They are not trusted external
time evidence or a guarantee of uniqueness.

## Design boundary

Common utilities remain application-neutral.

Tool-specific validation, authorization, and storage rules belong in the
corresponding application modules rather than being hidden inside shared
helpers.

## Tests

`common/tests/test_common_utils.py` exercises shared utility behavior.

Tests do not establish every filesystem's crash durability or permission
semantics.
