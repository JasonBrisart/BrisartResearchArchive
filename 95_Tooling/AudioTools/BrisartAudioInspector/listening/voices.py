"""
Brisart Audio Analyzer — recognising who is speaking, from reference clips.

Purpose:
    Recognises the people you name. Drop a short clip of each person into the
    workspace voices/ folder ("Sarah Chen.mp3", or a "Sarah Chen" folder with
    several clips); every recording is then checked, 3 seconds of speech at a
    time, for which of those voices it contains. This is classic GMM-UBM
    speaker verification, written in pure Python: a background model of
    "speech in this library" is trained, each person's model is adapted from
    it, and a stretch of speech is credited to a person only when their model
    explains it clearly better than the background does.

Communication / relationships:
    Reference clips are listened to with listening/listen.py (coverage 100).
    Recording timbre frames come from cached profiles via listen.voice_data().
    Called by cli.py (`voices`) and by Brisart File Organizer, which uses the
    results for voice: rules, guest titles and its to-do list.

Settings / parameters:
    UBM_COMPONENTS — Gaussian components in the background model (16).
    UBM_FRAMES / RECORDING_SHARE — the background model is trained on an equal
    share of every named person's clips plus recording audio limited to 30 % of
    the pool, so a host heard in every recording cannot dominate it (a dominant
    voice makes its own model look ordinary and go unrecognised).
    EM_ITERATIONS — training passes (10). RELEVANCE — MAP adaptation factor (16);
    both component weights and means are adapted, so a person's model prefers
    the sound regions that person actually occupies even when the background
    model already contains them (as it does for a host heard in every recording).
    MIN_CHUNK_FRAMES — speech frames needed before a 3-second stretch is judged (20).
    VARIANCE_FLOOR_SHARE — no component may be narrower than 5 % of the overall
    variance in any dimension, so models generalise to new sentences instead of
    memorising the clips.
    THRESHOLD — how much better (average log-likelihood per frame) a person's
    model must explain a stretch than the background model does before that
    stretch is credited to them (0.15; raise it if strangers get matched, lower
    it if a known voice is missed). The best-scoring person wins the stretch.
    MIN_SHARE / MIN_CHUNKS — a person counts as present when at least 8 % of the
    judged speech and at least 2 stretches are credited to them.

Edge cases:
    No clips → voice matching is skipped. Clips with under 10 seconds of speech
    are reported and ignored. Everything is deterministic: the same library
    and clips always give the same answer.

Known limitations:
    Plain timbre matching, not a neural speaker model: reliable for clearly
    different voices recorded in similar conditions, weaker for similar voices,
    phone-quality guests or heavy music beds. Adding recordings changes the
    background model slightly, which can move borderline results.

Examples:
    models, problems = build_models(references, recording_profiles)
    match(profile, models)   # [("Sarah Chen", 0.42, 125.0)]
"""

import math
import os

from listening.listen import CHUNK_SECONDS, voice_data

UBM_COMPONENTS = 16
UBM_FRAMES = 16000
RECORDING_SHARE = 0.3
EM_ITERATIONS = 10
RELEVANCE = 16.0
MIN_CHUNK_FRAMES = 20
THRESHOLD = 0.15
MIN_SHARE = 0.08
MIN_CHUNKS = 2
MIN_REFERENCE_FRAMES = 400
VARIANCE_FLOOR = 1e-3
VARIANCE_FLOOR_SHARE = 0.05
REFERENCE_EXTENSIONS = (".mp3", ".wav", ".wave", ".flac", ".aif", ".aiff", ".aifc")


class Gmm:
    def __init__(self, weights, means, variances):
        self.weights, self.means, self.variances = weights, means, variances
        self._prepare()

    def _prepare(self):
        self.inverse = [[1.0 / v for v in var] for var in self.variances]
        self.constants = [
            math.log(max(w, 1e-12)) - 0.5 * sum(math.log(2 * math.pi * v) for v in var)
            for w, var in zip(self.weights, self.variances)
        ]

    def component_logs(self, x):
        return [c - 0.5 * sum((a - m) * (a - m) * i for a, m, i in zip(x, mean, inv))
                for c, mean, inv in zip(self.constants, self.means, self.inverse)]

    def log_likelihood(self, x):
        logs = self.component_logs(x)
        top = max(logs)
        return top + math.log(sum(math.exp(v - top) for v in logs))


def _posteriors(gmm, x):
    logs = gmm.component_logs(x)
    top = max(logs)
    exps = [math.exp(v - top) for v in logs]
    total = sum(exps)
    return [e / total for e in exps], top + math.log(total)


