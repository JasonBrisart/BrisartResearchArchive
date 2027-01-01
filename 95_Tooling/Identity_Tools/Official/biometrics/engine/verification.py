"""
File: biometrics/engine/verification.py

Purpose
-------
Verification: comparing fresh biometric input against a stored template.

Public interface:
- class VerificationError(ValueError) -- Raised when verification cannot
  proceed (missing template, bad input).
- verify_modality(record, modality, probe_path, master_key, threshold=None,
  allow_static=False, skip_attack_check=False) -- Verify a probe file against
  a record's stored template for ``modality``.
- verify_identity(record, probe_sources, master_key, thresholds=None,
  require_all=True, allow_static=False, use_fusion=False,
  skip_attack_check=False, calibration=None, clearance="standard",
  reject_replays=False) -- Verify several modalities at once, by the
  all-must-match, any-may-match or combined-score rule.
- verify_guarded(guard, record, probe_sources, master_key, **options) --
  verify_identity() behind an attempt guard: the attempt is charged first, an
  identity over its limit is refused, and above standard clearance (or with
  reject_replays) a probe file presented before is refused without being
  compared. The one entry point the command line and the desktop use.
- is_replay(modality, stored_vectors, probe_vector, scores, near_copies=True)
  -- Whether a probe is a stored capture or (with near_copies) a copy altered
  too little to be a new one.
- REPLAY_SCORE, REPLAY_EXEMPT, NEAR_COPY_EXEMPT -- The score at or above which
  a probe counts as a replay, the modalities exempt from the check, and the
  modalities checked for an exact copy only.

Design notes:

The flow is the reverse of enrollment: open the sealed template for the
requested modality (using the same context construction enrollment used, so a
mismatched identity id or modality fails authentication before any comparison
happens), extract a feature vector from the fresh probe input, and score the
two vectors against each other using the modality's comparison function. The
module reports matched by comparing the score to the selected threshold
(``biometrics.engine.modalities.default_threshold`` unless overridden).

For video only, a motion-presence gate runs before similarity comparison. A
static clip with insufficient frame-to-frame change fails this gate and is
reported as a non-match with a populated "liveness" field, before its
similarity score is ever computed against the stored template. Pass
allow_static=True (wired to the CLI's --allow-static flag) to skip this gate
entirely, for example to inspect a raw similarity score during debugging.

Camera probes of the modalities in presentation_attack.CHECKED_MODALITIES are
screened for screen and print patterns after the template checks and before
extraction; a flagged probe is reported as a non-match with score 0.0 and a
populated ``"presentation_attack"`` field. skip_attack_check=True (the CLI's
--skip-attack-check) turns the screen off.

A template may hold several captures (``vector`` plus ``extra_vectors``). The
probe is compared with each and the best score counts; ``"captures"`` and
``"best_capture"`` report how many there were and which won. Templates
without ``extra_vectors`` -- every template before 1.13.0 -- have one.

verify_identity() always computes the combined score of
``biometrics.engine.fusion`` and returns it as ``"fusion"``; ``"decision"``
names the rule that set ``"matched"``. Asking for a clearance level above
``standard`` makes the combined decision decide, since the level's
requirements live there.

For face, the result also carries ``"regions"``: the eyebrow, eye, nose and
mouth scores behind the overall score (from modalities.region_scores), so the
CLI and desktop can show which parts of the face agreed.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.video (biometrics/codecs/video.py)
- biometrics.engine.fusion, modalities (biometrics/engine/)
- biometrics.features.liveness, presentation_attack (biometrics/features/)
- biometrics.identity.identity_record (biometrics/identity/identity_record.py)
- crypto.context (crypto/context.py)
- crypto.envelope (crypto/envelope.py)
- crypto.errors (crypto/errors.py)
Standard library: math.
Imported by:
- biometrics/app.py
- biometrics/engine/spoof_trials.py (is_replay, REPLAY_SCORE)
- gui/tabs/tab_biometrics.py
Covered by tests: biometrics/tests/test_attempt_guard.py,
biometrics/tests/test_verify_command.py, biometrics/tests/test_spoof_trials.py,
biometrics/tests/test_liveness.py,
biometrics/tests/test_multimodal_flow.py,
biometrics/tests/test_sealed_biometrics_flow.py,
biometrics/tests/test_enrolment_checks_flow.py.

Settings / parameters
---------------------
- REPLAY_SCORE = 0.998 -- A probe scoring this or more against a stored
  capture is refused as a replay. In the 1.54.0 trials (6 synthetic people x
  3 captures, fifty modalities), two different captures of one person scored
  at most 0.9949 against each other for forty-seven of the readers (finger
  vein 0.9976, face 0.99987; DNA is exempt), and the smallest alteration of a
  stored capture -- a brightness step, a few nudged samples, the decimals of
  a table nudged in the seventh place -- scored at least 0.9990.
- REPLAY_EXEMPT = ("dna",) -- One person's allele calls repeat exactly.
- NEAR_COPY_EXEMPT = ("face", "finger_vein") -- Refused as replays only when
  the features equal a stored capture's exactly: their genuine recaptures
  score (up to 0.99987 and 0.9976 in the trials) too close to an altered
  copy's for any line to separate them.

Tunable defaults are exposed as keyword arguments:
- verify_modality(threshold=None)
- verify_modality(allow_static=False)
- verify_identity(thresholds=None)
- verify_identity(require_all=True)
- verify_identity(allow_static=False)
- verify_identity(use_fusion=False)
- verify_identity(calibration=None) -- fusion.load_calibration() result.
- verify_identity(clearance="standard") -- fusion.CLEARANCE_LEVELS name;
  any other level makes the combined decision decide.
- verify_modality / verify_identity(skip_attack_check=False)
- verify_modality(near_copies=True) -- with reject_replays, False refuses only a
  probe whose features equal a stored capture's (the 1.53.1 rule). Live View
  passes False: consecutive frames of a still subject differ by sensor noise
  only, and one periocular frame of a still subject scored 0.9977 against
  the last, 0.0003 under REPLAY_SCORE (1.54.0 made near copies a replay and
  Live View did not opt out until 1.56.0).
- verify_modality / verify_identity(reject_replays=False) -- refuse a probe
  whose features equal a stored capture's, or score REPLAY_SCORE (0.998) or
  more against it (``"replayed": True``, score 0). Always on above the
  standard clearance level. DNA is exempt (REPLAY_EXEMPT): one person's
  allele calls repeat exactly.

Edge cases
----------
- _check_video_liveness() raises VerificationError: "failed to read video probe
  for liveness check: {...}"
- _check_video_liveness() raises VerificationError: "liveness assessment
  failed: {...}"
- verify_modality() raises VerificationError: "identity {...} has no enrolled
  {...} template."
- verify_modality() raises VerificationError: "stored {...} template for {...}
  failed to authenticate: {...}"
- verify_modality() raises VerificationError: "stored template payload does not
  match the requested modality {...}."
- verify_modality() raises VerificationError: "stored template payload has no
  feature vector."
- verify_modality() raises VerificationError: "failed to extract {...} features
  from {...}: {...}"
- verify_modality() raises VerificationError: "stored template payload has
  malformed extra captures." and "failed to screen {...} for presentation
  attacks: {...}"
- verify_modality() raises VerificationError: "verification threshold must be a
  number above 0 and at most 1, got {...}." before any stored template is
  opened, so a NaN, infinite, zero, negative, boolean or oversized threshold can
  neither accept everyone nor silently reject everyone.
- verify_modality() raises VerificationError: "the stored {...} template for
  {...} cannot be compared with the current {...} features ({...}); it was
  probably created by an earlier version, so enrol {...} again." when the
  stored template and the probe have different lengths.
- verify_modality() raises VerificationError: "the stored {...} template for
  {...} is template version {...}, ... so enrol {...} again." when the stored
  template's version (1 when none is stored) is not the current extractor's,
  before any probe is read.
- verify_identity() raises VerificationError: "at least one probe source is
  required."
- verify_modality() raises VerificationError: "the {...} comparison for {...}
  produced {...}, which is not a score between 0 and 1; refusing to decide on
  it." for a NaN, infinite, out-of-range, boolean or non-numeric score.
- verify_identity() raises VerificationError above ``standard`` clearance if
  allow_static or skip_attack_check is set, or a threshold for a probed
  modality is below its default (or not a finite number): the checks a
  clearance level relies on cannot be switched off or loosened there. A
  higher threshold is always allowed.
- verify_guarded() raises attempt_guard.LockedOut while the identity is
  locked (nothing is compared), VerificationError as verify_identity does
  (the attempt stays counted), and OSError for a probe file it cannot read
  (before anything is counted).
- _check_video_liveness(): translates LivenessError into VerificationError;
  other exceptions may still propagate.
- _check_video_liveness(): translates video_codec.VideoFormatError into
  VerificationError; other exceptions may still propagate.
- verify_modality(): translates (OSError, ValueError) into VerificationError;
  other exceptions may still propagate.
- verify_modality(): translates Bsr2IntegrationError into VerificationError;
  other exceptions may still propagate.

Known limitations
-----------------
- LIVENESS GATE (video modality only): before a video probe's similarity score
  is trusted, its raw decoded frames are checked for frame-to-frame pixel changes
  via biometrics.features.liveness.assess_liveness().
- Motion presence is not proof of genuine liveness: this gate does not
  establish that a moving probe is a live person rather than a replay.
- Tracked in docs/KNOWN_ISSUES.md: KI-001: Video liveness threshold is
  uncalibrated against real camera hardware
- The replay check catches a stored capture and copies altered only a
  little. A copy altered more (a larger brightness change, a re-encode, a
  crop) that still scores as a match is not a replay to this check; the
  spoof-trials command reports how much alteration gets through (KI-055).
- A score of REPLAY_SCORE or more between two different captures of one
  person would be refused as a replay. None did in the synthetic trials
  outside the two readers in NEAR_COPY_EXEMPT; real captures were not tried,
  and two webcam frames taken a moment apart may score higher than any
  synthetic recapture did. Face and finger vein get no near-copy check at all.
- Security rests on BSR2, a custom research construction that has not been
  independently audited (see docs/SECURITY.md); do not treat it as a
  replacement for vetted, audited cryptography.

Examples
--------
API usage with an enrolled record, probe paths, and an unlocked master key
supplied by the caller.

Call shapes only, not a runnable script: record, modality, probe_path,
master_key, probe_sources stand for values the caller supplies.

::

    from biometrics.engine.verification import verify_modality, verify_identity
    verify_modality(record, modality, probe_path, master_key)
    verify_identity(record, probe_sources, master_key)
"""

