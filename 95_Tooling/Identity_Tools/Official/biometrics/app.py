"""
File: biometrics/app.py

Purpose
-------
Biometrics command-line interface: enroll, verify, inspect, and manage
identities, plus attach/extract arbitrary files -- including whole folders and
drives, stored as fixed-size sealed chunks -- on an identity,
independent of the biometric modality system.

Public interface:
- class AppError(ValueError) -- Raised for user-facing CLI failures (bad
  arguments, missing files).
- command_make_samples(args)
- command_fuzz(args) -- Fuzz readers and matchers; exit 1 on findings.
- command_spoof_trials(args) -- Try to fool each reader; exit 1 on defects.
- command_photos(args) -- List or export a profile's sealed pictures.
- command_typing(args) -- Learn a typing recording into a profile, say whose a recording is, or show a profile's typing.
- command_traits(args) -- Calibrate the camera, switch trait reading on, show a profile's look history, tell it
  what is true, or fit the weight model from every profile.
- command_unlock(args) -- Clear an identity's failed-attempt lockout.
- command_make_dataset(args) / command_check_dataset(args) -- Write a
  synthetic data set, and check one against its manifest
  (biometrics/samples/dataset.py).
- command_enroll(args)
- command_verify(args)
- command_quality(args) -- Run the enrolment quality checks and attack
  screen on captures without enrolling.
- command_evaluate(args) -- Error rates and a suggested threshold for one
  modality on a folder of a lab's own captures.
- command_benchmark(args) -- Single-modality, combined and attack-screen
  error rates on synthetic people (biometrics/engine/benchmark.py).
- command_inspect(args)
- command_list(_args)
- command_migrate(args) -- Re-encrypt the keyring and every identity record
  with the current BSR2 formats after confirmation.
- command_delete(args)
- command_probe_video(args)
- command_record_video(args)
- command_attach(args) -- Attach an arbitrary file (any extension, or none at
  all) to an already-enrolled identity. The file's contents are never
  inspected, parsed, or assumed to be any particular format -- exactly the raw
  bytes on disk are sealed. Files larger than one chunk (8 MiB by default)
  are stored as a chunked bundle.
- command_attach_paths(args) -- Attach any combination of files, folders,
  and/or drive roots to an identity as ONE bundle, zipping them first
  (preserving relative structure) and storing the zip as fixed-size sealed
  chunks.
- command_extract_attachment(args) -- Decrypt a previously attached file
  straight back to disk, byte-for- byte identical to what was originally
  attached. Automatically detects and reassembles a chunked bundle if one
  exists under this name.
- command_restore_paths(args) -- Decrypt and unzip an attach-paths bundle back
  into a real directory tree.
- command_remove_attachment(args) -- Remove a named attachment (or bulk bundle)
  from an identity.
- build_parser()
- main(argv=None)

Design notes:

This module is the single entry point that wires together every other piece of
``biometrics/``: it loads/unlocks a keyring for the master key, generates or
locates sample/probe files, calls into ``engine.enrollment`` and
``engine.verification``, persists identity records via
``identity.identity_store.IdentityStore``, and writes audit reports via
``reports.report_writer``. Individual modules stay unit-testable on their own;
this file is where a human actually drives them from a terminal.

LIVENESS GATE: --allow-static (on both `enroll` and `verify`) bypasses the
video-modality liveness gate added in biometrics.features.liveness. Without it,
enrolling or verifying a --video source that shows no genuine frame-to-frame
motion (a static photograph, or a hand-built all-identical- frame clip) is
refused/reported as a non-match.

UNLOCK THROTTLING (since 1.3.7 on LTS-2028, 1.9.0 on Official): keyring unlock
(the passphrase prompt in
_unlock_keyring()) is enforced through biometrics.identity.keyring_access,
which persists crypto.throttle.AttemptLimiter state directly inside
keyring.json and refuses an unlock attempt outright once the attempt budget is
exhausted -- before BSR2's slow KDF is even run. This is the identical policy
gui.tabs.tab_biometrics.BiometricsTab._ensure_keyring() enforces, so neither
interface can be used to bypass throttling the other interface would apply.

Invoked either directly (``python biometrics/app.py ...``) or through the
unified dispatcher (``python cli.py biometrics ...``, which sets ``sys.argv``
and calls :func:`main`).

Communication / relationships
-----------------------------
Depends on (project modules):
- crypto.encryption (crypto/encryption.py) -- MIGRATION_NOTICE
- crypto.errors (crypto/errors.py)
- biometrics.identity.encryption_migration
  (biometrics/identity/encryption_migration.py)
- biometrics.config.settings (biometrics/config/settings.py)
- biometrics.engine.enrollment (biometrics/engine/enrollment.py)
- biometrics.engine.attempt_guard, benchmark, evaluation, fusion, fuzzing,
  photo_library, spoof_trials, verification; appearance, trait_history, typing_profile (biometrics/engine/)
- biometrics.samples.dataset, sample_generator (biometrics/samples/)
- biometrics.features.capture_quality, presentation_attack
  (biometrics/features/)
- biometrics.engine.modalities (biometrics/engine/modalities.py)
- biometrics.capture.acquire, plans, connection_trials (biometrics/capture/; record,
  connection-trials)
- biometrics.engine.verification (biometrics/engine/verification.py)
- biometrics.engine.attachments (biometrics/engine/attachments.py)
- biometrics.engine.bulk_attachments (biometrics/engine/bulk_attachments.py)
- biometrics.identity.keyring_access (biometrics/identity/keyring_access.py)
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
- biometrics.identity.identity_store (biometrics/identity/identity_store.py)
- biometrics.reports.report_writer (biometrics/reports/report_writer.py)
- common.atomic_io (common/atomic_io.py)
- crypto.keyring (crypto/keyring.py)
- biometrics.codecs.video (biometrics/codecs/video.py)
Standard library: argparse, getpass, json, pathlib, sys.
Imported by:
- cli.py
Covered by tests: biometrics/tests/test_video_support.py,
tests/test_cli_dispatcher.py, biometrics/tests/test_new_modalities_flow.py,
biometrics/tests/test_enrolment_checks_flow.py,
biometrics/tests/test_evaluation.py.

Settings / parameters
---------------------
- KEYRING_FILE_NAME = "keyring.json"
- MAX_CHUNK_MB = 15
- MODALITY_OPTIONS -- (modality, help) for the fifty modality options of
  enroll, verify and quality, in the order --help lists them. _flag() turns a name
  into its option: an underscore becomes a hyphen, so hand_geometry is
  --hand-geometry (stored as args.hand_geometry).

Commands (each takes the options listed under it):
- make-samples -- generate synthetic test samples.
  - seed (positional): deterministic seed for generation.
  - --modalities: one or more of breath, dna, ear, ecg, face, finger_vein,
    fingerprint, gait, hand_geometry, iris, keystroke, knuckle, palm_vein,
    palmprint, periocular, saliva, signature, video, voice; default is all
    fifty. Files are named <seed>_<modality> with .wav, .pgm, .brvid or .csv.
  - --output-dir: optional; default is the samples folder from
    biometrics/config/settings.py (data/samples).
- record-video -- generate a synthetic video capture file.
  - output (positional): output .brvid path.
  - --seed (default video-capture).
  - --frames: integer; default 10 (sample_generator.DEFAULT_VIDEO_FRAME_COUNT).
  - --frame-rate: integer; default 5
    (sample_generator.DEFAULT_VIDEO_FRAME_RATE).
- probe-video -- print BRVID file header metadata.
  - path (positional).
- enroll -- enroll a new identity.
  - identity_id: the identity's id.
  - --label (required).
  - --voice: path to a WAV file.
  - --fingerprint: path to a PGM/PNG image.
  - --video: path to a BRVID file.
  - --iris: path to a PGM/PNG eye image.
  - --face: path to a PGM/PNG front-facing face crop.
  - --ear, --palmprint, --hand-geometry: PGM/PNG side-view ear crop, centre
    of the palm, flat right-hand silhouette.
  - --gait: BRVID clip of the person walking past a still camera.
  - --signature, --keystroke: CSV pen-tablet recording (t_ms,x,y,pressure)
    and key timings (key,down_ms,up_ms).
  - --dna, --saliva, --breath: CSV STR profile (locus,allele_1,allele_2),
    saliva spectrum (wavenumber,intensity) and electronic-nose recording
    (time_s then one column per sensor). Nothing here reads these from a
    device; see biometrics/README.md.
  - --periocular, --finger-vein, --palm-vein: PGM/PNG eye-region crop and
    near-infrared finger and palm images.
  - Every modality option takes one to five paths (or can be repeated), all
    captures of the same person, enrolled into one template.
  - --allow-static (flag, off by default): skip the video liveness gate and
    allow enrolling a static (no-motion) clip.
  - --allow-low-quality (flag, off by default): enrol captures that fail the
    quality check.
  - --skip-attack-check (flag, off by default): do not screen camera
    captures for screen or print patterns.
  - --keep-pictures / --no-keep-pictures (flags, neither by default): also
    seal each picture among the captures onto the profile (up to 40 per
    modality, 2 MiB each), or seal only the templates. With neither, the
    keep_pictures setting (biometrics/engine/profile_storage.py) decides, and
    it is off until a lab turns it on. The original files are left as they
    are.
- verify -- verify a probe against an enrolled identity.
  - identity_id: the identity's id.
  - --voice: path to a WAV file.
  - --fingerprint: path to a PGM/PNG image.
  - --video: path to a BRVID file.
  - --iris, --face, --ear, --palmprint, --hand-geometry, --gait,
    --signature, --keystroke, --dna, --saliva, --breath, --periocular,
    --finger-vein, --palm-vein: as for enroll, one path each.
  - Prints one line per modality (with the winning capture when the template
    holds several); face adds a line of per-region scores (brows, left_eye,
    right_eye, nose, mouth); then the combined score and the overall result.
  - --any-match (flag, off by default): accept if any one requested modality
    matches, instead of requiring all.
  - --fusion (flag, off by default; not with --any-match): decide on the
    weighted combined score (biometrics/engine/fusion.py).
  - --allow-static (flag, off by default): skip the video liveness gate and
    score a static (no-motion) clip anyway.
  - --skip-attack-check (flag, off by default): do not screen camera probes.
  - --clearance standard|elevated|high (default standard; not with
    --any-match): above standard, the combined decision decides and needs
    several independent modalities (fusion.CLEARANCE_LEVELS).
  - --calibration FILE: use calibrated likelihood-ratio fusion.
  - --reject-replays (flag; always on above standard clearance): refuse a
    probe file presented before for this identity, or one whose features
    equal an enrolment capture's, or score 0.998 or more against it (a copy
    altered too little to be a new capture).
  Every verify goes through verification.verify_guarded and is counted by
  biometrics/engine/attempt_guard.py before it is judged: after 5 attempts
  without a match in 15 minutes the identity is locked out for 15 minutes,
  doubling on each further lockout up to a day. The state is
  settings.ATTEMPT_FILE_NAME in the data folder, shared with the desktop.
- unlock -- clear an identity's lockout; asks for the keyring passphrase.
- fuzz -- feed damaged and random input to every reader, quality check,
  attack screen and compare() (biometrics/engine/fuzzing.py); exits 1 if
  anything fails the wrong way. --modalities, --iterations (200), --seed,
  --time-limit (5 s), --workers (1; one modality per process), --report-json.
- typing learn ID_OR_NAME FILE / typing identify FILE / typing show ID_OR_NAME -- a person's typing rhythm from free text:
  FILE is ``key,down_ms,up_ms`` lines (at most 1 MiB and 20000 events). learn adds at least 60 keystrokes to the profile's sealed
  statistics; identify compares a recording with every profile that has learned 300 keystrokes and prints the posterior, the fit and
  "Probably X", "Unsure" or "Not like any profile" (biometrics/engine/typing_profile.py). All three ask for the passphrase.
- traits calibrate --camera-height-cm H --pitch-deg P --vfov-deg F | --clear; traits read on|off; traits show
  ID_OR_NAME; traits tell ID_OR_NAME [--weight-kg N] [--height-cm N] [--trait NAME=VALUE ...] [--forget NAME ...];
  traits learn -- the camera's look-readings of a profile (biometrics/engine/appearance.py, trait_history.py).
  calibrate and read only change settings; show, tell and learn ask for the passphrase, because the history is sealed
  on the profile. show lists each trait with how sure it is and how many times it was seen, and a weight guess with
  its interval and basis; tell records a real weight, height or trait (a known weight is what teaches the weight model);
  learn fits the weight model across every profile told a weight and the camera's height correction from every profile
  told a height, and reports how wrong it expects to be.
- photos list [ID_OR_NAME] / photos export ID_OR_NAME OUTPUT_DIR [--part P ...]
  -- a profile's sealed pictures (biometrics/engine/photo_library.py), for an
  enrolled identity or an automatic profile, found by id or exact name.
  list shows each part and its pictures numbered in the order taken
  (ear-1, ear-2, ...); with no profile it shows which profiles have any.
  export asks for the passphrase and writes the pictures, opened, to
  OUTPUT_DIR/<profile name>/<part>/<part>-<n>.<ext>; it refuses a folder
  that already holds something, and the files it writes are not encrypted.
- spoof-trials -- try to fool every reader the way a person holding a
  captured sample would (biometrics/engine/spoof_trials.py): the enrolled
  capture and altered copies of it, blends of two people, empty and foreign
  probes, and screen and print attacks. --modalities, --people (6),
  --captures (3), --seed, --workers (1), --report-json; exits 1 on defects.
- quality -- check captures without enrolling; the same modality options as
  enroll. Prints OK or PROBLEM with the measures for each file; exits 1 if
  any file has a problem.
- evaluate -- measure error rates on a lab's own captures.
  - modality, data_dir (positional): data_dir holds one sub-folder of
    captures per person.
  - --threshold: report rates here (default: the modality's).
  - --target-far: false accept rate to suggest a threshold for (default
    0.01).
  - --max-impostor-pairs: sample impostor pairs down to this (default 20000).
  - --curve-csv, --report-json: optional output files.
  - --calibration-out FILE: add the modality's score model to a fusion
    calibration file.
- make-dataset -- write a synthetic data set in the evaluate layout.
  - output_dir (positional; must be new or empty), --modalities (default
    all fifty), --people (10), --captures (3), --seed, --no-attacks.
- check-dataset -- re-hash a data set against its manifest; exits 1 on any
  missing or changed file.
- benchmark -- error rates on synthetic people: each modality alone, every
  decision rule and clearance level together, and the attack screen.
  - --modalities (any of the fifty; default BENCHMARK_DEFAULT_MODALITIES,
    the six fast ones),
    --people (20), --captures (3), --seed, --target-far (0.001),
    --no-attacks, --report-json, --calibration-out.
- devices -- list the built-in connectors and the serial ports scanners may
  be on; --detect (or --discover) runs the Brisart Auto Detector -- cameras,
  Brisart Stream devices and serial ports on this computer, --network
  also on the local network (--seconds to wait). Any --stream option
  accepts auto, auto:NAME, auto-network or auto-network:NAME to connect to a
  found device, or camera:N for this computer's camera N. --cameras lists
  the computer's cameras; --serve-camera N shares one as a Brisart Stream.
- import-image -- convert a photo to a grayscale capture: baseline and
  progressive JPEG (EXIF rotation applied), PNG of any colour type, BMP,
  Netpbm. --crop LEFT,TOP,WIDTH,HEIGHT in the original photo's pixels,
  --max-side (1024, area-averaged), --max-decode-pixels (1,500,000).
- import-video -- a Motion-JPEG AVI file, or a folder of numbered still
  images, to BRVID002; --seconds (10), --fps (10), --max-side (640),
  --spectrum.
- capture -- --connector SPEC (a built-in connector name or a lab's
  connector file, with --connector-arg KEY=VALUE, optionally
  --tag-key-file), --camera URL (short for the http-camera connector,
  hardware/connectors/http_camera.py: a camera's http:// snapshot or MJPEG
  URL), --stream SOURCE (Brisart Stream frame records from a lab's
  program, hardware/connectors/brisart_stream.py) or --from-folder DIR
  (hardware/cameras/folder_watch.py). A still by
  default (--skip 10 frames first, --crop, --max-side); --clip SECONDS with
  --fps writes BRVID002 in the frames' own spectrum and bit depth,
  timestamps kept. --spectrum tells the http-camera connector what its
  camera sees.
- scan -- read one barcode/QR code; --port stdin (keyboard-wedge, default)
  or a serial port, --baud (9600), or --connector SPEC with --connector-arg
  for any line connector, or --stream SOURCE; --require-identifier.
  Prints JSON.
- read-card -- read one card through --stream SOURCE or --connector SPEC
  (--connector-arg, --tag-key-file). Prints the UID, technology and data
  length as JSON.
- record OUTPUT --modality NAME [--stream SOURCE | --connector SPEC] --
  capture any biometric the way its plan says (biometrics/capture/plans.py,
  run by biometrics/capture/acquire.py): pictures, clips, sensor
  recordings, sweeps and sounds. Without --stream or --connector the
  plan's own connector is used (openbci-cyton for EEG, sensor-lines for
  pulse, ECG, grip and the electronic nose, microphone for voice, heart
  sounds and ear echo, the camera for the rest), with --connector-arg
  overriding its settings (port=COM5, seconds=30). The capture is kept
  only if the modality's reader and the quality checks accept it.
  --how prints the plan instead. --tag-key-file.
- connection-trials [--modality NAME ...] [--trials N] [--workers W]
  [--seed S] [--min-rate R] [--report-json PATH] -- mock connection trials
  through each biometric's driver (biometrics/capture/connection_trials.py);
  exit code 1 if any biometric connects in less than R (0.8) of its trials
  or has any wrong outcome.
- connector-check SPEC -- run the conformance checks on a connector
  (brisart-stream with --connector-arg source=... kind=frame|line|card|samples):
  --reads (5), --connector-arg, --tag-key-file, --report-json. Exit code 0
  only when every check passed.
- badge link ID (--code C | --port P | --connector SPEC | --card-connector
  SPEC | --stream SOURCE | --card-stream SOURCE, with --connector-arg and
  --baud) / badge unlink ID / badge list --
  badges stored as keyed hashes (biometrics/engine/badges.py, file
  BADGE_FILE_NAME). verify takes --badge-code, --badge-port,
  --badge-connector, --badge-card-connector, --badge-stream or
  --badge-card-stream instead of an ID; the badge
  only selects the identity, biometrics still decide.
- inspect -- show a non-secret summary of one identity.
  - identity_id: the identity's id.
- delete -- delete an enrolled identity.
- auto-profiles PATH... -- sort unlabelled photos, WAV/CSV recordings and
  video clips (files or folders) into profiles; which modality a file holds
  comes from its suffix and a modality word in its name or folder
  (auto_profiles.modality_for). With --create, people nobody enrolled get
  new numbered profiles in the automatic-profile store
  (profile_storage); --by-folder treats each person's folder as one person;
  --strengthen adds matched files to existing templates; --dry-run shows the
  plan without saving; --purge deletes every automatic profile (auto-NNNN) in
  both stores; --keep-pictures / --no-keep-pictures seal, or do not seal, a
  copy of each photo onto the profile it is filed under (with neither, the
  keep_pictures setting decides, off until a lab turns it on).
- attach -- attach an arbitrary file (any extension, or none) to an identity.
  - identity_id: the identity's id.
  - file_path (positional).
  - --name: attachment name to store it under; defaults to the file's own name.
- attach-paths -- attach any combination of files/folders/drive roots as one
  bundle.
  - identity_id: the identity's id.
  - name (positional): bundle name to store it under.
  - paths (positional, one or more): one or more file, folder, or drive root
    paths.
  - --chunk-mb: integer, MiB per chunk; default 8; must be 1..15 (KI-006,
    fixed in 1.10.3 as LTS-2028-COR-10).
- extract-attachment -- decrypt an attached file (or bundle) back to disk.
  - identity_id: the identity's id.
  - name (positional).
  - output_path (positional).
- restore-paths -- decrypt and unzip an attach-paths bundle into a real
  directory tree.
  - identity_id: the identity's id.
  - name (positional).
  - output_dir (positional).
- remove-attachment -- remove a named attachment (or bundle) from an identity.
  - identity_id: the identity's id.
  - name (positional).
  - --no-unlock (flag, off by default): skip unlocking if this is definitely
    not a chunked bundle.
- list -- list all enrolled identities.
  - no options of its own.

Edge cases
----------
- _unlock_keyring() prints a one-line notice to stderr after a successful
  unlock when the data directory still needs encryption migration; the
  command itself carries on with the previous encryption.
- command_migrate() returns 1 without changing anything when the operator
  declines, and returns 0 with "biometrics data already uses the current
  encryption." when there is nothing to migrate. Items it could not migrate are
  printed as warnings.
- main() returns 3 and prints "error: Encryption not found: ..." when a
  command needs encryption and BSR2 is not linked.
- _load_or_create_keyring() raises AppError: "passphrases did not match."
- _unlock_keyring() raises AppError.
- command_enroll() raises AppError: "identity {...} already exists; use
  'verify' or delete it first before re-enrolling."
- command_enroll() and command_verify() raise AppError: "at least one of
  --voice, --fingerprint, ... --breath is required." (every modality option
  listed) before the keyring is loaded, so no passphrase is asked for first.
- command_enroll() raises AppError.
- command_verify() raises AppError.
- command_inspect() raises AppError.
- command_probe_video() raises AppError when the file is missing, unreadable,
  or not a valid BRVID file.
- command_record_video() creates missing parent directories of the output
  path, and raises AppError when the file cannot be written or the frame
  count or frame rate is invalid.
- command_attach() raises AppError.
- command_attach() raises AppError: "no file found at {...}."
- command_attach_paths() raises AppError: "--chunk-mb must be between 1 and
  {...}." before the keyring is loaded or unlocked.
- command_attach_paths() raises AppError.
- command_extract_attachment() raises AppError.
- command_restore_paths() raises AppError.
- command_remove_attachment() raises AppError.
- Run as a script, the process exit status is main()'s return value (via
  ``raise SystemExit(main())``).
- _unlock_keyring(): translates keyring_access.KeyringAccessError into
  AppError; other exceptions may still propagate.
- command_attach(), command_extract_attachment(): translates
  (attachment_engine.AttachmentError, bulk_attachments.BulkAttachmentError)
  into AppError; other exceptions may still propagate.
- command_attach(), command_attach_paths(), command_extract_attachment(),
  command_inspect(), command_remove_attachment(), command_restore_paths(),
  command_verify(): translates IdentityStoreError into AppError; other exceptions may still propagate.
- command_attach_paths(), command_restore_paths(): translates
  bulk_attachments.BulkAttachmentError into AppError; other exceptions may still propagate.
- command_enroll(): translates enrollment.EnrollmentError into AppError; other
  exceptions may still propagate.
- command_list(): catches IdentityStoreError and handles it in place; it does
  not propagate to the caller.
- command_verify(): translates verification.VerificationError into AppError;
  other exceptions may still propagate.
- main(): catches AppError and handles it in place; it does not propagate to
  the caller.

Known limitations
-----------------
- See biometrics/features/liveness.py's module docstring for exactly what this
  gate does and does not detect.
- Security rests on BSR2, a custom research construction that has not been
  independently audited (see docs/SECURITY.md); do not treat it as a
  replacement for vetted, audited cryptography.
- Only record-video and probe-video are exercised through main() by tests;
  every other command is verified only by running it, so check changes
  manually.

Examples
--------
::

    python -m biometrics.app --help
    python -m biometrics.app make-samples --help
    python -m biometrics.app record-video --help
    python -m biometrics.app probe-video --help
"""

