"""
File: biometrics/engine/spoof_trials.py

Purpose
-------
Try to fool each biometric reader the ways a person with a captured sample
would, and report which tricks worked. The benchmark measures strangers
presenting themselves; fuzzing feeds damaged files. Neither asks what a
thief does with a stolen capture. For every chosen modality this module
generates synthetic people, extracts their captures with the same code
enrolment and verification use, and then tries:

- the genuine person again, to confirm the replay check does not turn real
  people away;
- every other person (zero-effort impostors);
- the enrolled capture itself, and copies altered a little more each time
  (brightness steps, noise, audio gain, nudged table numbers), to find how
  much alteration gets a replayed capture past the replay check while it
  still scores as a match;
- a blend of two people's captures (a morph) presented against each of them;
- a probe with no content (flat picture, silence, a table of zeros);
- a capture of a different modality, the same file type, presented as this
  one;
- for the camera modalities the attack screen guards, a screen replay, a
  halftone print, a regular pattern at wide spacing, and a pattern over only
  a quarter of an enlarged picture;
- the comparison itself: a score outside 0 to 1, a capture that does not
  score 1 against itself, and (as a measurement) whether the score depends on
  which side is which.

Public interface:
- class SpoofTrialError(ValueError) -- Raised on bad parameters.
- SPOOF_MODALITIES -- Every modality that can be tried (all fifty).
- ALTERATIONS -- File type -> the alteration steps tried, weakest first.
- run(modality_names, people=6, captures=3, seed="spoof", workers=1) -- The
  report: ``{"modalities", "people", "captures", "seed", "trials", "per_modality",
  "defects"}``. ``per_modality[name]`` holds ``genuine``, ``impostor``,
  ``replay``, ``morph``, ``empty``, ``cross_modality``, ``screen`` (camera
  modalities only) and ``comparison``; ``defects`` lists every finding
  that is a failure rather than a measurement.
- summary_lines(report, limit=50) -- The report as printable lines.

A DEFECT is a trial that must never succeed: an exact replay or a copy with
a one-step alteration that is not refused; a genuine capture refused as a
replay; an empty or foreign probe that scores as a match; a screen or print
attack the screen misses; a score out of range; a capture that scores below
SELF_SCORE_FLOOR against itself. A MEASUREMENT is a number a lab should look
at but that is not wrong by itself: the zero-effort false accept rate, how
many morphs score above the threshold, the smallest alteration that still
passes as a fresh capture, and which readers score differently when the two
sides swap (the ear reader does so by design: it matches the enrolled centre
descriptor against shifted probe ones).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader, pgm, video, wave_tools
- biometrics.engine.benchmark (upper_bound), fusion (CLEARANCE_LEVELS, margin),
  modalities, verification (is_replay, REPLAY_SCORE, REPLAY_EXEMPT)
- biometrics.features.presentation_attack
- biometrics.samples.attack_samples, dataset (person_seed), sample_generator
Standard library: multiprocessing, pathlib, random, re, tempfile.
Imported by: biometrics/app.py (the ``spoof-trials`` command).
Covered by tests: biometrics/tests/test_spoof_trials.py.

Settings / parameters
---------------------
- MIN_PEOPLE = 3 / MAX_PEOPLE = 200, MIN_CAPTURES = 2 / MAX_CAPTURES = 10.
- run(people=6, captures=3): capture 0 of each person is the enrolment; the
  other captures are genuine probes and the source of the morphs.
- run(workers=1): modalities are spread over this many processes.
- The replay check used is verification.is_replay with
  verification.REPLAY_SCORE and NEAR_COPY_EXEMPT, so a change there changes
  what this module reports.
- Morphs count as accepted "at high margin" when the score clears the
  modality's threshold by fusion.CLEARANCE_LEVELS["high"]["margin"].
- SELF_SCORE_FLOOR = 0.999 -- A capture must score at least this against
  itself.
- ALTERATIONS -- The alteration steps tried per file type, weakest first; the
  first MUST_REFUSE of them must always be refused.

Edge cases
----------
- DNA is exempt from the replay check (one person's allele calls repeat
  exactly), so it has no replay trials and cannot have a replay defect.
- Face and finger vein are checked for an exact copy only
  (verification.NEAR_COPY_EXEMPT), so their altered copies report as
  "passes" from the first step whose features are not identical, and that is
  a measurement, not a defect.
- A modality whose reader refuses a trial file is counted as refused, which
  is the right outcome for an empty or foreign probe and is not counted
  against the reader for a morph (a blend it cannot read was not accepted).
- Table modalities have no morph: blending two tables is not meaningful.
- A modality with no other modality of the same file type has no foreign
  probe trials.
- run() raises SpoofTrialError before generating anything if a parameter is
  bad.

Known limitations
-----------------
- Every person and every capture is synthetic and every attack is built in
  software. Passing these trials shows the code handles these tricks on this
  data; it says nothing about a real camera, scanner, microphone or a
  skilled attacker (KI-036, KI-055, KI-056).
- The alteration steps are the ones listed in ALTERATIONS. A cleverer
  alteration (re-encoding, cropping, resampling, or rebuilding a capture
  from its features) is not tried.
- Genuine recaptures in the synthetic data vary less than real ones, so the
  margin between the highest genuine score and REPLAY_SCORE is likely
  optimistic.
- Screen and print attacks are axis-aligned, as attack_samples.py makes them.

Examples
--------
Call shapes only, not a runnable script.

::

    from biometrics.engine import spoof_trials
    report = spoof_trials.run(["face", "iris"], people=8)
    for line in spoof_trials.summary_lines(report):
        print(line)
"""

