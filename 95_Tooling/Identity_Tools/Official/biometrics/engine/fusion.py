"""
File: biometrics/engine/fusion.py

Purpose
-------
Combine several modalities' verification results into one decision, and
decide whether that decision is strong enough for a clearance level.

Instead of requiring every modality to pass (where one bad capture fails the
person) or accepting any one (where one lucky impostor score lets them in),
each modality contributes evidence, and the evidence is added up:

- Without a calibration, a modality's evidence is its margin: how far the
  score sits above or below its own threshold, scaled to [-1, 1] and
  weighted by MODALITY_WEIGHTS. The combined score is the weighted mean.
- With a calibration (fitted from measured genuine and impostor scores by
  ``benchmark`` or ``evaluate``), a modality's evidence is its
  log-likelihood ratio: how much more likely its score is for the enrolled
  person than for someone else. Ratios from independent sources multiply,
  so their logarithms add, and the combined score is their sum. This is the
  standard way to fuse biometric scores, and it lets weak modalities such as
  keystroke and hand geometry add real evidence instead of a guessed weight.

Modalities that come from the same capture or the same body part are not
independent: face, periocular and a face video share one face; palmprint,
palm vein, hand geometry and knuckle share one hand; DNA and saliva share one sample.
Each modality belongs to one SOURCE_GROUPS entry, and the members of a group
count once, as the mean of their evidence, so the same face cannot be counted
three times.

Clearance levels (CLEARANCE_LEVELS) set how much evidence is needed:
``standard`` accepts on the combined score alone; ``elevated`` also needs two
independent sources and a higher score; ``high`` needs three independent
sources, at least one strong modality, a higher score again, and no source
that clearly contradicts the others. Asking a person for more independent
evidence is what makes a higher level harder for an impostor to reach.

Public interface:
- class FusionError(ValueError) -- Raised on bad calibration data, an unknown
  clearance level, or an empty result list.
- MODALITY_WEIGHTS -- Weight of each modality in the uncalibrated score.
- SOURCE_GROUPS -- Modality -> independent-source group name.
- STRONG_MODALITIES -- Modalities that can anchor the ``high`` level.
- CLEARANCE_LEVELS -- Level name -> requirements.
- CALIBRATION_FORMAT -- Format string of calibration files.
- margin(score, threshold) -- A score's distance from its threshold, scaled
  to [-1, 1].
- fit_calibration(genuine, impostor, source="") -- One modality's
  calibration entry from two score lists.
- log_likelihood_ratio(entry, score) -- Evidence of one score, clipped to
  +/-LLR_CLIP.
- load_calibration(path) / save_calibration(path, entries) -- Read, and
  merge-write, a calibration file.
- fuse(results, calibration=None, clearance="standard") -- The combined
  decision for a list of per-modality results from
  biometrics.engine.verification.

fuse() returns ``{"method", "score", "threshold", "matched", "weights",
"sources", "blocked_by", "clearance", "policy_failures"}``. ``method`` is
``"margin"`` or ``"likelihood_ratio"``; ``sources`` maps each group to its
evidence; ``policy_failures`` lists, in words, every clearance requirement
that was not met. A result whose video liveness check or presentation-attack
screen failed, or whose probe was refused as a replay of a stored capture,
blocks acceptance outright (``blocked_by``).

Communication / relationships
-----------------------------
Depends on (project modules): none.
Standard library: json, math, os, pathlib, tempfile.
Imported by:
- biometrics/engine/verification.py (verify_identity adds the combined
  result, and uses it to decide when fusion or a clearance level is asked for)
- biometrics/engine/benchmark.py (fused error rates, calibration fitting)
- biometrics/app.py (``--calibration``, ``--calibration-out``)
Covered by tests: biometrics/tests/test_fusion.py, test_benchmark.py.

Settings / parameters
---------------------
- MODALITY_WEIGHTS -- 3.0 for iris, fingerprint and DNA; 2.5 for finger and
  palm vein; 2.0 for face and palmprint; 1.5 for periocular, voice, ear,
  signature and knuckle; 1.0 for video, gait and ECG; 0.75 for keystroke and hand geometry; 0.5
  for saliva and breath. Used only without a calibration; ranked by how
  distinctive the modalities are generally reported to be, not fitted to
  data. A group weighs as much as its heaviest member.
- LLR_CLIP = 8.0 -- Largest evidence (natural log) one source can add or
  remove, about 3,000 to 1. Stops one modality with an over-confident fitted
  tail from deciding alone.
- SCORE_EPSILON = 0.001 -- Scores are clamped to [0.001, 0.999] before the
  logit used by the calibration.
- MIN_SD = 0.05 -- Smallest spread (in logit units) a fitted distribution may
  have, so a handful of identical synthetic scores cannot make an infinitely
  sharp model.
- CLEARANCE_LEVELS:
  - standard: 1 source; margin >= 0.0, or log-likelihood ratio >= ln(100)
    ~ 4.6 (the evidence must favour the enrolled person 100 to 1).
  - elevated: 2 sources; margin >= 0.15, or log ratio >= ln(10^4) ~ 9.2; no
    source below margin -0.5 or log ratio -4.
  - high: 3 sources including a strong modality; margin >= 0.30, or log
    ratio >= ln(10^6) ~ 13.8; no source below margin -0.25 or log ratio -2.
  Calibrated thresholds are odds, not zero: a ratio of 1 means the scores
  say nothing either way, which is no reason to let someone in. On a
  synthetic face, periocular and ear run, a threshold of 0 accepted 11 of
  420 impostors.

Edge cases
----------
- fuse() raises FusionError for an empty result list or an unknown level.
- With a calibration that lacks one of the results' modalities, fuse()
  raises FusionError naming it, rather than mixing two scales.
- fuse() raises FusionError for a result whose score is not a number from 0
  to 1, or whose threshold is not a number above 0 and at most 1 (NaN,
  infinity, a boolean, None, out of range). Before 1.54.0 a NaN score was
  clamped to a perfect one by margin() and matched; an infinite or
  out-of-range one was silently clamped. margin() itself still clamps, for
  callers that pass it a score directly; a threshold of exactly 1.0 gives a
  margin of 0 at a perfect score and below.
- load_calibration() raises FusionError for a missing file, the wrong format,
  or a non-finite or non-positive number.
- save_calibration() keeps entries already in the file for other modalities.

Known limitations
-----------------
- The calibration models each modality's scores as two normal distributions
  after a logit transform. Real score distributions can have heavier tails;
  a calibration fitted on synthetic samples describes synthetic samples.
- Groups remove the most obvious dependence; they do not measure it. Two
  modalities in different groups (iris and periocular from one eye image,
  for instance) can still be correlated.
- Clearance levels are policies built into this tool, not certified
  assurance levels of any standard.

Examples
--------
::

    from biometrics.engine import fusion
    fusion.fuse([
        {"modality": "iris", "score": 0.90, "threshold": 0.72, "matched": True},
        {"modality": "keystroke", "score": 0.46, "threshold": 0.50, "matched": False},
    ])["matched"]   # True: the iris margin outweighs the near miss
"""

