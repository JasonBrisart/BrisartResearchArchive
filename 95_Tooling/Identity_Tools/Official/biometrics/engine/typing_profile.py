"""
File: biometrics/engine/typing_profile.py

Purpose
-------
Recognise a person by HOW they type, whatever they type. The fixed-phrase
keystroke reader (biometrics/features/keystroke_features.py) needs the same
words every time; this one learns from free text, a few hundred keystrokes at a
time, and gets surer the longer someone types. A profile keeps running
statistics -- never the text, never the order of keys -- of how long each key is
held, how long it takes to get from one key to the next (for the commonest
letter pairs, and for every pair of fingers on a QWERTY keyboard), how fast and
how steadily a person types and how often they correct. A new stretch of typing
is compared with every profile's statistics and the evidence adds up across
stretches, so leaving a typing window open while working builds a confident
answer to "whose typing is this?".

Brisart Research Archive code with no outside library. Timing is the only thing
read: a key's name is used to choose which statistic a time belongs to and is not
kept. Nothing here listens to the keyboard; a caller feeds it events (the typing
window feeds it from its own window only).

Public interface:
- class TypingError(ValueError) -- Raised on a bad event, a damaged profile or a failed seal.
- FORMAT, ATTACHMENT, MIN_KEYS, IDENTIFY_KEYS, BATCH_KEYS, LEARN_BATCH, LEARN_FLOOR, RECENT_STRETCHES, CHANGE_CONFIDENCE -- The format and limits.
- normalise(key) -> str -- A key's name as kept ("a", "space", "backspace", "shift", ...).
- parse_csv(text) -> (events, problems) -- ``key,down_ms,up_ms`` lines (a header line, blank lines
  and ``#`` comments are skipped) as ``[(key, down_ms, up_ms)]``; limited to MAX_EVENTS.
- summarise(events) -> {"features": {name: [n, mean, m2]}, "keys": int} -- one stretch of typing as
  running statistics (times are natural logs of milliseconds).
- new_doc() -> dict; load(record, master_key); save(record, doc, master_key) -- a profile, sealed
  as the attachment ATTACHMENT on a record (nothing else of the record changes).
- learn(doc, summary, clock=time.time) -> doc -- add a stretch of typing to a profile.
- compare(summary, doc) -> {"ll", "z", "used", "features"} -- how a stretch fits one profile.
- identify(summary, docs) -> {"posterior", "best", "status", "z", "used", "ll"} -- which profile a stretch
  fits, among ``docs`` ({identity id: profile}).
- class Evidence(decay=DECAY) -- add(ll) / posterior() / reset(): the log-likelihoods of successive stretches
  accumulate, recent ones counting more.
- class Session(docs, mode, target) -- the live use: feed() key events, status() says what is known.
- summary_lines(doc) -> printable lines.

Design notes:

Times are modelled in logs: a key's hold and the gap between keys are log-normal, so the log has one spread
however fast the person is. A profile's statistic for each feature is its running count, mean and sum of squared
deviations (Welford; two are merged by Chan's formula, and a feature with more than MAX_N values is scaled back so a
profile keeps adapting to how the person types now).

A stretch is compared feature by feature. For a feature the profile knows well (at least MIN_PROFILE_N values) and the
stretch has at least two values of, the stretch's mean is expected to lie within the profile's spread scaled by
sqrt(1 / n_stretch + 1 / n_profile) plus a floor for the drift of a person's speed from one sitting to the next, which
more typing in one sitting does not average away: z is how many such spreads it is away, and the
log-likelihood is -z^2 / 2 - ln(spread). The features are not independent (a fast typist is fast on every pair), so their
sum is multiplied by TEMPER before it becomes a probability; without it the answer would be far too sure.

Comparing profiles uses only the features every profile and the stretch have in common (else one profile would look
better for having been compared on easy ones). "Unknown" means even the best profile is a poor fit: its mean |z| is over
Z_UNKNOWN.

Evidence accumulates: each stretch of BATCH_KEYS keystrokes adds its tempered log-likelihoods to a running total that
is multiplied by DECAY first, so typing from a minute ago counts more than typing from an hour ago, and a change of
typist is noticed within a few stretches.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.attachments (sealing).
Standard library: json, math, time.
Imported by: gui/widgets/typing_window.py, biometrics/app.py (``typing`` commands).
Covered by tests: biometrics/tests/test_typing_profile.py.

Settings / parameters
---------------------
- FORMAT = "brisart-identity-tools/typing-profile/v1"; ATTACHMENT = "typing-profile.json".
- MIN_KEYS = 60 -- fewest keystrokes in a stretch that is compared; IDENTIFY_KEYS = 300 -- keystrokes before an answer
  is given; BATCH_KEYS = 100 -- keystrokes per stretch when identifying; LEARN_BATCH = 60 -- per stretch when learning (so little is left
  over when the window is paused); LEARN_FLOOR = 10 -- fewest leftover keystrokes a flush will learn (learning merges running statistics, which is
  sound for any number; only comparing needs MIN_KEYS).
- RECENT_STRETCHES = 3, CHANGE_CONFIDENCE = 0.99 -- when the last three stretches, judged alone, name a different profile with at least this
  probability, the accumulated evidence is replaced by theirs (a change of typist).
- MAX_HOLD_MS = 1500, MAX_GAP_MS = 1500 (a longer gap is a pause, not a key-to-key time), MIN_GAP_MS = 15;
  MAX_EVENTS = 20000, MAX_FILE_BYTES = 1 MiB.
- MAX_N = 2500 values per feature; MIN_PROFILE_N = 6.
- FLOOR = 0.07 (log units: about 7 percent) added to every spread, however much was typed, for the drift in a person's speed from one
  sitting to the next; TEMPER = 0.30; DECAY = 0.985;
  Z_UNKNOWN = 1.0 (the mean |z| beyond which even the best profile is a poor fit: genuine typists sit near 0.7 and rarely
  pass 0.95; strangers near 1.1 to 1.3); Z_RECENT = 3 (a Session judges "unknown" on the mean of its last three stretches);
  Z_PROBABLY = 0.85 (an answer is "probably" only when the recent fit is this tight as well: the posterior is relative to the
  profiles there are, so it grows with typing even for a stranger, and only the absolute fit can say the typist is not among them);
  CONFIDENT = 0.90 (the posterior at which an answer is "probably").
- TOP_DIGRAPHS -- the forty commonest English letter pairs that get a statistic of their own; FINGERS -- the QWERTY finger
  of each key; WEIGHTS -- the weight of each kind of feature (hold 1, letter pair 1, finger pair 0.5, overall 2).

Edge cases
----------
- A hold over MAX_HOLD_MS (a key left down) or under 1 ms is dropped; a gap over MAX_GAP_MS is a pause and gives no
  key-to-key time; auto-repeat (a key held down repeating) is the caller's to ignore and is also dropped here when the same
  key goes down again before it came up.
- A stretch with fewer than MIN_KEYS keystrokes is not compared (status "collecting"); fewer than LEARN_FLOOR are not learned.
- A profile that first appears in the evidence after some stretches starts level with the others' average, not at nothing; a change of typist is
  followed in 200 to 300 keys (on simulated typists) instead of not at all.
- A profile with too little of a feature (under MIN_PROFILE_N) is not judged on it; with fewer than MIN_SHARED features in
  common the answer is "not enough yet".
- A profile that has not typed enough (under IDENTIFY_KEYS keystrokes learned) is not offered as an answer.
- Keys outside the tracked sets (digits, punctuation, arrows) still count as keystrokes and feed the overall statistics.
- Damaged or foreign attachments raise TypingError; a record with no typing profile gives a new one.

Known limitations
-----------------
- Tested on SIMULATED typists only (KI-068): their timing habits were drawn from one random family, so the accuracy curve
  says the method works on such typists, not how it does on people, keyboards, fatigue, a different posture or a laptop
  against a desktop keyboard.
- Free-text typing dynamics needs hundreds of keystrokes to separate people and thousands to do it confidently; a short
  burst can only say "collecting".
- A person who types differently on a different keyboard, with an injured hand, or after a few drinks may look like
  someone else or like no one.
- The key-to-key times use the key's own name, so the statistics are per keyboard layout: a profile learned on QWERTY does
  not carry over to AZERTY.
- It can be copied by a program that replays the timings; this is a weak, soft signal, not a lock.
- Aggregates of many letter-pair timings say something about which pairs a person types (their language) though not what
  they typed; they are sealed with the keyring like a template.

Examples
--------
Call shapes only, not a runnable script: record and key stand for values the caller supplies.

::

    from biometrics.engine import typing_profile
    doc = typing_profile.load(record, key)
    doc = typing_profile.learn(doc, typing_profile.summarise(events))
    record = typing_profile.save(record, doc, key)
    answer = typing_profile.identify(typing_profile.summarise(new_events), {"ana": doc})
"""

