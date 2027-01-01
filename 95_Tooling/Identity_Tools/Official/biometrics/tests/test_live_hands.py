"""
File: biometrics/tests/test_live_hands.py

Purpose
-------
Tests for live_identify.identify_hands() and for what live identification asks
of verification: a hand is read as a hand shape and a palm print, each against
the profiles that have it enrolled; the readings for one profile are combined by
fusion, so one good reading cannot carry a clearly wrong one; a hand matches by
its print, or -- when it matched nobody -- is taken to be the owner of the
face it is beside, and says which; a hand that matched one profile beside a
face that matched another is flagged; two profiles about equally close are
"ambiguous"; a hand nobody has enrolled a reader for is "not_enrolled", a
hand that could not be read says why; only the parts ticked are read; a hand
held from an earlier search is skipped; nothing is a replay for a hand, and for
a face part only a frame whose features are exactly a stored capture's is
(1.56.0 stopped Live View refusing a still subject's next frame as a replay).

Contains 24 test case(s) across 2 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.live_identify, hand_finder, verification
Standard library: unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- hand_finder.hand_crops() and live_identify._identify_crop() are replaced by
  stand-ins so no picture is drawn and no sealed template is opened: the
  stand-in _identify_crop returns the score set for each (modality, profile).
- Thresholds are the ones the readers use: palm print 0.42, hand shape 0.32.

Edge cases
----------
- A face is "near" a hand when hand_finder.associate() says so; the tests use
  a face and hands placed to be clearly near, clearly far, or between two faces.

Known limitations
-----------------
- The fusion used is the uncalibrated margin rule; these tests say nothing
  about how often a real hand scores as these do.
- Nothing here opens a real sealed template; that needs 97_Encryption.

Examples
--------
::

    python -m unittest biometrics.tests.test_live_hands -v
"""

import unittest
from unittest import mock

from biometrics.engine import hand_finder, live_identify, verification

THRESHOLDS = {"palmprint": 0.42, "hand_geometry": 0.32}
CROPS = {"hand_geometry": (4, 4, bytes(16)), "palmprint": (4, 4, bytes(range(16)))}
FACE = (200, 80, 280, 180)


def _hand(number=1, x=300, y=330, palm=70, held=False):
    return (number, {"box": (x - 60, y - 100, x + 60, y + 60), "centre": (x, y), "radius": palm / 2,
                     "palm_width": palm, "angle": -1.5, "fingers": 4, "thumb": "left", "tips": [], "held": held})


def _record(identity_id, label, *modalities):
    return {"identity_id": identity_id, "label": label, "templates": {m: {} for m in modalities}}


def _crop_result(scores):
    """A stand-in for _identify_crop: ``scores`` maps (modality, identity id) -> score."""
    calls = []

    def fake(box, w, h, pixels, records, master_key, modality="face", replays="exact"):
        calls.append({"modality": modality, "records": [r["identity_id"] for r in records], "replays": replays})
        found = []
        for record in records:
            score = scores.get((modality, record["identity_id"]))
            if score is not None:
                found.append({"identity_id": record["identity_id"], "label": record["label"], "score": score,
                              "percent": int(score * 100), "threshold": THRESHOLDS[modality],
                              "matched": score >= THRESHOLDS[modality], "regions": {}})
        found.sort(key=lambda item: item["score"], reverse=True)
        return {"box": box, "results": found, "best": found[0] if found else None,
                "decision": "match" if any(f["matched"] for f in found) else "no_match", "skipped": []}
    fake.calls = calls
    return fake


def _run(scores, records, hands=None, faces=None, people=None, parts=None, crops=None, notes=None):
    fake = _crop_result(scores)
    with mock.patch.object(live_identify, "_identify_crop", fake), \
            mock.patch.object(hand_finder, "hand_crops", return_value=(dict(CROPS if crops is None else crops), notes or {})):
        found = live_identify.identify_hands({}, hands if hands is not None else [_hand()], records, b"k" * 32,
                                             parts=parts, faces=faces, people=people)
    return found, fake