import json
import math
import os
import tempfile
from pathlib import Path

MODALITY_WEIGHTS = {
    "iris": 3.0, "fingerprint": 3.0, "dna": 3.0,
    "finger_vein": 2.5, "palm_vein": 2.5,
    "face": 2.0, "palmprint": 2.0,
    "periocular": 1.5, "voice": 1.5, "ear": 1.5, "signature": 1.5, "knuckle": 1.5,
    "video": 1.0, "gait": 1.0, "ecg": 1.0,
    "keystroke": 0.75, "hand_geometry": 0.75,
    "saliva": 0.5, "breath": 0.5,
    # experimental (1.51.0): small until a lab calibrates them on real captures
    "bioimpedance": 0.25,
    "blink_pattern": 0.25,
    "body_odor": 0.25,
    "body_shape": 0.25,
    "brainwave": 0.25,
    "dental": 0.25,
    "dorsal_hand_vein": 0.25,
    "ear_echo": 0.25,
    "eye_movement": 0.1,
    "eyebrow_shape": 0.25,
    "face_blood_flow": 0.25,
    "face_thermal": 0.25,
    "footprint": 0.25,
    "grip_pressure": 0.25,
    "heart_sound": 0.25,
    "lip_motion": 0.25,
    "chewing": 0.25,
    "lip_print": 0.25,
    "marks_and_tattoos": 0.25,
    "mouse_dynamics": 0.25,
    "nail_bed": 0.25,
    "posture": 0.25,
    "pulse_wave": 0.25,
    "retina": 0.25,
    "sclera_vein": 0.25,
    "skin_spectrum": 0.25,
    "skin_texture": 0.25,
    "toe_print": 0.25,
    "tongue_print": 0.25,
    "touch_dynamics": 0.25,
    "wrist_vein": 0.25,
}
DEFAULT_WEIGHT = 1.0
FUSION_THRESHOLD = 0.0