import json
import math
import time

from biometrics.engine import attachments

FORMAT = "brisart-identity-tools/typing-profile/v1"
ATTACHMENT = "typing-profile.json"
MIN_KEYS, IDENTIFY_KEYS, BATCH_KEYS, LEARN_BATCH, LEARN_FLOOR = 60, 300, 100, 60, 10
RECENT_STRETCHES, CHANGE_CONFIDENCE = 3, 0.99
MAX_HOLD_MS, MAX_GAP_MS, MIN_GAP_MS = 1500.0, 1500.0, 15.0
MAX_EVENTS, MAX_FILE_BYTES = 20000, 1024 * 1024
MAX_N, MIN_PROFILE_N, MIN_SHARED = 2500, 6, 8
FLOOR, TEMPER, DECAY = 0.07, 0.30, 0.985
Z_UNKNOWN, Z_PROBABLY, CONFIDENT, Z_RECENT = 1.0, 0.85, 0.90, 3

TOP_DIGRAPHS = ("th", "he", "in", "er", "an", "re", "on", "at", "en", "nd", "ti", "es", "or", "te", "of", "ed", "is", "it",
                "al", "ar", "st", "to", "nt", "ng", "se", "ha", "as", "ou", "io", "le", "ve", "co", "me", "de", "hi", "ri",
                "ro", "ic", "ne", "ea")
