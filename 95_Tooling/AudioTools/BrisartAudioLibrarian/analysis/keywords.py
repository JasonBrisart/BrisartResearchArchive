"""
Brisart File Organizer — keyword weighting and title suggestions.

Purpose:
    Finds the words and two-word phrases that distinguish each recording from
    the rest of the library (TF-IDF), and turns the best of them into a
    suggested title. This is plain statistics; no language model is involved.

Communication / relationships:
    Fed transcript tokens by library/scan.py (recordings with a sidecar
    transcript only). Its scores feed analysis/highlights.py
    (which passages to show) and analysis/groups.py (topic clustering).
    title_case/suggest_title are also used for cluster labels.

Settings / parameters:
    BIGRAM_WEIGHT — boost for two-word phrases (1.5), which make better titles.
    Phrases need at least 2 occurrences. weigh(min_count=...) drops terms said
    fewer times; library/scan.py uses 2 for transcripts of 500+ tokens so
    one-off words and caption typos cannot become keywords.
    IDF is smoothed: log((1+N)/(1+df)) + 1, so a one-recording library still works.

Edge cases:
    Terms said in every recording (show name, host name) get the lowest IDF and
    sink. top_terms skips a single word already inside a chosen phrase and a
    phrase whose words were all already chosen. Empty input gives no title.

Known limitations:
    Titles are lists of key phrases ("Compiler Design, Lab Pricing & Offline
    Tools"), not sentences.

Examples:
    counts = term_counts(tokens)
    idf = inverse_document_frequency([counts, other_counts])
    suggest_title(top_terms(weigh(counts, idf)))
"""

import math
from collections import Counter

from analysis.text import is_content

BIGRAM_WEIGHT = 1.5


def term_counts(tokens):
    counts = Counter(token for token in tokens if is_content(token))
    phrases = Counter(
        f"{a} {b}" for a, b in zip(tokens, tokens[1:]) if a != b and is_content(a) and is_content(b)
    )
    counts.update({phrase: n for phrase, n in phrases.items() if n >= 2})
    return counts


def inverse_document_frequency(all_counts):
    total = len(all_counts)
    document_frequency = Counter()
    for counts in all_counts:
        document_frequency.update(counts.keys())
    return {term: math.log((1 + total) / (1 + df)) + 1 for term, df in document_frequency.items()}


def weigh(counts, idf, min_count=1):
    return {
        term: (1 + math.log(n)) * idf.get(term, 1.0) * (BIGRAM_WEIGHT if " " in term else 1.0)
        for term, n in counts.items()
        if n >= min_count
    }


def top_terms(scores, limit=8):
    chosen, words = [], set()
    for term, _ in sorted(scores.items(), key=lambda item: (-item[1], item[0])):
        parts = term.split()
        if len(parts) == 1 and term in words:
            continue
        if len(parts) > 1 and all(part in words for part in parts):
            continue
        chosen.append(term)
        words.update(parts)
        if len(chosen) == limit:
            break
    return chosen


def title_case(term):
    return " ".join(word[:1].upper() + word[1:] for word in term.split())


def suggest_title(terms, limit=3):
    picked, used = [], set()
    for term in terms:
        parts = set(term.split())
        if parts & used:
            continue
        picked.append(title_case(term))
        used |= parts
        if len(picked) == limit:
            break
    if len(picked) < 2:
        return "".join(picked)
    return ", ".join(picked[:-1]) + " & " + picked[-1]