SOURCE_GROUPS = {
    "face": "face", "periocular": "face", "video": "face",
    "palmprint": "hand", "palm_vein": "hand", "hand_geometry": "hand",
    "knuckle": "hand",
    "dna": "saliva sample", "saliva": "saliva sample",
    "eyebrow_shape": "face", "face_thermal": "face", "face_blood_flow": "face", "blink_pattern": "face",
    "lip_motion": "face", "chewing": "face", "eye_movement": "face",
    "dorsal_hand_vein": "hand", "nail_bed": "hand",
    "body_shape": "body silhouette", "posture": "body silhouette",
}
STRONG_MODALITIES = ("iris", "fingerprint", "finger_vein", "palm_vein", "dna", "face")

CLEARANCE_LEVELS = {
    "standard": {"min_sources": 1, "margin": 0.0, "llr": math.log(100),
                 "needs_strong": False, "floor_margin": None, "floor_llr": None},
    "elevated": {"min_sources": 2, "margin": 0.15, "llr": math.log(10 ** 4),
                 "needs_strong": False, "floor_margin": -0.5, "floor_llr": -4.0},
    "high": {"min_sources": 3, "margin": 0.30, "llr": math.log(10 ** 6),
             "needs_strong": True, "floor_margin": -0.25, "floor_llr": -2.0},
}

CALIBRATION_FORMAT = "brisart-identity-tools/fusion-calibration/v1"
LLR_CLIP = 8.0
SCORE_EPSILON = 0.001
MIN_SD = 0.05


class FusionError(ValueError):
    """Raised on bad calibration data, an unknown level or no results."""


def margin(score: float, threshold: float) -> float:
    """Distance of ``score`` from ``threshold``, scaled to [-1, 1] on each side."""
    score = max(0.0, min(1.0, float(score)))
    if score >= threshold:
        room = 1.0 - threshold
        return (score - threshold) / room if room > 0 else 0.0
    return (score - threshold) / threshold if threshold > 0 else 0.0


def source_of(modality: str) -> str:
    """The independent-source group ``modality`` belongs to."""
    return SOURCE_GROUPS.get(modality, modality)


def _logit(score: float) -> float:
    score = min(1.0 - SCORE_EPSILON, max(SCORE_EPSILON, float(score)))
    return math.log(score / (1.0 - score))


def _mean_sd(values: list) -> tuple:
    mean = sum(values) / len(values)
    var = sum((v - mean) ** 2 for v in values) / max(1, len(values) - 1)
    return mean, max(MIN_SD, math.sqrt(var))


