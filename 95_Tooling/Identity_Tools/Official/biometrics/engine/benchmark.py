"""
File: biometrics/engine/benchmark.py

Purpose
-------
Test how well the matchers, and combinations of them, tell people apart, on
synthetic people the tool generates itself. For each chosen modality it
writes several varied captures of every synthetic person, extracts them with
the same code enrolment uses, and measures:

- each modality on its own: false accepts and false rejects at the default
  threshold, the equal-error rate, and the genuine acceptance rate (GAR, the
  share of genuine attempts accepted) at a target false-accept rate;
- the modalities together under every decision rule the tool offers: every
  modality must match, any one may match, the margin-weighted combined score,
  the calibrated likelihood-ratio score, and each clearance level;
- the presentation-attack screen: the share of synthetic screen replays and
  halftone prints it misses (APCER) and the share of genuine captures it
  wrongly flags (BPCER).

The people are split in two. The first half fits the calibration and picks
thresholds for the target false-accept rate; the second half, which none of
that saw, is where every reported rate is measured. Each rate comes with its
counts and a 95% upper bound, because "no errors in 300 tries" only says the
rate is probably below 1%, not that it is zero.

Public interface:
- class BenchmarkError(ValueError) -- Raised on bad parameters.
- BENCHMARK_MODALITIES -- Modalities that can be benchmarked: all seventeen,
  from sample_generator.CAPTURE_FILES.
- upper_bound(errors, trials) -- 95% Wilson upper bound of an error rate.
- run(modality_names, people=20, captures=3, seed="benchmark",
  target_far=0.001, attacks=True, workdir=None) -- The full report dict.
- summary_lines(report) -- The report as printable lines.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm
- biometrics.engine.fusion, modalities
- biometrics.features.presentation_attack
- biometrics.samples.attack_samples, dataset (person_seed), sample_generator
Standard library: itertools, math, tempfile, pathlib.
Imported by: biometrics/app.py (``benchmark`` command).
Covered by tests: biometrics/tests/test_benchmark.py.

Settings / parameters
---------------------
- people (default 20, at least 4) -- Synthetic people; half calibrate, half
  test.
- captures (default 3, 2 to 10) -- Captures per person; capture 0 is the
  enrolment, the others are probes.
- target_far (default 0.001) -- False-accept rate the GAR figures are
  quoted at.
- attacks (default True) -- Also measure the attack screen.
- CLEARANCE levels and calibration rules come from biometrics/engine/fusion.py.

Edge cases
----------
- An unknown modality, fewer than 4 people, or a
  capture count outside 2 to 10 raises BenchmarkError.
- A capture that fails to extract raises BenchmarkError naming it; synthetic
  captures should always extract, so this is a bug, not noise.
- With one modality the fused rows are still reported; they equal that
  modality's own decision (clearance levels above standard then always
  refuse, since they need several sources).

Known limitations
-----------------
- Synthetic people are far more alike in quality, and far less alike in
  variation, than real ones. These numbers check the software and compare
  settings; they are not the error rates of a real deployment.
- Impostors are zero-effort: another synthetic person presenting their own
  traits. Skilled forgeries and look-alikes are not modelled.
- With n impostor attempts and no false accepts, the most the run can show
  is a rate below about 3/n; the report says so when that is above
  target_far.
- Run time grows with people x captures x modalities; images and gait clips
  take about a second each to extract in pure Python.

Examples
--------
::

    from biometrics.engine import benchmark
    report = benchmark.run(["face", "iris", "keystroke"], people=20)
    print("\\n".join(benchmark.summary_lines(report)))
"""

import itertools
import math
import tempfile
from pathlib import Path

from biometrics.codecs import pgm
from biometrics.engine import fusion, modalities
from biometrics.features import presentation_attack
from biometrics.samples import attack_samples, dataset, sample_generator

BENCHMARK_MODALITIES = tuple(sorted(sample_generator.CAPTURE_FILES))
MIN_PEOPLE = 4
MAX_CAPTURES = 10
Z95 = 1.959964


class BenchmarkError(ValueError):
    """Raised on bad benchmark parameters or a capture that will not extract."""


def upper_bound(errors: int, trials: int) -> float:
    """95% Wilson score upper bound of ``errors / trials``."""
    if trials <= 0:
        return 1.0
    p = errors / trials
    z2 = Z95 * Z95
    centre = p + z2 / (2 * trials)
    spread = Z95 * math.sqrt(p * (1 - p) / trials + z2 / (4 * trials * trials))
    return min(1.0, (centre + spread) / (1 + z2 / trials))


def _rate(errors: int, trials: int) -> dict:
    return {"errors": errors, "trials": trials,
            "rate": round(errors / trials, 6) if trials else 0.0,
            "upper_95": round(upper_bound(errors, trials), 6)}


