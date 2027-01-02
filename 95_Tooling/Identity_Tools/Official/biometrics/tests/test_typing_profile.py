"""
File: biometrics/tests/test_typing_profile.py

Purpose
-------
Tests for biometrics/engine/typing_profile.py: key names are normalised; a typing file is
read line by line, with a header, blanks and comments skipped and every bad line reported;
a stretch of typing becomes running statistics of the log of each hold and key-to-key time
(letter pairs, finger pairs, overall, corrections), with pauses, stuck keys, auto-repeat and
modifiers left out and the order of events not mattering; two stretches merged equal the
stretch typed in one go; a profile is sealed as one attachment and comes back identical; a
stretch is compared with profiles, a profile that has learned too little is not offered, too little
typing is "collecting", and on SIMULATED typists the right one is found, a live Session gets surer as
typing goes on, is never confidently wrong, notices a change of typist, and does not call a
stranger "probably" anyone; and the stored profile holds only numbers -- never the text, never the
order of keys.

Contains 44 test case(s) across 9 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.typing_profile, attachments, photo_library
- biometrics.identity.identity_record
Standard library: hashlib, json, math, random, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- The simulated typist: a personal speed, a personal hold time per key, a personal offset for every pair of keys, personal
  noise and error rate, a drift in overall speed from one sitting to the next, and pauses; text is made of a fixed list of
  common words from a seeded generator. Six typists are enrolled on 1200 keystrokes each and tested on a later sitting.
- Sealing is the in-memory stand-in also used by test_trait_history.py.

Edge cases
----------
- A comma typed as a key (a line beginning ",,") is read as the key "," not as a separator.

Known limitations
-----------------
- Simulated typists drawn from one family of habits: these tests show the method separates such typists and reports its own
  doubt honestly, not how it does on people, keyboards or days (KI-068).

Examples
--------
::

    python -m unittest biometrics.tests.test_typing_profile -v
"""

import hashlib
import json
import math
import random
import string
import unittest
from unittest import mock

from biometrics.engine import attachments, photo_library
from biometrics.engine import typing_profile as tp
from biometrics.identity.identity_record import new_record

KEY = b"k" * 32
WORDS = ("the of and to in is that it was for on are as with his they at be this from have or by one had not but what all were "
         "when we there can an your which their said if do will each about how up out them then she many some so these would "
         "other into has more her two like him see time could no make than first been its who now people my made over did "
         "down only way find use may water long little very after words called just where most know get through back much "
         "before go good new write our used me man too any day same right look think also around another came come work").split()


# ------------------------------------------------------------------ simulated typists
def typist(rng):
    t = {"speed": rng.gauss(math.log(190), 0.28), "hold": rng.gauss(math.log(95), 0.15), "err": rng.uniform(0.01, 0.07),
         "noise_h": rng.uniform(0.18, 0.26), "noise_f": rng.uniform(0.28, 0.40)}
    t["key_hold"] = {k: rng.gauss(0, 0.13) for k in string.ascii_lowercase + " "}
    t["pair"] = {a + b: rng.gauss(0, 0.11) for a in string.ascii_lowercase + " " for b in string.ascii_lowercase + " "}
    return t


def type_text(t, rng, keys, day=0.0, start=0.0, words=None):
    """[(key, down_ms, up_ms)]: about ``keys`` keystrokes of free text typed the way the typist ``t`` does."""
    events, now, previous, count = [], start, " ", 0
    pool = words or WORDS
    while count < keys:
        for ch in " ".join(rng.choice(pool) for _ in range(rng.randint(6, 14))) + " ":
            key = "space" if ch == " " else ch
            flight = math.exp(t["speed"] + day + t["pair"].get(previous + ch, 0) + rng.gauss(0, t["noise_f"]))
            if rng.random() < 0.03:
                flight += rng.uniform(400, 1200)                       # stopping to think
            now += max(20.0, flight)
            hold = math.exp(t["hold"] + t["key_hold"].get(ch, 0) + rng.gauss(0, t["noise_h"]))
            events.append((key, now, now + hold))
            previous, count = ch, count + 1
            if rng.random() < t["err"]:
                now += max(20.0, math.exp(t["speed"] + day + 0.2 + rng.gauss(0, t["noise_f"])))
                events.append(("backspace", now, now + math.exp(t["hold"] + rng.gauss(0, t["noise_h"]))))
                count += 1
    return events


