"""
File: biometrics/engine/trait_history.py

Purpose
-------
Keep what the camera has seen of a person's look (biometrics/engine/appearance.py)
as a history on their profile, boil it down to what is usually true of them, say how
well a fresh look fits a profile, and learn from the profiles together what one
profile cannot tell.

Three jobs:

1. A HISTORY per profile, sealed like a template: every observation of every trait with
   its confidence and time, plus what a person has told the tool outright ("known": their
   weight, their height, a hair colour), plus the list of weight guesses made so far.
2. An AGGREGATE of the history: for each trait the value the observations agree on, how
   much of the weight of evidence agrees, how many observations, and -- for a number -- its
   spread. Recent observations count more for the traits that change (half-life
   HALF_LIFE_DAYS), so a person who dyed their hair is described by the new colour once
   it has been seen enough, without the old one being forgotten.
3. A MODEL across the profiles that have a known weight and height: a ridge regression of weight
   on measured height and face width, and the camera's own height bias (how far its readings
   run from the truth for the people whose height is known). Weight is the one thing a camera
   cannot see, so it is an estimate with an interval, whose basis says how it was made: from
   a population prior alone (no profile with a known weight yet), or from a model fitted on n
   profiles. The more profiles with a known weight, and the more observations of each, the
   narrower and better the estimate -- and the estimate history records how it moved.

Public interface:
- class TraitError(ValueError) -- Raised on a bad value, a damaged history or a failed seal.
- FORMAT, ATTACHMENT, MAX_OBSERVATIONS, MAX_GUESSES, HALF_LIFE_DAYS, MIN_LABELLED, WEIGHTS.
- new_doc() -> dict; load(record, master_key) -> dict; save(record, doc, master_key) -> record --
  the history as a sealed attachment named ATTACHMENT on the profile's record (nothing else about
  the record changes; photo_library does not list it).
- observe(doc, traits, clock=time.time) -> doc -- add one observation: ``traits`` is the
  ``"traits"`` of appearance.measure() (name -> reading).
- set_known(doc, **values) -> doc -- tell the tool weight_kg, height_cm or any categorical trait; None
  removes one.
- aggregate(doc, now=None) -> {trait: {"value", "support", "n", "confidence", "spread", "known"}}.
- compare(observed, aggregated) -> {"score", "used", "traits"} -- how well a fresh look fits one profile,
  0 to 1, or score None when fewer than two traits can be compared.
- rank(observed, aggregates) -> [(identity id, score)] best first, for the profiles that can be compared.
- labelled_sample(doc) -> {"height_cm", "face_width_ratio", "weight_kg", "measured_height_cm"} or None.
- fit_model(samples) -> model dict or None (fewer than MIN_LABELLED profiles with a weight).
- correct_height(measured_cm, model) -> cm; estimate_weight(features, model) -> {"kg", "sd", "low", "high",
  "basis", "n"} or None; record_guess(doc, estimate, clock) -> doc; guess_report(doc) -> dict or None.
- summary_lines(doc, model=None, now=None) -> the history as printable lines.

Design notes:

Not everything is compared. Eye colour, height and face width change slowly and count most
(WEIGHTS); hair colour, hair length, facial hair, glasses, earrings, a nose ring, freckles, nails and
ink change or come off and count little; a smile, teeth showing and teeth shade are moods or light and
count for nothing (teeth shade counts a little). No fit of traits can make two people the same person or
reject the person themselves: compare() is a description, shown beside a face, never a decision.

Weight is a guess and is labelled as one. With no labelled profile the estimate is a body-mass-index prior
(26.5, sd 5) times the height squared -- about 81 kg give or take 15 at 1.75 m -- which is a statement
about people in general, not about this person. With MIN_LABELLED or more profiles that have a known weight
and a measured height, a ridge regression on height and face width (standardised, ridge 1.0) replaces it, and the
leave-one-out error of that fit is the standard deviation given, so a model that fits badly says so. That sd is
widened for a person unlike the fitted ones (by the leverage of their height and face width) and the interval is
cut with Student's t for the degrees of freedom left (n - 3), not the normal 1.645: a regression fitted on a few
profiles is wrong about strangers by more than it is about the profiles it learned from. The same profiles give the
camera's height bias, so a camera that reads 3 cm tall for everybody is corrected for everybody. Repeating a guess for
one person cannot fix a model's bias, so the estimate is recomputed from the aggregated measurements, not averaged
over old guesses; the guesses are kept as a history of how it moved, and when a true weight is later entered
guess_report() says how far the guesses were out.

Only aggregates cross profiles: the model is fitted from numbers each profile reports (height, face width,
weight), never from another profile's pictures, and is rebuilt when asked rather than stored.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.appearance (VALUES, the trait lists),
biometrics.engine.attachments (sealing).
Standard library: json, math, time.
Imported by: biometrics/app.py (``traits`` commands), gui/widgets/live_view.py.
Covered by tests: biometrics/tests/test_trait_history.py.

Settings / parameters
---------------------
- FORMAT = "brisart-identity-tools/appearance-traits/v1"; ATTACHMENT = "appearance-traits.json".
- MAX_OBSERVATIONS = 120 (the oldest dropped), MAX_GUESSES = 60; a new guess is kept when the last is over
  GUESS_GAP_SECONDS (3600) old or differs by GUESS_STEP_KG (2) kg.
- HALF_LIFE_DAYS = 30 -- how fast an old observation of a changeable trait loses weight.
- MIN_LABELLED = 8 -- profiles with a known weight before the fitted model replaces the prior; HEIGHT_BIAS_MIN =
  5 profiles with a known height before the camera's height is corrected.
- PRIOR_BMI = 26.5, PRIOR_BMI_SD = 5.0; RIDGE = 1.0.
- WEIGHTS -- the weight of each trait in compare().

Edge cases
----------
- A profile with no history has an empty aggregate; load() gives a new document, it never raises for a missing
  attachment, and raises TraitError for one that will not open or is not this format.
- A value that is not one of appearance.VALUES, a number out of range, a boolean where a number goes, NaN or
  infinity is refused by observe() and set_known(); observe() drops readings of confidence under 0.1.
- The aggregate of a trait has ``known`` when the person gave a value: it is used in place of the observations
  (and for height the observations still describe the camera's bias).
- compare() uses only traits both sides have; it needs two.
- fit_model() needs the same height, face width and weight on each sample and at least MIN_LABELLED of them; a
  set whose heights are all equal (the model cannot tell height from the mean) is refused.
- estimate_weight() without a height gives None: there is nothing to base a guess on.

Known limitations
-----------------
- The regression was tested on drawn people whose weight was made a function of height and face width plus
  noise (KI-064): it shows the method recovers a relationship that exists, not that a face's width says anything
  about a real person's weight. Published work finds only a modest link between facial width and body mass; with
  few profiles the interval will be wide, and it should be read that way.
- Even widened, the stated 90 percent interval falls short when few profiles taught it (see KI-064 for the measured
  coverage); the fewer the profiles, the less to believe the interval's edges.
- The population prior is a single adult figure; it is wrong for children, athletes and anyone whose build is far
  from average, and says nothing about the sex, age or ethnicity of the person.
- Everything here describes people and stores it; it is sensitive (a weight is health information). It is sealed
  with the keyring like a template and is never used to refuse anyone.
- Observations are those the camera made; a person who told the tool a weight is trusted, and a wrong entry
  biases every estimate fitted on it.

Examples
--------
Call shapes only, not a runnable script: record, key and frame stand for values the caller supplies.

::

    from biometrics.engine import appearance, trait_history
    doc = trait_history.load(record, key)
    doc = trait_history.observe(doc, appearance.measure(frame, eyes)["traits"])
    record = trait_history.save(record, doc, key)
    fit = trait_history.fit_model(samples)
    print(trait_history.estimate_weight({"height_cm": 178.0, "face_width_ratio": 2.4}, fit))
"""

