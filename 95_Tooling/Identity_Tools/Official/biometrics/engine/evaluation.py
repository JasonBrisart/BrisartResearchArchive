"""
File: biometrics/engine/evaluation.py

Purpose
-------
Measure how well one modality separates people on a lab's own captures, and
suggest a threshold. Every built-in threshold was chosen on synthetic people
(KI-013); this is how a lab replaces that guess with a measurement.

Public interface:
- class EvaluationError(ValueError) -- Raised when a data set cannot be
  evaluated.
- collect_captures(data_dir) -- ``{subject: [paths]}`` from a folder laid out
  one sub-folder per person.
- evaluate(modality, data_dir, threshold=None, target_far=0.01,
  max_impostor_pairs=20000) -- The full report (below).
- rates_at(genuine, impostor, threshold) -- (false accept rate, false reject
  rate) at one threshold.
- curve_csv(report) -- The error-trade-off curve as CSV text.

Data layout: ``data_dir/<person>/<capture files>``. Each sub-folder is one
person, each file in it one capture of that person, in whatever format the
modality reads. Hidden files and files directly in ``data_dir`` are ignored.

Each capture is extracted once. Every pair of captures of the same person is
a genuine comparison; every pair of captures of different people is an
impostor comparison, sampled down to ``max_impostor_pairs`` with a fixed seed
when there are more. Scores come from the same compare() that verification
uses, with the template's first capture against the second.

The report (a dict) holds: ``modality``, ``subjects``, ``captures``,
``failed_captures`` (path and reason for each capture that could not be
extracted), ``genuine_pairs``, ``impostor_pairs`` (and whether they were
sampled), ``threshold`` with ``far`` and ``frr`` there, ``eer`` and
``eer_threshold``, ``target_far`` with ``suggested_threshold`` (the lowest
threshold keeping the false accept rate at or below the target) and ``frr``
there, ``curve``: false accept and reject rates at every 0.01 from 0 to 1,
and ``calibration``: the modality's fusion.fit_calibration() entry.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.fusion (fit_calibration)
- biometrics.engine.modalities (extract_from_path, compare, default_threshold)
Standard library: itertools, pathlib, random.
Imported by:
- biometrics/app.py (the ``evaluate`` command)
Covered by tests: biometrics/tests/test_evaluation.py.

Settings / parameters
---------------------
- CURVE_STEPS = 100 -- Curve points at 0.00, 0.01, ... 1.00.
- MAX_CAPTURES = 5000 -- Largest data set read in one run.
- IMPOSTOR_SAMPLE_SEED = 0 -- Seed for impostor-pair sampling, so a rerun
  gives the same numbers.

Edge cases
----------
- evaluate() raises EvaluationError for a missing folder, fewer than two
  people with a usable capture, no person with two usable captures (no
  genuine pairs), a target_far outside (0, 1), or more than MAX_CAPTURES
  files.
- A capture that fails extraction is skipped and listed in
  ``failed_captures``; it does not stop the run.
- When no threshold meets target_far, ``suggested_threshold`` is None.

Known limitations
-----------------
- Rates from a few people are rough: with 20 people, one false accept in 1,140
  impostor pairs is already 0.09%. Report the counts with the rates.
- Captures of one person should come from separate sessions. Several frames
  of one sitting make genuine scores look better than real use.
- Extraction is pure Python and runs once per capture; a few hundred images
  take minutes.
- One modality at a time. Its ``calibration`` entry feeds the calibrated
  combined score (``evaluate --calibration-out``); combined rates on synthetic
  people come from biometrics/engine/benchmark.py.

Examples
--------
::

    from biometrics.engine import evaluation
    report = evaluation.evaluate("face", "lab_faces/", target_far=0.001)
    print(report["eer"], report["suggested_threshold"])
"""

import itertools
import random
from pathlib import Path

from biometrics.engine import fusion, modalities

CURVE_STEPS = 100
MAX_CAPTURES = 5000
IMPOSTOR_SAMPLE_SEED = 0


class EvaluationError(ValueError):
    """Raised when a data set cannot be evaluated."""


def collect_captures(data_dir) -> dict:
    """One entry per non-hidden sub-folder: its non-hidden files, sorted."""
    root = Path(data_dir)
    if not root.is_dir():
        raise EvaluationError(f"{str(root)!r} is not a folder.")
    subjects = {}
    count = 0
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        files = sorted(p for p in folder.iterdir() if p.is_file() and not p.name.startswith("."))
        if files:
            subjects[folder.name] = files
            count += len(files)
    if count > MAX_CAPTURES:
        raise EvaluationError(f"{count} captures found; at most {MAX_CAPTURES} are read in one run.")
    return subjects