HOLD_KEYS = tuple("abcdefghijklmnopqrstuvwxyz") + ("space", "backspace", "enter")
FINGERS = {}
for _finger, _keys in (("L4", "qaz1`"), ("L3", "wsx2"), ("L2", "edc3"), ("L1", "rfvtgb45"), ("R1", "yhnujm67"),
                       ("R2", "ik,8"), ("R3", "ol.9"), ("R4", "p;/0-=[]'"), ("T", " ")):
    for _key in _keys:
        FINGERS[_key] = _finger
FINGERS["space"] = "T"
WEIGHTS = {"h": 1.0, "f": 1.0, "c": 0.5, "g": 2.0}
_ALIASES = {"return": "enter", "kp_enter": "enter", "bksp": "backspace", "delete": "delete", "escape": "escape",
            "shift_l": "shift", "shift_r": "shift", "control_l": "control", "control_r": "control", "alt_l": "alt",
            "alt_r": "alt", "caps_lock": "caps", "tab": "tab", "period": ".", "comma": ",", "semicolon": ";",
            "slash": "/", "minus": "-", "equal": "=", "apostrophe": "'", "bracketleft": "[", "bracketright": "]",
            "grave": "`", " ": "space"}
_MODIFIERS = {"shift", "control", "alt", "caps", "super", "meta"}


class TypingError(ValueError):
    """Raised on a bad event, a damaged profile or a failed seal."""


# ------------------------------------------------------------------ events
def normalise(key) -> str:
    """A key's name as it is kept: letters lower case, Tk and browser names mapped ("Return" -> "enter")."""
    if not isinstance(key, str) or not key.strip() and key != " ":
        raise TypingError("a key needs a name.")
    name = key if key == " " else key.strip()
    lower = name.lower()
    return _ALIASES.get(lower, lower)


