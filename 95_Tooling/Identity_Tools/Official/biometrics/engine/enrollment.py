"""
File: biometrics/engine/enrollment.py

Purpose
-------
Enrollment: turning raw biometric input into a sealed, stored template.

Public interface:
- capture_count(record, modality, master_key) -> int -- captures held by
  one template (MAX_CAPTURES at most).
- merge_identities(target, source, master_key) -> (record, moved) -- fold
  one profile's templates and attachments into another (re-sealed for the
  target's id); used when Live View finds one person under two profiles.
- class EnrollmentError(ValueError) -- Raised when enrollment cannot proceed.
- create_identity(identity_id, label, master_key) -- Create a fresh identity
  record bound to the current device.
- enroll_modality(record, modality, source_path, master_key,
  allow_static=False, allow_low_quality=False, skip_attack_check=False) --
  Check, extract, seal, and attach a template for one modality, from one
  capture or up to MAX_CAPTURES.
- enroll_identity(identity_id, label, master_key, modality_sources,
  allow_static=False, allow_low_quality=False, skip_attack_check=False) --
  Convenience wrapper: create an identity and enroll several modalities at
  once.
- MAX_CAPTURES -- Most captures one template can hold (5).
- add_captures(record, modality, paths, master_key) -> (record, added,
  refused) -- strengthen an existing template with further captures of the
  same person: each must pass the same checks as enrolment and match the
  template's first (enrolment) capture; the first capture is always kept
  and the newest others fill the remaining MAX_CAPTURES - 1 places.

Design notes:

The flow for enrolling one modality is, for each capture: check it
(``biometrics.features.capture_quality``), screen camera images for screen
and print patterns (``biometrics.features.presentation_attack``), and extract
a feature vector (via ``biometrics.engine.modalities``). With several
captures, each must match at least one other at the default threshold, and
they are ordered by how well each agrees with the rest. The best-agreeing
vector is stored as ``vector`` and the others as ``extra_vectors``, so a
release that knows only ``vector`` still verifies against the best capture.
The payload is serialised as JSON together with the extractor's template
version (``modalities.template_version``), sealed as a BSR2 envelope bound to
a context that names the identity and modality (via
``crypto.context.template_context``), and attached to the identity record. Persisting the record is the caller's responsibility
(typically ``biometrics.app``), so this module can be exercised in tests
without touching the filesystem.

LIVENESS GATE (video modality only): a static clip is refused at enrollment
time by default, so a photograph cannot be baked into a template and make the
verification-time gate meaningless. The check is
biometrics.features.liveness.assess_liveness(). Pass allow_static=True (wired
to the CLI's --allow-static flag) to override this and enroll a static clip
anyway.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.video (biometrics/codecs/video.py)
- biometrics.engine.modalities (biometrics/engine/modalities.py)
- biometrics.features.capture_quality, presentation_attack
  (biometrics/features/)
- biometrics.features.liveness (biometrics/features/liveness.py)
- biometrics.identity.device_key (biometrics/identity/device_key.py)
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
- crypto.context (crypto/context.py)
- crypto.envelope (crypto/envelope.py) -- seal_json, and open_json for add_captures
- crypto.rng (crypto/rng.py)
Standard library: none.
Imported by:
- biometrics/app.py
- gui/tabs/tab_biometrics.py
Covered by tests: biometrics/tests/test_enrollment_overwrite.py,
biometrics/tests/test_liveness.py, biometrics/tests/test_multimodal_flow.py,
biometrics/tests/test_sealed_biometrics_flow.py,
biometrics/tests/test_enrolment_checks_flow.py.

Settings / parameters
---------------------
- MAX_CAPTURES = 5. CONTINUITY_MARGIN = 0.15 -- the most add_captures(margin=)
  may lower the match a capture needs.
- allow_static=False -- Video liveness gate on (CLI --allow-static).
- allow_low_quality=False -- Quality check on (CLI --allow-low-quality).
- skip_attack_check=False -- Attack screen on (CLI --skip-attack-check).

Edge cases
----------
- _require_video_liveness() raises EnrollmentError: "failed to read video
  source for liveness check: {...}"
- _require_video_liveness() raises EnrollmentError: "liveness assessment
  failed: {...}"
- _require_video_liveness() raises EnrollmentError: "video source shows no
  genuine motion (motion_energy={...}, threshold={...}); a static photograph
  cannot be enrolled as a video template. Pass --allow-static to override
  this."
- enroll_modality() raises EnrollmentError: "failed to extract {...} features
  from {...}: {...}"
- enroll_modality() raises EnrollmentError for no captures or more than
  MAX_CAPTURES; for a capture with quality problems ("... is not good enough
  to enrol: ..."); for a flagged screen or print pattern; and for a capture
  that matches none of the others ("... does not match any other capture
  ..."). An unknown modality raises UnsupportedModalityError before any file
  is read.
- enroll_identity() raises EnrollmentError: "at least one modality source is
  required."
- _require_video_liveness(): translates LivenessError into EnrollmentError;
  other exceptions may still propagate.
- _require_video_liveness(): translates video_codec.VideoFormatError into
  EnrollmentError; other exceptions may still propagate.
- enroll_modality(): translates (OSError, ValueError) into EnrollmentError;
  other exceptions may still propagate.
- enroll_modality(): catches modalities.UnsupportedModalityError for cleanup or
  bookkeeping, then re-raises it unchanged.

Known limitations
-----------------
- Tracked in docs/KNOWN_ISSUES.md: KI-001: Video liveness threshold is
  uncalibrated against real camera hardware; KI-021: the attack screen is a
  heuristic.
- Several captures cost one comparison per pair at enrolment and one per
  capture at every verification, and enlarge the sealed template.
- add_captures() checks new captures against the first enrolment capture
  only, so a profile cannot drift step by step towards someone else, but a
  poor first capture also limits what can be added.
- Security rests on BSR2, a custom research construction that has not been
  independently audited (see docs/SECURITY.md); do not treat it as a
  replacement for vetted, audited cryptography.

Examples
--------
Call shapes only, not a runnable script: identity_id, label, master_key,
record, modality, source_path, modality_sources stand for values the caller
supplies.

::

    from biometrics.engine.enrollment import (
        create_identity,
        enroll_modality,
        enroll_identity,
    )
    create_identity(identity_id, label, master_key)
    enroll_modality(record, modality, source_path, master_key)
    enroll_identity(identity_id, label, master_key, modality_sources)
"""