def fit_calibration(genuine: list, impostor: list, source: str = "") -> dict:
    """Normal models of genuine and impostor scores in logit space."""
    if len(genuine) < 2 or len(impostor) < 2:
        raise FusionError("a calibration needs at least two genuine and two impostor scores.")
    g_mean, g_sd = _mean_sd([_logit(s) for s in genuine])
    i_mean, i_sd = _mean_sd([_logit(s) for s in impostor])
    return {"genuine_mean": round(g_mean, 6), "genuine_sd": round(g_sd, 6),
            "impostor_mean": round(i_mean, 6), "impostor_sd": round(i_sd, 6),
            "genuine_pairs": len(genuine), "impostor_pairs": len(impostor),
            "source": source}


def _log_normal(x: float, mean: float, sd: float) -> float:
    return -math.log(sd) - 0.5 * ((x - mean) / sd) ** 2


def _raw_llr(entry: dict, x: float) -> float:
    return (_log_normal(x, entry["genuine_mean"], entry["genuine_sd"])
            - _log_normal(x, entry["impostor_mean"], entry["impostor_sd"]))


def _extreme_llr(entry: dict, low: float, high: float, largest: bool) -> float:
    """Largest (or smallest) raw ratio for x in [low, high]; the ratio is a quadratic in x."""
    candidates = [low, high]
    a = 1 / (2 * entry["impostor_sd"] ** 2) - 1 / (2 * entry["genuine_sd"] ** 2)
    b = entry["genuine_mean"] / entry["genuine_sd"] ** 2 - entry["impostor_mean"] / entry["impostor_sd"] ** 2
    if a != 0:
        vertex = -b / (2 * a)
        if low < vertex < high:
            candidates.append(vertex)
    values = [_raw_llr(entry, x) for x in candidates]
    return max(values) if largest else min(values)


def log_likelihood_ratio(entry: dict, score: float) -> float:
    """ln(p(score | same person) / p(score | someone else)), clipped to +/-LLR_CLIP.

    Two normals with unequal spreads make a ratio that turns back on itself in
    a tail. Above the impostor mean the ratio used is the largest one reached
    between the impostor mean and the score, and below it the smallest, so a
    higher score is never weaker evidence than a lower one.
    """
    x = _logit(score)
    anchor = entry["impostor_mean"]
    if x >= anchor:
        value = _extreme_llr(entry, anchor, x, largest=True)
    else:
        value = _extreme_llr(entry, x, anchor, largest=False)
    return max(-LLR_CLIP, min(LLR_CLIP, value))


_ENTRY_FIELDS = ("genuine_mean", "genuine_sd", "impostor_mean", "impostor_sd")


def _check_entry(modality: str, entry) -> dict:
    if not isinstance(entry, dict):
        raise FusionError(f"calibration entry for {modality!r} is not an object.")
    for field in _ENTRY_FIELDS:
        value = entry.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise FusionError(f"calibration entry for {modality!r} has a bad {field}.")
        if field.endswith("_sd") and value <= 0:
            raise FusionError(f"calibration entry for {modality!r} has a non-positive {field}.")
    return entry


