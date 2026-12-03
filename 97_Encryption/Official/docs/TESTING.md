# Testing Guide

Release: `0.5.0-alpha`

BrisartSecurityResearch uses five testing layers. Each one answers a different question. A passing result shows only that the tested behaviour happened as expected. It does not establish cryptographic security.

Run the unit suite from this project folder (the one that holds `run.py`), so `brisart_security`, `cli`, and `version` import. The generators and the research suite put that folder on `sys.path` themselves and run from anywhere.

The project has no `__init__.py` files. Always start tests with `discover -s tests`, which imports each file as a top-level module (`test_recovery`, not `tests.test_recovery`): a dotted name such as `tests.test_recovery` can resolve to an unrelated installed package called `tests`. To run one file, name it with `-p`.

---

## 1. Unit and behaviour suites

```bash
python -m unittest discover -s tests -v
```

| Suite | Covers |
|---|---|
| `test_legacy_core.py` | Legacy v2 envelope, rate-32 primitives, DRBG lifecycle (unchanged cases) |
| `test_signature.py` | Ed25519 (0.4.1): RFC 8032 vectors, round trips, refusal of modified, malleated, non-canonical, and small-order input, key generation from the entropy source; agreement with the `cryptography` package when it is installed (skipped otherwise) |
| `test_envelope_hardening.py` | v2 failure ordering, size checks before hex decoding, master-key ceiling |
| `test_entropy_hardening.py` | Alpha 3 restart mitigation; all-zero, constant, and repeat rejection; short-request fix; fork reset |
| `test_primitives_hardening.py` | Fast permutation equals the Alpha 3 reference; type and range validation; XOR fast path; cache isolation; `wipe` |
| `test_sponge64.py` | BSR2-S64 incremental equivalence, padding, domain and framing separation, keystream, key derivation |
| `test_aead_v3.py` | Sealed v3 round trips, every-byte tamper rejection, binding, uniform errors, reserved bits, **randomizer-reuse misuse resistance**, armor |
| `test_stream_v3.py` | BSR-STREAM-1 boundaries; truncation, drop, duplicate, reorder, append; hostile chunk size; plaintext limits; password-protected streams; encrypted files (`encrypt_file`/`decrypt_file`), including a file made before 0.5.0 |
| `test_kdf_mhf.py` | BSR2-MHF-1 determinism, sensitivity, NFC normalisation, parameter encoding, hostile-header limits |
| `test_recovery.py` | Single, burst, and truncation repair; group overflow; damaged parity; record integrity |
| `test_archive.py` | All archive modes; encrypted directory; password mode; tamper; name validation; malicious directories; symlinked parents; overwrite; bombs; members that are also folders; every target checked before writing; internal and external repair; footer rebuild; another archive's record refused; volumes, with no partial set on refusal |
| `test_drbg_hardening.py` | Fork detection, clone refusal, `from_system_entropy`, limits, unchanged output |
| `test_keys_and_cli.py` | Key file integrity and permissions; every CLI command; password mode; atomic failure; KDF downgrade rejection |
| `test_atomic_file.py` | Every output is written completely or not at all: an old file survives a failure, no temporary is left, a directory is never replaced, data is fsynced before the rename, new files are private |
| `test_entry_points.py` | `python run.py` works from any folder and passes on the CLI exit status; with no arguments it opens the window, or explains a missing tkinter; the `brisart_security` package never imports `cli.py`, `gui/`, or `version.py` |
| `test_gui_actions.py` | What each button of the window does, without a window: files encrypt and decrypt beside themselves with a key or a password, a failing file does not stop the batch, existing outputs are refused unless replacing, archives are made from a folder, checked, and extracted, key files are created and loaded, and the window's files open with the command line and the other way round |
| `test_gui_window.py` | The window itself, driven through `tests/fake_tk.py` (a recording stand-in for tkinter, so it runs with no display): every button, the file dialogs, key and password handling, buttons disabled while work runs, an unexpected error shown without closing the window, and closing during work asking first |
| `test_bsr2_parameters.py` | Embedded parameters equal the generator output |
| `test_known_answer_vectors.py` | Frozen legacy vectors (format 2) |
| `test_v3_known_answers.py` | Frozen v3 vectors (S64, sealed, stream, MHF) |

Result at release (CPython 3.12, Linux): **175 tests, `OK`, about 80 s**. Most of that time is the legacy 10,000-iteration KDF in `test_legacy_core.py`'s `setUpClass`.

With the Ed25519 suite (0.4.1): **193 tests, `OK`**, about 110 s on a single-CPU machine. 0.5.0: **235 tests, `OK`**.

---