import math

from biometrics.codecs import video as video_codec
from biometrics.engine import fusion, modalities
from biometrics.features import presentation_attack
from biometrics.features.liveness import LivenessError, assess_liveness
from biometrics.identity.identity_record import has_modality
from crypto.context import template_context
from crypto.envelope import open_json
from crypto.errors import Bsr2IntegrationError


class VerificationError(ValueError):
    """Raised when verification cannot proceed (missing template, bad input)."""


def _check_video_liveness(probe_path, allow_static: bool) -> dict:
    """Decode a video probe and assess liveness. Returns the liveness dict,
    or None if allow_static=True (gate skipped entirely -- no decode is even
    attempted, so a malformed file that would otherwise fail liveness
    decoding does not block a caller who has explicitly opted out of the
    gate)."""
    if allow_static:
        return None
    try:
        decoded = video_codec.read_video(probe_path)
    except video_codec.VideoFormatError as exc:
        raise VerificationError(f"failed to read video probe for liveness check: {exc}") from exc
    try:
        return assess_liveness(decoded["width"], decoded["height"], decoded["frames"])
    except LivenessError as exc:
        raise VerificationError(f"liveness assessment failed: {exc}") from exc


# DNA profiles are allele calls: the same person's profile is legitimately
# identical from one sample to the next, so an exact match proves nothing.
REPLAY_EXEMPT = ("dna",)