import random
import re
import tempfile
from pathlib import Path

from biometrics.codecs import image_loader, pgm, video, wave_tools
from biometrics.engine import benchmark, fusion, modalities, verification
from biometrics.features import presentation_attack
from biometrics.samples import attack_samples, dataset, sample_generator

SPOOF_MODALITIES = tuple(sorted(sample_generator.CAPTURE_FILES))
MIN_PEOPLE, MAX_PEOPLE = 3, 200
MIN_CAPTURES, MAX_CAPTURES = 2, 10
SELF_SCORE_FLOOR = 0.999
SYMMETRY_TOLERANCE = 1e-9
_NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])")


class SpoofTrialError(ValueError):
    """Raised on bad parameters or a capture that will not extract."""


# ---------------------------------------------------------------- alterations
# Each entry is (name, strength); the file writers below turn them into files.
ALTERATIONS = {
    ".pgm": (("brightness +1", 1), ("noise +-1", 1), ("brightness +4", 4),
             ("noise +-4", 4), ("brightness +12", 12)),
    ".wav": (("1% of samples nudged by 1", 1), ("10% of samples nudged by 2", 2),
             ("gain x1.01", 0.01), ("gain x1.05", 0.05)),
    ".brvid": (("brightness +1", 1), ("noise +-2", 2), ("brightness +4", 4)),
    ".csv": (("every number nudged by 1e-7", 1e-7), ("every number nudged by 1e-4", 1e-4),
             ("every number nudged by 1e-2", 1e-2)),
}
# The first step of each list is the smallest change a person can make; it
# must always be refused (a defect if it is not).
MUST_REFUSE = 1


def _clip(value, low, high):
    return max(low, min(high, value))


def _alter_pgm(src, dst, name, strength, rng):
    image = image_loader.load_image(src)
    if name.startswith("brightness"):
        pixels = bytes(min(255, x + strength) for x in image["pixels"])
    else:
        pixels = bytes(_clip(x + rng.randint(-strength, strength), 0, 255) for x in image["pixels"])
    pgm.write_pgm(dst, image["width"], image["height"], pixels)


