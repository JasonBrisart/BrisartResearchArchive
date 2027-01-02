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
| [KI-018](#ki-018-decrypting-a-single-file-replaces-an-existing-output-file) | Decrypting a single file replaces an existing output file | Low | Open |
| [KI-019](#ki-019-voice-matching-leans-on-pitch-after-the-noise-hardening) | Voice matching leans on pitch after the noise hardening | Medium | Open: needs real-device captures |
| [KI-020](#ki-020-owner-only-file-modes-do-not-apply-on-windows-or-to-files-written-earlier) | Owner-only file modes do not apply on Windows or to files written earlier | Medium | Open |
| [KI-021](#ki-021-camera-modalities-have-only-a-heuristic-screen-against-presentation-attacks) | Camera modalities have only a heuristic screen against presentation attacks | High | Open: Official only; needs capture-device support |
| [KI-022](#ki-022-face-matching-needs-a-cropped-aligned-front-facing-face) | Face matching needs a cropped, aligned, front-facing face | Medium | Open: Official only |
| [KI-023](#ki-023-identities-with-a-template-of-a-newer-modality-cannot-be-opened-by-older-releases) | Identities with a template of a newer modality cannot be opened by older releases | Medium | Open: needs a decision for LTS-2028 |
| [KI-024](#ki-024-signature-keystroke-dna-saliva-and-breath-trust-their-input-files) | Signature, keystroke, DNA, saliva and breath trust their input files | High | Open: Official only; needs capture-device support |
| [KI-025](#ki-025-saliva-and-breath-identification-are-unproven-and-breath-is-the-weakest-modality) | Saliva and breath identification are unproven, and breath is the weakest modality | Medium | Open: needs real samples |
| [KI-026](#ki-026-dna-matching-counts-agreeing-loci-and-ignores-how-common-a-profile-is) | DNA matching counts agreeing loci and ignores how common a profile is | Medium | Open: Official only |
| [KI-027](#ki-027-periocular-is-the-least-accurate-camera-modality) | Periocular is the least accurate camera modality | Medium | Partly fixed in Official 1.19.0; needs real captures |
| [KI-028](#ki-028-combined-score-weights-are-not-fitted-to-data-and-assume-independent-modalities) | Combined-score weights are not fitted to data and assume independent modalities | Medium | Partly fixed in Official 1.14.0; needs real captures |
| [KI-029](#ki-029-desktop-enrolment-takes-one-capture-per-modality-and-cannot-override-the-capture-checks) | Desktop enrolment takes one capture per modality and cannot override the capture checks | Low | Open: Official only |
| [KI-030](#ki-030-calibrated-fusion-assumes-normal-score-models-and-the-shipped-workflow-fits-them-on-synthetic-people) | Calibrated fusion assumes normal score models, and the shipped workflow fits them on synthetic people | Medium | Open: Official only; needs real captures |
| [KI-031](#ki-031-clearance-levels-and-calibrated-fusion-are-command-line-only) | Clearance levels and calibrated fusion are command-line only | Low | Open: Official only |
| [KI-032](#ki-032-fingerprint-matching-drops-for-some-fingers-turned-more-than-about-5-degrees) | Fingerprint matching drops for some fingers turned more than about 5 degrees | Medium | Partly fixed in Official 1.16.0 |
| [KI-034](#ki-034-the-desktop-does-not-refuse-replayed-probes) | The desktop does not refuse replayed probes | Medium | Open: Official only |
| [KI-035](#ki-035-heic-webp-and-some-tiff-photos-are-not-read) | HEIC, WebP and some TIFF photos are not read | Low | Open: Official only |
| [KI-036](#ki-036-cameras-and-scanners-were-not-tested-on-physical-devices) | Cameras and scanners were not tested on physical devices | Medium | Open: Official only |
| [KI-037](#ki-037-the-desktop-has-no-camera-photo-import-or-badge-controls) | The desktop has no camera, photo import or badge controls | Low | Open: Official only |
| [KI-038](#ki-038-knuckle-and-ecg-were-tuned-on-synthetic-data-only) | Knuckle and ECG were tuned on synthetic data only | Medium | Open: Official only; needs real captures |
| [KI-039](#ki-039-a-lab-connector-runs-inside-identity-tools-and-identical-frames-are-refused) | A lab connector runs inside Identity Tools, and identical frames are refused | Medium | Open: Official only |
| [KI-040](#ki-040-device-discovery-is-not-authenticated) | Device discovery is not authenticated | Medium | Open: Official only |
| [KI-041](#ki-041-the-hardware-tab-was-not-run-on-a-display) | The Hardware tab was not run on a display | Low | Open: Official only |
| [KI-042](#ki-042-built-in-camera-access-was-not-run-on-a-physical-camera) | Built-in camera access was not run on a physical camera | Medium | Open: Official only |
| [KI-043](#ki-043-live-view-has-no-face-finder-and-was-not-run-on-a-display) | Live View has no face finder and was not run on a display | Medium | Open: Official only |
| [KI-044](#ki-044-automatic-profile-grouping-is-calibrated-on-synthetic-people-only) | Automatic profile grouping is calibrated on synthetic people only | Medium | Open: Official only |
| [KI-049](#ki-049-brvid003-does-not-import-other-video-files-and-large-frames-are-slow-in-pure-python) | BRVID003 does not import other video files, and large frames are slow in pure Python | Medium | Open: Official only |
| [KI-053](#ki-053-live-view-finds-faces-by-skin-colour) | Live View finds faces by skin colour | Medium | Open: Official only |
| [KI-054](#ki-054-the-thirty-experimental-readers-are-tuned-on-synthetic-people-only-and-eye-movement-does-not-separate-them) | The thirty experimental readers are tuned on synthetic people only, and eye movement does not separate them | Medium | Open: Official only; needs real captures |
| [KI-055](#ki-055-the-replay-check-catches-a-stored-capture-and-slightly-altered-copies-only) | The replay check catches a stored capture and slightly altered copies only | Medium | Open: Official only |
| [KI-056](#ki-056-the-spoof-trials-use-synthetic-people-and-synthetic-attacks-only) | The spoof trials use synthetic people and synthetic attacks only | Medium | Open: Official only |
| [KI-057](#ki-057-the-attack-screen-misses-faint-patterns-and-covers-eight-modalities-only) | The attack screen misses faint patterns and covers eight modalities only | Medium | Open: Official only |
| [KI-058](#ki-058-a-profiles-pictures-live-inside-its-record-file) | A profile's pictures live inside its record file | Medium | Open: Official only |
| [KI-059](#ki-059-camera-pictures-from-before-1550-are-not-in-exact-capture-order) | Camera pictures from before 1.55.0 are not in exact capture order | Low | Open: Official only |
| [KI-060](#ki-060-the-hand-finder-has-only-ever-seen-drawn-hands) | The hand finder has only ever seen drawn hands | High | Open: Official only |
| [KI-061](#ki-061-a-palm-print-is-cut-from-whichever-side-of-the-hand-faces-the-camera) | A palm print is cut from whichever side of the hand faces the camera | Medium | Open: Official only |
| [KI-062](#ki-062-palm-prints-read-from-the-camera-were-compared-only-with-each-other) | Palm prints read from the camera were compared only with each other | Medium | Open: Official only |
| [KI-063](#ki-063-the-appearance-readings-have-only-ever-seen-drawn-heads) | The appearance readings have only ever seen drawn heads | High | Open: Official only |
| [KI-064](#ki-064-the-weight-guess-is-a-statement-about-people-in-general-until-profiles-teach-it-otherwise) | The weight guess is a statement about people in general until profiles teach it otherwise | High | Open: Official only |
| [KI-065](#ki-065-height-needs-a-calibrated-camera-a-standing-person-facing-it-and-enough-pixels-between-the-eyes) | Height needs a calibrated camera, a standing person facing it, and enough pixels between the eyes | Medium | Open: Official only |
| [KI-066](#ki-066-the-face-detector-has-only-ever-seen-drawn-faces-and-reports-a-wrong-box-on-some-faces-it-misses) | The face detector has only ever seen drawn faces, and reports a wrong box on some faces it misses | High | Open: Official only |
| [KI-067](#ki-067-the-overlay-has-only-been-drawn-in-previews-and-tested-for-geometry) | The overlay has only been drawn in previews and tested for geometry | Low | Open: Official only |
| [KI-068](#ki-068-the-typing-profile-has-only-been-tried-on-simulated-typists) | The typing profile has only been tried on simulated typists | High | Open: Official only |
| [KI-051](#ki-051-eye-iris-and-ear-boxes-are-placed-by-face-proportions-and-iris-rarely-reads-from-a-webcam) | Eye, iris and ear boxes are placed by face proportions, and iris rarely reads from a webcam | Medium | Open: Official only |
| [KI-052](#ki-052-camera-resolution-and-frame-rate-choices-were-not-run-on-physical-cameras) | Camera resolution and frame-rate choices were not run on physical cameras | Medium | Open: Official only |
| [KI-050](#ki-050-automatic-profiles-and-live-strengthening-were-not-run-on-a-real-camera) | Automatic profiles and live strengthening were not run on a real camera | Medium | Open: Official only |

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
  The `voice`, `fingerprint`, and `video` biometric modalities; in
  Official 1.11.0 and later also `iris` and `face`; in Official 1.12.0 and
  later also `ear`, `palmprint`, `hand_geometry`, `gait`, `signature`,
  `keystroke`, `dna`, `saliva` and `breath`; in Official 1.13.0 and later
  also `periocular`, `finger_vein` and `palm_vein`, and the capture-quality
  and presentation-attack thresholds.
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
  video 0.75; in Official also iris 0.72 and face 0.93, and from 1.12.0 on
  the thresholds listed in `biometrics/engine/modalities.py`) give a low
  false-acceptance rate and an acceptable false-rejection rate on the capture
  devices actually in use.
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
  model, and needs consistent framing. The 1.13.0 sharpness minimums
  (`biometrics/features/capture_quality.py`) and the attack-pattern
  threshold (`biometrics/features/presentation_attack.py`) were also set on
  synthetic captures.
- **Tried / Ruled out:** The extractors and matchers are covered by
  deterministic tests (`test_voice_features.py`, `test_fingerprint_features.py`,
  `test_video_features.py`). They show the code behaves as designed on
  generated inputs. They say nothing about real-world error rates.
- **Next step:** Collect real captures from the capture devices in use, from
  several people over several sessions, and run
  `python cli.py biometrics evaluate <modality> <folder>` on them (Official
  1.13.0 and later) for the error rates and a suggested threshold. Re-derive `DISTANCE_SCALE` and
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

## KI-021: Camera modalities have only a heuristic screen against presentation attacks

- **Reported date:** 2026-12-28
- **Severity:** High (where a biometric decision controls access)
- **Environment:** Official 1.11.0 and later (`iris`, `face`), 1.12.0 and
  later (`ear`, `palmprint`, `hand_geometry`, `gait`) and 1.13.0 and later
  (`periocular`, `finger_vein`, `palm_vein`); all platforms. None of these
  modalities is in LTS-2028.
- **Component:** `biometrics/features/presentation_attack.py`, the feature
  modules of the modalities above
- **Steps to Reproduce:**
  1. Enrol one of these modalities from a capture of a person.
  2. Verify with a high-resolution print of the same eye, face, ear, palm or
     vein image, a silhouette cut-out of the hand, or a replayed recording of
     the person walking.
- **Expected behavior:** A reproduction is refused.
- **Actual behavior:** Since 1.13.0, iris, face, ear, palmprint, periocular,
  finger-vein and palm-vein captures are screened for the regular grid that a
  screen or a halftone print leaves, at enrolment and at verification. A
  reproduction without such a grid -- a photographic print, a screen too fine
  for the camera to resolve, a mask, a prosthetic, a patterned contact lens --
  is processed like a live capture and can match. Hand geometry and gait are
  not screened. Before 1.13.0 there was no screen at all.
- **Tried / Ruled out:** On synthetic captures (8 people, 4 captures each,
  in each of the seven screened modalities), the 224 genuine images scored
  at most 0.24 against the 0.45 threshold, and the 448 screen replays (grid
  pitch 2 to 5 pixels) and halftone prints (cells of 3 to 6 pixels) made
  from them at least 0.52. The synthetic attacks are
  axis-aligned and strong; real ones vary. Single still images carry little
  liveness evidence: pupil response to light, eye movement, depth and
  blood-flow cues need a controlled capture device, which the tools do not
  drive.
- **Next step:** Do not use any of these as the only check for access.
  Evaluate the screen against real attack samples from the cameras in use,
  and add device-based liveness checks when a capture device is supported.

---

## KI-022: Face matching needs a cropped, aligned, front-facing face

- **Reported date:** 2026-12-28
- **Severity:** Medium (false rejection)
- **Environment:** Official 1.11.0 and later; all platforms. The `face`
  modality.
- **Component:** `biometrics/features/face_features.py`
- **Steps to Reproduce:**
  1. Enrol a face from a tight, front-facing crop.
  2. Verify with a photo in which the face is smaller, off-centre, tilted, or
     turned.
- **Expected behavior:** The same face matches wherever it sits in the image.
- **Actual behavior:** The five regions are fixed boxes in the crop, and the
  matcher only tries shifts of up to 2 pixels at 96 x 96, so the regions land
  on the wrong parts of the face and the score falls below the threshold.
- **Tried / Ruled out:** On the synthetic benchmark, shift searches of 0 and
  1 pixel rejected more genuine faces than 2 pixels. Larger searches were not
  tried; they cost time and let unrelated features line up.
- **Next step:** Add eye detection to place, scale and level the crop
  before the regions are read. Until then, supply crops framed like the
  enrolment image.

---

## KI-023: Identities with a template of a newer modality cannot be opened by older releases

- **Reported date:** 2026-12-28
- **Severity:** Medium (loss of access when moving back to an older release)
- **Environment:** Official 1.11.0 and later writing `iris` or `face`,
  Official 1.12.0 and later writing `ear`, `palmprint`, `hand_geometry`,
  `gait`, `signature`, `keystroke`, `dna`, `saliva` or `breath`, and Official
  1.13.0 and later writing `periocular`, `finger_vein` or `palm_vein`, and
  Official 1.51.0 and later writing any of the thirty experimental
  modalities; read
  by LTS-2028 1.3.x, LTS-2028 1.4.x, Official 1.10.10 and earlier, (for the
  1.12.0 modalities) Official 1.11.0, and (for the 1.13.0 modalities)
  Official 1.12.0. All platforms.
- **Component:** `biometrics/identity/identity_record.py` (`validate_record`)
- **Steps to Reproduce:**
  1. With Official 1.12.0, enrol an identity with `--iris` or `--ear`.
  2. Point LTS-2028 1.4.x (or, for `--ear`, Official 1.11.0) at the same data
     folder and run `python cli.py biometrics inspect <id>`.
- **Expected behavior:** The older release opens the identity and its
  attachments and skips the templates it does not know.
- **Actual behavior:** `validate_record()` refuses the whole record with
  `unsupported modality: 'iris'` (or the newer name), so its other templates
  and its attachments cannot be used from that release.
- **Tried / Ruled out:** Confirmed by enrolling with Official 1.11.0 and
  loading with LTS-2028 1.4.x. Official itself loads records from every
  earlier release. The 1.12.0 case follows from the same check and was not
  run separately against a 1.11.0 tree. A 1.13.0 template holding several
  captures of a modality the older release knows is not affected: Official
  1.12.0 was run on one (palmprint, three captures) and verified against its
  first capture.
- **Next step:** Decide whether LTS-2028 should accept records with
  templates it does not know and ignore those templates, as a compatibility
  correction. Until then, keep identities that an older release must read
  free of templates that release does not know.

---

## KI-024: Signature, keystroke, DNA, saliva and breath trust their input files

- **Reported date:** 2026-12-28
- **Severity:** High (where a biometric decision controls access)
- **Environment:** Official 1.12.0 and later; all platforms.
- **Component:** `biometrics/features/signature_features.py`,
  `biometrics/features/keystroke_features.py`,
  `biometrics/features/dna_features.py`,
  `biometrics/features/saliva_features.py`,
  `biometrics/features/breath_features.py`
- **Steps to Reproduce:**
  1. Enrol a person with `--dna alice_dna.csv` (or any of the five).
  2. Verify with a copy of that file, or with a CSV typed by hand to match.
- **Expected behavior:** A verification proves that the person is present.
- **Actual behavior:** The file matches. These modalities read CSV files that
  a pen tablet, key logger, laboratory, spectrometer or electronic nose is
  expected to have produced; the tools drive none of those devices and
  cannot tell a fresh capture from a copied or fabricated file. For DNA the
  input is a laboratory report that takes hours or days, so it cannot be a
  live check in any case.
- **Tried / Ruled out:** Signature verification refuses a traced copy written
  at another pace (on the synthetic benchmark, none of 150 traced
  forgeries scored above 0.34 against a 0.45 threshold), but a copied
  recording file is identical to the original.
- **Next step:** Use these modalities to compare records, not as the only
  check for access. A trustworthy live check needs a capture device whose
  output the tools can authenticate, such as a signed capture from a
  driver.

---

## KI-025: Saliva and breath identification are unproven, and breath is the weakest modality

- **Reported date:** 2026-12-28
- **Severity:** Medium (wrong acceptances and rejections)
- **Environment:** Official 1.12.0 and later; all platforms. The `saliva`
  and `breath` modalities.
- **Component:** `biometrics/features/saliva_features.py`,
  `biometrics/features/breath_features.py`,
  `biometrics/samples/record_samples.py`
- **Steps to Reproduce:**
  1. Record two saliva spectra or two electronic-nose breath recordings from
     the same person, on different days, before and after a meal.
  2. Verify one against the other, and against other people.
- **Expected behavior:** Same-person samples match and other people's do
  not.
- **Actual behavior:** Unknown on real samples. The matchers assume each
  person has a stable chemical pattern, and the synthetic generators are
  built that way; real saliva and breath change with food, drink,
  medication, illness and time of day, and electronic-nose sensors drift.
  Even on the synthetic benchmark, breath is the weakest modality: since
  1.21.0 it accepted 20 of 3,120 held-out synthetic impostor attempts
  (0.64%) and rejected 1 of 80 genuine attempts at its threshold of 0.88,
  and its genuine and impostor scores still overlap.
- **Tried / Ruled out:** Breath was first compared by correlation of
  normalised response, rise and area patterns; impostors scored as high as
  the same person, because every person's pattern shares the array's
  overall shape. The log-ratio pattern separates synthetic people far
  better but not completely. Since 1.21.0 each sensor's response is fitted
  to a shared exposure curve plus a straight-line drift before the pattern is
  taken, which removes linear sensor drift but not other drift shapes.
- **Next step:** Collect real samples from several people over several days
  with one instrument, measure how much a person varies against how much
  people differ, and drop or re-tune the modalities from that. Until then,
  do not rely on either.

---

## KI-026: DNA matching counts agreeing loci and ignores how common a profile is

- **Reported date:** 2026-12-28
- **Severity:** Medium (relatives can be confused)
- **Environment:** Official 1.12.0 and later; all platforms. The `dna`
  modality.
- **Component:** `biometrics/features/dna_features.py`
- **Steps to Reproduce:**
  1. Enrol a profile, then verify with an identical twin's profile, or with a
     sibling's.
- **Expected behavior:** A twin matches (identical STR profiles are expected)
  and is reported as indistinguishable; a sibling does not match.
- **Actual behavior:** The twin matches with no warning. A sibling shares
  both alleles at roughly a quarter or more of loci and does not reach the
  0.95 threshold on a full profile, but with few loci in common (8 is the
  minimum compared) chance agreement rises. The score is the share of
  agreeing loci, not a random-match probability, so it says nothing about
  how rare the profile is. Mixtures, allele drop-out and stutter are not
  handled.
- **Tried / Ruled out:** Weighting loci by allele frequency needs population
  frequency tables, which the tools do not ship and which differ by
  population.
- **Next step:** If DNA matching is to be relied on, add frequency tables
  chosen for the population served and report a likelihood ratio, and
  raise the minimum loci compared.

---

## KI-027: Periocular is the least accurate camera modality

- **Reported date:** 2026-12-28
- **Severity:** Medium (wrong acceptances and rejections)
- **Environment:** Official 1.13.0 to 1.18.0; improved in 1.19.0. The
  `periocular` modality.
- **Component:** `biometrics/features/periocular_features.py`
- **Steps to Reproduce:**
  1. Enrol 25 synthetic people from `body_samples.generate_periocular_pixels`
     (capture 0) and verify each against re-captures 1-3 of themselves and of
     everyone else.
  2. Count rejected genuine and accepted impostor comparisons at the default
     threshold of 0.77.
- **Expected behavior:** Error rates comparable to the other camera
  modalities.
- **Actual behavior:** On the 25 held-out synthetic people (75 genuine and
  1,800 impostor comparisons), periocular rejects 5.3% of genuine captures
  and accepts 3.0% of impostors, with an equal-error rate of 4.0%. Every eye
  region shares the same layout -- brow above lid above eye -- so the shape
  descriptor separates people less than it does for ears or faces.
- **Tried / Ruled out:** The threshold was chosen on a separate set of 25
  synthetic people to balance the two error rates; no threshold separates
  them cleanly.
- **Update (1.19.0):** The crop is now shrunk by area averaging, and the
  threshold is 0.89. On 40 held-out synthetic people (3,120 impostor and 80
  genuine attempts) periocular accepted 5 impostors (0.16%) and rejected 2
  genuine attempts (2.5%); 1.18.0 on the same people accepted 117 (3.75%) and
  rejected 2. It is now comparable to ear on synthetic data, which says
  nothing yet about real eyes.
- **Next step:** Use periocular beside other modalities, for example with
  `verify --fusion`, where its weight (1.5) is below face and iris. A
  texture descriptor of the skin around the eye is the likely improvement;
  measure it with `evaluate` on real crops first.

---

## KI-028: Combined-score weights are not fitted to data and assume independent modalities

- **Reported date:** 2026-12-28
- **Severity:** Medium (combined decisions may be wrong in either direction)
- **Environment:** Official 1.13.0 and later; all platforms. `verify
  --fusion` and the combined score shown by every `verify`.
- **Component:** `biometrics/engine/fusion.py`
- **Steps to Reproduce:**
  1. Verify with `--fusion` and two modalities taken from one capture, such
     as face and periocular from the same photo, or palmprint and palm vein
     from the same hand.
- **Expected behavior:** Correlated modalities count as one piece of
  evidence, and weights reflect measured accuracy on the devices in use.
- **Actual behavior:** Each modality counts in full, so two views of one
  capture add up as if they were independent, and the weights (3.0 for iris,
  fingerprint and DNA down to 0.5 for saliva and breath) rank modalities by
  how they are generally reported to perform, not by measurement. Scores are
  scaled linearly on each side of the threshold, which assumes evenly spread
  scores.
- **Tried / Ruled out:** On synthetic captures, fusion accepts a genuine
  person whose breath capture failed and rejects an impostor whose only
  match was breath (`test_enrolment_checks_flow.py`). These show the rule
  works as designed, not that its weights suit real data.
- **Next step:** Fit weights from real genuine and impostor scores per
  modality (from `evaluate`), and group modalities read from one capture so
  they count once.
- **Update (Official 1.14.0):** Face, periocular and video now count as one
  source, as do palmprint, palm vein and hand geometry, and DNA and saliva
  (`fusion.SOURCE_GROUPS`). `--calibration` replaces the guessed weights with
  log-likelihood ratios fitted from measured scores (KI-030). Still open: the
  uncalibrated rule keeps its guessed weights, and modalities in different
  groups can still be correlated (iris and periocular from one eye image).

---

## KI-029: Desktop enrolment takes one capture per modality and cannot override the capture checks

- **Reported date:** 2026-12-28
- **Severity:** Low (feature gap)
- **Environment:** Official 1.13.0 and later; the desktop interface.
- **Component:** `gui/widgets/dialogs.py` (`ModalityPathDialog`),
  `gui/tabs/tab_biometrics.py`
- **Steps to Reproduce:**
  1. Open Biometrics, Enroll, and try to choose three face images.
  2. Enrol a capture that the quality check refuses.
- **Expected behavior:** Several captures per modality, and the same
  overrides the command line has.
- **Actual behavior:** Each modality has one path field, so one capture is
  enrolled. A refused capture shows the reason and cannot be enrolled from
  the desktop; `--allow-low-quality` and `--skip-attack-check` exist only on
  the command line. Verification in the desktop does offer the combined-score
  rule.
- **Tried / Ruled out:** Not attempted in 1.13.0: the desktop tests cannot
  run in the development environment without Tk, and the dialog change was
  kept to the verification rule.
- **Next step:** Let each enrolment field take several files and add the two
  overrides as check boxes, with desktop tests run on a machine with Tk.

---

## KI-030: Calibrated fusion assumes normal score models, and the shipped workflow fits them on synthetic people

- **Reported date:** 2026-12-28
- **Severity:** Medium (calibrated decisions may be over- or under-confident)
- **Environment:** Official 1.14.0 and later; all platforms. `verify
  --calibration`, `benchmark`, `evaluate --calibration-out`.
- **Component:** `biometrics/engine/fusion.py` (`fit_calibration`,
  `log_likelihood_ratio`), `biometrics/engine/benchmark.py`
- **Steps to Reproduce:**
  1. Run `benchmark --calibration-out cal.json`.
  2. Verify a real person with `--calibration cal.json`.
- **Expected behavior:** Score models that describe the scanner and
  population in use, so the combined ratio means what it says.
- **Actual behavior:** Each modality's genuine and impostor scores are
  modelled as two normal distributions after a logit transform, fitted on
  whatever data made the file. A file from `benchmark` describes synthetic
  people, whose captures vary less and differ more than real ones. Real
  score distributions often have heavier tails than a normal model, which
  makes a ratio more confident than it should be far from the threshold.
- **Tried / Ruled out:** Each source's ratio is clipped to +/-8, the ratio is
  forced to rise with the score, and spreads have a floor of 0.05, so one
  tail cannot run away. `benchmark` fits on one half of its people and
  reports on the other. These limit the damage; they do not make synthetic
  models real.
- **Next step:** Build calibration files from `evaluate --calibration-out`
  on real, multi-session captures from the device in use, and compare a
  non-parametric (histogram) model against the normal one on the same data.

---

## KI-031: Clearance levels and calibrated fusion are command-line only

- **Reported date:** 2026-12-28
- **Severity:** Low (feature gap)
- **Environment:** Official 1.14.0 and later; the desktop interface.
- **Component:** `gui/widgets/dialogs.py`, `gui/tabs/tab_biometrics.py`
- **Steps to Reproduce:**
  1. Open Biometrics, Verify, and look for a clearance level or a
     calibration file.
- **Expected behavior:** The same choices the command line has.
- **Actual behavior:** The desktop offers the three rules and decides the
  combined rule at the standard level without a calibration.
- **Tried / Ruled out:** Not attempted in 1.14.0: the desktop tests cannot run
  in the development environment without Tk.
- **Next step:** Add a level choice and a calibration file picker to the
  verify dialog, with desktop tests on a machine with Tk.

---

## KI-032: Fingerprint matching drops for some fingers turned more than about 5 degrees

- **Reported date:** 2026-12-28
- **Severity:** Medium (false rejects when a finger is placed at an angle)
- **Environment:** All releases with the ridge-flow fingerprint template;
  found with the Official 1.15.0 synthetic finger generator.
- **Component:** `biometrics/features/fingerprint_features.py` (`compare`)
- **Steps to Reproduce:**
  1. Render one synthetic finger with
     `sample_generator.generate_fingerprint_capture_pixels` at 0 degrees and
     again turned by -9 to +9 degrees, with no shift or noise.
  2. Compare each turned impression with the first.
- **Expected behavior:** Scores stay well above the 0.80 threshold across
  this range; the header says compare() searches rotations.
- **Actual behavior:** It depends on the finger. One synthetic finger scored
  0.94 at 3 degrees, 0.69 to 0.74 at 6 degrees and about 0.53 at 9; others
  stayed above 0.85 to 9 degrees. In a 20-person benchmark with turns up to
  6 degrees, 2 of 20 genuine attempts were rejected at the default threshold.
- **Tried / Ruled out:** Shift alone (1.6 pixels) scored 0.97, so placement
  is not the cause; the turn is. Not yet traced inside the coarse 15-degree
  rotation search.
- **Next step:** Check whether the coarse rotation step misses the right
  alignment for strongly curved flow fields, and whether a finer coarse step
  or rotating about the core rather than the image centre fixes it.
- **Update (Official 1.16.0):** Partly fixed. The cause was two problems.
  A loop looks almost the same turned a few degrees, so the flow field picked
  the wrong turn and the ridge-spacing map was then compared at that wrong
  turn; compare() now scores the best flow poses on flow and spacing
  together. The same finger now scores 1.00 at 3 degrees, 0.80 to 0.90 at 6
  and 0.71 to 0.76 at 9 (was 0.69 to 0.74 at 6 and about 0.53 at 9). Still
  open: even at the correct turn the spacing map of that finger agrees only
  0.52 to 0.73, because the spacing is measured on an image smoothed so
  heavily that the ridges themselves are mostly removed. Fixing that changes
  what the template stores, so it needs a new template version and
  re-enrolment of fingerprints.

---

---

## KI-034: The desktop does not refuse replayed probes

- **Reported date:** 2026-12-28
- **Severity:** Medium (the command line's replay refusal can be bypassed from
  the desktop)
- **Environment:** Official 1.16.0 and later; the desktop interface. Narrowed
  in 1.54.0: the desktop now counts attempts and locks out.
- **Component:** `gui/tabs/tab_biometrics.py`
- **Steps to Reproduce:**
  1. Verify an identity in the desktop with a capture that matches.
  2. Verify it again with the same file, or with a copy of it altered by one
     brightness step.
- **Expected behavior:** The same replay refusal as `verify --reject-replays`,
  at the levels that switch it on.
- **Actual behavior:** Since 1.54.0 the desktop verifies through
  `verification.verify_guarded`, so every attempt is counted before it is
  judged and an identity is locked out after five attempts without a match,
  on the same `verification_attempts.json` the command line uses. It still
  verifies at standard clearance with replay refusal off, so a repeated
  probe file is accepted again. It offers no clearance levels either
  (KI-031). Before 1.54.0 it neither checked nor recorded attempts.
- **Tried / Ruled out:** The guarded path is covered by
  `biometrics/tests/test_attempt_guard.py` and the command line's use of it
  by `biometrics/tests/test_verify_command.py`. The desktop dialog itself
  was not run: the development environment has no Tk.
- **Next step:** Add a replay-refusal choice and a clearance level to the
  verify dialog, with desktop tests on a machine with Tk.

## KI-035: HEIC, WebP and some TIFF photos are not read

- **Reported date:** 2026-12-28
- **Severity:** Low
- **Environment:** Official 1.18.0 and later.
- **Component:** `biometrics/codecs/image_loader.py`
- **Steps to Reproduce:**
  1. Take a photo on an iPhone set to HEIC, or save one as WebP or TIFF.
  2. Run `enroll --face photo.heic` or `import-image photo.heic face.pgm`.
- **Expected behavior:** The photo is read.
- **Actual behavior:** It is refused with a message naming the format.
- **Tried / Ruled out:** Baseline JPEG and, since 1.19.0, progressive JPEG
  are read in pure Python; both matched the recorded reference pixels exactly
  on the generated test images. Phones set to "Most Compatible" save JPEG.
  Since 1.21.0, strip TIFF is read; since 1.22.0, tiled, separate-plane and
  CMYK TIFF too, and the orientation tag is applied. JPEG-compressed,
  fax-compressed and YCbCr TIFF are still refused. During development the
  TIFF reader matched an independent reader on 1,920 generated files
  (every compression, tiles, planes, predictor, 8/16-bit, four
  orientations) to within one grey level; no file from a real scanner was
  tried.
- **Next step:** Set the camera to JPEG, or save the photo as JPEG, PNG or
  BMP first. HEIC would need an HEVC decoder and is not planned. Check the
  TIFF reader against real scanner output.

## KI-036: Cameras and scanners were not tested on physical devices

- **Reported date:** 2026-12-28
- **Severity:** Medium
- **Environment:** Official 1.18.0 and later.
- **Component:** `hardware/connectors/http_camera.py`,
  `hardware/connectors/serial_port.py`, `hardware/connectors/brisart_stream.py`,
  `hardware/connectors/pixel_formats.py`, `hardware/cameras/folder_watch.py`
- **Steps to Reproduce:**
  1. Run `capture face.pgm --camera http://<camera>/<snapshot path>` with a
     real network camera, and `scan --port COM3` with a real serial scanner
     on Windows.
- **Expected behavior:** The device captures or scans.
- **Actual behavior:** Not known. Development used a local HTTP test server
  and a Linux pseudo-terminal in place of a serial port. The Windows serial
  path (CreateFileW, SetCommState, ReadFile) was reviewed and its structure
  layouts tested, but it was not run.
- **Tried / Ruled out:** Every non-device path is covered by
  `hardware/tests/test_cameras.py`, `test_scanners.py`,
  `test_brisart_stream.py` and `test_pixel_formats.py`. Since 1.22.0 the
  pixel formats were checked on buffers built by the tests, and Bayer luma
  against a smooth synthetic scene, not on buffers from real cameras.
- **Next step:** Run the commands above on Windows with a network camera, a
  keyboard-mode scanner and a virtual-COM scanner; stream frames from a USB
  webcam and a machine-vision camera through a capture program in each
  common pixel format, and scans, card reads and recordings through Brisart
  Streams from real devices; and record the models used.

## KI-037: The desktop has no camera, photo import or badge controls

- **Reported date:** 2026-12-28
- **Severity:** Low
- **Environment:** Official 1.18.0 and later; the desktop interface.
- **Component:** `gui/tabs/tab_biometrics.py`
- **Steps to Reproduce:**
  1. Open the Biometrics tab and look for capture, import or badge controls.
- **Expected behavior:** The same choices as the command line.
- **Actual behavior:** The file pickers offer JPEG, PNG, BMP, TIFF and
  Netpbm, and since 1.24.0 the Hardware tab captures stills, reads scans and
  cards, and records from devices. Photo import and badge linking and lookup
  are still command-line only.
- **Tried / Ruled out:** Not attempted: the desktop tests cannot run in the
  development environment without Tk.
- **Next step:** Add the controls with desktop tests on a machine with Tk.

## KI-038: Knuckle and ECG were tuned on synthetic data only

- **Reported date:** 2026-12-28
- **Severity:** Medium (wrong acceptances and rejections on real people are unmeasured)
- **Environment:** Official 1.19.0 and later; the `knuckle` and `ecg` modalities.
- **Component:** `biometrics/features/knuckle_features.py`,
  `biometrics/features/ecg_features.py`
- **Steps to Reproduce:**
  1. Enrol real knuckle crops or single-lead ECG recordings and verify
     people against themselves and each other with `evaluate`.
- **Expected behavior:** Error rates close to the synthetic benchmark.
- **Actual behavior:** Not known. The thresholds (knuckle 0.43, ECG 0.82)
  were chosen on 40 synthetic people and checked on 40 others. Published
  ECG studies on real people report much weaker separation than the
  synthetic heartbeats give, and heart rate, posture and electrode position
  all change a real ECG. The ECG reader also trusts its file, like the
  modalities in KI-024: a copied recording verifies.
- **Tried / Ruled out:** Aligning the whole heartbeat at once was replaced
  by aligning the P wave, QRS complex and T wave separately. On 40 held-out
  synthetic people ECG still accepted 12 of 3,120 impostor attempts (0.38%)
  and rejected 3 of 80 genuine ones; knuckle accepted none and rejected 1.
  None of that says anything about real hearts or hands.
- **Next step:** Run `evaluate` on consented real captures from the lab's
  own devices and set thresholds from those results. Use ECG beside a
  camera modality with `verify --fusion`, not alone.

## KI-039: A lab connector runs inside Identity Tools, and identical frames are refused

- **Reported date:** 2026-12-28
- **Severity:** Medium
- **Environment:** Official 1.19.0 and later; `--connector`, `connector-check`.
- **Component:** `hardware/connectors/loader.py`, `hardware/connectors/contracts.py`
- **Steps to Reproduce:**
  1. Pass `--connector my_connector.py:MyCamera`.
  2. Have the connector return the same frame bytes twice in a row.
- **Expected behavior:** The connector is isolated from the rest of the
  program, and a still scene from a camera with no sensor noise is accepted.
- **Actual behavior:** The connector file is imported and run in the same
  Python process, with the same rights as Identity Tools. Two byte-identical
  frames in a row are refused as a probable replay, which can also refuse a
  real camera that does heavy noise reduction on a still scene. HMAC tags
  only show that data was not changed between a connector holding the key
  and Identity Tools; they do not prove the data came from a real sensor.
- **Tried / Ruled out:** `connector-check` tests a connector's output, not
  its code.
- **Next step:** Load only connectors you wrote or reviewed. If a camera is
  refused for identical frames, add an option to allow it per connector,
  after measuring how often real devices repeat frames.

## KI-040: Device discovery is not authenticated

- **Reported date:** 2026-12-29
- **Severity:** Medium
- **Environment:** Official 1.24.0 and later; `devices --discover`,
  `--stream auto`, the Hardware tab.
- **Component:** `hardware/connectors/stream_discovery.py`
- **Steps to Reproduce:**
  1. Run a program on the same computer that writes a registry entry named
     like a real camera, or one on the network that answers discovery
     queries with such a name.
  2. Run `capture out.pgm --stream auto`, or scan in the Hardware tab.
- **Expected behavior:** Only genuine devices are listed and connected.
- **Actual behavior:** Any program that can write to the user's registry
  folder, or reach the computer on the local network, can list itself as a
  device. A false entry cannot make Identity Tools connect to a host other
  than the one that answered, and every record still passes the boundary
  checks, but its data is whatever that program sends.
- **Tried / Ruled out:** Plain `auto` never uses the network; network
  devices need `auto-network` or "Include network". Answers must echo a
  random query value, so old answers cannot be replayed.
- **Next step:** Use `--tag-key-file` with a key shared only with the real
  bridge; data from any other program is then refused.

## KI-041: The Hardware tab was not run on a display

- **Reported date:** 2026-12-29
- **Severity:** Low
- **Environment:** Official 1.24.0 and later; the desktop interface.
- **Component:** `gui/tabs/tab_hardware.py`
- **Steps to Reproduce:**
  1. Open the desktop and use Scan for Devices, Connect and the read button
     with a running bridge.
- **Expected behavior:** Devices appear, connect and read as on the command
  line.
- **Actual behavior:** Not seen. The development environment has no Tk, so
  the tab's desktop tests skip. Its steps were run headless through
  `auto_detector`, and its button logic was run against stand-in widgets
  (1.24.0 with live bridges; 1.28.0 with a stand-in camera: no scan on
  opening, scan, connect automatically, capture, disconnect, forget and the
  remembered choices), but no window was drawn. The tab does not take a tag
  key yet.
- **Tried / Ruled out:** `hardware/tests/test_stream_discovery.py` covers
  every step the buttons call.
- **Next step:** Run `gui/tests/test_tab_hardware.py` and the tab itself on
  Windows with Tk, and add a tag-key option.

---

## KI-042: Built-in camera access was not run on a physical camera

- **Reported date:** 2026-12-29
- **Severity:** Medium
- **Environment:** Official 1.25.0 and later; Windows (Media Foundation),
  macOS (AVFoundation, since 1.26.0) and Linux (Video4Linux2).
- **Component:** `hardware/cameras/system_cameras.py`
- **Steps to Reproduce:**
  1. On a laptop with a webcam, run `python cli.py biometrics devices --cameras`.
  2. Open the Hardware tab, select the webcam and press Connect, then
     Capture Still....
- **Expected behavior:** The webcam is listed as `camera:0`, connects, and a
  still is saved.
- **Actual behavior:** On 2026-12-29, with 1.28.0 on a Surface laptop
  (Windows), Scan listed "Surface Camera Front" as `camera:0` through
  Windows Media Foundation and the camera opened, but Connect failed: the
  first picture was flat ("blank or nearly uniform"), most likely the dark
  frames webcams send while exposure settles. 1.29.0 waits up to 3 seconds
  for a picture that is not flat; that fix is not yet confirmed on the
  Surface. Before that report the development environment, Linux with no
  camera, was the only test. The Windows code (Media Foundation device listing, source
  reader, BGRX with an NV12/YUY2/MJPG fallback) and the macOS code
  (AVFoundation through the Objective-C runtime, BGRA pictures) follow the
  documented interfaces but have never been executed; the Linux request
  numbers were checked, but no device was opened.
- **Tried / Ruled out:** `hardware/tests/test_system_cameras.py` runs the
  listing, serving, stream reading and release paths with a stand-in camera.
- **Next step:** Run `devices --cameras` and `capture OUT --stream camera:0`
  on a Windows laptop, a Mac and a Linux machine; if either fails, record
  the exact message (on Windows it includes the error code).

---

## KI-043: Live View has no face finder and was not run on a display

- **Reported date:** 2026-12-29
- **Severity:** Medium
- **Environment:** Official 1.29.0; the desktop's Hardware > Live View.
- **Component:** `biometrics/engine/live_identify.py`,
  `gui/widgets/live_view.py`
- **Steps to Reproduce:**
  1. Enrol a face with the Camera button, connect the camera in Hardware,
     unlock the keyring and open Live View.
  2. Stand slightly off centre, or further back, than at enrolment.
- **Expected behavior:** The enrolled person is identified wherever their
  face is in the picture.
- **Actual behavior:** Only the face inside the fixed guide box is used;
  a face elsewhere, smaller or turned scores low. Separately, the window was
  run only against stand-in widgets and a stand-in camera with a stand-in
  matcher (preview, identification, ranking, decision line and the locked-
  keyring message all worked), never on a real display with a real face,
  so the match percentages on real faces are unknown.
- **Tried / Ruled out:** Enrolment from the Camera button cuts the same box,
  so enrolment and Live View see the face the same way.
- **Next step:** Run Live View on Windows with two enrolled people and
  record the percentages for each person and for someone not enrolled; then
  decide whether a face finder is needed.
- **Update (1.31.0):** Live View now uses up to three fixed boxes side by
  side, one person each; what that does and does not cover is KI-045.

---

## KI-044: Automatic profile grouping is calibrated on synthetic people only

- **Reported date:** 2026-12-29
- **Severity:** Medium
- **Environment:** Official 1.30.0; `auto-profiles`, Biometrics > Auto
  Profiles..., and Live View's "Make profiles for unknown faces".
- **Component:** `biometrics/engine/auto_profiles.py`
- **Steps to Reproduce:**
  1. Put real photos and recordings of several people, unlabelled, in one
     folder and run `biometrics auto-profiles FOLDER --create --dry-run`.
- **Expected behavior:** One profile per person; no person split across two
  profiles and no two people in one.
- **Actual behavior:** Unknown on real captures. On synthetic people the
  grouping was perfect for face (at 0.85), voice and video; real lighting,
  pose, microphones and ageing will make captures of one person differ
  more, which can split people, and look-alikes can be joined.
- **Tried / Ruled out:** Single-best-pair grouping split some people and
  mixed others in video; average grouping, which is used, did neither on
  the synthetic sets. Since 1.31.0 matched files can strengthen existing
  profiles; each must match the profile's first enrolment capture, so a
  wrong filing adds a capture only when it already passes the modality's
  verification threshold against that person.
- **Next step:** Run the dry run on a labelled real set, count split and
  mixed people, and adjust CLUSTER_THRESHOLDS per modality from that.

---

## KI-045: Live View boxes are fixed, so faces must be placed in them

- **Reported date:** 2026-12-29
- **Severity:** Medium
- **Environment:** Official 1.31.0; the desktop's Hardware > Live View.
- **Component:** `biometrics/engine/live_identify.py` (`slots`,
  `has_face`, `identify_people`)
- **Steps to Reproduce:**
  1. Connect a camera, unlock the keyring and open Live View.
  2. Have two people stand close together, or one person between two boxes.
- **Expected behavior:** Every face in the picture gets its own box,
  wherever it is.
- **Actual behavior:** There are at most three fixed boxes. Two faces in
  one box, or one face across two boxes, are not identified correctly;
  `has_face()` checks for face-like detail, so a busy background can be
  scored (it normally scores below every threshold and shows as unknown).
  On synthetic faces, three boxes were told apart, empty boxes were left
  out and the same person in two boxes was counted once; real faces have
  not been tried.
- **Tried / Ruled out:** Enrolment cuts the middle box, so the middle box
  and enrolment see a face the same way. A sliding search over the whole
  picture would cost one full identification per position in pure Python.
- **Next step:** Run Live View with two or three real people on Windows,
  record which boxes find them, then decide whether a face finder is worth
  its cost.

---

## KI-046: Encryption migration does not cover the automatic-profile store

- **Reported date:** 2026-12-29
- **Severity:** Low
- **Environment:** Official 1.31.0; automatic profiles in their own store.
- **Component:** `biometrics/identity/encryption_migration.py`,
  `biometrics/engine/profile_storage.py`
- **Steps to Reproduce:**
  1. Create automatic profiles, then unlock with a keyring that needs an
     encryption migration.
- **Expected behavior:** Automatic profiles are migrated with the enrolled
  identities.
- **Actual behavior:** The migration walks only the enrolled-identities
  store. Automatic profiles are sealed with the same key and the current
  encryption, so nothing needs migrating today; a future migration would
  leave them on the old format, and profiles whose templates cannot be
  opened are left out of matching (not deleted).
- **Tried / Ruled out:** No migration is pending for templates sealed by
  1.31.0.
- **Next step:** Pass the automatic-profile store to the migration
  together with the identities store before the next encryption change.

---

## KI-047: Vault face unlock can be passed with a photo or video of the person

- **Reported date:** 2026-12-29
- **Severity:** High
- **Environment:** Official 1.32.0; Vault tab > Unlock with Face.
- **Component:** `biometrics/engine/biometric_unlock.py`,
  `gui/widgets/face_unlock.py`
- **Steps to Reproduce:**
  1. Set up face unlock for a person and unlock the biometrics keyring.
  2. Hold a good printed photo or a phone video of that person in front of
     the camera and press Unlock with Face.
- **Expected behavior:** Only the live person opens the vault.
- **Actual behavior:** Not tested with a real photo. The photo/screen
  screen catches regular screen and print patterns only (KI-021); the
  changing-picture check stops a still image fed in as frames, not a photo
  moved in front of the camera or a video. The thresholds are calibrated on
  synthetic faces (KI-013).
- **Tried / Ruled out:** Face unlock cannot open the vault on its own: the
  vault key it uses is sealed under the biometrics master key, so the
  biometrics passphrase is still needed each session; anyone who could
  pass with a photo must also be at the unlocked computer.
- **Next step:** Try printed photos and phone videos of an enrolled person
  on the Surface camera and record which pass; then decide on a liveness
  step (for example a blink or head turn on request) before face unlock is
  used anywhere the vault matters.

---

## KI-048: Face unlock was not run with the encryption library or on a display

- **Reported date:** 2026-12-29
- **Severity:** Medium
- **Environment:** Official 1.32.0.
- **Component:** `crypto/keyring.py` (`unlock_with_master_key`),
  `vault/store/vault_service.py`, `gui/tabs/tab_vault.py`
- **Steps to Reproduce:**
  1. Run `python tests/run_tests.py --slow` with `97_Encryption` present.
- **Expected behavior:** The two face-unlock vault tests pass.
- **Actual behavior:** Unknown: the development environment had no
  `97_Encryption`, so sealing the vault key, opening it and
  `unlock_with_master_key()` against a real keyring did not run; the
  rules were tested with stand-in sealing and the window with stand-in
  widgets.
- **Tried / Ruled out:** -
- **Next step:** Run the slow suite with the encryption tree, then set up
  and use face unlock on the Surface.

---

## KI-049: BRVID003 does not import other video files, and large frames are slow in pure Python

- **Reported date:** 2026-12-30
- **Severity:** Medium
- **Environment:** Official 1.33.0; any platform.
- **Component:** `biometrics/codecs/video.py` (`BrvidWriter`, `BrvidReader`,
  `to_gray8`, `display_table`)
- **Steps to Reproduce:**
  1. Try to enrol from an MP4, MOV, MKV or HEVC file, or from a camera's
     own recording format.
  2. Read a 16-bit RGB 8K BRVID003 clip with `read_video()`.
- **Expected behavior:** Any video file can be brought into BRVID, and
  large HDR clips read quickly.
- **Actual behavior:** BRVID003 stores gray, RGB or RGBA at 8, 10, 12 or 16
  bits, BT.709/BT.2020/P3 primaries, SDR/sRGB/linear/PQ/HLG transfer and
  HDR mastering metadata, up to 32768 pixels a side and 1 GiB per decoded
  frame (16K RGB 16-bit fits). It cannot decode H.264, HEVC, AV1, ProRes or
  their containers; a lab must convert footage to raw frames and write them
  with `BrvidWriter`. Reducing a frame to 8-bit gray is one table lookup
  per sample in pure Python: seconds per 8K frame, longer for 16K.
  `read_video()` refuses clips whose gray frames exceed 512 MiB in total;
  `BrvidReader` reads them frame by frame.
- **Tried / Ruled out:** Decoders for the common compressed formats are
  large and patent-encumbered and would break the no-third-party rule.
- **Next step:** Decide whether a lab-side converter (outside Identity
  Tools, writing BRVID003 with `BrvidWriter`) is the supported route, and
  measure read time on the lab's machines.

---

## KI-050: Automatic profiles and live strengthening were not run on a real camera

- **Reported date:** 2026-12-30
- **Severity:** Medium
- **Environment:** Official 1.33.0; desktop, Hardware > Live View.
- **Component:** `gui/widgets/live_view.py`,
  `biometrics/engine/auto_profiles.py` (`UnknownFaceCollector`)
- **Steps to Reproduce:**
  1. Unlock the keyring, turn automatic profiles on, open Live View on a
     built-in webcam and stand in the middle box.
- **Expected behavior:** A new numbered profile is offered within a few
  seconds, and a recognised person's profile is strengthened at most every
  30 seconds.
- **Actual behavior:** Not known for real faces. In 1.32.0 the reason a
  profile was not made (crops not agreeing, a photo/screen flag, an
  enrolment check refusing the crop) was shown for about two seconds and
  then overwritten; 1.33.0 writes it to the activity list. All tests use
  synthetic faces and stand-in cameras.
- **Tried / Ruled out:** Synthetic people with lighting and position
  changes make profiles after three agreeing crops out of five.
- **Next step:** Run Live View on the Surface camera with automatic
  profiles on and record the activity list.

---

## KI-051: Eye, iris and ear boxes are placed by face proportions, and iris rarely reads from a webcam

- **Reported date:** 2026-12-30
- **Severity:** Medium
- **Environment:** Official 1.34.0; Live View with "Also check eyes, iris and ears".
- **Component:** `biometrics/engine/live_identify.py` (`REGIONS`,
  `identify_regions`), `gui/widgets/live_view.py`
- **Steps to Reproduce:**
  1. Enrol periocular, iris and ear for a person, open Live View on a
     laptop webcam and turn the regions switch on.
- **Expected behavior:** Each eye, iris and ear is found and identified.
- **Actual behavior:** The smaller boxes sit at fixed fractions of the face
  box, so a tilted or turned head puts them off the feature. At 720p an
  iris is about 20-30 pixels across, usually too small for the iris
  reader, which then shows "no reading"; iris needs a close-up or
  near-infrared camera. Nose and pupils are not separate modalities (the
  pupil is part of the iris reading). Each region is one more
  identification per person, so the switch slows each cycle several
  times over.
- **Tried / Ruled out:** Region geometry and decisions are tested with
  stand-in matchers; real faces were not used.
- **Next step:** Record which regions read on the Surface camera at 1080p,
  then decide whether a feature locator is worth its cost.

---

## KI-052: Camera resolution and frame-rate choices were not run on physical cameras

- **Reported date:** 2026-12-30
- **Severity:** Medium
- **Environment:** Official 1.34.0; Live View > Camera picture.
- **Component:** `hardware/cameras/system_cameras.py` (`set_mode`,
  `pick_mode`, Windows `_choose_native`, Linux `VIDIOC_S_PARM`, macOS
  presets)
- **Steps to Reproduce:**
  1. Choose 1920x1080 at 30 fps and press Apply.
- **Expected behavior:** The camera opens at that size and rate.
- **Actual behavior:** Not known on hardware. Windows picks from the types
  the camera lists and asks Media Foundation to convert to RGB32 at that
  size; a camera that refuses keeps its own type. Linux drivers pick the
  nearest size and may ignore the rate; macOS uses presets and the
  camera's own rate. The preview itself is pure Python: large preview
  widths lower the shown frame rate, which the status line reports.
- **Tried / Ruled out:** Mode choice is unit-tested; the platform calls
  follow the documented interfaces.
- **Next step:** Try each resolution on the Surface camera and record the
  size and rate the status line reports.

---

## KI-053: Live View finds faces by skin colour

- **Reported date:** 2026-12-30
- **Severity:** Medium
- **Environment:** Official 1.36.0; Live View.
- **Component:** `biometrics/engine/face_finder.py`
- **Steps to Reproduce:**
  1. Open Live View in coloured or very dim light, or with a wood or sand
     coloured wall behind people, or with a hand raised.
- **Expected behavior:** One box on every face and nothing else.
- **Actual behavior:** Faces are skin-coloured, head-shaped regions of a
  small copy of the picture, so lighting and skin tone change what is
  found: a face can be missed, a hand or a skin-toned background can get a
  box (the matcher then scores it low), and two faces touching become one
  box. Cameras that send no colour (gray, infrared, depth, MJPEG) are only
  checked in the middle of the picture, and nothing is drawn until a face
  is identified there.
  Tested on drawn pictures only. The eye, iris and ear boxes are still
  placed by face proportions inside each box (KI-051).
- **Tried / Ruled out:** 1.38.0 rejects flat skin-coloured areas, which
  stops plain beige walls. Patterned or shadowed skin-toned backgrounds
  can still pass. A sliding search with the face extractor costs one
  extraction per position in pure Python, far too slow for live video.
- **Next step:** Record misses and false boxes on the Surface camera in
  ordinary office light and with two or three people.
- **Update (1.58.0):** Faces are no longer found by skin colour: see KI-066. The hand finder still uses the fixed skin-colour range (KI-060).

---

## KI-054: The thirty experimental readers are tuned on synthetic people only, and eye movement does not separate them

- **Reported date:** 2026-12-30
- **Severity:** Medium
- **Environment:** Official 1.51.0; all platforms; command line and desktop.
- **Component:** `biometrics/features/experimental_image_features.py`,
  `biometrics/features/experimental_signal_features.py`,
  `biometrics/engine/modalities.py` (`DEFAULT_THRESHOLDS`)
- **Steps to Reproduce:**
  1. Enrol any experimental modality (listed by "Show: Experimental
     readers" in the desktop lists, or `modalities.is_experimental()` true) from a real
     device capture, then verify with a second capture of the same person
     and with captures of other people.
- **Expected behavior:** Error rates in line with that modality's published
  research.
- **Actual behavior:** Unknown. Every threshold was set on 8 synthetic
  people x 3 captures and checked on 3 different synthetic people. Fourteen
  readers separate them completely (toe print, footprint, tongue print,
  teeth, eyebrow shape, retina, eye-white veins, back-of-hand and wrist
  veins, posture, pulse wave, grip pressure, bioimpedance, touch); the others
  sit at an equal-error rate of about 2-8%, and eye movement does not
  separate them (about 46%, chance). Texture readers need the body part
  cropped and the same way up each time; clip readers use fixed bands of
  the frame for the eyes, mouth and skin; the face-pulse reader uses
  brightness, not the green channel.
- **Tried / Ruled out:** Eye movement was rebuilt twice (rhythm spectrum,
  then jump statistics); the synthetic clips are 32 x 24 pixels at 10 frames
  a second, too coarse for saccades, so the result may say more about the
  samples than the reader. Combined-score weights for experimental readers
  are 0.25 (eye movement 0.1) so none can carry a decision alone.
- **Next step:** Record real captures for each modality a lab has the
  device for, run `evaluate` on them, and replace the threshold; until then
  do not use an experimental modality to unlock anything.

## KI-055: The replay check catches a stored capture and slightly altered copies only

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.54.0; all platforms; `verify --reject-replays`
  and every verification above `standard` clearance.
- **Component:** `biometrics/engine/verification.py` (`is_replay`,
  `REPLAY_SCORE`)
- **Steps to Reproduce:**
  1. Enrol a capture, then present a copy of that file altered more than a
     brightness step, a few nudged samples or a rounded last digit: a larger
     brightness change, noise, gain, a re-encode or a crop.
  2. Verify with `--reject-replays`.
- **Expected behavior:** Any copy of a stored capture is refused.
- **Actual behavior:** A probe is refused when it scores 0.998 or more against
  a stored capture or extracts to the same numbers. In the synthetic trials
  two different captures of one person scored at most 0.9949 against each
  other, and the smallest alterations scored 0.9990 or more, so the line sits
  between them. A copy altered enough to score below 0.998 but still above
  the modality's threshold passes as a new capture; `spoof-trials` reports
  the smallest alteration that does this for each modality. In the 1.54.0
  run that was 21 of the 49 modalities it applies to (for the keystroke
  table, nudging every number by 1e-2). Face and finger vein get only the
  exact-copy check: their genuine recaptures scored 0.99987 and 0.9976, and a
  face copy with noise of one grey level scored 0.99980, so no line
  separates them and a noisy copy of an enrolled face or finger-vein picture
  passes as a new capture.
- **Tried / Ruled out:** Exact equality, the 1.53.1 check, refused only
  copies whose features stayed identical (a brightness step on a face) and
  missed the smallest alteration of heart sound and saliva. Lowering the
  line below 0.998 would start to refuse genuine recaptures: the 0.9949
  comes from synthetic people whose captures vary less than real ones, and
  two webcam frames taken a moment apart may score higher still.
- **Next step:** Run `spoof-trials` and `evaluate` on consented real captures
  from the lab's own devices and set the line from those; add a signal-level
  check (for example a fingerprint of the raw file's fine structure) for
  re-encoded or cropped copies.

## KI-056: The spoof trials use synthetic people and synthetic attacks only

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.54.0; all platforms.
- **Component:** `biometrics/engine/spoof_trials.py`
- **Steps to Reproduce:**
  1. Run `python cli.py biometrics spoof-trials` and read "0 defect(s)".
- **Expected behavior:** A clean run means the readers are hard to fool.
- **Actual behavior:** It means the readers handled these tricks on generated
  data: replayed and altered copies, blends of two synthetic people, empty
  and foreign files, and axis-aligned screen and print patterns. No real
  camera, scanner, microphone, print, mask or skilled attacker was involved.
  In the 1.54.0 trials a blend of two people scored above the modality's
  threshold against both of them for palmprint and knuckle (6 of 6), lip
  print and skin texture (5 of 6), toe print and heart sound (4 of 6) and
  several others, because those readers' synthetic captures are similar
  enough to each other that an average still looks like both; whether real
  captures behave the same way is unknown.
- **Tried / Ruled out:** Morphs are reported as a measurement, not a defect,
  because no threshold was set on real morphs.
- **Next step:** Collect consented real captures and real attack samples (a
  phone screen, a printed photo, a recorded voice) with the lab's own
  devices, and run the same trials on them.

## KI-057: The attack screen misses faint patterns and covers eight modalities only

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.54.0; all platforms; the camera modalities.
- **Component:** `biometrics/features/presentation_attack.py`
- **Steps to Reproduce:**
  1. Take a genuine periocular picture and draw a faint regular grid on it at
     a spacing of 9 to 12 pixels (taking 35% off each line pixel).
  2. Run `quality --periocular picture.pgm`.
- **Expected behavior:** The picture is flagged.
- **Actual behavior:** It scores 0.38 to 0.42, below the 0.45 threshold, and
  passes. A dark grid at spacing 9 to 12 scores 0.55 or more and is flagged,
  as is a grid over only part of an enlarged picture (1.54.0). Only iris,
  face, ear, palmprint, periocular, finger vein, palm vein and knuckle are
  screened; the other image modalities are not, because their synthetic
  genuine captures score up to 0.64 on this measure, too close to the
  threshold to screen without turning real people away.
- **Tried / Ruled out:** Searching spacings up to 16 (from 8) and five
  squares instead of one, in 1.54.0, closed the wide-spacing and off-centre
  evasions the trials found. A lower threshold would catch fainter grids
  but would start to flag the genuine captures of the modalities the screen
  does not cover today (up to 0.64), which is why they are left out.
- **Next step:** Measure the screen on real screen replays, prints and real
  genuine captures, choose a threshold from those, and add a second,
  independent check (for example a frequency-domain one) rather than lowering
  this one.

## KI-058: A profile's pictures live inside its record file

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.55.0; all platforms; profiles that keep pictures
  (`enroll`, automatic profiles, Live View).
- **Component:** `biometrics/engine/photo_library.py`,
  `biometrics/identity/identity_store.py`
- **Steps to Reproduce:**
  1. Import several hundred photos of one person into an automatic profile, or
     enrol with many large pictures, with `keep_pictures` on.
  2. Verify or identify that profile.
- **Expected behavior:** Keeping pictures costs nothing when nothing looks at
  them.
- **Actual behavior:** A picture is an attachment inside the profile's JSON
  record, and every load of the record (verify, identify, Live View, the
  Photos window) reads and parses all of it. The limits (40 pictures per
  part, 2 MiB each, 64 MiB per profile) bound this but do not remove it: a
  profile at its limit is a record file larger than 64 MiB (sealing makes the
  stored form larger than the picture), so opening it is slower than opening
  a profile with templates only. Each picture is also sealed on its own, so
  keeping many in one import adds time. Neither cost was measured in
  development: the encryption library is not present there.
- **Tried / Ruled out:** Smaller limits: they would refuse ordinary phone
  photos. Converting to a smaller picture: the tool keeps pictures as they
  were given.
- **Next step:** Keep pictures in their own sealed files next to the record,
  listed by name in the record, so loading a record does not read them; a
  storage change that needs its own migration and release.

## KI-059: Camera pictures from before 1.55.0 are not in exact capture order

- **Reported date:** 2027-01-01
- **Severity:** Low
- **Environment:** Official 1.55.0; the Photos window and `photos list`.
- **Component:** `gui/widgets/live_view.py` (`_keep_photo`),
  `biometrics/engine/photo_library.py`
- **Steps to Reproduce:**
  1. Let Live View follow a face long enough to fill 40 pictures of a part.
  2. Open the profile's Photos window.
- **Expected behavior:** `ear-1` is the oldest picture and the last number the
  newest.
- **Actual behavior:** Live View names its pictures `live-<part>-<slot>` and
  reuses the 40 slots in turn, so after the first 40 a picture's slot no
  longer says how old it is. The library lists these first, in slot order,
  then the pictures kept since 1.55.0 in time order. Live View's pictures are
  also not limited by the 64 MiB profile limit or the 2 MiB picture limit
  (its crops are small).
- **Tried / Ruled out:** Renaming slots into time order: a name carries no
  time. Switching Live View to timestamped names in 1.55.0: it could not be
  run here (no display), and a full library would then interrupt the
  template strengthening that runs in the same step.
- **Next step:** Make Live View keep its pictures through
  `photo_library.keep_picture` in a step that cannot stop template
  strengthening, and test it on a machine with a display and a camera.

## KI-060: The hand finder has only ever seen drawn hands

- **Reported date:** 2027-01-01
- **Severity:** High (for any claim about hands on a real camera)
- **Environment:** Official 1.56.0; Live View with Hand shape or Palm print ticked.
- **Component:** `biometrics/engine/hand_finder.py`, `gui/widgets/live_view.py`
- **Steps to Reproduce:**
  1. Tick Hand shape and Palm print under Scan for in Live View and hold an open
     hand up to a real camera.
- **Expected behavior:** The hand is boxed, followed and read every time.
- **Actual behavior:** Not known. The finder picks out skin colour and then a
  palm with three or more separate fingers on one side. It was built and tested
  on synthetic pictures drawn from the same model as the readers' own samples,
  with a flat skin colour, no shadows, rings, sleeves, creases of its own or
  motion blur, and a forearm narrower than the palm. On those (ten people, three
  turns, places and distances each) all 30 pictures were read and the fingers'
  direction was right to within 1 degree; the palm print matched the same hand in
  29 of 30 comparisons and a different hand in 3 of 405, the hand shape the same
  hand in 30 of 30 and a different hand in none of 405, the two combined 29 of 30
  and none of 405. A drawn silhouette is clean; a real hand's outline against a
  real background is not, so the hand shape in particular is likely to do worse
  on a camera than this. Whether a real webcam, real light, real skin tones and a
  moving hand behave like that is unmeasured. Like the face finder (KI-053) it
  will miss skin much darker or lighter than its colour range, coloured light and
  skin-toned backgrounds. The Live View overlay, rows, enrolment and worker
  thread were exercised against a stand-in for Tk and never on a display.
- **Tried / Ruled out:** A trained detector: it needs model files and real
  training data, and this tree carries neither. Raising `MIN_FINGERS` to four
  would drop the thumb-and-three-fingers hands the finder reads now. Making the
  gaps between the fingers in the silhouette end on one row, as on a flat scan:
  it lowered the same hand's hand-shape score (matched 23 of 30, against 30 of
  30 without it), so the reader was made tolerant of gaps that end a row or two
  apart instead (`GAP_TOLERANCE`).
- **Next step:** On a machine with a display and a camera, hold a hand at a
  range of turns and distances with consent, note every miss, false box and
  wrong name, and set the skin range, ring sizes and thresholds from those; add
  a hand mode to the connection trials and the spoof trials.

## KI-061: A palm print is cut from whichever side of the hand faces the camera

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.56.0; Live View hand enrolment and identification.
- **Component:** `biometrics/engine/hand_finder.py` (`palm_crop`)
- **Steps to Reproduce:**
  1. Show the back of a hand to the camera with the fingers spread.
- **Expected behavior:** No palm print is read, or the reading is marked as the
  back of the hand.
- **Actual behavior:** The hand is found and its palm print is cut and read like
  any other. Nothing tells the palm from the back of the hand. If that is the
  first palm print enrolled for a profile, later palm prints are compared with
  the back of a hand. The hand shape is the same from either side (mirrored), so
  it does not tell them apart either.
- **Tried / Ruled out:** Telling by colour (palm skin is lighter than the back
  of the hand on many people but not all) and by whether the thumb is on the left
  or right (it flips with left versus right hand, not palm versus back): neither
  is reliable alone.
- **Next step:** Ask for the palm (a prompt the first time a hand is enrolled
  and a confirmation before the first palm print is saved), and add a palm-side
  check measured on real hands.

## KI-062: Palm prints read from the camera were compared only with each other

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.56.0; a profile with a palm print enrolled from a
  file or scanner and the same palm read by Live View.
- **Component:** `biometrics/engine/hand_finder.py` (`palm_crop`),
  `biometrics/features/palmprint_features.py`
- **Steps to Reproduce:**
  1. Enrol a palm print from a scanner picture, then show the same palm to
     Live View.
- **Expected behavior:** The camera's palm print matches the scanner's.
- **Actual behavior:** Not shown to. On drawn palms the camera crops matched
  other camera crops of the same hand in 29 of 30 comparisons (KI-060), but
  scored only 0.15 to 0.30 against the palm image they were drawn from, under
  the 0.42 threshold, and in 2 of 6 cases scored higher against the mirror image
  of that palm than against the palm itself. The crop covers
  the central 1.3 palm radii, turned upright and not mirrored, but how that
  lines up with a scanner's framing, and whether it is mirrored the same way, is
  unverified, so a palm enrolled one way and read the other may not match.
- **Tried / Ruled out:** A test asserting the crop scores higher against the
  source palm than against its mirror: it passed for four crops and failed for
  two, so it was not kept. Because the crop comes out the same way every time,
  camera palms still match camera palms.
- **Next step:** Enrol and read the same real palm by scanner and by camera with
  consent, and fix the crop's size, offset and handedness from those.

## KI-063: The appearance readings have only ever seen drawn heads

- **Reported date:** 2027-01-01
- **Severity:** High (for any claim about a real camera)
- **Environment:** Official 1.57.0; Live View with "Read appearance" on; `appearance.measure()`.
- **Component:** `biometrics/engine/appearance.py`
- **Steps to Reproduce:**
  1. Turn on "Read appearance" in Live View (or `biometrics traits read on`) and sit in front of a real camera.
- **Expected behavior:** Eye and hair colour, hair length, facial hair, glasses, smile, teeth, earrings, a nose ring,
  freckles and face width are read as they are.
- **Actual behavior:** Not known. Every reading was built and tested on flat-colour drawn heads and hands, with at
  most added sensor noise, a colour cast, a brightness gain and a 3 x 3 blur. On those, across 315 combinations of eye
  colour (5), hair colour (7), hair length (3) and skin tone (3), eye colour and hair colour were each right 315 times and
  the 30 wrong hair lengths were all gray hair against a gray wall, flagged with a confidence of 0.16. On twelve scenes at
  each of three face sizes (eyes 90, 55 and 42 px apart) every trait was right under sensor noise of 16 levels, a warm and a
  cool cast, and dim and bright light. A 3 x 3 blur removed what is only a few pixels wide: the nose ring at every size, and
  at 42 px also earrings and freckles; at 55 px earrings were also lost under noise plus blur. A real face has shadows,
  specular highlights on glasses, beards that are not one flat colour, hair with a parting and a fringe, make-up, jewellery of
  every size, sunglasses, a hat, a mask, JPEG blocking and the camera's own sharpening and white balance, none of which were
  tried. How often any reading is wrong on real video is unmeasured. In Live View the eyes come from the face finder, which
  found the eyes of three of four drawn heads to within 1 to 3 px and no face at all on the darkest-skinned one (its skin-colour
  range, KI-053), although the readers are right on that head when given its eyes.
- **Tried / Ruled out:** A trained model: it needs model files and real training pictures, and this tree carries neither.
  A fixed skin-colour range for the hairline, which calls blond hair skin: each person's forehead and cheeks are the reference
  instead. Reading the weak traits (earrings, nose ring, freckles) as firmly as the strong: their confidence is capped at 0.3
  to 0.4 and the history treats them as hints.
- **Next step:** With consent, read a range of real people under real light, record every miss and false reading, and set the
  thresholds, confidence ceilings and the weights in `trait_history.WEIGHTS` from those.

## KI-064: The weight guess is a statement about people in general until profiles teach it otherwise

- **Reported date:** 2027-01-01
- **Severity:** High (for anything that treats it as a measurement)
- **Environment:** Official 1.57.0; `biometrics traits show`, Live View's weight guess, `traits learn`.
- **Component:** `biometrics/engine/trait_history.py` (`estimate_weight`, `fit_model`)
- **Steps to Reproduce:**
  1. Let Live View read a person's height for a while, then `biometrics traits show <id>`.
- **Expected behavior:** The weight of the person.
- **Actual behavior:** A guess. A camera cannot see weight. With no profile told a weight, the guess is a body-mass-index
  prior (26.5, sd 5) times the height squared: about 81 kg give or take 15 at 1.75 m, the same for everyone of that height and
  saying nothing about this person's build. With eight or more profiles told a weight (`biometrics traits tell <id> --weight-kg N`)
  a ridge regression on height and face width replaces it, and the interval is its leave-one-out error, widened for a person
  unlike the fitted ones and cut with Student's t. On a simulated population built to contain a relationship between weight, height
  and face width (200 independent training sets, each tested on 100 strangers), the mean error against the prior's 9.4 to 9.6 kg was
  5.9 kg with 8 profiles, 5.6 with 12, 5.2 with 20, 5.1 with 40 and 4.9 with 80; the stated 90% interval held 89% of the time on
  average at 8 and 12 profiles and 90% at 20, 40 and 80 -- but in the worst tenth of training sets only 71%, 77%, 81%, 83% and 85%: a
  small fit can be badly wrong about strangers and the interval cannot know it. An earlier version of this interval used 1.645 and
  held only 79% at 8 profiles and 89% at 80. That proves the method recovers a relationship that exists; it does not show that face
  width says anything reliable about a real person's weight (published work finds only a modest link), that height and face width are
  enough, or that the prior fits children, athletes, or anyone far from average. A wrong weight told to the tool biases every guess
  fitted on it.
- **Tried / Ruled out:** Averaging old guesses for one person to sharpen them: it cannot remove a model's bias, so the guess is
  recomputed from the aggregated measurements and the guesses are kept only as a history. A body-silhouette input (shoulder and
  waist width): a camera picture of a clothed person does not give it without a background model, which is not built.
- **Next step:** With consent, collect real weights against the camera's readings and check whether height and face width add anything
  over the prior; add inputs only if they do.

## KI-065: Height needs a calibrated camera, a standing person facing it, and enough pixels between the eyes

- **Reported date:** 2027-01-01
- **Severity:** Medium
- **Environment:** Official 1.57.0; `biometrics traits calibrate` and Live View.
- **Component:** `biometrics/engine/appearance.py` (`estimate_height`)
- **Steps to Reproduce:**
  1. Run `biometrics traits calibrate` with the camera's real height, tilt and field of view and stand in front of it.
- **Expected behavior:** The person's height.
- **Actual behavior:** The geometry is exact against a pinhole camera (0.000 cm with exact inputs). The inputs are not: the distance to the
  face comes from the pixel distance between the eyes against a typical 63 mm (the real gap varies by about 3.5 mm, 5.5%), the camera's
  height, tilt and field of view are whatever the user typed, and standing stature is taken as the eyes' height plus 11.5 cm (sd 1.2 cm).
  With a realistic eye gap and 0.7 px of error in finding each eye the spread was about 1.1 cm when the calibration was exact; the stated
  uncertainty (4 to 5 cm) is wider on purpose, because it assumes the tilt may be a degree and the camera height 1.5 cm out -- a tilt a degree
  out moves a person 2 m away by about 3.5 cm -- so 98 to 99% of those readings fell inside one stated sd. It assumes the person is standing
  and facing the camera: a seated, stooped or leaning person reads wrong without saying so, and a turned head shortens the gap between the
  eyes. It refuses when the eyes are under 24 px apart: at 1280 x 720 with a 50 degree lens that is a person beyond about 2.6 m (431 of 600
  random positions 1.5 to 3.5 m away refused), at 1920 x 1080 130 of 600.
- **Tried / Ruled out:** Height from the size of the head alone: it needs the distance, which the head cannot give. A ground-plane height
  from the feet: a clothed body cannot be found by skin colour, and no body finder is built.
- **Next step:** Measure real people against the camera at known distances to see how far the typical gap and the three typed numbers are
  really out, and add a way to calibrate from a person of known height instead of typed numbers.

## KI-066: The face detector has only ever seen drawn faces, and reports a wrong box on some faces it misses

- **Reported date:** 2027-01-02
- **Severity:** High (for any claim about a real camera); Medium for the wrong boxes
- **Environment:** Official 1.58.0; Live View and `face_finder.find_faces()` / `find_people()`.
- **Component:** `biometrics/engine/face_detector.py`
- **Steps to Reproduce:**
  1. Open Live View with a real camera and a person wearing glasses, sitting a little off centre, in ordinary light.
- **Expected behavior:** One box on each face, with the eyes on the irises, for every skin tone.
- **Actual behavior:** Not known on a real camera. 1.58.0 finds faces by their eyes instead of by a fixed skin-colour range, and on drawn
  faces (flat colour, ellipse heads, no shadows, highlights or blur) it is much better than 1.57.0: on 150 drawn faces (six skin tones,
  five hair colours, five backdrops, eye spacing 40 to 130 px) it found 146 with the eyes within 2 px of the irises (1.57.0: 77, and none of
  the 50 faces of the two darkest tones; mean eye error 0.8 px against 2.1); every skin tone was found on every backdrop, including a
  wood-coloured one. On a harder held-out set of 150 drawn people (eight backdrops, eight hair colours including platinum and white, random
  skin tones, beards, glasses, bald heads, earrings, 1280 x 720 pictures and two people side by side) it found 100 (67%; 1.57.0: 66, 44%), with
  the eyes 1.3 px out on average (2.3). It is not perfect and the cost is visible:
  - **Wrong boxes.** The held-out set gave 80 extra boxes against 15 for 1.57.0. In 76 of the 80 the face had not been found and a wrong pair
    was reported on it instead (the edge of the hair, a glasses frame, the nostrils); 4 were not near any face. A wrong box is identified like
    a face, and with a vault open Live View starts an automatic profile for a face nobody matches, so wrong boxes can make phantom
    profiles: watch the Automatic Profiles window while this is tried on real people.
  - **Glasses.** 12 of 43 faces wearing glasses were found (1.57.0: 20). The rule that removes a glasses frame also removes the true eyes of
    about 3 percent of plain faces (4 of 150 on the drawn set). Giving the rule an iris test cured those 3 percent and lost most glasses
    (16 of 43 became 8), so it was not kept; the frame of glasses is darker than an iris, so no comparison of irises can tell them apart.
  - **Small faces.** 13 of 22 faces with the eyes 40 px apart or less were found; between 16 and 24 px it is reliable on some drawings and
    not on others, and under 16 it does not look.
  - **False faces.** A cartoon of two dark dots on a skin-coloured oval, and a drawn, textured hand (the gaps between its fingers), are called
    faces (the hand's irises score 4.2; the irises of very dark skin score 6 to 9, so no threshold separates them). The test for it is
    recorded as an expected failure.
  - **Darker skin** has weaker irises (about 120 on pale skin, 30 on dark, 6 to 9 on very dark), so the checks that depend on them work least
    well where they matter most; the held-out set found 5 of 7 faces of the darkest tone and 8 of 12 of the next.
  A real face has shadows, highlights on glasses, hair with a parting and fringe, beards that are not one colour, make-up, a hat, a mask and
  the camera's own sharpening, none of which were tried. How often it finds or invents a face on real video is unmeasured.
- **Tried / Ruled out:** A trained detector: no model files or real training pictures here. A fixed skin-colour range for the search (1.57.0):
  it cannot cover every skin tone at once. An absolute iris-strength threshold for reporting a face: it lost 21 true faces to remove 17 false
  ones. Requiring a face to persist for some frames before a profile is made from it: the wrong pair on a still face repeats identically, so it
  would only remove flicker. Searching the whole picture in every frame: about 200 ms at 640 x 480, 350 ms at 1280 x 720 and 700 ms at 1920 x 1080 with a large face in it
  (pure Python, one core), so Live View now searches in full about every 0.8 s, on a worker thread, and follows the known eyes (7 to 44 ms) in between.
- **Next step:** With consent, read real people under real light with glasses, beards, hats and masks; record every miss and wrong box; add a
  second, independent check on a reported face (for example the face reader's own score on its crop) before Live View may start a profile from it.

## KI-067: The overlay has only been drawn in previews and tested for geometry

- **Reported date:** 2027-01-02
- **Severity:** Low
- **Environment:** Official 1.58.0; Live View on a real display.
- **Component:** `gui/widgets/overlay.py`, `gui/widgets/live_view.py` (`_paint`)
- **Steps to Reproduce:**
  1. Open Live View on a real display with two or three people, one holding up a hand, on a busy or very bright background.
- **Expected behavior:** Every face and hand has corner brackets, a name chip and a short column of readings beside it; nothing is written over a
  face; no two chips or columns overlap; colour means a state; and each column is clearly its own face's.
- **Actual behavior:** The overlay is worked out as plain data with no window (`overlay.build`) and was developed on rasterised previews of drawn
  faces and tested for geometry (no text on a face, no overlaps between chips, columns and brackets, everything inside the picture, a crowd still
  laid out). It has never been drawn on a real display. Text is measured by an estimate unless Tk's own font measure is passed, so chips are a
  little roomy; overlaps are avoided between the overlay's own rectangles, not against the picture's content, so a busy background can still make
  a chip hard to read. A readings column that lands in the gap between two faces was read as belonging to the nearer one; 1.58.0 outlines each
  column and gives it a strip in its owner's colour, but whether that is enough to read at a glance has not been tried by a person looking at it.
- **Tried / Ruled out:** A caption written on every part (1.57.0): it put "brows & eyelids: Ana 80%" and "irises: Ana 71%" over the eyes and over
  each other. One colour per kind of part: the picture read as a rainbow, so colour now means a state.
- **Next step:** Look at it on the Surface with real people and a real hand and record what is hard to read.

## KI-068: The typing profile has only been tried on simulated typists

- **Reported date:** 2027-01-02
- **Severity:** High (for any claim about people)
- **Environment:** Official 1.58.0; the Typing profile window, `biometrics typing ...`.
- **Component:** `biometrics/engine/typing_profile.py`, `gui/widgets/typing_window.py`
- **Steps to Reproduce:**
  1. Learn two real people's typing in the window (a few hundred keystrokes each), then let one of them type in it and watch who it says.
- **Expected behavior:** Whoever types is named, the answer gets surer as they keep typing, and a stranger is called "not like any profile".
- **Actual behavior:** Not known on people. The profile keeps, for each key, how long it is held, for common letter pairs and every pair of fingers
  how long it takes to get from one key to the next, the overall speed and how often the person corrects, as running statistics -- never the text
  or the order of keys. On simulated typists (each with their own speed, hold time, per-key and per-pair habits and noise, all drawn from one random
  family) the answer was right for 96 to 100 percent of 100 to 1,600-key stretches with four or eight typists enrolled on 1,500 keys each, and
  "probably" was right every time it was said but once (96 percent with four typists at 400 keys); it said "probably" for 75 to 83 percent of
  100-key stretches and 92 to 100 percent from 200. Strangers were named in 0 percent of tries up to 800 keys and in 17 percent at 1,600 keys.
  A change of typist was followed in 200 to 300 keys on average (1.58.0; before that the old leader's lead was not overturned even after
  1,000), with no false change in 450 stretches of the same typist. Real typing depends on the text (common words are fast), the keyboard and
  layout, posture, fatigue and whether the person is thinking; real people will be harder to tell apart than simulated ones, and the
  confidence is not a measured error rate. The statistics are per keyboard layout and per keyboard: a laptop profile does not carry over to a
  mechanical keyboard. It can be copied by a program that replays the timings: it is a soft signal, not a lock. Letter-pair timings say
  something about which pairs a person types (their language) though not what they typed; the profile is sealed with the keyring like a
  template.
  "Leave it running in the background" means the window: it reads the keys of its own text box only. It does not listen to other programs, by
  design -- reading every program's keys is an operating-system hook and turns a lab tool into something that watches everything a person
  types; it has not been built.
- **Tried / Ruled out:** Learning from a fixed phrase (the existing keystroke reader): two samples must be the same keys in the same order, which
  free typing never is. Adding up the log-likelihoods without forgetting: the lead built on one typist is not overturned by another in any
  reasonable time. Forgetting faster: it lets a run of unlucky stretches flip the answer for the same typist. A separate judgment of the last three
  stretches, replacing the evidence only when they name someone else with at least 99 percent, followed real changes and produced no false ones.
- **Next step:** With consent, record real typists over several days on real keyboards, measure the error rate of "probably", and set the
  tempering and the forgetting from that.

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
| KI-033 | Video matching drops when the face is framed 2 pixels differently | Fixed in Official 1.16.0. compare() tries half-cell shifts around the best whole-cell one. The test clip moved 2 pixels now scores 0.81 to 0.84 (was 0.72 to 0.74, threshold 0.75), 3 pixels 0.83, and 2 pixels both ways 0.75; other people scored 0.54 to 0.69, as before. The synthetic video generator now frames captures up to 2 pixels apart again. |
| KI-005 | Existing-record metadata changes can break payload authentication | Fixed in 1.10.6 (`LTS-2028-1.3-COR-17`). An update stores the supplied label and kind with the new payload; a JSON update over a file record also drops the file's plaintext name, size, and SHA-256. A record an earlier release left unreadable is not repaired. |
| KI-006 | Bulk chunk size was never validated | Fixed in 1.10.3 (`LTS-2028-COR-10`). |
| KI-007 | Biometrics GUI can hide legitimate attachment names | Fixed in 1.10.6 (`LTS-2028-1.3-COR-18`). The list hides `<bundle>.chunkN` only when `<bundle>.manifest` exists (`visible_attachment_names()` in `biometrics/engine/bulk_attachments.py`). |
| KI-011 | Deleting or replacing a Vault bulk bundle leaves its old chunk records behind | Fixed in 1.10.6 (`LTS-2028-1.3-COR-19`). A replacement removes the previous bundle's chunks after the new bundle is stored, and `vault delete <manifest id>` deletes the chunks and then the manifest. Chunks left by earlier releases: KI-015. No desktop delete: KI-014. |
| KI-012 | Replacing a Biometrics bulk attachment with a smaller one leaves stale chunks behind | Fixed in 1.10.6 (`LTS-2028-1.3-COR-20`). Attaching under an existing name removes every `<name>.chunkN` the new manifest does not list, and removing a bundle removes every `<name>.chunkN`, including those left by earlier releases. |
| KI-008 to KI-010 | Keyring KDF not memory-hard; v2 envelope not nonce-misuse resistant; randomness without BSR2 Alpha 4 hardening | Not present since 1.10.0, which takes its encryption from BSR2 Alpha 4 (`LTS-2028-SEC-4` to `LTS-2028-SEC-6`); they remain open in LTS-2028 1.3.x. |
| KI-016 | Decrypted output files are written with default permissions | Fixed in 1.10.8 (`LTS-2028-1.3-SEC-9`, `LTS-2028-1.3-SEC-10`). Decrypted files are written atomically and owner-only, and restored bundle files are created exclusively and owner-only. Windows and files written earlier: KI-020. |
| KI-017 | Restoring a bundle replaces existing files without asking | Fixed in 1.10.8 (`LTS-2028-1.3-COR-22`). A restore that would replace any existing file is refused before anything is written. Single-file decrypts: KI-018. |