ANA = _record("ana", "Ana Lopez", "palmprint", "hand_geometry")
BEA = _record("bea", "Bea Ruiz", "palmprint", "hand_geometry")


class IdentifyHandsTests(unittest.TestCase):
    def test_both_readings_matching_one_profile_is_a_match_by_print(self):
        found, _ = _run({("palmprint", "ana"): 0.70, ("hand_geometry", "ana"): 0.60,
                         ("palmprint", "bea"): 0.10, ("hand_geometry", "bea"): 0.05}, [ANA, BEA])
        (hand,) = found
        self.assertEqual((hand["decision"], hand["owner"], hand["by"], hand["conflict"]), ("match", "ana", "print", False))
        self.assertEqual(hand["best"]["label"], "Ana Lopez")
        self.assertEqual(hand["best"]["percent"], 70)                 # the strongest reading's percentage
        self.assertEqual({r["modality"] for r in hand["regions"]}, {"palmprint", "hand_geometry"})

    def test_a_clearly_wrong_reading_outweighs_a_good_one(self):
        found, _ = _run({("palmprint", "ana"): 0.50, ("hand_geometry", "ana"): 0.02}, [ANA])
        self.assertEqual(found[0]["decision"], "no_match")
        self.assertIsNone(found[0]["owner"])

    def test_a_clearly_wrong_palm_print_outweighs_a_good_hand_shape(self):
        found, _ = _run({("palmprint", "ana"): 0.02, ("hand_geometry", "ana"): 0.60}, [ANA])
        self.assertEqual(found[0]["decision"], "no_match")
        self.assertIsNone(found[0]["owner"])

    def test_a_profile_with_only_one_reader_enrolled_is_judged_on_that_reader(self):
        palm_only = _record("cal", "Cal Moore", "palmprint")
        found, fake = _run({("palmprint", "cal"): 0.55}, [palm_only])
        self.assertEqual((found[0]["decision"], found[0]["owner"]), ("match", "cal"))
        shape_calls = [c for c in fake.calls if c["modality"] == "hand_geometry"]
        self.assertEqual(shape_calls, [])                             # nobody has a hand shape: nothing to compare
        self.assertEqual({r["modality"]: r["decision"] for r in found[0]["regions"]},
                         {"hand_geometry": "not_enrolled", "palmprint": "match"})

    def test_two_profiles_about_equally_close_are_ambiguous_and_nobody_owns_the_hand(self):
        found, _ = _run({("palmprint", "ana"): 0.60, ("hand_geometry", "ana"): 0.50,
                         ("palmprint", "bea"): 0.59, ("hand_geometry", "bea"): 0.49}, [ANA, BEA])
        self.assertEqual(found[0]["decision"], "ambiguous")
        self.assertIsNone(found[0]["owner"])

    def test_the_hand_only_reaches_the_profiles_that_have_the_reader(self):
        _, fake = _run({("palmprint", "ana"): 0.6}, [ANA, _record("dee", "Dee", "face")])
        for call in fake.calls:
            self.assertEqual(call["records"], ["ana"])

    def test_no_reading_of_a_hand_is_ever_checked_for_replays(self):
        _, fake = _run({("palmprint", "ana"): 0.6, ("hand_geometry", "ana"): 0.6}, [ANA])
        self.assertTrue(fake.calls)
        self.assertEqual({c["replays"] for c in fake.calls}, {"none"})

    def test_a_hand_matching_nobody_beside_a_face_that_matched_is_that_faces_hand_by_position(self):
        people = {1: {"decision": "match", "best": {"identity_id": "bea", "label": "Bea Ruiz"}}}
        found, _ = _run({("palmprint", "ana"): 0.10, ("hand_geometry", "ana"): 0.05}, [ANA], faces=[(1, FACE)], people=people)
        (hand,) = found
        self.assertEqual((hand["decision"], hand["owner"], hand["by"], hand["slot"]), ("no_match", "bea", "position", 1))
        self.assertEqual(hand["owner_label"], "Bea Ruiz")

    def test_a_hand_nobody_enrolled_a_reader_for_beside_a_matched_face_is_its_owners_by_position(self):
        people = {1: {"decision": "match", "best": {"identity_id": "ana", "label": "Ana Lopez"}}}
        found, _ = _run({}, [_record("ana", "Ana Lopez", "face")], faces=[(1, FACE)], people=people)
        self.assertEqual((found[0]["decision"], found[0]["owner"], found[0]["by"]), ("not_enrolled", "ana", "position"))

    def test_a_hand_that_could_not_be_read_says_why_and_can_still_belong_by_position(self):
        people = {1: {"decision": "match", "best": {"identity_id": "ana", "label": "Ana Lopez"}}}
        found, _ = _run({}, [ANA], faces=[(1, FACE)], people=people, crops={},
                        notes={"palmprint": "palm too small to read its lines -- come closer",
                               "hand_geometry": "thumb not showing -- spread the thumb out"})
        (hand,) = found
        self.assertEqual((hand["decision"], hand["owner"], hand["by"]), ("no_reading", "ana", "position"))
        self.assertIn("come closer", hand["reasons"]["palmprint"])
        self.assertTrue(all(r["decision"] == "no_reading" for r in hand["regions"]))
        self.assertIn("come closer", next(r for r in hand["regions"] if r["modality"] == "palmprint")["reason"])

    def test_a_hand_whose_print_says_one_person_beside_another_persons_face_is_flagged(self):
        people = {1: {"decision": "match", "best": {"identity_id": "bea", "label": "Bea Ruiz"}}}
        found, _ = _run({("palmprint", "ana"): 0.70, ("hand_geometry", "ana"): 0.60}, [ANA, BEA],
                        faces=[(1, FACE)], people=people)
        (hand,) = found
        self.assertEqual((hand["owner"], hand["by"], hand["conflict"]), ("ana", "print", True))

    def test_a_face_that_did_not_match_gives_its_hands_no_owner(self):
        for people in ({1: {"decision": "no_match", "best": {"identity_id": "bea", "label": "Bea"}}},
                       {1: {"decision": "ambiguous", "best": {"identity_id": "bea", "label": "Bea"}}}, {}):
            with self.subTest(people=people):
                found, _ = _run({("palmprint", "ana"): 0.10}, [ANA], faces=[(1, FACE)], people=people)
                self.assertIsNone(found[0]["owner"])

    def test_a_hand_far_from_every_face_has_no_owner_by_position(self):
        people = {1: {"decision": "match", "best": {"identity_id": "bea", "label": "Bea Ruiz"}}}
        found, _ = _run({("palmprint", "ana"): 0.10}, [ANA], hands=[_hand(x=240 + 6 * 80, y=300)],
                        faces=[(1, FACE)], people=people)
        self.assertIsNone(found[0]["slot"])
        self.assertIsNone(found[0]["owner"])

    def test_a_hand_between_two_faces_belongs_to_neither(self):
        faces = [(1, FACE), (2, (400, 80, 480, 180))]
        people = {1: {"decision": "match", "best": {"identity_id": "ana", "label": "Ana"}},
                  2: {"decision": "match", "best": {"identity_id": "bea", "label": "Bea"}}}
        found, _ = _run({}, [ANA], hands=[_hand(x=320, y=320)], faces=faces, people=people)
        self.assertIsNone(found[0]["slot"])
        self.assertIsNone(found[0]["owner"])

    def test_only_the_ticked_parts_are_read(self):
        found, fake = _run({("palmprint", "ana"): 0.7, ("hand_geometry", "ana"): 0.6}, [ANA], parts=["palmprint", "face"])
        self.assertEqual([r["modality"] for r in found[0]["regions"]], ["palmprint"])
        self.assertEqual({c["modality"] for c in fake.calls}, {"palmprint"})
        found, fake = _run({}, [ANA], parts=["face", "ear"])
        self.assertEqual((found[0]["regions"], found[0]["decision"], fake.calls), ([], "no_reading", []))

    def test_a_hand_held_from_an_earlier_search_is_skipped(self):
        found, fake = _run({("palmprint", "ana"): 0.7}, [ANA], hands=[_hand(1, held=True), _hand(2, x=320)])
        self.assertEqual([h["hand"] for h in found], [2])

    def test_a_reading_that_cannot_be_fused_is_dropped_not_fatal(self):
        with mock.patch.dict(THRESHOLDS, {"palmprint": 0.0}):        # a threshold of 0 would pass anything: fuse() refuses it
            found, _ = _run({("palmprint", "ana"): 0.5}, [ANA], parts=["palmprint"])
        self.assertEqual(found[0]["decision"], "no_reading")
        self.assertIsNone(found[0]["best"])

    def test_the_crops_travel_with_the_result_for_enrolment(self):
        found, _ = _run({("palmprint", "ana"): 0.7}, [ANA])
        self.assertEqual(sorted(found[0]["_crops"]), ["hand_geometry", "palmprint"])

    def test_every_hand_gets_its_own_result_in_order(self):
        found, _ = _run({("palmprint", "ana"): 0.7, ("hand_geometry", "ana"): 0.6}, [ANA],
                        hands=[_hand(1, x=280), _hand(3, x=340)])
        self.assertEqual([h["hand"] for h in found], [1, 3])

    def test_no_hands_gives_nothing(self):
        self.assertEqual(_run({}, [ANA], hands=[])[0], [])


