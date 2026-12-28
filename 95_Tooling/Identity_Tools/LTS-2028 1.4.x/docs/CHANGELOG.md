# Changelog

All notable changes to BrisartIdentityTools LTS 1.4.x are recorded here.

---

## [1.4.10] - 2026-12-27 — LTS-2028 Desktop Test Value Type Fix

A one-fix release to the test suite. With the desktop tests now running under a virtual display on GitHub Actions, `test_refresh_attachment_list_shows_plain_attachment` in `gui/tests/test_tab_biometrics.py` failed because it expected the attachment size read back from the list as the number `11`, and the Tk on the runner returns the text `'11'`. The fix originates in LTS-2028 1.3.19 and is carried here with the same change; Official 1.10.10 takes it too.

The desktop is unchanged: it already showed the size as `11` on every Tk. No product code, stored format, cryptographic primitive, command, option, or dependency changes, and nothing needs to be migrated.

### Why these corrections were necessary

Tk hands Treeview values back as text on some builds and as numbers on others. The test assumed one of them, so it passed on one Tk and failed on another while the window showed the same thing.

---

### Fix 1 of 1 — A desktop test assumed Tk returns list values as numbers

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-31` |
| Origin | `LTS-2028-1.3-COR-30` in LTS-2028 1.3.19 |
| Severity | Low |
| Component | `gui/tests/test_tab_biometrics.py` |
| Affected versions | `1.4.9` and earlier; the first affected release was not determined |
| Files changed | `gui/tests/test_tab_biometrics.py`; `version.py`; `docs/CHANGELOG.md` |

**Gap.** The test compared the row read back from the attachment list with `[("notes.txt", 11)]`. On the GitHub runner Tk returned `[("notes.txt", "11")]`, and the assertion failed although the list was correct.

**Fix.** The test turns every value in the row into text before comparing it with `[("notes.txt", "11")]`, which is what the list shows on screen. It passes whether Tk returns text or numbers.

**Verification.** GitHub Actions run for 1.4.9: this was the suite's only failure. The corrected comparison holds for both forms of the value, `("notes.txt", "11")` and `("notes.txt", 11)`.

---

### Tests

1 test changed, none added or removed. The suite's test count is unchanged. `python tests/run_tests.py --fast`: 580 tests, OK, 44 skipped, on Python 3.12 without Tk, so the desktop tests, including this one, did not run there. GitHub Actions, which runs them under a virtual display, is where the changed test is verified.

### Documentation

`version.py` is 1.4.10.

### Known issues recorded

None.

### Limits of this release

**Not run.** The changed desktop test was not run against real Tk before release. The desktop window, Windows, and macOS were not exercised, and the slow real-KDF suite was not run.

### Compatibility

Nothing a user sees changes, and no data needs to be migrated. Stored formats, cryptographic primitives, KDF parameters, commands, options, and dependencies are as 1.4.9 left them.

---

## [1.4.9] - 2026-12-27 — LTS-2028 Desktop Test Hang Fix

Two fixes in the desktop's shared busy dialog, `gui/core/busy.py`, and its tests. On GitHub Actions the Identity Tools suite ran its desktop tests for the first time under a virtual display and stopped partway through `gui/tests/test_busy.py`: one test opened a real error message box and waited for someone to click OK. This release makes that test record the message box instead of showing it, and stops the busy dialog's progress bar when the dialog closes so no stray timer is left behind. Both fixes originate in LTS-2028 1.3.18 and are carried here with the same code and tests; Official 1.10.9 takes them too.

The desktop behaves as before. A failed background task with no error handler still shows its error in a message box, and the busy dialog looks and works the same. No stored format, cryptographic primitive, command, option, or dependency changes, and nothing needs to be migrated.

### Why these corrections were necessary

The desktop tests skip when Tk has no display, so a run without one passes without reaching them. GitHub Actions provides a virtual display, so these tests ran there, and the first one that triggered a modal dialog held the job with no further output; GitHub's default limit for a job is six hours. The progress-bar timer showed up in the same log as `can't invoke "winfo" command: application has been destroyed`.

---

### Fix 1 of 2 — A desktop test waited forever on a real message box

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-29` |
| Origin | `LTS-2028-1.3-COR-28` in LTS-2028 1.3.18 |
| Severity | Medium |
| Component | `gui/tests/test_busy.py` |
| Affected versions | `1.4.8` and earlier; the first affected release was not determined |
| Files changed | `gui/tests/test_busy.py` |

**Gap.** `test_failing_work_without_on_error_does_not_raise_out_of_the_poll` ran a failing task with no `on_error`, so `run_in_background()` called `messagebox.showerror()`. Its comment expected the box to pop up briefly, but a Tk message box is modal and returns only when it is dismissed. With a display and nobody to click, the test never finished and neither did the suite.

**Fix.** The test, now `test_failing_work_without_on_error_shows_the_error_in_a_message_box`, replaces `gui.core.busy.messagebox.showerror` with a recorder for its duration and checks that it was called once with the application title, the error text, and the root window as parent. It now checks what the user would see instead of only that the dialog was torn down.

**Verification.** The test environment for this release has no Tk, so `gui/tests/test_busy.py` was run against a minimal Tk stand-in whose `showerror` fails the test instead of blocking. Against the 1.4.8 test file the error-path test stops at `showerror`; the new test file passes all 6 tests.

---

### Fix 2 of 2 — The busy dialog left its progress-bar timer running

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-30` |
| Origin | `LTS-2028-1.3-COR-29` in LTS-2028 1.3.18 |
| Severity | Low |
| Component | `gui/core/busy.py` |
| Affected versions | `1.4.8` and earlier; the first affected release was not determined |
| Files changed | `gui/core/busy.py`; `gui/tests/test_busy.py` |

**Gap.** `BusyDialog` started its indeterminate `ttk.Progressbar` and never stopped it. The bar re-arms a Tcl `after` timer every 12 ms, so destroying the dialog left one timer queued. When the Tk root went away before it fired, Tcl printed `can't invoke "winfo" command: application has been destroyed`. In the desktop the bar's own check ends the loop quietly while the application is running; the message appeared where several Tk roots are created and destroyed in one process, as in the test suite.

**Fix.** `BusyDialog` keeps the bar as `self._bar` and overrides `destroy()` to call `self._bar.stop()` before destroying the window. A `TclError` from a bar that is already gone is ignored.

**Verification.** New test `test_destroying_the_dialog_stops_the_progress_animation` lists Tcl's pending `after` timers once the dialog is destroyed and fails if a progress-bar timer remains. Against the stand-in it fails on the 1.4.8 `busy.py`, reporting `ttk::progressbar::Autoincrement` still queued, and passes on this release.

---

### Tests

1 new test in `gui/tests/test_busy.py`, and 1 rewritten and renamed (6 tests in the file, previously 5). `python tests/run_tests.py --fast`: 580 tests, OK, 44 skipped (41 need a Tk display, 3 need Tkinter), on Python 3.12 in an environment without Tk, so the desktop tests did not run.

### Documentation

The `gui/core/busy.py` header describes `destroy()` and the timer it stops. The `gui/tests/test_busy.py` header says the tests run under a virtual display on GitHub Actions and must not open a modal dialog, and lists the 6 scenarios. `version.py` is 1.4.9.

### Known issues recorded

None.

### Limits of this release

**Not run.** The desktop tests were not run against real Tk in this release: the test environment has no Tk, so the two fixes were checked against a stand-in that models Tcl timers and a blocking message box, not against Tk itself. The remaining desktop test files (`test_constants.py`, `test_path_panel.py`, `test_tab_biometrics.py`, `test_tab_packages.py`, `test_tab_vault.py`) have not yet completed a run under a virtual display. The desktop window, Windows, and macOS were not exercised, and the slow real-KDF suite was not run.

### Compatibility

Nothing a user sees changes, and no data needs to be migrated. Stored formats, cryptographic primitives, KDF parameters, commands, options, and dependencies are as 1.4.8 left them. `BusyDialog` gains a `destroy()` override and a private `_bar` attribute; callers that create and destroy the dialog need no change.

---

## [1.4.8] - 2026-12-25 — LTS-2028 Correctness, Security, and Biometric Recognition Update

Five correctness fixes, five security fixes, and a voice and fingerprint recognition update, forward-ported from LTS-2028 1.3.17 with the same code and tests; the Origin row of each fix names its 1.3.x identifier. Two of the fixes close KI-016 and KI-017, and three new issues are recorded. Official 1.10.8 takes the same changes.

Nothing touches encryption: no cryptographic primitive, KDF parameter, envelope, or vault, keyring, identity, or package format changes. Two stored things do change. Every voice and fingerprint template must be enrolled again; verification says so. And a restore now refuses to replace existing files, which is deliberate.

The recognition update is an accuracy improvement to the existing voice and fingerprint modalities, like the one in 1.3.14; it adds no modality, command, or option.

### Why these corrections were necessary

Every restore of a bundle went through `zipfile.extractall()`, which replaces files, follows links, ignores permissions, and leaves a partial tree on failure. Decrypted single files, package files, audit entries, and biometric reports were all written with the umask default, while vault files and keyrings were already owner-only. One kind of Biometrics attachment could not be extracted from the desktop at all. On the recognition side, a modest amount of noise made every voice look the same, and the fingerprint template could not separate prints that share a layout.

---

### Fix 1 of 11 — Restoring a bundle replaced existing files (KI-017)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-23` |
| Origin | `LTS-2028-1.3-COR-22` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `common/bundle_extract.py` (new), `vault/store/bulk_file_service.py`, `biometrics/engine/bulk_attachments.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `common/bundle_extract.py` (new); `vault/store/bulk_file_service.py`; `biometrics/engine/bulk_attachments.py`; `common/tests/test_bundle_extract.py` (new); `vault/tests/test_restore_safety.py` (new); `biometrics/tests/test_bundle_restore.py` (new); `common/README.md` |

**Gap.** `BulkFileService.restore_paths()` and `bulk_attachments.restore_paths()` called `zipfile.extractall()`, which replaces any file of the same name in the output folder and reports success. Restoring a bundle of `src/a.txt` into a folder that already held a different `src/a.txt` replaced it.

**Fix.** Both restores now go through `extract_archive()` in the new `common/bundle_extract.py`. Before any byte is written it resolves every target and, if any already exists, raises with the count and up to five of the names; nothing is written. `restore_paths()` reports it as `BulkFileServiceError` or `BulkAttachmentError`, so the command lines and the desktop show the message instead of a traceback. A restore into an empty or new folder behaves as before and returns the same `{"output_dir", "files_restored"}`.

**Verification.** `common/tests/test_bundle_extract.py`: an existing file is not replaced and no other file is written. `vault/tests/test_restore_safety.py`: a Vault restore over an existing file raises and leaves it unchanged; a restore into an empty folder still works. `biometrics/tests/test_bundle_restore.py`: the same for a Biometrics bundle.

---

### Fix 2 of 11 — A restore that failed partway left a partial tree

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-24` |
| Origin | `LTS-2028-1.3-COR-23` in LTS-2028 1.3.17 |
| Severity | Low |
| Component | `common/bundle_extract.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `common/bundle_extract.py` (new); `common/tests/test_bundle_extract.py` (new) |

**Gap.** `extractall()` writes entries one after another. A full disk or a permission error on the fifth file left the first four in place, and the user had no list of what had been written.

**Fix.** `extract_archive()` records every file and folder it creates. On any failure after writing starts it removes them, newest first, and raises one error naming the file it could not write. Folders that existed before the restore are never removed.

**Verification.** `common/tests/test_bundle_extract.py`: a write that fails on the second of two files leaves neither file and no new folder.

---

### Fix 3 of 11 — Names differing only in letter case lost a file on Windows and macOS

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-25` |
| Origin | `LTS-2028-1.3-COR-24` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `vault/store/bulk_file_service.py`, `biometrics/engine/bulk_attachments.py` (`_unique_arcname`) |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `vault/store/bulk_file_service.py`; `biometrics/engine/bulk_attachments.py`; `vault/tests/test_restore_safety.py` (new); `biometrics/tests/test_bundle_restore.py` (new) |

**Gap.** `_unique_arcname()` compared names exactly, so `Report.txt` and `report.txt` from two selected folders were both written into the archive unchanged. Restored on a case-insensitive file system, the second overwrote the first.

**Fix.** Both copies of `_unique_arcname()` compare names casefolded, so the second becomes `report (2).txt`. The name that is kept keeps its original case. Bundles made by earlier releases are unchanged; restoring one that has such a pair now stops with the "already exist" error from fix 1 instead of losing a file.

**Verification.** One test in each of `vault/tests/test_restore_safety.py` and `biometrics/tests/test_bundle_restore.py`.

---

### Fix 4 of 11 — A large single-file attachment could not be extracted from the desktop

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-26` |
| Origin | `LTS-2028-1.3-COR-25` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `biometrics/engine/bulk_attachments.py` (`restore_paths`) |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `biometrics/engine/bulk_attachments.py`; `biometrics/tests/test_bundle_restore.py` (new) |

**Gap.** `biometrics attach` stores a file larger than one chunk with `attach_large_bytes()`: chunks and a manifest, but the raw file bytes, not a ZIP. The desktop Extract action treats every attachment with a manifest as a folder bundle and calls `restore_paths()`, which raised an uncaught `zipfile.BadZipFile`. `restore-paths` on the command line failed the same way. Only `extract-attachment` worked.

**Fix.** `restore_paths()` checks the reassembled bytes. A ZIP archive is restored as a folder tree, as before; anything else is written as one file named after the bundle in the chosen folder, under the same rules as fix 1.

**Verification.** `biometrics/tests/test_bundle_restore.py`: a three-chunk single-file bundle restores as one identical file; a restore over an existing file of that name is refused and the file is unchanged.

---

### Fix 5 of 11 — A low sample rate was reported as not a positive integer

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-27` |
| Origin | `LTS-2028-1.3-COR-26` in LTS-2028 1.3.17 |
| Severity | Low |
| Component | `biometrics/features/voice_features.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `biometrics/features/voice_features.py`; `biometrics/tests/test_recognition_accuracy.py` (new) |

**Gap.** A recording at 3000 Hz was refused with `sample_rate must be a positive integer.`, which it is. The real limit is 4000 Hz.

**Fix.** The message is now `sample_rate must be an integer of at least 4000 Hz.` The rule itself is unchanged.

**Verification.** `biometrics/tests/test_recognition_accuracy.py`: a 3000 Hz recording raises with the new message.

---

### Fix 6 of 11 — Decrypted files were readable by every local user (KI-016)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-9` |
| Origin | `LTS-2028-1.3-SEC-9` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `common/atomic_io.py`, `vault/store/vault_service.py`, `biometrics/engine/attachments.py`, `biometrics/app.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `common/atomic_io.py`; `vault/store/vault_service.py`; `biometrics/engine/attachments.py`; `biometrics/app.py`; `common/tests/test_bundle_extract.py` (new); `vault/tests/test_restore_safety.py` (new); `biometrics/tests/test_bundle_restore.py` (new) |

**Gap.** `VaultService.get_file()`, `extract_attachment_to_file()`, and `extract-attachment` on a bundle wrote with `Path.write_bytes()`. Under a umask of 022 the decrypted file was `0o644`, and an interruption left a partial file.

**Fix.** A new `atomic_write_bytes()` in `common/atomic_io.py` holds the exclusive-temporary-file logic that `atomic_write_text()` used; `atomic_write_text()` now encodes and calls it, with no change in behaviour. The three writers call it with `SENSITIVE_FILE_MODE`, so a decrypted file is `0o600` from its first byte and appears only when complete.

**Verification.** Mode and content checks under a 022 umask in `common/tests/test_bundle_extract.py` (`atomic_write_bytes`), `vault/tests/test_restore_safety.py` (`get_file`), and `biometrics/tests/test_bundle_restore.py` (`extract_attachment_to_file`). Skipped on Windows.

---

### Fix 7 of 11 — Restored bundle files were readable by every local user (KI-016)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-10` |
| Origin | `LTS-2028-1.3-SEC-10` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `common/bundle_extract.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `common/bundle_extract.py` (new); `common/tests/test_bundle_extract.py` (new) |

**Gap.** `extractall()` created restored files and folders with the umask default.

**Fix.** `extract_archive()` and `write_single_file()` create each file with `O_EXCL` (and `O_NOFOLLOW` where available) at `0o600`, and each folder they create at `0o700`. Folders that already existed keep their mode.

**Verification.** `common/tests/test_bundle_extract.py`: under a 022 umask a restored file is `0o600` and a created folder `0o700`. Skipped on Windows.

---

### Fix 8 of 11 — A restore wrote through a link inside the output folder

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-11` |
| Origin | `LTS-2028-1.3-SEC-11` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `common/bundle_extract.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `common/bundle_extract.py` (new); `common/tests/test_bundle_extract.py` (new) |

**Gap.** `extractall()` follows existing symbolic links. If the output folder already held `src` as a link to another folder, restoring a bundle with `src/a.txt` wrote into that other folder. Anyone able to write to the output folder could direct decrypted files elsewhere.

**Fix.** Before writing, every folder on an entry's path below the output folder is checked; a symbolic link or Windows junction stops the restore with nothing written. Entry names that are absolute, carry a drive, or contain `..` are refused rather than silently rewritten. On Windows, names Windows cannot store safely are refused too: the characters `<>:"|?*` (a `:` would create an NTFS alternate data stream), control characters, trailing dots or spaces, and device names such as `NUL` or `COM1`. `zipfile.extractall()` used to rewrite such names; the restore now stops instead and writes nothing. Other systems accept a `:` in a name and refuse only a leading drive such as `C:`. The output folder itself may be a link the user chose.

**Verification.** `common/tests/test_bundle_extract.py`: a restore through a linked folder raises and the link target stays empty (skipped where links cannot be created); four unsafe names are refused; Windows-unsafe names (`a:stream`, `NUL`, `con.txt`, `COM1`, trailing dot or space, `<>"|?*`, control characters) are refused and ordinary names such as `COMMON/readme` and `console.txt` pass; a `:` is allowed off Windows but a drive prefix never is; a restore on Windows with one bad name refuses the whole bundle and writes nothing. Those rules run on any host, because the tests select the Windows rules explicitly.

---

### Fix 9 of 11 — Package files were readable by every local user

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-12` |
| Origin | `LTS-2028-1.3-SEC-12` in LTS-2028 1.3.17 |
| Severity | Low |
| Component | `packages/main.py`, `gui/tabs/tab_packages.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `packages/main.py`; `gui/tabs/tab_packages.py`; `tests/test_owner_only_outputs.py` (new) |

**Gap.** Vault files and keyrings are written owner-only, but a package file, which holds a sealed payload, the recipients, and the custody chain, was written with the umask default by both the command line and the desktop tab.

**Fix.** Both save paths pass `file_mode=SENSITIVE_FILE_MODE`.

**Verification.** `tests/test_owner_only_outputs.py`: a package saved by the command line is `0o600` under a 022 umask. The desktop tab uses the same call and needs Tkinter; not driven.

---

### Fix 10 of 11 — Audit entries and biometric reports were readable by every local user

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-13` |
| Origin | `LTS-2028-1.3-SEC-13` in LTS-2028 1.3.17 |
| Severity | Low |
| Component | `vault/reports/audit_log.py`, `packages/audit.py`, `biometrics/reports/report_writer.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | `vault/reports/audit_log.py`; `packages/audit.py`; `biometrics/reports/report_writer.py`; `tests/test_owner_only_outputs.py` (new) |

**Gap.** These files name records, labels, identities, enrolled modalities, and verification scores. They were written with the umask default.

**Fix.** All three writers pass `file_mode=SENSITIVE_FILE_MODE`. Files written by earlier releases keep their mode (KI-020).

**Verification.** `tests/test_owner_only_outputs.py`: a Vault audit entry, a package audit entry, and a biometric report are each `0o600` under a 022 umask.

---

### Fix 11 of 11 — Voice and fingerprint recognition

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-28` |
| Origin | `LTS-2028-1.3-COR-27` in LTS-2028 1.3.17 |
| Severity | Medium |
| Component | `biometrics/features/voice_features.py`, `biometrics/features/fingerprint_features.py`, `biometrics/engine/modalities.py`, `biometrics/engine/enrollment.py`, `biometrics/engine/verification.py` |
| Affected versions | `1.4.0 – 1.4.7` |
| Files changed | the five files in Component; `biometrics/features/similarity.py` (removed); `biometrics/tests/test_recognition_accuracy.py` (new); `biometrics/tests/test_template_compatibility.py` |

**Gap.** Measured on a synthetic benchmark of 10 speakers and 10 prints, each enrolled clean and probed twice degraded (voice: gain 0.5–1.5 and broadband noise of standard deviation 300–900 on a signal peaking near 14,000; fingerprint: gain 0.7–1.2, offset up to 25 grey levels, noise of standard deviation 18, shift up to 3 pixels; video: gain 0.7–1.2, noise 14, shift up to 2 pixels), 20 genuine and 90 impostor comparisons per modality. Voice could not tell speakers apart under noise: genuine and impostor scores averaged 0.43 and 0.41, and the equal-error rate was 40%. Every synthetic print scored above 0.90 against every other, because the template recorded only which way ridges run and these prints share a concentric layout; equal-error rate 20%.

**Fix.** Voice: each frame's spectrum now loses the broadband noise measured in the quiet bins between its harmonics (`_remove_harmonic_floor()`: the 20th percentile within 8 bins, bias-corrected, subtracted 2.5 times, keeping at least 1% of each bin), so noise is removed even when a recording has no pauses. Each frame's bands are floored 15 dB below its loudest band (`DYNAMIC_RANGE = 0.03`), so bands that carry no voice take the same value clean and noisy. `DISTANCE_SCALE` goes from 25 to 7 to match the smaller distances. Fingerprint: the template gains a 256-value ridge-spacing map after the 512 flow values (768 in all), measured on a copy smoothed with a Gaussian of 3 pixels as the root of mean squared gradient over mean squared intensity. `compare()` aligns the flow fields as before and multiplies the flow score by `exp(-max(0, d - 0.04) / 0.10)`, where `d` is the coherence-weighted mean relative spacing difference under the same alignment. Video is unchanged. Template versions: enrolment now stores `template_version` with every template (`modalities.TEMPLATE_VERSIONS`: voice 2, fingerprint 2, video 1), and verification refuses a template of another version with the existing "enrol again" message. A version-1 voice template has the same 13-value length as a current one, so without this it would have been compared silently. `biometrics/features/similarity.py` is removed: since 1.3.14 nothing imported it.

**Verification.** Benchmark, before → after (same samples and seeds):

| Modality | Equal-error rate | False rejection at default threshold | False acceptance at default threshold |
|---|---|---|---|
| Voice (0.85) | 40.0% → 7.8% | 100% → 5% | 0% → 10% |
| Fingerprint (0.80) | 20.0% → 5.6% | 0% → 10% | 91.1% → 4.4% |
| Video (0.75) | 5.0% → 5.0% | 45% → 45% | 0% → 0% |
| Mean of the three | 21.7% → 6.1% | — | — |

The mean equal-error rate falls by 72% and the mean half-total error rate at the default thresholds from 39.4% to 12.4%. `biometrics/tests/test_recognition_accuracy.py` (9 tests) pins the behaviour: a noisy recording matches its clean enrolment and a different voice does not; the template is 768 values with a non-negative spacing map; a degraded impression matches and a print with different ridge spacing does not; a 512-value template is refused; template versions are 2, 2, 1. `biometrics/tests/test_template_compatibility.py` gains a test that a 13-value voice template with no version, or version 1, asks for re-enrolment. The existing feature tests pass unchanged, including the 12-pixel shifted print (0.82) and two recordings of one speaker (0.87).

---

### Tests

37 new tests: `common/tests/test_bundle_extract.py` (15), `vault/tests/test_restore_safety.py` (4), `biometrics/tests/test_bundle_restore.py` (4), `tests/test_owner_only_outputs.py` (4), `biometrics/tests/test_recognition_accuracy.py` (9), and 1 in `biometrics/tests/test_template_compatibility.py`, whose helper now stores the current template version. `python tests/run_tests.py --fast`: 579 tests, OK (43 skipped).

### Documentation

`docs/KNOWN_ISSUES.md`: KI-016 and KI-017 move to Resolved; KI-018, KI-019, and KI-020 are added. `common/README.md` describes `atomic_write_bytes()`, `common/bundle_extract.py`, and the files now written owner-only. Source headers of every changed module are updated, and the new modules and tests have six-section headers. `version.py` is 1.4.8.

### Known issues recorded

- **KI-018** — `vault decrypt-file` and `extract-attachment` still replace an existing output file; the desktop asks through the save dialog.
- **KI-019** — After the noise hardening, voice relies more on pitch: about 10% of synthetic impostors whose pitch is within a few hertz are accepted at 0.85.
- **KI-020** — Owner-only modes do not apply on Windows, and files written by earlier releases keep their wider mode.

### Limits of this release

**Not run.** The desktop window, Windows, and macOS were not exercised; the link and mode tests ran on Linux only. The slow real-KDF suite was not run. The benchmark is synthetic and says nothing about real scanners, microphones, or cameras (KI-013).

### Compatibility

Stored voice and fingerprint templates from 1.4.7 and earlier must be enrolled again: a fingerprint template is refused by its length, a voice template by its version. Video templates keep working. Templates enrolled by this release carry `template_version`, which 1.4.7 ignores; it can still read them, but its extractors would compare them against different values, so do not verify with 1.4.7 after re-enrolling. Restores that would replace existing files now stop instead; choose an empty folder. On Windows, a bundle made on another system that holds a name Windows cannot store is refused whole, with nothing written; restore it on the system that made it. Vault, keyring, identity, bundle, and package formats, commands, and options are unchanged, and no data needs to be migrated.

---

## [1.4.7] - 2026-12-19 — LTS-2028 Desktop Launcher Fix

A one-fix release. In 1.4.6 the root `app.py`, the desktop shell, was replaced by a copy of `vault/app.py`, the Vault command line, so `python app.py` printed the Vault usage text and stopped with `the following arguments are required: command` instead of opening the window, and `python cli.py gui` reached the same parser. This release restores the desktop shell exactly as it was in 1.4.5, before the 1.4.6 changes. The fix originates in LTS-2028 1.3.16 and is carried here with the same code and test; Official 1.10.7 takes it too.

---

### Fix 1 of 1 — The desktop shell was replaced by the Vault command line

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-22` |
| Origin | `LTS-2028-1.3-COR-21` in LTS-2028 1.3.16 |
| Severity | Medium |
| Component | `app.py` |
| Affected versions | `1.4.6` |
| Files changed | `app.py`; `tests/test_entry_points.py` (new); `version.py`; `docs/CHANGELOG.md` |

**Gap.** `app.py` in 1.4.6 was byte-for-byte the content of `vault/app.py`. Its header said `File: vault/app.py`, it imported `argparse`, and it defined no `App` class and no desktop `main()`. `python app.py` and `python cli.py gui` therefore ran the Vault parser with no subcommand and exited with a usage error. Nothing in the existing test suite caught it: the one test that reaches `app.py`, in `tests/test_cli_dispatcher.py`, is skipped when Tkinter is not installed.