import argparse
import getpass
import json
import sys
import time
from pathlib import Path

from biometrics.config import settings
from biometrics.engine import (appearance, attempt_guard, benchmark, enrollment, evaluation, fusion, fuzzing,
                               modalities, photo_library, spoof_trials, trait_history, typing_profile, verification)
from biometrics.engine import attachments as attachment_engine
from biometrics.engine import bulk_attachments
from biometrics.engine import catalogue
from biometrics.features import capture_quality, experimental_signal_features, presentation_attack
from biometrics.identity import encryption_migration, keyring_access
from biometrics.identity.identity_record import public_summary
from biometrics.identity.identity_store import IdentityStore, IdentityStoreError
from biometrics.reports import report_writer
from biometrics.samples import dataset, sample_generator
from common.atomic_io import (
    SENSITIVE_FILE_MODE,
    atomic_write_bytes,
    atomic_write_json,
    warn_if_permissive,
)
from crypto import encryption
from crypto.errors import EncryptionNotFoundError
from crypto.keyring import Keyring

KEYRING_FILE_NAME = "keyring.json"

# The largest --chunk-mb attach-paths will accept, the same ceiling as
# `vault encrypt-paths`. Each chunk is sealed and attached whole in memory;
# 15 MiB keeps every chunk a single v3 sealed message (limit 16 MiB) and bounds
# that per-chunk cost.
MAX_CHUNK_MB = 15


class AppError(ValueError):
    """Raised for user-facing CLI failures (bad arguments, missing files)."""


# ------------------------------------------------------------------- keyring
def _keyring_path() -> Path:
    settings.ensure_data_dirs()
    return settings.DATA_DIR / KEYRING_FILE_NAME


def _load_or_create_keyring() -> Keyring:
    """Load the on-disk keyring, or create a new one on first run.

    A newly created keyring's recovery code is printed once to stderr, since
    it is never stored in recoverable form and this is the only chance the
    operator has to see it.

    The keyring file itself is written with owner-only permissions
    (SENSITIVE_FILE_MODE) on POSIX platforms, since it holds the BSR2-wrapped
    master key for every enrolled identity. Loading an existing file checks
    its permissions and prints an advisory to stderr if it is more
    permissive than that -- see this module's Fix 1 note and
    common/atomic_io.py's warn_if_permissive docstring.
    """
    path = _keyring_path()
    if path.is_file():
        with open(path, "r", encoding="utf-8") as handle:
            state = json.load(handle)
        warn_if_permissive(path, label="biometrics keyring")
        return Keyring(state)
    print(
        "No keyring found; creating a new one for this biometrics data directory.",
        file=sys.stderr,
    )
    passphrase = getpass.getpass("Set a new biometrics passphrase: ")
    confirm = getpass.getpass("Confirm passphrase: ")
    if passphrase != confirm:
        raise AppError("passphrases did not match.")
    keyring, recovery_code = Keyring.create(passphrase)
    atomic_write_json(path, keyring.to_state(), file_mode=SENSITIVE_FILE_MODE)
    print(
        "\nSAVE THIS RECOVERY CODE NOW. It is shown only once and cannot be "
        f"recovered later:\n\n    {recovery_code}\n",
        file=sys.stderr,
    )
    return keyring


def _unlock_keyring(keyring: Keyring) -> bytes:
    if keyring.is_unlocked:
        return keyring.master_key
    passphrase = getpass.getpass("Biometrics passphrase: ")
    try:
        master_key = keyring_access.unlock_with_passphrase(keyring, _keyring_path(), passphrase)
    except keyring_access.KeyringAccessError as exc:
        raise AppError(str(exc)) from exc
    if encryption_migration.needs_migration(keyring, _store()):
        print(
            "note: this biometrics data still uses the previous encryption; run "
            "'biometrics migrate' to re-encrypt it.",
            file=sys.stderr,
        )
    return master_key