def _check(modality_names, people, captures, target_far) -> list:
    names = list(dict.fromkeys(modality_names))
    if not names:
        raise BenchmarkError("choose at least one modality.")
    bad = [n for n in names if n not in BENCHMARK_MODALITIES]
    if bad:
        raise BenchmarkError(f"cannot benchmark {', '.join(bad)}; choose from "
                             f"{', '.join(BENCHMARK_MODALITIES)}.")
    if isinstance(people, bool) or not isinstance(people, int) or people < MIN_PEOPLE:
        raise BenchmarkError(f"people must be a whole number of at least {MIN_PEOPLE}.")
    if isinstance(captures, bool) or not isinstance(captures, int) or not 2 <= captures <= MAX_CAPTURES:
        raise BenchmarkError(f"captures must be between 2 and {MAX_CAPTURES}.")
    if isinstance(target_far, bool) or not isinstance(target_far, (int, float)) or not 0 < target_far < 1:
        raise BenchmarkError("target_far must be between 0 and 1, e.g. 0.001 for 0.1%.")
    return names


def _make_captures(names, people, captures, seed, workdir) -> tuple:
    vectors, paths = {}, {}
    for modality in names:
        suffix, writer = sample_generator.CAPTURE_FILES[modality]
        for person in range(people):
            person_seed = dataset.person_seed(seed, person)
            for capture in range(captures):
                path = Path(workdir) / f"{modality}_{person}_{capture}{suffix}"
                writer(path, person_seed, capture)
                try:
                    vector = modalities.extract_from_path(modality, path)
                except (OSError, ValueError) as exc:
                    raise BenchmarkError(f"{path.name} did not extract: {exc}") from exc
                vectors[(modality, person, capture)] = vector
                paths[(modality, person, capture)] = path
    return vectors, paths


def _trials(names, people_ids, captures, vectors) -> tuple:
    """Per-trial score dicts: genuine (p enrolled, p probes) and impostor (p enrolled, q probes)."""
    genuine, impostor = [], []
    for enrolled in people_ids:
        for probe_person in people_ids:
            for capture in range(1, captures):
                scores = {m: modalities.compare(m, vectors[(m, enrolled, 0)],
                                                vectors[(m, probe_person, capture)])
                          for m in names}
                (genuine if enrolled == probe_person else impostor).append(scores)
    return genuine, impostor


def _threshold_for(genuine: list, impostor: list, target_far: float):
    """Lowest threshold whose false-accept rate on these scores is <= target_far."""
    allowed = int(math.floor(target_far * len(impostor)))
    ranked = sorted(impostor, reverse=True)
    if allowed >= len(ranked):
        return min(genuine + impostor)
    # Accept strictly above the (allowed+1)-th highest impostor score; when
    # every genuine score is higher still, cut halfway into the gap so the
    # threshold does not hug the impostors it was fitted on.
    floor = ranked[allowed]
    lowest_genuine = min(genuine)
    if lowest_genuine > floor:
        return (floor + lowest_genuine) / 2
    return math.nextafter(floor, math.inf)


def _equal_error(genuine: list, impostor: list) -> float:
    best = None
    for t in sorted(set(genuine) | set(impostor)):
        far = sum(s >= t for s in impostor) / len(impostor)
        frr = sum(s < t for s in genuine) / len(genuine)
        if best is None or abs(far - frr) < best[0]:
            best = (abs(far - frr), (far + frr) / 2)
    return best[1]


def _decision_rows(names, calibration, cal, test, target_far) -> list:
    thresholds = {m: modalities.default_threshold(m) for m in names}

    def results(scores):
        return [{"modality": m, "score": s, "threshold": thresholds[m],
                 "matched": s >= thresholds[m]} for m, s in scores.items()]

    rules = [
        ("every modality must match", lambda sc: all(s >= thresholds[m] for m, s in sc.items())),
        ("any one modality may match", lambda sc: any(s >= thresholds[m] for m, s in sc.items())),
        ("combined score (margins)", lambda sc: fusion.fuse(results(sc))["matched"]),
    ]
    for level in fusion.CLEARANCE_LEVELS:
        rules.append((f"calibrated, {level} clearance",
                      lambda sc, level=level: fusion.fuse(results(sc), calibration, level)["matched"]))
    rows = []
    for name, rule in rules:
        false_accepts = sum(1 for sc in test[1] if rule(sc))
        false_rejects = sum(1 for sc in test[0] if not rule(sc))
        rows.append({"rule": name, "far": _rate(false_accepts, len(test[1])),
                     "frr": _rate(false_rejects, len(test[0]))})
    # The calibrated score with its threshold chosen on the calibration half.
    llr = lambda sc: fusion.fuse(results(sc), calibration)["score"]
    cut = _threshold_for([llr(sc) for sc in cal[0]], [llr(sc) for sc in cal[1]], target_far)
    g = [llr(sc) for sc in test[0]]
    i = [llr(sc) for sc in test[1]]
    rows.append({"rule": f"calibrated, threshold for {target_far:.4%} false accepts",
                 "threshold": round(cut, 4),
                 "far": _rate(sum(s >= cut for s in i), len(i)),
                 "frr": _rate(sum(s < cut for s in g), len(g))})
    return rows