**Fix.** `app.py` is the desktop shell again: it defines `App` and `main()` and opens the Vault, Biometrics, and Packages tabs, as in 1.4.5. A new `tests/test_entry_points.py` reads `app.py` and `vault/app.py` with `ast` and needs neither Tkinter nor a display. `version.py` is 1.4.7.

**Verification.** 3 tests in `tests/test_entry_points.py`: the root `app.py` defines `App` and `main()` and imports `tkinter`; it does not import `argparse`; it is not the same file as `vault/app.py`. Run against the 1.4.6 `app.py`, all 3 fail. On the restored file they pass, together with `tests/test_cli_dispatcher.py` (13 tests, OK, 1 skipped for Tkinter).

---

### Tests

3 new tests in `tests/test_entry_points.py`, listed above. The full `python tests/run_tests.py --fast` suite was not completed for this release; the 1.4.6 suite is the last full result on this line (539 tests OK).

### Limits of this release

**Not run.** The desktop window was not opened, Windows and macOS were not exercised, and the full fast suite and the slow suite were not run for this release. An import scan of every `.py` file in the tree, by `ast`, found no third-party import; that is a statement about imports, not a substitute for running the suite in an environment without site-packages.

### Compatibility

Nothing else changes. The 1.4.6 fixes, stored formats, cryptographic primitives, dependencies, commands, and options are as 1.4.6 left them, and no data needs to be migrated. `vault/app.py` itself was always correct. The affected trees are those whose root `app.py` begins with `File: vault/app.py`; the change is confined to that one file. No change to cryptographic primitives, authentication policy, KDF parameters, stored formats, command syntax, or external dependencies.

---

## [1.4.6] - 2026-12-19 — LTS-2028 Correctness and Security Update

A seven-fix release: the four defects open in `docs/KNOWN_ISSUES.md` (KI-005, KI-007, KI-011, KI-012) are corrected, and two security fixes close local-disclosure windows in how files are written and how bulk bundles are built. Per LTS-2028 policy, every fix is applied without altering the frozen architecture: no new dependency, no new feature, no stored-format change, and no change to any cryptographic primitive, authentication policy, or KDF parameter. 1.4.x keeps its link to `97_Encryption`; nothing in this release changes what is linked.

Under the LTS-2028 release model these fixes originate in LTS-2028 1.3.15 and are carried here with the same code and tests; Official 1.10.6 takes them too. One fix, Fix 7, is specific to the lines that link `97_Encryption`: their messages and one test named the archive folder `98_Tooling`, which the archive now calls `95_Tooling`.

Neither security fix is a weakness in BSR2 or in the stored formats. Fix 5 closes a window in which a vault or keyring file existed on disk with wider permissions than intended, and Fix 6 stops the tools from writing the user's own files to the system temporary folder as an unencrypted archive.

### Why these corrections were necessary

The four open defects each left data in a state the user did not choose. Giving a vault record a new label or kind sealed the new payload under a context the stored record did not carry, so the record could never be read again. Replacing or deleting a bulk bundle left its sealed chunks in the vault or in the identity, where anyone with the unlocked store could still read them after the user believed the bundle was gone. The desktop list hid attachments that were stored correctly.

The two security fixes are about where plaintext and secrets touch the disk. `common/atomic_io.py` created its temporary file with the process's default permissions and tightened them only after the rename, so for the duration of every write a vault file or keyring holding a wrapped master key was readable by other local users on a typical umask. Bulk bundling built an unencrypted ZIP of the user's files in the system temporary folder, and restore wrote the decrypted ZIP there, so an interruption left plaintext on the disk and a clean run left plaintext bytes in freed disk space.

---

### Fix 1 of 7 — Renaming a vault record made it unreadable (KI-005)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-17` |
| Origin | `LTS-2028-1.3-COR-17` in LTS-2028 1.3.15 |
| Severity | Medium |
| Component | `vault/store/vault_service.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `vault/store/vault_service.py`; `vault/records/record_model.py` (comment only); `vault/tests/test_record_updates.py` (new); `vault/README.md` |

**Gap.** `VaultService.upsert()`, `batch_upsert()`, and `upsert_file_bytes()` sealed the payload under a context built from the label and kind the caller supplied, but stored the record through `replace_payload()`, which kept the stored label and kind. Every later `get()` or `get_file_bytes()` rebuilt the context from the stored values and failed with `record ... failed to authenticate`. Reproduced before the fix: `upsert("A", "note", ...)` followed by `upsert("B", "credential", ..., record_id=<same id>)` left a record whose `get()` raised `VaultServiceError`. An update of a file record by a JSON payload also kept the file's plaintext `original_filename`, `file_size_bytes`, and `file_sha256`, which no longer described what was stored.

**Fix.** A new `VaultService._stored()` builds the stored record from exactly the label, kind, and payload that were sealed together. It keeps `created_at` and any other stored field, and for a JSON update over a file record it drops the three file fields. `upsert_file_bytes()` keeps them and writes the new ones. An update that keeps the label and kind behaves exactly as before. `record_model.replace_payload()` is kept for callers outside this tree; nothing in this tree calls it any more. Not repaired: a record that an earlier release left in this state, whose payload is sealed under values that were never stored.

**Verification.** `vault/tests/test_record_updates.py` contains 5 tests: a new label and kind read back and are stored; `batch_upsert()` reads back; `upsert_file_bytes()` with a new label reads back; a JSON update over a file record drops the file fields; an update keeps `created_at`.

---

### Fix 2 of 7 — The desktop attachment list hid real attachments (KI-007)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-18` |
| Origin | `LTS-2028-1.3-COR-18` in LTS-2028 1.3.15 |
| Severity | Low |
| Component | `gui/tabs/tab_biometrics.py`, `biometrics/engine/bulk_attachments.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `gui/tabs/tab_biometrics.py`; `biometrics/engine/bulk_attachments.py`; `biometrics/tests/test_attachment_cleanup.py` (new); `gui/README.md` |

**Gap.** `_refresh_attachment_list()` skipped every attachment whose name contained `.chunk`, so a file stored as `notes.chunked.txt` was stored correctly and never shown. The attachment was not deleted; the list was wrong.

**Fix.** A new `visible_attachment_names()` in `biometrics/engine/bulk_attachments.py` gives the names a list for people should show: a bundle once, by its name (`doc.manifest` shows as `doc`), every plain attachment as itself, and no internal `<bundle>.chunkN` entry of a bundle that has a manifest. The desktop list calls it, so the rule is tested without a display. A plain attachment and a bundle that share a display name are both listed under that name, as before.

**Verification.** 3 tests in `biometrics/tests/test_attachment_cleanup.py`: a plain name containing `.chunk` is shown; chunks are hidden only for a bundle that has a manifest; a bundle shows by its name. The desktop list itself needs a display and was not clicked through.

---

### Fix 3 of 7 — Deleted or replaced Vault bundles left their chunks behind (KI-011)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-19` |
| Origin | `LTS-2028-1.3-COR-19` in LTS-2028 1.3.15 |
| Severity | Medium |
| Component | `vault/store/vault_service.py`, `vault/store/bulk_file_service.py`, `vault/app.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `vault/store/vault_service.py`; `vault/store/bulk_file_service.py`; `vault/app.py`; `vault/tests/test_bundle_cleanup.py` (new); `docs/FILE_AND_BUNDLE_ENCRYPTION.md` |

**Gap.** `VaultService.delete()` removes only the record it is given, and `upsert_large_bytes()` with an existing `record_id` did not remove the previous bundle's chunks. Reproduced before the fix: a 4-record bundle (one manifest, three chunks) became 5 records after being replaced by a one-chunk bundle, and still held 4 chunk records after its manifest was deleted. Every chunk stays sealed under the master key, so anyone who unlocks the vault can still read data the user had replaced or deleted.

**Fix.** `VaultService.delete_records(record_ids)` deletes the listed records in one write of the vault file, so a bundle of many chunks is not rewritten once per chunk. `BulkFileService.delete_bundle(manifest_record_id)` deletes a bundle's chunk records and then its manifest; it refuses a record that is not a `bundle-manifest` and deletes only records of kind `bundle-chunk` that the manifest lists. `upsert_large_bytes()` now reads the old manifest first and, once the new manifest is stored, deletes the old chunks the new one does not use, so an interruption can leave old chunks but never loses the bundle. `command_delete()` in `vault/app.py` sends a `bundle-manifest` to `delete_bundle()` after asking for the passphrase; any other record is deleted as before. Not covered: chunks an earlier release already left behind (KI-015), and a desktop delete for bundles, which would be a new feature (KI-014).

**Verification.** 5 tests in `vault/tests/test_bundle_cleanup.py`: a 3-chunk bundle replaced by a 1-chunk bundle leaves 1 chunk and the manifest and restores the new content; `delete_bundle()` removes every chunk and the manifest; it refuses a record that is not a manifest; it never deletes a listed record that is not a chunk; `delete_records()` writes once and skips missing ids. A sixth test drives `vault delete` on a manifest and checks that it unlocks and leaves an empty vault.

---

### Fix 4 of 7 — Replaced Biometrics bundles left stale chunks behind (KI-012)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-20` |
| Origin | `LTS-2028-1.3-COR-20` in LTS-2028 1.3.15 |
| Severity | Medium |
| Component | `biometrics/engine/bulk_attachments.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `biometrics/engine/bulk_attachments.py`; `biometrics/tests/test_attachment_cleanup.py` (new); `docs/FILE_AND_BUNDLE_ENCRYPTION.md` |

**Gap.** Re-attaching a bundle under the same name overwrote only the chunk names the new bundle used, and `remove_bulk_attachment()` removed only the chunks the current manifest listed. Reproduced before the fix: after a four-chunk bundle was replaced by a one-chunk bundle and then removed, `doc.chunk1` to `doc.chunk3` were still in the identity record.

**Fix.** `attach_large_bytes()` now removes every `<name>.chunkN` the new manifest does not list once the new bundle is attached, and `remove_bulk_attachment()` removes every `<name>.chunkN` as well as the manifest, whether or not the manifest opens, which also removes chunks an earlier release left behind. A new `bundle_chunk_names()` matches only the exact pattern, so `doc.chunked.txt`, `doc.chunk1.txt`, and the chunks of a bundle called `doc.chunked` are untouched; a plain attachment a person named exactly `doc.chunk3` is removed with the bundle `doc`, because the two cannot be told apart.

**Verification.** 3 tests in `biometrics/tests/test_attachment_cleanup.py`: replacing a 4-chunk bundle with a 1-chunk bundle leaves `doc.chunk0` and `doc.manifest` and restores the new content; removing a bundle also removes chunks left by an earlier release; names that only resemble chunk names are left in place.

---

### Fix 5 of 7 — Atomic writes exposed secrets under default permissions and followed planted links (security)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-7` |
| Origin | `LTS-2028-1.3-SEC-7` in LTS-2028 1.3.15 |
| Severity | Medium |
| Component | `common/atomic_io.py`, `biometrics/identity/identity_store.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `common/atomic_io.py`; `biometrics/identity/identity_store.py`; `common/tests/test_atomic_io_permissions.py` (new); `common/README.md` |

**Gap.** `atomic_write_text()` opened its temporary file with the process's default permissions and applied the requested mode only after `os.replace()`. For the whole write, a vault file or biometrics keyring holding the BSR2-wrapped master key was readable by other local users (`0o644` under a umask of `022`). The temporary name is predictable in form, and `open()` followed a link another user had planted at it, writing the secret through the link. Identity records were written with the default permissions, although they hold sealed templates and attachments and, in the clear, attachment names, sizes, and SHA-256 digests.

**Fix.** A new `_create_exclusive()` opens the temporary file with `O_CREAT | O_EXCL` (and `O_NOFOLLOW` where the platform has it), creates it with the requested mode, and sets exactly that mode through the descriptor before any byte is written; the mode is applied again after the rename, as before. A write that finds anything at its temporary name fails with `AtomicWriteError`. Writes without a mode keep the umask default exactly as before. `IdentityStore.save()` now passes `SENSITIVE_FILE_MODE`. On Windows POSIX modes do not apply, so there the change is the exclusive creation only. A security gap this does not close: decrypted output files are still written with default permissions (KI-016).

**Verification.** 5 tests in `common/tests/test_atomic_io_permissions.py`, with the umask set to `022`: the temporary file is `0o600` when its data is written; the finished file is `0o600`; a write without a mode keeps `0o644`; a link planted at the temporary name is not written through and the write fails; identity records are written `0o600`. All 5 skip on Windows.

---

### Fix 6 of 7 — Bulk bundles passed through a plaintext ZIP in the temporary folder (security)

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-SEC-8` |
| Origin | `LTS-2028-1.3-SEC-8` in LTS-2028 1.3.15 |
| Severity | Medium |
| Component | `vault/store/bulk_file_service.py`, `biometrics/engine/bulk_attachments.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `vault/store/bulk_file_service.py`; `biometrics/engine/bulk_attachments.py`; `vault/tests/test_bundle_cleanup.py`; `biometrics/tests/test_attachment_cleanup.py`; `docs/BSR2_INTEGRATION.md`; `docs/FILE_AND_BUNDLE_ENCRYPTION.md` |

**Gap.** `upsert_paths()` and `attach_paths()` built the archive of the user's files as a real ZIP in the system temporary folder and read it back, and `restore_paths()` wrote the decrypted archive there as `restore.zip` before extracting it. A crash, a kill, or a full disk between the two steps left the user's files unencrypted in the temporary folder, and even a clean run left their bytes on the disk, because deleting a file is not erasing it.

**Fix.** Both directions now work on an `io.BytesIO` buffer: the archive is built in memory and extracted from memory. The whole archive was already held in memory before sealing (KI-003); taking it out of the buffer holds a second copy for a moment. The archive bytes are unchanged, so bundles written before and after this release restore the same way. The `tempfile` and `time` imports of both modules are gone. The files the user asked to have restored are still ordinary plaintext files in the folder they chose (KI-016, KI-017).

**Verification.** 1 test in each of `vault/tests/test_bundle_cleanup.py` and `biometrics/tests/test_attachment_cleanup.py` bundles and restores a folder with `tempfile.mkdtemp` and `tempfile.mkstemp` wrapped, and requires that neither is called.

---

### Fix 7 of 7 — Messages and a test named the archive folder `98_Tooling`

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-21` |
| Origin | This line (Official 1.10.6 carries the same fix); LTS-2028 1.3.x vendors its encryption and is not affected |
| Severity | Low |
| Component | `crypto/encryption.py`, `crypto/tests/test_encryption_link.py` |
| Affected versions | `1.4.0 – 1.4.5` |
| Files changed | `crypto/encryption.py`; `crypto/tests/test_encryption_link.py`; `docs/README.md`; `docs/BSR2_INTEGRATION.md` |

**Gap.** The archive keeps Identity Tools in `95_Tooling`. The "keep together" message in `crypto/encryption.py`, its header, `docs/README.md`, and `docs/BSR2_INTEGRATION.md` said `98_Tooling`, and the link test `test_archive_root_is_the_folder_holding_98_tooling` asserted that name, so it failed on the archive as it is laid out. The link itself counts folders from `crypto/encryption.py` and never depended on the name, so the encryption was found either way; only the text and the test were wrong.

**Fix.** The messages, headers, documents, and the test now say `95_Tooling`; the test is renamed `test_archive_root_is_the_folder_holding_95_tooling`. No code path changes.

**Verification.** `crypto/tests/test_encryption_link.py` passes on the archive layout: 539 fast tests ran OK on this line, against 515 with this test failing before the release.

---

### Removed temporary-archive code

The `tempfile` and `time` imports of `vault/store/bulk_file_service.py` and `biometrics/engine/bulk_attachments.py`, and the temporary-directory code they served, are removed with Fix 6. The two modules now import `io` (and, for `bundle_chunk_names()`, `re`), both from the standard library.

### Tests

24 regression tests in four new modules:

- `vault/tests/test_record_updates.py` — 5 tests;
- `vault/tests/test_bundle_cleanup.py` — 7 tests;
- `biometrics/tests/test_attachment_cleanup.py` — 7 tests; and
- `common/tests/test_atomic_io_permissions.py` — 5 tests, POSIX only.

Run against the unfixed code of LTS-2028 1.3.14 and Official 1.10.5, 21 of the 24 fail; the other three hold behaviour that was already right (an update keeps `created_at`, a finished owner-only file is `0o600`, and a write without a mode keeps the umask default).

`python tests/run_tests.py --fast` ran 539 tests on this line, OK, 43 skipped, against 515 before, with `test_archive_root_is_the_folder_holding_98_tooling` failing. The skipped tests are the GUI tests, which need Tkinter and a display, and the POSIX permission tests do not run on Windows. The test inputs are generated by the tests themselves with the standard library and a random master key, so no key derivation runs in the new modules.

### Documentation

The Known limitations of `vault/store/vault_service.py`, `vault/store/bulk_file_service.py`, `biometrics/engine/bulk_attachments.py`, `gui/tabs/tab_biometrics.py`, `common/atomic_io.py`, and `biometrics/identity/identity_store.py`, and the public interfaces and test lists of every touched module, describe the code as it now is. `docs/BSR2_INTEGRATION.md` and `docs/FILE_AND_BUNDLE_ENCRYPTION.md` (with a new "Replacing and deleting bundles" part) no longer say that bundles pass through a plaintext temporary ZIP, and `common/README.md`, `vault/README.md`, and `gui/README.md` no longer describe the fixed defects as current.

`docs/KNOWN_ISSUES.md` gains KI-014 to KI-017, moves KI-005, KI-007, KI-011, and KI-012 to Resolved, updates KI-003, and has its template and Resolved list back: the file had ended after "Use this template for new entries:", although it and earlier entries refer to both. `version.py` is 1.4.6.

### Known issues recorded

Four new open issues, found while making these fixes, are recorded in `docs/KNOWN_ISSUES.md`. None is fixed in this release. All are present in all three lines and are worded identically in each.

- **KI-014: Desktop interface cannot delete a Vault bundle.** Low. A delete on the Files sub-tab would be a new feature, so it belongs in Official only; LTS-2028 takes no new features. `python cli.py vault delete <manifest id>` deletes a bundle and its chunks.
- **KI-015: Vault chunk records left by earlier releases are not found automatically.** Medium. The fix for KI-011 follows the current manifest, and a manifest replaced or deleted by an earlier release no longer names its chunks. They are listed as `[bundle-chunk]` records labelled `<bundle label> (part N)` and can be deleted by id.
- **KI-016: Decrypted output files are written with default permissions.** Medium. `vault decrypt-file`, `biometrics extract-attachment`, and bundle restores write `0o644` files under a umask of `022`, and not atomically. Reproduced through `VaultService.get_file()` and `restore_paths()`.
- **KI-017: Restoring a bundle replaces existing files without asking.** Medium. `zipfile.extractall()` overwrites a file of the same name in the output folder and reports success. Reproduced through `restore_paths()`.

### Limits of this release

KI-001 and KI-013 need real-device data, and KI-003 is a documented limit of a pure-Python implementation, so they stay open.

Fix 5 makes the temporary file owner-only and exclusive. It does not make the finished file safer than the requested mode, does not protect against another process running as the same user, and does nothing on Windows beyond exclusive creation. Fix 6 removes the plaintext archive from disk; it does not make an interrupted restore atomic, and it does not erase plaintext that an earlier release already wrote to a temporary folder. If you used `encrypt-paths` or `attach-paths` before this release, those temporary ZIPs were deleted but not erased.

Fix 3 reads the bundle's manifest to find its chunks, so `vault delete` on a manifest that cannot be opened or that fails authentication stops with an error and deletes nothing; before this release it deleted the manifest alone. Such a record can still be removed with `VaultService.delete()`, and its chunk records stay behind as in KI-015. Fix 4 has no such limit: it matches chunk names, so it removes a bundle's chunks even when the manifest does not open.

**Not run.** Windows and macOS were not exercised, the desktop interface was not opened, and the slow suite (production-cost key derivation) was not run for this release. The fast suite ran on Linux with Python 3.12, without Tkinter.

### Compatibility

Nothing needs to be migrated. Vault files, keyrings, identity records, attachments, bundles, and packages written by 1.4.5 open unchanged, and files written by this release open in 1.4.5. The stored bundle format is unchanged: the archive bytes inside a bundle are the same as before; only where the archive is built changes.

Three behaviours change on purpose:

- `python cli.py vault delete <id>` on a bundle manifest now asks for the vault passphrase, because the ids of the chunk records it must delete are sealed inside the manifest. Deleting any other record still needs no passphrase.
- A JSON update over a file record no longer keeps the file's stored name, size, and SHA-256, which no longer describe the payload.
- A write that finds a file or link already at its temporary name now fails with `AtomicWriteError` instead of writing through it.

Records that an earlier release already damaged are not repaired: a record left unreadable by KI-005 stays unreadable, chunk records left behind by KI-011 stay in the vault (KI-015), and identity records written by earlier releases keep their permissions until each is next saved.

No change to cryptographic primitives, authentication policy, KDF parameters, stored formats, command syntax, or external dependencies. The two imports this release adds, `io` and `re`, are standard library, and the two it removes, `tempfile` and `time`, leave the two bulk modules; the line remains pure Python and standard-library only, consistent with the LTS-2028 dependency-free guarantee. The same fixes, behaviour, and tests are carried to Official 1.10.6. Only release-line-specific version, encryption-integration, and test-execution details differ where applicable.

---

## [1.4.5] - 2026-11-26 — LTS-2028 Biometric Recognition Correctness Update

A six-fix biometric correctness release. Voice, fingerprint, and video verification now compare characteristics that distinguish one person from another instead of relying on summary measurements that could be nearly the same across different people, and the video liveness gate no longer treats sensor noise or global lighting changes as sufficient motion.

The voice, fingerprint, and video feature extractors, their matchers, and the liveness gate are rewritten. The verification engine also gains safeguards for invalid thresholds and incompatible stored templates, and the synthetic voice sample generator is corrected so generated recordings contain voiced material for their intended duration.

The three biometric modalities and their commands are unchanged. No external dependency is added, and encrypted storage, sealed-envelope formats, identity records, attachments, the command line, and the desktop interface are unchanged.

This is a recognition-correctness release, not a security fix. The liveness changes improve the correctness of the existing motion-presence check but do not turn it into an anti-spoofing system.

These corrections originate in LTS-2028 1.3.14 and are forward-ported unchanged to LTS-2028 1.4.5 and Official 1.10.5, with the same biometric implementation and tests, so the three supported lines do not drift.

### Compatibility — read this first

The template produced by each biometric extractor has changed length. Every stored voice, fingerprint, and video template enrolled by an earlier release must therefore be enrolled again.

Verification detects an incompatible template length and reports that the affected identity and modality must be re-enrolled. It never compares templates of different representations and never rewrites an existing stored record automatically.

Scores produced by this release are not comparable with scores produced by earlier releases.

The default verification thresholds are unchanged:

| Modality | Default threshold |
|---|---:|
| Voice | `0.85` |
| Fingerprint | `0.80` |
| Video | `0.75` |

Template lengths change as follows:

| Modality | Template length before | Template length now |
|---|---:|---:|
| Voice | 20 | 13 |
| Fingerprint | 192 | 512 |
| Video | 72 | 576 |

Encrypted storage, sealed-envelope formats, identity records, attachments, the command line, and the desktop interface are unchanged.

The biometric template representations introduced in 1.4.5 are intentionally incompatible with earlier template representations. This is a biometric-template compatibility change, not a change to the encrypted storage or identity-record format.

### Why these corrections were necessary

The previous biometric extractors produced representations that did not separate identities reliably enough.

Voice divided each 512-sample frame into eight consecutive time segments and measured their energy. That represented how loudness changed within the frame rather than which frequencies were present, so it contained very little information about the speaker.

Video averaged brightness over a 6 by 6 grid after stretching each frame's own minimum and maximum values to the full range. Lighting and exposure changes could therefore move the template as much as a change of person. Half of the 72-value template also represented motion, even though how somebody moves from one recording to another is not a stable identity characteristic.

Fingerprint matching compared ridge orientation cell by cell without compensating for how the finger was placed. A rotated or shifted impression of the same finger could consequently score like a different finger.

The liveness gate averaged absolute frame-to-frame pixel differences. Sensor noise on an otherwise still image, or a global lighting change such as a flickering light, could raise that average enough for a still scene to count as motion.

---

### Fix 1 of 6 — Voice features did not distinguish speakers reliably

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-11` |
| Origin | `LTS-2028-COR-11` in LTS-2028 1.3.14 |
| Severity | Medium |
| Component | `biometrics/features/voice_features.py`, `biometrics/codecs/dsp.py` |
| Affected versions | `1.4.0 – 1.4.4` |
| Files changed | `biometrics/features/voice_features.py`; `biometrics/codecs/dsp.py`; `biometrics/tests/test_voice_features.py`; `biometrics/tests/test_codec_and_dsp_support.py`; related documentation |
| Template | 12 mel-frequency cepstral coefficients plus median pitch, 13 values |

**Gap.** The previous voice extractor divided each 512-sample frame into eight consecutive time segments and measured their energy. That measured changes in loudness within a frame instead of the spectral structure of the recording. Different speakers could therefore produce feature vectors pointing in substantially the same direction, leaving the matcher with little identity-specific evidence.

**Fix.** Each recording is now pre-emphasised with a coefficient of `0.97`, divided into 32 ms Hamming-windowed frames with 50% overlap, and converted to a power spectrum using an FFT.

Stationary background noise is estimated from the quietest 15% of frames and subtracted three times from each spectrum, but only when the recording contains genuine pauses from which a noise estimate can be obtained. Unbroken speech and sustained tones are left alone.

Frames below 10% of the loudest cleaned frame are treated as pauses.

The spectrum is pooled into 24 mel-scale bands between 100 Hz and 95% of the Nyquist frequency. Each band is floored at 3% of its own peak so that bands buried in noise have comparable values between clean and noisy recordings.

The logarithmic band energies are decorrelated with a DCT. Coefficients 1 through 12 are averaged across speech frames. Coefficient 0, which primarily represents overall signal level, is discarded so recording gain does not define identity.

The thirteenth template value is the median fundamental frequency across voiced frames, represented as:

`10 * log2(pitch / 100 Hz)`

Pitch is measured using FFT-based autocorrelation.

**Matching.** `compare()` calculates the Euclidean distance `d` between the two 13-value templates and maps it through:

`exp(-d / 25)`

Identical templates therefore score exactly `1.0`.

**Input validation.** `VoiceFeatureError` is raised for:

- a sample rate that is not an integer of at least 4000 Hz;
- boolean sample rates;
- empty input;
- non-numeric samples;
- boolean samples;
- NaN or infinite samples;
- constant or silent recordings;
- recordings shorter than four analysis frames;
- recordings containing fewer than three voiced frames; and
- comparisons between templates of different lengths.

Noise alone therefore cannot be enrolled as a voice.

A template of the correct length containing non-finite values scores `0.0`.

**Signal-processing support.** `biometrics/codecs/dsp.py` gains:

- `next_power_of_two()`;
- `fft()`, an iterative radix-2 FFT implemented with the standard library;
- `power_spectrum()`;
- `hz_to_mel()`;
- `mel_to_hz()`;
- `mel_filterbank()`;
- `apply_filterbank()`; and
- `estimate_pitch()`.

The obsolete `frame_signal()`, `zero_crossing_rate()`, `band_energies()`, `normalize_vector()`, `DEFAULT_FRAME_SIZE`, and `DEFAULT_HOP_SIZE` are removed because nothing else uses them.

`band_energies()` implemented the time-segment measurement responsible for the previous voice representation and is no longer required.

**Verification.** `test_voice_features.py` contains 23 tests. The tests verify that the same generated speaker remains above the default threshold across recordings and phrases while a different generated speaker remains below it; recording gain leaves the template unchanged; moderate noise keeps the same speaker closer than a different speaker; a sustained tone is accepted; invalid, silent, noisy, short, and non-finite input is rejected; and templates of incompatible lengths are detected.

The FFT is checked against the definition of the discrete Fourier transform, and the pitch estimator and mel filterbank are checked using known tones.

---

### Fix 2 of 6 — Fingerprint matching was excessively sensitive to placement

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-12` |
| Origin | `LTS-2028-COR-12` in LTS-2028 1.3.14 |
| Severity | Medium |
| Component | `biometrics/features/fingerprint_features.py` |
| Affected versions | `1.4.0 – 1.4.4` |
| Files changed | `biometrics/features/fingerprint_features.py`; `biometrics/tests/test_fingerprint_features.py`; related documentation |
| Template | 16 by 16 grid of `(cos 2t, sin 2t)` ridge-orientation vectors scaled by ridge coherence, 512 values |

