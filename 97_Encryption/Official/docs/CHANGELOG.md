# Changelog

All notable changes to BrisartSecurityResearch are recorded here.

This is experimental research software. A changelog entry records implementation history and design evolution. It does not imply cryptographic validation, certification, production approval, or security guarantees.

## [0.5.0-alpha] - 2026-12-03 — A Window, Faster Encryption, and a Clean Layout

BrisartSecurityResearch now has a window. `python run.py`, or a double-click on `run.py`, opens it: choose a key file or type a password, then click Encrypt Files, Decrypt Files, Archive Folder, Extract Archive, or Check Archive and pick what to work on. The work runs in the background while the window lists each file as it finishes. The window and the command line call the same library functions, so they make and read the same files.

Encryption and decryption are faster: sealing, streams, and archives by about 36 to 43 percent over 0.4.1, and password derivation takes about 28 percent less time. Nearly all of the toolkit's time is in the BSR2 permutation, which now runs as compiled straight-line code with bit-identical output. Eight bugs are fixed, among them a seal that always failed near the documented 16 MiB limit, a `keygen --overwrite` that could destroy the old key, command-line outputs that a power cut could empty, and archives whose extraction stopped half way. The folder has the layout every Brisart project uses: `run.py`, `cli.py`, and `version.py` at the top, the library as the `brisart_security` package, the window in `gui/`, and no `__init__.py` files. Every file format and every output file now has exactly one owner in the library.

The release also adds `docs/CRYPTANALYSIS.md`, the project's own first-pass analysis of BSR2. It finds that the BSR2 permutation is not one-to-one: different inputs can give the same output after all 32 rounds. No attack on any encryption format follows from that so far, and nothing was changed to address it, because a fix changes every output. No algorithm, wire format, or known-answer vector changed.

Compatibility, read this first. Every file made by 0.4.1 opens in 0.5.0 and every file made by 0.5.0 opens in 0.4.1: sealed messages, encrypted files (key file or password), archives, recovery records, volumes, and key files. What changes is how the code is reached. Library imports change from `from brisart_security_aead import seal` to `from brisart_security.aead import seal`, and from `import brisart_security_signature as ed25519` to `from brisart_security import signature as ed25519`; `98_Tooling/Entitle` imports the signature module under its old name and must update that import. The command line is `python run.py <command>` instead of `python brisart_security_cli.py <command>`, and `python run.py` with no command now opens the window instead of printing usage. Tests are started with `python -m unittest discover -s tests` (add `-p test_x.py` for one file), not `python -m unittest tests.test_x`. `hash --length` accepts 1 to 1024. An archive holding both a member and another member below it as a folder (`a` and `a/b`) can no longer be opened; no release could extract one. Research reports go to `research/results/` instead of `results/`.

### Added