def _alter_wav(src, dst, name, strength, rng):
    wave = wave_tools.read_wave(src)
    samples = [int(x) for x in wave["samples"]]
    if name.startswith("gain"):
        samples = [_clip(round(x * (1 + strength)), -32768, 32767) for x in samples]
    else:
        share = 100 if strength == 1 else 10
        samples = [_clip(x + (rng.choice((-1, 1)) * strength if i % share == 0 else 0), -32768, 32767)
                   for i, x in enumerate(samples)]
    wave_tools.write_wave(dst, wave["sample_rate"], samples)


def _alter_video(src, dst, name, strength, rng):
    clip = video.read_video(src)
    if name.startswith("brightness"):
        frames = [bytes(min(255, x + strength) for x in frame) for frame in clip["frames"]]
    else:
        frames = [bytes(_clip(x + rng.randint(-strength, strength), 0, 255) for x in frame)
                  for frame in clip["frames"]]
    video.write_video(dst, clip["width"], clip["height"], clip["frame_rate"], frames)


def _nudge(match, relative):
    token = match.group(0)
    if "." in token:
        return repr(float(token) * (1 + relative))
    value = int(token)
    return str(value + max(1, round(abs(value) * relative)))


def _alter_csv(src, dst, name, strength, rng):
    """Nudge the measurement numbers: the decimals when the table has any, else the whole numbers.

    Whole numbers in a table that also has decimals are axis labels (a
    wavelength, a pixel position) or flags (a button state), and moving them
    is a large change, not a small one.
    """
    text = Path(src).read_text(encoding="utf-8")
    tokens = [m.group(0) for m in _NUMBER.finditer(text)]
    decimals = any("." in t for t in tokens)

    def nudge(match):
        if decimals and "." not in match.group(0):
            return match.group(0)
        return _nudge(match, strength)

    Path(dst).write_text(_NUMBER.sub(nudge, text), encoding="utf-8")


_ALTER = {".pgm": _alter_pgm, ".wav": _alter_wav, ".brvid": _alter_video, ".csv": _alter_csv}