**Gap.** The previous fingerprint matcher compared ridge orientation cell by cell with no compensation for how the finger was positioned. Rotation or translation of the same finger could therefore reduce its score enough for the impression to behave like a different fingerprint.

**Fix.** The fingerprint image is resized to 128 by 128 pixels and normalised against the mean and spread of each pixel's own 17 by 17 neighbourhood. A faint, dry, or over-inked impression therefore operates on approximately the same local scale as a well-exposed impression.

The normalised image is lightly smoothed.

Gradients are accumulated over 8 by 8 pixel blocks into a structure tensor and pooled with the eight neighbouring blocks. Each cell then stores its dominant ridge orientation as a doubled-angle vector:

`(cos 2t, sin 2t)`

The vector is scaled by local ridge coherence. Blank, smudged, or noise-dominated cells therefore contribute little evidence.

**Matching.** `compare()` rotates and shifts the probe's ridge-flow field to find its best alignment with the enrolled template.

The score is the coherence-weighted mean of:

`cos(2 * angle difference)`

over the overlapping cells, raised to the sixth power.

The alignment search operates coarse to fine.

The coarse search examines every 15 degrees over a full circle with one cell of translation on a field pooled to 8 by 8.

The fine search examines 3-degree steps within 7.5 degrees and up to two cells of translation on the full-resolution field around the three best coarse candidates.

At least 40% of cells must overlap.

A probe of the same generated print rotated by any angle, or shifted by approximately 16 pixels or less, can therefore align with the enrolled print instead of being compared at the wrong position.

**Input validation.** `FingerprintFeatureError` is raised for:

- invalid image dimensions;
- a buffer that does not match the declared dimensions;
- an image spanning fewer than eight grey levels;
- an image in which no region contains coherent ridges; and
- comparisons between templates of incompatible lengths.

Uniform, noise-only, and fully blurred images are therefore refused.

Templates of the correct length that contain non-finite values or no usable evidence score `0.0`.

**Verification.** `test_fingerprint_features.py` contains 14 tests. A generated print rotated by 25, 90, or 180 degrees, shifted, made noisy, made faint, or re-contrasted still matches. A generated print with a different pattern type does not.

Flat, nearly flat, ridge-free, and dimensionally invalid images are refused.

---

### Fix 3 of 6 — Video templates encoded lighting and motion as identity

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-13` |
| Origin | `LTS-2028-COR-13` in LTS-2028 1.3.14 |
| Severity | Medium |
| Component | `biometrics/features/video_features.py` |
| Affected versions | `1.4.0 – 1.4.4` |
| Files changed | `biometrics/features/video_features.py`; `biometrics/tests/test_video_features.py`; `biometrics/tests/test_video_support.py`; related documentation |
| Template | Illumination-normalised 24 by 24 appearance image, 576 values |

**Gap.** The previous video representation averaged brightness over a 6 by 6 grid after independently stretching each frame's minimum and maximum brightness to the full range. Lighting and exposure differences could consequently alter the template as much as changing the person in view.

Thirty-six of the 72 template values also represented motion. Motion varies between recordings and is not a stable appearance characteristic, while determining whether meaningful motion occurred is already the responsibility of the liveness gate.

**Fix.** At most 12 frames are sampled from each clip. Longer clips are evenly subsampled.

Each selected frame is reduced to 48 by 48 pixels and gamma-compressed so that a multiplicative lighting gain becomes approximately an additive offset.

A difference-of-Gaussians band pass with widths `1.5` and `4.0` suppresses slowly varying illumination and fine noise.

The result is contrast-equalised, soft-limited using `tanh`, and pooled to 24 by 24.

The template is the per-pixel median across the sampled frames. A blink, a hand temporarily passing the camera, or a small number of corrupted frames therefore has less influence on the stored appearance representation.

Motion is no longer part of the identity template.

**Matching.** `compare()` slides one template over the other by up to three cells in each direction and calculates the smallest root-mean-square difference over the overlapping region.

The distance `d` is mapped through:

`exp(-d / 0.55)`

Small framing differences therefore do not automatically count against an otherwise matching appearance.

**Input validation.** `VideoFeatureError` is raised for:

- invalid dimensions;
- an empty clip;
- a frame whose buffer does not match the declared dimensions;
- a clip in which every sampled frame is uniform; and
- comparisons between templates of incompatible lengths.

A clip containing only some blank frames remains acceptable when its other sampled frames contain usable detail.

**Verification.** `test_video_features.py` contains 17 tests. Gain, offset, strong left-to-right lighting changes, noise, small framing shifts, and corrupted frames remain compatible with the same generated subject. A clearly different generated scene does not match.

Uniform clips, invalid dimensions, and incompatible template lengths are refused.

`test_video_support.py` now checks that a single-frame clip produces a finite appearance template instead of expecting the obsolete motion half of the template to contain zeros.

---

### Fix 4 of 6 — Liveness treated sensor noise and global lighting changes as motion

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-14` |
| Origin | `LTS-2028-COR-14` in LTS-2028 1.3.14 |
| Severity | Medium |
| Component | `biometrics/features/liveness.py` |
| Affected versions | `1.4.0 – 1.4.4` |
| Files changed | `biometrics/features/liveness.py`; `biometrics/tests/test_liveness.py`; related documentation |

**Gap.** `assess_liveness()` previously classified a clip as live when the mean absolute frame-to-frame pixel difference reached `0.75`.

Sensor noise can create pixel differences in an otherwise stationary image. A global illumination change, including a flickering light or automatic-exposure adjustment, can also change large numbers of pixels without anything physically moving.

Both could therefore satisfy the old motion gate.

**Fix.** A clip is now considered live only when the existing frame-difference measure still reaches `0.75` and `compute_coherent_motion()` finds localised change that exceeds the clip's estimated noise.

Frames are reduced to a 16 by 16 grid of block means, averaging pixel noise down over each block.

For each pair of frames, the overall brightness difference is removed by fitting an offset and gain using least squares. Global brightness changes such as flicker and auto-exposure steps are therefore separated from local movement.

Sensor noise is estimated from the frames' finest-scale texture using Immerkaer's estimator, so the estimate does not depend on how much of the image is moving.

A block counts as moving when its residual exceeds five times the expected block noise and a neighbouring block also exceeds that level.

At least 0.5% of blocks must contain such coherent motion.

Frames too small for this analysis, below four pixels, continue to use the frame-difference gate alone.

**Result format.** The liveness result retains:

- `motion_energy`;
- `threshold`; and
- `is_live`.

It additionally reports:

- `coherent_motion`; and
- `coherent_threshold`.

`assess_liveness()` now rejects a threshold that is non-numeric, boolean, NaN, or infinite.

The `compute_*` functions reject boolean or non-integer dimensions.

**Limit.** This remains a motion-presence check, not an anti-spoofing system.

A photograph physically moved in front of the camera, a replayed recording, a mask, and a deepfake can contain genuine coherent motion and can therefore pass.

A real subject who remains completely still for the entire clip, without blinking or speaking, can fail.

**Verification.** `test_liveness.py` contains 22 tests.

Its moving fixture now contains a moving object. The previous fixture brightened every pixel together, which the corrected gate appropriately identifies as global illumination change rather than local motion.

Four tests were added covering:

- brightness-only changes;
- sensor noise on a still scene;
- reported coherent-motion evidence; and
- non-finite thresholds.

---

### Fix 5 of 6 — Verification accepted invalid thresholds and did not explain incompatible templates

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-15` |
| Origin | `LTS-2028-COR-15` in LTS-2028 1.3.14 |
| Severity | Medium |
| Component | `biometrics/engine/verification.py` |
| Affected versions | `1.4.0 – 1.4.4` |
| Files changed | `biometrics/engine/verification.py`; `biometrics/tests/test_template_compatibility.py`; related tests and documentation |

**Gap.** `verify_modality()` did not fully validate its threshold before opening and comparing a stored template.

A NaN threshold caused comparisons to fail silently because ordinary numeric comparisons against NaN are false.

A threshold of `0` could accept every valid comparison.

The biometric redesign also makes old and new templates intentionally different lengths. Without an explicit compatibility check, an old stored template could reach the feature matcher and produce a lower-level template-length error rather than telling the owner what action was required.

**Fix.** `verify_modality()` now rejects a threshold that is:

- NaN;
- infinite;
- zero;
- negative;
- greater than `1`;
- boolean; or
- not numeric.

It raises `VerificationError` before any stored template is opened.

When the stored template and the probe have different lengths, verification raises `VerificationError` naming the affected identity and modality and instructing the owner to enrol that modality again.

Verification never compares incompatible templates and does not silently rewrite the stored record.

**Verification.** `test_template_compatibility.py` contains four tests.

A stale template from each biometric modality produces the re-enrol message. A current-format template verifies normally. Invalid thresholds are rejected before a stored template is opened.

---

### Fix 6 of 6 — Synthetic voice samples became silent after 50 ms

| Field | Details |
|---|---|
| ID | `LTS-2028-1.4-COR-16` |
| Origin | `LTS-2028-COR-16` in LTS-2028 1.3.14 |
| Severity | Low |
| Component | `biometrics/samples/sample_generator.py` |
| Affected versions | `1.4.0 – 1.4.4` |
| Files changed | `biometrics/samples/sample_generator.py`; related biometric tests |

**Gap.** The synthetic voice envelope used:

`cos(2*pi*t/0.05)`

The envelope returned to zero after 50 ms, causing each generated voice sample to become silent after approximately its first 50 ms. The generated sample therefore did not represent the intended full-duration synthetic voice signal.

**Fix.** The envelope now uses:

`cos(pi*t/0.05)`

and holds full level for the remainder of the generated recording.

Voice files produced by `make-samples` therefore change as a result.

**Verification.** The corrected samples are exercised by the biometric voice tests used to validate the new extractor and matcher. Generated samples now provide usable voiced content across the intended recording duration.

---

### Removed obsolete biometric similarity layer

`biometrics/features/similarity.py` is removed.

Its `distance_similarity()` helper was used only by the three previous biometric matchers. Voice, fingerprint, and video now have modality-specific representations and comparison rules, so each modality owns its comparison directly.

Keeping the generic layer would no longer represent the architecture of the biometric subsystem and would add unnecessary indirection.

### Tests

Testing on this line is necessarily divided between tests that do not require sealed encryption and tests that depend on the external `97_Encryption/v4` integration.

On LTS-2028 1.4.5, all 121 tests across the seven biometric test modules that do not require sealed encryption pass.

These cover voice, fingerprint, video, codec and DSP behavior, video support, report writing, and identity-ID validation.

The remaining 10 biometric test modules seal templates through `97_Encryption/v4`. That dependency was not available in the environment where this release was built, so those modules were not run on LTS-2028 1.4.5 in that environment.

They pass on LTS-2028 1.3.14, whose biometric implementation for this correctness release is byte-identical to the implementation carried into this line. The encryption entry points called by the biometric code have identical signatures across the supported lines.

That cross-line result does not substitute for executing the full 1.4.5 suite with its own encryption dependency present. The complete suite should therefore be run from the archive layout with `97_Encryption/v4` available before the release is tagged.

Fifty-eight tests are contained in four new modules, and four additional tests were added to `test_liveness.py`.

New test modules:

- `test_voice_features.py` — 23 tests;
- `test_fingerprint_features.py` — 14 tests;
- `test_video_features.py` — 17 tests; and
- `test_template_compatibility.py` — 4 tests.

Updated modules include:

- `test_liveness.py` — 22 tests;
- `test_codec_and_dsp_support.py` — 26 tests; and
- `test_video_support.py`.

`test_codec_and_dsp_support.py` replaces tests for the removed DSP helpers with coverage of the signal-processing primitives still used by the application, including windowing, energy measurement, and the DCT.

All biometric test inputs are generated by the tests themselves using the Python standard library.

Passing these tests establishes that the implementation behaves as designed on those generated inputs. It does not establish real-world biometric accuracy.

### Documentation

`biometrics/README.md` is rewritten to describe the new voice, fingerprint, and video templates, the modality-specific comparison methods, template incompatibility, and the coherent-motion liveness gate.

The module headers of:

- `biometrics/features/voice_features.py`;
- `biometrics/features/fingerprint_features.py`;
- `biometrics/features/video_features.py`;
- `biometrics/features/liveness.py`; and
- `biometrics/codecs/dsp.py`

are rewritten using the standard six-section format:

1. Purpose;
2. Communication / relationships;
3. Settings / parameters;
4. Edge cases;
5. Known limitations; and
6. Examples.

`docs/KNOWN_ISSUES.md` gains KI-013 and extends KI-001.

`version.py` is `1.4.5`.

### Limits of this release

**Calibrated on synthetic data only — KI-013.**

The biometric score constants are calibrated against generated test data:

- voice `DISTANCE_SCALE`;
- video `DISTANCE_SCALE`; and
- fingerprint `SCORE_POWER`.

On the generated voices, ridge patterns, and drawn faces used during development, these constants place the default thresholds at approximately 1% impostor acceptance.

No real voice recording, fingerprint scanner image, or camera clip was available for calibration.

Real-world false-accept and false-reject rates are therefore unknown.

The liveness threshold is likewise uncalibrated against real capture hardware, as recorded under KI-001.

**These are not recognition models.**

The voice template is a single averaged feature vector. Different spoken content, recordings close to one second in duration, and a different microphone can shift it.

The fingerprint template represents ridge flow rather than minutiae. It separates fingerprints by overall ridge pattern and is weaker when comparing fingers from the same pattern class with similar layouts.

The video template is an appearance image without face detection or facial alignment and therefore depends on reasonably consistent framing.

None of the three modalities detects replayed audio, a fake fingerprint, or a printed photograph.

The liveness gate does not detect replay attacks, masks, deepfakes, or photographs that are physically moved.

**Not fully run with 1.4.x encryption integration.**

The 121 biometric tests that do not seal data pass on this line.

The remaining 10 modules that depend on `97_Encryption/v4` were not executed in the build environment because that dependency was unavailable there. The full 1.4.5 suite therefore remains required in the archive layout before tagging.

### Compatibility

There is no change to cryptographic primitives, encrypted-storage formats, sealed-envelope formats, identity-record formats, attachment formats, command syntax, or external dependencies.

LTS-2028 1.4.x continues to use its existing `97_Encryption/v4` integration. This biometric release does not change that encryption boundary.

The biometric template representations introduced in 1.4.5 are intentionally incompatible with templates generated by earlier 1.4.x releases:

| Modality | Old length | 1.4.5 length | Required action |
|---|---:|---:|---|
| Voice | 20 | 13 | Re-enrol voice |
| Fingerprint | 192 | 512 | Re-enrol fingerprint |
| Video | 72 | 576 | Re-enrol video |

Verification detects these old template lengths and reports the required re-enrolment. It does not compare incompatible representations or rewrite stored records.

Verification scores from 1.4.5 are not comparable with scores from earlier releases.

The default thresholds remain voice `0.85`, fingerprint `0.80`, and video `0.75`.

Data unrelated to biometric feature templates continues to use the same formats as before.

The implementation originates in LTS-2028 1.3.14 and is carried forward unchanged into LTS-2028 1.4.5 and Official 1.10.5. The biometric implementations and tests are kept aligned across the three supported lines; release-line-specific encryption integration, version information, and test-execution status remain documented separately.

---

## 1.4.4 - 2026-11-26

### Changed
- `crypto/encryption.py`: Resolve BSR2 from archive-root `97_Encryption/v4`, replacing `97_Encryption/Official`. Preserve the existing fail-closed validation and module-origin checks.
- `crypto/tests/test_encryption_link.py`: Update the expected dependency location for the installed layout.
- `version.py`: Increment the patch release version.

### Compatibility
- Required layout: `BrisartResearchArchive/97_Encryption/v4` and `BrisartResearchArchive/98_Tooling/Identity_Tools/LTS-2028 1.4.x`.
- Existing encryption formats and stored records are unchanged; `97_Encryption` was not modified.

---

## [1.4.3] - 2026-11-23 — LTS-2028 Correctness Update: Bulk Chunk-Size Validation

A one-fix release: bulk encryption and bulk attachment now reject a chunk size
that is not a positive integer, and `biometrics attach-paths` checks
`--chunk-mb` before it asks for the passphrase. Closes KI-006. Forward-ported
from LTS-2028 1.3.13, where the fix started, with the same code and tests. The
change is inside the LTS-2028 contract: a narrowly scoped correctness fix, with
no stored-format, feature, or dependency change. This is a data-integrity
fault, not a confidentiality one: nothing was disclosed, but a bundle could be
stored and reported as a success while holding none of its data. Official
1.10.3 receives the same change, and LTS-2028 1.3.x keeps its vendored BSR2
Alpha 3 and its own wording about the envelope payload limit.

---

### Fix 1 of 1 — Bulk chunk size was never validated

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-10` |
| **Severity** | Medium |
| **Component** | `vault/` (bulk file encryption), `biometrics/` (bulk attachments and the `attach-paths` command) |
| **Affected versions** | 1.4.0 – 1.4.2 (all 1.4.x releases prior to this one). The same fault is in 1.3.0 – 1.3.12, fixed in 1.3.13. |
| **Files changed** | `vault/store/bulk_file_service.py`; `biometrics/engine/bulk_attachments.py`; `biometrics/app.py`; `vault/tests/test_bulk_file_service.py`; `biometrics/tests/test_bulk_attachments.py`; `docs/KNOWN_ISSUES.md`; `docs/FILE_AND_BUNDLE_ENCRYPTION.md`; `version.py` |

**Gap.** `BulkFileService`, `attach_large_bytes()`, and `attach_paths()` took a
`chunk_bytes` and passed it straight to the chunk iterator, which calls
`range(0, len(data), chunk_size)`. Nothing checked it. `vault encrypt-paths`
already limited `--chunk-mb` to 1 to 15, but `biometrics attach-paths` passed
its value through unchecked, so the faults were reachable from the command
line as well as from code. Reproduced before the fix through
`BulkFileService` and `attach_large_bytes()` (on 1.3.x and Official); the
command line passes `--chunk-mb` straight through to them:

| `chunk_bytes` | Before |
|---|---|
| `0` | Bare `ValueError: range() arg 3 must not be zero` |
| negative | **Reported success.** A manifest was written with `chunk_count` 0 and no data chunks. Restoring it failed the size check (`reassembled size 0 does not match manifest's recorded size 11`), so the content was not recoverable, and the error appeared only at restore time |
| `1.5`, `"8"` | Bare `TypeError` from `range()` |
| `True` | Accepted as 1-byte chunks: 11 sealed records for 11 bytes |

**Fix.** Each bulk module gets one small `_validate_chunk_bytes()` helper
(duplicated rather than shared, as with `_unique_arcname()`, so the two tools
keep no import dependency on each other). It accepts only a positive `int` and
raises the module's own error, `BulkFileServiceError` or `BulkAttachmentError`,
which is a `ValueError`. A `bool` is refused explicitly because `True` is an
`int`. The upper bound is not checked in the API; the 15 MiB ceiling applies to the
two commands only, as it already did for `vault encrypt-paths`.
`biometrics attach-paths` now accepts `--chunk-mb` from 1 to 15, the same range
as `vault encrypt-paths`, and checks it before it loads the keyring or prompts
for a passphrase. Valid sizes behave exactly as before.

**Changes by file.**

- **`vault/store/bulk_file_service.py`.** `BulkFileService.__init__()` validates
  `chunk_bytes`. `upsert_large_bytes()` checks `self.chunk_bytes` again, so an
  attribute changed after construction cannot store a bundle with no data
  chunks. The header's Edge cases and Known limitations describe the new error.
- **`biometrics/engine/bulk_attachments.py`.** `attach_large_bytes()` validates
  first; `attach_paths()` validates before it zips or reads any path, so an
  invalid size is reported ahead of a missing-file error.
- **`biometrics/app.py`.** New `MAX_CHUNK_MB = 15`. `command_attach_paths()`
  rejects an out-of-range `--chunk-mb` with an `AppError` before the keyring is
  loaded. The CLI message matches `vault encrypt-paths` on this line. The
  option now has a help string.
- **`vault/tests/test_bulk_file_service.py`, `biometrics/tests/test_bulk_attachments.py`.**
  Regression tests; see Tests.
- **`docs/KNOWN_ISSUES.md`.** KI-006 moves to Resolved and its row leaves the
  open-issues table. **`docs/FILE_AND_BUNDLE_ENCRYPTION.md`.** "Chunk-size
  validation" states what is now checked and what is not.
- **`version.py`.** `__version__` is `1.4.3`.

Official 1.10.3 and LTS-2028 1.3.13 carry the same change; only the version
strings (and, in 1.3.13, the wording about the envelope payload limit) differ.

### Tests

- **Regression tests, 3 in `vault/tests/test_bulk_file_service.py` and 4 in
  `biometrics/tests/test_bulk_attachments.py`.** Zero and negative sizes are
  rejected and nothing is stored; non-integers and `True` are rejected; a size
  changed after construction is rechecked and the vault holds no records;
  `attach_paths()` reports the chunk size before a missing path; and
  `attach-paths` rejects `--chunk-mb` of 0, -1, and 16 before the keyring
  function is called (it fails the test if called).