def command_migrate(args) -> int:
    path = _keyring_path()
    if not path.is_file():
        raise AppError(f"no biometrics keyring found at {path}.")
    keyring = _load_or_create_keyring()
    store = _store()
    if not encryption_migration.needs_migration(keyring, store):
        print("biometrics data already uses the current encryption.")
        return 0
    print(encryption.MIGRATION_NOTICE, file=sys.stderr)
    print(
        "\nIf the keyring's recovery code uses the previous encryption, a new "
        "one is issued and shown once; the old code will stop working.",
        file=sys.stderr,
    )
    if not args.yes and input("Migrate now? [y/N] ").strip().lower() not in ("y", "yes"):
        print("migration cancelled; nothing was changed.")
        return 1
    passphrase = getpass.getpass("Biometrics passphrase: ")
    try:
        report = encryption_migration.migrate(keyring, path, store, passphrase)
    except keyring_access.KeyringAccessError as exc:
        raise AppError(str(exc)) from exc
    print(
        f"migrated {report['payloads_migrated']} sealed item(s) across "
        f"{len(report['identities_migrated'])} identity record(s)."
    )
    for item in report["not_migrated"]:
        print(f"warning: not migrated: {item}", file=sys.stderr)
    if report["recovery_code"] is not None:
        print(
            "\nSAVE THIS NEW RECOVERY CODE NOW. It replaces the old one, is shown "
            f"only once, and cannot be recovered later:\n\n    {report['recovery_code']}\n",
            file=sys.stderr,
        )
    return 0


# Command-line option for each modality, in the order they are listed.
MODALITY_OPTIONS = (
    ("voice", "path to a WAV file."),
    ("fingerprint", "path to a PGM/PNG image."),
    ("video", "path to a BRVID file."),
    ("iris", "path to a PGM/PNG eye image."),
    ("face", "path to a PGM/PNG front-facing face crop."),
    ("ear", "path to a PGM/PNG side-view ear crop."),
    ("palmprint", "path to a PGM/PNG image of the centre of the palm."),
    ("hand_geometry", "path to a PGM/PNG silhouette of a flat right hand, fingers up."),
    ("gait", "path to a BRVID clip of the person walking past a still camera."),
    ("signature", "path to a t_ms,x,y,pressure CSV pen-tablet recording."),
    ("keystroke", "path to a key,down_ms,up_ms CSV of typing one phrase."),
    ("dna", "path to a locus,allele_1,allele_2 CSV STR profile."),
    ("saliva", "path to a wavenumber,intensity CSV saliva spectrum."),
    ("breath", "path to a time_s,<sensor>... CSV electronic-nose breath recording."),
    ("periocular", "path to a PGM/PNG crop of one eye with its lids and brow."),
    ("finger_vein", "path to a PGM/PNG near-infrared finger image, finger left to right."),
    ("palm_vein", "path to a PGM/PNG near-infrared image of the centre of the palm."),
    ("knuckle", "path to a PGM/PNG crop of one finger's middle knuckle, finger lying across."),
    ("ecg", "path to a time_s,ecg_mv CSV single-lead ECG of at least 6 seconds."),
)
_KIND_HELP = {"image": "a PGM/PNG/JPEG picture", "sound": "a WAV recording", "video": "a BRVID clip"}
MODALITY_OPTIONS += tuple(
    (m, f"(experimental) path to "
        + (f"a {experimental_signal_features.COLUMNS[m]} CSV" if catalogue.ENTRIES[m].kind == "recording"
           else _KIND_HELP[catalogue.ENTRIES[m].kind])
        + f" of {catalogue.ENTRIES[m].reads}.")
    for m in catalogue.experimental())


def _flag(modality: str) -> str:
    """Command-line flag for a modality: hand_geometry is --hand-geometry."""
    return "--" + modality.replace("_", "-")


_OPTION_LIST = ", ".join(_flag(name) for name, _help in MODALITY_OPTIONS)


def _store() -> IdentityStore:
    settings.ensure_data_dirs()
    return IdentityStore(settings.IDENTITY_DIR)


# --------------------------------------------------------------- commands
def command_make_samples(args) -> int:
    settings.ensure_data_dirs()
    output_dir = Path(args.output_dir) if args.output_dir else settings.SAMPLE_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    for path in sample_generator.write_samples(output_dir, args.seed, args.modalities):
        print(f"wrote {path}")
    return 0


def _modality_sources(args) -> dict:
    """The --voice/--fingerprint/... values given on the command line.

    For ``enroll`` and ``quality`` each value is a list of one or more paths;
    for ``verify`` it is one path.
    """
    sources = {}
    for modality, _help in MODALITY_OPTIONS:
        value = getattr(args, modality)
        if value:
            sources[modality] = value
    if not sources:
        raise AppError(f"at least one of {_OPTION_LIST} is required.")
    return sources


def command_make_dataset(args) -> int:
    """Write a synthetic data set in the layout evaluate reads."""
    def progress(modality, done, total):
        if done == total or done % 10 == 0:
            print(f"  {modality}: {done}/{total} people", flush=True)

    names = args.modalities or None
    print(f"writing {args.people} synthetic people x {args.captures} captures of "
          f"{', '.join(names) if names else 'all modalities'} to {args.output_dir} ...", flush=True)
    try:
        manifest = dataset.write_dataset(
            args.output_dir, modalities=names, people=args.people, captures=args.captures,
            seed=args.seed, attacks=not args.no_attacks, progress=progress)
    except dataset.DatasetError as exc:
        raise AppError(str(exc)) from exc
    attacks = sum(1 for f in manifest["files"] if f["kind"] != "capture")
    print(f"wrote {len(manifest['files']) - attacks} captures and {attacks} attack images; "
          f"manifest {Path(args.output_dir) / dataset.MANIFEST_NAME}")
    first = manifest["modalities"][0]
    print(f"measure one with: python cli.py biometrics evaluate {first} "
          f"{Path(args.output_dir) / first}")
    return 0


def command_check_dataset(args) -> int:
    """Re-hash every file a data set's manifest lists."""
    problems = dataset.verify_dataset(args.output_dir)
    for problem in problems:
        print(f"  - {problem}")
    print("data set intact" if not problems else f"{len(problems)} problem(s) found")
    return 0 if not problems else 1


def command_fuzz(args) -> int:
    """Fuzz the readers, quality checks, attack screen and matchers; exit 1 on findings."""
    names = args.modalities or None
    print(f"fuzzing {', '.join(names) if names else 'all modalities'} with {args.iterations} "
          f"damaged inputs each ...", flush=True)
    try:
        report = fuzzing.run(names, iterations=args.iterations, seed=args.seed,
                             time_limit=args.time_limit, workers=args.workers)
    except fuzzing.FuzzError as exc:
        raise AppError(str(exc)) from exc
    for line in fuzzing.summary_lines(report):
        print(line)
    if args.report_json:
        atomic_write_json(args.report_json, report)
        print(f"wrote {args.report_json}")
    return 0 if not report["findings"] else 1


def command_spoof_trials(args) -> int:
    """Try to fool each reader with replays, morphs, empty and foreign probes; exit 1 on defects."""
    names = args.modalities or None
    print(f"trying to fool {', '.join(names) if names else 'all modalities'} with {args.people} "
          f"synthetic people x {args.captures} captures ...", flush=True)
    try:
        report = spoof_trials.run(names, people=args.people, captures=args.captures,
                                  seed=args.seed, workers=args.workers)
    except spoof_trials.SpoofTrialError as exc:
        raise AppError(str(exc)) from exc
    for line in spoof_trials.summary_lines(report):
        print(line)
    if args.report_json:
        atomic_write_json(args.report_json, report)
        print(f"wrote {args.report_json}")
    return 0 if not report["defects"] else 1


def _keep_pictures_wanted(args) -> bool:
    """Whether to seal the pictures being enrolled or filed onto the profile: --no-keep-pictures
    says no, --keep-pictures says yes, and otherwise the keep_pictures setting decides (off until
    a lab turns it on)."""
    from biometrics.engine import profile_storage
    if getattr(args, "no_keep_pictures", False):
        return False
    return bool(getattr(args, "keep_pictures", False) or profile_storage.load().get("keep_pictures", False))


def _find_profile(name: str) -> tuple:
    """(store, record) of the enrolled identity or automatic profile with this id or, failing that,
    this exact name (case ignored)."""
    from biometrics.engine import profile_storage
    stores = (_store(), profile_storage.open_store(profile_storage.load()))
    for store in stores:
        try:
            return store, store.load(name)
        except IdentityStoreError:
            continue
    matches = [(store, record) for store in stores for record in store.list_records()
               if str(record.get("label", "")).lower() == name.lower()]
    if len(matches) == 1:
        return matches[0]
    if matches:
        raise AppError(f"{name!r} is the name of {len(matches)} profiles; use one of their ids: "
                       + ", ".join(record["identity_id"] for _store_, record in matches) + ".")
    raise AppError(f"there is no profile with the id or name {name!r}.")


def command_photos(args) -> int:
    """List a profile's sealed pictures, or write them out opened (biometrics/engine/photo_library.py)."""
    if args.photos_action == "list":
        if args.identity_id:
            for line in photo_library.summary_lines(_find_profile(args.identity_id)[1]):
                print(line)
            return 0
        from biometrics.engine import profile_storage
        shown = 0
        for store in (_store(), profile_storage.open_store(profile_storage.load())):
            for record in store.list_records():
                count = photo_library.count_pictures(record)
                if count:
                    print(f"{record['identity_id']}: {record.get('label', '')} -- {count} picture(s)")
                    shown += 1
        if not shown:
            print("no profile has pictures.")
        return 0
    _store_, record = _find_profile(args.identity_id)
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    try:
        written = photo_library.export(record, master_key, args.output_dir, parts=args.part or None)
    except photo_library.PhotoLibraryError as exc:
        raise AppError(str(exc)) from exc
    except OSError as exc:
        raise AppError(f"cannot write the pictures: {exc}") from exc
    print(photo_library.export_notice(written))
    return 0


def _every_profile() -> list:
    """[(store, record)] for every enrolled identity and automatic profile."""
    from biometrics.engine import profile_storage
    stores = (_store(), profile_storage.open_store(profile_storage.load()))
    return [(store, record) for store in stores for record in store.list_records()]


def _model_from(master_key) -> tuple:
    """(fitted model or None, number of profiles told a weight, {id: history}) from every profile's history."""
    docs, samples = {}, []
    for _store_, record in _every_profile():
        try:
            doc = trait_history.load(record, master_key)
        except trait_history.TraitError:
            continue
        docs[record["identity_id"]] = doc
        sample = trait_history.labelled_sample(doc)
        if sample:
            samples.append(sample)
    try:
        model = trait_history.fit_model(samples)
    except trait_history.TraitError:
        model = None
    return model, len(samples), docs


def command_traits(args) -> int:
    """The camera's look-readings of a profile: calibrate, switch on, show, tell, learn (biometrics/engine/appearance.py,
    trait_history.py)."""
    from biometrics.engine import profile_storage
    action = args.traits_action
    if action == "calibrate":
        if args.clear:
            profile_storage.update(camera_height_cm=None, camera_pitch_deg=None, camera_vfov_deg=None)
            print("camera calibration cleared: height will not be measured.")
            return 0
        given = {"camera_height_cm": args.camera_height_cm, "camera_pitch_deg": args.pitch_deg,
                 "camera_vfov_deg": args.vfov_deg}
        if any(v is None for v in given.values()):
            raise AppError("give all of --camera-height-cm, --pitch-deg and --vfov-deg (or --clear).")
        for name, value in given.items():
            low, high = profile_storage.CALIBRATION[name]
            if not low <= value <= high:
                raise AppError(f"--{name.replace('camera_', '').replace('_', '-')} must be between {low:g} and {high:g}.")
        values = profile_storage.update(**given)
        if profile_storage.calibration(values) is None:
            raise AppError("the calibration was not saved (a value was refused).")
        print("saved: camera %.0f cm above the floor, tilted %.1f degrees down, %.0f degrees of vertical view."
              % (given["camera_height_cm"], given["camera_pitch_deg"], given["camera_vfov_deg"]))
        print("height is read for a standing person facing the camera, with their eyes at least %d px apart "
              "(1280 x 720: within about 2.6 m)." % appearance.MIN_D_FOR_HEIGHT)
        return 0
    if action == "read":
        values = profile_storage.update(read_traits=(args.state == "on"))
        print(f"Live View {'will' if values['read_traits'] else 'will not'} read and keep appearance traits "
              "(eye and hair colour, glasses, height and the rest).")
        return 0
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    if action == "learn":
        model, told, docs = _model_from(master_key)
        seen = sum(1 for doc in docs.values() if doc["observations"])
        print(f"{len(docs)} profile(s), {seen} with observations, {told} told a weight.")
        if model and "coef" in model:
            print(f"weight model fitted on {model['n']} profile(s): typical error {model['loo_mae']:.1f} kg "
                  "(leave one out), built from height and face width.")
        else:
            print(f"no weight model yet: {trait_history.MIN_LABELLED} profiles need a known weight "
                  "(`traits tell ID --weight-kg N`); guesses use a population prior from the height alone.")
        if model and model.get("height_bias_n"):
            print(f"the camera reads height {model['height_bias_cm']:+.1f} cm off on {model['height_bias_n']} profile(s) "
                  "whose height is known; readings are corrected for it.")
        return 0
    store, record = _find_profile(args.identity_id)
    doc = trait_history.load(record, master_key)
    if action == "tell":
        told = {}
        if args.weight_kg is not None:
            told["weight_kg"] = args.weight_kg
        if args.height_cm is not None:
            told["height_cm"] = args.height_cm
        for item in args.trait:
            name, _eq, value = item.partition("=")
            told[name.strip()] = value.strip()
        for name in args.forget:
            told[name] = None
        if not told:
            raise AppError("say something: --weight-kg, --height-cm, --trait NAME=VALUE or --forget NAME.")
        try:
            doc = trait_history.set_known(doc, **told)
            record = trait_history.save(record, doc, master_key)
        except trait_history.TraitError as exc:
            raise AppError(str(exc)) from exc
        store.save(record)
        print(f"updated {record['identity_id']}: " + ", ".join(f"{k}={'(removed)' if v is None else v}" for k, v in told.items()))
        return 0
    model, _told, _docs = _model_from(master_key)
    print(f"{record.get('label', record['identity_id'])} (id {record['identity_id']})")
    for line in trait_history.summary_lines(doc, model):
        print(line)
    return 0