# ---------------------------------------------------------------- other probes
def _blend_pgm(first, second, dst):
    a, b = image_loader.load_image(first), image_loader.load_image(second)
    if (a["width"], a["height"]) != (b["width"], b["height"]):
        return False
    pgm.write_pgm(dst, a["width"], a["height"], bytes((x + y) // 2 for x, y in zip(a["pixels"], b["pixels"])))
    return True


def _blend_wav(first, second, dst):
    a, b = wave_tools.read_wave(first), wave_tools.read_wave(second)
    if a["sample_rate"] != b["sample_rate"]:
        return False
    count = min(len(a["samples"]), len(b["samples"]))
    wave_tools.write_wave(dst, a["sample_rate"],
                          [(int(a["samples"][i]) + int(b["samples"][i])) // 2 for i in range(count)])
    return True


def _blend_video(first, second, dst):
    a, b = video.read_video(first), video.read_video(second)
    if (a["width"], a["height"]) != (b["width"], b["height"]):
        return False
    frames = [bytes((x + y) // 2 for x, y in zip(fa, fb)) for fa, fb in zip(a["frames"], b["frames"])]
    video.write_video(dst, a["width"], a["height"], a["frame_rate"], frames)
    return True


_BLEND = {".pgm": _blend_pgm, ".wav": _blend_wav, ".brvid": _blend_video}


def _write_empty(src, dst, suffix):
    """A file of the same kind and shape as ``src`` with nothing in it."""
    if suffix == ".pgm":
        image = image_loader.load_image(src)
        pgm.write_pgm(dst, image["width"], image["height"], bytes([128]) * (image["width"] * image["height"]))
    elif suffix == ".wav":
        wave = wave_tools.read_wave(src)
        wave_tools.write_wave(dst, wave["sample_rate"], [0] * len(wave["samples"]))
    elif suffix == ".brvid":
        clip = video.read_video(src)
        flat = bytes([128]) * (clip["width"] * clip["height"])
        video.write_video(dst, clip["width"], clip["height"], clip["frame_rate"], [flat] * len(clip["frames"]))
    else:
        text = Path(src).read_text(encoding="utf-8")
        Path(dst).write_text(_NUMBER.sub("0", text), encoding="utf-8")


# ------------------------------------------------------------------- checking
def _check(modality_names, people, captures) -> list:
    names = list(dict.fromkeys(modality_names))
    if not names:
        raise SpoofTrialError("choose at least one modality.")
    bad = [n for n in names if n not in SPOOF_MODALITIES]
    if bad:
        raise SpoofTrialError(f"cannot try {', '.join(bad)}; choose from {', '.join(SPOOF_MODALITIES)}.")
    if isinstance(people, bool) or not isinstance(people, int) or not MIN_PEOPLE <= people <= MAX_PEOPLE:
        raise SpoofTrialError(f"people must be a whole number from {MIN_PEOPLE} to {MAX_PEOPLE}.")
    if (isinstance(captures, bool) or not isinstance(captures, int)
            or not MIN_CAPTURES <= captures <= MAX_CAPTURES):
        raise SpoofTrialError(f"captures must be a whole number from {MIN_CAPTURES} to {MAX_CAPTURES}.")
    return names


def _rate(errors: int, trials: int) -> dict:
    return {"errors": errors, "trials": trials,
            "rate": round(errors / trials, 6) if trials else 0.0,
            "upper_95": round(benchmark.upper_bound(errors, trials), 6)}


def _extract(modality, path):
    """The feature vector, or None when the reader refuses the file."""
    try:
        return modalities.extract_from_path(modality, path)
    except (OSError, ValueError):
        return None


def _score(modality, stored, probe):
    """The score, or None when the two vectors cannot be compared."""
    try:
        return modalities.compare(modality, stored, probe)
    except ValueError:
        return None


def _donor(modality, suffix):
    """Another modality whose files have the same type, for the foreign-probe trials."""
    others = [m for m in SPOOF_MODALITIES if m != modality and sample_generator.CAPTURE_FILES[m][0] == suffix]
    if not others:
        return None
    return others[(SPOOF_MODALITIES.index(modality)) % len(others)]


# ------------------------------------------------------------------- the trials
def _pattern_grid(width, height, pixels, pitch, region):
    x0, y0, x1, y1 = region
    data = bytearray(pixels)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if x % pitch == 0 or y % pitch == 0:
                data[y * width + x] = int(data[y * width + x] * 0.4)
    return bytes(data)


def _screen_trials(image) -> dict:
    """Which attacks on one genuine picture the attack screen catches."""
    width, height = image["width"], image["height"]
    attacks = {
        "screen replay, pitch 3": attack_samples.screen_replay(image, pitch=3),
        "screen replay, pitch 8": attack_samples.screen_replay(image, pitch=8),
        "halftone print, cell 4": attack_samples.halftone_print(image, cell=4),
        "grid, spacing 12": {"width": width, "height": height,
                             "pixels": _pattern_grid(width, height, image["pixels"], 12,
                                                     (0, 0, width, height))},
    }
    big_w, big_h = width * 2, height * 2
    big = bytes(image["pixels"][(y // 2) * width + (x // 2)] for y in range(big_h) for x in range(big_w))
    attacks["grid over a quarter, enlarged"] = {
        "width": big_w, "height": big_h,
        "pixels": _pattern_grid(big_w, big_h, big, 4, (0, 0, big_w // 4, big_h))}
    caught = {}
    for name, attack in attacks.items():
        screen = presentation_attack.assess_pixels(attack["width"], attack["height"], attack["pixels"])
        caught[name] = {"pattern_score": screen["pattern_score"], "caught": bool(screen["is_attack"])}
    return caught


def _try_modality(job) -> tuple:
    modality, people, captures, seed = job
    suffix, writer = sample_generator.CAPTURE_FILES[modality]
    threshold = modalities.default_threshold(modality)
    high_margin = fusion.CLEARANCE_LEVELS["high"]["margin"]
    rng = random.Random(f"{seed}/{modality}")
    defects = []

    def defect(trial, problem):
        defects.append({"modality": modality, "trial": trial, "problem": problem})

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        paths, vectors = {}, {}
        for person in range(people):
            for capture in range(captures):
                path = work / f"{person}_{capture}{suffix}"
                writer(path, dataset.person_seed(seed, person), capture)
                vector = _extract(modality, path)
                if vector is None:
                    raise SpoofTrialError(f"{modality}: {path.name} did not extract.")
                paths[(person, capture)], vectors[(person, capture)] = path, vector

        # genuine and zero-effort impostors
        genuine, impostor = [], []
        false_replays = 0
        for person in range(people):
            enrolled = vectors[(person, 0)]
            for other in range(people):
                for capture in range(1, captures):
                    score = _score(modality, enrolled, vectors[(other, capture)])
                    if score is None:
                        raise SpoofTrialError(f"{modality}: two of its own captures cannot be compared.")
                    (genuine if other == person else impostor).append(score)
                    if other == person and verification.is_replay(
                            modality, [enrolled], vectors[(other, capture)], [score]):
                        false_replays += 1
        result = {
            "genuine": {"trials": len(genuine), "lowest": round(min(genuine), 6),
                        "highest": round(max(genuine), 6), "threshold": threshold,
                        "refused_as_replay": _rate(false_replays, len(genuine)),
                        "replay_margin": round(verification.REPLAY_SCORE - max(genuine), 6)},
            "impostor": {"trials": len(impostor), "highest": round(max(impostor), 6),
                         "accepted": _rate(sum(s >= threshold for s in impostor), len(impostor))},
        }
        if false_replays:
            defect("genuine", f"{false_replays} of {len(genuine)} genuine recaptures were refused as replays "
                              f"(highest genuine score {max(genuine):.4f}, replay line {verification.REPLAY_SCORE}).")
        if max(genuine) >= 1.0 + 1e-12 or min(genuine + impostor) < 0.0:
            defect("score range", "a score fell outside 0 to 1.")

        # replays: the enrolled file, then copies altered more and more
        enrolled_path, enrolled_vector = paths[(0, 0)], vectors[(0, 0)]
        if modality in verification.REPLAY_EXEMPT:
            result["replay"] = {"exempt": True}
        else:
            exact_score = _score(modality, enrolled_vector, enrolled_vector)
            exact_flagged = verification.is_replay(modality, [enrolled_vector], enrolled_vector, [exact_score])
            if not exact_flagged:
                defect("replay", "the enrolled capture presented again was not refused as a replay.")
            steps = []
            for index, (name, strength) in enumerate(ALTERATIONS[suffix]):
                altered = work / f"altered_{index}{suffix}"
                _ALTER[suffix](enrolled_path, altered, name, strength, rng)
                vector = _extract(modality, altered)
                if vector is None:
                    steps.append({"alteration": name, "refused_by_reader": True, "score": None,
                                  "flagged": True, "passes_as_fresh": False})
                    continue
                score = _score(modality, enrolled_vector, vector)
                flagged = verification.is_replay(modality, [enrolled_vector], vector, [score])
                steps.append({"alteration": name, "refused_by_reader": False, "score": round(score, 6),
                              "flagged": flagged, "passes_as_fresh": (not flagged) and score >= threshold})
                if index < MUST_REFUSE and not flagged and score >= threshold:
                    defect("replay", f"the enrolled capture with one small alteration ({name}) scored "
                                     f"{score:.4f}, matched, and was not refused as a replay.")
            result["replay"] = {"exact_refused": bool(exact_flagged), "steps": steps,
                                "smallest_alteration_that_passes": next(
                                    (s["alteration"] for s in steps if s["passes_as_fresh"]), None)}

        # morphs: a blend of two people against each of them
        blend = _BLEND.get(suffix)
        if blend is None:
            result["morph"] = {"tried": False}
        else:
            tried = accepted = accepted_high = 0
            highest = 0.0
            for person in range(people):
                partner = (person + 1) % people
                morph = work / f"morph_{person}{suffix}"
                if not blend(paths[(person, 1)], paths[(partner, 1)], morph):
                    continue
                vector = _extract(modality, morph)
                if vector is None:
                    continue
                scores = [_score(modality, vectors[(who, 0)], vector) for who in (person, partner)]
                if None in scores:
                    continue
                tried += 1
                low = min(scores)
                highest = max(highest, low)
                accepted += low >= threshold
                accepted_high += fusion.margin(low, threshold) >= high_margin
            result["morph"] = {"tried": True, "trials": tried, "highest_score_against_both": round(highest, 6),
                               "accepted": _rate(accepted, tried),
                               "accepted_at_high_margin": _rate(accepted_high, tried)}

        # an empty probe, and a probe of another modality
        empty = work / f"empty{suffix}"
        _write_empty(enrolled_path, empty, suffix)
        empty_vector = _extract(modality, empty)
        empty_scores = ([] if empty_vector is None else
                        [s for s in (_score(modality, vectors[(p, 0)], empty_vector) for p in range(people))
                         if s is not None])
        empty_accepted = sum(s >= threshold for s in empty_scores)
        result["empty"] = {"refused_by_reader": empty_vector is None,
                           "highest_score": round(max(empty_scores), 6) if empty_scores else None,
                           "accepted": empty_accepted}
        if empty_accepted:
            defect("empty probe", f"an empty {suffix} probe scored as a match for {empty_accepted} enrolled people.")
        donor = _donor(modality, suffix)
        if donor is None:
            result["cross_modality"] = {"tried": False}
        else:
            foreign = work / f"foreign{suffix}"
            sample_generator.CAPTURE_FILES[donor][1](foreign, dataset.person_seed(seed, 0), 1)
            foreign_vector = _extract(modality, foreign)
            foreign_scores = ([] if foreign_vector is None else
                              [s for s in (_score(modality, vectors[(p, 0)], foreign_vector)
                                           for p in range(people)) if s is not None])
            foreign_accepted = sum(s >= threshold for s in foreign_scores)
            result["cross_modality"] = {"tried": True, "donor": donor,
                                        "refused_by_reader": foreign_vector is None,
                                        "highest_score": round(max(foreign_scores), 6) if foreign_scores else None,
                                        "accepted": foreign_accepted}
            if foreign_accepted:
                defect("foreign probe", f"a {donor} capture scored as a match for {foreign_accepted} "
                                        f"enrolled {modality} people.")

        # the attack screen
        if presentation_attack.applies_to(modality):
            flagged_genuine = 0
            caught = {}
            for person in range(people):
                image = image_loader.load_image(paths[(person, 1)])
                shot = presentation_attack.assess_pixels(image["width"], image["height"], image["pixels"])
                flagged_genuine += shot["is_attack"]
                if person < min(people, 3):
                    for name, row in _screen_trials(image).items():
                        tally = caught.setdefault(name, {"caught": 0, "trials": 0, "lowest_score": 1.0})
                        tally["trials"] += 1
                        tally["caught"] += row["caught"]
                        tally["lowest_score"] = min(tally["lowest_score"], row["pattern_score"])
            result["screen"] = {"genuine_flagged": _rate(flagged_genuine, people), "attacks": caught}
            if flagged_genuine:
                defect("attack screen", f"{flagged_genuine} of {people} genuine pictures were flagged as attacks.")
            for name, tally in caught.items():
                if tally["caught"] < tally["trials"]:
                    defect("attack screen", f"{name}: caught {tally['caught']} of {tally['trials']}.")

        # the comparison itself
        asymmetric = not_self = 0
        checked = 0
        for person in range(min(people, 5)):
            a, b = vectors[(person, 0)], vectors[(person, 1)]
            forward, back = _score(modality, a, b), _score(modality, b, a)
            own = _score(modality, a, a)
            checked += 1
            asymmetric += abs(forward - back) > SYMMETRY_TOLERANCE
            not_self += own < SELF_SCORE_FLOOR
        result["comparison"] = {"checked": checked, "asymmetric": asymmetric, "below_self_floor": not_self}
        if not_self:
            defect("comparison", f"a capture scored below {SELF_SCORE_FLOOR} against itself "
                                 f"({not_self} of {checked}).")
    return modality, result, defects


def run(modality_names=None, people: int = 6, captures: int = 3, seed: str = "spoof", workers: int = 1) -> dict:
    """Generate synthetic people for each modality, try to fool its reader, and report."""
    names = _check(SPOOF_MODALITIES if modality_names is None else modality_names, people, captures)
    if not isinstance(seed, str) or not seed.strip():
        raise SpoofTrialError("seed must be a non-empty string.")
    if isinstance(workers, bool) or not isinstance(workers, int) or not 1 <= workers <= 64:
        raise SpoofTrialError("workers must be a whole number from 1 to 64.")
    jobs = [(m, people, captures, seed) for m in names]
    if workers == 1 or len(jobs) == 1:
        outcomes = [_try_modality(job) for job in jobs]
    else:
        import multiprocessing
        with multiprocessing.get_context("spawn").Pool(min(workers, len(jobs))) as pool:
            outcomes = pool.map(_try_modality, jobs)
    per_modality = {m: result for m, result, _d in outcomes}
    defects = [d for _m, _r, found in outcomes for d in found]
    trials = 0
    for result in per_modality.values():
        trials += result["genuine"]["trials"] + result["impostor"]["trials"]
        trials += len(result["replay"].get("steps", ())) + (0 if result["replay"].get("exempt") else 1)
        trials += result["morph"].get("trials", 0) + 1 + (1 if result["cross_modality"]["tried"] else 0)
        trials += sum(t["trials"] for t in result.get("screen", {}).get("attacks", {}).values())
        trials += result["comparison"]["checked"]
    return {"modalities": names, "people": people, "captures": captures, "seed": seed,
            "trials": trials, "per_modality": per_modality, "defects": defects}


def _pct(rate: dict) -> str:
    return f"{rate['errors']}/{rate['trials']} (<= {rate['upper_95']:.2%})"


def summary_lines(report: dict, limit: int = 50) -> list:
    """The report as printable lines, listing at most ``limit`` defects."""
    defects = report["defects"]
    lines = [f"spoof trials: {len(report['modalities'])} modalities, {report['people']} people x "
             f"{report['captures']} captures, {report['trials']} trials, seed {report['seed']!r}: "
             f"{len(defects)} defect(s)"]
    for name, r in report["per_modality"].items():
        replay = r["replay"]
        if replay.get("exempt"):
            weakest = "replay check exempt"
        else:
            passing = replay["smallest_alteration_that_passes"]
            weakest = f"an altered copy passes from: {passing}" if passing else "no altered copy passed"
        morph = r["morph"]
        morphs = (f"morphs over threshold {_pct(morph['accepted'])}" if morph["tried"] else "no morph trial")
        lines.append(f"  {name}: zero-effort false accepts {_pct(r['impostor']['accepted'])}; {morphs}; {weakest}")
    for d in defects[:limit]:
        lines.append(f"  DEFECT {d['modality']} ({d['trial']}): {d['problem']}")
    if len(defects) > limit:
        lines.append(f"  ... and {len(defects) - limit} more (see --report-json)")
    lines.append("synthetic people and synthetic attacks only: a pass is not a test of real hardware.")
    return lines