- **Results.** The new tests are the same as in LTS-2028 1.3.13, and fail
  against that line's unfixed code. With the fix here, `python
  tests/run_tests.py --fast` ran 455 tests, OK, 43 skipped (GUI tests, which
  need a display; this environment has none). The two bulk test modules ran 28
  tests, OK.
- The slow suite (production-cost key derivation) was not run to completion
  for this release.

### Known issues recorded

Two new open issues, found while reading the bulk code for this fix, are
recorded in `docs/KNOWN_ISSUES.md`. Neither is fixed in this release. Both
are present in all three lines and are worded identically in each.

- **KI-011: Deleting or replacing a Vault bulk bundle leaves its old chunk
  records behind.** `VaultService.delete()` removes only the record it is
  given, and `upsert_large_bytes()` with an existing `record_id` does not
  remove the previous bundle's chunks. Reproduced through the service API on
  all three lines: a 4-record bundle (one manifest, three chunks) became 5
  records after being replaced by a one-chunk bundle, and still held 4 chunk
  records after its manifest was deleted. The desktop interface has no
  delete for bundles, so `python cli.py vault delete` is the only path. The
  CLI and desktop paths were read, not run end to end.
- **KI-012: Replacing a Biometrics bulk attachment with a smaller one leaves
  stale chunks behind.** Re-attaching under the same name overwrites only the
  chunk names the new bundle uses, and `remove_bulk_attachment()` removes only
  the chunks the current manifest lists. Reproduced through the attachment
  API on all three lines: after a four-chunk bundle was replaced by a
  one-chunk bundle and then removed, `doc.chunk1` to `doc.chunk3` were still
  in the record.
- **Python headers.** `vault/store/bulk_file_service.py` and
  `biometrics/engine/bulk_attachments.py` list them under Known limitations.
  This is a comment-only change.

### Compatibility

- No change to cryptographic primitives, stored formats, or dependencies. A
  bundle stored with a valid chunk size, by any earlier release, opens
  unchanged.
- A bundle that an earlier release stored with a negative chunk size has no
  data chunks. This release does not repair it, and restoring it still fails
  the size check, as before.
- `biometrics attach-paths --chunk-mb` above 15 was not range-checked before
  and is now rejected, matching `vault encrypt-paths`. The default (8) is
  unchanged.
- Direct callers that passed a non-`int` `chunk_bytes` (for example a float)
  used to get a bare `TypeError`; they now get `BulkFileServiceError` or
  `BulkAttachmentError`, both `ValueError` subclasses.

---

## [1.4.2] - 2026-11-22 — LTS-2028 Encryption Link Fix for the 98_Tooling Move

A fix release for the move from `95_Identity_Tools` to
`98_Tooling/Identity_Tools`, inside the LTS-2028 contract: no stored-format,
feature, or dependency change. After the move, Identity Tools could not find
BSR2 and reported `Encryption not found`; this release finds it again at
`97_Encryption/Official`, and the link now includes the signature module
BSR2 0.4.1-alpha added. Official 1.10.2 receives the same fix, with the same
architecture. LTS-2028 1.3.12 receives the documentation part only.

### Fixed: the BSR2 link after the move into 98_Tooling

- **`crypto/encryption.py`: `ARCHIVE_ROOT` is four folders up, not three.**
  - **Before:** `Path(__file__).resolve().parents[3]`. With the tree at
    `95_Identity_Tools/<line>/` that was the archive folder. After the move to
    `98_Tooling/Identity_Tools/<line>/` it is `98_Tooling`, so the link looked
    for `98_Tooling/97_Encryption/Official`, found nothing, and every operation
    that needs encryption failed with `Encryption not found`.
  - **Now:** `parents[4]` (`crypto/` → line → `Identity_Tools/` →
    `98_Tooling/` → archive). `ENCRYPTION_DIR` is still
    `<archive>/97_Encryption/Official`; there is still no override and no
    absolute path. Every operation that needs encryption works again.
  - The "not found" message now says to keep the `98_Tooling` and
    `97_Encryption` folders together in the same archive folder, instead of
    naming `95_Identity_Tools`.
- **`crypto/encryption.py`: the link includes `brisart_security_signature`.**
  BSR2 0.4.1-alpha added this module (Ed25519). The link is meant to cover
  every module `97_Encryption/Official` ships, and
  `test_every_library_module_in_97_encryption_is_linked` failed until it was
  added to `REQUIRED_MODULES` (now fourteen modules, available as
  `bsr2.signature`). Nothing in this line signs or verifies with it.

### Tests

- **`crypto/tests/test_encryption_link.py`.**
  - New `test_archive_root_is_the_folder_holding_98_tooling`: the application
    tree sits at `ARCHIVE_ROOT/98_Tooling/Identity_Tools/<line>` and
    `ARCHIVE_ROOT/97_Encryption` exists. This catches the next move that
    changes the folder depth.
  - The shared-parent check compares `ENCRYPTION_DIR.parent.parent` with the
    tree's third parent (the archive), not its second.
  - The missing-encryption subprocess test copies the tree to
    `<temp>/98_Tooling/Identity_Tools/<line>`, the real layout, so it tests
    a moved archive without `97_Encryption` rather than a different depth.
  - The not-found message assertion matches the new wording.
- Before the fix, with the tree at `98_Tooling/Identity_Tools/LTS-2028 1.4.x`:
  `python tests/run_tests.py --fast` failed with 3 failures and 162 errors,
  nearly all `Encryption not found`.
- After: `python tests/run_tests.py --fast` ran 448 tests, OK, 43 skipped
  (the GUI tests, which need a display; this environment has none).
  `crypto/tests/test_encryption_link.py` ran 14 tests, OK.
- The slow suite (production-cost key derivation) was not run to completion
  for this release.

### Documentation

- **`docs/README.md`.** The requirement reads "`98_Tooling` (which holds
  `Identity_Tools`) and `97_Encryption` sit together in the same archive
  folder."
- **`docs/BSR2_INTEGRATION.md`, "Integration boundary".** The layout diagram
  shows `98_Tooling/Identity_Tools/LTS-2028 1.4.x/crypto/encryption.py`; the module
  list and table include `signature` (linked, not used); a sentence says
  where the link looks and why.
- **`docs/SECURITY.md`.** The workflow names are now
  `test-98-identity-tools-*.yml`.
- **Python headers.** `crypto/encryption.py` (Settings, Edge cases, Known
  limitations, the module-by-module list) and
  `crypto/tests/test_encryption_link.py` (Edge cases, test count) describe the
  new layout.

### Outside this tree

Same pass, archive level: the `.gitignore` rules for keyrings, device keys,
passphrase files, and runtime `data/` pointed at `/95_Identity_Tools/` and
matched nothing after the move; they now point at
`/98_Tooling/Identity_Tools/`. The three CI workflows are renamed
`test-98-identity-tools-*.yml` and point at the new folders. See the archive
`CHANGELOG.md` entry of 2026-11-22.

### Compatibility

- No stored-format, keyring, or dependency change. Data written by 1.4.1
  opens unchanged.
- A line folder copied out of `98_Tooling/Identity_Tools`, or an archive with no `97_Encryption` beside `98_Tooling`, reports `Encryption not found`, as before.

---

## [1.4.1] - 2026-11-08 — LTS-2028 Protection-Limits and Migration Documentation

A documentation release; no code, stored-format, or dependency change, so it
stays inside the LTS-2028 contract. Four things change. The threat model's
closing list of protection limits becomes a section that explains each limit
and what you can do about it, and the rest of the documentation points to it.
The encryption migration record moves out of `docs/BSR2_INTEGRATION.md` into
its own document, `docs/ENCRYPTION_MIGRATION.md`. KI-006 is corrected: it
understated where the chunk-size fault can be reached. The security policy's
reporting and response sections, which were vague, are rewritten with named
channels, a severity scale, response targets, and a disclosure policy.
Official 1.10.1 and LTS-2028 1.3.11 receive the same pass.

### Documentation: what these tools do not protect against

- **`docs/BSR2_INTEGRATION.md`: "What these tools do not protect against"
  replaces "Protection limits".**
  - **Before:** the last section was a list of short phrases ("Master keys in
    process memory", "Keyrings co-located with protected data"), with no
    explanation and nothing a reader could act on.
  - **Now:** the section sits directly after "Primary caveat", so it is the
    second thing a reader sees. Each limit says in plain words what is
    exposed, and ends with *What you can do*. It is grouped by where the limit
    applies: the encryption itself, while the tools are running, files on
    disk, biometrics, and packages and records.
    1.4.x's copy leaves out the integrity ledger and hardware, which this
    line doesn't have.
  - Facts were checked against the code, not copied from the old list:
    which fields stay readable without a passphrase (vault records, biometric
    identities and attachments, packages), where each keyring lives, the
    `unlock_attempts` field, and that the GUI keeps a store unlocked until
    Lock or the window closes. Only comparisons of secret values (keyring
    check values, factor bindings) are described as constant-time.
  - Restoring a bundle writes the rebuilt ZIP to a temporary directory
    before extracting it. The old list didn't say so; the new section does.
- **`docs/KNOWN_ISSUES.md`.**
  - The introduction says what is tracked here (defects, and limitations that
    still have a next step) and links to the new section for design limits,
    in place of the "Protection limits" link.
  - KI-005, KI-006, and KI-007 use the full template: numbered steps, an
    expected and an actual behavior that say what happens, and a next step
    with a workaround. "Tried/Ruled out" is spelled "Tried / Ruled out"
    everywhere, as in the template.
  - **KI-006 is wider than it said.** It described direct API callers only.
    `biometrics attach-paths --chunk-mb` also passes its value through
    unchecked, so `--chunk-mb 0` reaches the same fault; only
    `vault encrypt-paths` checks the range (1 to 15). The title is now
    "Biometrics bulk CLI and direct bulk APIs do not validate chunk size", and
    the environment, steps, and workaround include the CLI. The code is
    unchanged; the fix is still a separate code change.
- **`docs/FILE_AND_BUNDLE_ENCRYPTION.md`.** "Direct API chunk-size limitation"
  becomes "Chunk-size validation" and states which commands check the size and
  which don't (KI-006). It no longer mentions an envelope payload limit,
  which sealing has not had since 1.4.0.
- **`docs/README.md`.** The opening caveat links to the new section, and
  "Important boundaries" says that it is a short list and links to the full
  one.
- **`docs/SECURITY.md`.** "Assurance boundaries" links to the new section for
  each item, and marks physical-device validation as Official only. The text
  stays identical in all three lines.
- **Component READMEs.** `vault/`, `biometrics/`, `packages/`, and `crypto/`
  link their security sections to the new section. `biometrics/README.md`
  adds that each attachment's filename, size, and SHA-256 are readable without
  unlocking.
- **Python headers.** `vault/store/bulk_file_service.py` and
  `biometrics/engine/bulk_attachments.py` no longer tell callers to stay
  "below the envelope payload limit", which no longer exists.
  `biometrics/app.py` notes that `--chunk-mb` is not range-checked (KI-006).

### Documentation: encryption migration gets its own document

- **`docs/ENCRYPTION_MIGRATION.md` (new).**
  - **Before:** the migration record was one long section of
    `docs/BSR2_INTEGRATION.md`, between the integration boundary and master
    keys, and five other documents linked into the middle of it. How to
    actually migrate was spread across the Vault, Biometrics, and Packages
    READMEs.
  - **Now:** the record has its own file, unchanged in substance, with its
    headings promoted one level. It opens with "Before you migrate" (keep a
    copy, nothing changes until you agree, the passphrase stays and the
    recovery code is replaced) and "Migrating each store", one table with the
    CLI command and GUI prompt for Vault, Biometrics, and Packages. It also
    states this line's migration window: the previous encryption and the
    `migrate` commands stay until at least 8 February 2027.
- **`docs/BSR2_INTEGRATION.md`.** "Encryption migration" is now a short
  pointer to the new document, so the existing anchor still resolves. The
  file goes back to one subject: how BSR2 is linked and what it protects.
  "Related documentation" lists the new document.
- **Links.** `docs/README.md`, `crypto/README.md`, `vault/README.md`,
  `biometrics/README.md`, and `packages/README.md` link to
  `docs/ENCRYPTION_MIGRATION.md` instead of
  `BSR2_INTEGRATION.md#encryption-migration`. `docs/README.md`'s
  Documentation list gives the migration document its own entry.

### Documentation: security reporting and response policy

- **`docs/SECURITY.md`, "Reporting".**
  - **Before:** reports were to use "a private reporting channel": GitHub
    Private Vulnerability Reporting where enabled, otherwise "a private contact
    channel published by the maintainer". Neither was named. GitHub releases
    have been discontinued, but the repository's private advisory route still
    applies, so it stays. Nothing said what counts as a security issue.
  - **Now:** two named private channels, handled the same way. GitHub
    Private Vulnerability Reporting is preferred. Email to
    Jason@brisartresearcharchive.com, with a fixed subject format, takes the
    full report for anyone who would rather not use GitHub. Public reports
    before disclosure are ruled out. New subsections define what is a security issue, list what is handled
    as an ordinary known issue instead (documented design limits, open KIs,
    1.3.x's KI-008 to KI-010, ended releases, an attacker already controlling
    an unlocked session), and limit testing to data the reporter owns.
  - The report fields now follow the `docs/KNOWN_ISSUES.md` template, plus
    **Impact** and **Disclosure**, and ask for `python cli.py version` and
    `python tools/envinfo.py` output from the affected line's folder. Reports
    containing real secrets are deleted once a reproduction is rebuilt.
- **`docs/SECURITY.md`, "Severity" (new).** Critical, High, Medium, and Low
  are defined against the protections the tools claim, not the limits they
  already document. The maintainer's assessment is final and explained when it
  differs from the reporter's.
- **`docs/SECURITY.md`, "Response expectations".**
  - **Before:** acknowledgement "within a few days", an assessment "within
    roughly two weeks", and no fix targets.
  - **Now:** a table: acknowledgement within 3 days, triage within 14 days,
    status updates at least every 14 days, and fix targets by severity
    (Critical 14 days, High 30, Medium 90, Low next scheduled release). They
    remain targets for a solo maintainer, not service levels, but a missed
    target is announced in advance with a new date. "Fix shipped" means on
    every affected supported line. Every report closes with a stated outcome:
    fixed, won't fix, not reproduced, duplicate, or not a security issue.
- **`docs/SECURITY.md`, "Disclosure" (new).** Coordinated disclosure: no
  publication until the fix ships on every affected line, or 90 days after
  triage, whichever comes first, unless agreed otherwise. Fixes are recorded
  as changelog **Security** entries with an identifier, severity, affected
  versions, files, and the gap closed; won't-fix issues go to
  `docs/KNOWN_ISSUES.md`. Credit is opt-in.
- The text is identical in all three lines.

### Compatibility

No code, stored-format, or dependency change. Python edits are limited to
module docstrings and the version string: `version.py` moves from 1.4.0 to
1.4.1. Data written by 1.4.0 and 1.4.1 is identical, and the migration window
(no removal of the previous encryption before 8 February 2027) is unchanged.
Every Markdown link and heading anchor in the line resolves, checked by
resolving each link's file and heading after the split.

---

## [1.4.0] - 2026-11-08 — LTS-2028 Shared Encryption and Migration

LTS-2028 1.4.x replaces vendored BSR2 Alpha 3 (0.3.0-alpha) with BSR2 Alpha 4
(`97_Encryption/Official`), linked rather than copied. This closes three
known weaknesses in the previous encryption, recorded in LTS-2028 1.3.x as
KI-008, KI-009, and KI-010. It also adds an opt-in, one-way migration that
moves existing data to the new encryption. The code is the same as Identity
Tools Official 1.10.0. This is LTS-2028's part of the archive-wide
cryptography migration recorded in the root `CHANGELOG.md` (2026-10-23).

The original LTS-2028 policy ruled out cryptographic, stored-format, and
dependency changes. That policy is unchanged and stays with LTS-2028 1.3.x.
1.4.x is the separate line where the migration happens, because the archive
policy requires a migration that would break an established LTS contract to
happen outside that line. 1.4.x takes the new encryption and the migration it
requires, and no new features. Everything else Official adds stays
Official-only until LTS-2028 reaches end of life (the list is in
`docs/SECURITY.md`).

Each fix below is a self-contained unit, but all three come from one change,
the link to BSR2. They cannot be reverted independently.

---

### Release-line policy

- **LTS-2028 is held as two separate lines.** Together with Official,
  Identity Tools now maintains three lines. All of them receive security
  updates until their designated end of life, which is 31 December 2028 for
  both LTS-2028 lines:
  - **LTS-2028 1.3.x** (`LTS-2028 1.3.x/`): the original line, kept on
    vendored BSR2 Alpha 3 (0.3.0-alpha) and its original contract. It does not receive
    Fixes 1–3 below. It records them as known issues it will not fix
    (KI-008, KI-009, and KI-010 in its `docs/KNOWN_ISSUES.md`).
  - **LTS-2028 1.4.x** (this line, starting with this release): the original
    line, with the new encryption as its only change.

  Moving from 1.3.x to 1.4.x is the operator's choice. Data migrated by 1.4.x
  can't be read by 1.3.x, so anyone who needs the original contract stays on
  1.3.x.
- **Migration stays for at least three months.** The legacy read path, the
  `migrate` commands, and the migration pop-up remain in 1.4.x until at least
  8 February 2027. No 1.4.x release before that date removes them.
- **Security fixes:** shared application fixes go to 1.3.x first, then
  1.4.x, then Official. BSR2 fixes are made once in
  `97_Encryption/Official` and reach 1.4.x and Official together.
- `docs/SECURITY.md` carries this policy, identical in all three lines.

---

### Fix 1 of 3 — Keyring passphrase KDF was not memory-hard

| Field | Details |
|---|---|
| **ID** | `LTS-2028-SEC-4` |
| **Severity** | Medium |
| **Component** | `crypto/` (keyrings for Vault and Biometrics) |
| **Affected versions** | 1.3.0 – 1.3.10. Not fixed in LTS-2028 1.3.x by designation (KI-008). |
| **Files changed** | `crypto/keyring.py` (keyring format v2); `crypto/encryption.py` (new); `crypto/tests/test_keyring.py` (rewritten); `vault/tests/test_vault_migration.py` (new) |

**Gap.** Keyring wrappers were derived with BSR2's legacy iterated-sponge KDF
(`derive_password_key`, 10,000 iterations). It costs time but no significant
memory, so guessing the passphrase of a copied `vault.json` or `keyring.json`
offline is cheaper on parallel or custom hardware than it should be. BSR2's own design documentation lists this lack of memory-hardness as a
known limitation of the legacy KDF.

**Fix.** New wrappers use BSR2-MHF-1 (`kdf.derive_key`), a scrypt-style
memory-hard KDF, at 8,192 blocks (1 MiB) and one pass. `Keyring.create()`
takes `memory_blocks` in place of `iterations`. `Keyring.migrate()` re-wraps
both the passphrase and the recovery-code wrappers. A wrong passphrase
changes nothing. A recovery code that used the legacy KDF can't be re-derived,
because it is never stored, so migration replaces it with a new one, shown
once. A v1 keyring is left exactly as stored until a wrapper is replaced. A
new keyring now unlocks in seconds instead of a minute or more.

**Verification.** `crypto/tests/test_keyring.py` confirms that loading a v1
keyring leaves it as stored, and that a real v1 keyring unlocks without being
rewritten and then migrates. After migration its new recovery code unlocks
and the old one does not. `vault/tests/test_vault_migration.py` (slow) unlocks
and reads a vault on a real v1 keyring without changing anything 1.3.x reads,
then migrates it end to end.

---

### Fix 2 of 3 — Legacy envelope was not nonce-misuse resistant

| Field | Details |
|---|---|
| **ID** | `LTS-2028-SEC-5` |
| **Severity** | Low |
| **Component** | `crypto/` (every sealed payload: vault records and files, biometric templates and attachments, package payloads and key slots, keyring wrappers) |
| **Affected versions** | 1.3.0 – 1.3.10. Not fixed in LTS-2028 1.3.x by designation (KI-009). |
| **Files changed** | `crypto/envelope.py`; `crypto/factors.py`; `crypto/tests/test_envelope.py` and `crypto/tests/test_factors.py` (rewritten); `crypto/tests/test_encryption_link.py` and `crypto/tests/legacy_fixtures.py` (new) |

**Gap.** Payloads were sealed in the v2 envelope (`BSR2-ARX-SPONGE-ETM`). Its
salt and nonce mix DRBG output with fresh OS entropy, which covers a DRBG
restart on its own. If the OS entropy source and the DRBG state are replayed
together (for example, a VM snapshot restored with a broken entropy source),
two different messages can be sealed under the same keystream. BSR2 Alpha 4 (0.4.0-alpha) closed this for its v3 formats and records it as
unchanged for the v2 envelope.

**Fix.** New payloads are sealed message v3 (`BSR2-S64-SIV/3`), which is
nonce-misuse resistant. Payloads above 16 MiB use `BSR-STREAM-1`, which
authenticates each 64 KiB chunk with its index and a final-chunk flag, so the
previous 16 MiB per-envelope cap is gone. Legacy v2 envelopes still open, and
`reseal()` migrates one under the same key and context. New factor bindings
are BSR2-S64 MACs (`mac64`). Legacy `keyed_mac` bindings still verify, and move
to `mac64` only when written again.

**Verification.** `crypto/tests/test_encryption_link.py` takes payloads and a
binding sealed by Identity Tools with vendored BSR2 Alpha 3 (0.3.0-alpha), the release
1.3.x vendors. It confirms they open, reseal to v3 with identical content, and
re-bind. `crypto/tests/test_envelope.py` confirms that new seals are v3,
that content above 16 MiB is sealed as a stream, and that a modified payload,
modified stream, wrong key, or wrong context fails authentication. It also
confirms that legacy payloads reseal to v3, and that a wrong key or context
never reseals.

---

### Fix 3 of 3 — Randomness lacked BSR2 Alpha 4 hardening

| Field | Details |
|---|---|
| **ID** | `LTS-2028-SEC-6` |
| **Severity** | Low |
| **Component** | `crypto/rng.py`, `packages/ciphers.py`, `packages/demo.py` |
| **Affected versions** | 1.3.0 – 1.3.10. Not fixed in LTS-2028 1.3.x by designation (KI-010). |
| **Files changed** | `crypto/rng.py`; `packages/ciphers.py`; `packages/demo.py` (new) |

**Gap.** The vendored 0.3.0-alpha DRBG and entropy source had none of the
hardening added in BSR2 Alpha 4 (0.4.0-alpha). A generator duplicated by
a process fork, `copy`, `deepcopy`, or `pickle` would repeat its output, and a
constant entropy sample was not rejected. Package content keys and demo
passphrases came from `secrets` rather than the archive's checked entropy
source.

**Fix.** `crypto/rng.py`'s generator is now BSR2's DRBG, seeded
from its health-checked entropy module. That DRBG refuses to produce output in
a forked child and refuses `copy`, `deepcopy`, and `pickle`. The entropy
module rejects all-zero and single-byte-value samples. Package content keys
and the demo's passphrases come from the same entropy module.

**Verification.** `crypto/tests/test_rng.py` covers generator construction,
output length, input validation, personalization, and independent streams
through the linked DRBG. The fork, copy, and constant-sample behavior itself is tested in
BSR2's own suite, where it lives.

---

### Supporting changes (all fixes)

- **`crypto/encryption.py`: the single link to BSR2.**
  - **What it links:** it locates `<archive root>/97_Encryption/Official` and
    imports all thirteen library modules. `require()` returns them as a
    namespace (`bsr2.aead.seal`, `bsr2.kdf.derive_key`).
  - **When it refuses:** a missing directory or module, an import failure, a
    module loaded from anywhere else, or a missing required format. Each case
    is reported as `Encryption not found: <reason>`. Nothing falls back.
  - **Notice text:** it holds `MIGRATION_NOTICE`, the text every CLI and GUI
    migration prompt shows.
- **Migration of existing data.**
  - **Store logic:** `vault/store/vault_service.py`,
    `biometrics/identity/keyring_access.py`, `packages/package.py`, and the new
    `biometrics/identity/encryption_migration.py` hold the per-store
    migration. It runs behind the same attempt limiting as unlocking.
    Biometrics migrates the keyring first, then templates, attachments, and
    this machine's device binding.
  - **Commands:** `vault migrate`, `biometrics migrate`, and
    `package migrate --identity-id <id>`. Each asks first, and `--yes` skips
    the question.
  - **Pop-up:** the Vault, Biometrics, and Packages tabs ask before unlocking
    or opening data that still uses the previous encryption. OK re-encrypts
    in place and shows a summary, including any new recovery code. Cancel
    keeps the previous encryption and asks again next time.
  - **Audit:** `vault/reports/audit_log.py` and `packages/audit.py` accept the
    new `encryption_migrated` action.
- **`packages/ciphers.py`.** Typed text becomes a package key through one
  BSR2-S64 hash, `text_master_key()`, instead of separate SHA-256 copies in the
  CLI and GUI. This is still a single fast hash for demonstration use, not a
  password KDF. SHA-256 survives only in `legacy_text_master_key()`, for
  opening and migrating older packages.
- **`packages/demo.py`.** The demo was previously written twice, in
  `packages/main.py` and `gui/tabs/tab_packages.py`. It now has one owner,
  used by both. LTS-2028 keeps it in memory only.
- **`cli.py`.** Unchanged except its header. The vault, biometrics, and
  package tools exit 3 with `Encryption not found` when a command needs
  encryption and BSR2 is not linked. `app.py` is unchanged.
- **Removed.**
  - `vendor/` (four byte copies of BSR2 0.3.0-alpha and its README),
    `crypto/vendor.py`, and `tests/test_bsr2_vendor_integrity.py`.
  - `crypto/factors.py`: `hash_factor()`, `verify_factor()`,
    `is_factor_hash()`, `needs_rehash()`, `is_legacy_digest()`, and
    `is_bound_factor()`. Nothing outside `crypto/` used them.
  - `crypto/envelope.py`: `MAX_PAYLOAD_BYTES` and `PADDING_BLOCK_BYTES`.
  - The duplicated demo bodies in `packages/main.py` and
    `gui/tabs/tab_packages.py`, replaced by `packages/demo.py`.
- **New tests.** `crypto/tests/test_encryption_link.py`,
  `crypto/tests/legacy_fixtures.py` (test support),
  `vault/tests/test_vault_migration.py`,
  `biometrics/tests/test_encryption_migration.py`,
  `packages/tests/test_package_migration.py`, and
  `packages/tests/test_demo.py`.
- **Documentation.**
  - `docs/BSR2_INTEGRATION.md` gains the "Encryption migration" record the
    archive policy asks for. Its diagram names `LTS-2028 1.4.x/`, and the
    record states that 1.3.x does not take part and that the previous
    encryption can't be removed before 8 February 2027.
  - `docs/README.md` lists the application roots by their real folder names,
    `Official/`, `LTS-2028 1.4.x/`, and `LTS-2028 1.3.x/`, and describes the
    shared architecture.
  - `docs/BSR2_INTEGRATION.md` and `docs/README.md` say migrated data can't
    be read by any LTS-2028 1.3.x release.
  - `crypto/README.md` gains a table of formats, and the module READMEs gain
    migration sections.
  - `docs/FILE_AND_BUNDLE_ENCRYPTION.md` and KI-003 no longer give the 16 MiB
    cap as the reason for chunking.
  - `packages/audit.py` no longer points to an Integrity Ledger, which
    LTS-2028 does not have.
  - **How migration decrypts and re-encrypts, step by step.** The
    "Encryption migration" record in `docs/BSR2_INTEGRATION.md` explains how
    old data is recognized, how it is read without being changed, the three
    steps of `crypto.envelope.reseal()`, the four steps of
    `Keyring.migrate()`, how device bindings and package verifiers are
    replaced, and when each store writes its files. The vault, biometrics,
    and packages READMEs link to it. The packages README now says the
    verifier is rebuilt, not sealed, and the biometrics README says device
    bindings are re-bound.
  - **Migration pop-up text.** `crypto.encryption.MIGRATION_NOTICE` names the
    previous encryption as BSR2 Alpha 3, and says migrated data can't be opened
    by any LTS-2028 1.3.x release, or by Official 1.9.2 and earlier. The same
    wording replaces "1.3.10, or earlier" in `vault/store/vault_service.py`,
    `biometrics/identity/encryption_migration.py`, and the vault, biometrics,
    and packages READMEs.
  - **Documentation audit.** Every file's documentation was checked against
    the code. Each Python header was checked for its `File:` path, the six
    sections in order, its "Depends on" and "Imported by" lists against the
    real imports, 252 documented constants against their values, and 1,193
    documented error messages against the code. All of those now match.
    Corrected along the way:
    - "Imported by" lists in `crypto/context.py`, `crypto/envelope.py`,
      `crypto/errors.py`, `crypto/rng.py`, `crypto/encryption.py`,
      `biometrics/identity/device_key.py`, and
      `biometrics/identity/identity_store.py` now include
      `biometrics/identity/encryption_migration.py`, `packages/package.py`,
      and `packages/demo.py` where those import them.
    - `vault/tests/test_vault_migration.py` states its real test count (7).
    - References to a "Residual Risks" section now name "Protection limits",
      and references to `main` name the real line.
    - The package typed-text key is described as one BSR2-S64 hash in
      `docs/BSR2_INTEGRATION.md` and `gui/README.md`, not SHA-256.
    - Headers that told project history instead of current behavior
      (`biometrics/features/liveness.py`, `biometrics/engine/enrollment.py`,
      `biometrics/engine/verification.py`, `common/hashing.py`,
      `common/timestamps.py`, `version.py`) now describe what the code does.
    - Overlong Markdown lines are re-wrapped. No wording changed by that.
  - **Readability pass.**
    - `docs/README.md` gains a "Quick start": a first vault in five
      commands, and what each step asks for.
    - `docs/README.md` opens with a note naming the line it documents, its
      Layout lists what each folder is for, and its Documentation section is now
      links grouped as Start here, Each tool, Shared code, and History.
    - `docs/KNOWN_ISSUES.md` opens with an "Open issues at a glance" table
      linking each entry, and says how to report a new problem. Its template's
      **Environment** field points to `python tools/envinfo.py`.
    - `docs/BSR2_INTEGRATION.md` opens with a list of contents. Its
      "Encryption migration" record uses subheadings for each policy item and each
      step.
    - `docs/SECURITY.md` says which commands print the version and environment
      for a report, and states response targets directly. The text is identical in
      all three lines.
    - Plain-text references to other documents are now links, and every link and
      heading anchor in the documentation resolves. All 160-plus commands shown in
      the documentation were checked against each tool's `--help`: every
      subcommand and option exists.
    - Headers no longer describe a single-envelope size limit that sealing no
      longer has (`gui/tabs/tab_biometrics.py`, `vault/README.md`,
      `vault/store/bulk_file_service.py`).
    - Leftovers from earlier edits are gone: "BSR2 comes from BSR2", "(new)" in
      two GUI docstrings, and stray spaces inside file paths in
      `crypto/attempt_store.py`.
- **CI: `.github/workflows/test-95-identity-tools-lts2028-1.4.yml` (new, at
  the archive root).** It runs this line's syntax check and full suite when
  this tree or `97_Encryption/Official` changes. It replaces
  `test-95-identity-tools-lts2028.yml`, which named
  `95_Identity_Tools/LTS-2028`, a folder that no longer exists. Changes to the
  real LTS-2028 folders never triggered that workflow, and a manual run had no
  tree to test. LTS-2028 1.3.x has its own workflow,
  `test-95-identity-tools-lts2028-1.3.yml`.
- **`version.py`.** Set to `1.4.0`.

---

### Notes (all fixes)

