"""
File: biometrics/tests/test_live_identify.py

Purpose
-------
Checks live identification's own logic: the guide box and crop geometry,
the ranking and the four decisions, skipped records, presentation-attack
flags, and that the temporary probe never outlives the call. Matching
itself is verification.verify_modality, covered by the verification tests.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.live_identify, biometrics.engine.verification.
Standard library: glob, os, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
verify_modality is replaced by a stand-in returning fixed scores per
identity, so no keyring or encryption library is needed.

Edge cases
----------
Very wide and very narrow frames, a box outside the picture, a record
without a face, a record whose template cannot be opened, two passing
scores closer than AMBIGUITY_MARGIN.

Known limitations
-----------------
- No real face images; recognition accuracy is not measured here.

Examples
--------
python -m unittest biometrics.tests.test_live_identify
"""
import glob
import os
import tempfile
import unittest
from unittest import mock

from biometrics.engine import live_identify as li
from biometrics.engine import verification


def frame(width=640, height=480):
    pixels = bytes((x * 7 + y * 3) % 256 for y in range(height) for x in range(width))
    return {"width": width, "height": height, "bit_depth": 8, "samples": pixels, "spectrum": "visible",
            "timestamp_us": 1, "illuminator_on": None, "tag": None}


def record(identity_id, face=True):
    return {"identity_id": identity_id, "label": identity_id.title(),
            "templates": {"face": {}} if face else {}}


from biometrics.engine import face_finder

EYES = ((280, 220), (380, 220))