- **The window** (`gui/window.py`, `gui/actions.py`, new). A tkinter window, so nothing needs installing on Windows or macOS. **Protection** holds a key file (loaded when chosen, with its fingerprint shown; **New key file...** makes one and reminds you to keep a copy) or a password (typed twice; **Show** reveals it). **Encrypt files...** turns each chosen file into `<file>.bsrs` beside it; **Decrypt files...** turns `<file>.bsrs` back into `<file>` (or `<file>.decrypted` for other names); **Archive folder...** packs a folder into a `.bsa` archive; **Extract archive...** unpacks one into a chosen folder; **Check archive...** authenticates every member without writing anything. Nothing is replaced unless **Replace existing files** is ticked. The work runs on a worker thread: the buttons are disabled meanwhile, a progress bar runs, and the Activity log lists every file as it finishes, including the ones that failed and why, while the rest of a batch carries on. Decrypting offers both the loaded key and the typed password, because the file itself says which it needs. An unexpected error is shown and the window stays usable, closing during work asks first, and on Windows the window is DPI aware so text is sharp on scaled displays. `gui/actions.py` is what each button does, without any tkinter, and `gui/window.py` is the layout, dialogs, and worker thread.
- **`python run.py` opens the window** (`run.py`). With a command it runs the command line as before. On a Python without tkinter (some minimal Linux installs), it says the window needs tkinter, points to `python run.py --help`, and exits with status 2.
- **Encrypted files in the library** (`brisart_security/stream.py`). `encrypt_file` and `decrypt_file` turn a file into an encrypted file and back with a key or a password, writing the output completely or not at all; `file_needs_password` tells the two kinds apart; `FILE_CONTEXT` is the context every encrypted file is bound to. They were part of `cli.py` before, so only the command line could make or open these files; now the window and the command line both call them. `FILE_CONTEXT` keeps the value the command line always used, `"bsr2-cli:file"`, because a file decrypts only under the context it was encrypted with. `decrypt_file` names the missing credential ("this file is password protected", "this file was encrypted with a key file") before deriving anything or creating the output.
- **One file writer** (`brisart_security/atomic_file.py`, new). `atomic_writer` and `write_atomically` write to a hidden `.<name>.<random>.partial` file beside the target, flush and fsync it, and rename it over the target; any failure removes the temporary file and leaves the old file as it was, a folder is never replaced, and new files are created owner-only. Key files, archives, recovery records, volumes, extracted members, encrypted files, and every command-line output go through it. It replaces three separate implementations in `keys.py`, `archive.py`, and `cli.py`, one of which (the command line's) did not flush to disk.
- **`run.py`**, the one command to run: it checks for Python 3.10 or newer, puts the project folder on `sys.path`, and starts the window or the command line, from any working directory.
- **`tools/benchmark.py`**, which measures the permutation, seal and unseal, stream encrypt and decrypt, archive build and read, and one default password derivation, and checks every round trip before it reports a speed.

### Changed

- **Folder layout.** The fourteen `brisart_security_*.py` modules at the top of the folder became the `brisart_security` package (`brisart_security/<name>.py` for aead, archive, drbg, entropy, envelope, kdf, keys, primitives, recovery, signature, sponge, and stream). `brisart_security_cli.py` is now `cli.py` and `brisart_security_version.py` is now `version.py`. The README moved to `docs/README.md`, so the top of the folder holds only `run.py`, `cli.py`, and `version.py`. The vector generators moved from `tests/` to `tools/`, next to the parameter generator and the benchmark. `tests/test_brisart_security.py` is now `tests/test_legacy_core.py` and `tests/test_brisart_security_signature.py` is now `tests/test_signature.py`, named for what they test. The research suite writes `research/results/`.
- **No `__init__.py` files.** `brisart_security` and `gui` import as namespace packages. Tests are started with `discover -s tests`, which imports each file as a top-level module, because a dotted name such as `tests.test_recovery` can resolve to an unrelated installed package called `tests` (it did on the release machine). `tests/test_bsr2_parameters.py` loads `tools/generate_bsr2_parameters.py` by its path for the same reason.
- **Every file format has one owner in the library.** The password-file format (`"BSRPW001"` | BSR2-MHF-1 parameter block | stream) moved from `cli.py` into `brisart_security/stream.py` as `encrypt_password_stream`, `read_password_header`, and `decrypt_password_stream`, with the byte layout unchanged; `read_password_header` refuses parameters above `max_memory_blocks` before any key derivation. `cli.py` now owns no file format and its `encrypt` and `decrypt` commands are a few lines each.
- **The library depends on no front end.** Nothing in `brisart_security/` imports `cli.py`, `gui/`, or `version.py`, so it can be used on its own; a test holds that boundary.
- **Documentation.** The README describes the window (Quick Start, What 0.5.0 Adds, the layout and architecture diagrams) and its Performance table compares 0.4.1 with 0.5.0. `CRYPTANALYSIS.md` is now in `docs/` and the README, `DESIGN.md`, `SECURITY.md`, and the headers of `primitives.py` and `sponge.py` link to it and state its finding; the link to `BSR2_PARAMETER_GENERATION.md`, which is not in this folder, says so. `FORMATS.md` gains an Encrypted files section. `TESTING.md` lists the new suites, gains a Speed section, and its release checklist now asks for the benchmark against the previous release, a manual look at the real window, and one changelog entry per release in this format. Every touched file's header describes what it now does, and this changelog uses the `[version] - date — title` format.
- **Cleanup.** `cli.py` no longer imports the unused `inspect_sealed`, `system_entropy`, `ENCODED_PARAMS_BYTES`, `read_password_header`, or `decrypt_password_stream`; `archive.py` no longer imports `io`; `archive._atomic_write`, `cli._atomic_output`, `cli._finish`, `cli.DEFAULT_FILE_CONTEXT`, and the writer inside `keys.save_keyfile` are gone.

### Fixed

- **Sealing near the 16 MiB limit always failed** (`brisart_security/sponge.py`). A sealed payload is the 8-byte length field plus the plaintext plus padding, but the sponge capped a keystream request at exactly 16 MiB, so plaintexts within 8 bytes of the limit (and with Padmé roughly 15.5 MiB and up) failed after the whole SIV pass, with an internal `BrisartPrimitiveError` that ended `seal` in a traceback. `MAX_S64_OUTPUT` is now 32 MiB; it is a guard, not part of any format.
- **Replacing a key file could destroy the old key** (`brisart_security/keys.py`). `save_keyfile(..., overwrite=True)` (`keygen --overwrite`) truncated the existing file before writing the new one, so a failed write left no key. A replacement is now written beside the old file, flushed, and renamed over it; a failed new key file is removed.
- **The command line rejected re-saved armor and crashed on bad input** (`cli.py`). An armored message saved again by Notepad (UTF-8 byte-order mark) or with leading blank lines was read as binary and rejected; it now unseals. Non-ASCII armor and `hash --length 0` (or a negative or huge length) crashed with tracebacks; they now fail with `error: ...` (exit 1) or a usage error (exit 2), and `--length` accepts 1 to 1024.
- **Command-line outputs could be lost to a power cut** (`cli.py`). `encrypt`, `decrypt`, `seal`, and `unseal` wrote to a temporary file and renamed it over the output without flushing it to disk first. After a power loss just after a command finished, the rename could survive while the data had not reached the disk, leaving an empty or partial file under the final name; with `--overwrite` on the input itself (encrypting a file in place) that was the only copy. Every output now goes through `brisart_security/atomic_file.py`, which fsyncs before the rename. The temporary file is also now hidden (`.<name>.<random>.partial`, as the archive and key-file writers already did) instead of `<name>.<random>.partial`.
- **A member that is also a folder broke extraction** (`brisart_security/archive.py`). `build_archive` accepted members such as `a` and `a/b` (or `x/y` and `X`). Extraction wrote `a` and then stopped with a raw `FileExistsError` when it needed `a` to be a folder, leaving a partial extraction. `_require_distinct_paths` now refuses such names (and case-insensitive duplicates, which were already refused) both when an archive is built and when a directory is read, so a hostile archive is refused before anything is extracted.
- **Extraction found obstacles only part way through** (`brisart_security/archive.py`). A folder where a member's file goes, or a file where a member needs a folder, was found only when that member was reached, after earlier members had been written (and even with `overwrite=True`, a folder in the way failed with a raw OSError). Extraction now checks every target before writing anything and refuses with `BrisartArchiveError`, naming the member and the path in its way.
- **Another archive's recovery record was reported as damage** (`brisart_security/archive.py`). A recovery record states the id of the archive it protects, but `repair_archive` never compared it, so an external record of a different archive was applied and the result reported as "N damaged chunk(s) cannot be repaired". It now compares the record's id with the ids the archive's intact preamble or footers state and refuses with "the external recovery record belongs to a different archive". A badly damaged archive whose preamble and both footers are unreadable is still repaired as before.
- **A refused split left a partial volume set** (`brisart_security/archive.py`). `split_volumes` checked each volume name only as it wrote it, so an existing `.003` stopped the split after `.001` and `.002` had been written. It now checks every name first and writes nothing when one is refused.

### Security

- **`docs/CRYPTANALYSIS.md`** (new). A first-pass analysis of 0.5.0 by the project itself, not an independent review. It replaces the earlier analysis document, which was never in this folder and had two statements that did not match the source; nothing from it is carried over without being measured again. Every measurement calls the library's own functions, with fixed seeds, in the same tree that passed the 235 unit tests.
- **BSR2-P1024 is not one-to-one** (`brisart_security/primitives.py`, found, not changed). The nonlinear layer `s_i = (t_i ^ rotl((t[i+1] & t[i+2]) ^ (~t[i+3] & t[i+5]), k_i)) + c_i` is not invertible: it sends both the all-zero and the all-ones state to the same value. Restricted to states whose words are all zeros or all ones, it has 45,664 outputs for 65,536 inputs and 23,139 colliding pairs. Each pair lifts through round 0 to two different 1024-bit inputs with identical outputs after 1 and after 32 rounds, in both the compiled and the loop form. Two of the pairs differ only in words 0–7, the BSR2-S64 rate. Using one against a mode would need the capacity to hold one specific value, and no way to reach it is known, so no attack on BSR2-S64, sealed v3, streams, archives, BSR2-MHF-1, the legacy modes, or the DRBG is shown. The generic sponge bound in `DESIGN.md` assumed an ideal permutation and is now marked as not applying. Making the layer invertible changes every output, so it belongs to a new permutation and new formats, not to 0.5.0.
- **Also measured, no defect found.** Every output bit depends on every input bit after 3 rounds and not after 2 (452 of 1,048,576 input-output pairs not reached), confirming the round-3 figure `kdf.py` cites for BSR2-MHF-1. Single-bit avalanche of `hash64`, `mac64` (message and key), and `keystream64` (nonce) averages 49.9–50.0% with the spread an ideal function gives, and three MiB-long keystreams pass monobit and byte χ² checks. These tests do not detect the collision above.

### Speed

`tools/benchmark.py` on 0.4.1 and 0.5.0, run alternately twice on the same machine (CPython 3.12, Linux, 64 KiB of random data, best of 3 runs each, the better of the two runs shown). 0.4.1 was measured with the same benchmark, its imports changed to the old module names:

| Operation | 0.4.1 | 0.5.0 | Change |
|---|---|---|---|
| Permutation (32 rounds) | 875 µs | 642 µs | 1.36× faster |
| Seal (encrypt) | 33.4 KiB/s | 46.0 KiB/s | +38% |
| Unseal (decrypt) | 32.9 KiB/s | 44.9 KiB/s | +36% |
| Stream encrypt | 29.4 KiB/s | 40.2 KiB/s | +37% |
| Stream decrypt | 30.5 KiB/s | 43.5 KiB/s | +43% |
| Archive build (encrypt) | 31.8 KiB/s | 45.5 KiB/s | +43% |
| Archive read (decrypt) | 31.8 KiB/s | 45.1 KiB/s | +42% |
| BSR2-MHF-1 default (1 MiB) | 4.75 s | 3.40 s | 28% less time |

The machine is shared and single runs of one release differ by up to 10 percent (one 0.5.0 run measured stream decrypt at 29.4 KiB/s), which is why the better of two runs is shown.

- **The permutation as straight-line code** (`brisart_security/primitives.py`). CPython spent most of each round on list indexing and loop bookkeeping rather than on arithmetic. `_permutation_source(rounds)` writes the whole permutation for a round count as one function, with the sixteen words in local variables, every rotation amount, round constant, and lane addition as a literal, the word permutation as a renaming, and the rotation of the nonlinear step folded into the lane update. `_compiled_permutation` compiles it once per round count; `permute_unchecked` runs it for up to 64 rounds (`_UNROLL_LIMIT`) and the loop form, now `_permute_loop`, above that. The generated text holds only integer literals and fixed variable names, never input data. Four further rewrites were measured and dropped because they gained nothing: XOR with the mask in place of `~`, renaming the words across two variable banks, `(c | d) ^ c`, and `d & (c ^ mask)`.
- **Absorb and squeeze** (`brisart_security/sponge.py`). Absorbing reads each 64-byte block with one precompiled `struct` unpack instead of eight `int.from_bytes` calls on memoryview slices; squeezing packs each block with one `struct` call and joins the blocks once.

### Tests

- **Unit suite: 235 tests, `OK`**, run with `python -m unittest discover -s tests` (the 193 of 0.4.1 plus 42 new).
- **The window** (`tests/test_gui_window.py`, 7 tests; `tests/fake_tk.py`, a recording stand-in for tkinter, so they run with no display): every button with its file dialogs, a new and a loaded key file and a broken one refused, password encryption and a wrong password, a batch where one file is refused, archive, check, and extract, buttons disabled while work runs, an unexpected error shown with the window still working, and closing during work asking first. The work in these tests is real: real files, the real worker thread. The stand-in does not draw, so the real window has not been seen on a display here.
- **What the buttons do** (`tests/test_gui_actions.py`, 9 tests): output names, batches with a failure, existing outputs, password files and the wrong credential, exactly one credential for anything new, archives from a folder, key files, and files made by the window opened by the command line and the other way round.
- **Encrypted files** (`tests/test_stream_v3.py`): a file encrypted the way 0.4.1's command line did it decrypts with `decrypt_file`; password files round-trip; the missing credential is named and nothing is written; an existing output is refused unless `overwrite`. Password streams: round trip and layout, a key-file stream left where it started, a wrong password and downgraded parameters, and a hostile parameter header refused before any derivation.
- **The file writer** (`tests/test_atomic_file.py`): a refused overwrite and a failure part way both leave the old file and no temporary; a folder is never replaced; data is fsynced before the rename; new files are private.
- **Every bug above has a regression test** (in `test_aead_v3.py`, `test_keys_and_cli.py`, `test_archive.py`, and `test_atomic_file.py`); the archive ones fail against the code before the fixes (six failures and two errors).
- **Entry points** (`tests/test_entry_points.py`): `python run.py <command>` works from an unrelated folder and passes on the exit status; with no arguments and no tkinter it explains and exits with 2 without a traceback; and no module in `brisart_security/` imports `cli`, `gui`, `version`, or `run`.
- Both vector generators reproduce `tests/v3_known_answer_vectors.json` byte for byte and every value in `tests/known_answer_vectors.json`, so no output changed. The compiled permutation equals the loop form for every round count from 1 to 69 and for 200, on random, all-zero, and all-ones states, and the new sponge paths matched the 0.4.1 sponge on 300 random absorb/squeeze sequences.
- 400 rounds of random damage to sealed messages, armor, streams, per-file and solid archives, KDF parameter blocks, and key files ended every time in the module's own error, never a Python exception.
- Files made by 0.4.1 (password files, archives, sealed messages) open in 0.5.0, and the other way round.
- `python run.py selftest`: 6 of 6 PASS. Every doctest in `version.py`, `cli.py`, `gui/actions.py`, and `brisart_security/` passes. Research suite, run from an unrelated folder: 19 of 19 checks PASS plus 3 benchmarks, and the report records the release as `0.5.0-alpha`.
- **Continuous integration runs each release folder on its own** (`.github/workflows/97_encryption_tests.yml` at the repository root). The previous run collected every `97_Encryption` folder in one pytest process from `97_Encryption/`, where none of the releases' modules can be imported, and stopped with 45 `ModuleNotFoundError` collection errors and no test run. The folders cannot share one process anyway: their test files and modules have the same names. The workflow now has one job per folder (Official, v1, v2, v3, v4), each byte-compiling its files and running `python -m unittest discover -s tests` from inside the folder, the way every release documents it. Run that way here on CPython 3.12: Official 235 `OK`, v1 57 `OK`, v3 80 `OK`, v4 193 `OK`. Python 3.14, which the workflow uses, has not been run here.
- **v2's test fixtures repaired** (`v2/tests/known_answer_vectors.json`, `v2/tests/test_brisart_security.py`). Running v2 on its own showed six failures that were in the folder before this release. Its vector file was byte-identical to v1's BSR1 vectors although v2's changelog says the vectors were regenerated for BSR2, and one test changed an envelope's version to 2, which is v2's valid version, and expected a refusal. The vector file is now what v2's own `tests/generate_test_vectors.py` writes; that content equals v3's frozen vector file, which was generated from a byte-identical permutation and DRBG, so it is not just v2 agreeing with itself. The test now uses `VERSION + 1`, the fix v3 already made. v2's code is unchanged, and v2 now passes 57 tests.
- Not run on Windows, and the window has not been opened on a real display.

## [0.4.1-alpha] - date not recorded — Ed25519 Signatures

This release adds the project's first public-key primitive, Ed25519 (RFC 8032), in one new module, `brisart_security_signature.py`. It exists so that a tool in the archive can prove who issued a file while the program that checks it holds only a public key and therefore cannot sign. The first consumer is `98_Tooling/Entitle`, which uses it for signed entitlements, revocation lists, and log checkpoints.

It is a standard algorithm, not a BSR2 construction. No existing module, wire format, or known-answer vector changes, and the sealed, stream, and archive formats do not use it. The release identity moves from `0.4.0-alpha` to `0.4.1-alpha`; the release name stays "BSR2 Alpha 4" and no format version changes.

An earlier revision of the module was already in the working tree. It drew randomness from `os.urandom`, named its error `SignatureError`, shipped pytest-only tests, and was not mentioned in any document, while four documents still said that no signatures exist. This entry records the module as it now stands and what the review changed.

Compatibility, read this first. No wire format, vector file, or existing module changed, and every format version is unchanged. Two things differ: `PROJECT_RELEASE` moves from `0.4.0-alpha` to `0.4.1-alpha`, and a caller that caught `SignatureError` must catch `BrisartSignatureError`.

Verification (CPython 3.12, Linux):

- Unit suite: **193 tests, `OK`**, run with `python -m unittest discover -s tests -p "test_*.py"` (175 existing plus 18 new)
- `python -m doctest brisart_security_signature.py` and `python -m doctest brisart_security_version.py`: every example passes (6 and 2)
- All four RFC 8032 section 7.1 vectors tested (TEST 1, TEST 2, TEST 3, TEST SHA(abc)) reproduce byte for byte; the SHA(abc) vector was also confirmed against the independent `cryptography` package before being added
- Agreement with the `cryptography` package on 300 random key and message pairs: same public key, same signature, and each side verifies the other's signatures
- Eight deliberate breakages of the module were applied and reverted; seven were caught by a test, and one (removing the explicit type check at the top of `verify`) is an equivalent change, because the later `bytes()` conversion and `except` produce the same refusals
- `selftest`: 6 of 6 PASS
- Research suite: **19 of 19 checks PASS** plus 3 benchmarks, about 90 s; its report records the release as `0.4.1-alpha`. It does not exercise the new module

### Added

#### `brisart_security_signature.py`: Ed25519

- **What:** `generate_seed`, `public_key`, `sign`, and `verify` for Ed25519 as RFC 8032 section 5.1 specifies it (PureEdDSA, edwards25519, SHA-512), with `ALGORITHM`, `SEED_BYTES`, `PUBLIC_KEY_BYTES`, `SIGNATURE_BYTES`, and `BrisartSignatureError`.
- **Why:** shared-key formats make every verifier able to forge. A signature scheme separates the right to check from the right to issue, and a standard one can be checked by anyone with any implementation, which an unreviewed construction cannot offer.
- **Signing is deterministic** (RFC 8032 section 5.1.6): it needs no random number, so a weak generator cannot leak the key. Only `generate_seed` uses entropy.
- **Verification is strict.** It returns `False`, and never raises, for a wrong type or length, a public key or R that is not a canonical point encoding (including y at or above p), an S at or above the group order, and a public key of small order.
- **Tests:** `tests/test_brisart_security_signature.py` (18 tests, `unittest`).

### Changed

Relative to the earlier working-tree revision of the module:

- **Randomness now comes from `brisart_security_entropy.system_entropy`.** `docs/DESIGN.md` section 11 says that function is the only non-deterministic source, and the first revision called `os.urandom` directly, so keys skipped the health checks every other module gets. A failed health check now raises `BrisartSignatureError` from `generate_seed` instead of being swallowed.
- **`SignatureError` is now `BrisartSignatureError`**, matching the `Brisart<Domain>Error` names every other module uses. No alias was kept; the only users were this module's tests and Entitle, which does not import it.
- **`verify` refuses public keys of small order.** RFC 8032 allows them, but under such a key (the identity, for example) the verification equation holds for a signature anyone can compute for any message, so a mistaken or damaged key file would trust everybody. The first revision accepted them. Keys made by `public_key` never have small order, and all four RFC vectors are unaffected.
- **The tests were rewritten as `unittest`.** The first revision imported pytest, so the runner this project documents (`python -m unittest discover`) failed to import the file on a machine without pytest, which is the air-gapped case. The suite now needs only the standard library, and the `cryptography` cross-check runs only if that package happens to be installed.
- **The SHA(abc) vector was added.** The first revision's test header claimed it, but the file held three vectors.
- **Header and annotations** follow the other modules: six sections in the project's layout, type hints, and doctest examples that run.

#### `brisart_security_version.py`

- `PROJECT_RELEASE` is now `0.4.1-alpha` (was `0.4.0-alpha`). `RELEASE_NAME` stays `BSR2 Alpha 4`, and `PERMUTATION_ID`, `LEGACY_ENVELOPE_ID`, `SEALED_FORMAT_VERSION`, `STREAM_FORMAT_VERSION`, and `ARCHIVE_FORMAT_VERSION` are unchanged. The module docstring now records what 0.4.1 added. The CLI `info` and `--version` output and the research-suite provenance read the new value from here.

#### Documentation

`README.md`, `SECURITY.md`, `docs/DESIGN.md`, `docs/FORMATS.md`, and `docs/TESTING.md` now describe the module, and the four that name the current release (`README.md`, `docs/DESIGN.md`, `docs/FORMATS.md`, `docs/TESTING.md`) name `0.4.1-alpha`. Statements that describe 0.4.0 itself ("In 0.4.0 the runner moved", "What 0.4.0 Adds") are history and were left as written. Before this entry `README.md` listed public-key signatures as out of scope, `SECURITY.md` said "no digital signatures are implemented", and `docs/DESIGN.md` listed them under "Not provided" for the archive. Those statements are scoped to the sealed, stream, and archive formats, which remain shared-key. `README.md` gains a "What 0.4.1 Adds" section, `docs/DESIGN.md` gains section 12 (the old section 12 is now 13), `docs/FORMATS.md` gains section 9, `docs/TESTING.md` lists the new suite, and `SECURITY.md` states what is and is not claimed for Ed25519.

### Compatibility

- No change to any wire format, vector file, or existing module. Every format version is unchanged, and `tests/known_answer_vectors.json` and `tests/v3_known_answer_vectors.json` were not regenerated.
- `PROJECT_RELEASE` changes from `0.4.0-alpha` to `0.4.1-alpha`, so anything that prints or compares the release string sees the new value. Nothing in the project compares it.
- `98_Tooling/Entitle` 0.7.0 works unchanged with this revision, because it uses only `generate_seed`, `public_key`, `sign`, `verify`, and `ALGORITHM`. Entitle 0.7.1 additionally checks that the entropy module this one draws from comes from the same folder.
- A caller that caught `SignatureError` must catch `BrisartSignatureError`.
- `brisart_security_signature.py` now imports `brisart_security_entropy.py`, which every `Official` folder has.

### Limits

- Not independently reviewed. Reproducing the RFC vectors and agreeing with another implementation on random inputs is evidence of correct implementation, not of security.
- Not constant-time: Python integer arithmetic can leak timing about the seed to an observer on the same machine, so sign only on the owner's own machine. `verify` handles no secret.
- No key file, password protection, command-line interface, archive signing, Ed25519ctx, Ed25519ph, or batch verification. These were left out on purpose; a caller stores the seed itself.
- About 20 ms per signature or verification, which suits licence files, revocation lists, and checkpoints, not bulk signing.
- Linux and CPython 3.12 only; other platforms and Python versions were not run.

## [0.4.0-alpha] - date not recorded — BSR2 Alpha 4

Alpha 4 turns BSR2 from a single-envelope experiment into a complete offline encryption toolkit. It also closes the residual risk that Alpha 3 documented.

The frozen BSR2 permutation now underpins a new rate-64 sponge (BSR2-S64). On top of that sponge, this release adds:

- A nonce-misuse-resistant, key-committing sealed-message format (v3)
- A chunked stream format for inputs of any size
- A memory-hard password KDF
- Key-free recovery records
- An SQX-style secure archiver with an encrypted directory, compression, comments, repair, and multi-volume support
- Integrity-checked key files
- A complete command-line interface

The existing core is hardened at the same time: stricter validation, fork-safe and clone-proof DRBG state, a corrected entropy health check, and a permutation that runs about 1.7× faster.

The legacy rate-32 modes, the DRBG, and the v2 envelope produce bit-identical output. Every Alpha 2/3 envelope still decrypts.

Compatibility, read this first. Every BSR2 v2 envelope from Alpha 2 or Alpha 3 still decrypts and the legacy rate-32 modes produce identical output, but the new formats (sealed v3, stream v1, archive v1, recovery v1, volumes, password files, and key files) cannot be read by Alpha 3 or earlier. Python 3.10 or newer is required, and BSR1 material remains incompatible.

All verification below was run on CPython 3.12 (Linux):

- Unit suite: **175 tests, `OK`**, about 80 s
- Research suite: **19 of 19 checks PASS** plus 3 benchmarks, about 90 s
- `selftest`: **6 of 6 PASS**
- The frozen legacy vector file passed **without regeneration**

### Added

#### `brisart_security_sponge.py`: BSR2-S64

- **What:** an incremental `Sponge64` (absorb, then squeeze) with rate 64 bytes, capacity 64 bytes, and pad10\*1. A distinct IV keeps it separate from every legacy initial state, and domain states are cached. It also provides the `hash64`, `mac64`, `keystream64`, `derive_keys64`, and `xor_into` modes.
- **Why:** the legacy stream spends about 12 permutation calls per 64 bytes because every block is a two-pass MAC. BSR2-S64 needs one call per 64 keystream bytes.
- **Measured:** v3 sealing runs at about 31 KiB/s, against about 4 KiB/s for the legacy v2 envelope on the same machine.
- **Tests:** `tests/test_sponge64.py` checks incremental/one-shot equivalence across rate boundaries, piecewise squeezing, padding distinctness at 0, 1, 62, 63, 64, 65 and 128 bytes, domain and framing separation, separation from the legacy sponge, keystream prefix consistency, and absorb-after-squeeze and pickling refusal.

#### `brisart_security_aead.py`: sealed message v3 (`BSR2-S64-SIV`)

- **What:** a binary format with a 104-byte header (magic, version, suite, flags, padding id, randomizer, commitment, SIV). Supported features:
  - Associated data
  - Padding: none, Padmé, or 256-byte blocks
  - Armored hex text with a checksum line
  - `inspect_sealed` to read the header without a key
- **Why:** Alpha 3 mitigated DRBG restarts by XORing in OS entropy, but recorded that a full rollback replaying OS randomness could still reuse a keystream. Making the keystream nonce a MAC of the whole message (SIV) means a repeated randomizer reuses a keystream only for identical messages.
- **Key commitment:** each header stores a commitment that is checked first, so a ciphertext cannot be opened under a second key without a BSR2-S64 collision.
- **Uniform errors:** every post-parse failure raises the same `authentication failed` message.
- **Tests:** `tests/test_aead_v3.py`.
  - `test_randomizer_reuse_is_misuse_resistant` forces OS entropy to a constant and replays the same DRBG. The known-plaintext XOR recovery that broke Alpha 2 does not recover the second message, and identical messages produce identical output, as SIV is expected to.
  - `test_every_byte_is_authenticated` flips one bit at every byte offset of a sealed message and gets a rejection at all of them.
  - The research suite repeats the misuse case 20 times with random inputs: 0 recoveries.

#### `brisart_security_stream.py`: BSR-STREAM-1

- **What:** chunked AEAD for files of any size (64-byte to 16 MiB chunks, 64 KiB default). Each chunk is sealed SIV-style with its index and a final flag in both the tag and the keystream nonce. A header tag binds the chunk size, context, and associated data.
- **Why:** the v2 envelope and the v3 sealed format cap a single message at 16 MiB and need the whole input in memory.
- **Tests:** `tests/test_stream_v3.py` checks round trips at 0, 1, 63, 64, 65, 128, 129 and 640 bytes. It rejects truncation at a chunk boundary, dropped, duplicated and reordered chunks, appended bytes, body and header bit flips, a header-only stream, wrong key, context or associated data, a 1 GiB header chunk size (rejected before allocation), and plaintext over the caller's limit.

#### `brisart_security_kdf.py`: BSR2-MHF-1

- **What:** a scrypt-ROMix-style memory-hard KDF over 128-byte blocks. The block function is the BSR2 permutation reduced to 8 rounds with feed-forward, and the mixing passes write their results back into the table.
  - Text passwords are Unicode NFC-normalised.
  - Parameters are serialised as a fixed 73-byte block (`KdfParams`).
  - Header-supplied parameters are limited by `max_memory_blocks` and `max_passes` before any allocation.
  - Default: 8192 blocks (1 MiB), one pass, about 4.6 s.
- **Why:** `docs/DESIGN.md` and `docs/CRYPTANALYSIS.md` both listed the legacy KDF's lack of memory-hardness as a known limitation.
- **Tests:** `tests/test_kdf_mhf.py` covers determinism; sensitivity to password, salt, memory, passes and output length; NFC equivalence (`café` composed versus decomposed); rejection of non-power-of-two, boolean, float and out-of-range parameters; encoding round trip and rejection of a bad id or non-zero filler; and the decode ceiling.

#### `brisart_security_recovery.py`: BSRR-1 recovery records

- **What:** interleaved XOR parity. Chunk *i* belongs to group *i mod P*. Each chunk carries a CRC-32 and Adler-32 checksum, and the record header is CRC-protected. Optional auxiliary metadata lets the archive rebuild its footers.
- **Why:** damage tolerance like SQX/RAR recovery data, so an archive with a damaged sector stays recoverable without the key.
- **Tests:** `tests/test_recovery.py` covers single-chunk repair (first, middle and last partial chunk), a burst exactly *P* chunks long (repaired), a burst of *P*+1 (refused), truncation repair, damaged parity that only matters when its group is also damaged, record integrity, and empty data.

#### `brisart_security_archive.py`: Brisart Secure Archive (`.bsa`) v1

- **What:** a multi-file archiver.
  - Per-file or solid mode, with `store`, `deflate` or `lzma` compression (standard-library `zlib`/`lzma`) and an automatic store fallback when compression does not help.
  - Key-file or password mode.
  - Everything encrypted, including the directory (names, sizes, times, comments) sealed as a v3 message with Padmé padding.
  - Archive and per-file comments.
  - Optional internal recovery record and external `.bsrr` records.
  - Key-free `repair_archive` that also rebuilds destroyed footers by scanning for the recovery record.
  - Multi-volume `split_volumes` and `join_volumes` with per-volume set id, index and CRC.
- **Extraction hardening:**
  - Names are validated on create and again on extract (absolute paths, `..`, `.`, empty segments, backslashes, colons, control characters, trailing dots or spaces, Windows reserved device names, case-insensitive duplicates).
  - `realpath` containment is checked for every target and its parent.
  - Writes through symlinks are refused.
  - Every file is written to a temporary name and renamed.
  - Nothing is overwritten without `overwrite=True`.
  - Permission bits are limited to 0644/0755.
  - Decompression stops at the authenticated size plus one byte.
- **Why:** this is the "much more to do" layer: a practical SQX-style tool built on the hardened constructions instead of a single-message demo.
- **Tests:** `tests/test_archive.py` (19 tests) covers:
  - All six mode/compression combinations, plus a check that no member name, comment or content appears in clear in a stored archive
  - Password mode with wrong-password, key-instead-of-password and no-credential rejection
  - A hostile 128 MiB KDF header refused under a 512 KiB ceiling
  - Tampering in the data region and in the directory
  - A preamble flag flip with a recomputed CRC, which still fails authentication
  - 15 unsafe names; malicious directories built with validation disabled (all rejected, nothing written); a symlinked parent directory (nothing written outside)
  - Overwrite rules, mtime and executable restoration, and a 5 MB deflate bomb stopped at 1001 bytes
  - Internal repair of preamble and data damage plus both footers (byte-identical result)
  - External-record repair, unrepairable damage (no output file created), and split/join including reversed order, a missing volume and a corrupted volume

#### `brisart_security_keys.py`: BSR2-KEYFILE v1

- **What:**
  - `generate_key`, from OS entropy optionally XORed with a DRBG.
  - `fingerprint`, a 128-bit BSR2-S64 fingerprint printed in 4-hex-digit groups.
  - Key files in JSON with a checksum over every field, created with `O_EXCL` and mode `0600`.
  - `permission_warning` for group- or world-readable files.
- **Tests:** `tests/test_keys_and_cli.py` round-trips a key file, checks its `0600` mode, refuses to overwrite it, and rejects five kinds of hand edit.

#### `brisart_security_cli.py`: command-line interface

- **What:** commands `info`, `keygen`, `fingerprint`, `encrypt`, `decrypt`, `seal`, `unseal`, `hash`, `kdf-bench`, `selftest`, and `archive create|list|test|extract|repair|rr|split|join`.
  - Passwords come only from `--password-prompt` (with confirmation when creating) or `--password-env`, never from argv.
  - Password-encrypted files store their KDF block and bind it as associated data.
  - Outputs are written atomically; nothing is overwritten without `--overwrite`.
  - Exit status is 1 on errors and 2 on usage errors.
- **Tests:** `tests/test_keys_and_cli.py` drives every command in-process. A wrong password exits 1 and leaves no output or `.partial` file. Patching the stored KDF memory from 128 to 64 blocks fails authentication.

#### `brisart_security_version.py`

- **What:** single source of truth for the project release, the release name, and every format version. The CLI `info`/`--version` and the research reports read from it.

#### Test infrastructure

- `tests/test_primitives_hardening.py`, `test_sponge64.py`, `test_aead_v3.py`, `test_stream_v3.py`, `test_kdf_mhf.py`, `test_recovery.py`, `test_archive.py`, `test_drbg_hardening.py`, `test_keys_and_cli.py` and `test_v3_known_answers.py`, as described above.
- `tests/generate_v3_vectors.py` and `tests/v3_known_answer_vectors.json` freeze BSR2-S64, sealed v3, stream v1 and BSR2-MHF-1 outputs.
- `research/research_test_config.json` is new. The suite's default config path pointed at it, but it did not exist, so the suite could not run with its defaults.

### Changed

#### `brisart_security_primitives.py`

- **Permutation schedule:**
  - **What:** the additive lane constants (period 192 rounds) and all rotation indices (period 8) are precomputed, and the round body is inlined into `permute_unchecked`.
  - **Effect:** one 32-round call drops from about 1.5 ms to about 0.9 ms.
  - **Verified identical by:** `tests/test_primitives_hardening.py`, which compares against a verbatim copy of the Alpha 3 loop for 1–40 rounds and 200 rounds (crossing both periods) and for all-zero, all-one and high-bit states; and by the unmodified legacy vector file.
- **Domain initial-state cache:** `_initial_state` caches up to 256 domains and always returns a copy. Isolation is tested.
- **Integer XOR:** `xor_bytes` uses big-integer XOR instead of a per-byte generator. A test checks it against byte-wise XOR at 0, 1, 31, 32 and 1000 bytes.
- **Hex decoding:** `hex_decode` uses a dictionary lookup in place of `str.index`.
- **New helpers:** `permute_unchecked` (internal fast path, used by BSR2-S64 and BSR2-MHF-1) and `wipe(bytearray)`.

#### `brisart_security_drbg.py`

- Output is unchanged (DRBG vector, plus a prefix check in `test_drbg_hardening.py`).
- Adds `from_system_entropy(personalization)`.
- Adds `__repr__`, which never shows state.

#### `brisart_security_envelope.py`

- Format and output are unchanged (envelope vector). The module docstring now describes it as the legacy v2 format and records its non-misuse-resistance limitation.

#### `research/run_research_suite.py` (moved from `tests/`)

- **What:**
  - Moved to `research/`, matching its own header, `docs/TESTING.md` and `README.md`.
  - Six v3 checks added: sealed round trips, single-bit tamper, forced randomizer reuse, S64 keystream statistics, stream round trips and archive round trips.
  - A v3 seal benchmark added.
  - The project release and the v3 vector hash added to provenance.
  - A config without a `v3` section skips the new checks, so older configs still run.
- **Action:** delete `tests/run_research_suite.py` when applying this release.

#### Documentation

- `README.md`, `SECURITY.md`, `docs/DESIGN.md` and `docs/TESTING.md` were rewritten for 0.4.0.
- New `docs/FORMATS.md` documents every byte layout.
- Every changed Python file now has an individual six-section header: Purpose, Communication / relationships, Settings / parameters, Edge cases, Known limitations, Examples.
- References to `.github/workflows/tests.yml`, `.gitignore` and `LICENSE` were removed from the layout. None of them is in this folder's export, and GitHub distribution is discontinued in favour of self-hosting on brisartresearcharchive.com.

### Fixed

- **Spurious entropy failures on short requests** (`brisart_security_entropy.py`). `system_entropy(n)` ran its all-zero check on the raw `n`-byte draw, so `system_entropy(1)` failed whenever the OS returned a zero byte (1 in 256 calls). Every request now draws at least 32 bytes, runs the checks on the full sample, and returns the first `n` bytes. Covered by `test_short_requests_use_full_health_sample` and `test_short_requests_do_not_fail_spuriously` (2,000 one-byte requests).
- **Test packages shadowed by installed packages** (`tests/__init__.py`, `tools/__init__.py`, `research/__init__.py`). Without `__init__.py`, an installed top-level `tests` package took precedence over the local folder, and `python -m unittest tests.test_bsr2_parameters` failed with `ModuleNotFoundError`. This failure was reproduced in the 0.4.0 build environment before the fix.
- **Research suite could not run with its defaults.** The runner sat in `tests/` while its documentation said `research/`, and its default config file did not exist. Both are fixed (see Changed and Added).

### Hardened

- **`brisart_security_primitives.py`:**
  - `permute` requires a `list` of exactly 16 ints in [0, 2^64) and an `int` round count (no `bool` or `float`).
  - Booleans are rejected for all lengths and counts.
  - `sponge_hash` validates the domain type.
  - `keyed_mac` validates the message type.
  - `stream_bytes` is capped at 64 MiB per call and validates the nonce type.
  - `derive_password_key` is capped at 10,000,000 iterations and rejects non-UTF-8 passwords with `BrisartPrimitiveError` instead of a raw `UnicodeEncodeError`.
- **`brisart_security_drbg.py`:**
  - The generator records its owner PID. Used after `fork`, it destroys itself and raises until reseeded.
  - `copy`, `deepcopy` and `pickle` raise `TypeError`, because duplicating DRBG state is the restart attack.
  - Personalization is capped at 4096 bytes and additional input at 64 KiB per request or reseed.
  - `True` is rejected as a length.
  - Tests: `tests/test_drbg_hardening.py`.
- **`brisart_security_entropy.py`:**
  - Constant samples (one repeated byte value) are rejected.
  - Requests are capped at 1 MiB.
  - The previous-sample memory resets after `fork`.
  - Tests: five new cases in `tests/test_entropy_hardening.py` (constant sample, two short-request cases, length validation, fork reset).
- **`brisart_security_envelope.py`:** the master key is capped at 1024 bytes on both encrypt and decrypt (`test_master_key_ceiling`).

### Security Impact

The residual risk recorded in Alpha 3 was that a rollback replaying both the DRBG state and OS randomness reuses a keystream. That risk is **closed for the v3 sealed, stream and archive formats**: under that rollback, distinct messages still get distinct keystreams, and only identical messages are revealed as identical. It is **unchanged for the legacy v2 envelope**, which keeps its exact Alpha 3 behaviour for compatibility.

### Compatibility

- Every BSR2 v2 envelope from Alpha 2 or Alpha 3 still decrypts, and `encrypt` still produces v2 envelopes. The algorithm identifier (`BSR2-ARX-SPONGE-ETM`), envelope version (`2`) and field set are unchanged.
- The legacy rate-32 hash, MAC, stream, KDF and DRBG produce identical output. `tests/known_answer_vectors.json` was not regenerated.
- The new formats cannot be read by Alpha 3 or earlier: sealed v3 (`BSRE`), stream v1 (`BSRS`), archive v1 (`.bsa`), recovery v1 (`BSRR`), volumes (`BSAVOL01`), CLI password files (`BSRPW001`) and key files (`BSR2-KEYFILE` v1).
- Python 3.10 or newer is required. The legacy code already used `int.bit_count` and `X | None` annotations, which need 3.10.
- Callers that passed `True` or `False` as a length, round count or iteration count, an over-limit size, or non-bytes where bytes are documented now get the module's error type.
- BSR1 material remains incompatible.

### Residual Risks and Limits

- **No analysis of the new constructions.** BSR2-S64 (rate 64, capacity 512), the v3 SIV composition, BSR-STREAM-1, BSR2-MHF-1 (8-round block function) and the archive composition have only behavioural tests. `docs/CRYPTANALYSIS.md` covers the permutation and the legacy rate-32 modes only.
- **Side channels.** CPython is not constant-time, and BSR2-MHF-1's data-dependent addressing leaks access patterns to a co-resident attacker.
- **Memory-hardness.** The 1 MiB default is modest. Pure-Python overhead means the defender pays far more than an attacker's native implementation would.
- **Recovery** repairs at most one damaged chunk per parity group. It is not Reed-Solomon.
- **Archives** are processed in memory, and throughput is tens of KiB/s.
- **No public-key signatures.** Archive authenticity is shared-key only.
- **Partial output from the stream API.** `decrypt_stream` used as a library writes each verified chunk before the end of the stream is known. Only the CLI guarantees all-or-nothing output.
- **Unreviewed analysis document.** `docs/CRYPTANALYSIS.md` was not revised in this release. Two of its statements do not match the source: §6 mentions an envelope `signature` field that does not exist, and §8 says the legacy KDF's iteration count is "recorded and validated on read", but the legacy KDF has no header. They are noted here for a later documentation pass.

## [0.3.0-alpha] - date not recorded — BSR2 Alpha 3

This release hardens BSR2 against the demonstrated deterministic-generator restart and state-reuse attack under normal operating-system conditions. It introduces an explicit operating-system entropy boundary while retaining the custom deterministic BSR2 construction.

Compatibility, read this first. Existing BSR2 version 2 envelopes remain decryptable, because decryption uses the salt and nonce stored in each envelope; the algorithm identifier, envelope version, and field set are unchanged. BSR1 material remains incompatible.

### Added

#### Operating-System Entropy Boundary

Added:

```text
brisart_security_entropy.py
```

The new module:

- Requests fresh entropy through Python's standard-library `secrets.token_bytes()` interface.
- Requires a positive integer request length.
- Verifies that the returned value is `bytes`.
- Verifies that the returned value has the requested length.
- Rejects an all-zero sample.
- Rejects a sample identical to the immediately preceding sample.
- Uses a lock to protect the process-local previous-sample check.
- Raises `BrisartEntropyError` when entropy acquisition or validation fails.

The immediate duplicate-sample check is a catastrophic-failure detector. It is not an entropy estimate and does not validate the operating-system entropy source.

#### Entropy Hardening Tests

Added:

```text
tests/test_entropy_hardening.py
```

The new tests verify that:

- Fresh BSR2 DRBG instances created from identical deterministic inputs no longer produce identical envelopes during normal operation.
- Identical deterministic DRBG state no longer reproduces the final envelope salt and nonce by itself.
- The previously demonstrated known-plaintext XOR recovery no longer recovers the second plaintext under normal operation.
- Operating-system entropy failure stops encryption.
- All-zero entropy samples are rejected.
- Consecutive duplicate entropy samples are rejected.
- Deterministic entropy injection remains available strictly inside controlled regression tests.

### Changed

#### Envelope Diversification

Updated:

```text
brisart_security_envelope.py
```

Envelope encryption now combines two independent inputs for each message salt and nonce:

```text
custom DRBG output XOR fresh operating-system entropy
```

The custom BSR2 DRBG remains deterministic. The operating-system entropy contribution prevents recreation of the custom DRBG state by itself from recreating the same final salt, nonce, derived encryption key, stream, ciphertext, and authentication tag.

The envelope continues to use:

```text
Algorithm: BSR2-ARX-SPONGE-ETM
Envelope version: 2
```

The envelope field structure remains:

```text
algorithm
version
salt
nonce
ciphertext
tag
```

#### Envelope Validation

The envelope implementation now also:

- Limits encoded context data to 4,096 bytes.
- Rejects context strings that cannot be encoded as UTF-8.
- Requires an exact integer envelope version and rejects boolean version values.
- Requires a textual algorithm identifier.
- Checks fixed hexadecimal field lengths before decoding.
- Checks the ciphertext size before decoding.
- Wraps custom DRBG failures in `BrisartEnvelopeError`.
- Wraps entropy-source failures in `BrisartEnvelopeError`.
- Rejects equal raw generator salt and nonce values.
- Rejects equal diversified salt and nonce values.
- Continues to authenticate metadata and ciphertext before returning plaintext.

#### Known-Answer Vector Testing

Updated:

```text
tests/test_known_answer_vectors.py
tests/generate_test_vectors.py
```

Production envelope encryption now uses nondeterministic operating-system entropy. Deterministic envelope regression testing therefore injects an all-zero entropy contribution strictly inside the test environment.

XOR with the controlled zero contribution preserves the existing deterministic envelope vector and allows the underlying BSR2 envelope logic to remain reproducible.

The test-only zero contribution is not used during normal encryption.

#### Continuous Integration

Updated:

```text
.github/workflows/tests.yml
```

The workflow now compiles and tests:

- `brisart_security_entropy.py`
- `tests/test_entropy_hardening.py`
- The existing BSR2 implementation, parameter, vector, and research files

### Security Impact

Before this release, recreating the same custom DRBG seed, personalization, context, master key, and initial request sequence could recreate the same salt, nonce, encryption subkey, and stream.

That allowed the demonstrated relation:

```text
ciphertext_1 XOR ciphertext_2 XOR known_plaintext_1
```

to recover the corresponding portion of a second plaintext when the same stream was reused.

In Alpha 3, recreation of the custom DRBG state alone is no longer sufficient to recreate the final envelope salt and nonce during normal operation because each value also includes fresh operating-system entropy.

### Security Boundary

This mitigation depends on the operating-system randomness service exposed through Python's standard-library `secrets` module.

It does not guarantee uniqueness if an attacker reproduces the entire machine state, including:

- The master key
- Application state
- Custom DRBG state
- Persistent state
- Virtual-machine or system snapshot state
- Operating-system randomness state

No process-local Python implementation can guarantee protection from a complete rollback of every relevant state source.

### Compatibility

- Existing BSR2 version 2 envelopes remain decryptable because decryption uses the salt and nonce stored in each envelope.
- The algorithm identifier remains `BSR2-ARX-SPONGE-ETM`.
- The envelope version remains `2`.
- The envelope field set remains unchanged.
- Existing deterministic primitive, stream, DRBG, and envelope vectors remain usable with the controlled entropy injection in regression tests.
- BSR2 remains intentionally incompatible with historical BSR1 ciphertext, vectors, domains, parameters, and envelope metadata.

### Validation Status

The Alpha 3 hardening tests exercise the specific deterministic-restart mitigation and entropy failure behavior.

Passing these tests does not establish:

- Cryptographic security of the custom construction
- Validation of the operating-system entropy source
- Resistance to independent cryptanalysis
- Side-channel resistance
- Formal correctness
- Production suitability
- Protection from complete machine-state rollback

BSR2 has not undergone independent cryptanalysis, formal verification, third-party certification, or production-security review.

## [0.2.0-alpha] - date not recorded — BSR2 Alpha 2

This release introduced the BSR2 implementation and replaced the historical BSR1 construction.

Compatibility, read this first. BSR2 Alpha 2 is intentionally incompatible with BSR1 ciphertext, known-answer vectors, domain strings, fixed parameters, and envelope metadata.

### Added

#### Core Construction

- Added the BSR2 custom 1024-bit permutation.
- Added a 16-word, 64-bit-per-word state design.
- Added repository-generated fixed parameters.
- Added repository-generated round constants.
- Added repository-generated structural mixing constants.
- Added repository-generated rotation values.
- Added repository-generated word permutation values.

#### Parameter Infrastructure

Added:

```text
tools/generate_bsr2_parameters.py
docs/BSR2_PARAMETER_GENERATION.md
tests/test_bsr2_parameters.py
```

These files provide deterministic parameter generation, parameter provenance documentation, and verification that generated parameters match the values embedded in `brisart_security_primitives.py`.

#### Validation

Added explicit verification of:

- Envelope algorithm identifier
- Envelope version
- Known-answer vector format version
- Envelope parsing and field validation
- Primitive input validation
- Hexadecimal validation
- Size limits
- DRBG lifecycle limits

#### Research Reporting

Added provenance metadata to generated research reports, including:

- Python version and implementation
- Operating system
- Git revision when available
- Configuration hash
- Known-answer vector hash

### Changed

- Changed the algorithm identifier from `BSR1-ARX-SPONGE-ETM` to `BSR2-ARX-SPONGE-ETM`.
- Changed the envelope version from `1` to `2`.
- Replaced inherited fixed parameters with repository-generated BSR2 parameters.
- Updated active domain strings for hashing, authentication, KDF, DRBG, stream, subkey, and envelope operations.
- Regenerated `tests/known_answer_vectors.json` for BSR2.
- Updated unsupported-version tests to derive invalid values from the active implementation.
- Relabeled throughput measurements as `BENCHMARK` rather than `PASS`.
- Updated GitHub Actions and repository documentation for the BSR2 folder layout.

### Hardened

- Added validation for generator-produced salt and nonce values.
- Added malformed-generator regression tests.
- Added deterministic restart and reuse observation tests.
- Anchored research output paths to the repository layout.
- Improved Git provenance handling.
- Documented deterministic restart risks and comparison-routine limitations.

### Compatibility

BSR2 Alpha 2 is intentionally incompatible with:

- BSR1 ciphertext
- BSR1 known-answer vectors
- BSR1 domain strings
- BSR1 fixed parameters
- BSR1 envelope metadata

BSR2 Alpha 2 is superseded by BSR2 Alpha 3.

## [0.1.0-alpha] - date not recorded — BSR1 Alpha 1

The first experiment: a custom BSR1 permutation with a sponge-style hash, a keyed authentication construction, a password-derived key, purpose-separated subkeys, a deterministic random-bit generator, counter-based stream generation, and the version 1 authenticated envelope, with behavioural, boundary, mutation, known-answer, statistical, and performance tests and Markdown, JSON, and CSV research reports.

Compatibility, read this first. BSR1 was superseded by BSR2 Alpha 2, which is intentionally incompatible with it.

### Added

- Added the initial BSR1 custom permutation experiment.
- Added the initial sponge-style hash construction.
- Added the initial keyed authentication construction.
- Added the initial password-derived key experiment.
- Added purpose-separated subkey derivation.
- Added the deterministic random-bit generator.
- Added counter-based stream generation.
- Added the version 1 authenticated envelope.
- Added behavioral, boundary, mutation, known-answer, statistical, and performance testing.
- Added Markdown, JSON, and CSV research-report generation.

### Status

- Superseded by BSR2 Alpha 2, BSR2 Alpha 3, and BSR2 Alpha 4.
- Not production ready.
- Not independently reviewed.
- Not security certified.
