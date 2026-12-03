# BrisartSecurityResearch

Pure-Python research into custom cryptographic constructions and a hardened, SQX-style secure archiver, built for offline and air-gapped environments. Part of the Brisart Research Archive (`97_Encryption`).

> [!WARNING]
> **This is experimental research software.** BSR2 is a custom construction. It has had no independent cryptanalysis, formal verification, certification, or production security review. The project's own first-pass analysis ([`CRYPTANALYSIS.md`](CRYPTANALYSIS.md)) found that the BSR2 permutation is not one-to-one: different inputs can give the same output. No attack on the encryption formats has been shown, but nothing built on it has been analysed beyond statistical and structural checks. Passing tests does not show the code is secure. Do not use it as the only protection for credentials, personal data, recovery secrets, regulated data, or anything valuable.

## Current Status

```text
Project release:          0.5.0-alpha
Release name:             BSR2 Alpha 4
Permutation:              BSR2-P1024 (unchanged since Alpha 2)
Recommended formats:      Sealed message v3 (BSR2-S64-SIV)
                          Stream v1 (BSR-STREAM-1)
                          Archive v1 (Brisart Secure Archive, .bsa)
Legacy format:            Envelope v2 (BSR2-ARX-SPONGE-ETM), still supported
Public-key signatures:    Ed25519 (RFC 8032), a standard algorithm, not BSR2 (added in 0.4.1)
Ways to use it:           a window (python run.py) and a command line
Dependencies:             Python 3.10+ standard library only (the window uses
                          tkinter, which ships with Python on Windows and macOS)
Production ready:         No
Independently reviewed:   No
```

The release number, the permutation, and each container format have separate version numbers. `version.py` is the single source of truth for all of them.

## What 0.4.0 Adds

| Capability | Where | Summary |
|---|---|---|
| Rate-64 sponge | `brisart_security/sponge.py` | Incremental absorb/squeeze over the frozen permutation, with hash, MAC, keystream, and multi-key derivation. One permutation call per 64 keystream bytes, versus about 12 in the legacy stream. |
| Sealed messages v3 | `brisart_security/aead.py` | Binary, key-committing, nonce-misuse-resistant AEAD (SIV). Supports associated data, Padmé/block padding, and armored text. |
| Chunked streams | `brisart_security/stream.py` | Encrypts inputs of any size. Detects reordering, dropped or duplicated chunks, truncation, and appended data. |
| Memory-hard KDF | `brisart_security/kdf.py` | BSR2-MHF-1, a scrypt-style construction with write-back, NFC password normalisation, and limits on header-supplied parameters. |
| Recovery records | `brisart_security/recovery.py` | Interleaved XOR parity that can repair burst damage without the key. Records can be internal or external (`.bsrr`). |
| Secure archive | `brisart_security/archive.py` | Multi-file archives with per-file or solid compression (store/deflate/lzma) and an encrypted directory. Adds comments, recovery data, repair, multi-volume split/join, and hardened extraction. |
| Key files | `brisart_security/keys.py` | Integrity-checked BSR2-KEYFILE v1 with fingerprints, created with owner-only permissions. |
| Command line | `cli.py` | Single entry point for every feature above, plus `selftest`. |

The 0.4.0 changes also harden the existing core: argument validation is stricter, the DRBG gains fork detection and refuses to be cloned, short entropy requests no longer fail at random, and the permutation runs about 1.7× faster with bit-identical output. See [`CHANGELOG.md`](CHANGELOG.md) for the full file-by-file record.

## What 0.4.1 Adds

| Capability | Where | Summary |
|---|---|---|
| Ed25519 signatures | `brisart_security/signature.py` | RFC 8032 PureEdDSA in pure Python: key generation from `brisart_security/entropy.py`, deterministic signing, and strict verification (canonical encodings, S below the group order, small-order public keys refused). Reproduces the RFC 8032 test vectors. It is a standard algorithm, not a BSR2 construction, and it has no key file, password protection, or command line here. Used by `98_Tooling/Entitle`. |

No wire format, vector file, or existing module changed in 0.4.1.

## What 0.5.0 Adds