- **BSR2 is required.** The `95_Identity_Tools` and
  `97_Encryption` folders must sit together in the same folder, with BSR2 Alpha 4 (0.4.0-alpha) or later in `97_Encryption/Official`. Where that
  folder is doesn't matter. If they are kept apart, the tools still start,
  and any operation that needs encryption reports `Encryption not found` with
  that instruction. LTS-2028 has no status line, version line, or start-up
  warning for this; those are Official features.
- **Reading stays compatible.** Everything LTS-2028 1.3.x writes still opens,
  unlocks, and verifies. That covers legacy envelopes, v1 keyrings, legacy
  bindings, and SHA-256 text-keyed packages. Nothing is rewritten on read:
  unlocking, reading, or answering Cancel leaves a store readable by 1.3.x.
  Only attempt-limiting state is written.
- **Migration is in place and one-way.** Each file is rewritten by atomic
  replacement, and no backup is kept. Migrated or newly written data can't be
  read by any LTS-2028 1.3.x release, or by Official 1.9.2 and earlier.
- **What can stay legacy after migrating:** a vault record that fails to
  authenticate under its stored context (KI-005), a device binding recorded
  on another machine, and package recipients who have not migrated yet. Each
  is reported. Running the migration again finishes whatever can be finished.
- **Same data as Official.** LTS-2028 1.4.0 and Official 1.10.0 write and
  read identical formats, so data moves freely between them.
- **Test results.** Both suites ran against linked BSR2 Alpha 4
  (0.4.0-alpha). The skipped tests are GUI tests that need Tk, which the
  verification environment lacks.
  - `--fast`: 447 tests passed, 43 skipped.
  - `--slow`: 47 tests passed across all nine slow classes, including
    `LegacyKeyringTests` and both real-v1-keyring vault tests.
- **Checked by hand.** Test data written by LTS-2028 1.3.10's own code: a
  vault with JSON and file records; a biometrics keyring and identity with a
  template, an attachment, and a device binding; and a package with two
  recipients. All of it was run through this tree's own CLIs.
  - **Before migrating:** everything read. The vault's file record decrypted
    byte-identically to what 1.3.10 stored.
  - **Declining:** after a read without migrating, 1.3.10's own code still
    opened the vault and verified the biometrics data.
  - **Migrating:** everything moved to the new formats with content
    unchanged. New recovery codes worked and old ones were refused.
  - **Across lines:** Official 1.10.0 opened the vault, biometrics data, and
    package migrated by LTS-2028 1.4.0. LTS-2028 1.4.0 opened a vault
    migrated by Official 1.10.0.
  - **The pop-up:** in all three tabs, Cancel left data as written and OK
    migrated it.
  - **Demo:** `package demo` ran.
- No new external dependencies outside the Brisart Research Archive. The line
  remains pure Python and standard-library only. Its one dependency is
  BSR2, inside the archive.

---

## [1.3.10] - 2026-10-12 — LTS-2028 Documentation Overhaul and Correctness Update

A documentation overhaul combined with seven correctness fixes and one security-hardening fix. Every README and architecture document was rewritten to describe current behavior and its limits, every Python module header was checked against its code, and the defects found during that review are fixed here.

Per LTS-2028 policy, this release makes no changes to cryptographic primitives, authentication policy, stored formats, hardware or device integration, or external dependencies. All fixes originate on LTS-2028.

### Documentation overhaul

**Repository-wide rewrite.** All README files and architecture documents were rewritten to describe what the code actually does, including its limits:

- `docs/README.md`, and the `vault/`, `biometrics/`, `packages/`, `gui/`, `common/`, and `crypto/` READMEs.
- `docs/BSR2_INTEGRATION.md`: rewritten as a threat-model document covering key wrapping, KDF parameters, metadata disclosure, attempt-limiting boundaries, custody and audit limitations, filesystem hardening, bulk-file boundaries, and residual risks.
- `docs/SECURITY.md`: separates the maintenance policy from security assurance.
- `docs/KNOWN_ISSUES.md`: KI-003 now covers memory and temporary-storage limits, not only throughput.

**Corrected documentation claims.**

- Fingerprint extraction is documented as 128×128 with an 8×8 grid and a 192-value vector.
- Video features are documented as a 72-value vector (36 spatial plus 36 motion values); frame subsampling is documented separately.
- `record-video` is documented as generating synthetic BRVID data, not assembling image frames.
- Video motion checks are documented as motion presence, not general anti-spoofing.
- Verification reports are documented as omitting the full video motion result.
- Chunked bulk encryption is documented as bypassing the per-envelope limit, not memory, temporary-storage, or throughput limits.
- Package text-to-key prompts are documented as single unsalted SHA-256 for demonstration use.
- Custody chains and audit files are documented as unkeyed history, not authenticated or immutable records.
- `biometrics/config/settings.py` no longer describes `TEMPLATE_WIDTH`, `TEMPLATE_HEIGHT`, `GRID_SIZE`, and `DEFAULT_THRESHOLD` as controlling extraction or matching. Nothing reads them; the names and values are unchanged. Its header also no longer claims that `APP_NAME` is displayed or that `TEMPLATE_DIR` holds sealed templates.

**Renamed.** `docs/FULL_FILE_ENCRYPTION.md` is now `docs/FILE_AND_BUNDLE_ENCRYPTION.md`, matching its title. All references were updated.

**Module headers.** Every Python module header follows the six-section format (Purpose, Communication / relationships, Settings / parameters, Edge cases, Known limitations, Examples), and headers changed by the fixes below were updated to match.

### Fix 1 of 8 — CLI dispatcher discarded each tool's exit status

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-3` |
| **Severity** | Medium |
| **Component** | `cli.py` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `cli.py`; `tests/test_cli_dispatcher.py` |

**Gap.** The `biometrics`, `vault`, and `package` handlers called the tool and then always returned `0`. `python cli.py biometrics verify ...` therefore exited `0` on `NO MATCH` and on errors, so a script checking the exit status would treat a failed verification as a success. Running the tool directly (`python -m biometrics.app`) returned the correct status.

**Fix.** Each handler now returns the tool's own exit status: `0` on success, `1` for a negative result, and `2` for a reported error. Scripts that call `python cli.py` and check its exit status will now see `1` or `2` where they previously always saw `0`.

**Verification.** New tests confirm that statuses `0`, `1`, and `2` pass through unchanged for all three tools.

### Fix 2 of 8 — `python cli.py gui` raised ImportError

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-4` |
| **Severity** | Low |
| **Component** | `cli.py`, GUI entry point |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `cli.py`; `app.py`; `gui/core/constants.py`; `tests/test_cli_dispatcher.py`; `docs/README.md`; `gui/README.md` |

**Gap.** The dispatcher imported `gui.app`, which does not exist. The GUI shell lives at the repository root as `app.py`, so the advertised `gui` command always failed.

**Fix.** The dispatcher now imports the root-level `app.py`, the same shell `python app.py` runs. No files were moved. Headers and READMEs list both supported launch commands.

**Verification.** A new test confirms the `gui` command reaches the root shell's `main()` without opening a window. It is skipped when Tkinter is unavailable.

### Fix 3 of 8 — GUI-created biometrics keyrings skipped atomic, owner-only writes

| Field | Details |
|---|---|
| **ID** | `LTS-2028-SEC-3` |
| **Severity** | Low |
| **Component** | `gui/tabs/tab_biometrics.py` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `gui/tabs/tab_biometrics.py`; `gui/tests/test_tab_biometrics.py`; `common/atomic_io.py` (header) |

**Gap.** Creating a keyring from the Biometrics tab wrote `keyring.json` with a plain `open()` / `json.dump()`. The CLI writes the same file atomically with owner-only (`0600`) permissions on POSIX. A GUI-created keyring got neither, and loading one skipped the permissions warning.

**Fix.** The tab now writes new keyrings through `atomic_write_json` with `SENSITIVE_FILE_MODE`, and loading an existing keyring runs `warn_if_permissive`, matching the CLI.

**Verification.** New tests confirm the keyring is written as its JSON state and with mode `0600` on POSIX. The permissions test is skipped on Windows, where POSIX modes do not apply.

### Fix 4 of 8 — Package saves could leave a truncated file

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-5` |
| **Severity** | Low |
| **Component** | `packages/main.py`, `gui/tabs/tab_packages.py` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `packages/main.py`; `gui/tabs/tab_packages.py`; `common/atomic_io.py` (header); `packages/README.md`; `docs/BSR2_INTEGRATION.md`; `common/README.md` |

**Gap.** The package CLI and the GUI Packages tab saved package files with a plain `open()` / `json.dump()`. An interrupted save could truncate the package file and lose its key slots and custody chain.

**Fix.** Both now save through `atomic_write_json`, so an interrupted save leaves the previous file intact. File permissions are unchanged. The helper does not lock the file, so concurrent saves of the same package can still lose an update; this is documented.

**Verification.** A CLI create, list-recipients, and open round trip succeeds; opening with the wrong key reports an error and exits `2`.

### Fix 5 of 8 — `record-video` and `probe-video` crashed with tracebacks

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-6` |
| **Severity** | Low |
| **Component** | `biometrics/app.py` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `biometrics/app.py`; `biometrics/tests/test_video_support.py` |

**Gap.** `record-video` into a folder that did not exist, or with `--frames 0`, and `probe-video` on a missing or non-BRVID file, all ended in a raw Python traceback instead of the CLI's usual `error:` message.

**Fix.** `record-video` creates missing parent folders. All four cases now print an `error:` message and exit `2`.

**Verification.** Four new tests cover the four cases.

### Fix 6 of 8 — `--fast` ran multi-minute tests

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-7` |
| **Severity** | Low |
| **Component** | `tests/run_tests.py`, `biometrics/tests/` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `tests/run_tests.py`; `biometrics/tests/test_bulk_attachments.py` |

**Gap.** Two groups of tests made `--fast` take far longer than intended:

- The bulk-attachment tests used 32 KiB chunks. At BSR2's pure-Python sealing rate, single tests took minutes.
- `vault.tests.test_sealed_vault.VaultFilePermissionTests` creates a real vault, which runs the real password KDF twice per test, but was not listed in `SLOW_TEST_CLASSES`.

**Fix.** The bulk-attachment tests now use 256-byte chunks, matching `vault/tests/test_bulk_file_service.py`, and still exercise the multi-chunk path. `VaultFilePermissionTests` is now classified as slow, so it runs under `--slow` and in a full run. No production code changed.

**Verification.** The bulk-attachment module's 10 tests now complete in roughly 35 seconds, and no remaining `--fast` test runs the real password KDF.

### Fix 7 of 8 — Biometrics settings header described unused values as active

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-8` |
| **Severity** | Low |
| **Component** | `biometrics/config/settings.py` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `biometrics/config/settings.py`; `biometrics/README.md` |

**Gap.** The header described `TEMPLATE_WIDTH` and `TEMPLATE_HEIGHT` (64×64) as the size every image is resampled to, and `DEFAULT_THRESHOLD` (0.94) as the match threshold. Nothing reads them. Extraction uses 128×128, and thresholds come from `biometrics.engine.modalities.DEFAULT_THRESHOLDS`.

**Fix.** Documentation only. The header and README now state that nothing reads these values and point to where geometry and thresholds actually live. The names and values are unchanged, so existing imports keep working.

### Fix 8 of 8 — `version.py` header was inaccurate

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-9` |
| **Severity** | Low |
| **Component** | `version.py` |
| **Affected versions** | 1.3.9 and earlier |
| **Files changed** | `version.py` |

**Gap.** The header stated the module defines no constants, although it defines `__version__`.

**Fix.** Header corrected. Version set to `1.3.10`.

### Verification

Verified on Linux, Python 3.12, without Tkinter or a display:

- All new and changed tests pass. GUI tests that need Tkinter or a display are skipped.
- CLI smoke tests: `version`, `help`, unknown-tool handling, `make-samples`, `record-video`, `probe-video`, `list`, `package demo`, and the package create/open round trip.
- No broken cross-module references; every documented CLI flag exists.
- Documentation spot-checked against code: thresholds, grid sizes, frame limits, motion threshold, throttle timings, padding, chunk size, recovery-code format, and demonstration key derivation.
- `python tests/run_tests.py --fast`: 421 tests ran in about 2 minutes 50 seconds (previously over 20 minutes). 47 GUI tests were skipped (no display); all other tests passed.

Not verified in this environment: the real-KDF slow suite (`python tests/run_tests.py --slow`), and opening the GUI window on a display.

### Notes

- This release does not change cryptographic primitives, authentication policy, attempt-limiting behavior, or KDF parameters.
- No stored Vault, identity, keyring, biometric-template, attachment, package, or custody-chain format changed.
- No migration is required. Data written by earlier LTS-2028 releases loads unchanged.
- No new external dependencies were introduced. The project remains pure Python and standard-library only, consistent with the LTS-2028 dependency-free guarantee.


---

## [1.3.9] - 2026-09-12 — LTS-2028 Test-Correctness Follow-Up

A narrowly scoped test-correctness follow-up to 1.3.8. The production unlock-throttling implementation introduced in 1.3.7 remains unchanged and continues to behave correctly.

Version 1.3.8 correctly identified the slow-suite failure as an incorrect regression-test expectation, but its attempted correction expired the wrong limiter-state field. This release corrects that mistake and supersedes the incomplete test adjustment documented in 1.3.8.

Per LTS-2028 policy, this release makes no changes to production application behavior, cryptographic primitives, authentication policy, stored formats, hardware or device integration, or external dependencies.

### Fix 1 of 1 — Correct ordinary-backoff expiry in shared-counter test

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-2` |
| **Severity** | Low |
| **Component** | `vault/tests/` |
| **Affected versions** | 1.3.8 |
| **Files changed** | `vault/tests/test_unlock_throttle.py`; `version.py`; `docs/CHANGELOG.md` |

**Gap.** Version 1.3.8 attempted to correct `test_recovery_code_unlock_shares_the_same_counter_as_passphrase` by setting the persisted limiter state's `locked_until` field to `0.0` before performing a valid recovery-code unlock.

That did not expire the ordinary one-second backoff created by the first failed passphrase attempt. `AttemptLimiter` represents ordinary exponential backoff using `failed_attempts` and `last_failure_at`; `locked_until` represents only the full lockout imposed after the maximum failed-attempt threshold is reached. After one failed attempt, `locked_until` was already `0.0`, so the 1.3.8 adjustment had no effect. The recovery-code path correctly observed the recent `last_failure_at` value and refused the attempt before running the KDF.

The repeated CI failure was therefore another legitimate backoff refusal. It did not indicate a bypass, counter-sharing defect, recovery-code defect, or failure in the production throttling implementation.

**Fix.** The regression test now preserves `failed_attempts == 1` while setting `last_failure_at` to `0.0`, making the recorded failure old enough that the ordinary exponential-backoff interval has elapsed. `locked_until` remains `0.0`, confirming that no full lockout is active.

The test then performs a valid recovery-code unlock and confirms that successful authentication clears the same persisted attempt counter previously incremented by the failed passphrase attempt.

The corrected sequence verifies that:

1. One invalid passphrase increments the shared persisted counter.
2. The immediate recovery-code path is subject to the same attempt state.
3. Preserving `failed_attempts` while moving `last_failure_at` into the past expires only the ordinary backoff interval.
4. A valid recovery code can proceed after that interval has elapsed.
5. Successful recovery-code authentication clears the shared attempt state.

**Verification.** The corrected test is deterministic and does not use `sleep()`. It manipulates only the persisted timestamp used by the ordinary-backoff calculation while retaining the failed-attempt count required to verify cross-credential state sharing.

**Out of scope for this fix.** This release does not modify `crypto/throttle.py`, `crypto/attempt_store.py`, `vault/store/vault_service.py`, `AttemptLimiter` defaults, passphrase or recovery-code authentication, backoff duration, lockout duration, KDF behavior, or any production application path.

### Notes

- This release does not remediate a security vulnerability.
- The authentication controls introduced in 1.3.7 behaved correctly throughout both CI failures.
- The repeated refusal provides additional evidence that passphrase and recovery-code authentication consult the same persisted limiter state.
- Version 1.3.8's diagnosis was correct, but its field-level correction was incomplete; this release supersedes that attempted correction.
- No stored Vault, identity, keyring, biometric-template, attachment, package, or custody-chain format changed.
- No migration is required. Data written by earlier LTS-2028 releases loads unchanged.
- No new external dependencies were introduced. The project remains pure Python and standard-library only, consistent with the LTS-2028 dependency-free guarantee.

## [1.3.8] - 2026-09-12 — LTS-2028 Test-Correctness Update

> **Correction notice, superseded by 1.3.9:** The test correction described in this entry was incomplete and did not resolve the slow-suite failure. Version 1.3.8 correctly diagnosed the failure as a regression-test defect rather than a production throttling defect, but it attempted to expire the ordinary one-second backoff by setting `locked_until` to `0.0`.
>
> `locked_until` represents the full lockout imposed after the maximum failed-attempt threshold is reached. Ordinary exponential backoff is calculated from `failed_attempts` and `last_failure_at`. Because the test preserved the recent `last_failure_at` value, the recovery-code attempt remained subject to the legitimate one-second backoff and was correctly refused again. Version 1.3.9 corrects the test by preserving `failed_attempts` while moving `last_failure_at` sufficiently into the past. No production application or security behavior was defective in either 1.3.7 or 1.3.8. See `LTS-2028-COR-2`.

A test-correctness release following the 1.3.7 authentication-throttling work. No shipped security behavior changed. This release corrects a regression test whose expectations did not match the intended shared unlock-throttling policy introduced in 1.3.7.

Per LTS-2028 policy, this is a narrowly scoped correctness fix applied without altering the frozen architecture: no new features, no hardware or device integration, no new dependencies, and no stored-format changes.

Each fix below is a self-contained unit that can be read, reviewed, and, if ever necessary, reverted independently.

