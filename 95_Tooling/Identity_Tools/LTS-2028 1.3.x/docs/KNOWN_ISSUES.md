# Known Issues

This file tracks open issues in BrisartIdentityTools: defects, and limitations
that still have a next step. Each entry uses the same bug-report template,
modeled on GitHub Issues and Jira, so severity, scope, and next steps are easy
to compare.

Limits of the design itself are not tracked here: BSR2 being unreviewed,
metadata that stays readable while a store is locked, a leaked master key that
can't be taken back, and similar. They are listed, each with what you can do
about it, in
[What these tools do not protect against](BSR2_INTEGRATION.md#what-these-tools-do-not-protect-against).

Fixed issues move to **Resolved** at the bottom of this file, so the open list
shows only what is still outstanding.

---

## Open issues at a glance

| ID | Issue | Severity | Status |
| --- | --- | --- | --- |
| [KI-001](#ki-001-video-liveness-threshold-is-uncalibrated-against-real-camera-hardware) | Video liveness threshold is uncalibrated against real camera hardware | Medium | Open: needs real-camera samples |
| [KI-003](#ki-003-bulk-processing-is-constrained-by-throughput-memory-and-temporary-storage) | Bulk processing is constrained by throughput, memory, and temporary storage | Low | Documented limitation |
| [KI-008](#ki-008-keyring-passphrase-kdf-is-not-memory-hard) | Keyring passphrase KDF is not memory-hard | Medium | Won't fix in 1.3.x; fixed in 1.4.x |
| [KI-009](#ki-009-legacy-v2-envelope-is-not-nonce-misuse-resistant) | Legacy v2 envelope is not nonce-misuse resistant | Low | Won't fix in 1.3.x; fixed in 1.4.x |
| [KI-010](#ki-010-vendored-randomness-lacks-bsr2-alpha-4-hardening) | Vendored randomness lacks BSR2 Alpha 4 hardening | Low | Won't fix in 1.3.x; fixed in 1.4.x |
| [KI-013](#ki-013-biometric-match-thresholds-are-calibrated-on-synthetic-data-only) | Biometric match thresholds are calibrated on synthetic data only | Medium | Open: needs real-device captures |
| [KI-014](#ki-014-desktop-interface-cannot-delete-a-vault-bundle) | Desktop interface cannot delete a Vault bundle | Low | Open: Official-only feature |
| [KI-015](#ki-015-vault-chunk-records-left-by-earlier-releases-are-not-found-automatically) | Vault chunk records left by earlier releases are not found automatically | Medium | Open |
| [KI-018](#ki-018-decrypting-a-single-file-replaces-an-existing-output-file) | Decrypting a single file replaces an existing output file | Low | Open |
| [KI-019](#ki-019-voice-matching-leans-on-pitch-after-the-noise-hardening) | Voice matching leans on pitch after the noise hardening | Medium | Open: needs real-device captures |
| [KI-020](#ki-020-owner-only-file-modes-do-not-apply-on-windows-or-to-files-written-earlier) | Owner-only file modes do not apply on Windows or to files written earlier | Medium | Open |

Resolved issues are listed at the end of this file.

To report a new problem, use the [template](#template) and paste the output
of `python tools/envinfo.py` into its **Environment** field. Security problems
are reported privately instead; see [SECURITY.md](SECURITY.md).

---

## KI-001: Video liveness threshold is uncalibrated against real camera hardware

- **Reported date:** 2026-09-03
- **Severity:** Medium
- **Environment:** All platforms; affects the `video` biometric modality only.
- **Component:** `biometrics/features/liveness.py`,
  `biometrics/engine/enrollment.py`, `biometrics/engine/verification.py`
- **Steps to Reproduce:**
  1. Enroll or verify a `video` modality probe recorded from a real camera
     rather than the project's synthetic sample generator.
  2. Observe the `motion_energy` value reported in the liveness result.
- **Expected behavior:** `DEFAULT_LIVENESS_THRESHOLD` (0.75) should reliably
  separate a genuinely static clip from a live capture across real hardware,
  lighting, and sensor noise conditions.
- **Actual behavior:** The threshold has only been validated against this
  project's own synthetic sample generator
  (`biometrics/samples/sample_generator.py`), which is a much cleaner signal
  than a real camera. It is unknown whether 0.75 produces false rejections
  (genuine live captures with low sensor noise) or false acceptances (a wobbled
  photo) on real hardware.
- **Tried / Ruled out:** The gate itself (motion-presence detection via
  mean absolute frame-to-frame pixel difference, plus a coherent-motion check
  that ignores sensor noise and uniform brightness changes) is unit-tested and
  correct against hand-built static, noisy-still, flickering, and moving frame
  sequences — see
  `biometrics/tests/test_liveness.py`. The gap is calibration data, not logic.
  `COHERENT_MOTION_THRESHOLD` (0.005) is equally uncalibrated against real
  cameras.
- **Next step:** Collect real-camera liveness samples (live captures vs.
  static photo replays) across a few devices, measure `motion_energy` on
  each, and re-tune `DEFAULT_LIVENESS_THRESHOLD` (or make it configurable
  per deployment) once real data exists.

---

## KI-003: Bulk processing is constrained by throughput, memory, and temporary storage

- **Reported date:** 2026-08-25
- **Severity:** Low for the documented performance limitation; deployment
  impact depends on bundle size and available resources.
- **Environment:** All platforms; Vault bulk bundles and Biometrics bulk
  attachments.
- **Component:** `vault/store/bulk_file_service.py`,
  `biometrics/engine/bulk_attachments.py`
- **Steps to Reproduce:**
  1. Select a representative file or directory tree.
  2. Run `encrypt-paths` or `attach-paths`.
  3. Observe elapsed processing, memory use, temporary storage, and skipped
     files.
  4. Restore the resulting bundle and observe the same resource requirements.
- **Expected behavior:** Chunking permits multiple envelopes to represent
  content larger than the single-envelope payload limit. It does not promise
  unlimited-size or bounded-memory processing.
- **Actual behavior:** Path bundles are built as ZIP archives in memory and held
  there completely; from 1.3.15 no plaintext archive is written to temporary
  storage (earlier releases wrote one, `LTS-2028-1.3-SEC-8`). Restore
  reassembles complete content in memory before extraction. Earlier development documentation reports small
  sample rates around 1.4 KB/s, but those measurements are not guaranteed
  sustained throughput on another machine. Large operations can exhaust
  memory or disk space, and unreadable source files can be skipped.
- **Tried / Ruled out:** Regression tests exist for file and bundle round trips
  in `vault/tests/test_bulk_file_service.py`,
  `vault/tests/test_file_records.py`,
  `biometrics/tests/test_bulk_attachments.py`, and
  `biometrics/tests/test_attachments.py`. Their presence does not establish
  full-drive backup correctness, unlimited-size processing, or crash recovery.
- **Next step:** Measure representative deployment data and document resource
  requirements. A bounded-memory implementation would require an explicit
  streaming redesign. Keep independent backups until restore results have
  been checked. See [file and bundle encryption](FILE_AND_BUNDLE_ENCRYPTION.md).

---

## KI-008: Keyring passphrase KDF is not memory-hard

- **Reported date:** 2026-11-08
- **Severity:** Medium
- **Environment:** All platforms; every LTS-2028 1.3.x keyring (Vault and
  Biometrics).
- **Component:** `crypto/keyring.py`; vendored
  `vendor/brisart_security_primitives.py` (`derive_password_key`)
- **Steps to Reproduce:**
  1. Create a keyring with `Keyring.create(passphrase)`.
  2. Inspect the stored passphrase wrapper: it is derived with BSR2's legacy
     iterated-sponge KDF at 10,000 iterations (`KDF_ITERATIONS`).
- **Expected behavior:** A stolen keyring file should be expensive to attack
  by passphrase guessing on parallel or custom hardware.
- **Actual behavior:** The legacy KDF costs time but no significant memory.
  BSR2's own design documentation lists its lack of
  memory-hardness as a known limitation, which is why BSR2 Alpha 4
  (0.4.0-alpha) added BSR2-MHF-1. Offline guessing against a copied 1.3.x
  keyring is therefore cheaper than against a BSR2-MHF-1 keyring.
- **Tried / Ruled out:** Raising the iteration count (up to
  `MAXIMUM_KDF_ITERATIONS`, 1,000,000) increases cost linearly but does not
  make the KDF memory-hard. A memory-hard KDF would change the stored keyring
  format, which the 1.3.x contract rules out.
- **Next step:** Not fixable within LTS-2028 1.3.x. LTS-2028 1.4.x re-wraps
  keyrings with BSR2-MHF-1 when the operator migrates (1.4.0,
  `LTS-2028-SEC-4`). Until then, use a long
  passphrase and keep keyring files off shared or untrusted storage.

---

## KI-009: Legacy v2 envelope is not nonce-misuse resistant

- **Reported date:** 2026-11-08
- **Severity:** Low
- **Environment:** All platforms; every payload 1.3.x seals (vault records
  and files, biometric templates and attachments, package payloads and key
  slots, keyring wrappers).
- **Component:** `crypto/envelope.py`; vendored
  `vendor/brisart_security_envelope.py`, `vendor/brisart_security_drbg.py`
- **Steps to Reproduce:**
  1. Not reproducible by normal use. The condition requires both the
     operating system's entropy source to repeat its output and the DRBG state
     to be replayed (for example, a VM snapshot restored with a broken entropy
     source).
- **Expected behavior:** Two different messages sealed under the same key
  should never share a keystream, even if randomness fails.
- **Actual behavior:** The v2 envelope (`BSR2-ARX-SPONGE-ETM`) mixes DRBG
  output with fresh OS entropy for its salt and nonce, which covers a DRBG
  restart alone. If both are replayed, two messages can be sealed under the
  same keystream. BSR2 Alpha 4 (0.4.0-alpha) closed this for its v3
  formats and records it as unchanged for the v2 envelope.
- **Tried / Ruled out:** Already reduced by the OS-entropy mixing; the
  remaining case needs two simultaneous failures. Replacing the envelope is a
  stored-format change, which the 1.3.x contract rules out.
- **Next step:** Not fixable within LTS-2028 1.3.x. LTS-2028 1.4.x seals new
  and migrated data in sealed format v3 (`BSR2-S64-SIV`), which is nonce-misuse
  resistant (1.4.0, `LTS-2028-SEC-5`).

---

## KI-010: Vendored randomness lacks BSR2 Alpha 4 hardening

- **Reported date:** 2026-11-08
- **Severity:** Low
- **Environment:** All platforms; affects code that forks a process, or
  copies or pickles a generator, while a DRBG is in use.
- **Component:** `crypto/rng.py`; vendored `vendor/brisart_security_drbg.py`,
  `vendor/brisart_security_entropy.py`
- **Steps to Reproduce:**
  1. Compare the vendored BSR2 Alpha 3 (0.3.0-alpha) `brisart_security_drbg.py`
     and `brisart_security_entropy.py` with `97_Encryption/Official`.
- **Expected behavior:** A DRBG copied into a forked child, or duplicated by
  `copy` or `pickle`, should refuse to produce output, and the entropy source
  should reject a constant sample.
- **Actual behavior:** The vendored BSR2 Alpha 3 copies have none of the
  hardening added in BSR2 Alpha 4 (0.4.0-alpha): no fork detection, no
  refusal of `copy`, `deepcopy`, or `pickle`, and no constant-sample
  rejection. A duplicated generator state would repeat its output.
- **Tried / Ruled out:** No 1.3.x application code outside the tests forks a
  process or uses `multiprocessing` or `subprocess`, so the shipped tools do
  not reach the fork case. Code that embeds 1.3.x modules can.
- **Next step:** Not fixable within LTS-2028 1.3.x without changing the
  byte-pinned vendor files. LTS-2028 1.4.x takes its randomness from BSR2
  Alpha 4, which has this hardening (1.4.0, `LTS-2028-SEC-6`).

---

## KI-013: Biometric match thresholds are calibrated on synthetic data only

- **Reported date:** 2026-11-26
- **Severity:** Medium
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all platforms.
  The `voice`, `fingerprint`, and `video` biometric modalities.
- **Component:** `biometrics/features/voice_features.py`,
  `biometrics/features/fingerprint_features.py`,
  `biometrics/features/video_features.py`, `biometrics/engine/modalities.py`
- **Steps to Reproduce:**
  1. Enroll a person with real device captures: a microphone recording, a
     fingerprint scanner image, and a camera clip.
  2. Verify the same person on a different day, then verify other people against
     that enrollment, and record the scores `verify_modality()` returns.
  3. Compare the rates at which the right person is rejected and the wrong
     person is accepted with the intended operating point.
- **Expected behavior:** The default thresholds (voice 0.85, fingerprint 0.80,
  video 0.75) give a low false-acceptance rate and an acceptable
  false-rejection rate on the capture devices actually in use.
- **Actual behavior:** Unknown. The score mappings (`DISTANCE_SCALE` in the
  voice and video modules, `SCORE_POWER` in the fingerprint module) were set so
  that each default threshold sits at about a 1% impostor-acceptance rate on
  synthetic development data: generated voices, ridge patterns, and drawn
  faces. Those constants were checked on a separate set of synthetic subjects
  during development, which is not part of the release. The figures do not
  transfer to real people or devices. Known weaknesses of the current design:
  the voice template is a single averaged vector, so different spoken content,
  very short recordings, and a different microphone move it; the fingerprint
  template stores ridge flow only and has no minutiae, so it separates fingers
  by overall pattern; the video template is an appearance image, not a face
  model, and needs consistent framing.
- **Tried / Ruled out:** The extractors and matchers are covered by
  deterministic tests (`test_voice_features.py`, `test_fingerprint_features.py`,
  `test_video_features.py`). They show the code behaves as designed on
  generated inputs. They say nothing about real-world error rates.
- **Next step:** Collect real captures from the capture devices in use, from
  several people over several sessions. Re-derive `DISTANCE_SCALE` and
  `SCORE_POWER` from them, then set the thresholds in
  `biometrics/engine/modalities.py`. Until then treat biometric verification as
  a convenience check, not as strong authentication.

---

## KI-014: Desktop interface cannot delete a Vault bundle

- **Reported date:** 2026-12-19
- **Severity:** Low (usability; data retention depends on the user finding the
  command line)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all
  platforms. Desktop interface only.
- **Component:** `gui/tabs/tab_vault.py`
- **Steps to Reproduce:**
  1. Encrypt a file or folder from the Files sub-tab of the Vault tab.
  2. Look for a way to delete the bundle from the desktop interface.
- **Expected behavior:** A bundle stored from the desktop interface can be
  deleted from it, with its chunk records.
- **Actual behavior:** The Files sub-tab has no delete action, and the Delete
  button of the Records sub-tab works only on the records that sub-tab lists,
  which do not include file, bundle-manifest, or bundle-chunk records.
- **Tried / Ruled out:** Read from `gui/tabs/tab_vault.py`; not clicked
  through on a real display. Split out of KI-011, whose retention fault is
  fixed in LTS-2028 1.3.15, LTS-2028 1.4.6, and Official 1.10.6.
- **Next step:** A delete action on the Files sub-tab is a new feature, so it
  belongs in Official only; LTS-2028 takes no new features. Until then run
  `python cli.py vault delete <manifest id>`, which deletes the bundle and its
  chunk records.

---

## KI-015: Vault chunk records left by earlier releases are not found automatically

- **Reported date:** 2026-12-19
- **Severity:** Medium (data retention)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all
  platforms. Vaults in which a bundle was replaced or deleted
  by a release before LTS-2028 1.3.15, LTS-2028 1.4.6, and Official 1.10.6.
- **Component:** `vault/store/bulk_file_service.py`
- **Steps to Reproduce:**
  1. With an earlier release, replace a bundle with a smaller one, or delete a
     bundle's manifest with `vault delete`.
  2. Update to this release and run `python cli.py vault list`.
- **Expected behavior:** Chunk records that no manifest lists are found and
  can be removed in one step.
- **Actual behavior:** They are still listed as `[bundle-chunk]` records.
  `delete_bundle()` and a replacement remove only the chunks the current
  manifest lists, and a manifest that was replaced or deleted no longer lists
  the old ones. Each is still sealed under the master key.
- **Tried / Ruled out:** Follows from the fix for KI-011, which uses the
  manifest as the only record of which chunks belong to a bundle; not
  reproduced on a real vault. Finding orphans needs every manifest in the vault
  opened, which needs the passphrase.
- **Next step:** A sweep that opens every manifest and lists the chunk records
  none of them names. Until then delete them by id: each is labelled
  `<bundle label> (part N)`.

---

## KI-018: Decrypting a single file replaces an existing output file

- **Reported date:** 2026-12-25
- **Severity:** Low (data loss when the wrong output name is chosen)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all platforms. `vault decrypt-file`, the
  Biometrics `extract-attachment` command, and the desktop decrypt and
  extract actions for single files.
- **Component:** `vault/store/vault_service.py` (`get_file`),
  `biometrics/engine/attachments.py` (`extract_attachment_to_file`),
  `biometrics/app.py` (`command_extract_attachment`)
- **Steps to Reproduce:**
  1. Store a file in the vault.
  2. Create `out.txt` with other content.
  3. Run `python cli.py vault decrypt-file <id> out.txt`.
- **Expected behavior:** An existing file is not replaced without the user
  agreeing, as a bundle restore now refuses (`LTS-2028-1.3-COR-22`).
- **Actual behavior:** `out.txt` is replaced atomically by the decrypted file.
  The desktop save dialog asks the operating system's own overwrite question;
  the two command lines do not ask.
- **Tried / Ruled out:** Found while moving these writes to
  `atomic_write_bytes()` for `LTS-2028-1.3-SEC-9`. Replacing a named output is how
  copy commands behave, so it was left as it was rather than changed without
  a decision.
- **Next step:** Decide between refusing an existing output and adding an
  explicit overwrite option; the option would be a new feature and belongs in
  Official. Until then check the output name before decrypting.

---

## KI-019: Voice matching leans on pitch after the noise hardening

- **Reported date:** 2026-12-25
- **Severity:** Medium (false acceptance between similar voices)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all platforms. Voice modality.
- **Component:** `biometrics/features/voice_features.py`
- **Steps to Reproduce:**
  1. Generate synthetic voices for seeds `dara` and `hana` (both 108 Hz).
  2. Enrol one and verify the other with broadband noise added.
- **Expected behavior:** Two different speakers are rejected.
- **Actual behavior:** On the 10-speaker synthetic benchmark recorded in the
  changelog, about 10% of impostor attempts are accepted at the default 0.85
  threshold, all of them voices whose pitch is within a few hertz of the
  enrolled one. The 15 dB per-frame dynamic range that keeps a noisy and a
  clean recording of one speaker together also removes weak spectral detail
  that separates speakers, so pitch carries more of the decision.
- **Tried / Ruled out:** A long-term average spectrum instead of averaged
  per-frame cepstra, and wider dynamic ranges (20 and 30 dB), gave a higher
  equal-error rate on the same benchmark. The synthetic voices share one
  harmonic recipe, so they understate how much timbre separates real
  speakers. Related to KI-013.
- **Next step:** Re-measure on real recordings from the capture device and
  revisit the dynamic range and `DISTANCE_SCALE` with that data.

---

## KI-020: Owner-only file modes do not apply on Windows or to files written earlier

- **Reported date:** 2026-12-25
- **Severity:** Medium (confidentiality on a shared machine)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official. Windows for the first part; all platforms for the
  second.
- **Component:** `common/atomic_io.py`, `common/bundle_extract.py`
- **Steps to Reproduce:**
  1. On Windows, restore a bundle into a folder other users can read.
  2. On POSIX, look at the mode of an audit entry or package file written by
     an earlier release.
- **Expected behavior:** Decrypted and sensitive files are readable only by
  their owner, wherever they were written.
- **Actual behavior:** On Windows, POSIX modes are not applied and files take
  the ACLs of the folder they are written into. On every platform, files
  written before `LTS-2028-1.3-SEC-9` to `LTS-2028-1.3-SEC-13` keep the mode they were written
  with; only new writes are owner-only. `warn_if_permissive()` covers vault
  files and keyrings only.
- **Tried / Ruled out:** Setting Windows ACLs needs Win32 security calls that
  the standard library does not expose; not attempted.
- **Next step:** Document folder choice on Windows in the user guide, and
  decide whether loading a package or listing audit entries should warn about
  wider modes. Until then restore into a folder only you can read, and run
  `chmod 600` on older audit, report, and package files.

---

## Template

Use this template for new entries:

```markdown
## KI-NNN: Short title

- **Reported date:** YYYY-MM-DD
- **Severity:** Low | Medium | High | Critical
- **Environment:** Line(s) and platform(s); paste `python tools/envinfo.py`.
- **Component:** `path/to/module.py`
- **Steps to Reproduce:**
  1. ...
- **Expected behavior:** ...
- **Actual behavior:** ...
- **Tried / Ruled out:** ...
- **Next step:** ...
```

---

## Resolved

Entries that were fixed. Each names the release and the changelog identifier;
the full report is in [CHANGELOG.md](CHANGELOG.md). Until 1.3.15 this file ended
after "Use this template for new entries:", with neither the template nor
this section, although both were referred to; the list below is rebuilt from
the changelog.

| ID | Issue | Resolution |
| --- | --- | --- |
| KI-005 | Existing-record metadata changes can break payload authentication | Fixed in 1.3.15 (`LTS-2028-1.3-COR-17`). An update stores the supplied label and kind with the new payload; a JSON update over a file record also drops the file's plaintext name, size, and SHA-256. A record an earlier release left unreadable is not repaired. |
| KI-006 | Bulk chunk size was never validated | Fixed in 1.3.13 (`LTS-2028-COR-10`). |
| KI-007 | Biometrics GUI can hide legitimate attachment names | Fixed in 1.3.15 (`LTS-2028-1.3-COR-18`). The list hides `<bundle>.chunkN` only when `<bundle>.manifest` exists (`visible_attachment_names()` in `biometrics/engine/bulk_attachments.py`). |
| KI-011 | Deleting or replacing a Vault bulk bundle leaves its old chunk records behind | Fixed in 1.3.15 (`LTS-2028-1.3-COR-19`). A replacement removes the previous bundle's chunks after the new bundle is stored, and `vault delete <manifest id>` deletes the chunks and then the manifest. Chunks left by earlier releases: KI-015. No desktop delete: KI-014. |
| KI-012 | Replacing a Biometrics bulk attachment with a smaller one leaves stale chunks behind | Fixed in 1.3.15 (`LTS-2028-1.3-COR-20`). Attaching under an existing name removes every `<name>.chunkN` the new manifest does not list, and removing a bundle removes every `<name>.chunkN`, including those left by earlier releases. |
| KI-016 | Decrypted output files are written with default permissions | Fixed in 1.3.17 (`LTS-2028-1.3-SEC-9`, `LTS-2028-1.3-SEC-10`). Decrypted files are written atomically and owner-only, and restored bundle files are created exclusively and owner-only. Windows and files written earlier: KI-020. |
| KI-017 | Restoring a bundle replaces existing files without asking | Fixed in 1.3.17 (`LTS-2028-1.3-COR-22`). A restore that would replace any existing file is refused before anything is written. Single-file decrypts: KI-018. |
