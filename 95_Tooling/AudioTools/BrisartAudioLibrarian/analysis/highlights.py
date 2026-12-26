"""
Brisart File Organizer — timestamped highlight passages.

Purpose:
    Answers "what was this recording about?" by picking the few short passages
    densest in the recording's own keywords and returning them with timestamps,
    so you can jump straight to them instead of re-listening.

Communication / relationships:
    Takes a Transcript (transcription/transcript.py, read from a sidecar file)
    and the recording's keyword scores (analysis/keywords.py). Called by
    library/scan.py; results are written by report/catalog.py.

Settings / parameters:
    WINDOW_SECONDS — passage length for timed transcripts (20 s).
    WINDOW_WORDS — passage length for untimed .txt transcripts (50 words).
    count — number of passages returned (default 3). Neighbouring windows are
    never both picked, so highlights come from different parts of the recording.

Edge cases:
    Windows with fewer than 4 content words (silence, music, intros) are
    ignored. Untimed transcripts return start=None. Empty transcripts return [].

Known limitations:
    Window edges fall on fixed time boundaries, not sentence boundaries, so a
    passage can start or end mid-sentence. Only recordings with a transcript
    file have highlights.

Examples:
    for h in highlights(transcript, scores):
        print(format_clock(h["start"]), h["text"])
"""

import math

from analysis.text import is_content, tokenize

WINDOW_SECONDS = 20.0
WINDOW_WORDS = 50


def windows(transcript):
    words = transcript.words
    if not words:
        return []
    if not transcript.timed:
        return [(None, words[i:i + WINDOW_WORDS]) for i in range(0, len(words), WINDOW_WORDS)]
    out, current, start = [], [], words[0].start
    for word in words:
        if current and word.start - start >= WINDOW_SECONDS:
            out.append((start, current))
            current, start = [], word.start
        current.append(word)
    if current:
        out.append((start, current))
    return out


def highlights(transcript, scores, count=3):
    scored = []
    for index, (start, words) in enumerate(windows(transcript)):
        text = " ".join(word.text for word in words)
        tokens = tokenize(text)
        content = [token for token in tokens if is_content(token)]
        if len(content) < 4:
            continue
        value = sum(scores.get(token, 0.0) for token in content)
        value += sum(scores.get(f"{a} {b}", 0.0) for a, b in zip(tokens, tokens[1:]))
        scored.append((value / math.sqrt(len(tokens)), index, start, text))
    picked, used = [], set()
    for value, index, start, text in sorted(scored, key=lambda item: (-item[0], item[1])):
        if used & {index - 1, index, index + 1}:
            continue
        picked.append((index, {"start": start, "text": text}))
        used.add(index)
        if len(picked) == count:
            break
    return [item for _, item in sorted(picked, key=lambda pair: pair[0])]