## 2. Parameter reproducibility

```bash
python -m unittest discover -s tests -p test_bsr2_parameters.py -v
```

This suite regenerates the BSR2 parameters from the public seed and compares them with `brisart_security/primitives.py`.

---

## 3. Frozen known-answer vectors

| File | Generator | Pins |
|---|---|---|
| `tests/known_answer_vectors.json` | `tools/generate_test_vectors.py` | Legacy hash, MAC, stream, DRBG, v2 envelope |
| `tests/v3_known_answer_vectors.json` | `tools/generate_v3_vectors.py` | BSR2-S64 modes, sealed v3, stream v1, BSR2-MHF-1 |

The Ed25519 vectors are RFC 8032 section 7.1 constants embedded in `tests/test_signature.py`; they are published, so they have no generator and no frozen file here.

**Policy.** Never regenerate a vector file before an ordinary regression run. Regenerate only when you are deliberately changing the format it pins. When you do, review it together with the version numbers, `docs/FORMATS.md`, and the changelog.

In 0.4.0 the legacy vector file was **verified, not regenerated**. Its passing is the evidence that the permutation speed-up, the domain cache, and the integer XOR changed no output. The v3 vector file is new in this release.

Deterministic envelope, sealed, and stream vectors replace OS entropy with a fixed value, and only inside the test or generator. Production code never does this.

---

## 4. Research suite

```bash
python research/run_research_suite.py
python research/run_research_suite.py --config research/research_test_config.json
```

The suite writes `research/results/research_test_results.{md,json,csv}` (`results/` at the project top before 0.5.0). Each report records the project release, Python and OS versions, the git revision and dirty state, and SHA-256 hashes of the configuration and of both vector files.

| Category | Checks |
|---|---|
| hash, mac, stream, drbg, envelope | Legacy observations (avalanche, collisions, domain separation, tamper, wrong key/context, simple statistics) |
| v3 | Sealed round trips, single-bit tamper, **forced randomizer reuse** (no plaintext recovery), S64 keystream statistics, stream round trips, archive round trips |
| performance | `BENCHMARK` entries, excluded from the pass/fail count |

Result at release: **19 of 19 checks PASS, 3 benchmarks, about 90 s.**

In 0.4.0 the runner moved from `tests/` to `research/`. That is where this guide and the README already said it was, and where its default configuration path pointed. `research/research_test_config.json` did not exist before 0.4.0, so the suite could not run with its defaults.

---

## 5. CLI self-test

```bash
python run.py selftest
```

This runs six fast end-to-end checks: sealed round trip and tamper, stream round trip and truncation, KDF determinism, and archive round trip. Use it on a new machine or after copying the folder into an air-gapped environment.

---

## 6. Speed

```bash
python tools/benchmark.py
```

Every release must encrypt and decrypt faster than the one before it. The benchmark measures the permutation, seal and unseal, stream encrypt and decrypt, archive build and read, and one default password derivation, and checks each round trip before it reports a speed. Run the previous release and the new one back to back on the same machine and record both in the README's Performance table and the changelog. On a shared machine, where runs differ by several percent, also compare the two releases' permutations in one process (load each release's `brisart_security.primitives` in turn and time `_compiled_permutation(32)` alternately), which removes most of the noise.

---

## Release checklist

1. `python -m py_compile` every `.py` file. Or simply run the unit suite, which imports all of them.
2. Run the unit suite and confirm it ends in `OK`.
3. Run the research suite and confirm there is no `FAIL` or `ERROR`.
4. Run `selftest`, then open the window (`python run.py`) and encrypt and decrypt one file with a key file and one with a password: the window tests use a stand-in for tkinter, so only this shows the real window works.
5. Run `tools/benchmark.py` against the previous release and this one; the permutation and the encrypt and decrypt figures must not be slower.
6. Confirm `version.py`, `docs/README.md`, `docs/CHANGELOG.md`, and `docs/FORMATS.md` all name the same release and format versions.
7. If vectors changed, confirm the change was intended and is recorded.
8. Write the changelog entry in the project format. The heading is `## [x.y.z-alpha] - YYYY-MM-DD — Short Title`. Under it comes an overview in plain prose (what changed, what did not, and why), then a `Compatibility, read this first.` paragraph, then the detailed sections (`Fixed`, `Changed`, `Added`, `Speed`, `Tests`) with each verification result written next to the change it checks, not in a section of its own. Use the date the release was made; never write a date that is not known. A release has exactly one entry: everything done toward it (every fix, speed-up, and feature) goes into that one entry, never into several entries with their own version numbers.

Do not rely on a fixed test count, because the suites grow over time.