import json
import math
import time

from biometrics.engine import appearance, attachments

FORMAT = "brisart-identity-tools/appearance-traits/v1"
ATTACHMENT = "appearance-traits.json"
MAX_OBSERVATIONS = 120
MAX_GUESSES = 60
GUESS_GAP_SECONDS = 3600
GUESS_STEP_KG = 2.0
HALF_LIFE_DAYS = 30.0
MIN_LABELLED = 8
HEIGHT_BIAS_MIN = 5
PRIOR_BMI, PRIOR_BMI_SD = 26.5, 5.0
RIDGE = 1.0
MIN_CONFIDENCE = 0.1
NUMERIC = {"height_cm": (80.0, 260.0), "face_width_ratio": (1.0, 4.0)}
KNOWN_NUMBERS = {"weight_kg": (20.0, 400.0), "height_cm": (80.0, 260.0)}
WEIGHTS = {"eye_colour": 2.0, "height_cm": 2.0, "face_width_ratio": 1.0, "hair_colour": 1.0, "hair_length": 0.5,
           "facial_hair": 0.5, "glasses": 0.4, "earrings": 0.3, "nose_ring": 0.3, "skin_marks": 0.4,
           "nail_length": 0.15, "ink": 0.6, "teeth_shade": 0.3}
ORDERED = {"hair_length": appearance.HAIR_LENGTHS, "earrings": ("none", "one", "both"),
           "skin_marks": ("none", "few", "many"), "nail_length": appearance.NAIL_LENGTHS,
           "facial_hair": ("none", "moustache", "beard"), "teeth_shade": ("white", "natural", "yellowish")}