# A copy of a stored capture altered by one brightness step, a few nudged
# samples or a rounded last digit is not exactly the stored numbers, yet it
# scores 1.0 (at least 0.9990 across the modalities in the 1.54.0 trials).
# Two different synthetic captures of one person scored at most 0.9949 against
# each other there, for every reader but face and finger vein (below).
# Comparing only for exact equality, as 1.53.1 did, let such copies through;
# this line sits between the two.
REPLAY_SCORE = 0.998

# Readers whose genuine recaptures score so close to 1.0 that no line separates
# them from an altered copy: in the 1.54.0 trials (6 people x 3 captures) face
# recaptures scored up to 0.99987 while a copy with noise of one grey level
# scored 0.99980, and finger vein recaptures up to 0.9976, 0.0004 under
# REPLAY_SCORE. A line here would turn real people away, so these two are
# refused as replays only when their features equal a stored capture's exactly
# (KI-055).
NEAR_COPY_EXEMPT = ("face", "finger_vein")


def _same_vector(a: list, b: list) -> bool:
    if len(a) != len(b):
        return False
    try:
        return all(float(x) == float(y) for x, y in zip(a, b))
    except (TypeError, ValueError, OverflowError):
        return False


def is_replay(modality: str, stored_vectors: list, probe_vector: list, scores: list,
              near_copies: bool = True) -> bool:
    """Whether the probe is a stored capture, or (with near_copies) a copy of one altered too little
    to be a new capture. A live camera sees the same still scene again and again and its frames
    differ only by sensor noise, so Live View asks for exact copies only (near_copies=False)."""
    if modality in REPLAY_EXEMPT:
        return False
    if any(_same_vector(vector, probe_vector) for vector in stored_vectors):
        return True
    return near_copies and modality not in NEAR_COPY_EXEMPT and max(scores) >= REPLAY_SCORE