def _read_typing(path) -> list:
    """The events of a ``key,down_ms,up_ms`` file of typing (a lab's own recording), with a note for any line that was skipped."""
    target = Path(path)
    if not target.is_file():
        raise AppError(f"no such file: {path}")
    if target.stat().st_size > typing_profile.MAX_FILE_BYTES:
        raise AppError(f"{path} is larger than {typing_profile.MAX_FILE_BYTES} bytes.")
    try:
        events, problems = typing_profile.parse_csv(target.read_text(encoding="utf-8", errors="replace"))
    except typing_profile.TypingError as exc:
        raise AppError(str(exc)) from exc
    for problem in problems[:5]:
        print(f"note: {problem}")
    if len(problems) > 5:
        print(f"note: {len(problems) - 5} more lines were skipped")
    return events


def command_typing(args) -> int:
    """Learn or recognise a person's typing from free text recorded as a ``key,down_ms,up_ms`` file
    (biometrics/engine/typing_profile.py); the Live View typing window does the same from its own box."""
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    action = args.typing_action
    if action in ("learn", "show"):
        store, record = _find_profile(args.identity_id)
        try:
            doc = typing_profile.load(record, master_key)
        except typing_profile.TypingError as exc:
            raise AppError(str(exc)) from exc
        if action == "show":
            print(f"{record.get('label', record['identity_id'])} (id {record['identity_id']})")
            for line in typing_profile.summary_lines(doc):
                print(line)
            return 0
        summary = typing_profile.summarise(_read_typing(args.file))
        if summary["keys"] < typing_profile.MIN_KEYS:
            raise AppError(f"only {summary['keys']} usable keystrokes; at least {typing_profile.MIN_KEYS} are needed.")
        doc = typing_profile.learn(doc, summary)
        store.save(typing_profile.save(record, doc, master_key))
        print(f"learned {summary['keys']} keystrokes into {record['identity_id']}; it now has {doc['keys']}"
              + ("" if doc["keys"] >= typing_profile.IDENTIFY_KEYS
                 else f" ({typing_profile.IDENTIFY_KEYS - doc['keys']} more before it can be recognised)") + ".")
        return 0
    summary = typing_profile.summarise(_read_typing(args.file))
    docs, labels = {}, {}
    for _store_, record in _every_profile():
        try:
            doc = typing_profile.load(record, master_key)
        except typing_profile.TypingError:
            continue
        docs[record["identity_id"]] = doc
        labels[record["identity_id"]] = record.get("label", record["identity_id"])
    result = typing_profile.identify(summary, docs)
    print(f"{summary['keys']} keystrokes from {args.file}; {sum(1 for d in docs.values() if d['keys'] >= typing_profile.IDENTIFY_KEYS)} "
          "profile(s) can be recognised.")
    if result["status"] == "collecting":
        print(f"not enough yet: a file needs {typing_profile.MIN_KEYS} keystrokes and a profile {typing_profile.IDENTIFY_KEYS}.")
        return 0
    for identity_id, share in sorted(result["posterior"].items(), key=lambda item: -item[1])[:5]:
        print(f"  {labels.get(identity_id, identity_id)}: {share * 100:.0f}%")
    fit = "" if result["z"] is None else f" (fit {result['z']:.2f}; under {typing_profile.Z_UNKNOWN} is a typist like the profile)"
    print({"unknown": "Not like any profile" + fit, "probably": "Probably " + labels.get(result["best"], result["best"]) + fit,
           "unsure": "Unsure; the closest is " + labels.get(result["best"], result["best"]) + fit}[result["status"]] + ".")
    return 0


def command_enroll(args) -> int:
    modality_sources = _modality_sources(args)
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    store = _store()
    if store.exists(args.identity_id):
        raise AppError(
            f"identity {args.identity_id!r} already exists; use 'verify' "
            "or delete it first before re-enrolling."
        )
    try:
        record = enrollment.enroll_identity(
            args.identity_id, args.label, master_key, modality_sources,
            allow_static=args.allow_static,
            allow_low_quality=args.allow_low_quality,
            skip_attack_check=args.skip_attack_check,
        )
    except enrollment.EnrollmentError as exc:
        raise AppError(str(exc)) from exc
    kept = 0
    if _keep_pictures_wanted(args):
        record, kept, notes = photo_library.keep_sources(record, modality_sources, master_key)
        for note in notes:
            print(note)
    store.save(record)
    report = report_writer.build_enrollment_report(
        args.identity_id, args.label, list(modality_sources.keys())
    )
    report_writer.write_report(settings.REPORT_DIR, report)
    print(f"enrolled {args.identity_id!r} with modalities: " + ", ".join(
        f"{name} ({len(paths)} captures)" if len(paths) > 1 else name
        for name, paths in sorted(modality_sources.items()))
        + (f"; {kept} picture(s) sealed" if kept else ""))
    return 0


def _expand(paths) -> list:
    from biometrics.engine import auto_profiles
    found = []
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            found += sorted(str(p) for p in path.rglob("*")
                            if p.is_file() and p.suffix.lower() in auto_profiles.SUFFIX_MODALITY)
        else:
            found.append(str(path))
    return found


def command_auto_profiles(args) -> int:
    from biometrics.engine import auto_profiles, profile_storage
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    store = _store()
    values = profile_storage.load()
    auto_store = profile_storage.open_store(values)
    if args.purge:
        gone = 0
        for target in (store, auto_store):
            for identity_id in target.list_identity_ids():
                if auto_profiles.is_auto(identity_id):
                    target.delete(identity_id)
                    gone += 1
        profile_storage.forget_files(profile_storage.update(paused=[]))
        print(f"deleted {gone} automatic profile(s).")
        return 0
    records = profile_storage.combined_records(store, auto_store)
    ids = [r["identity_id"] for r in records]
    progress = lambda n, total, path: print(f"reading {n}/{total}: {path}", file=sys.stderr)  # noqa: E731
    paths = _expand(args.paths)
    if not paths:
        raise AppError("no photos, recordings or video clips were given.")
    result = auto_profiles.plan(
        paths, auto_profiles.known_profiles(records, master_key), create=args.create,
        group_by_folder=args.by_folder, image_modality=args.image_modality, existing_ids=ids,
        progress=progress)
    for row in result["rows"]:
        target = f"{row['label']} ({row['percent']}%)" if row["label"] else ""
        print(f"{row['decision']:<10} {row['modality'] or '-':<13} {target:<22} {row['path']}"
              + (f"  -- {row['reason']}" if row["reason"] else ""))
    if args.dry_run:
        print(f"dry run: {len(result['people'])} profile(s) would be used or made; nothing saved.")
        return 0
    main_ids = set(store.list_identity_ids())
    lines = []
    for person in result["people"]:                         # existing people stay in the store they are in
        target = store if person["identity_id"] in main_ids else auto_store
        lines += auto_profiles.apply({"people": [person], "rows": []}, target, master_key, records,
                                     strengthen=args.strengthen, paused=values["paused"],
                                     keep_pictures=_keep_pictures_wanted(args))
    for line in lines:
        print(line)
    return 0


# Fast modalities a plain ``benchmark`` run uses; images and gait can be added
# with --modalities at about a second per capture.
BENCHMARK_DEFAULT_MODALITIES = ("keystroke", "signature", "hand_geometry", "breath", "saliva", "dna")


def _attempt_guard() -> attempt_guard.AttemptGuard:
    return attempt_guard.AttemptGuard(settings.DATA_DIR / settings.ATTEMPT_FILE_NAME)


def _warn_about_attempts(identity_id: str, result: dict) -> None:
    """Tell the user how many failed attempts are left before the identity locks."""
    if result["matched"]:
        return
    state = result["guard"]
    left = attempt_guard.MAX_FAILURES - state["failures"]
    if state["failures"] == 0:
        print(f"too many failed attempts: {identity_id!r} is now locked out.")
    elif left <= 2:
        print(f"warning: {left} more failed attempt(s) will lock {identity_id!r} out.")


def command_unlock(args) -> int:
    """Clear an identity's failed-attempt lockout; needs the keyring passphrase."""
    keyring = _load_or_create_keyring()
    _unlock_keyring(keyring)
    _attempt_guard().reset(args.identity_id)
    print(f"unlocked {args.identity_id!r}")
    return 0


def command_verify(args) -> int:
    probe_sources = _modality_sources(args)
    badge_given = any(v is not None for v in (args.badge_code, args.badge_port, args.badge_connector,
                                              args.badge_card_connector, args.badge_stream,
                                              args.badge_card_stream))
    if badge_given == (args.identity_id is not None):
        raise AppError("give either an identity ID or one --badge-* option, not both or neither.")
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    if badge_given:
        args.identity_id = _identity_from_badge(args, master_key)
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    if args.any_match and args.clearance != "standard":
        raise AppError("--clearance decides on the combined score; it cannot be used with --any-match.")
    calibration = None
    if args.calibration:
        try:
            calibration = fusion.load_calibration(args.calibration)
        except fusion.FusionError as exc:
            raise AppError(str(exc)) from exc
    reject_replays = args.reject_replays or args.clearance != "standard"
    try:
        result = verification.verify_guarded(
            _attempt_guard(), record, probe_sources, master_key, require_all=not args.any_match,
            allow_static=args.allow_static, use_fusion=args.fusion,
            skip_attack_check=args.skip_attack_check,
            calibration=calibration, clearance=args.clearance,
            reject_replays=reject_replays,
        )
    except attempt_guard.LockedOut as exc:
        raise AppError(str(exc)) from exc
    except OSError as exc:
        raise AppError(f"cannot read a probe or save the attempt record: {exc}") from exc
    except verification.VerificationError as exc:
        raise AppError(str(exc)) from exc
    _warn_about_attempts(args.identity_id, result)
    if result.get("replayed_files"):
        print(f"REPLAYED PROBE: the same {', '.join(result['replayed_files'])} file was presented "
              f"before for {args.identity_id!r}; a new capture is needed.")
        print("overall: NO MATCH")
        return 1
    report = report_writer.build_verification_report(result)
    report_writer.write_report(settings.REPORT_DIR, report)
    for modality_result in result["results"]:
        if modality_result.get("liveness") is not None and not modality_result["liveness"]["is_live"]:
            liveness = modality_result["liveness"]
            print(
                f"{modality_result['modality']}: LIVENESS_FAILED "
                f"(motion_energy={liveness['motion_energy']:.4f}, "
                f"threshold={liveness['threshold']:.4f})"
            )
            continue
        if modality_result.get("replayed"):
            print(f"{modality_result['modality']}: REPLAYED (the probe is a stored "
                  f"capture, or a copy altered too little to be a new one)")
            continue
        attack = modality_result.get("presentation_attack")
        if attack is not None and attack["is_attack"]:
            print(
                f"{modality_result['modality']}: PRESENTATION_ATTACK "
                f"(pattern_score={attack['pattern_score']:.4f}, "
                f"threshold={attack['threshold']:.4f})"
            )
            continue
        outcome = "MATCH" if modality_result["matched"] else "NO MATCH"
        captures = modality_result.get("captures", 1)
        best_of = (f" (best of {captures} captures: #{modality_result['best_capture']})"
                   if captures > 1 else "")
        print(
            f"{modality_result['modality']}: score={modality_result['score']:.4f} "
            f"threshold={modality_result['threshold']:.4f} -> {outcome}{best_of}"
        )
        regions = modality_result.get("regions")
        if regions:
            print("  " + ", ".join(f"{name} {score:.4f}" for name, score in regions.items()))
    combined = result["fusion"]
    blocked = f", blocked by {', '.join(combined['blocked_by'])}" if combined["blocked_by"] else ""
    method = "calibrated" if combined["method"] == "likelihood_ratio" else "margins"
    print(f"combined ({method}, {combined['clearance']} clearance): "
          f"score={combined['score']:+.4f} threshold={combined['threshold']:+.4f} "
          f"-> {'MATCH' if combined['matched'] else 'NO MATCH'}{blocked}")
    if len(combined["sources"]) > 1 or len(combined["sources"]) < len(combined["weights"]):
        print("  sources: " + ", ".join(f"{g} {v:+.4f}" for g, v in sorted(combined["sources"].items())))
    for failure in combined["policy_failures"]:
        print(f"  - {failure}")
    rule = {"all": "every modality must match", "any": "any one modality may match",
            "fusion": "combined score"}[result["decision"]]
    print(f"overall ({rule}): {'MATCH' if result['matched'] else 'NO MATCH'}")
    return 0 if result["matched"] else 1


def command_quality(args) -> int:
    """Run the enrolment checks on captures without enrolling anything."""
    all_good = True
    for modality, paths in _modality_sources(args).items():
        for path in paths:
            try:
                report = capture_quality.assess(modality, path)
            except capture_quality.CaptureQualityError as exc:
                raise AppError(str(exc)) from exc
            problems = list(report["problems"])
            measures = ", ".join(f"{k}={v}" for k, v in report["measures"].items())
            if presentation_attack.applies_to(modality):
                try:
                    screen = presentation_attack.assess_image(path)
                except (OSError, ValueError) as exc:
                    raise AppError(f"cannot screen {path!r}: {exc}") from exc
                measures += f", pattern_score={screen['pattern_score']}"
                if screen["is_attack"]:
                    problems.append("a regular screen or print pattern is visible.")
            if not report["checked"]:
                print(f"{modality}: {path}: not assessed (its reader validates the file)")
                continue
            all_good = all_good and not problems
            print(f"{modality}: {path}: {'OK' if not problems else 'PROBLEM'} ({measures})")
            for problem in problems:
                print(f"  - {problem}")
    return 0 if all_good else 1