def rates_at(genuine: list, impostor: list, threshold: float) -> tuple:
    """(false accept rate, false reject rate) when scores >= threshold are accepted."""
    far = sum(1 for s in impostor if s >= threshold) / len(impostor) if impostor else 0.0
    frr = sum(1 for s in genuine if s < threshold) / len(genuine) if genuine else 0.0
    return far, frr


def _equal_error(genuine: list, impostor: list) -> tuple:
    candidates = sorted(set(genuine) | set(impostor) | {i / CURVE_STEPS for i in range(CURVE_STEPS + 1)})
    best = None
    for threshold in candidates:
        far, frr = rates_at(genuine, impostor, threshold)
        gap = abs(far - frr)
        if best is None or gap < best[0]:
            best = (gap, (far + frr) / 2, threshold)
    return best[1], best[2]


def _threshold_for(genuine: list, impostor: list, target_far: float):
    candidates = sorted(set(impostor) | {i / CURVE_STEPS for i in range(CURVE_STEPS + 1)})
    for threshold in candidates:
        far, _frr = rates_at(genuine, impostor, threshold)
        if far <= target_far:
            return threshold
    return None


def evaluate(modality: str, data_dir, threshold: float = None, target_far: float = 0.01,
             max_impostor_pairs: int = 20000) -> dict:
    """Genuine and impostor score distributions, error rates and a suggested threshold."""
    if not isinstance(target_far, (int, float)) or isinstance(target_far, bool) or not 0 < target_far < 1:
        raise EvaluationError("target_far must be between 0 and 1, e.g. 0.01 for 1%.")
    if threshold is None:
        threshold = modalities.default_threshold(modality)
    else:
        modalities.default_threshold(modality)  # validates the modality name
    subjects = collect_captures(data_dir)
    templates, failed = {}, []
    for subject, paths in subjects.items():
        for path in paths:
            try:
                templates.setdefault(subject, []).append(modalities.extract_from_path(modality, path))
            except (OSError, ValueError) as exc:
                failed.append({"path": str(path), "reason": str(exc)})
    usable = {s: t for s, t in templates.items() if t}
    if len(usable) < 2:
        raise EvaluationError("at least two people with a usable capture are needed.")
    genuine = []
    for vectors in usable.values():
        for a, b in itertools.combinations(vectors, 2):
            genuine.append(modalities.compare(modality, a, b))
    if not genuine:
        raise EvaluationError("no person has two usable captures, so there are no genuine pairs.")
    pairs = [(a, b) for s1, s2 in itertools.combinations(sorted(usable), 2)
             for a in usable[s1] for b in usable[s2]]
    sampled = len(pairs) > max_impostor_pairs
    if sampled:
        pairs = random.Random(IMPOSTOR_SAMPLE_SEED).sample(pairs, max_impostor_pairs)
    impostor = [modalities.compare(modality, a, b) for a, b in pairs]
    far, frr = rates_at(genuine, impostor, threshold)
    eer, eer_threshold = _equal_error(genuine, impostor)
    suggested = _threshold_for(genuine, impostor, target_far)
    curve = []
    for i in range(CURVE_STEPS + 1):
        t = i / CURVE_STEPS
        c_far, c_frr = rates_at(genuine, impostor, t)
        curve.append({"threshold": round(t, 2), "far": round(c_far, 6), "frr": round(c_frr, 6)})
    return {
        "modality": modality,
        "subjects": len(usable),
        "captures": sum(len(v) for v in usable.values()),
        "failed_captures": failed,
        "genuine_pairs": len(genuine),
        "impostor_pairs": len(impostor),
        "impostor_pairs_sampled": sampled,
        "threshold": threshold,
        "far": round(far, 6),
        "frr": round(frr, 6),
        "eer": round(eer, 6),
        "eer_threshold": round(eer_threshold, 4),
        "target_far": target_far,
        "suggested_threshold": None if suggested is None else round(suggested, 4),
        "frr_at_suggested": None if suggested is None else round(rates_at(genuine, impostor, suggested)[1], 6),
        "genuine_scores": {"min": round(min(genuine), 4), "mean": round(sum(genuine) / len(genuine), 4)},
        "impostor_scores": {"max": round(max(impostor), 4), "mean": round(sum(impostor) / len(impostor), 4)},
        "curve": curve,
        "calibration": fusion.fit_calibration(genuine, impostor, source=f"evaluate {str(data_dir)!r}"),
    }


def curve_csv(report: dict) -> str:
    """The report's curve as ``threshold,far,frr`` CSV text."""
    lines = ["threshold,far,frr"]
    lines.extend(f"{p['threshold']:.2f},{p['far']:.6f},{p['frr']:.6f}" for p in report["curve"])
    return "\n".join(lines) + "\n"
