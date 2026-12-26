"""
Brisart File Organizer — grouping recordings by your rules and by topic similarity.

Purpose:
    Two ways of grouping recordings. Your groups: a plain-text rules file maps a
    group name (a guest, a topic, a series) to what puts a recording in it — a
    recognised voice, text in its tags or filename, or words said in its
    transcript. Topic clusters: recordings whose transcript keywords are similar
    are grouped automatically and labelled with their shared key terms.

Communication / relationships:
    Rules text comes from the workspace groups.txt (library/scan.py writes a
    commented template on first run). Tokenization from analysis/text.py;
    keyword vectors and label wording from analysis/keywords.py. Voices come
    from listening/voices.py, tags from audio/tags.py. Results feed
    organize/plan.py (folder choice), library/scan.py todos() and report/catalog.py.

Settings / parameters:
    Rule line format:  Group name: term, another term, voice:Person, tag:text
    voice:Name — the recording contains that recognised voice (name as in voices/).
    tag:text — the text appears in any tag (title, artist, album, comment, ...).
    Plain terms — found in the filename or tags (one is enough), or said in the
    transcript at least min_mentions times.
    "/" in a group name makes nested folders. "#" starts a comment.
    min_mentions — transcript mentions needed to join (default 2).
    threshold — cosine similarity needed to merge topic clusters (default 0.18;
    higher gives tighter, smaller clusters).
    VECTOR_TERMS — keywords per recording used for similarity (40).

Edge cases:
    Overlapping terms ("sarah" and "sarah chen") count each spoken mention
    once. Malformed rule lines are reported with line numbers and skipped.
    Recordings that resemble nothing else stay unclustered. Duplicate cluster
    labels get a numeric suffix.

Known limitations:
    Word matching is on exact tokens after lowercasing. Without a transcript
    (.srt/.vtt/.txt next to the audio) only voice, tag and filename terms can match. Average-linkage clustering of a few thousand recordings takes
    seconds; tens of thousands would be slow.

Examples:
    rules, problems = parse_rules("Guests/Sarah Chen: voice:Sarah Chen, sarah chen")
    match_rules(tokens, rules, voices=["Sarah Chen"])  -> [("Guests/Sarah Chen", "voice: Sarah Chen")]
    cluster([unit_vector(s) for s in all_scores], 0.18) -> [[0, 3], [1], [2]]
"""

from __future__ import annotations

import heapq
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from analysis.keywords import suggest_title, top_terms
from analysis.text import tokenize

VECTOR_TERMS = 40


@dataclass
class Rule:
    group: str
    phrases: list
    voices: list = field(default_factory=list)
    tags: list = field(default_factory=list)


def parse_rules(text):
    rules, problems = [], []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        group, colon, terms = line.partition(":")
        group = group.strip().strip("/").strip()
        phrases, voices, tags = [], [], []
        for term in terms.split(","):
            kind, has_kind, value = term.strip().partition(":")
            if has_kind and kind.strip().lower() == "voice" and value.strip():
                voices.append(value.strip())
            elif has_kind and kind.strip().lower() == "tag" and value.strip():
                tags.append(value.strip().lower())
            elif tokenize(term):
                phrases.append(tuple(tokenize(term)))
        if not colon or not group or not (phrases or voices or tags):
            problems.append(f"line {number}: expected 'Group name: term, voice:Name, tag:text' but got '{raw.strip()}'")
            continue
        rules.append(Rule(group, phrases, voices, tags))
    return rules, problems


def _count(tokens, phrases):
    positions = defaultdict(list)
    for index, token in enumerate(tokens):
        positions[token].append(index)
    starts = set()
    for phrase in phrases:
        size = len(phrase)
        starts.update(i for i in positions.get(phrase[0], ()) if tuple(tokens[i:i + size]) == phrase)
    return len(starts)


def match_rules(tokens, rules, min_mentions=2, voices=(), tag_text="", name_tokens=()):
    """[(group, reason)] for every rule the recording satisfies, in rule order."""
    present = {name.lower() for name in voices}
    tag_text = tag_text.lower()
    label_tokens = list(name_tokens) + tokenize(tag_text)
    hits = []
    for rule in rules:
        voice = next((v for v in rule.voices if v.lower() in present), None)
        if voice:
            hits.append((rule.group, f"voice: {voice}"))
            continue
        tag = next((t for t in rule.tags if t in tag_text), None)
        if tag:
            hits.append((rule.group, f"tag: {tag}"))
            continue
        if rule.phrases and _count(label_tokens, rule.phrases):
            hits.append((rule.group, "filename/tags"))
            continue
        mentions = _count(tokens, rule.phrases) if rule.phrases else 0
        if mentions >= min_mentions:
            hits.append((rule.group, f"{mentions} mentions"))
    return hits


def unit_vector(scores, limit=VECTOR_TERMS):
    top = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:limit]
    norm = math.sqrt(sum(value * value for _, value in top)) or 1.0
    return {term: value / norm for term, value in top}


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(value * b.get(term, 0.0) for term, value in a.items())


def cluster(vectors, threshold):
    """Average-linkage clustering; returns lists of indexes, largest first."""
    count = len(vectors)
    members = {i: [i] for i in range(count)}
    similarity = {i: {} for i in range(count)}
    heap = []
    for i in range(count):
        for j in range(i + 1, count):
            value = cosine(vectors[i], vectors[j])
            similarity[i][j] = similarity[j][i] = value
            if value >= threshold:
                heap.append((-value, i, j))
    heapq.heapify(heap)
    next_id = count
    while heap:
        _, a, b = heapq.heappop(heap)
        if a not in members or b not in members:
            continue
        group_a, group_b = members.pop(a), members.pop(b)
        sim_a, sim_b = similarity.pop(a), similarity.pop(b)
        merged = {}
        for other in members:
            value = (len(group_a) * sim_a.get(other, 0.0) + len(group_b) * sim_b.get(other, 0.0)) / (
                len(group_a) + len(group_b)
            )
            merged[other] = value
            similarity[other].pop(a, None)
            similarity[other].pop(b, None)
            similarity[other][next_id] = value
            if value >= threshold:
                heapq.heappush(heap, (-value, other, next_id))
        similarity[next_id] = merged
        members[next_id] = sorted(group_a + group_b)
        next_id += 1
    return sorted(members.values(), key=lambda group: (-len(group), group[0]))


def label_clusters(vectors, clusters):
    """Readable label per multi-recording cluster, unique across the library."""
    labels, seen = [], Counter()
    for group in clusters:
        if len(group) < 2:
            labels.append(None)
            continue
        total = Counter()
        for index in group:
            total.update(vectors[index])
        label = suggest_title(top_terms(dict(total), 4), limit=2) or "Related Recordings"
        seen[label] += 1
        labels.append(label if seen[label] == 1 else f"{label} ({seen[label]})")
    return labels