def parse_csv(text: str):
    """([(key, down_ms, up_ms)], [problem]): the events of a ``key,down_ms,up_ms`` file. A header line, blank lines and lines
    starting with ``#`` are skipped; a line that cannot be read is reported and skipped; at most MAX_EVENTS events are read."""
    if not isinstance(text, str):
        raise TypingError("the typing file must be text.")
    if len(text.encode("utf-8", "ignore")) > MAX_FILE_BYTES:
        raise TypingError(f"the typing file is larger than {MAX_FILE_BYTES} bytes.")
    events, problems = [], []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip("\r\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.rsplit(",", 2) if line.count(",") >= 2 else line.split(",")
        if len(parts) != 3:
            problems.append(f"line {number}: expected key,down_ms,up_ms")
            continue
        key, down, up = parts
        try:
            down_ms, up_ms = float(down), float(up)
        except ValueError:
            if number == 1 or not events and "down" in down.lower():
                continue                                          # a header
            problems.append(f"line {number}: the times are not numbers")
            continue
        if not (math.isfinite(down_ms) and math.isfinite(up_ms)) or up_ms < down_ms:
            problems.append(f"line {number}: the key goes up before it goes down")
            continue
        try:
            events.append((normalise(key if key.strip() else " "), down_ms, up_ms))
        except TypingError:
            problems.append(f"line {number}: no key name")
            continue
        if len(events) >= MAX_EVENTS:
            problems.append(f"only the first {MAX_EVENTS} events were read")
            break
    return events, problems


def _clean(events):
    """Events as (key, down, up) sorted by time, with unusable ones dropped (a key left down, a repeat)."""
    kept, last_up = [], {}
    for event in sorted(events, key=lambda e: e[1]):
        try:
            key, down, up = event
            key = normalise(key)
            down, up = float(down), float(up)
        except (TypeError, ValueError):
            raise TypingError(f"an event must be (key, down_ms, up_ms); got {event!r}.") from None
        if not (math.isfinite(down) and math.isfinite(up)):
            raise TypingError("event times must be finite numbers.")
        hold = up - down
        if hold < 1.0 or hold > MAX_HOLD_MS:
            continue
        if key in last_up and down < last_up[key]:
            continue                                              # the same key went down again before it came up: a repeat
        last_up[key] = up
        kept.append((key, down, up))
    return kept


# ------------------------------------------------------------------ summarising
def _stat(values):
    n = len(values)
    if not n:
        return None
    mean = sum(values) / n
    return [n, mean, sum((v - mean) ** 2 for v in values)]


def summarise(events) -> dict:
    """One stretch of typing as running statistics: {"features": {name: [n, mean, m2]}, "keys": keystrokes}.
    Feature names: ``h:<key>`` hold of a key, ``f:<ab>`` key-to-key time of a common letter pair, ``c:<Fa><Fb>`` of a pair of
    fingers, ``g:hold`` and ``g:flight`` overall, ``g:back`` the share of keystrokes that were backspace."""
    kept = _clean(events)
    printing = [e for e in kept if e[0] not in _MODIFIERS]
    lists = {}
    holds = []
    for key, down, up in printing:
        value = math.log(up - down)
        holds.append(value)
        if key in HOLD_KEYS:
            lists.setdefault("h:" + key, []).append(value)
    flights = []
    for (a, ad, _au), (b, bd, _bu) in zip(printing, printing[1:]):
        gap = bd - ad
        if not MIN_GAP_MS <= gap <= MAX_GAP_MS:
            continue
        value = math.log(gap)
        flights.append(value)
        if len(a) == 1 and len(b) == 1 and a + b in TOP_DIGRAPHS:
            lists.setdefault("f:" + a + b, []).append(value)
        fa, fb = FINGERS.get(a), FINGERS.get(b)
        if fa and fb:
            lists.setdefault("c:" + fa + fb, []).append(value)
    features = {name: _stat(values) for name, values in lists.items()}
    for name, values in (("g:hold", holds), ("g:flight", flights)):
        if values:
            features[name] = _stat(values)
    keys = len(printing)
    if keys:
        back = sum(1 for e in printing if e[0] == "backspace") / float(keys)
        features["g:back"] = [keys, back, keys * back * (1 - back)]
    return {"features": {k: v for k, v in features.items() if v}, "keys": keys}


# ------------------------------------------------------------------ the profile
def new_doc() -> dict:
    return {"format": FORMAT, "features": {}, "keys": 0, "stretches": 0, "updated": 0}


def _check(doc) -> dict:
    if (not isinstance(doc, dict) or doc.get("format") != FORMAT or not isinstance(doc.get("features"), dict)
            or isinstance(doc.get("keys"), bool) or not isinstance(doc.get("keys"), int)):
        raise TypingError("this is not a typing profile.")
    for name, stat in doc["features"].items():
        if (not isinstance(stat, list) or len(stat) != 3 or not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                                                                   and math.isfinite(v) for v in stat) or stat[0] < 0 or stat[2] < 0):
            raise TypingError(f"the statistic for {name!r} is damaged.")
    return doc