def command_evaluate(args) -> int:
    """Error rates and a suggested threshold for one modality on a lab's own captures."""
    try:
        report = evaluation.evaluate(
            args.modality, args.data_dir, threshold=args.threshold,
            target_far=args.target_far, max_impostor_pairs=args.max_impostor_pairs,
        )
    except evaluation.EvaluationError as exc:
        raise AppError(str(exc)) from exc
    sampled = " (sampled)" if report["impostor_pairs_sampled"] else ""
    print(f"{report['modality']}: {report['subjects']} people, {report['captures']} captures, "
          f"{report['genuine_pairs']} genuine and {report['impostor_pairs']} impostor pairs{sampled}")
    for failure in report["failed_captures"]:
        print(f"  skipped {failure['path']}: {failure['reason']}")
    print(f"at threshold {report['threshold']:.4f}: false accepts {report['far']:.4%}, "
          f"false rejects {report['frr']:.4%}")
    print(f"equal-error rate {report['eer']:.4%} at threshold {report['eer_threshold']:.4f}")
    if report["suggested_threshold"] is None:
        print(f"no threshold keeps false accepts at or below {report['target_far']:.4%}")
    else:
        print(f"for false accepts at or below {report['target_far']:.4%}: threshold "
              f"{report['suggested_threshold']:.4f}, false rejects {report['frr_at_suggested']:.4%}")
    if args.curve_csv:
        atomic_write_bytes(args.curve_csv, evaluation.curve_csv(report).encode("utf-8"))
        print(f"wrote {args.curve_csv}")
    if args.report_json:
        atomic_write_json(args.report_json, report)
        print(f"wrote {args.report_json}")
    if args.calibration_out:
        _save_calibration(args.calibration_out, {report["modality"]: report["calibration"]})
    return 0


def _save_calibration(path, entries: dict) -> None:
    try:
        fusion.save_calibration(path, entries)
    except (OSError, fusion.FusionError) as exc:
        raise AppError(f"cannot write calibration {path!r}: {exc}") from exc
    print(f"wrote calibration for {', '.join(sorted(entries))} to {path}")


def command_benchmark(args) -> int:
    """Error rates of single modalities, decision rules and the attack screen on synthetic people."""
    names = args.modalities or list(BENCHMARK_DEFAULT_MODALITIES)
    print(f"generating {args.people} synthetic people x {args.captures} captures of "
          f"{', '.join(names)} ...", flush=True)
    try:
        report = benchmark.run(names, people=args.people, captures=args.captures, seed=args.seed,
                               target_far=args.target_far, attacks=not args.no_attacks)
    except benchmark.BenchmarkError as exc:
        raise AppError(str(exc)) from exc
    for line in benchmark.summary_lines(report):
        print(line)
    if args.report_json:
        atomic_write_json(args.report_json, report)
        print(f"wrote {args.report_json}")
    if args.calibration_out:
        _save_calibration(args.calibration_out, report["calibration"])
    return 0


def command_inspect(args) -> int:
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    print(json.dumps(public_summary(record), indent=2, sort_keys=True))
    return 0


def command_list(_args) -> int:
    store = _store()
    identity_ids = store.list_identity_ids()
    if not identity_ids:
        print("no enrolled identities.")
        return 0
    for identity_id in identity_ids:
        try:
            record = store.load(identity_id)
            summary = public_summary(record)
            attachment_note = (f", {len(summary['attachments'])} attachment(s)"
                               if summary.get("attachments") else "")
            print(f"{summary['identity_id']}: {summary['label']} "
                  f"[{', '.join(summary['modalities']) or 'no templates'}]{attachment_note}")
        except IdentityStoreError as exc:
            print(f"{identity_id}: ERROR ({exc})")
    return 0


def command_delete(args) -> int:
    store = _store()
    if store.delete(args.identity_id):
        from biometrics.engine import badges
        try:
            removed = _badges().unlink(args.identity_id)
        except badges.BadgeError:
            removed = 0
            print("warning: the badge file could not be read; unlink this identity's badges "
                  "with 'badge unlink' once it is repaired.")
        print(f"deleted {args.identity_id!r}" + (f" and its {removed} badge(s)." if removed else "."))
        return 0
    print(f"no identity found for {args.identity_id!r}.")
    return 1


def command_probe_video(args) -> int:
    from biometrics.codecs import video
    try:
        info = video.probe(args.path)
    except (OSError, video.VideoFormatError) as exc:
        raise AppError(f"cannot read BRVID file {args.path}: {exc}") from exc
    print(json.dumps(info, indent=2, sort_keys=True))
    return 0


def command_record_video(args) -> int:
    output = Path(args.output)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        sample_generator.write_video_sample(
            output, args.seed, frame_count=args.frames, frame_rate=args.frame_rate
        )
    except (OSError, ValueError) as exc:
        raise AppError(f"cannot write synthetic video to {args.output}: {exc}") from exc
    print(f"wrote synthetic video capture to {args.output}")
    return 0


# ------------------------------------------------- devices, photos, badges
BADGE_FILE_NAME = "badges.json"


def _badges():
    from biometrics.engine import badges
    settings.ensure_data_dirs()
    return badges.BadgeMap(settings.DATA_DIR / BADGE_FILE_NAME)


def _parse_crop(text):
    if text is None:
        return None
    try:
        values = [int(v) for v in text.split(",")]
    except ValueError:
        values = []
    if len(values) != 4 or values[0] < 0 or values[1] < 0 or values[2] < 1 or values[3] < 1:
        raise AppError("--crop must be LEFT,TOP,WIDTH,HEIGHT in pixels, e.g. 800,400,900,900.")
    return values


