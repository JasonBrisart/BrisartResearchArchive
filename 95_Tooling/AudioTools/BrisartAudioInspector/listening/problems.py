"""
Brisart Audio Analyzer — what is wrong with a recording.

Purpose:
    Turns a listening profile (and, when voices were matched, the share of
    speech nobody was recognised in) into short, plain problem notes: damaged
    frames, little or no speech, speech too quiet or too loud, clipping, dead
    air, unrecognised voices, and content whose real format does not match the
    file extension. Also owns format_clock, the one timestamp format every
    Brisart audio program prints.

Communication / relationships:
    Reads profiles from listening/listen.py. Called by cli.py (`info`) and by
    Brisart File Organizer, which adds its own organising notes (titles,
    groups, duplicates) to these.

Settings / parameters:
    QUIET_DB / LOUD_DB — speech level limits (−28 / −12 dBFS RMS of speech).
    CLIP_SHARE — share of samples at full scale that counts as clipping (0.01 %).
    UNMATCHED_SHARE — share of speech matching no reference voice before asking
    for another clip (30 %); only checked when reference clips were used.
    NO_SPEECH_RATIO — below 5 % speech the recording is treated as silent/music.

Edge cases:
    Dead air found with sampled listening says it is approximate.
    The extension check is skipped when no name is given.

Known limitations:
    Thresholds suit spoken word; music-heavy recordings will see "little
    speech" notes they can ignore.

Examples:
    problems(profile, "ep.m4a", unmatched=0.5, have_references=True)
    # ["It is really FLAC but named .m4a; rename it to .flac", ...]
"""

import os

QUIET_DB = -28.0
LOUD_DB = -12.0
CLIP_SHARE = 0.0001
UNMATCHED_SHARE = 0.3
NO_SPEECH_RATIO = 0.05
FORMAT_EXTENSIONS = {"MP3": (".mp3",), "FLAC": (".flac",), "WAV": (".wav", ".wave"), "AIFF": (".aif", ".aiff", ".aifc")}


def format_clock(seconds):
    if seconds is None:
        return "—"
    seconds = int(round(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def problems(profile, name="", unmatched=None, have_references=False):
    items = []
    extension = os.path.splitext(name)[1].lower()
    expected = FORMAT_EXTENSIONS.get(profile.get("format"), ())
    if name and expected and extension not in expected:
        items.append(f"It is really {profile['format']} but named {extension}; rename it to {expected[0]}")
    if profile.get("damaged_frames"):
        items.append(f"{profile['damaged_frames']} damaged audio frame(s); re-export it if it glitches")
    if profile.get("speech_ratio", 0) < NO_SPEECH_RATIO:
        items.append("Little or no speech heard; check it is the right file")
    level = profile.get("speech_level_db")
    if level is not None and level < QUIET_DB:
        items.append(f"Speech is quiet ({level:.0f} dBFS); normalise loudness")
    if level is not None and level > LOUD_DB:
        items.append(f"Speech is very loud ({level:.0f} dBFS); check for distortion")
    if profile.get("clipped_ratio", 0) >= CLIP_SHARE:
        items.append(f"Clipping: {profile['clipped_ratio'] * 100:.2f}% of samples at full scale")
    for start, end, approximate in profile.get("dead_air", []):
        note = " (approximate; listen at 100% for exact edges)" if approximate else ""
        items.append(f"Dead air: {format_clock(end - start)} of silence from {format_clock(start)}{note}")
    if have_references and unmatched is not None and unmatched >= UNMATCHED_SHARE \
            and profile.get("speech_ratio", 0) >= NO_SPEECH_RATIO:
        items.append(f"{unmatched * 100:.0f}% of the speech matches no reference voice; "
                     "add a clip of anyone missing")
    return items