def load(record: dict, master_key: bytes) -> dict:
    """The profile on a record (a new one when it has none)."""
    if ATTACHMENT not in (record.get("attachments") or {}):
        return new_doc()
    try:
        raw = attachments.extract_attachment_bytes(record, ATTACHMENT, master_key)
        return _check(json.loads(raw.decode("utf-8")))
    except attachments.AttachmentError as exc:
        raise TypingError(str(exc)) from exc
    except (ValueError, UnicodeDecodeError) as exc:
        raise TypingError(f"the typing profile is damaged: {exc}") from exc


def save(record: dict, doc: dict, master_key: bytes) -> dict:
    """The record with the profile sealed onto it (a new record; the input is not changed)."""
    _check(doc)
    data = json.dumps(doc, separators=(",", ":"), sort_keys=True).encode("utf-8")
    try:
        return attachments.attach_bytes(record, ATTACHMENT, data, master_key)
    except attachments.AttachmentError as exc:
        raise TypingError(str(exc)) from exc


def _merge(old, new):
    n1, m1, s1 = old
    n2, m2, s2 = new
    n = n1 + n2
    delta = m2 - m1
    merged = [n, m1 + delta * n2 / n, s1 + s2 + delta * delta * n1 * n2 / n]
    if merged[0] > MAX_N:                                        # keep adapting to how the person types now
        scale = MAX_N / merged[0]
        merged = [MAX_N, merged[1], merged[2] * scale]
    return merged


def learn(doc: dict, summary: dict, clock=time.time) -> dict:
    """``doc`` with a stretch of typing added to it (a new profile; the input is not changed)."""
    _check(doc)
    features = {name: list(stat) for name, stat in doc["features"].items()}
    for name, stat in summary["features"].items():
        features[name] = _merge(features[name], stat) if name in features else list(stat)
    return {"format": FORMAT, "features": features, "keys": doc["keys"] + int(summary["keys"]),
            "stretches": doc.get("stretches", 0) + 1, "updated": int(clock())}


# ------------------------------------------------------------------ comparing
def _kind(name):
    return name.split(":", 1)[0]


def compare(summary: dict, doc: dict, only=None) -> dict:
    """How a stretch fits one profile: {"ll", "z", "used", "features"}: the summed log-likelihood (untempered) over the
    features both know (``only``, a set of names, limits it), the weighted mean |z| and how many features were used."""
    _check(doc)
    ll = zsum = weight = 0.0
    used = {}
    for name, (nb, mb, m2b) in summary["features"].items():
        if only is not None and name not in only:
            continue
        stat = doc["features"].get(name)
        if stat is None or nb < 2 or stat[0] < MIN_PROFILE_N:
            continue
        npf, mp, m2p = stat
        if name == "g:back":
            spread = max(math.sqrt(max(mp * (1 - mp), 1e-4)), 0.02)
        else:
            spread = math.sqrt(max(m2p / (npf - 1), 0.0))
        var = spread * spread * (1.0 / nb + 1.0 / npf) + FLOOR * FLOOR
        z = (mb - mp) / math.sqrt(var)
        w = WEIGHTS[_kind(name)]
        ll += w * (-0.5 * z * z - 0.5 * math.log(var))
        zsum += w * abs(z)
        weight += w
        used[name] = round(z, 3)
    return {"ll": ll, "z": (zsum / weight) if weight else None, "used": len(used), "weight": weight, "features": used}