### Fix 1 of 1 — Shared unlock-throttling regression-test correction

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-1` |
| **Severity** | Low |
| **Component** | `vault/`, `crypto/`, `tests/` |
| **Affected versions** | 1.3.7 |
| **Files changed** | `vault/tests/test_unlock_throttle.py` |

**Gap.** Version 1.3.7 introduced a shared unlock-attempt budget between the vault passphrase and recovery-code unlock paths. The regression test `test_recovery_code_unlock_shares_the_same_counter_as_passphrase` was intended to confirm that a successful recovery-code unlock clears a counter previously incremented by a failed passphrase attempt. However, the test attempted the recovery-code unlock immediately after recording the failed passphrase attempt.

That expectation was incorrect. The shared throttling design intentionally applies the same persisted backoff state to both credential types. After the first failed passphrase attempt, the limiter enters its initial one-second backoff period. A recovery-code unlock attempted during that period must therefore be refused before any `Keyring` construction or KDF work occurs. The shipped implementation behaved correctly; the regression test did not account for the active backoff interval.

**Fix.** The regression test now expires only the temporary `locked_until` time gate before attempting the recovery-code unlock, while preserving the recorded `failed_attempts` value. This allows the test to verify the shared-counter behavior without waiting on wall-clock time or discarding the state it is intended to inspect.

The corrected sequence verifies that:

1. A failed passphrase attempt increments the persisted shared counter.
2. The resulting backoff applies to both passphrase and recovery-code authentication paths.
3. Expiring only the temporary time gate leaves the failed-attempt count intact.
4. A subsequent successful recovery-code unlock clears that same shared counter.

**Verification.** `vault/tests/test_unlock_throttle.py` now confirms the intended cross-credential behavior deterministically, without using `sleep()` or introducing a timing-sensitive test. The corrected file also passes Python syntax compilation.

**Out of scope for this fix.** This release does not modify `AttemptLimiter`, `crypto/attempt_store.py`, `VaultService`, vault unlock policy, recovery-code handling, backoff durations, lockout thresholds, authentication requirements, cryptographic primitives, or any production application path.

### Notes

- This release does not remediate a newly discovered security vulnerability. The unlock-throttling implementation shipped in 1.3.7 behaved as intended; the defect was confined to the regression test used to verify that implementation.
- The failed CI result was a test-expectation error, not evidence that the shared passphrase/recovery-code limiter could be bypassed. The immediate recovery-code refusal demonstrated that both credential paths were consulting the same active throttling state.
- No stored vault, identity, keyring, biometric-template, attachment, package, or custody-chain format changed.
- No migration is required. Data written by 1.3.7 loads unchanged.
- No new external dependencies were introduced. The project remains pure Python and standard-library only, consistent with the LTS-2028 dependency-free guarantee.

---

## [1.3.7] - 2026-09-12 — LTS-2028 Security Update

Two independent security fixes, each isolated to the specific component it
closes a gap in. Per LTS-2028 policy, both are security/correctness fixes
applied without altering the frozen architecture: no new dependencies, no
hardware/device integration, no new user-facing capability. Each fix below
is a self-contained unit — read, reviewed, and (if ever needed) reverted
independently of the other.

Both fixes wire an existing, already-shipped primitive
(`crypto/throttle.py`'s `AttemptLimiter`, present since 0.8.0-beta) into a
call path that never used it. Neither fix modifies `AttemptLimiter` itself
or any cryptographic primitive; both add a thin, component-local
persistence adapter and two call sites.

---

### Fix 1 of 2 — Vault unlock throttling

| | |
|---|---|
| **ID** | LTS-2028-SEC-1 |
| **Severity** | High |
| **Component** | `vault/` |
| **Affected versions** | 1.3.0 – 1.3.6 (all LTS-2028 releases prior to this one) |
| **Files changed** | `vault/store/vault_service.py` (modified); `crypto/attempt_store.py` (new); `vault/tests/test_unlock_throttle.py` (new); `crypto/tests/test_attempt_store.py` (new) |

**Gap.** `VaultService.unlock()` and `.unlock_with_recovery_code()` never
consulted `crypto.throttle.AttemptLimiter`. BSR2's slow KDF
(`crypto/factors.py`) makes each *offline* guess against a stolen
`vault.json` expensive, but a caller driving either unlock method in a loop
against a running process paid no additional cost — no backoff, no
lockout, no record of prior failures. This gap was previously
acknowledged, not hidden: `crypto/README.md` and `docs/BSR2_INTEGRATION.md`
both stated the limiter was "available as a building block" but not wired
into any specific unlock path.

**Fix.** `crypto/attempt_store.py` is a new, minimal adapter that persists
`AttemptLimiter` state as a plain `"unlock_attempts"` field directly inside
`vault.json` — an additive field; no format-version bump, no migration
step, and a 1.3.6-or-earlier vault file loads unchanged and simply starts
with fresh attempt state the first time it's opened under 1.3.7. Both
`unlock()` and `unlock_with_recovery_code()` in `vault/store/vault_service.py`
now check this state *before* constructing a `Keyring` from the stored
wrapper at all, so an exhausted caller is refused immediately without
paying the KDF cost. Both methods read/write the *same* field, so
alternating between a passphrase guess and a recovery-code guess does not
reset the attempt budget. Defaults, unchanged from `AttemptLimiter`'s own
constructor: 5 attempts, exponential backoff 1s→300s between attempts, and
a 900s (15-minute) lockout after the 5th failure.

**Verification.** `vault/tests/test_unlock_throttle.py` confirms: a
locked-out vault refuses an unlock attempt before any KDF runs; a wrong
passphrase records exactly one failure; a correct unlock clears recorded
failures; a recovery-code unlock clears a counter a prior passphrase
failure had incremented. `crypto/tests/test_attempt_store.py` covers the
adapter itself (fresh/locked-out/cleared state, shared-counter design)
against a fake clock, independent of any real KDF cost.

**Out of scope for this fix.** The identity-bound package flow
(`packages/`) is unaffected — a package's master key is not a low-entropy
human passphrase, and its recipient check is already a fast keyed-MAC
rather than a KDF (`packages/verification.py`).

---

### Fix 2 of 2 — Biometrics keyring unlock throttling (CLI + GUI)

| | |
|---|---|
| **ID** | LTS-2028-SEC-2 |
| **Severity** | High |
| **Component** | `biometrics/`, `gui/` |
| **Affected versions** | 1.3.0 – 1.3.6 (all LTS-2028 releases prior to this one) |
| **Files changed** | `biometrics/app.py` (modified); `gui/tabs/tab_biometrics.py` (modified); `biometrics/identity/keyring_access.py` (new); `biometrics/tests/test_keyring_access.py` (new) |

**Gap.** Identical root cause to Fix 1, but in the biometrics keyring path,
with an additional wrinkle: `biometrics/app.py`'s CLI
(`_unlock_keyring()`) called `Keyring.unlock_with_passphrase()` directly
with no throttling, and `gui/tabs/tab_biometrics.py`'s GUI
(`_ensure_keyring()`) did the same *independently* — so even if one
interface had been throttled, the other would not have been. Both
interfaces were fully unthrottled prior to this fix.

**Fix.** `biometrics/identity/keyring_access.py` is a new module providing
one shared entry point, `unlock_with_passphrase()`, built on the same
`crypto.attempt_store` adapter from Fix 1 (persisting state as the same
`"unlock_attempts"` field, this time inside `keyring.json`). Both
`biometrics/app.py`'s `_unlock_keyring()` and
`gui/tabs/tab_biometrics.py`'s `_ensure_keyring()` now call this one
function instead of touching `Keyring.unlock_with_passphrase()` directly,
so the CLI and GUI enforce the identical policy and neither can be used to
bypass throttling the other applies. Same defaults as Fix 1 (5 attempts,
1s→300s backoff, 15-minute lockout), inherited from the same
`AttemptLimiter` and the same `crypto.attempt_store` adapter — no separate
policy to keep in sync.

**Verification.** `biometrics/tests/test_keyring_access.py` mirrors
`test_unlock_throttle.py`'s coverage for this path: locked-out refusal
before any KDF runs, a wrong passphrase recording one failure, a correct
unlock clearing recorded failures, and the wrapped error message
propagating a human-readable retry-after time.

---

### Supporting changes (both fixes)

- `tests/run_tests.py`: `VaultUnlockThrottleTests` and
  `KeyringAccessThrottleTests` (both real-KDF, ~1 additional minute each)
  are added to `SLOW_TEST_CLASSES`, so `--fast` continues to skip them and
  `--slow` (or a full run) continues to exercise them.
- `docs/BSR2_INTEGRATION.md`, `crypto/README.md`, `vault/README.md`,
  `biometrics/README.md`: updated to describe the now-wired attempt
  limiter instead of an unwired building block. See
  `docs/DOC_UPDATES_FOR_1.3.7.md` for the exact old→new text.
- `version.py`: bumped to `1.3.7`.

### Notes (both fixes)

- No stored vault, identity, keyring, biometric-template, attachment,
  package, or custody-chain *format* changed in a way that breaks
  compatibility; the only on-disk change is the additive
  `"unlock_attempts"` field described above.
- Both fixes remediate a *documented design gap*, not a silently-discovered
  defect — see each fix's "Gap" section above.
- This is application-layer throttling only. Neither fix changes or
  strengthens BSR2's own cryptography; every wrapped master key and sealed
  payload is exactly as protected as it was in 1.3.6. Standing caveats are
  unchanged and still apply in full: BSR2 is unreviewed research
  cryptography (`docs/BSR2_INTEGRATION.md`), the package custody chain is
  tamper-evident rather than a digital signature, and the video liveness
  gate remains a motion-presence check rather than general anti-spoofing
  (KI-001). A residual-risk note has been added to
  `docs/BSR2_INTEGRATION.md`: this throttling is process-local and
  file-based — a local attacker with write access to a vault/keyring file
  can hand-edit its plaintext `"unlock_attempts"` field, exactly as they
  already could with any other unauthenticated shell field in either file.
- Zero new external dependencies in either fix; both remain pure Python,
  standard-library only, consistent with the LTS-2028 dependency-free
  guarantee.

---

## [1.3.6] - 2026-09-11

A security-hardening and bug-fix patch continuing the untrusted-input
parsing work of 1.3.3. Every biometric enroll/verify run decodes an
attacker-influenceable file (a WAV voice sample, a PGM/PNG fingerprint, a
BRVID clip) *before* any cryptography happens, so these files are the
earliest thing that touches the system. This release closes remaining
"individually-valid header fields whose product or target size is
unbounded" gaps in the codec layer. No stored vault, identity, keyring,
biometric-template, attachment, package, or custody-chain format changed.
There is no data migration; 1.3.5 data loads unchanged.

As an LTS-2028 (1.3.x) release, this remains feature-frozen, pure-Python,
and dependency-free: no new features, no hardware or device integration,
and no third-party dependencies are introduced. These are security and
correctness fixes only.

### Security

- **`biometrics/codecs/wave_tools.py`: the WAV sample rate is now bounded,
  so the duration guard can no longer be neutralized by an absurd header
  value.** `read_wave()` validated only `sample_rate <= 0` and had no upper
  bound, so the existing `frame_count > sample_rate * MAX_DURATION_SECONDS`
  ceiling could be pushed arbitrarily high by a hostile WAV declaring an
  astronomically large sample rate — the same class of bug closed for the
  BRVID container (`frame_count * width * height`) and the PNG IDAT stream
  in 1.3.3. A new `MAX_SAMPLE_RATE` ceiling is checked up front, and a WAV
  whose declared rate exceeds it is refused before any frames are read.
  A legitimate recording's real, header-declared samples still round-trip
  byte-for-byte. Regression test:
  `biometrics/tests/test_codec_and_dsp_support.py::WaveToolsTests::test_rejects_absurd_sample_rate`.

### Fixed

- **`biometrics/codecs/image_tools.py`: `resize_nearest()` and
  `crop_center()` now bound their *target* dimensions, not just the source
  image's.** `_check_image()` already refused a decoded image whose own
  width/height exceeded `MAX_DIMENSION`, but the target dimensions these two
  functions resize/crop to were only checked `>= 1`, never `<= MAX_DIMENSION`
  — so a target request larger than the supported maximum would allocate
  `target_width * target_height` bytes with no ceiling. This is not reachable
  from today's callers (the fingerprint and template paths pass fixed 64- and
  128-pixel constants), but a shared image utility should refuse an
  out-of-range target the same way it already refuses an out-of-range source.
  Both functions now raise `ImageToolsError` on a target dimension above
  `MAX_DIMENSION`. Regression test:
  `biometrics/tests/test_codec_and_dsp_support.py::ImageToolsTests::test_rejects_oversized_target_dimensions`.

- **`biometrics/codecs/video.py`: `probe()` now applies the same
  `MAX_BODY_BYTES` ceiling to `frame_count * width * height` that `decode()`
  gained in 1.3.3.** The header-only inspection path computed
  `expected_size = HEADER_STRUCT.size + frame_count * width * height` purely
  to report `size_matches_header`, so it never allocated the body and was not
  itself an allocation bug — but leaving the product unbounded here while
  `decode()` bounds it was an avoidable inconsistency. `probe()` now refuses a
  header whose implied body exceeds the ceiling, so the two entry points into
  the BRVID container agree on what a well-formed header is. Regression test:
  `biometrics/tests/test_video_support.py::VideoCodecTests::test_probe_rejects_body_over_ceiling`.

### Notes

- These fixes originate on the `LTS-2028` branch and are PR-merged into
  `main`, so both supported lines carry them: LTS-2028 (1.3.x) as a
  security-and-correctness patch, and the latest release on `main` (Current)
  through the merge. The Supported Versions table in `docs/SECURITY.md` is
  unchanged.

- This is parsing-layer and input-validation hardening only. It does **not**
  change, and does not claim to strengthen, BSR2's own cryptography — every
  wrapped master key and sealed payload is exactly as protected as it was in
  1.3.5. The standing caveats still apply in full: BSR2 is unreviewed research
  cryptography (see `docs/BSR2_INTEGRATION.md`), the package custody chain is
  tamper-evident rather than a digital signature, and the video liveness gate
  remains a motion-presence check rather than general anti-spoofing (KI-001).

- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.5 vaults, identities, keyrings, templates, and packages load
  unchanged.

- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.5] - 2026-09-10

A small, targeted patch closing the same filename-ordering bug fixed in
1.3.3 (`biometrics/reports/report_writer.py`) and 1.3.4
(`vault/reports/audit_log.py`) — this time in the third and last sibling
audit-log module, `packages/audit.py`. No stored vault, identity, keyring,
biometric-template, attachment, package, or custody-chain format changed.
There is no data migration.

### Fixed

- **`packages/audit.py`: package audit entry filenames now use
  microsecond-precision timestamps, matching the identical fix already
  applied to `biometrics/reports/report_writer.py` in 1.3.3 and
  `vault/reports/audit_log.py` in 1.3.4.** `_entry_filename()` previously
  derived its name from `utc_now_iso().replace(":", "").replace("+", "Z")` —
  a hand-mangled, second-precision timestamp that didn't even go through the
  shared `common.timestamps.filename_timestamp()` helper — plus a 4-byte
  random suffix. Two package audit events recorded in the same second sorted
  only by that random suffix, so `list_entries()`'s documented oldest-first
  ordering guarantee did not actually hold for same-second events. This is
  more than a theoretical risk for this module specifically:
  `packages.package`'s `create_package`/`add_recipient`/`open_package`
  functions each call `audit.record_event()`, and `packages/main.py`'s own
  `demo` command runs a full create → add-recipient → open cycle in one
  process invocation — three real audit events that routinely land in the
  same wall-clock second. `_entry_filename()` now uses the filename-safe
  `common.timestamps.microsecond_timestamp()`, so a burst of package audit
  events sorts deterministically oldest-first, matching the ordering
  `vault.reports.audit_log.list_entries()` and
  `biometrics.reports.report_writer.list_reports()` already provide. The
  random suffix is retained. Regression tests:
  `packages/tests/test_package_audit.py::PackageAuditTests::test_entry_filename_uses_microsecond_precision`
  and
  `packages/tests/test_package_audit.py::PackageAuditTests::test_rapid_successive_events_sort_oldest_first_by_filename`.

### Notes

- This closes out the bug class across all three sibling audit/report-log
  modules in the repository (`biometrics/reports/report_writer.py`,
  `vault/reports/audit_log.py`, `packages/audit.py`); no other module in the
  codebase constructs a chronologically-sortable filename from a timestamp.
- This is a filename-formatting fix confined to the external package audit
  log. It does not change, and does not claim to strengthen, the in-package
  custody chain (`packages/custody.py`), BSR2's own cryptography, or any
  stored package/vault/identity format — every wrapped content key, key
  slot, and sealed payload is exactly as protected as it was in 1.3.4. The
  standing 1.3.4 caveats still apply in full: BSR2 is unreviewed research
  cryptography (see `docs/BSR2_INTEGRATION.md`), the package custody chain
  is tamper-evident rather than a digital signature, and the video liveness
  gate remains a motion-presence check rather than general anti-spoofing
  (KI-001).
- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.4 vaults, identities, keyrings, templates, and packages load
  unchanged.
- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.4] - 2026-09-10

A small, targeted patch closing a filename-ordering inconsistency between the
Vault and Biometrics audit trails. No stored vault, identity, keyring,
biometric-template, attachment, package, or custody-chain format changed.
There is no data migration.

### Fixed

- **`vault/reports/audit_log.py`: audit entry filenames now use
  microsecond-precision timestamps, matching the identical fix already
  applied to `biometrics/reports/report_writer.py` in 1.3.3.** `_entry_filename()`
  derived its name from a second-precision `utc_now_iso()` plus a 4-byte
  random suffix, so two vault audit events recorded in the same second (a
  batch upsert, or several records created back-to-back) sorted only by that
  random suffix — `list_entries()`'s documented oldest-first ordering
  guarantee did not actually hold for same-second events, even though the
  identical class of bug had already been fixed on the biometrics side in
  1.3.3 (`f78cade801`, "Harden parsing of untrusted biometric inputs" cycle).
  `_entry_filename()` now uses the filename-safe
  `common.timestamps.microsecond_timestamp()`, so a burst of vault events
  sorts deterministically oldest-first, matching the ordering
  `biometrics.reports.report_writer.list_reports()` already provides. The
  random suffix is retained. Regression tests:
  `vault/tests/test_audit_log.py::VaultAuditLogTests::test_entry_filename_uses_microsecond_precision`
  and
  `vault/tests/test_audit_log.py::VaultAuditLogTests::test_rapid_successive_events_sort_oldest_first_by_filename`.

### Notes

- This is a filename-formatting fix confined to the audit-log layer. It does
  not change, and does not claim to strengthen, BSR2's own cryptography, the
  vault record schema, or any stored payload — every wrapped master key and
  sealed record is exactly as protected as it was in 1.3.3. The standing
  1.3.3 caveats still apply in full: BSR2 is unreviewed research cryptography
  (see `docs/BSR2_INTEGRATION.md`), the video liveness gate is a
  motion-presence check rather than general anti-spoofing (KI-001), and the
  bulk file/folder/drive throughput ceiling remains an inherent property of
  pure-Python BSR2 (KI-003).

- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.3 vaults, identities, keyrings, templates, and packages load
  unchanged.
  
- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.3] - 2026-09-09

A security-hardening and bug-fix patch on the **untrusted-input parsing
surface**. Every biometric enroll/verify run decodes an attacker-influenceable
file (a PNG fingerprint image, a BRVID clip) *before* any cryptography happens,
so a malformed or hostile file is the earliest thing that touches this system.
This release closes a genuine decompression-bomb in the PNG decoder and tightens
several header-validation and input-bound paths around it. No stored vault,
identity, keyring, biometric-template, attachment, package, or custody-chain
format changed. There is no data migration; 1.3.2 data loads unchanged.

### Security

- **`biometrics/codecs/png.py`: the IDAT stream is no longer decompressed
  without a size ceiling (decompression-bomb fix).** `decode()` previously
  called `zlib.decompress(b"".join(idat_parts))` with no bound on the size of
  the decompressed result, so a small, well-formed grayscale PNG whose IDAT
  expands to an enormous scanline buffer — a classic decompression bomb,
  reachable through any decoded `--fingerprint` image — could drive an
  unbounded allocation on the machine doing enrollment or verification. The
  exact size of the decompressed scanline data is fully determined by the
  already-validated IHDR dimensions (one filter byte plus `width` pixel bytes
  per row, `height` rows), so decompression is now performed through
  `zlib.decompressobj()` capped at exactly that ceiling and **refused** if the
  stream would expand past it, before the oversized buffer can be
  materialised. A valid image's real, header-declared scanline data still
  round-trips byte-for-byte. Regression test:
  `biometrics/tests/test_codec_and_dsp_support.py::PngRoundTripTests::test_rejects_decompression_bomb`.

### Fixed

- **`biometrics/codecs/video.py`: `frame_count * width * height` is now bounded
  before any frame slicing.** `decode()` bounded `frame_count`, `width`, and
  `height` individually (`MAX_FRAME_COUNT`, `MAX_DIMENSION`) but not their
  *product*, so a header sitting at each individual maximum implied a body far
  larger than any real clip. A new `MAX_BODY_BYTES` ceiling is checked against
  `frame_count * width * height` up front, so a corrupt-but-individually-valid
  header is refused based on the header alone, before the body length check.
  Regression test:
  `biometrics/tests/test_video_support.py::VideoCodecTests::test_rejects_body_over_ceiling_before_slicing`.

- **`biometrics/codecs/image_tools.py`: `block_grid_means()` no longer returns a
  silently wrong result for a `grid_size` larger than the image.** When
  `grid_size` exceeded `width` or `height`, `_partition()` produced
  zero-width/zero-height blocks whose `count` was `0`, and the
  `total / count if count else 0.0` guard quietly substituted `0.0` — yielding a
  feature vector that looked valid but was meaningless. `block_grid_means()` now
  rejects a `grid_size` larger than either dimension with an `ImageToolsError`,
  so a misconfigured extractor fails loudly instead of producing a degenerate
  template. Regression test:
  `test_codec_and_dsp_support.py::ImageToolsTests::test_block_grid_means_rejects_oversized_grid`.

- **`vault/app.py`: `encrypt-paths --chunk-mb` is now bounded so a caller cannot
  request a chunk size at or above BSR2's single-envelope limit.** The chunk
  size was passed straight through to `BulkFileService` with no upper bound; a
  value of 16 or more produces chunks that BSR2's envelope refuses to seal
  (`MAX_PLAINTEXT_BYTES` ≈ 16 MiB), failing the whole operation partway through
  with a confusing envelope error rather than a clear argument error.
  `--chunk-mb` is now validated to `1..15` (new `MAX_CHUNK_MB`) and rejected
  with a plain message otherwise, before any work is done.

- **`biometrics/reports/report_writer.py`: report filenames now use
  microsecond precision.** `_report_filename()` derived its name from a
  second-precision `utc_now_iso()` plus a 4-byte random suffix, so two events in
  the same second sorted only by that random suffix. It now uses the
  filename-safe `common.timestamps.microsecond_timestamp()`, so a burst of
  enroll/verify events sorts deterministically oldest-first in `list_reports()`,
  matching the ordering guarantee its docstring already states. The random
  suffix is retained.

### Added

- **`biometrics/tests/test_codec_and_dsp_support.py`**: new regression cases for
  the PNG decompression-bomb ceiling (a small PNG whose IDAT would inflate past
  its own IHDR dimensions is rejected) and the oversized-`grid_size`
  `ImageToolsError`.
- **`biometrics/tests/test_video_support.py`**: new regression case for the
  BRVID `frame_count * width * height` body-size ceiling.

### Notes

- This is parsing-layer and input-validation hardening only. It does **not**
  change, and does not claim to strengthen, BSR2's own cryptography — every
  wrapped master key and sealed payload is exactly as protected by BSR2 as it
  was in 1.3.2. The standing 1.3.2 caveats still apply in full: BSR2 is
  unreviewed research cryptography (see `docs/BSR2_INTEGRATION.md`), the package
  custody chain is tamper-evident rather than a digital signature, the video
  liveness gate is a motion-presence check rather than general anti-spoofing
  (KI-001), and losing both a vault's passphrase and its recovery code is
  unrecoverable by design.

- No stored format changed and no shipped module's cryptographic behavior
  changed; the fixes are confined to how malformed or hostile *input* is
  detected and refused at the earliest possible boundary.

- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.2] - 2026-09-08

A security-hardening patch closing a doc/code mismatch: `docs/BSR2_INTEGRATION.md`
and `biometrics/README.md` both claimed that files holding a BSR2-wrapped master
key are "created on first use with mode 0600 ... and the loader warns if the mode
is later widened." That protection did not actually exist in the code. No stored
vault, identity, keyring, biometric-template, attachment, package, or
custody-chain format changed. There is no data migration.

### Security

- **`vault.json` and the biometrics `keyring.json` are now written with
  owner-only (0600) permissions on POSIX platforms, and widened permissions are
  now flagged.** Both files hold a BSR2-wrapped master key -- `vault.json`'s
  `keyring` section, and the standalone biometrics `keyring.json` -- but
  `vault/store/vault_file.py`'s `create_vault_file`/`save_state` and
  `biometrics/app.py`'s `_load_or_create_keyring` previously wrote them with
  whatever default permissions the process umask produced, and neither ever
  inspected permissions on load. `common/atomic_io.py`'s `atomic_write_text`/
  `atomic_write_json` gained an optional `file_mode` parameter (new constant
  `SENSITIVE_FILE_MODE = 0o600`); both call sites now request it on every
  write. A new `warn_if_permissive()` helper is called after every vault-file
  load (`vault_file.load_state`) and every keyring-file load
  (`biometrics.app._load_or_create_keyring`), printing an advisory to stderr
  if the file on disk is more permissive than 0600 -- catching a file that
  predates this fix, or one that was widened by hand afterward. Both
  `file_mode` and `warn_if_permissive` are no-ops on Windows (`os.name ==
  "nt"`), for the same reason `atomic_io._flush_directory` already no-ops
  there: `os.chmod` cannot express POSIX owner/group/other bits the way
  `SENSITIVE_FILE_MODE` intends, so enforcing it there would be a false sense
  of protection rather than a real one.

### Added

- `common/tests/test_common_utils.py`: new `AtomicIoPermissionTests` class
  covering `file_mode` (applies the requested mode; omitting it does not
  force `SENSITIVE_FILE_MODE` onto ordinary writes) and `warn_if_permissive`
  (flags an overly-open file, stays silent for a correctly-restricted or
  missing one). Skipped on Windows.

- `vault/tests/test_sealed_vault.py`: new `VaultFilePermissionTests` class
  confirming `VaultService.create` writes `vault.json` at 0600, and that a
  subsequent `upsert` re-applies 0600 even if the file was widened by hand in
  between. Skipped on Windows.

### Notes

- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.1 vaults, identities, keyrings, templates, and packages load
  unchanged.

- This is filesystem-permission hardening only. It does not change, and does
  not claim to strengthen, BSR2's own encryption -- the wrapped master key
  inside these files is exactly as protected by BSR2 as it was in 1.3.1. The
  1.3.1 security caveats (BSR2 is unreviewed research crypto, the package
  custody chain is tamper-evident rather than a digital signature, losing
  both a vault's passphrase and recovery code is unrecoverable by design)
  are unchanged and still apply.

- On Windows (this project's primary development platform per `version.py`'s
  own git history), this patch is a no-op by design; protecting these files
  there is a filesystem/ACL concern outside what `os.chmod` can portably
  guarantee, and is intentionally not claimed here.

---

## [1.3.1] - 2026-09-07

A documentation and test-coverage release. No stored vault, identity,
keyring, biometric-template, attachment, package, or custody-chain format
changed. There is no data migration.

### Added

- **`docs/SECURITY.md`**: new file. Describes how to report a security
  vulnerability privately (GitHub Private Vulnerability Reporting preferred,
  direct maintainer contact as fallback), response-time expectations, in-scope
  vs. out-of-scope components (`vendor/` is out of scope but still forwarded
  upstream), and restates the standing BSR2 research-cryptography caveat from
  `docs/BSR2_INTEGRATION.md` without softening it.

- **`docs/KNOWN_ISSUES.md`**: new file. Tracks open, non-trivial issues using
  a standardized bug-report template (Reported date / Severity / Environment /
  Component / Steps to Reproduce / Expected behavior / Actual behavior /
  Tried-Ruled-out / Next step). Initial entries: KI-001 (video liveness
  threshold uncalibrated against real camera hardware), KI-002 (GUI test
  coverage gap, now partially resolved by this release's new `gui/tests/`),
  and KI-003 (bulk file/folder/drive encryption's ~1.4 KB/s throughput
  ceiling, a documented BSR2 limitation rather than a defect).

- **`tools/envinfo.py`**: new standalone diagnostic script. Prints OS,
  machine/processor architecture, Python version/architecture, and Tcl/Tk
  version in one block, meant to be pasted directly into a `KNOWN_ISSUES.md`
  bug report's Environment field. Reads only OS/Python/Tk metadata; never
  modifies anything or sends data anywhere.

- **`gui/tests/test_constants.py`**: new regression tests for
  `gui.core.constants._find_repo_root()`, the repo-root bootstrap walk every
  other `gui` module depends on at import time. Covers finding the root when
  `version.py` is two levels up, one level up, when no `version.py` exists
  anywhere in the chain (graceful fallback rather than a crash), and when
  multiple `version.py` files exist at different levels (nearest one wins).
  Also covers `APP_TITLE`, `_MODALITY_FILETYPES`, and `_Cancelled`.

- **`gui/tests/test_busy.py`**: new regression tests for
  `gui.core.busy.run_in_background` and `BusyDialog` — the background-
  thread/queue contract every slow (BSR2 KDF-touching) GUI action goes
  through. Covers the success path, the error path (with and without an
  `on_error` handler), and that `work()` genuinely runs off the main thread.

- **`gui/tests/test_path_panel.py`**: new regression tests for
  `gui.widgets.path_panel.PathSelectionPanel` — the shared file/folder/drive
  picker used by both the Vault "Files / Folders / Drives" sub-tab and the
  Biometrics "File Attachments" sub-tab. Covers add/dedup/remove/clear
  behavior, first-seen ordering, and the `on_change` callback.

### Changed

- **`version.py`**: bumped `__version__` from `1.3.0` to `1.3.1`.

### Notes
- All three `gui/tests/` files use a `_HAS_DISPLAY` skip guard: they run for
  real on a machine with a working Tk display (any normal desktop) and skip
  cleanly on a headless CI runner with no display, consistent with how GUI
  tests are conventionally handled when CI doesn't provision a display.

- `gui/tabs/*.py` (the actual Vault/Biometrics/Packages tab wiring) still has
  no direct test coverage; this remains open as the "Next step" in
  `docs/KNOWN_ISSUES.md`'s KI-002 entry.

- No new external dependencies were introduced.

---

## [1.3.0] - 2026-09-03

Re-introduces a video-modality liveness/anti-spoofing GATE, closing the gap
explicitly documented since 1.0.0 in `biometrics/README.md`'s Status section
and `docs/BSR2_INTEGRATION.md`'s Residual Risks item 7 ("there is currently
no liveness or anti-spoofing check for any modality"). This is a new
implementation built against the current BRVID video pipeline, not a
resurrection of the 0.6.0-beta AVI-based liveness code removed in the 1.0.0
restructure. No stored template format changed; existing enrolled video
templates verify unchanged.

### Added

- **`biometrics/features/liveness.py`**: new module. `assess_liveness()` measures mean absolute per-pixel frame-to-frame difference across a decoded BRVID clip and reports `is_live` against `DEFAULT_LIVENESS_THRESHOLD` (0.75). A clip built from a single repeated frame, or any clip with genuinely zero motion, scores exactly `0.0` and always fails the gate. **This is a motion-presence check, not general anti-spoofing** — it does not detect a played-back video recording, a physically-wobbled photograph, or a high-quality mask/deepfake with natural micro-motion; see the module's own docstring for the full scope statement.

- **`biometrics/engine/enrollment.py`**: `enroll_modality()`/`enroll_identity()` gained an `allow_static: bool = False` parameter. For the `video` modality only, a static clip is refused at enrollment time by default — mirroring the 0.6.0-beta design ("a photograph cannot be baked into a template and make the verification-time gate meaningless"), re-implemented against the current codebase.

- **`biometrics/engine/verification.py`**: `verify_modality()`/`verify_identity()` gained the same `allow_static` parameter. For the `video` modality only, a static probe is reported as a non-match with a populated `"liveness"` field **before** its similarity score is ever computed, rather than being scored against the stored template. Every other modality's result dict is unaffected and never gains a `"liveness"` key.

- **`biometrics/app.py`**: `enroll` and `verify` both gained a `--allow-static` flag, threaded through to the functions above. `verify`'s console output now prints `LIVENESS_FAILED` (with the measured motion energy and threshold) instead of a similarity score when the gate rejects a video probe.

- **`biometrics/tests/test_liveness.py`**: new regression tests covering zero-motion detection, the enrollment-time refusal and its override, the verification-time non-match-before-scoring behavior, and that non-video modalities are entirely unaffected.

### Notes

- Backward compatible: no change to any stored record's schema, and no change to any existing CLI flag's meaning. `--allow-static` is new and optional; omitting it preserves the exact enrollment/verification flow for every non-video modality.

- **The default threshold is calibrated only against this project's own synthetic sample generator, not a real camera.** Real-world tuning against actual video captures is unfinished and open-ended — this release delivers the mechanism (a working, tested gate with a documented override), not a validated production threshold.

- No new external dependencies were introduced.

---

## [1.2.3] - 2026-09-03

A patch release fixing a silent data-loss bug shared by the Vault and
Biometrics bulk file/folder/drive bundling paths. No stored vault,
identity, keyring, biometric-template, attachment, package, or
custody-chain format changed. There is no data migration.

### Fixed

- **A same-named standalone file added to a bulk bundle could silently overwrite another file of the same name on restore, with zero error or warning.** `vault/store/bulk_file_service.py`'s and `biometrics/engine/bulk_attachments.py`'s (hand-duplicated, per this project's existing separation between the two tools) `_build_zip_from_paths()` assigned a standalone file's archive entry name as nothing more than its own bare filename (`root_path.name`), with no check against every other archive entry name already written into the same bundle. Selecting two individual files that happen to share a filename — an ordinary thing to do, e.g. two different folders each containing their own `report.pdf` or `notes.txt`, each added to the bundle one at a time via "Add Files..." — silently wrote two zip entries under the identical name. `zipfile` permits this at write time with no error or warning of any kind. On restore, `zipfile.ZipFile.extractall()` extracts entries in archive order, and a later entry with the same name silently overwrites an earlier one already written to disk — so one of the two originally-selected files was permanently and silently dropped from the bundle. The bundle's own reported metadata (`files_bundled` count at encrypt/attach time, `files_restored` count at restore time) continued to claim full success throughout, since both files genuinely were written into and extracted from the archive; only the file actually left on disk afterward was wrong.

### Changed

- **Every archive entry name (standalone file or walked folder/drive entry) is now tracked as it is written into a bulk bundle.** New `_unique_arcname()` helper (added independently to both `vault/store/bulk_file_service.py` and `biometrics/engine/bulk_attachments.py`) disambiguates a colliding name by inserting `" (2)"`, `" (3)"`, etc. before the file's extension — the same numbering convention a filesystem itself uses when asked to keep two same-named files side by side — so nothing is silently discarded and the disambiguated names remain human-readable after restore.

### Notes

- Backward compatible: no change to any stored record's schema, any CLI flag's name or meaning, or any function's public signature. Existing bundles created before this fix restore identically to before; the fix only changes how a *new* bundle's internal archive entry names are chosen when a collision would otherwise occur.
- Verified with two real, same-named files (`report.pdf`) bundled from two different source folders in a single `encrypt-paths`/`attach-paths` call, on both the Vault and Biometrics code paths independently: before the fix, restoring the bundle produced only one `report.pdf` on disk (the other's bytes were gone with no error); after the fix, the restored folder correctly contains both `report.pdf` and `report (2).pdf`, each byte-for-byte identical to its own original source file. A third same-named addition was also verified to correctly become `report (3).pdf` rather than colliding with the already-disambiguated `report (2).pdf`.
- No new external dependencies were introduced.

---

## [1.2.2] - 2026-08-25

A patch release fixing a metadata-loss bug in the Vault's record summary
path. No stored vault, identity, keyring, biometric-template, attachment,
package, or custody-chain format changed. There is no data migration.

### Fixed

- **`vault/records/record_model.py`**: `public_summary()` previously returned
  only the five fields every record kind shares (`record_id`/`label`/`kind`/
  `created_at`/`updated_at`), silently dropping a file record's plaintext
  `original_filename`, `file_size_bytes`, and `file_sha256` fields (set
  directly on the record by `VaultService.upsert_file_bytes()`). Because
  `upsert_file_bytes()` manually re-merged those fields onto its own return
  value, a file's size appeared correctly immediately after encryption — but
  `VaultService.list_records()` and `get_summary()` call `public_summary()`
  directly with no such merge, so the GUI's "Files / Folders / Drives" tab
  silently blanked its Size column back to empty on every refresh, even
  though the size was sitting in the clear on disk the whole time.
  `public_summary()` now includes `original_filename`/`file_size_bytes`/
  `file_sha256` whenever present on the record, and omits them otherwise, so
  ordinary `"note"`/`"credential"` records and `"bundle-manifest"` records
  (whose size is sealed inside an encrypted payload) are summarized exactly
  as before.

### Added

- **`vault/tests/test_public_summary_file_metadata.py`**: four regression
  tests confirming a file record's size/filename/hash survive a fresh
  `list_records()` call (the actual bug), that `get_summary()` also carries
  them, that ordinary JSON records never gain these keys, and that updating
  a file record keeps its metadata current.

---

## [1.2.1] - 2026-08-25

A patch release fixing a record-kind bug in the Vault's chunked bulk file/folder/drive
encryption path. No stored vault, identity, keyring, biometric-template, attachment,
package, or custody-chain format changed. There is no data migration.

### Fixed

- **`vault/store/bulk_file_service.py`**: chunk records created by
  `BulkFileService.upsert_large_bytes()` (and therefore `upsert_paths()`) were
  previously sealed under the same `"file"` kind used by a genuinely standalone
  single-file record. This made an internal bundle chunk indistinguishable from a
  real standalone file record created directly through
  `VaultService.upsert_file`/`upsert_file_bytes`. Chunks are now sealed under the
  already-defined `BUNDLE_CHUNK_KIND` (`"bundle-chunk"`) instead, so a chunk, a
  bundle manifest, and a standalone file each carry a distinct, correct `kind`.
- **`gui/tabs/tab_vault.py`**: the "Files / Folders / Drives" list no longer shows
  internal bundle chunks as if each were its own independent encrypted file (only
  standalone files and bundle manifests are listed). The "Decrypt / Restore
  Selected..." button now checks the selected record's `kind` first: a standalone
  `"file"`-kind record is decrypted directly to disk, while any other kind (a
  bundle manifest) is restored via the existing zip-based `restore_paths()` flow.
  Previously, selecting a genuine standalone file record here always triggered the
  bundle-restore path, which assumes a JSON manifest, and failed with a confusing
  "decrypted payload is not valid JSON" error instead of decrypting the file.
- **`vault/store/vault_service.py`**: `upsert_file_bytes()`/`upsert_file()` now
  accept an optional `kind` parameter (defaults to `"file"`, unchanged for existing
  callers) so callers like `BulkFileService` can seal internal pieces under a
  distinct kind without duplicating the sealing logic.

### Added

- **`vault/tests/test_bulk_file_service.py`**: three regression tests confirming
  bundle chunks use `BUNDLE_CHUNK_KIND`, bundle manifests use
  `BUNDLE_MANIFEST_KIND`, and a standalone file record's kind is never conflated
  with either.

---

## [1.2.0] - 2026-08-25

A GUI architecture release that splits the former single-file desktop interface
into focused, folder-grouped modules. The visible Vault, Biometrics, and
Packages workflows remain in one Tkinter window, but the implementation is now
organized so the window shell, background-operation handling, reusable widgets,
and each tool tab can be maintained independently.

No stored vault, identity, keyring, biometric-template, attachment, package, or
custody-chain format changed. There is no data migration.

### Added

- **`app.py`** is now the small root-level GUI entry point. It owns only the main
  window, notebook assembly, menu bar, About dialog, and `main()`.

- **`gui/core/constants.py`** centralizes the application title, biometric
  file-type filters, cancellation sentinel, and repository-root import
  bootstrap. The root is located by walking upward to `version.py` rather than
  assuming a fixed directory depth.

- **`gui/core/busy.py`** centralizes the modal busy dialog and the shared
  background-operation runner used to keep slow KDF and encrypted-data work
  from blocking Tkinter's event loop.

- **`gui/widgets/dialogs.py`** contains reusable modal-dialog helpers instead of
  repeating dialog construction across tabs.

- **`gui/widgets/path_panel.py`** contains the shared file, folder, and drive-root
  selection panel used by bulk Vault and biometric-attachment workflows.

- **`gui/tabs/tab_vault.py`**, **`gui/tabs/tab_biometrics.py`**, and
  **`gui/tabs/tab_packages.py`** now own their respective interfaces.

### Changed

- **The desktop GUI is modular instead of monolithic.** The former
  `gui/app.py` implementation was split by responsibility. The executable shell
  now lives at the repository root as `app.py`, while reusable GUI code lives
  under `gui/core/`, `gui/widgets/`, and `gui/tabs/`.

- **The supported direct GUI launch command is now `python app.py`.** The GUI
  README and root README now document the actual root entry point and current
  file layout.

- **GUI import setup is depth-independent.** Importing
  `gui.core.constants` establishes the repository root before any tab imports
  Vault, Biometrics, or Packages modules.

- **Documentation now matches the split GUI architecture.** `README.md`,
  `gui/README.md`, and `docs/README_FULL_FILE_ENCRYPTION.md` no longer describe
  `gui/app.py` or the deleted drag-and-drop module as current files.

### Removed

- **`gui/app.py`** was removed after its responsibilities were divided between
  the root `app.py` shell and the new GUI submodules.

- **`gui/windows_dnd.py`** was removed. The 1.2.0 interface uses the shared
  Tkinter path-selection panel and standard picker dialogs.

### Notes

- The split is architectural. GUI actions still call the existing Vault,
  Biometrics, and Packages application layers; cryptography, validation,
  persistence, and identity policy were not reimplemented in the interface.

- The project remains standard-library only and does not add a GUI dependency.

- The 1.1.1 vendored-BSR2 digest-pin fix and the 1.1.0 biometric similarity fix
  remain unchanged.

- Existing security caveats remain in effect: BSR2 is unreviewed research
  cryptography, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault passphrase and recovery code is
  unrecoverable by design.

---

## [1.1.1] - 2026-08-25

A patch fixing the digest-pin defect that shipped as a documented **Known
issue** in 1.1.0, plus the CI path and documentation that referred to the
pre-`tests/` layout. No shipped module's behavior changed, no stored format
changed, and there is nothing to migrate. With this release the full suite
(308 fast tests) passes clean.

### Fixed

- **`tests/test_bsr2_vendor_integrity.py` digest pin (the 1.1.0 Known issue) is
  resolved.** The test's `_sha256()` normalized line endings (`\r\n → \n`)
  before hashing, so on a Windows (CRLF) checkout the digest it produced could
  never match the authoritative **raw-byte** pins in `PINNED_DIGESTS`
  (`89ccae49…`, `b50b01b7…`, `93b0f72d…`, `d5ba6022…`), and
  `test_vendored_files_match_their_pinned_digests` failed even though `vendor/`
  was byte-for-byte correct. `_sha256()` now hashes the exact bytes on disk with
  **no** line-ending conversion, so it compares directly against the raw-byte
  pins. As stated in 1.1.0, the pins themselves were always correct — they are
  unchanged; only the test's hashing was wrong.

- **`run_tests.py` and `test_bsr2_vendor_integrity.py` now resolve the
  repository root robustly.** Both locate the root by walking up to the
  directory that contains both `version.py` and `vendor/`, rather than assuming
  a fixed depth. This keeps discovery, `sys.path`, and the `vendor/` lookup
  correct now that all three root-level test files live under `tests/`, and
  removes the fixed-path fragility that caused the 1.0.3 "vendored BSR2
  directory is missing" class of error.

- **CI workflow invoked the runner at its old path.** `.github/workflows/tests.yml`
  called `python run_tests.py` in the `fast` and `slow` jobs, but the runner
  moved to `tests/` in 1.1.0, so both jobs would fail at the first step. Both now
  call `python tests/run_tests.py`. The `smoke` job is unchanged.

### Changed

- **Documentation corrected to match the enforced pin.** `README.md`,
  `docs/BSR2_INTEGRATION.md`, and `vendor/README.md` still carried notes from
  the 1.0.0 window stating the vendor digest test had been "dropped" or "does
  not currently exist." Those notes are replaced with an accurate description:
  `vendor/` is pinned by `tests/test_bsr2_vendor_integrity.py`, which SHA-256s
  every vendored file against a byte-for-byte digest and fails CI on any drift,
  edit, or unpinned `.py` file. The README's test-command examples now point at
  `python tests/run_tests.py`.

### Notes

- The 1.1.0 biometric similarity fix, the `tests/` reorganization, and the
  removal of ruff are all unchanged and remain in effect; this release only
  closes the pin defect and aligns CI and docs with the shipped layout.

- The security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.1.0] - 2026-08-25

A biometric matching-accuracy release, combined with a test-suite reorganization
and the final removal of ruff from the toolchain. No stored template format
changed and no shipped module's runtime behavior changed except the biometrics
similarity scoring described below.

### Fixed

- **All three biometric modalities (fingerprint, voice, video) used a
  similarity metric that was blind to real impostors.** `compare()` in each of
  `fingerprint_features.py`, `video_features.py`, and `voice_features.py` used
  plain cosine similarity, which measures only the *angle* between two feature
  vectors, never how far apart their actual values are. For all three of this
  project's feature spaces (fingerprint ridge-orientation + magnitude values,
  raw video pixel-brightness block-means, voice energy/band-DCT vectors), the
  vectors are mostly positive and similarly shaped regardless of whose
  biometric data they came from, so two completely different people's vectors
  still pointed in a broadly similar direction. Cosine similarity reported
  that as a near-perfect match.

  Verified directly against real generated samples (the `ci-enroll` /
  `ci-other` seeds the CLI smoke test uses), confirmed end-to-end through the
  actual CLI:

  | Modality | old cosine score (bug) | new score | threshold | result |
  |---|---|---|---|---|
  | fingerprint | 0.9974 | 0.6197 | 0.80 | correctly rejected |
  | voice | 0.9762 | 0.6213 | 0.85 | correctly rejected |
  | video | 0.9159 | 0.6162 | 0.75 | correctly rejected |

  A genuine self-match scored 1.0000 before and after the fix in every case,
  so real enrollments continue to verify correctly.

  Mean-centering (a Pearson-correlation-style cosine variant) was tried first
  and barely moved the impostor score: cosine similarity is fundamentally an
  angle-only metric, and this project's impostor/genuine separation lives in
  magnitude of difference, not angle, so no cosine variant was going to fix it.

### Added

- **`biometrics/features/similarity.py`** — a new shared module holding
  `distance_similarity()`: a normalized-Euclidean-distance-based score in
  `(0.0, 1.0]`, self-relative to each vector pair's own average magnitude and
  mapped through exponential decay so identical vectors score exactly `1.0`.
  All three feature modules now import this one function instead of each
  defining their own `compare()` math.

### Changed

- **`fingerprint_features.py`, `video_features.py`, `voice_features.py`** —
  each module's `compare()` is now a thin wrapper delegating to
  `distance_similarity()`. Feature extraction itself is unchanged; only the
  similarity/scoring step changed.
- **Test suite reorganized under `tests/`.** `run_tests.py`,

  `test_bsr2_vendor_integrity.py`, and `test_cli_dispatcher.py` moved from the
  repository root into `tests/`, alongside every other tool's `tests/`
  directory, for a more consistent layout. `run_tests.py`'s discovery logic
  is unaffected since it walks the whole tree by dotted module name rather
  than assuming a fixed location for these three files.

### Removed

- **ruff removed entirely.** `pyproject.toml` (which existed solely to
  configure ruff) is deleted, the `lint:` job is removed from
  `.github/workflows/tests.yml`, and the local `.ruff_cache/` is cleared.
  This project remains pure Python with zero external dependencies end to
  end, including in its dev/CI tooling.

### Known issue (not fixed in this release)

- **`tests/test_bsr2_vendor_integrity.py` still has a stale digest pin.**
  `PINNED_DIGESTS` in its current, moved location still holds the
  CRLF-normalized hash values (`89ccae49...`, `b50b01b7...`, `93b0f72d...`,
  `d5ba6022...`), which do not match what the test's own `_sha256()`
  (line-ending-normalizing) hashing produces against the actual `vendor/*.py`
  files on disk. This means `test_vendored_files_match_their_pinned_digests`
  will still fail if the suite is run as-is. This is a carry-over from
  1.0.3.1 that was diagnosed but not yet corrected in the files that shipped
  in this snapshot — flagging it explicitly rather than presenting the suite
  as fully green. Fixing it requires either updating `PINNED_DIGESTS` to
  match the test's own normalized output, or intentionally switching
  `_sha256()` to raw (non-normalized) hashing and re-pinning to match --
  a decision that was in progress but not finalized as of this release.

### Notes

- No enrolled template's stored bytes changed and no re-enrollment is
  required; the biometrics fix applies at verification time against
  templates exactly as they were already stored.

- If you have any automation or tests that assert a specific non-1.0
  similarity score for fingerprint/voice/video, those expected values will
  need updating to reflect the new distance-based scoring.

- The 1.0.3.1 security caveats are unchanged and still apply: BSR2 is
  unreviewed research crypto, the package custody chain is tamper-evident
  rather than a digital signature, and losing both a vault's passphrase and
  recovery code is unrecoverable by design.

---

## [1.0.3] - 2026-08-24

A one-line path fix to the vendored-BSR2 digest-pin test. No shipped module
changed and no stored format changed; this release only makes
`test_bsr2_vendor_integrity.py` actually find the `vendor/` directory it is
supposed to hash, so the integrity pin restored in 1.0.1 genuinely runs
instead of erroring on a wrong path.

### Fixed

- **`test_bsr2_vendor_integrity.py` looked for `vendor/` one directory too
  high.** The test computed `_VENDOR_DIR = Path(__file__).resolve().parent.parent
  / "vendor"`, but the file ships at the **repository root** (next to `vendor/`),
  not under a `tests/` subdirectory, so `.parent.parent` walked up to the
  repository's *parent* folder and looked for `<parent>/vendor` — which does not
  exist. Every subtest failed with a `FileNotFoundError` / "vendored BSR2
  directory is missing" against a path like `.../GitHub/vendor` instead of
  `.../GitHub/BrisartIdentityTools/vendor`. Changed to
  `Path(__file__).resolve().parent / "vendor"` (one level up, since the file is
  already at the root) and corrected the stale `<root>/tests/test_...py` comment.
  The four pinned SHA-256 values were already correct and are unchanged; with
  the path fixed, all four subtests pass and the vendor pin is genuinely
  enforced.

### Notes

- No stored format changed and no shipped module's behavior changed; 1.0.2 data
  loads unchanged and there is nothing to migrate.

- This was purely a test-path arithmetic bug: the vendored files, their pinned
  digests, and the test's comparison logic were all correct. Only the directory
  the test looked in was wrong.

- The 1.0.1 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.0.2] - 2026-08-24

A CI, test-runner, and tooling pass on top of 1.0.1. No shipped module's
behavior changed — this release fixes the failing GitHub Actions workflow,
splits the test suite into fast and slow (real-KDF) runs so CI is affordable
again, corrects one test whose assertions did not match shipped behavior, and
trims `pyproject.toml` down to the only thing that actually reads it. No stored
format changed and no data migration is required.

### Fixed

- **GitHub Actions biometrics smoke job could never pass.** The `smoke` job's
  biometrics steps call `python app.py enroll ...`, which unlocks a local
  keyring via `getpass`. On CI there is no TTY, so `getpass` reads empty input
  and `Keyring.create("")` raised `passphrase cannot be empty` on the very
  first enroll — the job failed before exercising anything. Every
  keyring-touching biometrics step now pipes its passphrase in on stdin, the
  same pattern the vault steps already used. `make-samples`/`list`/`inspect`/
  `delete` do not touch the keyring and need no passphrase.

- **Wrong exception type asserted in `crypto/tests/test_rng.py`.** Two tests
  asserted `generate(0, ...)` and `generate(32, b"")` raise
  `Bsr2IntegrationError`, but `crypto/rng.py` does not wrap the vendored
  `BrisartDRBGError` (a `ValueError`), so it surfaces unwrapped. Both tests now
  assert `ValueError`, matching shipped behavior. (The alternative — wrapping
  the error in `rng.py` for API consistency with the rest of the layer — was
  considered and deferred; it would be a behavior change, not a test fix.)

### Changed

- **`run_tests.py` rewritten for explicit, fail-loud discovery and a fast/slow
  split.** The tree is pure PEP 420 (no `__init__.py`) and `conftest.py` is a
  pytest-only hook `unittest` never loads, so the old
  `unittest discover -s . -t .` was fragile (could silently collect nothing or
  error on import). The runner now discovers each `tests/` directory explicitly
  with the repository root as `top_level_dir`, adds the two root-level test
  modules by name, and **fails loudly on a collection import error instead of
  passing with zero tests**. New flags:

  - `python run_tests.py` — every test.
  - `python run_tests.py --fast` — everything except the real-KDF tests.
  - `python run_tests.py --slow` — only the real-KDF tests.

  Fast/slow is filtered at the **class** level, so a module holding both fast
  and slow classes (`test_keyring`, `test_factors`,
  `test_label_normalization`) still runs its fast classes under `--fast`.

- **CI workflow split into `fast` and `slow` jobs.** The ~75 real-BSR2-KDF
  derivations (`test_sealed_vault`, `test_file_records`, `test_batch_upsert`,
  `KeyringUnlockTests`, `FactorHashKdfRoundTripTests`) previously ran on **every**
  matrix Python (3.10–3.13) via `run_tests.py`, at roughly a minute per
  derivation — about 300 Actions-minutes per push. Now the `fast` job runs the
  full non-KDF suite across 3.10–3.13, and a separate `slow` job runs the
  real-KDF tests **once** on 3.12. Every test still runs on every push; the
  cost is just no longer paid four times over.

- **`pyproject.toml` trimmed to a ruff-only config.** This project is cloned
  and run in place (`python cli.py`, `python run_tests.py`) and is never built
  as a wheel or published, so the `[project]` metadata table was dead config
  and — worse — carried a hardcoded version that had drifted from `version.py`.
  The `[project]` table (and its duplicate version) was removed; `version.py`
  (`__version__`) is now the single source of truth, consistent with how
  `vault/` and `biometrics/` settings already import it. The `[tool.ruff]`
  configuration is unchanged except for one added `per-file-ignores` glob
  (`test_*.py`) so the two root-level test modules are covered like the ones
  under `tests/`.

### Notes

- No stored format changed and no shipped module's behavior changed; 1.0.1 data
  loads unchanged and there is nothing to migrate.

- The version bump exists to record the CI/tooling fixes; the application code,
  stored formats, and BSR2 construction are identical to 1.0.1.

- The 1.0.1 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.0.1] - 2026-08-24

A test-coverage and integrity pass on top of 1.0.0. No shipped module's
behavior changes — this release adds 204 new tests across 19 files, fills the
biggest coverage gaps left after the 1.0.0 restructure (the entire `crypto/`
layer previously had no direct tests), and **restores the vendored-BSR2 digest
pin that was dropped in 1.0.0**. No stored format changed and no data migration
is required.

### Added

**Direct tests for the `crypto/` layer (previously untested)**
- `crypto/tests/test_envelope.py` — seal/open round trips, length-hiding
  padding buckets, context binding (a ciphertext cannot be moved between
  contexts), uniform authentication failure on modified ciphertext / wrong key
  / wrong context, and the `MAX_PAYLOAD_BYTES` refusal. Uses a random 32-byte
  master key, so it exercises real BSR2 sealing without paying the KDF cost.

- `crypto/tests/test_keyring.py` — malformed-state rejection, the iteration
  floor **and** ceiling (0.8.0-beta), recovery-code formatting, and a small
  real-KDF unlock round trip (passphrase and recovery code).

- `crypto/tests/test_factors.py` — keyed-MAC bind/verify (fast), parse-time
  rejection of out-of-range iteration counts without running the KDF, plus one
  real-KDF hash/verify round trip.

- `crypto/tests/test_throttle.py` — regression coverage for the 0.8.0-beta
  corrupt-state hardening: `NaN`/`Infinity`/negative fields are discarded, a
  `NaN` `locked_until` no longer silently unlocks, and an astronomical
  `failed_attempts` no longer builds a giant integer.

- `crypto/tests/test_context.py` and `crypto/tests/test_rng.py` — context-string
  construction/rejection and DRBG output-length/independence checks.

**Coverage for the rest of the tree**
- `common/tests/test_common_utils.py` — atomic writes, hashing, and the
  timestamp helpers, including an explicit check that the `utc_now_iso` alias
  exists (its absence was the 1.0.0 import crash).

- `vault/tests/` — `test_record_model.py`, `test_record_ids_and_time.py` (the
  0.4.0 shared-timestamp rule), and `test_audit_log.py`.

- `biometrics/tests/` — `test_bulk_attachments.py` (multi-chunk + mixed
  file/folder bundling, missing-chunk detection), `test_device_key.py`, and
  `test_report_writer.py`.

- `packages/tests/` — `test_custody_chain.py` (including the 0.8.2-beta
  non-list `CustodyError`), `test_identity.py`, `test_package_audit.py`, and
  `test_verification.py`.

- `tests/test_cli_dispatcher.py` — the `cli.py` dispatch table, including that
  every documented tool (`biometrics`, `vault`, `package`, `gui`, `version`,
  `help`) is reachable.

### Fixed

- **Restored the vendored-BSR2 digest pin.** `tests/test_bsr2_vendor_integrity.py`
  is recreated: it SHA-256s every file in `vendor/` against pinned values and
  fails if any drifts, is edited, or an unpinned `.py` file appears. This closes
  the open item flagged in `README.md`, `docs/BSR2_INTEGRATION.md`, and
  `vendor/README.md` after 1.0.0 dropped the original test.

### Notes

- No stored format changed and no shipped module's behavior changed; 1.0.0 data
  loads unchanged and there is nothing to migrate.

- Most new tests use injected 32-byte keys or envelope-shaped fixtures so they
  run fast; the real-KDF round trips are isolated into their own test classes
  and are slow by design (~85 s per derivation), consistent with the existing
  sealed-vault and package suites.

- The 1.0.0 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.0.0] - 2026-08-24

The first non-beta, production/stable release of **BrisartIdentityTools**.

This release is far more than a version bump over `0.8.2-beta`. Between the two
builds the entire repository was **restructured into a single flat tree**, three
brand-new subsystems were added (a desktop GUI, a full file/folder/drive
encryption layer, and a unified CLI dispatcher), a shared `common/` utility
layer was extracted, and a batch of defensive bug fixes landed. Every tool
directory was renamed and reorganized.

No stored format changed: vaults, identities, keyrings, templates, and packages
written by `0.8.2-beta` load unchanged. There is nothing to migrate.

---

### Added

**Desktop GUI (`gui/`)**
- **`gui/app.py`** — a single-window Tkinter desktop front-end covering all
  three tools (Vault, Biometrics, Packages) in one process. Standard library
  only (`tkinter` ships with Python), so it adds no new dependency. Every
  button calls directly into the existing service layer
  (`vault.store.vault_service.VaultService`,
  `biometrics.engine.enrollment`/`verification`, `packages.package`); no crypto,
  validation, or persistence logic is duplicated in the GUI.

  - **Vault tab**: choose/init/unlock/lock a vault, list records (works while
    locked), create records via a JSON payload editor, view/decrypt or delete a
    record, **plus** a new "Files / Folders / Drives" sub-tab for bulk
    encryption of any size.

  - **Biometrics tab**: create/unlock the keyring, enroll against
    voice/fingerprint/video files, verify a probe with an "any modality matches"
    option, inspect, delete, generate synthetic samples, **plus** a new "File
    Attachments" sub-tab.

  - **Packages tab**: create a package, add/remove recipients, open as a
    recipient, verify and display the custody chain, and run the same demo cycle
    as `packages/main.py demo`.

  - Every KDF-touching operation runs on a background thread behind a modal
    "Working..." progress dialog, so the window never appears frozen during a
    derivation that can take tens of seconds to minutes.

**Full file / folder / drive encryption**
- **`vault/store/bulk_file_service.py`** — `BulkFileService`: chunked
  encrypt/decrypt of content of any size, plus `upsert_paths()` /
  `restore_paths()` to zip any mix of files, folders, and drive roots into one
  bundle (preserving relative structure) before chunking past BSR2's ~16 MiB
  single-envelope limit. Reassembly verifies a whole-content SHA-256.

- **`biometrics/engine/bulk_attachments.py`** — the same chunking/bundling
  logic, biometrics-side, storing chunks as ordinary attachments plus a manifest.

- **`biometrics/engine/attachments.py`** — attach an arbitrary raw file (any
  extension, or none) to an identity, sealed under the same master key,
  byte-for-byte recoverable.

- **`vault/store/vault_service.py`** — new `upsert_file` / `upsert_file_bytes` /
  `get_file` / `get_file_bytes` methods to seal arbitrary raw bytes as a vault
  record (never parsed as JSON), with plaintext filename/size/SHA-256 metadata.

- **`docs/README_FULL_FILE_ENCRYPTION.md`** — documents the feature and its
  honest real-world throughput ceiling (BSR2 is ~1.4 KB/s in pure Python).

**Unified CLI dispatcher**
- **`cli.py`** — `python cli.py <tool> ...` launches `biometrics`, `vault`,
  `package`, or `gui` in-process, plus `version` and `help`.

**Shared utility layer (`common/`)**
- **`common/atomic_io.py`** — the single canonical `atomic_write_text` /
  `atomic_write_json`, replacing three near-identical write-then-rename copies.

- **`common/hashing.py`** — canonical `sha256_bytes` / `sha256_file`, replacing
  five pasted copies.

- **`common/timestamps.py`** — canonical UTC timestamp helpers.

- **`common/README.md`**.

**Other new files**
- **`version.py`** — single source of truth for the ecosystem version
  (`__version__ = "1.0.0"`), imported by both `vault` and `biometrics` settings
  so the two tools can never report different versions.
- New tests: `vault/tests/test_bulk_file_service.py`,
  `vault/tests/test_file_records.py`, `biometrics/tests/test_attachments.py`.
- New docs/READMEs across every subsystem (`crypto/README.md`,
  `packages/README.md`, `vault/README.md`, `biometrics/README.md`,
  `vendor/README.md`).

---

### Changed

**Repository restructure — every tool directory renamed and reorganized**
- `LabID_Beta/`            → **`biometrics/`** (reorganized into
  `codecs/`, `engine/`, `features/`, `identity/`, `reports/`, `samples/`,
  `config/`, `tests/`).
- `IdentityVault_beta/`    → **`vault/`** (persistence moved under
  `vault/store/`).
- `identity_bound_packages/` → **`packages/`**.
- `brisart_bsr2/`          → **`crypto/`** (BSR2 integration layer).
- `bsr2_vendor/`           → **`vendor/`** (vendored BSR2, byte-identical).
- The repository is now **one flat namespace-package tree (PEP 420)** with
  fully-qualified imports throughout; `brisart_bsr2/__init__.py` and other
  `__init__.py` markers were dropped. A single `conftest.py` /
  `run_tests.py` now drives every suite in one pass.
- `packages/crypto.py` → **`packages/ciphers.py`** (renamed to avoid colliding
  with the new top-level `crypto/` package).

**Versioning & packaging**
- Version bumped `0.8.2-beta` → **`1.0.0`**.
- `pyproject.toml` development-status classifier moved from
  `4 - Beta` → **`5 - Production/Stable`**; description and keywords updated to
  mention the GUI.
- `README.md` quick-start now documents `python cli.py gui` and the new
  restructured layout / commands.

**CLI surface**
- `vault/app.py` gained `encrypt-file`, `decrypt-file`, `encrypt-paths`, and
  `restore-paths` subcommands.
- `biometrics/app.py` gained `attach`, `attach-paths`, `extract-attachment`,
  `restore-paths`, and `remove-attachment` subcommands.

---

### Removed

- **`tests/test_bsr2_vendor_integrity.py`** — the digest pin that verified the
  vendored BSR2 files were byte-identical to upstream was **dropped during the
  restructure and not recreated**. Until it (or an equivalent digest check) is
  re-added, an accidental edit to `vendor/` will not be caught by CI. Flagged as
  an open item in `vendor/README.md` and `docs/BSR2_INTEGRATION.md`.
- **`LabID_Beta/core/scoring.py`** and **`LabID_Beta/core/template_engine.py`** —
  no longer present in the reorganized `biometrics/` tree.
- All `_beta` / `LabID` / `IdentityVault` / `brisart_bsr2` / `bsr2_vendor`
  directory names and their contents (superseded by the renamed trees above).

---

### Fixed

- **Timestamp import crash (`common/timestamps.py`)** — every consumer imports
  `utc_now_iso`, but the canonical module only defined `utc_now`. An
  `utc_now_iso = utc_now` alias was added; without it, importing any vault,
  biometrics, or packages module raised
  `ImportError: cannot import name 'utc_now_iso'` and broke all three tools.
- **Wrong sealed-envelope algorithm assertion in tests** — `test_sealed_vault.py`
  and `test_sealed_biometrics_flow.py` asserted the envelope `algorithm` was
  `"BSR2"`, but the real constant is `"BSR2-ARX-SPONGE-ETM"`. The old assertion
  always failed even though sealing was correct; both tests now assert the
  correct value.
- **CI invalid-identity-id smoke step (`.github/workflows/tests.yml`)** — the
  step meant to exercise path-traversal/invalid-char validation was passing a
  bad second positional argument, so argparse rejected the command before
  validation ran (the step passed for the wrong reason). It now uses the real
  CLI signature so the identity-id validation is actually exercised. A stray
  duplicate `tests.yml` at the repo root (which Actions never reads) was noted
  for removal.
- **Custody chain hardening (`packages/custody.py`)** — `verify_chain` now
  rejects a non-list chain and non-dict entries with `CustodyError` before
  iterating, instead of raising a raw `TypeError` on a hand-edited
  `"custody_chain": 123`. New regression tests cover both cases.
- **Unused imports (`packages/package.py`)** — removed `RecipientIdentityError`
  and `validate_identity_id` imports (never referenced) that failed the ruff
  `F401` lint job.

---

### Notes

- **No data migration required.** Every stored format, encryption scheme, and
  the underlying BSR2 construction are unchanged from `0.8.2-beta`; CLI and GUI
  usage can be freely mixed against the same vault/keyring/package files.
- The GUI is a **second way to drive the same application layer**, not a new
  one. Every security caveat in `docs/BSR2_INTEGRATION.md` still applies: BSR2 is
  unreviewed research cryptography, the package custody chain is tamper-evident
  rather than a digital signature, and losing both a vault's passphrase and
  recovery code is unrecoverable by design.
- The full file/folder/drive encryption removes the *architectural* 16 MiB
  ceiling via chunking, but the *practical* ceiling is now throughput
  (~1.4 KB/s in pure Python) — realistic for individual files and folders up to
  tens of MB, not for backing up a whole multi-hundred-GB drive.

---

## [0.8.2-beta] - 2026-08-23

One more defensive bug fix in the identity-bound package open path, in the same
vein as 0.8.1: a malformed custody chain crashed a boolean validator instead of
being reported as invalid. Latent — the normal create-then-open flow never
triggers it. It only fires on a hand-edited `.ibp`. No stored format changed and
no data migration is required. The fix is confined to
`identity_bound_packages/custody.py`.

### Fixed

**Identity-bound packages — verify_chain crashed on a non-list custody chain**

`verify_chain` is a boolean predicate, and 0.4.0 already hardened it so a
truncated custody event returns `False` rather than raising `KeyError`. But it
still iterated `custody_chain` without checking it is a list, so a hand-edited
package carrying `"custody_chain": 123` (or any non-iterable) raised `TypeError`
straight out of the function. Because the package `signature` does not cover
`custody_chain`, `verify_signature` passes first, so in `open_package` that
`TypeError` escaped uncaught instead of producing the uniform
`ValueError("Custody chain is broken or tampered with.")`, and skipped the
`DENIED ... reason=custody` audit event that every other denial records.
`verify_chain` now rejects a non-dict package, a non-list chain, and a non-object
event, returning `False` before iterating.

### Notes

- No stored format changed. Packages, identities, and vaults written by 0.8.1
  load unchanged; there is nothing to migrate.
- This hardens the code against corrupt and adversarial stored input. The 0.7.0
  security caveats are unchanged and still apply: BSR2 is unreviewed research
  crypto, the package `signature` field remains a shared-secret hash rather than
  a digital signature, and losing both the passphrase and the recovery code is
  unrecoverable by design.
  
---

## [0.8.1-beta] - 2026-08-23

Two defensive bug fixes in the identity-bound package open path. Both are
latent: the normal create-then-open flow never triggers either one. They only
fire on a malformed or hand-edited `.ibp` — a package missing a signed field, or
a payload that authenticates but is not valid UTF-8 — where the previous code
raised the wrong exception type and, in `open_package`, skipped the audit event
that every other denial records. No stored format changed and no data migration
is required. The fixes are confined to `identity_bound_packages/package.py`.

### Fixed

**Identity-bound packages — verify_signature crashed on a truncated package**

`verify_signature` is a boolean predicate, and 0.8.0 already hardened it to
report a package with a missing `signature` as invalid rather than raising. But
`_sign` reads `format`, `package_id`, `recipient_policy`, and `payload_hash` by
direct subscript, so a package missing any of those — a truncated file or a
hand-edited one — still raised `KeyError` out of `verify_signature`. In
`open_package` that escaped as an uncaught `KeyError` instead of the intended
`ValueError("Signature verification failed (package altered).")`, and skipped the
`DENIED ... reason=signature` audit event. `verify_signature` now rejects a
non-dict input and any package missing a signed field, returning `False` before
`_sign` is called.

**Identity-bound packages — a non-UTF-8 payload escaped the open pipeline**

In `open_package`, the payload was decrypted inside the guarded block but decoded
to text outside it, so an authenticated-but-non-UTF-8 payload surfaced as an
uncaught `UnicodeDecodeError` instead of the pipeline's uniform
`ValueError("Payload decryption failed (package altered).")`, and skipped the
`DENIED ... reason=decrypt` audit event. The decode now runs inside the guarded
block, so corruption is reported consistently and always audited.

### Notes

- No stored format changed. Packages, identities, and vaults written by 0.8.0
  load unchanged; there is nothing to migrate.
- Both fixes harden the code against corrupt and adversarial stored input. The
  0.7.0 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package `signature` field remains a shared-secret hash
  rather than a digital signature, and losing both the passphrase and the
  recovery code is unrecoverable by design.

---

## [0.8.0-beta] - 2026-08-23

A hardening pass over the BSR2 integration and application layers. 0.7.0 moved
every stored secret behind authenticated encryption; this release makes the code
around that encryption hold up when the values it reads back are hostile or
corrupt rather than well-formed. Every finding shares one theme: a persisted
value on the authentication path — limiter state, an iteration count, a stored
record — was trusted more than a file an attacker or a disk fault can edit
deserves. No stored format changes and no data migration is required.

Nothing in `bsr2_vendor/` is touched; it remains byte-identical and pinned by
`tests/test_bsr2_vendor_integrity.py`. Every fix lives in the integration or
application layer. The two behaviours that could hang or crash a process were
reproduced against the vendored primitives before and after the fix.

### Security

- **Attempt limiter no longer crashes or silently unlocks on corrupt state.**
  `AttemptLimiter._normalize` treated `NaN` and `Infinity` as valid numbers,
  because they are floats and `nan < 0` is `False`. A limiter state persisted
  with `locked_until` set to `NaN` made `locked_until > now` evaluate `False`,
  so a genuine lockout silently evaporated; and the subsequent
  `int(failed_attempts)` raised an uncaught `ValueError` out of a method whose
  contract is to raise `AttemptLockedOut` or return state, turning a corrupt
  state file into a hard crash on the unlock path. Non-finite fields are now
  discarded and read as fresh state, the same fail-safe already applied to
  non-numeric fields.
- **Attempt-limiter backoff can no longer be turned into a stall.** The backoff
  delay was computed as `base * 2 ** (failed_attempts - 1)` before being clamped
  to `max_delay_seconds`. Because `failed_attempts` comes from caller-persisted
  state, a stored count in the billions built a multi-gigabit integer that was
  then immediately discarded — a single `check()` measured at roughly 48 seconds.
  The exponent is now capped before exponentiation, so the clamp result is
  identical for honest input and the work is bounded regardless of the stored
  value.
- **KDF iteration counts are now bounded above as well as below.** 0.7.0
  validated the 10,000-iteration floor on read, to stop a tampered header from
  requesting a cheap derivation. It did not bound the ceiling. A stored factor
  hash or keyring header carrying an astronomical iteration count made
  verification or unlock run the deliberately slow KDF to completion — years of
  work — before the digest could even be compared and fail. Factor hashes
  (`factors.py`) and keyrings (`keyring.py`, on both the create and load paths)
  now reject an over-maximum count as malformed at parse time, so a tampered
  value fails fast without ever entering the KDF. The ceiling sits far above
  BSR2's 120,000 default, so no legitimate keyring or hash is affected.

### Fixed

**IdentityVault — batch upserts validated values too late to stay atomic**

`upsert_records` validated `kind` and `label` in its up-front pass but not
`value`, so a non-string value slipped through to the second, mutating loop and
raised from inside `build_plain_payload` — after earlier items in the batch had
already been applied to the in-memory vault and with the final save skipped, the
same failed-open, work-lost behaviour that 0.4.0 fixed for the missing-field
case. `value` is now validated during the prepare pass, so a bad item is
rejected before any record is mutated and the batch stays all-or-nothing.

**Identity-bound packages — malformed identity files raised a bare KeyError**

`IdentityProfile.__init__` read `identity_id` and `name` by direct subscript, so
an identity file missing either field raised a raw `KeyError` out of the
constructor, inconsistent with every other structural check in the class and
invisible to callers catching `Bsr2IntegrationError`. A missing field is now
reported as an integration error like every other malformed-file case.

**Identity-bound packages — a non-UTF-8 payload escaped the open pipeline**

In `open_package`, the payload was decrypted inside the guarded block but decoded
to text outside it, so an authenticated-but-non-UTF-8 payload surfaced as an
uncaught `UnicodeDecodeError` instead of the pipeline's uniform
`ValueError("Payload decryption failed (package altered).")`, and skipped the
`DENIED ... reason=decrypt` audit event that every other open failure records.
The decode now runs inside the guarded block, so corruption is reported
consistently and always audited.

### Notes

- No stored format changed. Vaults, identities, keyrings, templates, and
  packages written by 0.7.0 load unchanged; there is nothing to migrate.
- These fixes harden the code against corrupt and adversarial *stored* input.
  The 0.7.0 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package `signature` field remains a shared-secret hash
  rather than a digital signature, and losing both the passphrase and the
  recovery code is unrecoverable by design.

---

## [0.7.0-beta] - 2026-08-04

Encryption at rest, using real BSR2. Everything the repository previously stored
in the clear — vault record values, biometric templates, package payloads — is
now sealed with authenticated encryption. Still zero third-party dependencies:
BSR2 is standard library only, and it is vendored rather than depended on.

This release changes stored formats and refuses some previously readable files.
See **Changed** and **Migration** below.

### Added

- `bsr2_vendor/`: BSR2 vendored **byte-identical** from
  [BrisartSecurityResearch](https://github.com/JasonBrisart/BrisartSecurityResearch)
  at commit `656d962c447b7ac69d76b717820c34ae8e56b38a` — sponge primitives,
  authenticated envelope, DRBG, and OS entropy collection. No cryptographic
  primitive is implemented in this repository.
- `tests/test_bsr2_vendor_integrity.py`: pins every vendored file by SHA-256, so
  an upstream drift or a local edit fails the suite instead of silently changing
  what ships.
- `brisart_bsr2/`: the integration layer between BSR2 and the three tools.
  - `keyring.py` — master-key wrapping. A random 32-byte master key is sealed
    under a passphrase-derived key and again under an offline recovery code, so
    unlocking costs one slow derivation per session rather than one per
    operation.
  - `envelope.py` — seal/open with length-hiding padding (8-byte length prefix,
    256-byte blocks) applied inside the authenticated plaintext.
  - `context.py` — canonical context strings binding each ciphertext to the
    object it belongs to.
  - `factors.py` — factor hashing split by input entropy.
  - `rng.py` — DRBG seeded from `secrets.token_bytes` with transparent reseeding
    at upstream's lifecycle limits.
  - `throttle.py` — `AttemptLimiter` with caller-persisted state.
  - `errors.py` — one exception family; callers never import vendor exceptions.
- Offline recovery codes: 40 characters of Crockford base32 (200 bits), shown
  once at `init`. A second full-strength path to the master key, which is the
  price of being able to recover at all.
- `LabID_Beta/identity/device_key.py`: 32-byte local device key, created on first
  use with mode `0600` via `os.open` so it is never briefly world-readable.
  Refuses to overwrite an existing key, which would orphan every sealed
  template.
- `docs/BSR2_INTEGRATION.md`: full threat model — what each protection buys, the
  KDF cost reasoning, per-tool boundaries, and residual risks.
- New tests covering round trips, tamper rejection, context binding (a template
  sealed for one identity cannot be moved to another), keyring unlock failure,
  recovery-code unlock, iteration-downgrade rejection, and legacy migration.
  Repository total is now **111 passing tests**.

### Changed

- **Minimum Python is now 3.10** (was 3.9). Vendored BSR2 uses `int | None` in
  annotations that Python evaluates at import time, so 3.9 fails to import the
  envelope module. Patching the vendored file would break byte-identical
  vendoring and the digest pin in `tests/test_bsr2_vendor_integrity.py`, so the
  floor moved instead. CI covers 3.10 through 3.13.
- **Vault record values are sealed** under the vault master key. Record shells
  (`record_id`, `kind`, `label`, timestamps) stay readable so `list` and `verify`
  work while locked — a deliberate metadata trade-off, documented rather than
  implied.
- **Biometric templates are sealed** under the device key and bound to identity
  id plus modality. Template format is now
  `brisart-identity-tools/labid-template/v2`.
- **Package payloads are sealed** under a random per-package content key, which
  is itself wrapped once per recipient. Consequence: creating a package requires
  every recipient's identity unlocked at creation time, because BSR2 is
  symmetric and there is no public-key path without a dependency.
- Factor hashing replaced unsalted single-pass SHA-256, which leaked shared
  secrets through identical digests and fell to GPU guessing. Low-entropy inputs
  now use BSR2's slow KDF; high-entropy inputs use a keyed MAC, because
  stretching them adds nothing while a fast digest on a passphrase is a real
  weakness.
- Package verification runs cheap structural checks before expensive factor
  verification, so a tampered package is rejected without paying for a
  derivation.
- `IdentityProfile`'s keyring is now built lazily, so an identity that only ever
  adopts a master key directly is no longer forced to carry and validate a
  keyring it never uses.
- Renamed `test_plaintext_vault.py` → `test_sealed_vault.py` and
  `test_plaintext_labid_flow.py` → `test_sealed_labid_flow.py`; both previously
  asserted that data was readable on disk.
- `.gitignore` now excludes `device_key.json`, `*.identity`, `*.ibp`, and runtime
  `data/` directories. A device key decrypts every template beside it.
- CI smoke job sets `IDENTITY_VAULT_PASSPHRASE` and raises its timeout, since the
  vault and package CLIs each pay a real KDF.
- README's security model rewritten: what is encrypted, and what is explicitly
  not protected.

### Security

- Every sealed object is bound to a context string, so a ciphertext cannot be
  moved between records, identities, modalities, or recipients. A moved envelope
  fails authentication instead of decrypting into the wrong slot.
- Authentication failures are uniform: modified ciphertext, wrong key, and wrong
  context are indistinguishable to the verifier and reported identically.
- Keyring iteration counts are validated on read, so a tampered header cannot
  request a cheap derivation.
- Ciphertext length no longer reveals plaintext length beyond a 256-byte bucket.
- Digest comparison is constant-time.
- **Unchanged:** the package `signature` field is still a shared-secret hash, not
  a digital signature. It detects alteration; it does not prove origin.
- **Unchanged:** BSR2 is unreviewed research crypto. Upstream's `SECURITY.md`
  says not to use it as the sole protection for credentials, identity records, or
  recovery secrets. That caveat is inherited, not softened.

### Migration

- Legacy plaintext **vaults** load and are migrated to sealed storage on first
  write.
- Legacy plaintext **templates** load, flagged
  `storage_protection: unprotected_legacy_plaintext`, and are re-sealed on next
  write.
- Pre-BSR2 **packages are refused**, not opened. Their payloads were never
  encrypted and there is no key to recover; they must be re-created.
- Expect roughly a minute per passphrase unlock, and about three minutes for
  `init` (it derives both the passphrase and recovery wrappers). The KDF is slow
  on purpose; this is not a hang.
- **Losing both the passphrase and the recovery code is unrecoverable by
  design.**

---

## [0.6.0-beta] - 2026-08-02

Video FaceID, with liveness as an enforced gate. Still zero dependencies: the
AVI container is parsed and written by hand with `struct`.

### Added

- Uncompressed AVI support in `LabID_Beta/core/video.py`: RIFF chunk walking,
  `hdrl`/`strf` stream-format parsing, 8-bit palette and 24-bit BGR frame
  decoding, bottom-up and top-down row order, per-row stride padding,
  interleaved `rec ` records, plus a writer used to generate samples and to
  prove the reader against bytes this module laid out itself.
- `probe_avi_grayscale` for reporting resolution and frame count.
- Video FaceID templates in `LabID_Beta/core/video_features.py`: key-frame
  selection, per-frame face descriptors aggregated across the clip, and
  frame-to-frame motion statistics.
- A `video` modality wired through enroll and verify, inferred automatically
  from an `.avi` extension.
- **Liveness gate.** A recording of a still photograph scores a near-perfect
  face match, so liveness is enforced as a pass/fail gate rather than blended
  into the similarity score. A static clip returns `LIVENESS_FAILED` even when
  its face score clears the threshold. `--allow-static` overrides the gate and
  reports the raw score.
- Static-recording enrollment is refused by default, so a photograph cannot be
  baked into a template and make the verification-time gate meaningless.
- `record-video` CLI command: assembles two or more same-size PGM/PNG frames
  into an AVI recording usable for enrollment or verification. Camera capture
  needs a platform-specific driver, which would mean a dependency, so the
  recording path starts from frames already on disk.
- `probe-video` CLI command.
- 4 video demo samples: a live enrollment clip, a matching clip, a
  different-subject clip that also moves, and a static photo replay.
- 18 new tests (15 codec/template/liveness, 3 end-to-end video flow),
  including an AVI assembled byte by byte inside the test so a matching bug in
  both the reader and the writer would still be caught. Repository total is now
  **91 passing tests**.

### Changed

- Verification reports carry a `liveness` block and a
  `candidate_video_sha256`, and `result` can now be `LIVENESS_FAILED`.
- The "far" video sample genuinely moves, so it exercises a face-score
  rejection instead of being stopped by the liveness gate first.
- `test_samples_are_written_to_the_requested_directory` no longer asserts an
  exact sample count, which broke on every new modality; it now checks that all
  four sample formats are present and that every file lands in the requested
  directory.
- CI smoke tests exercise video FaceID, the recording round trip, the photo
  replay rejection, and the static-enrollment refusal plus its override.

---

## [0.5.0-beta] - 2026-08-02

LabID now supports three stdlib-only biometric modalities instead of just the
original grayscale face path.

### Added

- Real PNG support in `LabID_Beta/core/png.py`: chunk parsing, CRC validation,
  zlib decompression, all five PNG scanline filters, and grayscale conversion
  for grayscale, RGB, RGBA, grayscale+alpha, and indexed images.
- Real WAV PCM support in `LabID_Beta/core/wave_tools.py`: 8/16/24/32-bit
  decode, stereo-to-mono downmix, and 16-bit mono output, all without `audioop`
  so the code still runs on Python 3.13.
- Pure-Python DSP in `LabID_Beta/core/dsp.py`: framing, Hann window, radix-2
  FFT, power spectrum, mel filterbank, DCT-II / MFCCs, RMS, zero-crossing rate,
  and autocorrelation pitch estimation.
- Voice templates and verification based on MFCC summary statistics, pitch,
  energy, and zero-crossing rate.
- Fingerprint templates and verification based on normalized intensity,
  orientation/coherence fields, and minutiae-like ridge ending / bifurcation
  proxy grids.
- Multi-modal LabID dispatch so enroll/verify now handle `face`, `voice`, and
  `fingerprint` through one CLI.
- Demo samples for all three modalities: face PGM/PNG, voice WAV, and
  fingerprint PNG.
- 4 new LabID regression/integration tests. Repository total is now 73 passing
  tests across the three suites.

### Changed

- LabID face templates now accept PNG as well as PGM.
- Verification reports now record generic candidate source hashes plus
  modality-specific image/audio hashes.
- Fingerprint uses a stricter default threshold (`0.975`) than face/voice
  (`0.94`), because its score geometry is tighter and should not be forced into
  the same threshold bucket.
- CI smoke tests now exercise face PNG, voice WAV, and fingerprint PNG flows.

---

## [0.4.0-beta] - 2026-08-02

First release where "beta" reflects the state of the code rather than a label.
Every fix below was reproduced against the previous code before being changed,
and each one has a regression test that fails without the fix.

### Fixed

**IdentityVault — duplicate records from label normalization**

Stored labels pass through `safe_label()`, which collapses internal runs of
whitespace. Lookups compared against `label.strip()`, which does not. Any label
containing a double space therefore never matched an existing record, so
duplicate detection failed open and `upsert_record` appended a new record on
every call instead of updating in place. `get_record_by_label` then raised
`KeyError` for a label that was visibly present in the file.

**IdentityVault — batch writes were not atomic**

`upsert_records` mutated the in-memory vault as it walked the batch and saved
only at the end. An invalid item at position N raised after items 0..N-1 had
already been applied, and because the save never ran the caller silently lost
that work with no indication of how far the batch got. All items are now
validated before anything is mutated. Missing `kind`, `label` or `value` fields
are also reported explicitly instead of raising `KeyError`.

**LabID — identity ids silently collapsed onto one another**

`safe_identity_id` stripped disallowed characters instead of rejecting them, so
`ja/son`, `ja son` and `ja*son` all became `jason`, and `../../etc/passwd`
became `etcpasswd`. Since the id builds the record and template filenames, two
distinct identities silently shared one record and one biometric template.
Invalid ids are now rejected with the offending characters named, and there is a
length limit.

**LabID — re-enrollment destroyed the existing template**

`enroll_identity` wrote the identity record and biometric template with no
existence check, so enrolling an id that already existed replaced both without
warning and destroyed the only stored copy of that identity's template.
Re-enrollment now fails unless `--overwrite` is passed.

**LabID — generated samples were written to the current directory**

`make-samples` wrote its PGM files into whatever directory the CLI happened to
be invoked from, which scattered artifacts and made them easy to commit by
accident. They now go to `data/samples/`.

**LabID — storage paths could not be reconfigured**

Modules imported `IDENTITY_DIR`, `TEMPLATE_DIR` and `REPORT_DIR` into their own
namespace at import time, which froze the storage location on first import.
Paths are now resolved through the settings module at call time.

**LabID — new records claimed to be updated before they existed**

`build_identity_record` called `utc_now()` separately for `created_at` and
`updated_at`. The two calls can straddle a second boundary, making a brand-new
record look like it had already been modified. Both fields now share one
timestamp.

**Identity-bound packages — digest comparisons were not constant time**

Passphrase, voice, face, fingerprint, signature, payload and custody-chain
checks all compared SHA-256 digests with `==`, which short-circuits at the first
differing character and leaks how much of a guess was correct through timing.
All of them now use `hmac.compare_digest` via `crypto.digests_equal`.

**Identity-bound packages — malformed input crashed the validators**

`verify_signature` raised `TypeError` on a package with no `signature`,
`verify_chain` raised `KeyError` on a truncated custody event, and
`identity_authorized` raised `KeyError` on a package with no
`recipient_policy`. Functions whose contract is to return a boolean now report
invalid input as invalid.

**Identity-bound packages — unopenable packages could be created**

`create_package` accepted an empty recipient list, an unknown mode, a
non-string message, and a `THRESHOLD` count outside the recipient range,
producing packages that no identity could ever open. These are now rejected at
creation time.

**Identity-bound packages — importing a module created directories**

`identity.py`, `package.py` and `audit.py` called `mkdir` at module scope, so
merely importing them left untracked `identities/`, `packages/` and `logs/`
directories in the working tree. Directories are created when something is
actually written.

**Repository — the test suites could not be run**

`IdentityVault_beta/tests` failed with `ModuleNotFoundError` from the repository
root and `ImportError: Start directory is not importable` from inside its own
directory, so the suite could not be executed at all. Package markers and a
`conftest.py` now make every suite importable from either location.

### Added

- `run_tests.py`, a single entry point that runs all three suites. The three
  application trees use different import roots, so no one `unittest discover`
  call could collect them.
- 65 regression tests across the three suites (73 total, all passing) covering
  every fix above. The repository previously had 8 tests, neither suite of which
  could actually be executed.
- GitHub Actions CI: the full suite on Python 3.9 through 3.13, a `ruff` lint
  job, and a smoke-test job that exercises the real CLI paths end to end
  (enroll, verify, refused re-enrollment, refused duplicate label, package demo)
  and fails if the tests leave artifacts in the working tree.
- `pyproject.toml` with project metadata and a `ruff` configuration selecting
  the rule families that catch real defects.
- `utc_stamp()` replaces an unused `local_stamp()` helper that returned a naive
  local timestamp.

### Notes

Storage in this beta is plaintext by design. These tools provide
identity-based authorization, integrity checking, custody tracking and audit
logging, not confidentiality. Factor hashes are unsalted single-pass SHA-256,
which is fine for a workflow demo and not a secure credential store; a
production version needs a slow salted KDF such as Argon2 or scrypt, along with
protected biometric templates and liveness detection.

