"""
Brisart Audio Analyzer — listening to a recording.

Purpose:
    Decodes a recording (all of it, or a fixed share of every minute) and turns
    what it hears into a compact listening profile: real duration, format and
    tags, speech share, speech level, noise floor, peaks and clipping, stretches
    of dead air, and the timbre frames used later to recognise voices. The
    profile is plain JSON so it can be cached and never recomputed.

Communication / relationships:
    Opens files through Brisart Audio Decoder (audio/source.py) and measures
    them with listening/features.py. Called by
    cli.py and listening/voices.py (reference clips), and by Brisart File
    Organizer for every file it scans (possibly in worker processes).
    Profiles are read by listening/problems.py and listening/voices.py.

Settings / parameters:
    coverage — percent of each minute listened to (1–100; 100 = everything).
    BANDWIDTH — highest frequency analysed (8 kHz); audio at 32 kHz and above
    is halved in rate first, which keeps the FFT small without losing speech.
    SPEECH_MARGIN_DB — speech must be this far above the noise floor (12 dB) and
    above SPEECH_FLOOR_DB (−50 dBFS).
    DEAD_AIR_DB / DEAD_AIR_SECONDS — quieter than −50 dBFS for at least 5 s.
    CLIP_LEVEL — samples at or beyond 0.99 of full scale count as clipped.
    VOICE_FRAME_LIMIT — at most 12 000 timbre frames are kept per profile.
    CHUNK_SECONDS — voice decisions are made per 3-second stretch of speech.
    PROFILE_VERSION — bumped whenever the profile format or measurements change,
    which invalidates old cached profiles.

Edge cases:
    Silent or music-only files produce a profile with no speech and no voice
    frames. Dead air that continues from one listened span into the next is
    merged and marked approximate, because the gap between spans was not heard.
    Timbre frames are stored as measured. They are deliberately not
    mean-normalised per recording: with several people talking, the recording
    average belongs to nobody, and subtracting it moves every voice away from
    its reference clip.

Known limitations:
    With coverage below 100 %, dead air and clipping are only found inside the
    listened spans. Levels are RMS dBFS of speech frames, not LUFS.

Examples:
    profile = listen("ep12.mp3", coverage=25)
    profile["speech_level_db"], profile["dead_air"]
"""

import base64
import math
from array import array
from operator import add

from audio.source import open_audio
from listening.features import FeatureExtractor

PROFILE_VERSION = 1
BANDWIDTH = 8000
SPEECH_MARGIN_DB = 12.0
SPEECH_FLOOR_DB = -50.0
DEAD_AIR_DB = -50.0
DEAD_AIR_SECONDS = 5.0
CLIP_LEVEL = 0.99
VOICE_FRAME_LIMIT = 12000
CHUNK_SECONDS = 3.0
PERIOD_SECONDS = 60.0


def pack_floats(values):
    return base64.b64encode(array("f", values).tobytes()).decode("ascii")


def unpack_floats(text):
    values = array("f")
    values.frombytes(base64.b64decode(text))
    return values


def _halve(samples):
    """Low-pass and keep every second sample (rate / 2)."""
    if len(samples) < 3:
        return samples[::2]
    smoothed = list(map(add, map(add, samples[0:-2:2], samples[2::2]), [2 * v for v in samples[1:-1:2]]))
    return [v * 0.25 for v in smoothed]


def span_plan(coverage):
    coverage = max(1, min(100, int(coverage)))
    if coverage >= 100:
        return float("inf"), float("inf")
    return PERIOD_SECONDS * coverage / 100, PERIOD_SECONDS


def listen(path, coverage=25):
    source = open_audio(path)
    try:
        return _listen(source, coverage)
    finally:
        source.close()