def load_calibration(path) -> dict:
    """Modality -> calibration entry, from a file save_calibration wrote."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise FusionError(f"cannot read calibration {str(path)!r}: {exc}") from exc
    if not isinstance(data, dict) or data.get("format") != CALIBRATION_FORMAT:
        raise FusionError(f"{str(path)!r} is not a fusion calibration file.")
    entries = data.get("modalities")
    if not isinstance(entries, dict) or not entries:
        raise FusionError(f"{str(path)!r} has no modality entries.")
    return {name: _check_entry(name, entry) for name, entry in entries.items()}


def save_calibration(path, entries: dict) -> None:
    """Write ``entries`` to ``path``, keeping any other modalities already there."""
    path = Path(path)
    merged = load_calibration(path) if path.exists() else {}
    merged.update({name: _check_entry(name, entry) for name, entry in entries.items()})
    text = json.dumps({"format": CALIBRATION_FORMAT, "modalities": merged}, indent=2, sort_keys=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".calibration-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _check_result(result: dict) -> None:
    """Refuse a score or threshold that is not a number in range.

    margin() clamps with min() and max(), which return their first argument
    when the other is NaN, so a NaN score used to come out as a perfect one
    and an infinite or out-of-range one was silently clamped.
    """
    for field in ("score", "threshold"):
        value = result.get(field)
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or not 0.0 <= value <= 1.0):
            raise FusionError(f"the {result.get('modality')!r} result has a {field} of "
                              f"{value!r}, which is not a number from 0 to 1.")
    if result["threshold"] <= 0.0:
        raise FusionError(f"the {result.get('modality')!r} result has a threshold of 0; "
                          "every score would pass it.")


def _blocked(result: dict) -> bool:
    if result.get("replayed"):
        return True
    liveness = result.get("liveness")
    if liveness is not None and not liveness.get("is_live", True):
        return True
    attack = result.get("presentation_attack")
    return attack is not None and attack.get("is_attack", False)


def fuse(results: list, calibration: dict = None, clearance: str = "standard") -> dict:
    """The combined decision for ``results`` at clearance level ``clearance``."""
    if not results:
        raise FusionError("fusion needs at least one modality result.")
    policy = CLEARANCE_LEVELS.get(clearance)
    if policy is None:
        raise FusionError(f"unknown clearance level {clearance!r}; "
                          f"use one of {', '.join(CLEARANCE_LEVELS)}.")
    method = "likelihood_ratio" if calibration else "margin"
    weights, members, blocked = {}, {}, []
    for result in results:
        modality = result["modality"]
        _check_result(result)
        if calibration is not None and calibration:
            entry = calibration.get(modality)
            if entry is None:
                raise FusionError(f"the calibration has no entry for {modality!r}; "
                                  "fit one with the benchmark or evaluate command.")
            evidence = log_likelihood_ratio(entry, result["score"])
        else:
            evidence = margin(result["score"], result["threshold"])
        weights[modality] = MODALITY_WEIGHTS.get(modality, DEFAULT_WEIGHT)
        members.setdefault(source_of(modality), []).append((modality, evidence))
        if _blocked(result):
            blocked.append(modality)
    sources = {group: sum(e for _m, e in items) / len(items) for group, items in members.items()}
    if method == "likelihood_ratio":
        score, threshold = sum(sources.values()), policy["llr"]
        floor = policy["floor_llr"]
    else:
        group_weights = {g: max(weights[m] for m, _e in items) for g, items in members.items()}
        score = (sum(group_weights[g] * sources[g] for g in sources)
                 / sum(group_weights.values()))
        threshold, floor = policy["margin"], policy["floor_margin"]
    failures = []
    if len(sources) < policy["min_sources"]:
        failures.append(f"{clearance} clearance needs {policy['min_sources']} independent "
                        f"sources; {len(sources)} given ({', '.join(sorted(sources))}).")
    if policy["needs_strong"] and not any(r["modality"] in STRONG_MODALITIES for r in results):
        failures.append(f"{clearance} clearance needs one of: {', '.join(STRONG_MODALITIES)}.")
    if floor is not None:
        for group, value in sorted(sources.items()):
            if value < floor:
                failures.append(f"{group} clearly disagrees ({value:+.3f} is below {floor:+.3f}).")
    if score < threshold:
        failures.append(f"combined score {score:+.4f} is below {threshold:+.4f}.")
    return {
        "method": method,
        "score": round(score, 4),
        "threshold": round(threshold, 4),
        "matched": not failures and not blocked,
        "weights": weights,
        "sources": {g: round(v, 4) for g, v in sources.items()},
        "blocked_by": blocked,
        "clearance": clearance,
        "policy_failures": failures,
    }