def identify(summary: dict, docs: dict) -> dict:
    """Which profile of ``docs`` ({id: profile}) a stretch fits: {"posterior": {id: p}, "best", "status", "z", "used", "ll"}.
    status is "collecting" (too little typing, or too little learned), "unknown" (even the best profile fits badly: its mean |z|
    is over Z_UNKNOWN), "probably" (the best has at least CONFIDENT of the posterior) or "unsure"."""
    candidates = {i: d for i, d in docs.items() if d.get("keys", 0) >= IDENTIFY_KEYS}
    result = {"posterior": {}, "best": None, "status": "collecting", "z": None, "used": 0, "ll": {}}
    if summary["keys"] < MIN_KEYS or not candidates:
        return result
    shared = {n for n, stat in summary["features"].items() if stat[0] >= 2
              and all(d["features"].get(n, [0])[0] >= MIN_PROFILE_N for d in candidates.values())}
    if len(shared) < MIN_SHARED:
        return result
    fits = {i: compare(summary, d, shared) for i, d in candidates.items()}
    lls = {i: f["ll"] for i, f in fits.items()}
    top = max(lls.values())
    raw = {i: math.exp(TEMPER * (v - top)) for i, v in lls.items()}
    total = sum(raw.values())
    posterior = {i: v / total for i, v in raw.items()}
    best = max(posterior, key=posterior.get)
    z = fits[best]["z"]
    status = "unknown" if z is not None and z > Z_UNKNOWN else "probably" if posterior[best] >= CONFIDENT else "unsure"
    return {"posterior": posterior, "best": best, "status": status, "z": z, "used": len(shared), "ll": lls}


class Evidence:
    """The tempered log-likelihoods of successive stretches, added up with the older ones counting less.

    Two things the sum alone gets wrong are handled here. A profile that first appears after some stretches starts level with the others'
    average, not at nothing (nothing is better than what the others have earned, so starting there would favour it). And a change
    of typist: the old leader's lead is built over many stretches and the per-stretch decay takes dozens to remove it, so the last
    RECENT_STRETCHES stretches are also judged on their own, and when they name a different profile with at least CHANGE_CONFIDENCE the
    accumulated evidence is replaced by theirs (``changes`` counts how often that happened)."""

    def __init__(self, decay: float = DECAY):
        self.decay, self.total, self.stretches = decay, {}, 0
        self.recent, self.changes = [], 0

    @staticmethod
    def _softmax(scores: dict) -> dict:
        top = max(scores.values())
        raw = {i: math.exp(v - top) for i, v in scores.items()}
        total = sum(raw.values())
        return {i: v / total for i, v in raw.items()}

    def add(self, ll: dict):
        """Take up the (untempered) log-likelihoods of one stretch, {id: ll}."""
        if self.total:
            level = sum(self.total.values()) / len(self.total)
            for identity_id in ll:
                self.total.setdefault(identity_id, level)
        for identity_id in set(self.total) | set(ll):
            self.total[identity_id] = self.total.get(identity_id, 0.0) * self.decay + TEMPER * ll.get(identity_id, 0.0)
        self.stretches += 1
        self.recent = (self.recent + [{i: TEMPER * v for i, v in ll.items()}])[-RECENT_STRETCHES:]
        if len(self.recent) == RECENT_STRETCHES and len(self.total) > 1:
            ids = set.intersection(*(set(r) for r in self.recent))
            if len(ids) > 1:
                recent = {i: sum(r[i] for r in self.recent) for i in ids}
                short, long_ = self._softmax(recent), self._softmax({i: self.total[i] for i in ids})
                leader, old = max(short, key=short.get), max(long_, key=long_.get)
                if leader != old and short[leader] >= CHANGE_CONFIDENCE:
                    self.total = dict(recent)
                    self.changes += 1

    def posterior(self) -> dict:
        if not self.total:
            return {}
        return self._softmax(self.total)

    def reset(self):
        self.total, self.stretches, self.recent, self.changes = {}, 0, [], 0