class LiveIdentifyTests(unittest.TestCase):
    def run_with(self, scores, records, threshold=0.6, attack=()):
        seen = []

        def fake(rec, modality, probe, key, reject_replays=False, near_copies=True):
            seen.append(probe)
            self.assertTrue(os.path.exists(probe) and reject_replays and modality == "face")
            who = rec["identity_id"]
            if who not in scores:
                raise verification.VerificationError("template cannot be opened")
            out = {"score": scores[who], "threshold": threshold, "matched": scores[who] >= threshold,
                   "regions": {"nose": 0.5}}
            if who in attack:
                out.update(score=0.0, matched=False, presentation_attack={"pattern_score": 0.9, "threshold": 0.45,
                                                                    "is_attack": True})
            return out
        with mock.patch.object(li, "has_modality", lambda r, m: bool(r["templates"])), \
                mock.patch.object(verification, "verify_modality", fake):
            result = li.identify(frame(), records, b"k" * 32)
        for probe in seen:
            self.assertFalse(os.path.exists(probe))                 # removed after the call
        return result

    def test_eyes_iris_and_ears_are_identified_with_their_own_modality(self):
        jason = {"identity_id": "jason", "label": "Jason", "templates": {"face": {}, "periocular": {}, "ear": {}}}
        calls = []

        def fake(rec, modality, probe, key, reject_replays=False, near_copies=True):
            calls.append(modality)
            score = {"face": 0.95, "periocular": 0.81, "ear": 0.7}[modality]
            return {"score": score, "threshold": 0.6, "matched": True}
        with mock.patch.object(li, "has_modality", lambda r, m: m in r["templates"]), \
                mock.patch.object(li, "has_face", lambda w, h, p: True), \
                mock.patch.object(li, "part_found", lambda m, w, h, p: True), \
                mock.patch.object(face_finder, "find_eyes", lambda f, b: EYES), \
                mock.patch.object(verification, "verify_modality", fake):
            result = li.identify_people(frame(), [jason], b"k" * 32, people=1, regions=True)
        person, = result["people"]
        regions = {r["region"]: r for r in person["regions"]}
        self.assertEqual(set(regions), {"brows & eyelids", "left iris", "right iris", "left ear", "right ear"})
        self.assertEqual((regions["brows & eyelids"]["decision"], regions["brows & eyelids"]["best"]["percent"]), ("match", 81))
        self.assertEqual(regions["left iris"]["decision"], "not_enrolled")       # nobody enrolled an iris
        self.assertEqual(regions["right ear"]["best"]["label"], "Jason")
        self.assertEqual(sorted(set(calls)), ["ear", "face", "periocular"])
        face = li.guide_box(640, 480)
        for region in person["regions"]:
            left, top, right, bottom = region["box"]
            self.assertTrue(0 <= left < right <= 640 and 0 <= top < bottom <= 480)

    def test_a_region_the_reader_cannot_use_says_no_reading(self):
        jason = {"identity_id": "jason", "label": "Jason", "templates": {"face": {}, "iris": {}}}

        def fake(rec, modality, probe, key, reject_replays=False, near_copies=True):
            if modality == "iris":
                raise ValueError("no pupil found")
            return {"score": 0.9, "threshold": 0.6, "matched": True}
        with mock.patch.object(li, "has_modality", lambda r, m: m in r["templates"]), \
                mock.patch.object(li, "has_face", lambda w, h, p: True), \
                mock.patch.object(face_finder, "find_eyes", lambda f, b: EYES), \
                mock.patch.object(verification, "verify_modality", fake):
            plain = li.identify_people(frame(), [jason], b"k" * 32, people=1)
            result = li.identify_people(frame(), [jason], b"k" * 32, people=1, regions=True)
        self.assertNotIn("regions", plain["people"][0])
        iris = [r for r in result["people"][0]["regions"] if r["modality"] == "iris"]
        self.assertEqual({r["decision"] for r in iris}, {"no_reading"})

    def test_no_part_is_placed_or_drawn_without_eyes(self):
        with mock.patch.object(li, "has_face", lambda w, h, p: True), \
                mock.patch.object(face_finder, "find_eyes", lambda f, b: None):
            result = li.identify_people(frame(), [], b"k" * 32, people=1, regions=True)
        self.assertEqual(result["people"][0]["regions"], [])

    def test_a_part_nobody_enrolled_is_shown_only_when_its_reader_can_read_it(self):
        def read(modality, w, h, p):
            return modality == "periocular"
        with mock.patch.object(li, "has_face", lambda w, h, p: True), \
                mock.patch.object(li, "part_found", read), \
                mock.patch.object(face_finder, "find_eyes", lambda f, b: EYES):
            result = li.identify_people(frame(), [], b"k" * 32, people=1, regions=True)
        decisions = {r["region"]: r["decision"] for r in result["people"][0]["regions"]}
        self.assertEqual(decisions["brows & eyelids"], "not_enrolled")
        self.assertEqual(decisions["left iris"], "no_reading")

    def test_iris_boxes_are_small_and_centred_on_each_eye(self):
        boxes = {n: b for n, _m, b in li.eye_region_boxes(EYES, 640, 480)}
        left = boxes["left iris"]
        self.assertEqual(((left[0] + left[2]) // 2, (left[1] + left[3]) // 2), (280, 220))
        self.assertLessEqual(left[2] - left[0], 32)

    def test_ovals_and_arcs_stay_on_their_ellipse(self):
        whole = li.oval_points((100, 50, 180, 90))
        xs, ys = whole[0::2], whole[1::2]
        self.assertTrue(min(xs) >= 99.9 and max(xs) <= 180.1 and min(ys) >= 49.9 and max(ys) <= 90.1)
        right_half = li.oval_points((100, 50, 180, 90), 0.75, 1.25)
        self.assertTrue(min(right_half[0::2]) >= 139.9)                 # only the outer curve

    def test_nose_and_lip_lines_follow_what_was_found(self):
        nose = {"left": (310, 290), "right": (340, 290), "tip": (325, 280)}
        moved = {k: (x + 20, y) for k, (x, y) in nose.items()}
        bridge, base = li.nose_lines(nose, EYES)
        self.assertEqual(li.nose_lines(moved, EYES)[1][0], base[0] + 20)    # the nostrils moved with the nose
        flat = {"line": [(290, 330), (330, 330), (370, 330)], "middle": (330, 330), "open": 0}
        smile = {"line": [(290, 318), (330, 330), (370, 318)], "middle": (330, 330), "open": 0}
        self.assertEqual(len(li.lip_lines(flat, EYES)), 3)
        self.assertEqual(li.lip_lines(flat, EYES)[0][1], 330)            # a corner of a flat mouth
        self.assertEqual(li.lip_lines(smile, EYES)[0][1], 318)           # a smile lifts it
        opened = dict(flat, open=10)
        self.assertGreater(max(li.lip_lines(opened, EYES)[2][1::2]), max(li.lip_lines(flat, EYES)[2][1::2]))

    def test_guide_box_is_portrait_centred_and_inside(self):
        for w, h in ((1280, 720), (640, 480), (100, 1000), (2000, 50), (1, 1)):
            left, top, right, bottom = li.guide_box(w, h)
            self.assertTrue(0 <= left < right <= w and 0 <= top < bottom <= h, (w, h))
        left, top, right, bottom = li.guide_box(1280, 720)
        self.assertAlmostEqual((right - left) / (bottom - top), 0.75, places=2)
        self.assertLessEqual(abs((left + right) / 2 - 640), 1)

    def test_crop_takes_exactly_the_box(self):
        w, h, pixels = li.crop(4, 3, bytes(range(12)), (1, 1, 3, 3))
        self.assertEqual((w, h, pixels), (2, 2, bytes([5, 6, 9, 10])))
        with self.assertRaises(ValueError):
            li.crop(4, 3, bytes(12), (0, 0, 5, 3))

    def test_match_ranks_best_first_and_skips(self):
        result = self.run_with({"ana": 0.91, "ben": 0.42},
                               [record("ben"), record("ana"), record("cy", face=False), record("dee")])
        self.assertEqual(result["decision"], "match")
        self.assertEqual([r["identity_id"] for r in result["results"]], ["ana", "ben"])
        self.assertEqual((result["best"]["percent"], result["best"]["label"]), (91, "Ana"))
        self.assertEqual({s["identity_id"] for s in result["skipped"]}, {"cy", "dee"})

    def test_no_match_ambiguous_and_nothing_enrolled(self):
        self.assertEqual(self.run_with({"ana": 0.4}, [record("ana")])["decision"], "no_match")
        self.assertEqual(self.run_with({"ana": 0.80, "ben": 0.79}, [record("ana"), record("ben")])["decision"],
                         "ambiguous")
        self.assertEqual(self.run_with({}, [record("cy", face=False)])["decision"], "no_faces_enrolled")

    def test_presentation_attack_never_matches(self):
        result = self.run_with({"ana": 0.95}, [record("ana")], attack=("ana",))
        self.assertEqual(result["decision"], "no_match")
        self.assertIn("presentation_attack", result["best"])

    def test_a_screened_live_face_is_not_called_a_photo(self):
        # every face probe is screened; a clean screen must not mark the result
        # (1.43.0 labelled every live webcam face "photo/screen?")
        with mock.patch.object(li.verification, "verify_modality",
                               return_value={"score": 0.95, "threshold": 0.6, "matched": True,
                                             "presentation_attack": {"pattern_score": 0.1, "threshold": 0.45,
                                                                     "is_attack": False}}):
            result = li.identify(frame(), [record("ana")], b"k" * 32)
        self.assertEqual(result["decision"], "match")
        self.assertNotIn("presentation_attack", result["best"])

    def test_live_identification_refuses_only_exact_copies_as_replays(self):
        # a camera's next frame of a still subject is close to the last, not identical (1.56.0)
        with mock.patch.object(li.verification, "verify_modality",
                               return_value={"score": 0.95, "threshold": 0.6, "matched": True}) as verify:
            li.identify(frame(), [record("ana")], b"k" * 32)
        self.assertTrue(verify.call_args.kwargs["reject_replays"])
        self.assertIs(verify.call_args.kwargs["near_copies"], False)

    def test_no_probe_left_behind_on_error(self):
        before = set(glob.glob(os.path.join(tempfile.gettempdir(), "brisart-live-*")))
        with mock.patch.object(li.pgm, "write_pgm", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                li.identify(frame(), [record("ana")], b"k" * 32)
        self.assertEqual(set(glob.glob(os.path.join(tempfile.gettempdir(), "brisart-live-*"))), before)

    def test_slots_sit_side_by_side_inside_the_frame(self):
        wide = li.slots(1280, 720)
        self.assertEqual(len(wide), 3)
        self.assertEqual(wide[1], li.guide_box(1280, 720))                 # the middle box is the guide box
        narrow = li.slots(640, 480)
        self.assertEqual(len(narrow), 3)
        for boxes, (w, h) in ((wide, (1280, 720)), (narrow, (640, 480))):
            for (l1, t1, r1, b1), (l2, _, _, _) in zip(boxes, boxes[1:]):
                self.assertEqual(r1, l2)                                    # edge to edge, no overlap
            for left, top, right, bottom in boxes:
                self.assertTrue(0 <= left < right <= w and 0 <= top < bottom <= h)
                self.assertLessEqual(abs(3 * (bottom - top) - 4 * (right - left)), 4)   # portrait 3:4
        self.assertEqual(li.slots(100, 100), [li.guide_box(100, 100)])
        self.assertEqual(li.slots(1280, 720, people=1), [li.guide_box(1280, 720)])

    def test_an_empty_box_is_not_identified(self):
        flat = dict(frame(), samples=bytes([128]) * (640 * 480))
        with mock.patch.object(verification, "verify_modality", side_effect=AssertionError("must not run")):
            result = li.identify_people(flat, [record("ana")], b"k" * 32)
        self.assertEqual((result["people"], len(result["empty"])), ([], 3))

    def test_percent_is_clamped(self):
        self.assertEqual([li.percent(v) for v in (-0.2, 0.0, 0.456, 1.0, 1.3)], [0, 0, 46, 100, 100])


if __name__ == "__main__":
    unittest.main()