class LiveReplayRuleTests(unittest.TestCase):
    """What live identification asks of verify_modality for a part of a face."""

    def _identify(self, vector_probe, vector_stored, score, modality="ear", replays="exact"):
        record = _record("ana", "Ana", modality)
        payload = {"modality": modality, "vector": vector_stored, "template_version": 1}
        with mock.patch.object(verification, "open_json", return_value=payload), \
                mock.patch.object(verification, "template_context", return_value=b""), \
                mock.patch.object(verification.modalities, "template_version", return_value=1), \
                mock.patch.object(verification.modalities, "extract_from_path", return_value=vector_probe), \
                mock.patch.object(verification.modalities, "compare", return_value=score), \
                mock.patch.object(verification.modalities, "region_scores", return_value=None):
            return live_identify._identify_crop((0, 0, 24, 24), 24, 24, bytes([100]) * 576, [record], b"k" * 32,
                                                modality, replays)

    def test_a_still_subjects_next_frame_is_not_a_replay_in_live_view(self):
        result = self._identify([0.1, 0.2], [0.1, 0.2001], 0.9985)
        self.assertTrue(result["results"][0]["matched"])
        self.assertEqual(result["decision"], "match")

    def test_the_same_frame_is_still_a_replay_for_a_face_part(self):
        result = self._identify([0.1, 0.2], [0.1, 0.2], 1.0)
        self.assertFalse(result["results"][0]["matched"])

    def test_a_hand_is_never_a_replay_even_when_its_silhouette_repeats_exactly(self):
        result = self._identify([0.1, 0.2], [0.1, 0.2], 1.0, modality="hand_geometry", replays="none")
        self.assertTrue(result["results"][0]["matched"])

    def test_the_command_line_still_refuses_a_near_copy(self):
        record = _record("ana", "Ana", "ear")
        payload = {"modality": "ear", "vector": [0.1, 0.2], "template_version": 1}
        with mock.patch.object(verification, "open_json", return_value=payload), \
                mock.patch.object(verification, "template_context", return_value=b""), \
                mock.patch.object(verification.modalities, "template_version", return_value=1), \
                mock.patch.object(verification.modalities, "extract_from_path", return_value=[0.1, 0.2001]), \
                mock.patch.object(verification.modalities, "compare", return_value=0.9985), \
                mock.patch.object(verification.modalities, "region_scores", return_value=None):
            refused = verification.verify_modality(record, "ear", "p", b"k", 0.5, skip_attack_check=True,
                                                   reject_replays=True)
            allowed = verification.verify_modality(record, "ear", "p", b"k", 0.5, skip_attack_check=True,
                                                   reject_replays=True, near_copies=False)
        self.assertTrue(refused["replayed"])
        self.assertTrue(allowed["matched"])
        self.assertNotIn("replayed", allowed)


if __name__ == "__main__":
    unittest.main()