from biometrics.codecs import video as video_codec
from biometrics.engine import modalities
from biometrics.features import capture_quality, presentation_attack
from biometrics.features.liveness import LivenessError, assess_liveness
from biometrics.identity import device_key
from biometrics.identity.identity_record import new_record, set_template
from crypto.context import template_context
from crypto.envelope import open_json, seal_json
from crypto.rng import new_generator


class EnrollmentError(ValueError):
    """Raised when enrollment cannot proceed."""


def create_identity(identity_id: str, label: str, master_key: bytes) -> dict:
    """Create a fresh identity record bound to the current device.

    No templates are attached yet; call :func:`enroll_modality` for each
    modality to enroll.
    """
    binding = device_key.bind_device(master_key)
    return new_record(identity_id, label, binding)


def _require_video_liveness(source_path, allow_static: bool) -> None:
    if allow_static:
        return
    try:
        decoded = video_codec.read_video(source_path)
    except video_codec.VideoFormatError as exc:
        raise EnrollmentError(f"failed to read video source for liveness check: {exc}") from exc
    try:
        liveness = assess_liveness(decoded["width"], decoded["height"], decoded["frames"])
    except LivenessError as exc:
        raise EnrollmentError(f"liveness assessment failed: {exc}") from exc
    if not liveness["is_live"]:
        raise EnrollmentError(
            "video source shows no genuine motion (motion_energy="
            f"{liveness['motion_energy']:.4f}, threshold={liveness['threshold']:.4f}); "
            "a static photograph cannot be enrolled as a video template. "
            "Pass --allow-static to override this."
        )


MAX_CAPTURES = 5
CONTINUITY_MARGIN = 0.15


def _capture_paths(source) -> list:
    """One path, or a list/tuple of 1 to MAX_CAPTURES paths, as a list."""
    paths = list(source) if isinstance(source, (list, tuple)) else [source]
    if not paths:
        raise EnrollmentError("at least one capture is required.")
    if len(paths) > MAX_CAPTURES:
        raise EnrollmentError(
            f"{len(paths)} captures given; at most {MAX_CAPTURES} can be enrolled per modality.")
    return paths


def _screen_capture(modality: str, path, allow_low_quality: bool,
                    skip_attack_check: bool) -> None:
    """Refuse a capture that fails the quality check or the attack screen."""
    if not allow_low_quality:
        try:
            report = capture_quality.assess(modality, path)
        except capture_quality.CaptureQualityError as exc:
            raise EnrollmentError(str(exc)) from exc
        if not report["acceptable"]:
            raise EnrollmentError(
                f"{modality} capture {str(path)!r} is not good enough to enrol: "
                + " ".join(report["problems"])
                + " Capture it again, or pass --allow-low-quality to enrol it anyway.")
    if not skip_attack_check and presentation_attack.applies_to(modality):
        try:
            screen = presentation_attack.assess_image(path)
        except (OSError, ValueError) as exc:
            raise EnrollmentError(f"cannot screen {str(path)!r} for attacks: {exc}") from exc
        if screen["is_attack"]:
            raise EnrollmentError(
                f"{modality} capture {str(path)!r} shows a regular screen or print "
                f"pattern (score {screen['pattern_score']:.2f}, limit "
                f"{screen['threshold']:.2f}), as a photo of a screen or a printout "
                f"would. Pass --skip-attack-check only if you know it is genuine.")