def _prepare_still(image: dict, crop, max_side, scale: int = 1) -> dict:
    """Apply --crop (in the original photo's pixels) and --max-side to a decoded image."""
    from biometrics.codecs import image_tools
    width, height, pixels = image["width"], image["height"], image["pixels"]
    try:
        if crop is not None:
            left, top, cw, ch = (v // scale for v in crop)
            width, height, pixels = image_tools.crop(width, height, pixels, left, top,
                                                     max(1, cw), max(1, ch))
        if max_side is not None:
            width, height, pixels = image_tools.shrink_area(width, height, pixels, max_side)
    except image_tools.ImageToolsError as exc:
        raise AppError(str(exc)) from exc
    return {"width": width, "height": height, "pixels": pixels}


def _save_still(path, image: dict) -> None:
    from biometrics.codecs import image_loader
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        image_loader.save_image(path, image["width"], image["height"], image["pixels"])
    except (OSError, ValueError) as exc:
        raise AppError(f"cannot write {path}: {exc}") from exc


def _save_clip(path, clip: dict, spectrum: str) -> None:
    from biometrics.codecs import video
    if Path(path).suffix.lower() != ".brvid":
        raise AppError("a clip is saved as .brvid.")
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        video.write_video(path, clip["width"], clip["height"], clip["frame_rate"], clip["frames"],
                          version=2, spectrum=spectrum)
    except (OSError, ValueError) as exc:
        raise AppError(f"cannot write {path}: {exc}") from exc


def _print_cameras() -> None:
    from hardware.cameras import system_cameras
    try:
        cameras = system_cameras.list_cameras()
    except system_cameras.CameraError as exc:
        print(f"cameras: {exc}")
        return
    for cam in cameras:
        print(f"{system_cameras.source_for(cam['index'])}  {cam['name']}  ({cam['backend']}, {cam['device']})")
    print(f"{len(cameras)} camera(s) found on this computer" + ("; use --stream camera:N" if cameras else "") + ".")


def command_devices(args) -> int:
    from hardware.connectors import loader, serial_port, stream_discovery
    if args.serve_camera is not None:
        from hardware.cameras import system_cameras
        try:
            bridge = system_cameras.serve(args.serve_camera, network=args.network)
        except system_cameras.CameraError as exc:
            raise AppError(str(exc)) from exc
        print(f"{bridge.name}: serving frames on {bridge.host}:{bridge.port}; --stream auto finds it. "
              "Ctrl+C stops.", flush=True)
        try:
            while True:
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            system_cameras.release(args.serve_camera)
        return 0
    if args.cameras:
        _print_cameras()
        return 0
    if args.discover or args.network:
        from hardware.connectors import auto_detector
        try:
            rows = auto_detector.find(network=args.network, seconds=args.seconds)
        except stream_discovery.DiscoveryError as exc:
            raise AppError(str(exc)) from exc
        for row in rows:
            print(f"{row['source']:<28} {row['label']}")
        for note in auto_detector.last_notes:
            print(note)
        print(f"Brisart Auto Detector: {len(rows)} device(s) found"
              + ("" if args.network else " on this computer (--network also asks the local network)")
              + "; --stream auto (or auto:NAME) uses one.")
        return 0
    print("Identity Tools stops at the connector contracts in hardware/connectors/contracts.py.")
    print("built-in connectors: " + ", ".join(sorted(loader.BUILT_IN)))
    print("a lab's own connector: --connector path/to/file.py:ClassName "
          "(check it with connector-check first).")
    print("network cameras: capture OUT --camera http://<camera>/<snapshot or MJPEG path>")
    print("any device: have the lab's program write Brisart Stream records, then use --stream "
          "<file | - | tcp://HOST:PORT | listen://127.0.0.1:PORT> with capture, scan, read-card, record, "
          "badge link (--stream/--card-stream) or verify (--badge-stream/--badge-card-stream)")
    print("this computer's cameras: devices --cameras lists them; --stream camera:N uses one; "
          "devices --serve-camera N shares one as a Brisart Stream")
    print("Brisart Auto Detector: devices --detect lists everything found; --stream auto (or auto:NAME, auto-network, "
          "auto-network:NAME) connects to one")
    print("serial ports: " + (", ".join(serial_port.list_serial_ports()) or "none found"))
    return 0


def command_import_image(args) -> int:
    from biometrics.codecs import image_loader
    crop = _parse_crop(args.crop)
    try:
        data = Path(args.input).read_bytes()
    except OSError as exc:
        raise AppError(f"cannot read {args.input}: {exc}") from exc
    try:
        decoded = image_loader.decode_image(data, max_pixels=args.max_decode_pixels)
    except ValueError as exc:
        raise AppError(f"cannot read {args.input}: {exc}") from exc
    scale = decoded.get("scale", 1)
    image = _prepare_still(decoded, crop, args.max_side, scale)
    _save_still(args.output, image)
    note = f", decoded at 1/{scale} size" if scale > 1 else ""
    print(f"wrote {args.output} ({image['width']}x{image['height']} grayscale; "
          f"{decoded.get('source_format', '')}{note}).")
    return 0


def _numbered(path: Path) -> tuple:
    import re
    return tuple(int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", path.name))


def _video_frames(source: Path, seconds: float, fps: float, max_side: int) -> list:
    """Frames for import-video: an MJPEG AVI sampled at ``fps``, or a folder's images in order."""
    from biometrics.codecs import avi_mjpeg, image_loader, image_tools
    wanted = max(2, int(round(seconds * fps)))
    budget = max(4096, 4 * max_side * max_side)
    if source.is_dir():
        from biometrics.codecs.image_loader import READ_SUFFIXES
        files = sorted((p for p in source.iterdir() if p.is_file() and p.suffix.lower() in READ_SUFFIXES),
                       key=_numbered)[:wanted]
        if len(files) < 2:
            raise AppError(f"{source} needs at least two image files (JPEG, PNG, BMP or Netpbm).")
        try:
            raw = [image_loader.load_image(p, max_pixels=budget) for p in files]
        except (OSError, ValueError) as exc:
            raise AppError(f"cannot read a frame in {source}: {exc}") from exc
    else:
        try:
            info = avi_mjpeg.read_info(source)
            step = info["frame_rate"] / fps
            indices = []
            for k in range(wanted):
                index = int(k * step)
                if index >= info["frame_count"]:
                    break
                indices.append(index)
            raw = avi_mjpeg.read_frames(source, indices, max_pixels=budget)
        except avi_mjpeg.AviFormatError as exc:
            raise AppError(f"cannot read {source}: {exc}") from exc
        if len(raw) < 2:
            raise AppError(f"{source} is shorter than two frames at {fps:g} fps.")
    frames = [image_tools.shrink_area(f["width"], f["height"], f["pixels"], max_side) for f in raw]
    if any((w, h) != frames[0][:2] for w, h, _ in frames):
        raise AppError("the frames are not all the same size.")
    return frames


def command_import_video(args) -> int:
    from biometrics.codecs import video
    source = Path(args.input)
    if not source.exists():
        raise AppError(f"{args.input} does not exist.")
    if not 0 < args.fps <= 120 or not 0 < args.seconds <= 600 or not 16 <= args.max_side <= 4096:
        raise AppError("--fps must be above 0 and at most 120, --seconds at most 600, --max-side 16 to 4096.")
    frames = _video_frames(source, args.seconds, args.fps, args.max_side)
    width, height = frames[0][:2]
    _save_clip(args.output, {"width": width, "height": height, "frame_rate": video.rate_from_fps(args.fps),
                             "frames": [f[2] for f in frames]}, args.spectrum)
    print(f"wrote {args.output} ({len(frames)} frames, {width}x{height}, {args.fps:g} fps, BRVID002).")
    return 0


def _connector(spec, pairs, kind):
    from hardware.connectors import loader
    from hardware.exceptions import HardwareError
    try:
        return loader.load(spec, loader.parse_args(pairs), kind=kind)
    except HardwareError as exc:
        raise AppError(str(exc)) from exc


def _tag_key(args):
    path = getattr(args, "tag_key_file", None)
    if not path:
        return None
    try:
        key = Path(path).read_bytes().strip()
    except OSError as exc:
        raise AppError(f"cannot read the tag key file: {exc}") from exc
    try:
        key = bytes.fromhex(key.decode("ascii"))
    except (UnicodeDecodeError, ValueError):
        pass
    if len(key) < 16:
        raise AppError("the tag key must be at least 16 bytes (or 32 hex characters).")
    return key


def _read_items(connector, kind, count, tag_key=None, skip=0) -> list:
    """Open ``connector``, pass ``skip`` + ``count`` items through the boundary, close it."""
    from hardware.connectors.contracts import READERS, BoundaryGuard
    from hardware.exceptions import HardwareError
    guard = BoundaryGuard(kind, tag_key)
    reader = getattr(connector, READERS[kind])
    items = []
    try:
        connector.open()
        for index in range(skip + count):
            item = guard.accept(reader())
            if index >= skip:
                items.append(item)
    except HardwareError as exc:
        raise AppError(f"connector: {exc}") from exc
    except AppError:
        raise
    except Exception as exc:
        raise AppError(f"connector failed: {type(exc).__name__}: {exc}") from exc
    finally:
        try:
            connector.close()
        except Exception:
            pass
    return items


STREAM_HELP = ("a Brisart Stream: auto (a device found on this computer), auto:NAME, auto-network, "
               "a file or pipe, - for standard input, tcp://HOST:PORT or listen://127.0.0.1:PORT.")


def _stream(source, kind):
    """The brisart-stream connector reading ``kind`` records from ``source``."""
    return _connector("brisart-stream", [f"source={source}"], kind)


def _frame_connector(args):
    if getattr(args, "stream", None) is not None:
        return _stream(args.stream, "frame")
    if args.camera is not None:
        return _connector("http-camera", [f"url={args.camera}", f"spectrum={args.spectrum}",
                                          f"max_side={max(16, min(4096, args.max_side))}"], "frame")
    return _connector(args.connector, args.connector_arg, "frame")


def command_capture(args) -> int:
    from biometrics.codecs import image_loader
    from hardware.connectors.contracts import eight_bit
    crop = _parse_crop(args.crop)
    if args.from_folder:
        from hardware.cameras import folder_watch
        if args.clip:
            raise AppError("--clip needs a camera connector; a watched folder delivers still images.")
        print(f"waiting up to {args.timeout:g} s for a new image in {args.from_folder} ...", flush=True)
        try:
            path = folder_watch.wait_for_new_image(args.from_folder, timeout=args.timeout)
            loaded = image_loader.load_image(path)
        except (folder_watch.FolderWatchError, OSError, ValueError) as exc:
            raise AppError(str(exc)) from exc
        image = _prepare_still(loaded, crop, args.max_side)
        _save_still(args.output, image)
        print(f"captured {path.name} -> {args.output} ({image['width']}x{image['height']}).")
        return 0
    connector = _frame_connector(args)
    tag_key = _tag_key(args)
    if args.clip:
        if crop is not None:
            raise AppError("--crop applies to still captures only.")
        count = max(2, int(round(args.clip * args.fps)))
        frames = _read_items(connector, "frame", count, tag_key)
        first = frames[0]
        if any((f["width"], f["height"], f["bit_depth"], f["spectrum"]) !=
               (first["width"], first["height"], first["bit_depth"], first["spectrum"]) for f in frames):
            raise AppError("the connector changed frame size, depth or spectrum during the clip.")
        from biometrics.codecs import video
        start = first["timestamp_us"]
        try:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            video.write_video(args.output, first["width"], first["height"], video.rate_from_fps(args.fps),
                              [f["samples"] for f in frames], version=2, spectrum=first["spectrum"],
                              bit_depth=first["bit_depth"],
                              timestamps_us=[f["timestamp_us"] - start for f in frames])
        except (OSError, ValueError) as exc:
            raise AppError(f"cannot write {args.output}: {exc}") from exc
        print(f"captured {len(frames)} frames -> {args.output} ({first['width']}x{first['height']}, "
              f"{first['spectrum']}, {first['bit_depth']}-bit, timestamps kept).")
        return 0
    frame = _read_items(connector, "frame", 1, tag_key, skip=args.skip)[0]
    still = {"width": frame["width"], "height": frame["height"], "pixels": eight_bit(frame)}
    image = _prepare_still(still, crop, args.max_side)
    _save_still(args.output, image)
    print(f"captured a {frame['spectrum']} frame -> {args.output} ({image['width']}x{image['height']}).")
    return 0


def _line_connector(port, baud, spec=None, pairs=None):
    if spec:
        return _connector(spec, pairs, "line")
    if port in ("stdin", "keyboard", "-"):
        return _connector("keyboard", [], "line")
    return _connector("serial", [f"port={port}", f"baud={baud}"], "line")


def _read_scan(connector, require_identifier: bool = False) -> dict:
    from hardware.barcode import barcode_scanner
    line = _read_items(connector, "line", 1)[0]
    try:
        return barcode_scanner.decode_scan(line, require_identifier)
    except barcode_scanner.ScanError as exc:
        raise AppError(f"scan refused: {exc}") from exc


def command_scan(args) -> int:
    connector = (_stream(args.stream, "line") if args.stream else
                 _line_connector(args.port, args.baud, args.connector, args.connector_arg))
    print(json.dumps(_read_scan(connector, args.require_identifier), sort_keys=True))
    return 0


def _read_card(connector, tag_key=None) -> dict:
    return _read_items(connector, "card", 1, tag_key)[0]


def command_read_card(args) -> int:
    connector = _stream(args.stream, "card") if args.stream else _connector(args.connector, args.connector_arg, "card")
    card = _read_card(connector, _tag_key(args))
    print(json.dumps({"uid": card["uid"].hex(), "technology": card["technology"],
                      "data_bytes": len(card["data"]), "tagged": card["tag"] is not None}, sort_keys=True))
    return 0


def command_record(args) -> int:
    """Capture one biometric the way its plan says (biometrics/capture/plans.py)."""
    from biometrics.capture import acquire, plans
    if args.modality not in plans.PLANS:
        raise AppError(f"unknown modality {args.modality!r}; expected one of {', '.join(sorted(plans.PLANS))}.")
    if args.how:
        print("\n".join(plans.how(args.modality)))
        return 0
    if not args.output:
        raise AppError("give the output file, or --how to see how this biometric is captured.")
    method = plans.plan(args.modality).method
    kind = "frame" if method in ("picture", "clip") else "samples"
    try:
        if args.stream:
            connector = _stream(args.stream, kind)
        elif args.connector:
            connector = _connector(args.connector, args.connector_arg, kind)
        else:
            from hardware.connectors import loader
            connector = acquire.connector_for(args.modality, loader.parse_args(args.connector_arg))
        summary = acquire.acquire(args.modality, connector, args.output, _tag_key(args),
                                  progress=lambda text: print(text, flush=True))
    except (acquire.CaptureError, ValueError) as exc:
        raise AppError(str(exc)) from exc
    print(f"recorded {args.modality} -> {summary['path']} ({summary['detail']}; checked by the "
          f"{args.modality} reader and the quality checks).")
    return 0


def command_connection_trials(args) -> int:
    """Mock connection trials for each biometric's driver (biometrics/capture/connection_trials.py)."""
    from biometrics.capture import connection_trials, plans
    names = args.modality or sorted(plans.PLANS)
    unknown = [m for m in names if m not in plans.PLANS]
    if unknown:
        raise AppError(f"unknown modality: {', '.join(unknown)}.")
    if args.trials < 1 or args.workers < 1:
        raise AppError("--trials and --workers must be at least 1.")
    results = connection_trials.run_many(names, args.trials, args.seed, args.workers,
                                         on_result=lambda r: print(connection_trials.report_line(r), flush=True))
    failing = [r["modality"] for r in results
               if r["connection_rate"] < args.min_rate or r["silent_corruption"] or r["wrong"]]
    if args.report_json:
        atomic_write_json(args.report_json, {"min_rate": args.min_rate, "results": results})
    print(f"{len(results) - len(failing)} of {len(results)} biometrics connected at {args.min_rate:.0%} or more "
          f"with no wrong outcome." + (f" Below: {', '.join(failing)}." if failing else ""))
    return 1 if failing else 0


def command_connector_check(args) -> int:
    from hardware.connectors import conformance
    connector = _connector(args.spec, args.connector_arg, None)
    report = conformance.run(connector, reads=args.reads, tag_key=_tag_key(args))
    for line in conformance.report_lines(report):
        print(line)
    if args.report_json:
        atomic_write_json(args.report_json, report)
        print(f"wrote {args.report_json}")
    return 0 if report["passed"] else 1


def _badge_code(args) -> str:
    if args.code is not None:
        return args.code
    if args.card_connector:
        return "card:" + _read_card(_connector(args.card_connector, args.connector_arg, "card"))["uid"].hex()
    if args.stream:
        return _read_scan(_stream(args.stream, "line"))["data"]
    if args.card_stream:
        return "card:" + _read_card(_stream(args.card_stream, "card"))["uid"].hex()
    return _read_scan(_line_connector(args.port, args.baud, args.connector, args.connector_arg))["data"]


def command_badge(args) -> int:
    from biometrics.engine import badges
    badge_map = _badges()
    try:
        if args.badge_action == "list":
            counts = badge_map.counts()
            for identity_id in sorted(counts):
                print(f"{identity_id}: {counts[identity_id]} badge(s)")
            if not counts:
                print("no badges are linked.")
            return 0
        if args.badge_action == "unlink":
            removed = badge_map.unlink(args.identity_id)
            print(f"removed {removed} badge(s) from {args.identity_id!r}.")
            return 0 if removed else 1
        try:
            _store().load(args.identity_id)
        except IdentityStoreError as exc:
            raise AppError(str(exc)) from exc
        code = _badge_code(args)
        master_key = _unlock_keyring(_load_or_create_keyring())
        added = badge_map.link(args.identity_id, code, master_key)
    except badges.BadgeError as exc:
        raise AppError(str(exc)) from exc
    print(f"linked the badge to {args.identity_id!r}." if added
          else f"that badge was already linked to {args.identity_id!r}.")
    return 0


def _identity_from_badge(args, master_key: bytes) -> str:
    from biometrics.engine import badges
    if args.badge_code is not None:
        code = args.badge_code
    elif args.badge_stream:
        code = _read_scan(_stream(args.badge_stream, "line"))["data"]
    elif args.badge_card_stream:
        code = "card:" + _read_card(_stream(args.badge_card_stream, "card"))["uid"].hex()
    elif args.badge_card_connector:
        code = "card:" + _read_card(_connector(args.badge_card_connector, args.connector_arg, "card"))["uid"].hex()
    else:
        code = _read_scan(_line_connector(args.badge_port, args.baud, args.badge_connector,
                                          args.connector_arg))["data"]
    try:
        identity_id = _badges().lookup(code, master_key)
    except badges.BadgeError as exc:
        raise AppError(str(exc)) from exc
    if identity_id is None:
        raise AppError("this badge is not linked to any identity.")
    print(f"badge identifies {identity_id!r}; checking biometrics.")
    return identity_id


# ------------------------------------------------------- attachment commands
def command_attach(args) -> int:
    """Attach an arbitrary file (any extension, or none at all) to an
    already-enrolled identity. The file's contents are never inspected,
    parsed, or assumed to be any particular format -- exactly the raw
    bytes on disk are sealed. Files larger than one chunk are stored as a
    chunked bundle."""
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    attachment_name = args.name or Path(args.file_path).name
    file_path = Path(args.file_path)
    if not file_path.is_file():
        raise AppError(f"no file found at {file_path}.")
    file_size = file_path.stat().st_size
    try:
        if file_size > bulk_attachments.DEFAULT_CHUNK_BYTES:
            updated = bulk_attachments.attach_large_bytes(
                record, attachment_name, file_path.read_bytes(), master_key,
            )
        else:
            updated = attachment_engine.attach_file(record, attachment_name, file_path, master_key)
    except (attachment_engine.AttachmentError, bulk_attachments.BulkAttachmentError) as exc:
        raise AppError(str(exc)) from exc
    store.save(updated)
    print(f"attached {attachment_name!r} ({file_size} bytes) to identity {args.identity_id!r}.")
    return 0


def command_attach_paths(args) -> int:
    """Attach any combination of files, folders, and/or drive roots to an
    identity as ONE bundle, zipping them first (preserving relative
    structure) and storing the zip as fixed-size sealed chunks."""
    # Fix 1 (2026-11-23, LTS-2028-COR-10, KI-006): reject a --chunk-mb outside
    # 1..MAX_CHUNK_MB up front, before the passphrase prompt. Previously the
    # value reached the bulk layer unchecked: zero crashed with a bare
    # ValueError, and a negative value attached a bundle with no data chunks
    # and reported success.
    if args.chunk_mb < 1 or args.chunk_mb > MAX_CHUNK_MB:
        raise AppError(
            f"--chunk-mb must be between 1 and {MAX_CHUNK_MB}."
        )
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    try:
        updated, report = bulk_attachments.attach_paths(
            record, args.name, args.paths, master_key, chunk_bytes=args.chunk_mb * 1024 * 1024,
        )
    except bulk_attachments.BulkAttachmentError as exc:
        raise AppError(str(exc)) from exc
    store.save(updated)
    print(json.dumps(report, indent=2, sort_keys=True))
    if report.get("files_skipped"):
        print(f"warning: {len(report['files_skipped'])} file(s) could not be read "
             f"and were skipped.", file=sys.stderr)
    return 0


def command_extract_attachment(args) -> int:
    """Decrypt a previously attached file straight back to disk, byte-for-
    byte identical to what was originally attached. Automatically detects
    and reassembles a chunked bundle if one exists under this name."""
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    has_bundle_manifest = f"{args.name}.manifest" in record.get("attachments", {})
    try:
        if has_bundle_manifest:
            data = bulk_attachments.restore_large_bytes(record, args.name, master_key)
            # Fix (2026-12-25, LTS-2028-1.3-SEC-9): written atomically and
            # owner-only instead of with write_bytes() and the umask default.
            atomic_write_bytes(args.output_path, data, file_mode=SENSITIVE_FILE_MODE)
        else:
            attachment_engine.extract_attachment_to_file(
                record, args.name, master_key, args.output_path
            )
    except (attachment_engine.AttachmentError, bulk_attachments.BulkAttachmentError) as exc:
        raise AppError(str(exc)) from exc
    print(f"extracted to {args.output_path}")
    return 0


def command_restore_paths(args) -> int:
    """Decrypt and unzip an attach-paths bundle back into a real directory tree."""
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring)
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    try:
        result = bulk_attachments.restore_paths(record, args.name, master_key, args.output_dir)
    except bulk_attachments.BulkAttachmentError as exc:
        raise AppError(str(exc)) from exc
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


def command_remove_attachment(args) -> int:
    """Remove a named attachment (or bulk bundle) from an identity."""
    keyring = _load_or_create_keyring()
    master_key = _unlock_keyring(keyring) if not args.no_unlock else None
    store = _store()
    try:
        record = store.load(args.identity_id)
    except IdentityStoreError as exc:
        raise AppError(str(exc)) from exc
    is_bundle = f"{args.name}.manifest" in record.get("attachments", {})
    if is_bundle:
        if master_key is None:
            master_key = _unlock_keyring(keyring)
        updated = bulk_attachments.remove_bulk_attachment(record, args.name, master_key)
    else:
        from biometrics.engine.attachments import remove_identity_attachment
        updated = remove_identity_attachment(record, args.name)
    store.save(updated)
    print(f"removed attachment {args.name!r} from identity {args.identity_id!r}.")
    return 0


# --------------------------------------------------------------- argparse
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="biometrics",
        description="Biometrics: local multimodal biometric enrollment and verification.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    make_samples = subparsers.add_parser(
        "make-samples", help="generate synthetic test samples."
    )
    make_samples.add_argument("seed", help="deterministic seed for generation.")
    make_samples.add_argument(
        "--modalities",
        nargs="+",
        choices=modalities.supported_modalities(),
        default=list(modalities.supported_modalities()),
    )
    make_samples.add_argument("--output-dir", default=None)
    make_samples.set_defaults(handler=command_make_samples)

    make_dataset = subparsers.add_parser(
        "make-dataset", help="write a synthetic test data set (people x captures, plus attacks).",
    )
    make_dataset.add_argument("output_dir", help="new or empty folder to write into.")
    make_dataset.add_argument("--modalities", nargs="+", default=None,
                              choices=sorted(sample_generator.CAPTURE_FILES),
                              help="modalities to generate (default: all).")
    make_dataset.add_argument("--people", type=int, default=10,
                              help=f"synthetic people (default 10, at most {dataset.MAX_PEOPLE}).")
    make_dataset.add_argument("--captures", type=int, default=3,
                              help=f"captures per person (default 3, 2 to {dataset.MAX_CAPTURES}).")
    make_dataset.add_argument("--seed", default="dataset", help="seed; the same seed makes the same data.")
    make_dataset.add_argument("--no-attacks", action="store_true",
                              help="skip the screen-replay and halftone-print attack images.")
    make_dataset.set_defaults(handler=command_make_dataset)

    check_dataset = subparsers.add_parser(
        "check-dataset", help="check a synthetic data set against its manifest.",
    )
    check_dataset.add_argument("output_dir", help="folder holding manifest.json.")
    check_dataset.set_defaults(handler=command_check_dataset)

    fuzz = subparsers.add_parser(
        "fuzz", help="feed damaged and random input to every reader and matcher; report bad failures.",
    )
    fuzz.add_argument("--modalities", nargs="+", default=None, choices=sorted(sample_generator.CAPTURE_FILES),
                      help="modalities to fuzz (default: all).")
    fuzz.add_argument("--iterations", type=int, default=200, help="damaged inputs per modality (default 200).")
    fuzz.add_argument("--seed", default="fuzz", help="seed; a finding's case number replays it.")
    fuzz.add_argument("--time-limit", type=float, default=5.0,
                      help="seconds one read may take before it counts as a finding (default 5).")
    fuzz.add_argument("--workers", type=int, default=1,
                      help="fuzz this many modalities at once in separate processes (default 1).")
    fuzz.add_argument("--report-json", default=None, help="write every finding as JSON here.")
    fuzz.set_defaults(handler=command_fuzz)

    spoof = subparsers.add_parser(
        "spoof-trials", help="try to fool every reader with replays, altered copies, morphs, empty and "
                             "foreign probes and screen attacks; report defects.",
    )
    spoof.add_argument("--modalities", nargs="+", default=None, choices=sorted(sample_generator.CAPTURE_FILES),
                       help="modalities to try (default: all).")
    spoof.add_argument("--people", type=int, default=6,
                       help=f"synthetic people per modality, {spoof_trials.MIN_PEOPLE} to "
                            f"{spoof_trials.MAX_PEOPLE} (default 6).")
    spoof.add_argument("--captures", type=int, default=3,
                       help=f"captures per person, {spoof_trials.MIN_CAPTURES} to "
                            f"{spoof_trials.MAX_CAPTURES} (default 3).")
    spoof.add_argument("--seed", default="spoof", help="seed for the synthetic people and alterations.")
    spoof.add_argument("--workers", type=int, default=1,
                       help="try this many modalities at once in separate processes (default 1).")
    spoof.add_argument("--report-json", default=None, help="write the full report as JSON here.")
    spoof.set_defaults(handler=command_spoof_trials)

    unlock = subparsers.add_parser(
        "unlock", help="clear an identity's lockout after failed verifications (needs the passphrase).",
    )
    unlock.add_argument("identity_id")
    unlock.set_defaults(handler=command_unlock)

    record_video = subparsers.add_parser(
        "record-video", help="generate a synthetic video capture file."
    )
    record_video.add_argument("output", help="output .brvid path.")
    record_video.add_argument("--seed", default="video-capture")
    record_video.add_argument("--frames", type=int, default=sample_generator.DEFAULT_VIDEO_FRAME_COUNT)
    record_video.add_argument("--frame-rate", type=int, default=sample_generator.DEFAULT_VIDEO_FRAME_RATE)
    record_video.set_defaults(handler=command_record_video)

    probe_video = subparsers.add_parser(
        "probe-video", help="print BRVID file header metadata."
    )
    probe_video.add_argument("path")
    probe_video.set_defaults(handler=command_probe_video)

    devices = subparsers.add_parser("devices", help="list connectors and serial ports, or find Brisart Stream devices.")
    devices.add_argument("--detect", "--discover", dest="discover", action="store_true",
                         help="run the Brisart Auto Detector: cameras, stream devices and serial ports on this computer.")
    devices.add_argument("--network", action="store_true", help="also ask the local network (implies --discover).")
    devices.add_argument("--seconds", type=float, default=1.0, help="how long to wait for network answers (default 1).")
    devices.add_argument("--cameras", action="store_true", help="list this computer's cameras (webcams).")
    devices.add_argument("--serve-camera", type=int, metavar="N",
                         help="serve camera N as a Brisart Stream until Ctrl+C (--network also serves the network).")
    devices.set_defaults(handler=command_devices)

    import_image = subparsers.add_parser(
        "import-image", help="convert a photo (JPEG, PNG, BMP, ...) to a grayscale capture file.")
    import_image.add_argument("input")
    import_image.add_argument("output", help="output .pgm, .png or .pbm.")
    import_image.add_argument("--crop", default=None,
                              help="LEFT,TOP,WIDTH,HEIGHT in the original photo's pixels.")
    import_image.add_argument("--max-side", type=int, default=1024,
                              help="shrink so the longer side is at most this (default 1024).")
    import_image.add_argument("--max-decode-pixels", type=int, default=1_500_000,
                              help="decode big JPEGs at 1/2, 1/4 or 1/8 size to stay under this.")
    import_image.set_defaults(handler=command_import_image)

    import_video = subparsers.add_parser(
        "import-video", help="convert a Motion-JPEG AVI, or a folder of numbered images, to BRVID002.")
    import_video.add_argument("input")
    import_video.add_argument("output", help="output .brvid.")
    import_video.add_argument("--seconds", type=float, default=10.0, help="length to take (default 10).")
    import_video.add_argument("--fps", type=float, default=10, help="frames per second (default 10).")
    import_video.add_argument("--max-side", type=int, default=640, help="longest side (default 640).")
    import_video.add_argument("--spectrum", default="visible",
                              choices=["visible", "near_infrared", "thermal_infrared"])
    import_video.set_defaults(handler=command_import_video)

    capture = subparsers.add_parser(
        "capture", help="capture a still or clip through a frame connector, or from a device's output folder.")
    capture.add_argument("output", help=".pgm/.png for a still, .brvid for --clip.")
    where = capture.add_mutually_exclusive_group(required=True)
    where.add_argument("--connector", help="frame connector: built-in name or path/to/file.py:ClassName.")
    where.add_argument("--camera", help="shorthand for the http-camera connector: a network camera's "
                                         "http:// snapshot or MJPEG URL.")
    where.add_argument("--from-folder", help="wait for the next image a scanner or camera saves here.")
    where.add_argument("--stream", help="read frames from " + STREAM_HELP)
    capture.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE",
                         help="argument passed to the connector; repeat as needed.")
    capture.add_argument("--tag-key-file", default=None,
                         help="require every frame to carry an HMAC tag made with this key.")
    capture.add_argument("--clip", type=float, default=None, help="record this many seconds instead of a still.")
    capture.add_argument("--fps", type=float, default=10, help="clip frames per second (default 10).")
    capture.add_argument("--skip", type=int, default=10,
                         help="frames to discard before a still so exposure settles (default 10).")
    capture.add_argument("--crop", default=None, help="LEFT,TOP,WIDTH,HEIGHT of the still.")
    capture.add_argument("--max-side", type=int, default=1024, help="longest side of the result.")
    capture.add_argument("--timeout", type=float, default=60, help="seconds to wait for --from-folder (default 60).")
    capture.add_argument("--spectrum", default="visible",
                         choices=["visible", "near_infrared", "thermal_infrared"],
                         help="what a --camera camera sees; other connectors report it themselves.")
    capture.set_defaults(handler=command_capture)

    scan = subparsers.add_parser("scan", help="read one barcode or QR code through a line connector.")
    scan.add_argument("--port", default="stdin",
                      help="stdin for keyboard-wedge scanners (default), or a serial port for the "
                           "serial connector (COM3, /dev/ttyACM0 ...).")
    scan.add_argument("--connector", default=None, help="line connector to use instead of --port.")
    scan.add_argument("--stream", default=None, help="read the scan from " + STREAM_HELP)
    scan.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE")
    scan.add_argument("--baud", type=int, default=9600)
    scan.add_argument("--require-identifier", action="store_true",
                      help="refuse scans without an AIM symbology prefix.")
    scan.set_defaults(handler=command_scan)

    read_card = subparsers.add_parser("read-card", help="read one smart card, NFC tag or RFID card.")
    card_source = read_card.add_mutually_exclusive_group(required=True)
    card_source.add_argument("--stream", help="read the card from " + STREAM_HELP)
    card_source.add_argument("--connector", help="card connector: built-in name or file.py:Class.")
    read_card.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE")
    read_card.add_argument("--tag-key-file", default=None, help="require an HMAC tag made with this key.")
    read_card.set_defaults(handler=command_read_card)

    record = subparsers.add_parser(
        "record", help="capture any biometric from its device, the way its capture plan says (--how shows it).")
    record.add_argument("output", nargs="?", help="output file (.pgm, .brvid, .csv or .wav, by the plan).")
    record.add_argument("--modality", required=True)
    record.add_argument("--how", action="store_true", help="print how this biometric is captured and stop.")
    record_source = record.add_mutually_exclusive_group()
    record_source.add_argument("--stream", help="read from " + STREAM_HELP)
    record_source.add_argument("--connector", help="connector: built-in name or file.py:Class (default: the "
                                                   "plan's connector, with --connector-arg overriding its "
                                                   "settings).")
    record.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE")
    record.add_argument("--tag-key-file", default=None, help="require an HMAC tag made with this key.")
    record.set_defaults(handler=command_record)

    trials = subparsers.add_parser("connection-trials",
                                   help="run mock connection trials through every biometric's driver.")
    trials.add_argument("--modality", action="append", default=[], help="a biometric (repeat; default all).")
    trials.add_argument("--trials", type=int, default=10000, help="trials per biometric (default 10000).")
    trials.add_argument("--seed", default="0")
    trials.add_argument("--workers", type=int, default=1, help="processes to use (default 1).")
    trials.add_argument("--min-rate", type=float, default=0.8,
                        help="least share of trials that must connect (default 0.8).")
    trials.add_argument("--report-json", default=None)
    trials.set_defaults(handler=command_connection_trials)

    check = subparsers.add_parser("connector-check", help="run the connector test kit on a connector.")
    check.add_argument("spec", help="built-in name or path/to/file.py:ClassName.")
    check.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE")
    check.add_argument("--reads", type=int, default=5, help="items to read and check (default 5).")
    check.add_argument("--tag-key-file", default=None, help="require every item to carry a valid tag.")
    check.add_argument("--report-json", default=None)
    check.set_defaults(handler=command_connector_check)

    badge = subparsers.add_parser("badge", help="link badges (barcodes, QR, cards) to identities.")
    badge_actions = badge.add_subparsers(dest="badge_action", required=True)
    badge_link = badge_actions.add_parser("link", help="link a badge to an identity.")
    badge_link.add_argument("identity_id")
    badge_source = badge_link.add_mutually_exclusive_group(required=True)
    badge_source.add_argument("--code", help="the badge code as text.")
    badge_source.add_argument("--port", help="scan it now: stdin, COM3, /dev/ttyACM0 ...")
    badge_source.add_argument("--connector", help="scan it now through this line connector.")
    badge_source.add_argument("--card-connector", help="read the card's UID through this card connector.")
    badge_source.add_argument("--stream", help="scan it now from " + STREAM_HELP)
    badge_source.add_argument("--card-stream", help="read the card's UID now from " + STREAM_HELP)
    badge_link.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE")
    badge_link.add_argument("--baud", type=int, default=9600)
    badge_unlink = badge_actions.add_parser("unlink", help="remove every badge of an identity.")
    badge_unlink.add_argument("identity_id")
    badge_actions.add_parser("list", help="how many badges each identity has.")
    badge.set_defaults(handler=command_badge)

    migrate = subparsers.add_parser(
        "migrate", help="re-encrypt the keyring and identities with the current BSR2 formats.",
    )
    migrate.add_argument("--yes", action="store_true", help="skip the confirmation prompt.")
    migrate.set_defaults(handler=command_migrate)

    enroll = subparsers.add_parser("enroll", help="enroll a new identity.")
    enroll.add_argument("identity_id")
    enroll.add_argument("--label", required=True)
    for modality, help_text in MODALITY_OPTIONS:
        enroll.add_argument(
            _flag(modality), dest=modality, default=None, nargs="+", action="extend",
            help=help_text + f" Give up to {enrollment.MAX_CAPTURES} captures to enrol them together.")
    enroll.add_argument(
        "--allow-static", action="store_true",
        help="skip the video liveness gate and allow enrolling a static (no-motion) clip.",
    )
    enroll.add_argument(
        "--allow-low-quality", action="store_true",
        help="enrol captures that fail the quality check (blur, contrast, exposure, level).",
    )
    enroll.add_argument(
        "--skip-attack-check", action="store_true",
        help="do not screen camera captures for screen-replay or print patterns.",
    )
    enroll_keep = enroll.add_mutually_exclusive_group()
    enroll_keep.add_argument(
        "--keep-pictures", action="store_true",
        help="also seal a copy of each picture among the captures onto the profile (up to 40 per "
             "modality, 2 MiB each); otherwise the keep_pictures setting decides, off by default.",
    )
    enroll_keep.add_argument(
        "--no-keep-pictures", action="store_true",
        help="seal only the templates, even if the keep_pictures setting is on.",
    )
    enroll.set_defaults(handler=command_enroll)

    verify = subparsers.add_parser("verify", help="verify a probe against an enrolled identity.")
    verify.add_argument("identity_id", nargs="?", default=None,
                        help="identity to check; leave out when using --badge-code or --badge-port.")
    verify.add_argument("--badge-code", default=None,
                        help="find the identity from this badge code instead of an ID.")
    verify.add_argument("--badge-port", default=None,
                        help="read the badge from a scanner: stdin (keyboard-wedge), COM3, /dev/ttyACM0 ...")
    verify.add_argument("--badge-connector", default=None,
                        help="read the badge from this line connector (built-in name or file.py:Class).")
    verify.add_argument("--badge-card-connector", default=None,
                        help="read the badge card's UID from this card connector.")
    verify.add_argument("--badge-stream", default=None, help="read the badge scan from " + STREAM_HELP)
    verify.add_argument("--badge-card-stream", default=None, help="read the badge card's UID from " + STREAM_HELP)
    verify.add_argument("--connector-arg", action="append", default=[], metavar="KEY=VALUE",
                        help="argument for the badge connector; repeat as needed.")
    verify.add_argument("--baud", type=int, default=9600, help="serial scanner speed (default 9600).")
    for modality, help_text in MODALITY_OPTIONS:
        verify.add_argument(_flag(modality), dest=modality, default=None, help=help_text)
    rule = verify.add_mutually_exclusive_group()
    rule.add_argument(
        "--any-match",
        action="store_true",
        help="accept if any one requested modality matches, instead of requiring all.",
    )
    rule.add_argument(
        "--fusion",
        action="store_true",
        help="decide on the weighted combined score of all requested modalities.",
    )
    verify.add_argument(
        "--allow-static", action="store_true",
        help="skip the video liveness gate and score a static (no-motion) clip anyway.",
    )
    verify.add_argument(
        "--skip-attack-check", action="store_true",
        help="do not screen camera probes for screen-replay or print patterns.",
    )
    verify.add_argument(
        "--clearance", default="standard", choices=list(fusion.CLEARANCE_LEVELS),
        help="evidence level to require; above standard needs several independent modalities.",
    )
    verify.add_argument(
        "--reject-replays", action="store_true",
        help="refuse a probe file presented before, or one identical to an enrolment capture "
             "(always on above standard clearance).",
    )
    verify.add_argument(
        "--calibration", default=None,
        help="fusion calibration file (from benchmark or evaluate --calibration-out).",
    )
    verify.set_defaults(handler=command_verify)

    quality = subparsers.add_parser(
        "quality", help="check captures for enrolment quality and attack patterns.",
    )
    for modality, help_text in MODALITY_OPTIONS:
        quality.add_argument(_flag(modality), dest=modality, default=None, nargs="+",
                             action="extend", help=help_text)
    quality.set_defaults(handler=command_quality)

    evaluate = subparsers.add_parser(
        "evaluate", help="measure error rates and suggest a threshold on your own captures.",
    )
    evaluate.add_argument("modality", choices=modalities.supported_modalities())
    evaluate.add_argument("data_dir", help="folder with one sub-folder of captures per person.")
    evaluate.add_argument("--threshold", type=float, default=None,
                          help="threshold to report rates at (default: the modality's).")
    evaluate.add_argument("--target-far", type=float, default=0.01,
                          help="false accept rate to suggest a threshold for (default 0.01).")
    evaluate.add_argument("--max-impostor-pairs", type=int, default=20000,
                          help="sample impostor pairs down to this many (default 20000).")
    evaluate.add_argument("--curve-csv", default=None, help="write threshold,far,frr CSV here.")
    evaluate.add_argument("--report-json", default=None, help="write the full report as JSON here.")
    evaluate.add_argument("--calibration-out", default=None,
                          help="add this modality's score model to a fusion calibration file.")
    evaluate.set_defaults(handler=command_evaluate)

    bench = subparsers.add_parser(
        "benchmark", help="measure single, combined and attack-screen error rates on synthetic people.",
    )
    bench.add_argument("--modalities", nargs="+", default=None, choices=benchmark.BENCHMARK_MODALITIES,
                       help="modalities to test (default: " + ", ".join(BENCHMARK_DEFAULT_MODALITIES) + ").")
    bench.add_argument("--people", type=int, default=20, help="synthetic people (default 20, at least 4).")
    bench.add_argument("--captures", type=int, default=3, help="captures per person (default 3).")
    bench.add_argument("--seed", default="benchmark", help="seed for the synthetic people.")
    bench.add_argument("--target-far", type=float, default=0.001,
                       help="false accept rate to quote acceptance at (default 0.001).")
    bench.add_argument("--no-attacks", action="store_true", help="skip the attack-screen test.")
    bench.add_argument("--report-json", default=None, help="write the full report as JSON here.")
    bench.add_argument("--calibration-out", default=None,
                       help="write the fitted fusion calibration here (merged with any already there).")
    bench.set_defaults(handler=command_benchmark)

    inspect = subparsers.add_parser("inspect", help="show a non-secret summary of one identity.")
    inspect.add_argument("identity_id")
    inspect.set_defaults(handler=command_inspect)

    list_command = subparsers.add_parser("list", help="list all enrolled identities.")
    list_command.set_defaults(handler=command_list)

    photos = subparsers.add_parser(
        "photos", help="a profile's sealed pictures, numbered per part (ear-1, ear-2, ...).")
    photo_actions = photos.add_subparsers(dest="photos_action", required=True)
    photos_list = photo_actions.add_parser(
        "list", help="the pictures of one profile by part; with no profile, which profiles have any.")
    photos_list.add_argument("identity_id", nargs="?", default=None, help="a profile's id or exact name.")
    photos_export = photo_actions.add_parser(
        "export", help="write a profile's pictures, opened, to <folder>/<name>/<part>/<part>-<n>.<ext> "
                       "(needs the passphrase; the files are not encrypted).")
    photos_export.add_argument("identity_id", help="a profile's id or exact name.")
    photos_export.add_argument("output_dir")
    photos_export.add_argument("--part", action="append", default=[], metavar="PART",
                               help="only this part (repeat for more); default all.")
    photos.set_defaults(handler=command_photos)

    traits = subparsers.add_parser(
        "traits", help="how the camera sees a profile: eye and hair colour, glasses, height, weight guess and more.")
    trait_actions = traits.add_subparsers(dest="traits_action", required=True)
    cal = trait_actions.add_parser(
        "calibrate", help="tell the tool the camera's height above the floor, its tilt and its vertical field of "
                          "view, so a standing person's height can be measured.")
    cal.add_argument("--camera-height-cm", type=float, default=None, help="lens height above the floor.")
    cal.add_argument("--pitch-deg", type=float, default=None, help="tilt below horizontal (0 = level).")
    cal.add_argument("--vfov-deg", type=float, default=None, help="vertical field of view of the picture.")
    cal.add_argument("--clear", action="store_true", help="forget the calibration (height is then not measured).")
    read = trait_actions.add_parser("read", help="switch reading and keeping appearance traits in Live View on or off.")
    read.add_argument("state", choices=["on", "off"])
    show = trait_actions.add_parser("show", help="what the camera has seen of one profile (needs the passphrase).")
    show.add_argument("identity_id", help="a profile's id or exact name.")
    tell = trait_actions.add_parser(
        "tell", help="tell the tool what is true of a profile: its weight, height or a trait (needs the passphrase).")
    tell.add_argument("identity_id", help="a profile's id or exact name.")
    tell.add_argument("--weight-kg", type=float, default=None, help="this profile's real weight.")
    tell.add_argument("--height-cm", type=float, default=None, help="this profile's real height.")
    tell.add_argument("--trait", action="append", default=[], metavar="NAME=VALUE",
                      help="e.g. eye_colour=brown, hair_length=long (repeat for more).")
    tell.add_argument("--forget", action="append", default=[], metavar="NAME", help="remove something told earlier.")
    trait_actions.add_parser(
        "learn", help="fit the weight model and the camera's height correction from every profile that has been told a "
                      "weight or a height (needs the passphrase).")
    traits.set_defaults(handler=command_traits)

    typing = subparsers.add_parser(
        "typing", help="learn or recognise a person's typing rhythm from free text (a key,down_ms,up_ms file).")
    typing_actions = typing.add_subparsers(dest="typing_action", required=True)
    t_learn = typing_actions.add_parser("learn", help="add a typing recording to a profile (needs the passphrase).")
    t_learn.add_argument("identity_id", help="a profile's id or exact name.")
    t_learn.add_argument("file", help="a CSV of key,down_ms,up_ms for free-typed text.")
    t_identify = typing_actions.add_parser("identify", help="say whose typing a recording is (needs the passphrase).")
    t_identify.add_argument("file", help="a CSV of key,down_ms,up_ms.")
    t_show = typing_actions.add_parser("show", help="how much typing a profile has learned.")
    t_show.add_argument("identity_id", help="a profile's id or exact name.")
    typing.set_defaults(handler=command_typing)

    auto = subparsers.add_parser("auto-profiles", help="sort unlabelled captures into profiles automatically.")
    auto.add_argument("paths", nargs="*", help="files or folders of photos, WAV/CSV recordings and video clips.")
    auto.add_argument("--create", action="store_true",
                      help="make a new numbered profile for each person nobody has enrolled.")
    auto.add_argument("--by-folder", action="store_true", help="treat each folder as one person.")
    auto.add_argument("--image-modality", default="face",
                      help="modality photos are read as (default face).")
    auto.add_argument("--dry-run", action="store_true", help="show the plan; save nothing.")
    auto.add_argument("--strengthen", action="store_true",
                      help="add matched files to the existing profiles' templates as further captures.")
    auto.add_argument("--purge", action="store_true", help="delete every automatic profile (auto-NNNN).")
    auto_keep = auto.add_mutually_exclusive_group()
    auto_keep.add_argument("--keep-pictures", action="store_true",
                           help="keep a sealed copy of each photo on the profile it is filed under "
                                "(otherwise the keep_pictures setting decides, off by default).")
    auto_keep.add_argument("--no-keep-pictures", action="store_true",
                           help="do not, even if the keep_pictures setting is on.")
    auto.set_defaults(handler=command_auto_profiles)

    delete = subparsers.add_parser("delete", help="delete an enrolled identity.")
    delete.add_argument("identity_id")
    delete.set_defaults(handler=command_delete)

    attach = subparsers.add_parser(
        "attach", help="attach an arbitrary file (any extension, or none) to an identity."
    )
    attach.add_argument("identity_id")
    attach.add_argument("file_path")
    attach.add_argument("--name", default=None,
                        help="attachment name to store it under; defaults to the file's own name.")
    attach.set_defaults(handler=command_attach)

    attach_paths = subparsers.add_parser(
        "attach-paths",
        help="attach any combination of files/folders/drive roots as one bundle.",
    )
    attach_paths.add_argument("identity_id")
    attach_paths.add_argument("name", help="bundle name to store it under.")
    attach_paths.add_argument("paths", nargs="+",
                              help="one or more file, folder, or drive root paths.")
    attach_paths.add_argument("--chunk-mb", type=int, default=8,
                              help=f"chunk size in MiB (default 8; must be 1..{MAX_CHUNK_MB}).")
    attach_paths.set_defaults(handler=command_attach_paths)

    extract_attachment = subparsers.add_parser(
        "extract-attachment", help="decrypt an attached file (or bundle) back to disk."
    )
    extract_attachment.add_argument("identity_id")
    extract_attachment.add_argument("name")
    extract_attachment.add_argument("output_path")
    extract_attachment.set_defaults(handler=command_extract_attachment)

    restore_paths = subparsers.add_parser(
        "restore-paths", help="decrypt and unzip an attach-paths bundle into a real directory tree."
    )
    restore_paths.add_argument("identity_id")
    restore_paths.add_argument("name")
    restore_paths.add_argument("output_dir")
    restore_paths.set_defaults(handler=command_restore_paths)

    remove_attachment = subparsers.add_parser(
        "remove-attachment", help="remove a named attachment (or bundle) from an identity."
    )
    remove_attachment.add_argument("identity_id")
    remove_attachment.add_argument("name")
    remove_attachment.add_argument("--no-unlock", action="store_true",
                                   help="skip unlocking if this is definitely not a chunked bundle.")
    remove_attachment.set_defaults(handler=command_remove_attachment)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    try:
        return args.handler(args)
    except AppError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except EncryptionNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