def enrol(t, rng, keys=1200):
    doc = tp.new_doc()
    for sitting in range(2):
        events = type_text(t, rng, keys // 2, day=rng.gauss(0, 0.06), start=sitting * 1e7)
        for k in range(0, len(events), 400):
            doc = tp.learn(doc, tp.summarise(events[k:k + 400]))
    return doc


def _attach(record, filename, data, master_key):
    updated = dict(record)
    updated["attachments"] = dict(record.get("attachments", {}))
    updated["attachments"][filename] = {"payload": {"d": bytes(data).hex(), "k": master_key.hex()},
                                        "original_size_bytes": len(data), "sha256": hashlib.sha256(bytes(data)).hexdigest()}
    return updated


def _extract(record, filename, master_key):
    entry = (record.get("attachments") or {}).get(filename)
    if entry is None or entry["payload"]["k"] != master_key.hex():
        raise attachments.AttachmentError(f"attachment {filename!r} failed to authenticate.")
    return bytes.fromhex(entry["payload"]["d"])


def keys_of(*pairs):
    """Events for a list of (key, flight_ms_before, hold_ms)."""
    events, now = [], 1000.0
    for key, flight, hold in pairs:
        now += flight
        events.append((key, now, now + hold))
    return events


class PopulationCase(unittest.TestCase):
    """Six simulated typists, enrolled once for the class."""

    @classmethod
    def setUpClass(cls):
        rng = random.Random(21)
        cls.typists = [typist(rng) for _ in range(6)]
        cls.strangers = [typist(rng) for _ in range(6)]
        cls.docs = {f"p{i}": enrol(t, rng) for i, t in enumerate(cls.typists)}

    def session_for(self, t, keys, seed, day=0.02, docs=None):
        session = tp.Session(docs or self.docs, "identify")
        for event in type_text(t, random.Random(seed), keys, day=day):
            session.feed(*event)
        return session


class KeysAndFilesTests(unittest.TestCase):
    def test_key_names_are_the_ones_the_profile_keeps(self):
        for raw, kept in (("A", "a"), ("Return", "enter"), ("BackSpace", "backspace"), (" ", "space"), ("Shift_L", "shift"),
                          ("period", "."), ("comma", ","), ("  q ", "q"), ("slash", "/"), ("F5", "f5")):
            self.assertEqual(tp.normalise(raw), kept, raw)
        for bad in ("", "   ", None, 5):
            with self.assertRaises(tp.TypingError):
                tp.normalise(bad)

    def test_a_typing_file_is_read_with_its_header_blanks_and_comments_skipped(self):
        text = "key,down_ms,up_ms\n# a comment\n\na,100,180\nRETURN,300.5,380\n,,500,590\nspace,700,760\n"
        events, problems = tp.parse_csv(text)
        self.assertEqual(events, [("a", 100.0, 180.0), ("enter", 300.5, 380.0), (",", 500.0, 590.0), ("space", 700.0, 760.0)])
        self.assertEqual(problems, [])

    def test_bad_lines_are_reported_and_skipped_not_fatal(self):
        events, problems = tp.parse_csv("a,100,180\nb,200\nc,x,y\nd,300,200\ne,nan,400\nf,500,560\n")
        self.assertEqual([e[0] for e in events], ["a", "f"])
        self.assertEqual(len(problems), 4)
        self.assertTrue(all(p.startswith("line ") for p in problems))
        self.assertIn("line 4", problems[2])                                   # the key that goes up before it goes down

    def test_a_file_is_limited_in_size_and_in_events(self):
        events, problems = tp.parse_csv("".join(f"a,{i * 100},{i * 100 + 50}\n" for i in range(tp.MAX_EVENTS + 50)))
        self.assertEqual(len(events), tp.MAX_EVENTS)
        self.assertIn(f"only the first {tp.MAX_EVENTS} events were read", problems)
        with self.assertRaises(tp.TypingError):
            tp.parse_csv("a,1,2\n" * (tp.MAX_FILE_BYTES // 5))
        with self.assertRaises(tp.TypingError):
            tp.parse_csv(b"a,1,2")


class SummariseTests(unittest.TestCase):
    def test_holds_and_key_to_key_times_become_logs_under_the_right_names(self):
        events = keys_of(("t", 0, 100), ("h", 200, 90), ("e", 220, 110), ("space", 300, 80), ("t", 250, 100), ("h", 240, 95))
        summary = tp.summarise(events)
        features = summary["features"]
        self.assertEqual(summary["keys"], 6)
        self.assertAlmostEqual(features["h:t"][1], math.log(100), places=6)
        self.assertEqual(features["h:t"][0], 2)
        self.assertEqual(features["f:th"][0], 2)                                   # t to h twice
        self.assertAlmostEqual(features["f:th"][1], (math.log(200) + math.log(240)) / 2, places=6)
        self.assertIn("c:L1R1", features)                                          # t (left index) to h (right index)
        self.assertEqual(features["g:flight"][0], 5)
        self.assertEqual(features["g:hold"][0], 6)
        self.assertEqual(features["g:back"], [6, 0.0, 0.0])

    def test_only_the_tracked_pairs_and_keys_get_statistics_of_their_own(self):
        events = keys_of(*[(k, 150, 90) for k in "xqzjxqzj"])
        features = tp.summarise(events)["features"]
        self.assertFalse([n for n in features if n.startswith("f:")])              # none of these is a common pair
        self.assertIn("h:x", features)
        self.assertTrue([n for n in features if n.startswith("c:")])               # but the fingers are known

    def test_a_pause_a_key_left_down_and_a_repeat_are_not_timings(self):
        events = keys_of(("a", 0, 80), ("b", 150, 80), ("c", 5000, 80), ("d", 150, 3000), ("e", 150, 80))
        summary = tp.summarise(events)
        self.assertEqual(summary["keys"], 4)                                       # the 3 s hold is dropped
        self.assertEqual(summary["features"]["g:flight"][0], 2)                    # a-b and c-e; the 5 s gap before c is a pause
        repeat = [("a", 100.0, 400.0), ("a", 300.0, 420.0), ("b", 500.0, 580.0)]   # the second a went down before the first came up
        self.assertEqual(tp.summarise(repeat)["keys"], 2)

    def test_modifiers_are_not_keystrokes_and_backspace_is_a_rate(self):
        events = keys_of(("shift", 0, 200), ("a", 100, 80), ("backspace", 150, 80), ("b", 150, 80), ("backspace", 150, 80))
        summary = tp.summarise(events)
        self.assertEqual(summary["keys"], 4)
        n, rate, m2 = summary["features"]["g:back"]
        self.assertEqual((n, rate), (4, 0.5))
        self.assertAlmostEqual(m2, 4 * 0.5 * 0.5)
        self.assertNotIn("h:shift", summary["features"])

    def test_the_order_events_arrive_in_does_not_matter(self):
        events = type_text(typist(random.Random(1)), random.Random(2), 200)
        shuffled = list(events)
        random.Random(3).shuffle(shuffled)
        self.assertEqual(tp.summarise(events), tp.summarise(shuffled))

    def test_nothing_typed_gives_nothing(self):
        self.assertEqual(tp.summarise([]), {"features": {}, "keys": 0})
        self.assertEqual(tp.summarise(keys_of(("a", 0, 0.2))), {"features": {}, "keys": 0})

    def test_a_malformed_event_is_an_error_not_a_guess(self):
        for bad in ([("a", 1)], [("a", "x", 5)], [("a", float("nan"), 5)], [(None, 1, 2)], [("a", 1, float("inf"))], ["ab"]):
            with self.subTest(bad=bad):
                with self.assertRaises(tp.TypingError):
                    tp.summarise(bad)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.record = new_record("ana-1", "Ana Lopez", "d")
        self.events = type_text(typist(random.Random(4)), random.Random(5), 600)

    def test_two_halves_merged_are_the_whole_typed_at_once(self):
        whole = tp.summarise(self.events)["features"]
        half = len(self.events) // 2
        doc = tp.learn(tp.learn(tp.new_doc(), tp.summarise(self.events[:half])), tp.summarise(self.events[half:]))
        self.assertTrue(set(whole) >= set(doc["features"]))
        for name in ("g:flight", "g:hold", "h:e", "f:th"):
            n, mean, m2 = doc["features"][name]
            self.assertLessEqual(abs(n - whole[name][0]), 1, name)                   # a key-to-key time across the join is lost
            self.assertAlmostEqual(mean, whole[name][1], delta=0.02)
            self.assertAlmostEqual(m2, whole[name][2], delta=0.08 * whole[name][2] + 0.5)

    def test_learning_keeps_a_count_and_does_not_change_the_profile_it_was_given(self):
        before = tp.new_doc()
        after = tp.learn(before, tp.summarise(self.events), clock=lambda: 1800000000)
        self.assertEqual(before, tp.new_doc())
        self.assertEqual((after["keys"], after["stretches"], after["updated"]), (tp.summarise(self.events)["keys"], 1, 1800000000))
        again = tp.learn(after, tp.summarise(self.events))
        self.assertEqual((again["keys"], again["stretches"]), (2 * after["keys"], 2))

    def test_a_statistic_with_too_many_values_is_scaled_back_so_the_profile_keeps_adapting(self):
        summary = tp.summarise(self.events)
        doc = tp.new_doc()
        for _ in range(60):
            doc = tp.learn(doc, summary)
        for name, (n, _mean, _m2) in doc["features"].items():
            self.assertLessEqual(n, tp.MAX_N, name)
        self.assertEqual(doc["features"]["g:flight"][0], tp.MAX_N)

    def test_a_profile_is_sealed_as_one_attachment_and_comes_back_identical(self):
        doc = tp.learn(tp.new_doc(), tp.summarise(self.events))
        record = tp.save(self.record, doc, KEY)
        self.assertEqual(list(record["attachments"]), [tp.ATTACHMENT])
        self.assertEqual(tp.load(record, KEY), doc)
        self.assertNotIn(tp.ATTACHMENT, self.record.get("attachments", {}))
        self.assertEqual(photo_library.list_parts(record), [])                    # never listed as a picture
        self.assertEqual(tp.load(self.record, KEY), tp.new_doc())

    def test_a_wrong_key_a_damaged_profile_or_a_foreign_document_is_an_error(self):
        record = tp.save(self.record, tp.learn(tp.new_doc(), tp.summarise(self.events)), KEY)
        for bad in (b"{not json", b'{"format": "other"}', json.dumps({"format": tp.FORMAT, "keys": 1, "features": {"g:hold": [1, 2]}}).encode(),
                    json.dumps({"format": tp.FORMAT, "keys": 1, "features": {"g:hold": [1, 2, float("nan")]}}).encode(),
                    json.dumps({"format": tp.FORMAT, "keys": True, "features": {}}).encode(),
                    json.dumps({"format": tp.FORMAT, "keys": 1, "features": {"g:hold": [-1, 2, 3]}}).encode()):
            with self.subTest(bad=bad[:40]):
                with self.assertRaises(tp.TypingError):
                    tp.load(_attach(record, tp.ATTACHMENT, bad, KEY), KEY)
        with self.assertRaises(tp.TypingError):
            tp.load(record, b"j" * 32)
        with self.assertRaises(tp.TypingError):
            tp.save(self.record, {"format": "other"}, KEY)

    def test_the_stored_profile_holds_only_numbers_never_the_text_or_the_order_of_keys(self):
        secret = ["xylophone", "quizzical", "jackfruit", "zephyr"] * 4
        events = type_text(typist(random.Random(8)), random.Random(9), 500, words=secret)
        doc = tp.learn(tp.new_doc(), tp.summarise(events))
        text = json.dumps(doc)
        for word in secret:
            self.assertNotIn(word, text)
            self.assertNotIn(word[:5], text)
        for name, stat in doc["features"].items():
            self.assertRegex(name, r"^(h:[a-z]|h:(space|backspace|enter)|f:[a-z]{2}|c:[LRT][1-4]?[LRT][1-4]?|g:(hold|flight|back))$")
            self.assertTrue(all(isinstance(v, (int, float)) for v in stat))
            if name.startswith("f:"):
                self.assertIn(name[2:], tp.TOP_DIGRAPHS)
        self.assertEqual(sorted(doc), ["features", "format", "keys", "stretches", "updated"])
        self.assertLess(len(text), 12000)


class IdentifyTests(PopulationCase):
    def test_a_stretch_too_short_or_profiles_too_young_are_collecting_not_guessing(self):
        short = tp.summarise(type_text(self.typists[0], random.Random(1), tp.MIN_KEYS - 20))
        self.assertEqual(tp.identify(short, self.docs)["status"], "collecting")
        young = {"p0": tp.learn(tp.new_doc(), tp.summarise(type_text(self.typists[0], random.Random(2), 100)))}
        self.assertEqual(tp.identify(tp.summarise(type_text(self.typists[0], random.Random(3), 200)), young)["status"], "collecting")
        self.assertEqual(tp.identify(tp.summarise(type_text(self.typists[0], random.Random(3), 200)), {})["status"], "collecting")

    def test_the_right_typist_is_found_on_a_later_sitting(self):
        right = 0
        for i, t in enumerate(self.typists):
            result = tp.identify(tp.summarise(type_text(t, random.Random(100 + i), 400, day=0.03)), self.docs)
            right += result["best"] == f"p{i}"
            self.assertAlmostEqual(sum(result["posterior"].values()), 1.0, places=6)
            self.assertGreater(result["used"], 30)
        self.assertGreaterEqual(right, 5)

    def test_a_genuine_stretch_fits_its_profile_better_than_a_strangers_does(self):
        genuine, stranger = [], []
        for i, t in enumerate(self.typists):
            summary = tp.summarise(type_text(t, random.Random(200 + i), 400, day=0.03))
            genuine.append(tp.identify(summary, self.docs)["z"])
        for i, t in enumerate(self.strangers):
            stranger.append(tp.identify(tp.summarise(type_text(t, random.Random(300 + i), 400, day=0.03)), self.docs)["z"])
        self.assertLess(max(genuine), tp.Z_UNKNOWN)
        self.assertGreater(sum(stranger) / 6.0, sum(genuine) / 6.0 + 0.25)

    def test_compare_reports_the_features_it_used_and_their_distances(self):
        summary = tp.summarise(type_text(self.typists[0], random.Random(5), 400))
        fit = tp.compare(summary, self.docs["p0"])
        self.assertGreater(fit["used"], 30)
        self.assertEqual(len(fit["features"]), fit["used"])
        self.assertLess(fit["z"], 1.2)
        other = tp.compare(summary, self.docs["p3"])
        self.assertGreater(other["z"], fit["z"])
        self.assertLess(other["ll"], fit["ll"])
        only = tp.compare(summary, self.docs["p0"], {"g:flight", "g:hold"})
        self.assertEqual(only["used"], 2)

    def test_a_profile_is_not_judged_on_a_statistic_it_has_too_few_values_of(self):
        summary = tp.summarise(type_text(self.typists[0], random.Random(6), 300))
        thin = json.loads(json.dumps(self.docs["p0"]))
        for name in list(thin["features"]):
            if name.startswith("f:"):
                thin["features"][name][0] = tp.MIN_PROFILE_N - 1
        self.assertFalse([n for n in tp.compare(summary, thin)["features"] if n.startswith("f:")])

    def test_profiles_are_compared_only_on_what_they_all_have(self):
        sparse = json.loads(json.dumps(self.docs["p1"]))
        for name in [n for n in sparse["features"] if n.startswith("f:")]:
            del sparse["features"][name]
        summary = tp.summarise(type_text(self.typists[0], random.Random(7), 400))
        full = tp.identify(summary, self.docs)["used"]
        result = tp.identify(summary, dict(self.docs, p1=sparse))
        self.assertLess(result["used"], full)                                      # the letter pairs one profile lacks are left out for all
        self.assertGreater(result["used"], 8)
        self.assertEqual(sorted(result["ll"]), sorted(self.docs))


class SessionTests(PopulationCase):
    def test_a_session_needs_a_known_mode_and_a_profile_to_learn_into(self):
        for args in (("bogus",), ("learn",), ("learn", None)):
            with self.assertRaises(tp.TypingError):
                tp.Session(self.docs, *args)

    def test_learning_builds_a_profile_and_says_how_much_more_it_needs(self):
        session = tp.Session({}, "learn", "new")
        for event in type_text(self.typists[0], random.Random(1), 150):
            session.feed(*event)
        status = session.status()
        self.assertEqual(status["mode"], "learn")
        self.assertIn("more before it can be recognised", status["text"])
        self.assertGreater(status["needed"], 0)
        self.assertGreater(session.docs["new"]["keys"], 100)
        for event in type_text(self.typists[0], random.Random(2), 300):
            session.feed(*event)
        self.assertNotIn("more before", session.status()["text"])
        self.assertEqual(session.status()["needed"], 0)

    def test_with_nobody_learned_it_says_to_learn_first(self):
        session = tp.Session({}, "identify")
        self.assertIn("learn some first", session.status()["text"])

    def test_it_is_collecting_until_the_first_stretch_and_then_says_who(self):
        session = tp.Session(self.docs, "identify")
        events = type_text(self.typists[2], random.Random(11), 400, day=0.02)
        for event in events[:50]:
            session.feed(*event)
        self.assertTrue(session.status()["text"].startswith("collecting"))
        for event in events[50:]:
            session.feed(*event)
        status = session.status()
        self.assertEqual(max(status["posterior"], key=status["posterior"].get), "p2")
        self.assertIn("p2", status["text"])

    def test_it_gets_surer_as_typing_goes_on_and_is_never_confidently_wrong(self):
        wrong = 0
        for i, t in enumerate(self.typists):
            session = tp.Session(self.docs, "identify")
            shares = []
            for n, event in enumerate(type_text(t, random.Random(400 + i), 600, day=0.02), 1):
                session.feed(*event)
                if n % tp.BATCH_KEYS == 0 and session.evidence.stretches:
                    shares.append(session.evidence.posterior().get(f"p{i}", 0.0))
                    best = session.status()["best"]
                    wrong += best is not None and best != f"p{i}"
            self.assertGreaterEqual(shares[-1], shares[0] - 0.05, (i, shares))
        self.assertEqual(wrong, 0)

    def test_the_right_typist_is_named_probably_after_enough_typing(self):
        said = 0
        for i, t in enumerate(self.typists):
            session = tp.Session(self.docs, "identify")
            for event in type_text(t, random.Random(500 + i), 500, day=0.02):
                session.feed(*event)
            said += session.status()["best"] == f"p{i}"
        self.assertGreaterEqual(said, 5)

    def test_a_change_of_typist_is_noticed_within_a_few_stretches(self):
        session = tp.Session(self.docs, "identify")
        for event in type_text(self.typists[0], random.Random(21), 500, day=0.02):
            session.feed(*event)
        first = session.evidence.posterior()
        self.assertEqual(max(first, key=first.get), "p0")
        for event in type_text(self.typists[4], random.Random(22), 1000, day=0.02, start=1e6):
            session.feed(*event)
        later = session.evidence.posterior()
        self.assertEqual(max(later, key=later.get), "p4")

    def test_a_stranger_is_not_called_probably_someone_and_is_often_called_unknown(self):
        probably = unknown = 0
        for i, t in enumerate(self.strangers):
            session = tp.Session(self.docs, "identify")
            for event in type_text(t, random.Random(600 + i), 500, day=0.02):
                session.feed(*event)
            status = session.status()
            probably += status["best"] is not None
            unknown += "not like any profile" in status["text"]
        self.assertLessEqual(probably, 1)
        self.assertGreaterEqual(unknown, 2)

    def test_the_session_keeps_only_the_current_stretch_of_events(self):
        session = tp.Session(self.docs, "identify")
        for event in type_text(self.typists[0], random.Random(31), 450):
            session.feed(*event)
        self.assertLess(len(session.events), tp.BATCH_KEYS + 10)


class EvidenceTests(unittest.TestCase):
    def test_evidence_adds_up_with_the_older_counting_less_and_can_be_reset(self):
        evidence = tp.Evidence(decay=0.5)
        evidence.add({"a": 0.0, "b": -10.0})
        self.assertAlmostEqual(evidence.posterior()["a"] + evidence.posterior()["b"], 1.0)
        self.assertGreater(evidence.posterior()["a"], 0.9)
        for _ in range(6):
            evidence.add({"a": -10.0, "b": 0.0})
        self.assertGreater(evidence.posterior()["b"], 0.99)
        self.assertEqual(evidence.stretches, 7)
        evidence.reset()
        self.assertEqual((evidence.posterior(), evidence.stretches), ({}, 0))

    def test_a_profile_appearing_late_starts_from_nothing_and_is_not_favoured(self):
        evidence = tp.Evidence()
        evidence.add({"a": -3.0})
        evidence.add({"a": -3.0, "b": -3.0})
        self.assertGreater(evidence.posterior()["a"], evidence.posterior()["b"] - 1e-9)


class ChangeOfTypistTests(PopulationCase):
    def test_three_stretches_that_name_someone_else_with_certainty_replace_the_old_evidence(self):
        evidence = tp.Evidence()
        for _ in range(8):
            evidence.add({"a": 0.0, "b": -30.0})                      # a long stretch of typing that is a's
        self.assertGreater(evidence.posterior()["a"], 0.99)
        self.assertEqual(evidence.changes, 0)
        for _ in range(tp.RECENT_STRETCHES):
            evidence.add({"a": -30.0, "b": 0.0})                      # then b's, each stretch as clear as a's were
        self.assertEqual(evidence.changes, 1)
        self.assertGreater(evidence.posterior()["b"], 0.99)

    def test_a_single_stretch_is_never_a_change_and_a_faint_lead_is_not_a_clear_winner(self):
        evidence = tp.Evidence()
        for _ in range(8):
            evidence.add({"a": 0.0, "b": -30.0})
        evidence.add({"a": -30.0, "b": 0.0})
        self.assertEqual(evidence.changes, 0)                          # one stretch of someone else, however clear, is not a change:
        self.assertGreater(evidence.posterior()["a"], evidence.posterior()["b"])     # the window is the last three, judged together
        faint = tp.Evidence()
        for _ in range(8):
            faint.add({"a": 0.0, "b": -30.0})
        for _ in range(tp.RECENT_STRETCHES):
            faint.add({"a": -0.4, "b": 0.0})                           # b ahead each time, but by too little to be certain of it
        self.assertEqual(faint.changes, 0)
        self.assertGreater(faint.posterior()["a"], faint.posterior()["b"])

    def test_a_profile_that_is_in_only_some_of_the_recent_stretches_does_not_trigger_a_change(self):
        evidence = tp.Evidence()
        for _ in range(8):
            evidence.add({"a": 0.0, "b": -30.0})
        for _ in range(tp.RECENT_STRETCHES):
            evidence.add({"b": 0.0, "c": 0.0})                         # a is not compared in these: nothing to say a lost to b
        self.assertEqual(evidence.changes, 0)

    def test_a_reset_forgets_the_recent_stretches_and_the_count_of_changes(self):
        evidence = tp.Evidence()
        for _ in range(8):
            evidence.add({"a": 0.0, "b": -30.0})
        for _ in range(3):
            evidence.add({"a": -30.0, "b": 0.0})
        evidence.reset()
        self.assertEqual((evidence.total, evidence.recent, evidence.changes, evidence.stretches), ({}, [], 0, 0))

    def test_the_same_typist_for_a_long_time_is_never_taken_for_a_change(self):
        changes = stretches = 0
        for i, t in enumerate(self.typists):
            session = self.session_for(t, 2000, 7000 + i)
            changes += session.evidence.changes
            stretches += session.evidence.stretches
            posterior = session.evidence.posterior()
            self.assertEqual(max(posterior, key=posterior.get), f"p{i}")
        self.assertEqual(changes, 0)
        self.assertGreaterEqual(stretches, 6 * 15)

    def test_a_real_change_of_typist_is_followed_in_a_few_hundred_keys_from_either_starting_point(self):
        for first, second in ((0, 1), (2, 3), (4, 5)):
            for before in (500, 1500):
                session = tp.Session(self.docs, "identify")
                for event in type_text(self.typists[first], random.Random(31 + first), before, day=0.02):
                    session.feed(*event)
                named_after = None
                for n, event in enumerate(type_text(self.typists[second], random.Random(32 + first), 1500, day=0.02, start=1e6), 1):
                    session.feed(*event)
                    posterior = session.evidence.posterior()
                    if n % 50 == 0 and max(posterior, key=posterior.get) == f"p{second}" and posterior[f"p{second}"] >= 0.9:
                        named_after = n
                        break
                with self.subTest(first=first, second=second, before=before):
                    self.assertIsNotNone(named_after)
                    self.assertLessEqual(named_after, 600)
                    self.assertGreaterEqual(session.evidence.changes, 1)


class FlushTests(PopulationCase):
    def test_learning_takes_up_a_batch_as_small_as_the_least_that_can_be_learned_from(self):
        self.assertEqual(tp.LEARN_BATCH, tp.MIN_KEYS)
        session = tp.Session({}, "learn", "new")
        for event in type_text(self.typists[0], random.Random(1), 130):
            session.feed(*event)
        self.assertEqual(session.docs["new"]["keys"], 2 * tp.LEARN_BATCH)          # two whole batches; ten keys waiting

    def test_flushing_learns_what_is_left_when_it_reaches_the_floor_and_drops_it_when_it_does_not(self):
        session = tp.Session({}, "learn", "new")
        events = type_text(self.typists[0], random.Random(2), 160)
        for event in events[:tp.LEARN_BATCH + tp.LEARN_FLOOR - 1]:
            session.feed(*event)
        whole = session.docs["new"]["keys"]                                       # keystrokes are counted as usable ones: a few events are not
        self.assertTrue(tp.LEARN_BATCH - 5 <= whole <= tp.LEARN_BATCH)
        session.flush()                                                           # nine are under the floor: too few to say anything
        self.assertEqual(session.docs["new"]["keys"], whole)
        for event in events[tp.LEARN_BATCH + tp.LEARN_FLOOR - 1:tp.LEARN_BATCH + 25]:
            session.feed(*event)
        session.flush()                                                           # sixteen more (the nine before were dropped): over the floor, learned
        learned = session.docs["new"]["keys"] - whole
        self.assertTrue(12 <= learned <= 16, learned)
        before = session.docs["new"]["keys"]
        session.flush()
        self.assertEqual(session.docs["new"]["keys"], before)                     # nothing is learned twice

    def test_identifying_still_works_a_batch_of_a_hundred_at_a_time(self):
        session = tp.Session(self.docs, "identify")
        events = type_text(self.typists[1], random.Random(3), 150, day=0.02)
        for event in events[:tp.BATCH_KEYS - 1]:
            session.feed(*event)
        self.assertEqual(session.evidence.stretches, 0)
        session.feed(*events[tp.BATCH_KEYS - 1])
        self.assertEqual(session.evidence.stretches, 1)


class LinesTests(unittest.TestCase):
    def test_a_profile_is_described_in_plain_words(self):
        doc = tp.learn(tp.new_doc(), tp.summarise(type_text(typist(random.Random(3)), random.Random(4), 400)))
        text = "\n".join(tp.summary_lines(doc))
        for wanted in ("keystrokes over 1 stretch", "typical gap between keys", "typical time a key is held", "corrections", "letter pairs"):
            self.assertIn(wanted, text)
        self.assertIn("more needed", "\n".join(tp.summary_lines(tp.new_doc())))
        more = tp.learn(doc, tp.summarise(type_text(typist(random.Random(3)), random.Random(6), 400)))
        self.assertGreaterEqual(more["keys"], tp.IDENTIFY_KEYS)
        self.assertIn("ready to recognise", "\n".join(tp.summary_lines(more)))


if __name__ == "__main__":
    unittest.main()