def _order_captures(modality: str, paths: list, vectors: list) -> list:
    """Captures ordered best-agreeing first; refuse any that matches none of the others."""
    if len(vectors) == 1:
        return vectors
    threshold = modalities.default_threshold(modality)
    scores = [[0.0] * len(vectors) for _ in vectors]
    for i in range(len(vectors)):
        for j in range(i + 1, len(vectors)):
            scores[i][j] = scores[j][i] = modalities.compare(modality, vectors[i], vectors[j])
    for i, row in enumerate(scores):
        best = max(score for j, score in enumerate(row) if j != i)
        if best < threshold:
            raise EnrollmentError(
                f"{modality} capture {str(paths[i])!r} does not match any other "
                f"capture (best score {best:.3f}, threshold {threshold:.3f}); "
                f"check that every capture is of the same person.")
    order = sorted(range(len(vectors)),
                   key=lambda i: -sum(s for j, s in enumerate(scores[i]) if j != i))
    return [vectors[i] for i in order]


def enroll_modality(
    record: dict,
    modality: str,
    source_path,
    master_key: bytes,
    allow_static: bool = False,
    allow_low_quality: bool = False,
    skip_attack_check: bool = False,
) -> dict:
    """Check, extract, seal, and attach a template for one modality.

    ``source_path`` is one capture or a list of up to MAX_CAPTURES captures
    of the same person. Every capture must pass the quality check (unless
    ``allow_low_quality``) and, for camera modalities, the presentation-attack
    screen (unless ``skip_attack_check``); with several captures each must
    match at least one other. The capture that agrees best with the rest is
    stored as ``vector`` and the others as ``extra_vectors``.

    Returns a new record with the template attached; the input ``record`` is
    not mutated (see ``identity_record.set_template``). ``allow_static`` only
    affects the video modality's liveness gate.
    """
    modalities.default_threshold(modality)  # unknown names fail before any file is read
    paths = _capture_paths(source_path)
    vectors = []
    for path in paths:
        if modality == "video":
            _require_video_liveness(path, allow_static)
        _screen_capture(modality, path, allow_low_quality, skip_attack_check)
        try:
            vectors.append(modalities.extract_from_path(modality, path))
        except modalities.UnsupportedModalityError:
            raise
        except (OSError, ValueError) as exc:
            raise EnrollmentError(
                f"failed to extract {modality} features from {path!r}: {exc}"
            ) from exc
    vectors = _order_captures(modality, paths, vectors)
    payload = {
        "modality": modality,
        "vector": vectors[0],
        "template_version": modalities.template_version(modality),
    }
    if len(vectors) > 1:
        payload["extra_vectors"] = vectors[1:]
    context = template_context(record["identity_id"], modality)
    rng = new_generator(f"enrollment-{modality}")
    envelope = seal_json(master_key, payload, context, rng)
    return set_template(record, modality, envelope)


def enroll_identity(
    identity_id: str,
    label: str,
    master_key: bytes,
    modality_sources: dict,
    allow_static: bool = False,
    allow_low_quality: bool = False,
    skip_attack_check: bool = False,
) -> dict:
    """Convenience wrapper: create an identity and enroll several modalities
    at once.

    ``modality_sources`` maps modality name to a source file path or a list
    of paths, e.g. ``{"voice": "sample.wav", "face": ["f1.pgm", "f2.pgm"]}``.
    At least one modality is required, since an identity record with zero
    templates cannot ever be verified against. The three flags apply to every
    modality in the call (see :func:`enroll_modality`).
    """
    if not modality_sources:
        raise EnrollmentError("at least one modality source is required.")
    record = create_identity(identity_id, label, master_key)
    for modality, source_path in modality_sources.items():
        record = enroll_modality(record, modality, source_path, master_key,
                                 allow_static=allow_static,
                                 allow_low_quality=allow_low_quality,
                                 skip_attack_check=skip_attack_check)
    return record