| Change | Where | Summary |
|---|---|---|
| A window | `gui/` | `python run.py` (or a double-click on `run.py`) opens a window: choose a key file or type a password, then click Encrypt Files, Decrypt Files, Archive Folder, Extract Archive, or Check Archive. The work runs in the background and each file is listed as it finishes. |
| Faster encryption and decryption | `brisart_security/primitives.py`, `sponge.py` | The permutation runs as compiled straight-line code with bit-identical output: sealing, streams, and archives are about 36 to 43 percent faster than in 0.4.1, and password derivation takes 28 percent less time (see Performance). |
| One owner per job | `brisart_security/stream.py`, `atomic_file.py` | Encrypted files (`encrypt_file`, `decrypt_file`) and the password-file format live in the library, so the window and the command line make the same files; every output file is written completely or not at all by one module. |
| Folder layout | `run.py`, `cli.py`, `version.py`, `brisart_security/`, `gui/` | The library is one package; the top of the folder holds only the three files every Brisart project has. |
| Bug fixes | | Eight, from a seal that always failed near the 16 MiB limit to a key file that a failed `keygen --overwrite` could destroy; see [`CHANGELOG.md`](CHANGELOG.md). |

No algorithm, wire format, or known-answer vector changed: files from 0.4.1 open in 0.5.0 and the other way round.

## Architecture

```text
         run.py -> gui/window.py -> gui/actions.py   (no arguments: the window)
         run.py -> cli.py                            (with a command)
                     (version.py: release record, read by both front ends)
                              |
          +-------------------+--------------------+
          |                   |                    |
     archive.py            keys.py          envelope.py  drbg.py
     |   |   |   \                            (legacy v2)
     |   |   |    recovery.py                     |          |
     |   |   kdf.py                               |          |
     |   stream.py (+ password streams)           |          |
     aead.py   \                                  |          |
         \      \                                 |          |
          +------+---- sponge.py (BSR2-S64)       |          |
                          |                       |          |
                  primitives.py (BSR2 permutation, legacy rate-32 modes)
                          |
                  entropy.py (OS randomness boundary, health checks)

  signature.py (Ed25519) uses entropy.py only.
  atomic_file.py writes every output file for keys.py, stream.py, archive.py,
  and cli.py; stream.py's encrypt_file and decrypt_file serve both front ends.
```

Every module below the two front ends is in the `brisart_security/` package. The package never imports `cli.py`, `gui/`, or `version.py`, so it can be used as a library on its own.

The layers are:

1. **Core:** `brisart_security/primitives.py` holds the frozen permutation and the legacy rate-32 modes. Their outputs are pinned by known-answer vectors.
2. **v3 modes:** `brisart_security/sponge.py` builds the rate-64 sponge on that permutation.
3. **Formats:** the sealed message, stream, KDF, and recovery record modules.
4. **Applications:** the archive, key files, and encrypted files in the package; the window (`gui/`) and the command line (`cli.py`) outside it.

`brisart_security/entropy.py` is the only module that reads non-deterministic randomness.

## Quick Start

### The window

```bash
python run.py
```

Or double-click `run.py`. Under **Protection**, choose a key file (or click **New key file...** to make one) or switch to **Password** and type it twice. Then click **Encrypt files...** and pick files: each becomes `<file>.bsrs` beside it. **Decrypt files...** turns `<file>.bsrs` back into `<file>`. **Archive folder...** packs a folder into one `.bsa` archive, **Extract archive...** unpacks one, and **Check archive...** authenticates every file in one without writing anything. Nothing is replaced unless **Replace existing files** is ticked. Files made in the window open with the command line and the other way round.

### The command line

`python run.py <command>` runs a command from any working directory: from this folder, or as `python path/to/Official/run.py <command>` from anywhere else.

```bash
python run.py selftest
python run.py keygen lab.key --label "lab key"
python run.py fingerprint lab.key
```

### Files

```bash
python run.py encrypt notes.txt notes.bsrs --key-file lab.key
python run.py decrypt notes.bsrs notes.txt.out --key-file lab.key

# password mode (prompted, or --password-env NAME for scripts)
python run.py encrypt notes.txt notes.pw --password-prompt
```

Decryption writes to a temporary file and only renames it into place once the whole input has authenticated. A failed decryption leaves no output behind.

### Sealed messages

```bash
python run.py seal secret.txt secret.asc --key-file lab.key --armor
python run.py unseal secret.asc secret.out --key-file lab.key
```

### Archives