def train_ubm(frames, components=UBM_COMPONENTS, iterations=EM_ITERATIONS):
    dims = len(frames[0])
    count = len(frames)
    mean = [sum(f[d] for f in frames) / count for d in range(dims)]
    variance = [max(sum((f[d] - mean[d]) ** 2 for f in frames) / count, VARIANCE_FLOOR) for d in range(dims)]
    floor = [VARIANCE_FLOOR_SHARE * v for v in variance]
    components = min(components, max(1, count // 50))
    ordered = sorted(frames, key=lambda f: (f[0], f[1]))
    means = [list(ordered[int((k + 0.5) * count / components)]) for k in range(components)]
    gmm = Gmm([1.0 / components] * components, means, [list(variance) for _ in range(components)])
    for _ in range(iterations):
        n = [0.0] * components
        s1 = [[0.0] * dims for _ in range(components)]
        s2 = [[0.0] * dims for _ in range(components)]
        for x in frames:
            post, _ = _posteriors(gmm, x)
            for k, p in enumerate(post):
                if p < 1e-6:
                    continue
                n[k] += p
                row1, row2 = s1[k], s2[k]
                for d, v in enumerate(x):
                    row1[d] += p * v
                    row2[d] += p * v * v
        weights, means, variances = [], [], []
        for k in range(components):
            if n[k] < 1e-3:
                weights.append(1e-6)
                means.append(gmm.means[k])
                variances.append(gmm.variances[k])
                continue
            mu = [v / n[k] for v in s1[k]]
            weights.append(n[k] / count)
            means.append(mu)
            variances.append([max(s2[k][d] / n[k] - mu[d] * mu[d], floor[d]) for d in range(dims)])
        total = sum(weights)
        gmm = Gmm([w / total for w in weights], means, variances)
    return gmm


def adapt(ubm, frames, relevance=RELEVANCE):
    """MAP-adapt the background model's weights and means toward a person's frames."""
    dims, components = len(ubm.means[0]), len(ubm.means)
    n = [0.0] * components
    s1 = [[0.0] * dims for _ in range(components)]
    for x in frames:
        post, _ = _posteriors(ubm, x)
        for k, p in enumerate(post):
            if p < 1e-6:
                continue
            n[k] += p
            row = s1[k]
            for d, v in enumerate(x):
                row[d] += p * v
    total = sum(n) or 1.0
    weights, means = [], []
    for k in range(components):
        alpha = n[k] / (n[k] + relevance)
        weights.append(alpha * n[k] / total + (1 - alpha) * ubm.weights[k])
        if n[k] > 0:
            means.append([alpha * s1[k][d] / n[k] + (1 - alpha) * ubm.means[k][d] for d in range(dims)])
        else:
            means.append(list(ubm.means[k]))
    scale = sum(weights)
    return Gmm([w / scale for w in weights], means, [list(v) for v in ubm.variances])


def _chunks(frames, chunk_ids):
    groups = {}
    for frame, chunk in zip(frames, chunk_ids):
        groups.setdefault(chunk, []).append(frame)
    return {chunk: fs for chunk, fs in groups.items() if len(fs) >= MIN_CHUNK_FRAMES}


def _chunk_scores(model, ubm_logs, chunk_frames):
    return sum(model.log_likelihood(x) for x in chunk_frames) / len(chunk_frames) - ubm_logs


class VoiceModels:
    def __init__(self, ubm, people):
        self.ubm, self.people = ubm, people  # people: {name: adapted Gmm}


def reference_files(folder):
    """{name: [paths]} from voices/Name.ext files and voices/Name/ folders."""
    found = {}
    if not os.path.isdir(folder):
        return found
    for entry in sorted(os.listdir(folder)):
        path = os.path.join(folder, entry)
        if os.path.isdir(path):
            clips = [os.path.join(path, f) for f in sorted(os.listdir(path))
                     if os.path.splitext(f)[1].lower() in REFERENCE_EXTENSIONS]
            if clips:
                found.setdefault(entry.strip(), []).extend(clips)
        elif os.path.splitext(entry)[1].lower() in REFERENCE_EXTENSIONS:
            found.setdefault(os.path.splitext(entry)[0].strip(), []).append(path)
    return found


def build_models(references, recording_profiles):
    """references: {name: [profile, ...]}; returns (VoiceModels or None, problems)."""
    problems = []
    usable = {}
    for name, profiles in sorted(references.items()):
        frames, chunks = [], []
        for index, profile in enumerate(profiles):
            f, c = voice_data(profile)
            frames.extend(f)
            chunks.extend(index * 100000 + chunk for chunk in c)
        if len(frames) < MIN_REFERENCE_FRAMES:
            seconds = len(frames) * 0.025
            problems.append(f"voices/{name}: only {seconds:.0f} s of clear speech; at least 10 s is needed")
            continue
        usable[name] = (frames, chunks)
    if not usable:
        return None, problems
    per_person = UBM_FRAMES // (2 * len(usable))
    pool = []
    for frames, _ in usable.values():
        step = max(1, len(frames) // per_person)
        pool.extend(frames[::step][:per_person])
    recordings = [voice_data(p)[0] for p in recording_profiles if p.get("voice_frame_count")]
    recording_budget = int(len(pool) * RECORDING_SHARE / (1 - RECORDING_SHARE))
    per_recording = max(1, recording_budget // max(1, len(recordings)))
    for frames in recordings:
        step = max(1, len(frames) // per_recording)
        pool.extend(frames[::step][:per_recording])
    ubm = train_ubm(pool)
    people = {name: adapt(ubm, frames) for name, (frames, _) in usable.items()}
    return VoiceModels(ubm, people), problems


def match(profile, models, threshold=THRESHOLD):
    """[(name, share_of_judged_speech, first_heard_seconds)], strongest first, plus unmatched share."""
    frames, chunk_ids = voice_data(profile)
    chunks = _chunks(frames, chunk_ids)
    if not chunks or models is None:
        return [], None
    credited = {}
    for chunk, chunk_frames in sorted(chunks.items()):
        ubm_logs = sum(models.ubm.log_likelihood(x) for x in chunk_frames) / len(chunk_frames)
        best, best_score = None, threshold
        for name, model in models.people.items():
            score = _chunk_scores(model, ubm_logs, chunk_frames)
            if score >= best_score:
                best, best_score = name, score
        if best:
            credited.setdefault(best, []).append(chunk)
    judged = len(chunks)
    found = []
    for name, hits in credited.items():
        share = len(hits) / judged
        if share >= MIN_SHARE and len(hits) >= MIN_CHUNKS:
            found.append((name, round(share, 3), min(hits) * CHUNK_SECONDS))
    found.sort(key=lambda item: (-item[1], item[0]))
    unmatched = 1 - sum(len(h) for h in credited.values()) / judged
    return found, round(unmatched, 3)
