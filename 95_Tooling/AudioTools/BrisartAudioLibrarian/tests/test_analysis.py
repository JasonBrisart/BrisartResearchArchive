"""
Brisart File Organizer — tests for analysis/*.

Purpose:
    Verifies tokenizing, keyword weighting, title wording, highlight
    selection, your-group rules and topic clustering.

Communication / relationships:
    Exercises analysis/text.py, keywords.py, highlights.py and groups.py.

Settings / parameters:
    Uses small hand-written token lists so expected results are obvious.

Edge cases:
    Covers overlapping rule terms, malformed rule lines, a one-recording
    library, and an impossible clustering threshold.

Known limitations:
    Does not judge title quality on real transcripts.

Examples:
    python -m unittest discover -s tests
"""

import unittest

import helpers  # noqa: F401

from analysis.groups import cluster, label_clusters, match_rules, parse_rules, unit_vector
from analysis.highlights import highlights
from analysis.keywords import inverse_document_frequency, suggest_title, term_counts, top_terms, weigh
from analysis.text import is_content, tokenize
from transcription.transcript import Transcript, Word


class TextTests(unittest.TestCase):
    def test_tokenize_lowercases_and_drops_possessive(self):
        self.assertEqual(tokenize("Yeah, BCC's compiler’s DONE"), ["yeah", "bcc", "compiler", "done"])

    def test_fillers_and_profanity_are_not_content(self):
        for word in ("basically", "gonna", "fucking", "unk", "don't", "ok", "42"):
            self.assertFalse(is_content(word), word)
        self.assertTrue(is_content("compiler"))


class KeywordTests(unittest.TestCase):
    def test_phrases_need_two_occurrences(self):
        counts = term_counts(tokenize("offline tools offline tools research labs"))
        self.assertIn("offline tools", counts)
        self.assertNotIn("research labs", counts)

    def test_terms_shared_by_every_recording_rank_lower(self):
        a = term_counts(tokenize("podcast compiler compiler"))
        b = term_counts(tokenize("podcast pasta pasta"))
        scores = weigh(a, inverse_document_frequency([a, b]))
        self.assertGreater(scores["compiler"], scores["podcast"])

    def test_single_recording_library_still_scores(self):
        a = term_counts(tokenize("compiler compiler parser"))
        self.assertTrue(weigh(a, inverse_document_frequency([a])))

    def test_min_count_drops_one_off_words(self):
        a = term_counts(tokenize("compiler compiler mishearing"))
        self.assertNotIn("mishearing", weigh(a, inverse_document_frequency([a]), min_count=2))

    def test_top_terms_skip_words_inside_chosen_phrases(self):
        scores = {"compiler design": 5.0, "compiler": 4.0, "pricing": 3.0}
        self.assertEqual(top_terms(scores), ["compiler design", "pricing"])

    def test_title_wording(self):
        self.assertEqual(suggest_title(["compiler design", "lab pricing", "offline tools", "extra"]),
                         "Compiler Design, Lab Pricing & Offline Tools")
        self.assertEqual(suggest_title(["compiler", "compiler design", "pricing"]), "Compiler & Pricing")
        self.assertEqual(suggest_title(["solo"]), "Solo")
        self.assertEqual(suggest_title([]), "")


class HighlightTests(unittest.TestCase):
    def test_densest_separate_windows_are_chosen_in_time_order(self):
        words, t = [], 0.0
        segments = ["weather chat nothing much"] * 3 + ["compiler parser bytecode compiler"] + \
                   ["weather chat nothing much"] * 3 + ["pricing labs pricing subscription"]
        for segment in segments:
            for token in (segment + " filler words here today").split():
                words.append(Word(token, t, t + 0.5))
                t += 2.5
        scores = {"compiler": 3, "parser": 3, "bytecode": 3, "pricing": 3, "labs": 2, "subscription": 2}
        result = highlights(Transcript("sidecar", words), scores, count=2)
        self.assertEqual(len(result), 2)
        self.assertIn("compiler", result[0]["text"])
        self.assertIn("pricing", result[1]["text"])
        self.assertLess(result[0]["start"], result[1]["start"])

    def test_empty_transcript_has_no_highlights(self):
        self.assertEqual(highlights(Transcript("sidecar", []), {}), [])


class GroupTests(unittest.TestCase):
    def test_rules_parse_and_report_bad_lines(self):
        rules, problems = parse_rules("# comment\nGuests/Sarah Chen: voice:Sarah Chen, sarah chen\n"
                                      "broken line\n: x\nSeries: tag:Lab Diaries\n")
        self.assertEqual([r.group for r in rules], ["Guests/Sarah Chen", "Series"])
        self.assertEqual((rules[0].voices, rules[0].phrases, rules[1].tags),
                         (["Sarah Chen"], [("sarah", "chen")], ["lab diaries"]))
        self.assertEqual(len(problems), 2)
        self.assertIn("line 3", problems[0])

    def test_overlapping_terms_count_each_mention_once(self):
        rules, _ = parse_rules("Guests/Sarah: sarah, sarah chen")
        tokens = tokenize("today sarah chen joins and sarah chen talks")
        self.assertEqual(match_rules(tokens, rules), [("Guests/Sarah", "2 mentions")])
        self.assertEqual(match_rules(tokens, rules, min_mentions=3), [])

    def test_voice_tag_and_filename_terms(self):
        rules, _ = parse_rules("Guests/Sarah: voice:Sarah Chen\nSeries/Diaries: tag:diaries\nTopics/BCC: bcc")
        self.assertEqual(match_rules([], rules, voices=["sarah chen"]), [("Guests/Sarah", "voice: Sarah Chen")])
        self.assertEqual(match_rules([], rules, tag_text="Lab Diaries #4"), [("Series/Diaries", "tag: diaries")])
        self.assertEqual(match_rules([], rules, name_tokens=tokenize("ep12 bcc update")),
                         [("Topics/BCC", "filename/tags")])
        self.assertEqual(match_rules(tokenize("bcc is great"), rules), [])

    def test_similar_recordings_cluster_and_get_a_label(self):
        vectors = [unit_vector(s) for s in (
            {"compiler": 3, "parser": 2, "bytecode": 1},
            {"compiler": 2, "parser": 3, "syntax": 1},
            {"pasta": 3, "sauce": 2},
            {"pasta": 2, "sauce": 3, "garlic": 1},
            {"weather": 1},
        )]
        clusters = cluster(vectors, 0.18)
        self.assertEqual(clusters, [[0, 1], [2, 3], [4]])
        labels = label_clusters(vectors, clusters)
        self.assertEqual(labels[0], "Compiler & Parser")
        self.assertIsNone(labels[2])
        self.assertEqual(cluster(vectors, 1.01), [[0], [1], [2], [3], [4]])


if __name__ == "__main__":
    unittest.main()