```bash
python run.py archive create lab.bsa data/ --key-file lab.key --comment "run 42" --recovery 5
python run.py archive list lab.bsa --key-file lab.key
python run.py archive test lab.bsa --key-file lab.key
python run.py archive extract lab.bsa restored/ --key-file lab.key

# damage tolerance (repair does not need the key)
python run.py archive rr lab.bsa lab.bsrr --percent 10
python run.py archive repair damaged.bsa fixed.bsa --external lab.bsrr

# volumes
python run.py archive split lab.bsa --size 1048576
python run.py archive join lab-joined.bsa lab.bsa.001 lab.bsa.002 lab.bsa.003
```

Useful options include `--solid` (compress all files as one block), `--compression store|deflate|lzma`, `--kdf-memory BLOCKS` for password archives, and `--overwrite`. The CLI never overwrites an existing file unless you pass `--overwrite`.

### Library use

```python
from brisart_security.aead import seal, unseal
from brisart_security.archive import build_archive, ArchiveReader

key = bytes(range(32))  # use brisart_security.keys.generate_key() in practice
blob = seal(key, b"secret", "notes:1", associated_data=b"header", padding="padme")
assert unseal(key, blob, "notes:1", associated_data=b"header") == b"secret"

archive = build_archive([("a/b.txt", b"alpha", 0, "comment")], key=key, recovery_percent=5)
assert ArchiveReader(archive, key=key).read("a/b.txt") == b"alpha"
```

## Security Model

| Threat or failure | Handling in 0.4.0 |
|---|---|
| DRBG restart or reused DRBG state | The legacy envelope XORs DRBG output with OS entropy (Alpha 3). The v3 formats do the same and are also nonce-misuse resistant. |
| OS entropy failure **and** replayed DRBG | v3 keeps different messages on different keystreams. Only identical messages produce identical output. |
| Tampering, truncation, reordering | SIV tags cover every v3 byte. Chunk index and final flag are authenticated. Archive preamble is bound as associated data. |
| Wrong key, or key substitution | Explicit 32-byte key commitment in every v3 header. The archive has a key check. |
| Hostile headers (DoS) | KDF memory, chunk size, directory size, entry count, and unpacked size are capped before any work starts. Decompression is bounded by the authenticated size. |
| Path traversal and overwrite attacks | Names are validated on create and on extract. Resolved paths must stay inside the destination. Symlinked parents are refused. No overwrite without opt-in. Outputs are written atomically. |
| Accidental corruption | Recovery records repair damage without the key. Authentication is re-checked after repair. |
| Process fork | The DRBG destroys itself in a forked child. The entropy duplicate-detector resets. |
| Forged or altered issuer-signed files (0.4.1) | Ed25519 verification needs only a public key, so a verifier cannot sign. The sealed, stream, and archive formats do not use it and stay shared-key. |

**Out of scope:** side channels (CPython is not constant-time; MHF indexing depends on secret data), a full machine-state rollback that also replays OS randomness, public-key authenticity for the sealed, stream, and archive formats (they are shared-key only; `brisart_security/signature.py` is a separate module), and any cryptographic strength claim for the custom constructions. See [`SECURITY.md`](SECURITY.md).

## Repository Layout

```text
Official/
├── run.py              start here: python run.py (window) or python run.py <command>
├── cli.py              the command line (argparse, every command)
├── version.py          release and format version numbers
├── brisart_security/   the library: one module per construction or format
│   ├── primitives.py   permutation, legacy rate-32 modes, byte helpers
│   ├── sponge.py       BSR2-S64 rate-64 sponge
│   ├── entropy.py      OS randomness boundary
│   ├── drbg.py         legacy DRBG
│   ├── envelope.py     legacy v2 JSON envelope
│   ├── aead.py         v3 sealed messages
│   ├── stream.py       BSR-STREAM-1
│   ├── kdf.py          BSR2-MHF-1
│   ├── recovery.py     BSRR-1 recovery records
│   ├── keys.py         BSR2-KEYFILE
│   ├── signature.py    Ed25519
│   ├── archive.py      Brisart Secure Archive (.bsa)
│   └── atomic_file.py  every output file: written completely or not at all
├── gui/                the window
│   ├── window.py       layout, dialogs, and the worker thread
│   └── actions.py      what each button does, through the library
├── tests/              unit tests and the two frozen vector files they read
├── tools/              generators (BSR2 parameters, both vector files) and the benchmark
├── research/           the observational research suite and its config
├── docs/               this README, DESIGN, FORMATS, SECURITY, TESTING, CHANGELOG
└── audio/              transcript of the v1 architecture recording
```