def _attack_rates(names, paths, test_people, captures) -> dict:
    checked = [m for m in names if presentation_attack.applies_to(m)]
    if not checked:
        return {}
    report = {}
    for modality in checked:
        missed = flagged = attacks = bona_fide = 0
        for person in test_people:
            for capture in range(1, captures):
                image = pgm.read_pgm(paths[(modality, person, capture)])
                bona_fide += 1
                flagged += presentation_attack.assess_pixels(
                    image["width"], image["height"], image["pixels"])["is_attack"]
                for make in attack_samples.ATTACKS.values():
                    fake = make(image)
                    attacks += 1
                    missed += not presentation_attack.assess_pixels(
                        fake["width"], fake["height"], fake["pixels"])["is_attack"]
        report[modality] = {"apcer": _rate(missed, attacks), "bpcer": _rate(flagged, bona_fide)}
    return report


def run(modality_names, people: int = 20, captures: int = 3, seed: str = "benchmark",
        target_far: float = 0.001, attacks: bool = True, workdir=None) -> dict:
    """Generate, extract and score synthetic people; return the full report."""
    names = _check(modality_names, people, captures, target_far)
    with tempfile.TemporaryDirectory(dir=workdir) as tmp:
        vectors, paths = _make_captures(names, people, captures, seed, tmp)
        half = people // 2
        cal_people, test_people = list(range(half)), list(range(half, people))
        cal = _trials(names, cal_people, captures, vectors)
        test = _trials(names, test_people, captures, vectors)
        calibration, per_modality = {}, {}
        for m in names:
            cg, ci = [sc[m] for sc in cal[0]], [sc[m] for sc in cal[1]]
            tg, ti = [sc[m] for sc in test[0]], [sc[m] for sc in test[1]]
            calibration[m] = fusion.fit_calibration(cg, ci, source=f"synthetic benchmark, seed {seed!r}")
            threshold = modalities.default_threshold(m)
            cut = _threshold_for(cg, ci, target_far)
            per_modality[m] = {
                "threshold": threshold,
                "far": _rate(sum(s >= threshold for s in ti), len(ti)),
                "frr": _rate(sum(s < threshold for s in tg), len(tg)),
                "eer": round(_equal_error(tg, ti), 6),
                "threshold_for_target": round(cut, 4),
                "gar_at_target": _rate(sum(s >= cut for s in tg), len(tg)),
                "far_at_target": _rate(sum(s >= cut for s in ti), len(ti)),
            }
        decisions = _decision_rows(names, calibration, cal, test, target_far)
        attack_report = _attack_rates(names, paths, test_people, captures) if attacks else {}
    return {
        "modalities": names, "people": people, "captures": captures, "seed": seed,
        "target_far": target_far,
        "calibration_people": len(cal_people), "test_people": len(test_people),
        "genuine_trials": len(test[0]), "impostor_trials": len(test[1]),
        "impostor_trials_for_target": math.ceil(3 / target_far),
        "per_modality": per_modality, "decisions": decisions,
        "attacks": attack_report, "calibration": calibration,
    }


def _pct(rate: dict) -> str:
    return f"{rate['rate']:.2%} ({rate['errors']}/{rate['trials']}, <= {rate['upper_95']:.2%})"


def summary_lines(report: dict) -> list:
    """The report as printable lines."""
    lines = [
        f"synthetic benchmark: {report['people']} people x {report['captures']} captures, "
        f"seed {report['seed']!r}",
        f"calibrated on {report['calibration_people']} people, measured on the other "
        f"{report['test_people']}: {report['genuine_trials']} genuine and "
        f"{report['impostor_trials']} impostor attempts",
        "rates show errors/attempts and the 95% upper bound",
    ]
    if report["impostor_trials"] < report["impostor_trials_for_target"]:
        lines.append(f"note: showing a {report['target_far']:.2%} false-accept rate needs about "
                     f"{report['impostor_trials_for_target']} impostor attempts with no errors; "
                     f"this run has {report['impostor_trials']}. Add people for a firmer answer.")
    lines += ["", "each modality alone:"]
    for m, r in report["per_modality"].items():
        lines.append(f"  {m}: at {r['threshold']:.2f}: false accepts {_pct(r['far'])}, "
                     f"false rejects {_pct(r['frr'])}; equal-error {r['eer']:.2%}")
        lines.append(f"    at the {report['target_far']:.2%} target (threshold "
                     f"{r['threshold_for_target']:.4f}): accepts {r['gar_at_target']['rate']:.2%} "
                     f"of genuine attempts, false accepts {_pct(r['far_at_target'])}")
    lines += ["", "together:"]
    for row in report["decisions"]:
        lines.append(f"  {row['rule']}: false accepts {_pct(row['far'])}, "
                     f"false rejects {_pct(row['frr'])}")
    if report["attacks"]:
        lines += ["", "attack screen (screen replays and halftone prints):"]
        for m, r in report["attacks"].items():
            lines.append(f"  {m}: missed attacks {_pct(r['apcer'])}, "
                         f"genuine captures flagged {_pct(r['bpcer'])}")
    lines += ["", "synthetic people only: use evaluate on real captures before trusting a rate."]
    return lines