CLOSE = {   # pairs of colours that are near each other, and how near (0 to 1)
    "eye_colour": {("brown", "hazel"): 0.5, ("hazel", "green"): 0.5, ("blue", "gray"): 0.5, ("green", "gray"): 0.3,
                   ("blue", "green"): 0.3},
    "hair_colour": {("black", "dark_brown"): 0.6, ("dark_brown", "brown"): 0.6, ("brown", "blond"): 0.4,
                    ("brown", "red"): 0.4, ("blond", "red"): 0.3, ("gray", "white"): 0.6, ("black", "gray"): 0.3,
                    ("blond", "gray"): 0.3},
}
HEIGHT_FLOOR_CM, FACE_FLOOR = 2.0, 0.12


class TraitError(ValueError):
    """Raised on a bad value, a damaged history or a failed seal."""


# ------------------------------------------------------------------ values
def _number(value, low, high, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise TraitError(f"{name} must be a finite number.")
    if not low <= value <= high:
        raise TraitError(f"{name} must be between {low:g} and {high:g}; got {value:g}.")
    return float(value)


def _value(name, value):
    if name in NUMERIC:
        return round(_number(value, *NUMERIC[name], name), 3)
    if name in appearance.VALUES:
        if value not in appearance.VALUES[name]:
            raise TraitError(f"{name} must be one of {', '.join(appearance.VALUES[name])}; got {value!r}.")
        return value
    if name == "teeth_visible":
        if not isinstance(value, bool):
            raise TraitError("teeth_visible must be true or false.")
        return value
    raise TraitError(f"{name!r} is not a trait.")


# ------------------------------------------------------------------ the document
def new_doc() -> dict:
    return {"format": FORMAT, "observations": [], "known": {}, "weight_guesses": []}


def _check(doc) -> dict:
    if (not isinstance(doc, dict) or doc.get("format") != FORMAT or not isinstance(doc.get("observations"), list)
            or not isinstance(doc.get("known"), dict) or not isinstance(doc.get("weight_guesses"), list)):
        raise TraitError("this is not an appearance history.")
    return doc


def load(record: dict, master_key: bytes) -> dict:
    """The profile's history (a new one when it has none)."""
    if ATTACHMENT not in (record.get("attachments") or {}):
        return new_doc()
    try:
        raw = attachments.extract_attachment_bytes(record, ATTACHMENT, master_key)
        return _check(json.loads(raw.decode("utf-8")))
    except attachments.AttachmentError as exc:
        raise TraitError(str(exc)) from exc
    except (ValueError, UnicodeDecodeError) as exc:
        raise TraitError(f"the appearance history is damaged: {exc}") from exc


def save(record: dict, doc: dict, master_key: bytes) -> dict:
    """The record with the history sealed onto it (a new record; the input is not changed)."""
    _check(doc)
    data = json.dumps(doc, separators=(",", ":"), sort_keys=True).encode("utf-8")
    try:
        return attachments.attach_bytes(record, ATTACHMENT, data, master_key)
    except attachments.AttachmentError as exc:
        raise TraitError(str(exc)) from exc


def observe(doc: dict, traits: dict, clock=time.time) -> dict:
    """``doc`` with one more observation: the readings of ``traits`` that are valid and confident enough."""
    _check(doc)
    values, confidences = {}, {}
    for name, reading in traits.items():
        if not isinstance(reading, dict) or "value" not in reading:
            raise TraitError(f"the reading for {name!r} has no value.")
        confidence = reading.get("confidence", 0.0)
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not math.isfinite(confidence):
            raise TraitError(f"the confidence for {name!r} must be a finite number.")
        value = _value(name, reading["value"])
        if confidence >= MIN_CONFIDENCE:
            values[name], confidences[name] = value, round(min(1.0, float(confidence)), 3)
            if name == "height_cm" and isinstance((reading.get("detail") or {}).get("sd"), (int, float)):
                values["height_sd"] = round(float(reading["detail"]["sd"]), 2)
    if not values:
        return doc
    updated = dict(doc)
    updated["observations"] = (list(doc["observations"]) + [{"t": int(clock()), "v": values, "c": confidences}]
                               )[-MAX_OBSERVATIONS:]
    return updated


def set_known(doc: dict, **values) -> dict:
    """``doc`` with what the person said: weight_kg, height_cm, or any categorical trait; None removes one."""
    _check(doc)
    known = dict(doc["known"])
    for name, value in values.items():
        if value is None:
            known.pop(name, None)
        elif name in KNOWN_NUMBERS:
            known[name] = round(_number(value, *KNOWN_NUMBERS[name], name), 2)
        elif name in appearance.VALUES:
            known[name] = _value(name, value)
        else:
            raise TraitError(f"{name!r} is not something a profile can be told.")
    updated = dict(doc)
    updated["known"] = known
    return updated


# ------------------------------------------------------------------ aggregating
def _recency(age_seconds: float, changeable: bool) -> float:
    return 0.5 ** (max(0.0, age_seconds) / (HALF_LIFE_DAYS * 86400.0)) if changeable else 1.0


def _weighted_median(pairs):
    ordered = sorted(pairs)
    total = sum(w for _v, w in ordered)
    running = 0.0
    for value, weight in ordered:
        running += weight
        if running >= total / 2.0:
            return value
    return ordered[-1][0]


def aggregate(doc: dict, now=None) -> dict:
    """{trait: {"value", "support", "n", "confidence", "spread", "known"}} for every trait with an observation
    or a known value. support is the share of the evidence that agrees with ``value``; spread is a number's
    robust spread (0 for a category)."""
    _check(doc)
    now = time.time() if now is None else now
    out, by_trait = {}, {}
    for obs in doc["observations"]:
        age = now - obs.get("t", now)
        for name, value in (obs.get("v") or {}).items():
            if name == "height_sd":
                continue
            confidence = (obs.get("c") or {}).get(name, 0.5)
            weight = confidence * _recency(age, name in appearance.CHANGEABLE)
            by_trait.setdefault(name, []).append((value, weight, confidence, (obs.get("v") or {}).get("height_sd")))
    for name, rows in by_trait.items():
        total = sum(w for _v, w, _c, _s in rows) or 1e-9
        mean_conf = sum(c for _v, _w, c, _s in rows) / len(rows)
        if name in NUMERIC:
            numbers = [(float(v), w) for v, w, _c, _s in rows]
            median = _weighted_median(numbers)
            mad = _weighted_median([(abs(v - median), w) for v, w in numbers]) * 1.4826
            out[name] = {"value": round(median, 3), "support": 1.0, "n": len(rows),
                         "confidence": round(mean_conf * min(1.0, len(rows) / 5.0), 3), "spread": round(mad, 3)}
        else:
            votes = {}
            for v, w, _c, _s in rows:
                votes[v] = votes.get(v, 0.0) + w
            winner = max(votes, key=votes.get)
            support = votes[winner] / total
            out[name] = {"value": winner, "support": round(support, 3), "n": len(rows),
                         "confidence": round(mean_conf * support * min(1.0, len(rows) / 5.0), 3), "spread": 0.0}
    for name, value in doc["known"].items():
        if name in NUMERIC or name in appearance.VALUES:
            measured = out.get(name)
            out[name] = {"value": value, "support": 1.0, "n": (measured or {}).get("n", 0), "confidence": 1.0,
                         "spread": 0.0, "known": True, "measured": (measured or {}).get("value")}
    return out


# ------------------------------------------------------------------ comparing
def _similar(name, a, b) -> float:
    if a == b:
        return 1.0
    if name in ORDERED:
        order = ORDERED[name]
        if a in order and b in order:
            gap = abs(order.index(a) - order.index(b))
            return {1: 0.5, 2: 0.1}.get(gap, 0.0)
    pair = CLOSE.get(name, {})
    return pair.get((a, b), pair.get((b, a), 0.0))


def compare(observed: dict, aggregated: dict) -> dict:
    """How well a fresh look (``observed``: name -> reading) fits one profile's aggregate, 0 to 1."""
    parts, used = {}, 0
    total = weighted = 0.0
    for name, weight in WEIGHTS.items():
        here, there = observed.get(name), aggregated.get(name)
        if here is None or there is None:
            continue
        confidence = min(float(here.get("confidence", 0.5)), float(there.get("confidence", 0.5)))
        if name in NUMERIC:
            sd_here = float(((here.get("detail") or {}).get("sd")) or 0.0)
            floor = HEIGHT_FLOOR_CM if name == "height_cm" else FACE_FLOOR
            sigma = math.sqrt(float(there.get("spread", 0.0)) ** 2 + sd_here ** 2 + floor ** 2)
            similarity = math.exp(-0.5 * ((float(here["value"]) - float(there["value"])) / sigma) ** 2)
        else:
            similarity = _similar(name, here["value"], there["value"])
        share = weight * max(0.05, confidence)
        parts[name] = {"similarity": round(similarity, 3), "weight": round(share, 3)}
        total += share
        weighted += share * similarity
        used += 1
    if used < 2 or total <= 0:
        return {"score": None, "used": used, "traits": parts}
    return {"score": round(weighted / total, 4), "used": used, "traits": parts}


def rank(observed: dict, aggregates: dict) -> list:
    """[(identity id, score)] best first for the profiles ``aggregates`` (id -> aggregate) that can be compared."""
    scored = []
    for identity_id, aggregated in aggregates.items():
        result = compare(observed, aggregated)
        if result["score"] is not None:
            scored.append((identity_id, result["score"]))
    return sorted(scored, key=lambda item: item[1], reverse=True)


# ------------------------------------------------------------------ learning across profiles
def labelled_sample(doc: dict, now=None):
    """The numbers this profile offers the cross-profile model, or None when it has no known weight."""
    agg = aggregate(doc, now)
    weight = doc["known"].get("weight_kg")
    if weight is None:
        return None
    height = agg.get("height_cm")
    width = agg.get("face_width_ratio")
    measured = (height or {}).get("measured") if (height or {}).get("known") else (height or {}).get("value")
    return {"weight_kg": float(weight), "height_cm": float(height["value"]) if height else None,
            "known_height_cm": doc["known"].get("height_cm"), "measured_height_cm": measured,
            "face_width_ratio": float(width["value"]) if width else None}


def _solve(matrix, vector):
    n = len(vector)
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-12:
            raise TraitError("the samples cannot be told apart (all alike).")
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(n):
            if r != col:
                factor = a[r][col] / a[col][col]
                for c in range(col, n + 1):
                    a[r][c] -= factor * a[col][c]
    return [a[i][n] / a[i][i] for i in range(n)]


def _inverse(matrix):
    n = len(matrix)
    return [_solve(matrix, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]


def _t95(df: int) -> float:
    """The 95th percentile of Student's t with ``df`` degrees of freedom (the reach of a 90 percent two-sided
    interval), by the Cornish-Fisher expansion about 1.645: 2.01 at 5, 1.83 at 9, 1.73 at 20, 1.68 at 40."""
    z = 1.6449
    df = max(3, int(df))
    return z + (z ** 3 + z) / (4.0 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96.0 * df ** 2)


def fit_model(samples, min_labelled=MIN_LABELLED):
    """A model from profiles that report a weight, a height and a face width (``samples``: labelled_sample()
    dicts), or None when there are fewer than ``min_labelled`` usable ones. Also carries the camera's height bias
    from the profiles whose true and measured heights are both known."""
    usable = [s for s in samples if s and s.get("weight_kg") is not None and s.get("height_cm") is not None
              and s.get("face_width_ratio") is not None]
    model = {"n": len(usable), "features": ["height_cm", "face_width_ratio"], "height_bias_cm": 0.0, "height_bias_n": 0}
    errors = [s["measured_height_cm"] - s["known_height_cm"] for s in samples
              if s and s.get("known_height_cm") is not None and s.get("measured_height_cm") is not None]
    if len(errors) >= HEIGHT_BIAS_MIN:
        model["height_bias_cm"] = round(sorted(errors)[len(errors) // 2], 2)
        model["height_bias_n"] = len(errors)
    if len(usable) < min_labelled:
        return model if model["height_bias_n"] else None
    names = model["features"]
    x = [[s[n] for n in names] for s in usable]
    y = [s["weight_kg"] for s in usable]
    n, p = len(usable), len(names)
    mean = [sum(row[j] for row in x) / n for j in range(p)]
    scale = [math.sqrt(sum((row[j] - mean[j]) ** 2 for row in x) / n) for j in range(p)]
    if min(scale) < 1e-9:
        raise TraitError("all the heights (or all the face widths) are equal; the model cannot be fitted.")
    z = [[(row[j] - mean[j]) / scale[j] for j in range(p)] for row in x]
    y_mean = sum(y) / n
    yc = [v - y_mean for v in y]
    gram = [[sum(z[i][a] * z[i][b] for i in range(n)) + (RIDGE if a == b else 0.0) for b in range(p)] for a in range(p)]
    coef = _solve(gram, [sum(z[i][a] * yc[i] for i in range(n)) for a in range(p)])
    inverse = _inverse(gram)
    loo = []
    for i in range(n):
        fitted = sum(coef[j] * z[i][j] for j in range(p))
        leverage = sum(z[i][a] * sum(inverse[a][b] * z[i][b] for b in range(p)) for a in range(p))
        loo.append((yc[i] - fitted) / max(1e-6, 1.0 - leverage))
    model.update({"mean": mean, "scale": scale, "coef": coef, "intercept": y_mean, "inverse": inverse, "df": n - p - 1,
                  "loo_sd": math.sqrt(sum(e * e for e in loo) / n), "loo_mae": sum(abs(e) for e in loo) / n})
    return model


def correct_height(measured_cm: float, model) -> float:
    """``measured_cm`` with the camera's typical error taken off (when enough profiles know their height)."""
    return measured_cm - (model or {}).get("height_bias_cm", 0.0)


def estimate_weight(features: dict, model):
    """{"kg", "sd", "low", "high", "basis", "n"}: a guess at the weight from the height (and face width) seen, with a
    90 percent interval; None when there is no height."""
    height = features.get("height_cm")
    if height is None:
        return None
    metres = float(height) / 100.0
    if model and "coef" in model and features.get("face_width_ratio") is not None:
        z = [(float(features[name]) - model["mean"][j]) / model["scale"][j]
             for j, name in enumerate(model["features"])]
        kg = model["intercept"] + sum(c * v for c, v in zip(model["coef"], z))
        p = len(z)
        own = sum(z[a] * sum(model["inverse"][a][b] * z[b] for b in range(p)) for a in range(p))   # how unlike the fitted ones
        sd = max(model["loo_sd"], 3.0) * math.sqrt(1.0 + own)
        reach = _t95(model["df"])
        basis = f"fitted on {model['n']} profiles with a known weight (leave-one-out error {model['loo_mae']:.1f} kg)"
        n = model["n"]
    else:
        kg, sd, reach = PRIOR_BMI * metres ** 2, PRIOR_BMI_SD * metres ** 2, 1.645
        basis, n = "population guess from the height alone (no fitted model yet)", 0
    return {"kg": round(kg, 1), "sd": round(sd, 1), "low": round(kg - reach * sd, 1), "high": round(kg + reach * sd, 1),
            "basis": basis, "n": n}


def record_guess(doc: dict, estimate, clock=time.time) -> dict:
    """``doc`` with ``estimate`` appended to the guess history, when it differs from the last or the last is old."""
    _check(doc)
    if estimate is None:
        return doc
    guesses = list(doc["weight_guesses"])
    now = int(clock())
    if guesses and now - guesses[-1]["t"] < GUESS_GAP_SECONDS and abs(guesses[-1]["kg"] - estimate["kg"]) < GUESS_STEP_KG:
        return doc
    guesses.append({"t": now, "kg": estimate["kg"], "sd": estimate["sd"], "basis": estimate["basis"]})
    updated = dict(doc)
    updated["weight_guesses"] = guesses[-MAX_GUESSES:]
    return updated


def guess_report(doc: dict):
    """How the guesses compare with the true weight, when the person has told the tool one; else None."""
    _check(doc)
    known = doc["known"].get("weight_kg")
    if known is None or not doc["weight_guesses"]:
        return None
    errors = [g["kg"] - known for g in doc["weight_guesses"]]
    return {"known_kg": known, "guesses": len(errors), "latest_error_kg": round(errors[-1], 1),
            "mean_abs_error_kg": round(sum(abs(e) for e in errors) / len(errors), 1),
            "inside_interval": sum(1 for g in doc["weight_guesses"] if abs(g["kg"] - known) <= 1.645 * g["sd"]),
            "best_error_kg": round(min(errors, key=abs), 1)}


def summary_lines(doc: dict, model=None, now=None) -> list:
    """The history as printable lines: each trait with what it is, how sure, and how many times seen."""
    agg = aggregate(doc, now)
    lines = [f"{len(doc['observations'])} observation(s)"]
    for name in appearance.TRAITS:
        if name in agg:
            row = agg[name]
            if row.get("known"):
                extra = f" (told; camera read {row['measured']})" if row.get("measured") is not None else " (told)"
                lines.append(f"  {name}: {row['value']}{extra}")
            elif name in NUMERIC:
                lines.append(f"  {name}: {row['value']} +/- {row['spread']} ({row['n']} seen)")
            else:
                lines.append(f"  {name}: {str(row['value']).replace('_', ' ')} "
                             f"({row['support'] * 100:.0f}% of {row['n']} seen, confidence {row['confidence']:.2f})")
    if doc["known"].get("weight_kg") is not None:
        lines.append(f"  weight: {doc['known']['weight_kg']} kg (told)")
    height = agg.get("height_cm")
    if height:
        features = {"height_cm": correct_height(float(height["value"]), model) if not height.get("known")
                    else float(height["value"]), "face_width_ratio": (agg.get("face_width_ratio") or {}).get("value")}
        guess = estimate_weight(features, model)
        if guess and doc["known"].get("weight_kg") is None:
            lines.append(f"  weight guess: about {guess['kg']} kg (90% between {guess['low']} and {guess['high']}); {guess['basis']}")
    if doc["weight_guesses"]:
        last = doc["weight_guesses"][-1]
        lines.append(f"  {len(doc['weight_guesses'])} weight guess(es) kept; the latest {last['kg']} kg")
    report = guess_report(doc)
    if report:
        lines.append(f"  against the told weight: latest guess {report['latest_error_kg']:+} kg, mean error "
                     f"{report['mean_abs_error_kg']} kg, {report['inside_interval']} of {report['guesses']} inside the interval")
    return lines
