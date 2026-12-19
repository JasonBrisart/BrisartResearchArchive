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
| [KI-004](#ki-004-integrity-checkpoints-have-observation-gaps-and-unkeyed-history-limitations) | Integrity checkpoints have observation gaps and unkeyed-history limitations | Low | Documented limitation |
| [KI-013](#ki-013-biometric-match-thresholds-are-calibrated-on-synthetic-data-only) | Biometric match thresholds are calibrated on synthetic data only | Medium | Open: needs real-device captures |
| [KI-014](#ki-014-desktop-interface-cannot-delete-a-vault-bundle) | Desktop interface cannot delete a Vault bundle | Low | Open: Official-only feature |
| [KI-015](#ki-015-vault-chunk-records-left-by-earlier-releases-are-not-found-automatically) | Vault chunk records left by earlier releases are not found automatically | Medium | Open |
| [KI-016](#ki-016-decrypted-output-files-are-written-with-default-permissions) | Decrypted output files are written with default permissions | Medium | Open |
| [KI-017](#ki-017-restoring-a-bundle-replaces-existing-files-without-asking) | Restoring a bundle replaces existing files without asking | Medium | Open |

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
- **Expected behavior:** Chunking stores large content as several sealed
  records plus a manifest. It does not promise unlimited-size or
  bounded-memory processing.
- **Actual behavior:** Path bundles are built as ZIP archives in memory and held
  there completely; from 1.10.6 no plaintext archive is written to temporary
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

## KI-004: Integrity checkpoints have observation gaps and unkeyed-history limitations

- **Reported date:** 2026-09-11
- **Severity:** Low as a documented design limitation; unsuitable for
  deployments requiring authenticated or immutable historical evidence
  without additional controls.
- **Environment:** Official only; LTS-2028 has no integrity checkpoints.
- **Component:** `common/integrity_ledger.py`,
  `tools/integrity_checkpoint.py`
- **Steps to Reproduce:**
  1. Record a checkpoint of a file.
  2. Change the file and restore its exact original bytes without recording
     an intermediate checkpoint.
  3. Record another checkpoint.
  4. Compare the retained observations.
- **Expected behavior:** Periodic checkpoints report observed file states.
  They do not report activity that occurred entirely between observations.
- **Actual behavior:** Exact before-and-after bytes produce matching
  fingerprints. A checkpoint taken during the changed state can retain that
  difference, but only if the ledger history is preserved. Ledger verification
  checks unkeyed hash-chain consistency; a full rewrite with recomputed hashes
  or valid-prefix truncation can remain internally consistent.
- **Tried / Ruled out:** `common/tests/test_integrity_ledger.py` contains tests
  for changes captured by a checkpoint and changes reverted entirely between
  checkpoints. These tests do not establish authenticated authorship,
  immutable storage, or continuous observation.
- **Next step:** Use independently protected ledger copies or trusted
  checkpoints where historical integrity matters. Increase checkpoint
  frequency only with the understanding that observation gaps remain.
  See [Integrity ledger](INTEGRITY_LEDGER.md).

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

## KI-016: Decrypted output files are written with default permissions

- **Reported date:** 2026-12-19
- **Severity:** Medium (confidentiality on a shared machine)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all
  platforms. Permissions matter on POSIX; on Windows the
  folder's ACLs apply.
- **Component:** `vault/store/vault_service.py` (`get_file`),
  `biometrics/engine/attachments.py` (`extract_attachment_to_file`),
  `biometrics/app.py` (`command_extract_attachment`),
  `vault/store/bulk_file_service.py` and `biometrics/engine/bulk_attachments.py`
  (`restore_paths`)
- **Steps to Reproduce:**
  1. With a umask of 022, store a file in the vault and run
     `python cli.py vault decrypt-file <id> out.txt`.
  2. Check the mode of `out.txt`.
- **Expected behavior:** A decrypted file is no more readable than the vault
  it came from (owner-only), or the documentation says it is not.
- **Actual behavior:** `out.txt` is `0o644`: readable by every local user.
  Restored bundle files are the same. The write is also not atomic, so an
  interruption can leave a partial file. Reproduced through
  `VaultService.get_file()` and `restore_paths()` on Official.
- **Tried / Ruled out:** Not a regression: decrypted output has always been
  written this way. The vault file, the keyrings, and (from this release) the
  identity records are owner-only.
- **Next step:** Decide whether decrypted output should be owner-only by
  default. Until then restore into a folder only you can read.

---

## KI-017: Restoring a bundle replaces existing files without asking

- **Reported date:** 2026-12-19
- **Severity:** Medium (data loss)
- **Environment:** LTS-2028 1.3.x, LTS-2028 1.4.x, and Official; all
  platforms. `vault restore-paths`, Biometrics bundle
  restore, and the desktop restore actions.
- **Component:** `vault/store/bulk_file_service.py`,
  `biometrics/engine/bulk_attachments.py` (`restore_paths`)
- **Steps to Reproduce:**
  1. Bundle a folder `src` holding `a.txt`.
  2. In the output folder, create `src/a.txt` with different content.
  3. Restore the bundle into that output folder.
- **Expected behavior:** An existing file is not replaced without the user
  agreeing, or the restore refuses a folder that is not empty.
- **Actual behavior:** `zipfile.extractall()` replaces `src/a.txt` with the
  bundled copy and reports success. Reproduced through `restore_paths()` on
  Official.
- **Tried / Ruled out:** Entry names that climb out of the output folder are
  already neutralised by `zipfile`; this is about files inside it.
- **Next step:** Refuse, or rename, a name that already exists. Until then
  restore into an empty folder.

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
the full report is in [CHANGELOG.md](CHANGELOG.md). Until 1.10.6 this file ended
after "Use this template for new entries:", with neither the template nor
this section, although both were referred to; the list below is rebuilt from
the changelog.

| ID | Issue | Resolution |
| --- | --- | --- |
| KI-005 | Existing-record metadata changes can break payload authentication | Fixed in 1.10.6 (`LTS-2028-1.3-COR-17`). An update stores the supplied label and kind with the new payload; a JSON update over a file record also drops the file's plaintext name, size, and SHA-256. A record an earlier release left unreadable is not repaired. |
| KI-006 | Bulk chunk size was never validated | Fixed in 1.10.3 (`LTS-2028-COR-10`). |
| KI-007 | Biometrics GUI can hide legitimate attachment names | Fixed in 1.10.6 (`LTS-2028-1.3-COR-18`). The list hides `<bundle>.chunkN` only when `<bundle>.manifest` exists (`visible_attachment_names()` in `biometrics/engine/bulk_attachments.py`). |
| KI-011 | Deleting or replacing a Vault bulk bundle leaves its old chunk records behind | Fixed in 1.10.6 (`LTS-2028-1.3-COR-19`). A replacement removes the previous bundle's chunks after the new bundle is stored, and `vault delete <manifest id>` deletes the chunks and then the manifest. Chunks left by earlier releases: KI-015. No desktop delete: KI-014. |
| KI-012 | Replacing a Biometrics bulk attachment with a smaller one leaves stale chunks behind | Fixed in 1.10.6 (`LTS-2028-1.3-COR-20`). Attaching under an existing name removes every `<name>.chunkN` the new manifest does not list, and removing a bundle removes every `<name>.chunkN`, including those left by earlier releases. |
| KI-008 to KI-010 | Keyring KDF not memory-hard; v2 envelope not nonce-misuse resistant; randomness without BSR2 Alpha 4 hardening | Not present since 1.10.0, which takes its encryption from BSR2 Alpha 4 (`LTS-2028-SEC-4` to `LTS-2028-SEC-6`); they remain open in LTS-2028 1.3.x. |