def _valid_scores(modality: str, identity_id: str, scores: list) -> None:
    for score in scores:
        if (isinstance(score, bool) or not isinstance(score, (int, float))
                or not math.isfinite(score) or not 0.0 <= score <= 1.0):
            raise VerificationError(
                f"the {modality} comparison for {identity_id!r} produced {score!r}, which is "
                f"not a score between 0 and 1; refusing to decide on it.")


def verify_modality(
    record: dict,
    modality: str,
    probe_path,
    master_key: bytes,
    threshold: float = None,
    allow_static: bool = False,
    skip_attack_check: bool = False,
    reject_replays: bool = False,
    near_copies: bool = True,
) -> dict:
    """Verify a probe file against a record's stored template for ``modality``.

    Returns ``{"modality", "score", "threshold", "matched"}``, plus a
    ``"regions"`` key (per-region scores) for the face modality and a
    ``"liveness"`` key when the video modality's gate was actually evaluated
    (omitted for every other modality, and omitted for video when
    allow_static=True), and a ``"presentation_attack"`` key when the probe
    was screened (camera modalities, unless ``skip_attack_check``). A
    flagged probe scores 0.0 and does not match. ``"captures"`` is how many
    captures the template holds; the score is the best over all of them, and
    ``"best_capture"`` (1-based) says which. Raises :class:`VerificationError` if the record has
    no template for this modality, or if the stored template fails to open
    (wrong master key, or the template was sealed under a different identity
    id / modality than claimed).
    """
    if not has_modality(record, modality):
        raise VerificationError(
            f"identity {record['identity_id']!r} has no enrolled {modality} template."
        )
    if threshold is None:
        threshold = modalities.default_threshold(modality)
    if (isinstance(threshold, bool) or not isinstance(threshold, (int, float))
            or not math.isfinite(threshold) or not 0.0 < threshold <= 1.0):
        raise VerificationError(
            f"verification threshold must be a number above 0 and at most 1, "
            f"got {threshold!r}."
        )

    liveness_result = None
    if modality == "video":
        liveness_result = _check_video_liveness(probe_path, allow_static)
        if liveness_result is not None and not liveness_result["is_live"]:
            return {
                "modality": modality,
                "score": 0.0,
                "threshold": threshold,
                "matched": False,
                "liveness": liveness_result,
            }

    attack_result = None
    if not skip_attack_check and presentation_attack.applies_to(modality):
        try:
            attack_result = presentation_attack.assess_image(probe_path)
        except (OSError, ValueError) as exc:
            raise VerificationError(
                f"failed to screen {probe_path!r} for presentation attacks: {exc}"
            ) from exc
        if attack_result["is_attack"]:
            return {
                "modality": modality,
                "score": 0.0,
                "threshold": threshold,
                "matched": False,
                "presentation_attack": attack_result,
            }

    context = template_context(record["identity_id"], modality)
    envelope = record["templates"][modality]
    try:
        payload = open_json(master_key, envelope, context)
    except Bsr2IntegrationError as exc:
        raise VerificationError(
            f"stored {modality} template for {record['identity_id']!r} failed "
            f"to authenticate: {exc}"
        ) from exc
    if payload.get("modality") != modality:
        raise VerificationError(
            f"stored template payload does not match the requested modality "
            f"{modality!r}."
        )
    stored_vector = payload.get("vector")
    if not isinstance(stored_vector, list):
        raise VerificationError("stored template payload has no feature vector.")
    extra_vectors = payload.get("extra_vectors", [])
    if not isinstance(extra_vectors, list) or not all(isinstance(v, list) for v in extra_vectors):
        raise VerificationError("stored template payload has malformed extra captures.")
    stored_vectors = [stored_vector] + extra_vectors
    # Fix (2026-12-25, LTS-2028-1.3-COR-27): only a length difference showed
    # that a template came from an earlier extractor, so a change that kept
    # the length would have compared unlike values. The stored version must
    # now match the current extractor's; templates without one are version 1.
    stored_version = payload.get("template_version", 1)
    if stored_version != modalities.template_version(modality):
        raise VerificationError(
            f"the stored {modality} template for {record['identity_id']!r} is "
            f"template version {stored_version!r}, and the current {modality} "
            f"extractor makes version {modalities.template_version(modality)}; "
            f"it was created by an earlier version, so enrol {modality} again."
        )
    try:
        probe_vector = modalities.extract_from_path(modality, probe_path)
    except (OSError, ValueError) as exc:
        raise VerificationError(
            f"failed to extract {modality} features from {probe_path!r}: {exc}"
        ) from exc
    try:
        scores = [modalities.compare(modality, vector, probe_vector) for vector in stored_vectors]
    except ValueError as exc:
        raise VerificationError(
            f"the stored {modality} template for {record['identity_id']!r} cannot be "
            f"compared with the current {modality} features ({exc}); it was "
            f"probably created by an earlier version, so enrol {modality} again."
        ) from exc
    _valid_scores(modality, record["identity_id"], scores)
    if reject_replays and is_replay(modality, stored_vectors, probe_vector, scores, near_copies):
        # Two real captures never extract to the same numbers or score this
        # high against each other; a probe that does is the enrolment file
        # (or a copy of it, even one altered slightly) presented again.
        return {"modality": modality, "score": 0.0, "threshold": threshold,
                "matched": False, "replayed": True, "captures": len(stored_vectors)}
    best = max(range(len(scores)), key=lambda i: scores[i])
    score = scores[best]
    result = {
        "modality": modality,
        "score": score,
        "threshold": threshold,
        "matched": score >= threshold,
        "captures": len(stored_vectors),
        "best_capture": best + 1,
    }
    regions = modalities.region_scores(modality, stored_vectors[best], probe_vector)
    if regions is not None:
        result["regions"] = regions
    if liveness_result is not None:
        result["liveness"] = liveness_result
    if attack_result is not None:
        result["presentation_attack"] = attack_result
    return result