The research suite writes `research/results/` on demand.

## Validation

```bash
python -m unittest discover -s tests -v
python research/run_research_suite.py
python run.py selftest
python tools/benchmark.py
```

In 0.4.0 these ran on CPython 3.12 (Linux) with the following results: 175 tests, `OK`, in about 80 seconds; 19 of 19 research checks passed plus 3 benchmarks in about 90 seconds; and 6 of 6 self-test checks passed. In 0.4.1 the same sequence gave 193 tests, `OK` (the 175 above plus 18 for Ed25519), 19 of 19 research checks plus 3 benchmarks, and 6 of 6 self-test checks. 0.5.0 gives 235 tests, `OK`, with the same research and self-test results. Most of the unit-test time is the legacy 10,000-iteration KDF in `tests/test_legacy_core.py`. [`TESTING.md`](TESTING.md) describes each layer and the vector policy.

## Performance

Everything is pure Python, and nearly all of the time (over 99 percent of a seal) is the BSR2 permutation: a sealed message or a stream chunk costs two permutation calls per 64 bytes (the authentication pass and the keystream). `python tools/benchmark.py` measures every row below; 0.4.1 and 0.5.0 were run alternately twice on the same machine (CPython 3.12, Linux, 64 KiB of random data, best of 3 runs, the better of the two runs shown):

| Operation | 0.4.1 | 0.5.0 |
|---|---|---|
| Permutation (32 rounds) | 875 µs | 642 µs |
| Seal (encrypt) | 33.4 KiB/s | 46.0 KiB/s |
| Unseal (decrypt) | 32.9 KiB/s | 44.9 KiB/s |
| Stream encrypt | 29.4 KiB/s | 40.2 KiB/s |
| Stream decrypt | 30.5 KiB/s | 43.5 KiB/s |
| Archive build (encrypt) | 31.8 KiB/s | 45.5 KiB/s |
| Archive read (decrypt) | 31.8 KiB/s | 45.1 KiB/s |
| BSR2-MHF-1 default (1 MiB) | 4.75 s | 3.40 s |

The release machine is shared, and single runs of the same release differ by up to 10 percent. These are research speeds: a 10 MiB file takes about four minutes. Use the archive for documents and datasets, not multi-gigabyte media.

## Compatibility

- Every BSR2 Alpha 2/3 envelope still decrypts. The v2 encrypt path still produces v2 envelopes. The frozen legacy vectors pass unchanged.
- The legacy rate-32 hash, MAC, stream, KDF, and DRBG produce bit-identical output.
- The v3, stream, archive, KDF, and key-file formats are new. Earlier releases cannot read them.
- BSR1 material is still incompatible and should stay in its own archive.
- **0.5.0 moved the code, not the formats.** The modules are now `brisart_security/<name>.py` instead of `brisart_security_<name>.py` at the top, so library imports change from `from brisart_security_aead import seal` to `from brisart_security.aead import seal` (and `import brisart_security_signature` to `from brisart_security import signature`). The command line is `python run.py` instead of `python brisart_security_cli.py`. Every byte format, vector, and command is unchanged. Code outside this folder that imports the old module names, such as `98_Tooling/Entitle`, must update its imports.

## Documentation

- [`DESIGN.md`](DESIGN.md): constructions, layering, and design rationale
- [`FORMATS.md`](FORMATS.md): byte-level layouts for every format
- [`TESTING.md`](TESTING.md): test layers, vector policy, release checks
- [`SECURITY.md`](SECURITY.md): security posture and reporting
- [`CRYPTANALYSIS.md`](CRYPTANALYSIS.md): what has been measured about BSR2, what was found, and what is unknown
- [`CHANGELOG.md`](CHANGELOG.md): release history

How the BSR2 parameters are generated is documented in the header of `tools/generate_bsr2_parameters.py`, and `tests/test_bsr2_parameters.py` checks that the embedded tables match it.

## Licensing

This project is part of the Brisart ecosystem. Licensing terms and ecosystem policies are maintained by the BrisartLicensing project.
