"""
File: biometrics/engine/fusion.py

Purpose
-------
Combine several modalities' verification results into one decision. Instead of
requiring every modality to pass (where one bad capture fails the person) or
accepting any one (where one lucky impostor score lets them in), each score
counts by how far it sits above or below its own threshold, weighted by how
much that modality can be trusted. A strong iris match can carry a borderline
keystroke score, and two weak modalities that both agree add up to more than
either alone.

Public interface:
- MODALITY_WEIGHTS -- Weight of each modality in the combined score.
- FUSION_THRESHOLD -- The combined score needed to accept (0.0).
- margin(score, threshold) -- A score's distance from its threshold, scaled
  to [-1, 1].
- fuse(results) -- ``{"score", "threshold", "matched", "weights",
  "blocked_by"}`` for a list of per-modality results from
  biometrics.engine.verification.

margin() maps a score at its threshold to 0, a perfect score to +1 and a zero
score to -1, scaling each side separately, so modalities with very different
thresholds (DNA at 0.95, hand geometry at 0.32) become comparable. The
combined score is the weighted mean of the margins, and the identity is
accepted when it is at least FUSION_THRESHOLD. With one modality the combined
decision equals that modality's own.

A result whose video liveness check or presentation-attack screen failed
blocks acceptance outright, whatever the other modalities score:
``blocked_by`` names those modalities.

Communication / relationships
-----------------------------
Depends on (project modules): none.
Standard library: none.
Imported by:
- biometrics/engine/verification.py (verify_identity adds the combined
  result, and uses it to decide when fusion=True)
Covered by tests: biometrics/tests/test_fusion.py.

Settings / parameters
---------------------
- MODALITY_WEIGHTS -- 3.0 for iris, fingerprint and DNA; 2.5 for finger and
  palm vein; 2.0 for face and palmprint; 1.5 for periocular, voice, ear and
  signature; 1.0 for video and gait; 0.75 for keystroke and hand geometry; 0.5
  for saliva and breath. These rank modalities by how distinctive and
  stable they are generally reported to be, with the unproven chemical
  modalities lowest; they were not fitted to data. A modality without an
  entry weighs DEFAULT_WEIGHT (1.0).
- FUSION_THRESHOLD = 0.0 -- Accept when the weighted margins balance at or
  above zero.

Edge cases
----------
- fuse() raises ValueError for an empty result list.
- A score outside [0, 1] is clamped before its margin is taken; a threshold
  of exactly 1.0 gives a margin of 0 at a perfect score and below.

Known limitations
-----------------
- Margins assume a modality's scores spread evenly between 0 and its
  threshold and between its threshold and 1. Real score distributions are
  not that tidy; a lab with real data should check the combined rates with
  the ``evaluate`` command before relying on them.
- Modalities are treated as independent. Face and periocular, or palmprint
  and palm vein, captured from the same image or the same hand are not, and
  counting both overstates the evidence.

Examples
--------
::

    from biometrics.engine import fusion
    fusion.fuse([
        {"modality": "iris", "score": 0.90, "threshold": 0.72, "matched": True},
        {"modality": "keystroke", "score": 0.46, "threshold": 0.50, "matched": False},
    ])["matched"]   # True: the iris margin outweighs the near miss
"""

MODALITY_WEIGHTS = {
    "iris": 3.0, "fingerprint": 3.0, "dna": 3.0,
    "finger_vein": 2.5, "palm_vein": 2.5,
    "face": 2.0, "palmprint": 2.0,
    "periocular": 1.5, "voice": 1.5, "ear": 1.5, "signature": 1.5,
    "video": 1.0, "gait": 1.0,
    "keystroke": 0.75, "hand_geometry": 0.75,
    "saliva": 0.5, "breath": 0.5,
}
DEFAULT_WEIGHT = 1.0
FUSION_THRESHOLD = 0.0


def margin(score: float, threshold: float) -> float:
    """Distance of ``score`` from ``threshold``, scaled to [-1, 1] on each side."""
    score = max(0.0, min(1.0, float(score)))
    if score >= threshold:
        room = 1.0 - threshold
        return (score - threshold) / room if room > 0 else 0.0
    return (score - threshold) / threshold if threshold > 0 else 0.0


def _blocked(result: dict) -> bool:
    liveness = result.get("liveness")
    if liveness is not None and not liveness.get("is_live", True):
        return True
    attack = result.get("presentation_attack")
    return attack is not None and attack.get("is_attack", False)


def fuse(results: list) -> dict:
    """Weighted mean of the results' margins, and whether it reaches FUSION_THRESHOLD."""
    if not results:
        raise ValueError("fusion needs at least one modality result.")
    weights = {}
    total = weight_sum = 0.0
    blocked = []
    for result in results:
        modality = result["modality"]
        weight = MODALITY_WEIGHTS.get(modality, DEFAULT_WEIGHT)
        weights[modality] = weight
        total += weight * margin(result["score"], result["threshold"])
        weight_sum += weight
        if _blocked(result):
            blocked.append(modality)
    score = total / weight_sum
    return {
        "score": round(score, 4),
        "threshold": FUSION_THRESHOLD,
        "matched": score >= FUSION_THRESHOLD and not blocked,
        "weights": weights,
        "blocked_by": blocked,
    }