def _refuse_weakening(probe_sources, thresholds, allow_static, skip_attack_check) -> None:
    """Above ``standard`` clearance the checks that make the level mean something cannot be loosened."""
    if allow_static:
        raise VerificationError("allow_static turns the video liveness gate off; it cannot be "
                                "used above standard clearance.")
    if skip_attack_check:
        raise VerificationError("skip_attack_check turns the presentation-attack screen off; it "
                                "cannot be used above standard clearance.")
    for modality, value in thresholds.items():
        if modality in probe_sources and modality in modalities.DEFAULT_THRESHOLDS:
            default = modalities.default_threshold(modality)
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or value < default):
                raise VerificationError(
                    f"the {modality} threshold {value!r} is below the default {default}; above "
                    f"standard clearance a threshold can only be raised.")


def verify_identity(
    record: dict,
    probe_sources: dict,
    master_key: bytes,
    thresholds: dict = None,
    require_all: bool = True,
    allow_static: bool = False,
    use_fusion: bool = False,
    skip_attack_check: bool = False,
    calibration: dict = None,
    clearance: str = "standard",
    reject_replays: bool = False,
) -> dict:
    """Verify several modalities at once, e.g. voice and fingerprint together.

    ``probe_sources`` maps modality name to a probe file path. ``thresholds``
    optionally overrides the per-modality default. ``require_all`` controls
    whether *every* requested modality must match (``True``, the default and
    the more conservative choice for a multimodal check) or whether *any one*
    matching is sufficient (``False``). ``allow_static`` bypasses the video
    liveness gate for every video probe in this call, e.g. for debugging.

    ``use_fusion`` replaces both rules with the weighted combined score of
    biometrics.engine.fusion. ``skip_attack_check`` turns off the camera
    modalities' presentation-attack screen for this call. ``calibration``
    (from fusion.load_calibration) switches the combined score to summed
    log-likelihood ratios; ``clearance`` other than ``"standard"`` makes the
    combined decision, with that level's requirements, decide, and turns on
    ``reject_replays``, which refuses a probe that extracts to exactly a
    stored capture's numbers (see verify_modality).

    Returns ``{"identity_id", "results", "matched", "decision", "fusion"}``
    where ``results`` is a list of the same per-modality dicts
    :func:`verify_modality` returns, ``decision`` is ``"all"``, ``"any"`` or
    ``"fusion"``, and ``fusion`` is the combined result, computed whichever
    rule decided.
    """
    if not probe_sources:
        raise VerificationError("at least one probe source is required.")
    thresholds = thresholds or {}
    if clearance != "standard":
        _refuse_weakening(probe_sources, thresholds, allow_static, skip_attack_check)
    results = []
    for modality, probe_path in probe_sources.items():
        results.append(
            verify_modality(
                record,
                modality,
                probe_path,
                master_key,
                thresholds.get(modality),
                allow_static=allow_static,
                skip_attack_check=skip_attack_check,
                reject_replays=reject_replays or clearance != "standard",
            )
        )
    try:
        combined = fusion.fuse(results, calibration=calibration, clearance=clearance)
    except fusion.FusionError as exc:
        raise VerificationError(str(exc)) from exc
    if use_fusion or clearance != "standard":
        decision, matched = "fusion", combined["matched"]
    elif require_all:
        decision, matched = "all", all(result["matched"] for result in results)
    else:
        decision, matched = "any", any(result["matched"] for result in results)
    return {
        "identity_id": record["identity_id"],
        "results": results,
        "matched": matched,
        "decision": decision,
        "fusion": combined,
    }