def _listen(source, coverage):
    span, period = span_plan(coverage)
    rate = source.output_rate(BANDWIDTH)
    halve = rate >= 32000
    fx = FeatureExtractor(rate // 2 if halve else rate)
    times, levels, timbre = [], [], []
    peak, clipped, total_samples, heard = 0.0, 0, 0, 0.0
    spans = []
    for start, samples in source.spans(span, period, BANDWIDTH):
        if not samples:
            continue
        top = max(samples)
        bottom = min(samples)
        peak = max(peak, top, -bottom)
        if top >= CLIP_LEVEL or bottom <= -CLIP_LEVEL:
            clipped += sum(1 for v in samples if v >= CLIP_LEVEL or v <= -CLIP_LEVEL)
        total_samples += len(samples)
        heard += len(samples) / rate
        first = len(times)
        for offset, db, mfcc in fx.frames(_halve(samples) if halve else samples):
            times.append(start + offset)
            levels.append(db)
            timbre.append(mfcc)
        spans.append((start, start + len(samples) / rate, first, len(times)))
    duration = source.duration or (spans[-1][1] if spans else 0.0)
    hop = fx.hop / fx.rate
    profile = {
        "version": PROFILE_VERSION, "coverage": max(1, min(100, int(coverage))),
        "format": source.format, "sample_rate": source.rate, "channels": source.channels,
        "duration": round(duration, 2), "heard_seconds": round(heard, 1), "tags": source.tags,
        "damaged_frames": source.damaged_frames,
        "peak_db": round(20 * math.log10(peak), 1) if peak > 0 else None,
        "clipped_ratio": clipped / total_samples if total_samples else 0.0,
    }
    profile.update(_levels(times, levels, timbre))
    profile["dead_air"] = _dead_air(times, levels, spans, hop)
    return profile


def _levels(times, levels, timbre):
    if not levels:
        return {"noise_floor_db": None, "speech_level_db": None, "speech_ratio": 0.0,
                "voice_frames": "", "voice_chunks": "", "voice_frame_count": 0}
    ordered = sorted(levels)
    noise = ordered[len(ordered) // 10]
    threshold = max(SPEECH_FLOOR_DB, noise + SPEECH_MARGIN_DB)
    speech = [i for i, db in enumerate(levels) if db >= threshold and timbre[i] is not None]
    level = None
    if speech:
        level = 10 * math.log10(sum(10 ** (levels[i] / 10) for i in speech) / len(speech))
    step = max(1, math.ceil(len(speech) / VOICE_FRAME_LIMIT))
    kept = speech[::step]
    frames, chunks = [], []
    for i in kept:
        frames.extend(timbre[i])
        chunks.append(int(times[i] // CHUNK_SECONDS))
    return {
        "noise_floor_db": round(noise, 1),
        "speech_level_db": round(level, 1) if level is not None else None,
        "speech_ratio": round(len(speech) / len(levels), 3),
        "voice_frames": pack_floats(frames),
        "voice_chunks": base64.b64encode(array("I", chunks).tobytes()).decode("ascii"),
        "voice_frame_count": len(kept),
    }


def _dead_air(times, levels, spans, hop):
    """[[start, end, approximate]] for quiet stretches of at least DEAD_AIR_SECONDS."""
    runs = []
    for span_start, span_end, first, last in spans:
        start = None
        for i in range(first, last):
            if levels[i] < DEAD_AIR_DB:
                if start is None:
                    start = times[i]
                end = times[i] + hop
            elif start is not None:
                runs.append([start, end, False, start - span_start <= 2 * hop, False])
                start = None
        if start is not None:
            runs.append([start, span_end, False, start - span_start <= 2 * hop, True])
    merged = []
    for run in runs:
        previous = merged[-1] if merged else None
        if previous and previous[4] and run[3]:
            previous[1], previous[2], previous[4] = run[1], True, run[4]
        else:
            merged.append(run)
    return [[round(a, 1), round(b, 1), approximate] for a, b, approximate, _, _ in merged
            if b - a >= DEAD_AIR_SECONDS]


def voice_data(profile):
    """(frames as list of 12-value lists, chunk ids) from a profile."""
    flat = unpack_floats(profile.get("voice_frames", ""))
    chunks = array("I")
    chunks.frombytes(base64.b64decode(profile.get("voice_chunks", "")))
    width = 12
    frames = [list(flat[i:i + width]) for i in range(0, len(flat), width)]
    return frames, list(chunks)