class Session:
    """A typist being listened to: events go in, and status() says what is known so far. ``mode`` is "identify" (say whose
    typing this is) or "learn" (add it to the profile ``target``)."""

    def __init__(self, docs: dict, mode: str = "identify", target=None):
        if mode not in ("identify", "learn"):
            raise TypingError("mode must be 'identify' or 'learn'.")
        if mode == "learn" and target is None:
            raise TypingError("learning needs a profile to learn into.")
        self.docs, self.mode, self.target = dict(docs), mode, target
        if mode == "learn" and target not in self.docs:
            self.docs[target] = new_doc()
        self.events, self.keys, self.evidence = [], 0, Evidence()
        self.last, self.zs = None, []
        self.learned = 0

    def feed(self, key, down_ms: float, up_ms: float):
        """Take one key's press and release (milliseconds); a stretch is worked on every BATCH_KEYS keystrokes (LEARN_BATCH when learning, so that little is left over)."""
        self.events.append((key, down_ms, up_ms))
        self.keys += 1
        if len(self.events) >= (LEARN_BATCH if self.mode == "learn" else BATCH_KEYS):
            self._stretch()

    def flush(self):
        """Work on the keystrokes not yet taken up (fewer than a batch): learn them, or count them as a stretch. Fewer than LEARN_FLOOR (when
        learning) or MIN_KEYS (when identifying) are too few to say anything and are dropped. Learning merges running statistics, which is sound
        for any number of keys; it is comparing a stretch with a profile that needs MIN_KEYS of them."""
        if self.events:
            self._stretch()

    def _stretch(self):
        summary = summarise(self.events)
        self.events = []
        if summary["keys"] < (LEARN_FLOOR if self.mode == "learn" else MIN_KEYS):
            return
        if self.mode == "learn":
            self.docs[self.target] = learn(self.docs[self.target], summary)
            self.learned += summary["keys"]
            return
        result = identify(summary, self.docs)
        self.last = result
        if result["ll"]:
            self.evidence.add(result["ll"])
        if result["z"] is not None:
            self.zs = (self.zs + [result["z"]])[-Z_RECENT:]

    def status(self) -> dict:
        """{"mode", "keys", "text", "best", "posterior", "needed"}: what is known and a sentence to show."""
        known = {i: d for i, d in self.docs.items() if d.get("keys", 0) >= IDENTIFY_KEYS}
        if self.mode == "learn":
            have = self.docs[self.target]["keys"]
            return {"mode": "learn", "keys": self.keys, "best": None, "posterior": {}, "needed": max(0, IDENTIFY_KEYS - have),
                    "text": f"learning: {have} keystrokes in this profile" + (
                        "" if have >= IDENTIFY_KEYS else f" ({IDENTIFY_KEYS - have} more before it can be recognised)")}
        if not known:
            return {"mode": "identify", "keys": self.keys, "best": None, "posterior": {}, "needed": IDENTIFY_KEYS,
                    "text": f"no profile has {IDENTIFY_KEYS} keystrokes yet: learn some first"}
        if not self.evidence.stretches:
            return {"mode": "identify", "keys": self.keys, "best": None, "posterior": {}, "needed": BATCH_KEYS - self.keys % BATCH_KEYS,
                    "text": f"collecting: {self.keys} keystrokes (an answer after {BATCH_KEYS})"}
        posterior = self.evidence.posterior()
        best = max(posterior, key=posterior.get)
        if self.zs and sum(self.zs) / len(self.zs) > Z_UNKNOWN:
            return {"mode": "identify", "keys": self.keys, "best": None, "posterior": posterior, "needed": 0,
                    "text": "not like any profile (its closest is %s)" % best}
        share = posterior[best]
        fit = sum(self.zs) / len(self.zs) if self.zs else None
        sure = share >= CONFIDENT and fit is not None and fit <= Z_PROBABLY
        word = "probably" if sure else "maybe"
        return {"mode": "identify", "keys": self.keys, "best": best if sure else None, "posterior": posterior,
                "needed": 0, "text": f"{word} {best} ({share * 100:.0f}%) after {self.keys} keystrokes"}


def summary_lines(doc: dict) -> list:
    """A profile as printable lines: how much it has learned and how typical its overall timings are."""
    _check(doc)
    lines = [f"{doc['keys']} keystrokes over {doc.get('stretches', 0)} stretch(es); "
             + ("ready to recognise" if doc["keys"] >= IDENTIFY_KEYS else f"{IDENTIFY_KEYS - doc['keys']} more needed")]
    flight, hold, back = (doc["features"].get(n) for n in ("g:flight", "g:hold", "g:back"))
    if flight:
        lines.append("  typical gap between keys: %.0f ms" % math.exp(flight[1]))
    if hold:
        lines.append("  typical time a key is held: %.0f ms" % math.exp(hold[1]))
    if back:
        lines.append("  corrections: %.1f%% of keystrokes" % (100 * back[1]))
    lines.append("  %d statistics (%d letter pairs, %d finger pairs)" % (
        len(doc["features"]), sum(1 for n in doc["features"] if n.startswith("f:")), sum(1 for n in doc["features"] if n.startswith("c:"))))
    return lines