def add_captures(record: dict, modality: str, paths, master_key: bytes,
                 allow_low_quality: bool = False, skip_attack_check: bool = False,
                 margin: float = 0.0) -> tuple:
    """Strengthen an enrolled template with more captures of the same person.

    Returns (new record, number added, [(path, reason), ...] refused). Each
    capture passes the enrolment checks and must match the template's first
    capture at the modality's threshold; comparing with the first capture,
    never with ones added later, keeps the template anchored to the person
    who enrolled. The first capture stays; the newest others are kept up to
    MAX_CAPTURES in all. A template from an older feature version is not
    touched (re-enrol it instead). margin (0 to CONTINUITY_MARGIN) lowers
    the score a capture needs, for captures already known to be the same
    person another way -- Live View's face followed without a break since
    the profile was made from it.
    """
    if not 0.0 <= margin <= CONTINUITY_MARGIN:
        raise EnrollmentError(f"margin must be between 0 and {CONTINUITY_MARGIN}.")
    templates = record.get("templates", {})
    if modality not in templates:
        raise EnrollmentError(f"{record.get('identity_id')} has no {modality} template to strengthen.")
    context = template_context(record["identity_id"], modality)
    try:
        payload = open_json(master_key, templates[modality], context)
    except Exception as exc:                                # noqa: BLE001 - wrong key or damaged template
        raise EnrollmentError(f"cannot open the {modality} template: {exc}") from exc
    if payload.get("template_version", 1) != modalities.template_version(modality):
        raise EnrollmentError(f"the {modality} template is from an older version; re-enrol it.")
    anchor = payload["vector"]
    threshold = modalities.default_threshold(modality) - margin
    added, refused = [], []
    for path in paths:
        try:
            if modality == "video":
                _require_video_liveness(path, False)
            _screen_capture(modality, path, allow_low_quality, skip_attack_check)
            vector = modalities.extract_from_path(modality, path)
        except (EnrollmentError, OSError, ValueError) as exc:
            refused.append((str(path), str(exc)))
            continue
        score = modalities.compare(modality, anchor, vector)
        if score < threshold:
            refused.append((str(path), f"does not match the enrolled capture "
                                       f"(score {score:.3f}, threshold {threshold:.3f})"))
            continue
        added.append(vector)
    if not added:
        return record, 0, refused
    extras = (list(payload.get("extra_vectors", [])) + added)[-(MAX_CAPTURES - 1):]
    payload = dict(payload, extra_vectors=extras)
    envelope = seal_json(master_key, payload, context, new_generator(f"enrollment-{modality}"))
    return set_template(record, modality, envelope), len(added), refused


def merge_identities(target: dict, source: dict, master_key: bytes) -> tuple:
    """Fold everything in ``source`` into ``target`` (the same person found
    under two profiles). Returns (new target record, [what moved]).

    Templates and attachments are sealed to their own identity id, so each
    is opened with the source's context and sealed again for the target. A
    modality the target lacks is taken whole; one both have keeps the
    target's first capture as the anchor and gains the source's captures,
    up to MAX_CAPTURES. A template from another feature version is left
    out. Attachment names already on the target get a "merged-" prefix.
    The caller saves the target and deletes the source."""
    from biometrics.engine import attachments
    moved = []
    record = target
    for modality, envelope in source.get("templates", {}).items():
        theirs = open_json(master_key, envelope, template_context(source["identity_id"], modality))
        if theirs.get("template_version") != modalities.template_version(modality):
            continue
        context = template_context(record["identity_id"], modality)
        mine = record.get("templates", {}).get(modality)
        if mine is None:
            payload = theirs
        else:
            payload = open_json(master_key, mine, context)
            if payload.get("template_version") != theirs["template_version"]:
                continue
            extras = list(payload.get("extra_vectors", [])) + [theirs["vector"]] + list(theirs.get("extra_vectors", []))
            payload = dict(payload, extra_vectors=extras[-(MAX_CAPTURES - 1):])
        record = set_template(record, modality, seal_json(master_key, payload, context,
                                                          new_generator(f"enrollment-{modality}")))
        moved.append(modality)
    for name in source.get("attachments", {}):
        data = attachments.extract_attachment_bytes(source, name, master_key)
        new_name = name if name not in record.get("attachments", {}) else f"merged-{name}"[:120]
        record = attachments.attach_bytes(record, new_name, data, master_key)
    if source.get("attachments"):
        moved.append(f"{len(source['attachments'])} picture(s)")
    return record, moved


def capture_count(record: dict, modality: str, master_key: bytes) -> int:
    """How many captures the modality's template holds (0 when not enrolled):
    the first capture plus the extra ones, at most MAX_CAPTURES."""
    envelope = record.get("templates", {}).get(modality)
    if envelope is None:
        return 0
    payload = open_json(master_key, envelope, template_context(record["identity_id"], modality))
    return 1 + len(payload.get("extra_vectors", []))