def verify_guarded(guard, record: dict, probe_sources: dict, master_key: bytes, **options) -> dict:
    """verify_identity() behind an attempt guard: counted, locked out, and refusing repeated files.

    The attempt is charged before the probe is judged (AttemptGuard.begin),
    so starting many verifications at once, or stopping one after it has
    shown its score, gains nothing. Raises attempt_guard.LockedOut while the
    identity is locked, VerificationError as verify_identity does (the
    attempt stays counted), and OSError if a probe file cannot be read
    (before anything is counted).

    ``options`` are verify_identity's keyword arguments. Above ``standard``
    clearance, or with reject_replays, a probe file presented before for
    this identity is refused without comparing it: the result then has
    ``"replayed_files"`` (the modalities), ``"matched"`` False, no per-modality
    results and ``"fusion"`` None. Every other result carries ``"guard"``: the
    failure count, lockout time and lockout count after this attempt.
    """
    identity_id = record["identity_id"]
    digests = guard.probe_digests(master_key, probe_sources)
    guard.begin(identity_id)
    reject = bool(options.get("reject_replays")) or options.get("clearance", "standard") != "standard"
    repeated = guard.repeated(identity_id, digests) if reject else []
    if repeated:
        state = guard.finish(identity_id, False, digests)
        return {"identity_id": identity_id, "results": [], "matched": False, "decision": "replayed_file",
                "fusion": None, "replayed_files": repeated, "guard": state}
    try:
        result = verify_identity(record, probe_sources, master_key, **options)
    except VerificationError:
        guard.finish(identity_id, False, digests)
        raise
    result["guard"] = guard.finish(identity_id, result["matched"], digests)
    return result
