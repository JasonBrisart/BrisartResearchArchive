"""
File: biometrics/tests/test_hand_finder.py

Purpose
-------
Tests for biometrics/engine/hand_finder.py on synthetic colour pictures: hands
drawn from the same model the hand readers' synthetic samples use (so the
readers can be run on what the finder cuts out), with a forearm, turned and
moved about a picture, next to a face or alone. A hand is found at any turn
with its palm, finger count, thumb side and direction right; left and right
hands give the same canonical shape; faces, arms, fists, skin-coloured boxes
and hands too small to use are not hands; the crops are the sizes the readers
expect and say in words why one is missing; the same hand seen at a different
turn, place and distance reads as the same person and different hands do not;
the tracker keeps numbers while hands move and lets go of hands that left;
associate() gives a hand to the face it is clearly nearest and to none when two
are about equally near; the 1.56.0 tolerance added to the hand shape reader
changes no template the synthetic samples make.

Contains 44 test case(s) across 7 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.hand_finder, face_finder
- biometrics.features.hand_geometry_features, palmprint_features
- biometrics.samples.body_samples (the hand and palm models)
Standard library: math, time, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Pictures are 480 x 360 BGRA; the hand's palm is about 110 pixels wide
  (SCALE 1.25 model pixels to picture pixels), which is above
  hand_finder.READ_PALM_PX.
- Skin is the colour face_finder's own tests use; the background darkens to
  the left so pictures are not flat.

Edge cases
----------
- A hand is drawn with a forearm 0.8 palm widths wide, narrower than the palm
  as a real wrist is.
- The left hand is the right hand drawn mirrored.
- Tolerance test: two of the three gaps between the fingers are closed for the
  last two rows above the palm top, as the gaps of a silhouette cut from a camera
  picture end on rows a little apart; the reader used to count that hand as
  having two fingers.

Known limitations
-----------------
- Synthetic hands only: a drawn hand has no shadows, hair, rings, creases
  that are not the palm model's, or motion blur, and its palm lines are the
  model's. Nothing here says how the finder does on a real camera (KI-060).
- The same-hand and different-hand results are from a handful of drawn people.

Examples
--------
::

    python -m unittest biometrics.tests.test_hand_finder -v
"""

import math
import time
import unittest

from biometrics.engine import face_finder, hand_finder
from biometrics.features import hand_geometry_features as hg
from biometrics.features import palmprint_features as pp
from biometrics.samples import body_samples as bs

SKIN = (120, 150, 210)          # B, G, R
BACK = (140, 110, 90)
SCALE = 1.25
WIDTH, HEIGHT = 480, 360


def _background(width, height):
    row = b"".join(bytes(int(c * (0.35 + 0.65 * x / width)) for c in BACK) + b"\0" for x in range(width))
    return bytearray(row * height)


def _put(raw, width, x, y, colour):
    i = (y * width + x) * 4
    raw[i:i + 3] = bytes(colour)


def draw_face(raw, width, height, cx, cy, rx, ry):
    for y in range(max(0, cy - ry), min(height, cy + ry)):
        for x in range(max(0, cx - rx), min(width, cx + rx)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1:
                colour = bytes(int(c * (1.0 - 0.25 * d)) for c in SKIN)
                for fx, fy, frx, fry in ((cx - rx // 2.5, cy - ry // 4, rx // 5, ry // 10),
                                         (cx + rx // 2.5, cy - ry // 4, rx // 5, ry // 10),
                                         (cx, cy + ry // 2, rx // 3, ry // 12)):
                    if ((x - fx) / max(1, frx)) ** 2 + ((y - fy) / max(1, fry)) ** 2 <= 1:
                        colour = bytes((40, 40, 50))
                _put(raw, width, x, y, colour)


def draw_hand(raw, width, height, seed, cx, cy, scale=SCALE, angle=-90, mirror=False, texture=None,
              forearm=0.8, capture=0):
    """Draw the hand of ``seed`` with its palm's centre at (cx, cy), ``scale`` picture pixels per model
    pixel, the fingers pointing ``angle`` degrees (y down, -90 = up). Returns what is true: the palm's
    radius in pixels and the finger direction in radians."""
    model = bs._hand_model(seed)
    pw, ph = model["palm_w"], model["palm_h"]
    sil = bs.generate_hand_pixels(seed, capture)
    mw, mh, mp = sil["width"], sil["height"], sil["pixels"]
    left, top = mw / 2 - pw / 2 + 9, mh - ph - 9
    palm_cx, palm_cy = left + pw / 2, top + (ph + 15) / 2
    tex = None
    if texture is not None:
        t = bs.generate_palm_pixels(texture, 0)
        tex = (t["width"], t["height"], t["pixels"])
    a = math.radians(angle)
    psi = a + math.pi / 2
    c, s = math.cos(-psi), math.sin(-psi)
    reach = int((mh + 1.5 * pw) * scale)
    for y in range(max(0, int(cy - reach)), min(height, int(cy + reach))):
        for x in range(max(0, int(cx - reach)), min(width, int(cx + reach))):
            vx, vy = (x - cx) / scale, (y - cy) / scale
            mx, my = palm_cx + (vx * c - vy * s), palm_cy + (vx * s + vy * c)
            if mirror:
                mx = 2 * palm_cx - mx
            inside = False
            ix, iy = int(mx), int(my)
            if 0 <= ix < mw and 0 <= iy < mh:
                inside = mp[iy * mw + ix] >= 128
            if not inside and top + ph < my < top + ph + 1.5 * pw and abs(mx - palm_cx) <= forearm * pw / 2:
                inside = True
            if not inside:
                continue
            k = 1.0 - 0.15 * min(1.0, max(0.0, (my - palm_cy) / (pw * 2)))
            if tex is not None:
                side = 0.95 * pw
                u, v = (mx - palm_cx) / side + 0.5, (my - palm_cy) / side + 0.5
                if 0 <= u < 1 and 0 <= v < 1:
                    k *= 0.45 + 0.55 * tex[2][int(v * tex[1]) * tex[0] + int(u * tex[0])] / 255.0
            _put(raw, width, x, y, tuple(min(255, int(ch * k)) for ch in SKIN))
    return {"radius": pw / 2 * scale, "angle": a}


def picture(hands=(), faces=(), blocks=(), discs=(), width=WIDTH, height=HEIGHT):
    raw = _background(width, height)
    for face in faces:
        draw_face(raw, width, height, *face)
    truths = [draw_hand(raw, width, height, **hand) for hand in hands]
    for x0, y0, x1, y1 in blocks:
        for y in range(y0, y1):
            for x in range(x0, x1):
                _put(raw, width, x, y, SKIN)
    for cx, cy, r in discs:
        for y in range(max(0, cy - r), min(height, cy + r)):
            for x in range(max(0, cx - r), min(width, cx + r)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    _put(raw, width, x, y, SKIN)
    frame = {"pixel_format": "bgra32", "width": width, "height": height, "samples": bytes(raw)}
    return frame, truths


def _angle_error(found, truth):
    return abs(math.degrees(hand_finder._wrap(found - truth)))


class FindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.turns = {}
        for angle in (-90, -55, 20, 135, 200):
            cls.turns[angle] = picture(hands=[dict(seed="fh-1", cx=240, cy=215, angle=angle)])

    def test_a_hand_is_found_at_any_turn_with_its_fingers_thumb_and_direction(self):
        for angle, (frame, truth) in self.turns.items():
            with self.subTest(angle=angle):
                hands = hand_finder.find_hands(frame)
                self.assertEqual(len(hands), 1)
                hand = hands[0]
                self.assertEqual(hand["fingers"], 4)
                self.assertEqual(hand["thumb"], "left")
                self.assertLess(_angle_error(hand["angle"], truth[0]["angle"]), 3.0)
                self.assertAlmostEqual(hand["radius"] / truth[0]["radius"], 1.0, delta=0.12)

    def test_the_box_holds_the_palm_and_every_fingertip_and_is_inside_the_picture(self):
        for angle, (frame, _truth) in self.turns.items():
            with self.subTest(angle=angle):
                hand = hand_finder.find_hands(frame)[0]
                left, top, right, bottom = hand["box"]
                self.assertTrue(0 <= left < right <= frame["width"] and 0 <= top < bottom <= frame["height"])
                cx, cy = hand["centre"]
                self.assertTrue(left <= cx <= right and top <= cy <= bottom)
                for x, y in hand["tips"]:
                    self.assertTrue(left - 3 <= x <= right + 3 and top - 3 <= y <= bottom + 3)
                self.assertEqual(len(hand["tips"]), 5)

    def test_a_left_hand_has_its_thumb_on_the_right(self):
        frame, truth = picture(hands=[dict(seed="fh-1", cx=240, cy=215, mirror=True)])
        hand = hand_finder.find_hands(frame)[0]
        self.assertEqual((hand["fingers"], hand["thumb"]), (4, "right"))
        self.assertLess(_angle_error(hand["angle"], truth[0]["angle"]), 3.0)

    def test_two_hands_are_found_largest_first(self):
        frame, _ = picture(hands=[dict(seed="fh-1", cx=130, cy=215, scale=1.0), dict(seed="fh-2", cx=350, cy=215, scale=1.3)])
        hands = hand_finder.find_hands(frame)
        self.assertEqual(len(hands), 2)
        self.assertGreater(hands[0]["palm_width"], hands[1]["palm_width"])
        self.assertGreater(hands[0]["centre"][0], hands[1]["centre"][0])

    def test_max_hands_limits_the_answer(self):
        frame, _ = picture(hands=[dict(seed="fh-1", cx=130, cy=215, scale=1.0), dict(seed="fh-2", cx=350, cy=215, scale=1.3)])
        self.assertEqual(len(hand_finder.find_hands(frame, max_hands=1)), 1)

    def test_a_hand_beside_a_face_is_found_and_the_face_is_not(self):
        frame, _ = picture(hands=[dict(seed="fh-1", cx=350, cy=230, scale=1.0)], faces=[(120, 120, 70, 90)])
        hands = hand_finder.find_hands(frame)
        self.assertEqual(len(hands), 1)
        self.assertGreater(hands[0]["centre"][0], 250)

    def test_a_gray_frame_has_no_hands_to_find(self):
        self.assertIsNone(hand_finder.find_hands({"pixel_format": "gray8", "width": 4, "height": 4,
                                                  "samples": bytes(16)}))

    def test_an_empty_picture_and_a_picture_of_a_face_alone_have_none(self):
        self.assertEqual(hand_finder.find_hands(picture()[0]), [])
        self.assertEqual(hand_finder.find_hands(picture(faces=[(240, 170, 70, 90)])[0]), [])

    def test_a_fist_an_arm_and_a_skin_coloured_box_are_not_hands(self):
        fist = picture(discs=[(240, 150, 60)], blocks=[(215, 190, 265, 360)])[0]        # a disc on an arm
        self.assertEqual(hand_finder.find_hands(fist), [])
        self.assertEqual(hand_finder.find_hands(picture(blocks=[(100, 60, 400, 300)])[0]), [])

    def test_a_hand_too_small_to_use_is_not_found(self):
        frame, _ = picture(hands=[dict(seed="fh-1", cx=240, cy=215, scale=0.3)])
        self.assertEqual(hand_finder.find_hands(frame), [])

    def test_a_hand_with_only_two_fingers_showing_is_not_found_but_three_are_enough(self):
        frame, _ = picture(hands=[dict(seed="fh-1", cx=240, cy=215)])
        width = frame["width"]
        palm_top = 215 - int(0.62 * bs._hand_model("fh-1")["palm_w"] * SCALE)
        for cut, expected in ((232, [3]), (212, [])):                # wipe the fingers right of x = cut
            samples = bytearray(frame["samples"])
            for y in range(0, palm_top):
                for x in range(cut, width):
                    i = (y * width + x) * 4
                    samples[i:i + 3] = bytes(BACK)
            with self.subTest(cut=cut):
                found = hand_finder.find_hands(dict(frame, samples=bytes(samples)))
                self.assertEqual([hand["fingers"] for hand in found], expected)

    def test_a_hand_whose_fingers_touch_a_face_is_found_only_when_the_face_is_left_out(self):
        frame, _ = picture(hands=[dict(seed="fh-1", cx=300, cy=250, angle=-120, scale=1.0)], faces=[(170, 130, 70, 90)])
        self.assertEqual(hand_finder.find_hands(frame), [])           # one blob, its widest part is the face
        found = hand_finder.find_hands(frame, faces=[(100, 40, 240, 220)])
        self.assertEqual(len(found), 1)                               # the face's edge clips a finger or so
        self.assertGreaterEqual(found[0]["fingers"], hand_finder.MIN_FINGERS)

    def test_the_search_is_fast_enough_to_run_several_times_a_second(self):
        frame = self.turns[-90][0]
        started = time.perf_counter()
        for _ in range(3):
            hand_finder.find_hands(frame)
        self.assertLess((time.perf_counter() - started) / 3, 1.0)


class CropTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame, cls.truth = picture(hands=[dict(seed="fh-3", cx=240, cy=215, angle=-75, texture="fh-3")])
        cls.hand = hand_finder.find_hands(cls.frame)[0]
        cls.crops, cls.notes = hand_finder.hand_crops(cls.frame, cls.hand)

    def test_a_good_hand_gives_both_crops_and_no_notes(self):
        self.assertEqual(sorted(self.crops), ["hand_geometry", "palmprint"])
        self.assertEqual(self.notes, {})

    def test_the_palm_crop_is_a_square_gray_picture(self):
        w, h, pixels = self.crops["palmprint"]
        self.assertEqual((w, h, len(pixels)), (hand_finder.PALM_SIZE, hand_finder.PALM_SIZE, hand_finder.PALM_SIZE ** 2))
        self.assertGreater(max(pixels) - min(pixels), pp.MIN_CONTRAST)

    def test_the_silhouette_is_bright_on_dark_with_four_fingers_a_palm_and_the_thumb_on_the_left(self):
        w, h, pixels = self.crops["hand_geometry"]
        self.assertEqual(set(pixels), {hand_finder.FOREGROUND, hand_finder.BACKGROUND})
        measured = hg.measure(w, h, pixels)
        self.assertEqual(len(measured["fingers"]), 4)
        self.assertAlmostEqual(measured["palm_width"] / (2 * self.hand["radius"]), 1.0, delta=0.15)
        third = w // 3
        left_half = sum(1 for y in range(h) for x in range(third) if pixels[y * w + x] == hand_finder.FOREGROUND)
        right_third = sum(1 for y in range(h) for x in range(w - third, w) if pixels[y * w + x] == hand_finder.FOREGROUND)
        self.assertGreater(left_half, right_third)                        # the thumb sticks out on the left

    def test_a_left_and_a_right_hand_give_the_same_silhouette_shape(self):
        right, _ = picture(hands=[dict(seed="fh-3", cx=240, cy=215)])
        left, _ = picture(hands=[dict(seed="fh-3", cx=240, cy=215, mirror=True)])
        shapes = []
        for frame in (right, left):
            hand = hand_finder.find_hands(frame)[0]
            shapes.append(hg.extract_from_pixels(*hand_finder.silhouette(frame, hand)))
        self.assertGreater(hg.compare(*shapes), 0.5)

    def test_the_crops_leave_the_frame_as_it_was_except_for_cached_pictures(self):
        before = {k for k in self.frame}
        hand_finder.hand_crops(self.frame, self.hand)
        self.assertLessEqual({k for k in self.frame} - before, set())

    def test_a_hand_seen_small_says_to_come_closer(self):
        small = dict(self.hand, palm_width=hand_finder.MIN_SILHOUETTE_PALM_PX - 5)
        crops, notes = hand_finder.hand_crops(self.frame, small)
        self.assertNotIn("palmprint", crops)
        self.assertIn("come closer", notes["palmprint"])
        self.assertIn("come closer", notes["hand_geometry"])

    def test_a_palm_too_small_for_its_lines_still_gives_the_hand_shape(self):
        middling = dict(self.hand, palm_width=(hand_finder.MIN_SILHOUETTE_PALM_PX + hand_finder.READ_PALM_PX) / 2)
        crops, notes = hand_finder.hand_crops(self.frame, middling)
        self.assertIn("hand_geometry", crops)
        self.assertIn("palm too small", notes["palmprint"])

    def test_a_hidden_thumb_gives_the_palm_but_not_the_hand_shape(self):
        crops, notes = hand_finder.hand_crops(self.frame, dict(self.hand, thumb=None))
        self.assertIn("palmprint", crops)
        self.assertNotIn("hand_geometry", crops)
        self.assertIn("thumb", notes["hand_geometry"])

    def test_too_few_fingers_gives_nothing_and_says_so(self):
        crops, notes = hand_finder.hand_crops(self.frame, dict(self.hand, fingers=3))
        self.assertEqual(crops, {})
        self.assertIn("3 finger(s)", notes["palmprint"])

    def test_a_held_hand_is_not_cut_out_from_the_wrong_place(self):
        crops, notes = hand_finder.hand_crops(self.frame, dict(self.hand, held=True))
        self.assertEqual(crops, {})
        self.assertIn("not seen", notes["palmprint"])

    def test_a_frame_with_no_colour_gives_no_silhouette(self):
        self.assertIsNone(hand_finder.silhouette({"pixel_format": "gray8", "width": 2, "height": 2, "samples": bytes(4)},
                                                 self.hand))


class SameHandTests(unittest.TestCase):
    """The crops of one drawn hand at different turns, places and distances read as that hand."""

    POSES = ({"cx": 230, "cy": 220, "angle": -95, "scale": 1.2}, {"cx": 260, "cy": 210, "angle": -70, "scale": 1.3},
             {"cx": 245, "cy": 225, "angle": -110, "scale": 1.25})

    @classmethod
    def setUpClass(cls):
        cls.templates = {}
        for person in ("sh-a", "sh-b", "sh-c"):
            for index, pose in enumerate(cls.POSES):
                frame, _ = picture(hands=[dict(seed=person, texture=person, **pose)])
                hand = hand_finder.find_hands(frame)[0]
                crops, notes = hand_finder.hand_crops(frame, hand)
                assert {"hand_geometry", "palmprint"} <= set(crops), (person, index, notes)
                cls.templates[(person, index)] = {
                    "hand_geometry": hg.extract_from_pixels(*crops["hand_geometry"]),
                    "palmprint": pp.extract_from_pixels(*crops["palmprint"])}

    def _scores(self, modality, same):
        keys = list(self.templates)
        return [{"hand_geometry": hg, "palmprint": pp}[modality].compare(self.templates[a][modality], self.templates[b][modality])
                for a in keys for b in keys if a < b and (a[0] == b[0]) == same]

    def test_the_palm_print_of_the_same_hand_scores_above_the_threshold_more_often_than_not(self):
        same, other = self._scores("palmprint", True), self._scores("palmprint", False)
        threshold = 0.42
        self.assertGreaterEqual(sum(s >= threshold for s in same), len(same) * 2 // 3)
        self.assertEqual(sum(s >= threshold for s in other), 0)
        self.assertGreater(sum(same) / len(same), sum(other) / len(other) + 0.15)

    def test_the_hand_shape_of_the_same_hand_scores_above_a_different_hand(self):
        same, other = self._scores("hand_geometry", True), self._scores("hand_geometry", False)
        self.assertGreater(sum(same) / len(same), max(other))
        self.assertGreaterEqual(sum(s >= 0.32 for s in same), len(same) // 2)
        self.assertEqual(sum(s >= 0.32 for s in other), 0)


class TrackerTests(unittest.TestCase):
    @staticmethod
    def hand(x, y=200, palm=100, angle=-1.5):
        return {"centre": (x, y), "radius": palm / 2, "palm_width": palm, "angle": angle,
                "box": (x - 80, y - 120, x + 80, y + 60), "fingers": 4, "thumb": "left", "tips": []}

    def test_a_hand_that_moves_a_little_keeps_its_number_and_moves_smoothly(self):
        tracker = hand_finder.HandTracker()
        (first,) = tracker.update([self.hand(200)])
        self.assertEqual(first[0], 1)
        (second,) = tracker.update([self.hand(240)])
        self.assertEqual(second[0], 1)
        self.assertTrue(200 < second[1]["centre"][0] < 240)
        self.assertFalse(second[1]["held"])

    def test_a_new_hand_takes_the_lowest_free_number(self):
        tracker = hand_finder.HandTracker()
        tracker.update([self.hand(100)])
        numbers = [n for n, _h in tracker.update([self.hand(100), self.hand(400)])]
        self.assertEqual(numbers, [1, 2])

    def test_two_hands_keep_their_own_numbers_when_they_come_closer(self):
        tracker = hand_finder.HandTracker()
        tracker.update([self.hand(100), self.hand(400)])
        numbers = {n: h["centre"][0] for n, h in tracker.update([self.hand(170), self.hand(330)])}
        self.assertLess(numbers[1], numbers[2])

    def test_a_hand_missed_is_held_then_let_go_and_its_number_is_reused(self):
        tracker = hand_finder.HandTracker()
        tracker.update([self.hand(200)])
        for _ in range(hand_finder.KEEP_SEARCHES):
            (held,) = tracker.update([])
            self.assertTrue(held[1]["held"])
        self.assertEqual(tracker.update([]), [])
        (again,) = tracker.update([self.hand(200)])
        self.assertEqual(again[0], 1)

    def test_a_held_hand_comes_back_as_seen_when_it_reappears_nearby(self):
        tracker = hand_finder.HandTracker()
        tracker.update([self.hand(200)])
        tracker.update([])
        (back,) = tracker.update([self.hand(210)])
        self.assertEqual(back[0], 1)
        self.assertFalse(back[1]["held"])

    def test_a_hand_far_from_where_one_was_is_a_new_hand(self):
        tracker = hand_finder.HandTracker()
        tracker.update([self.hand(100)])
        numbers = sorted(n for n, _h in tracker.update([self.hand(500)]))
        self.assertEqual(numbers, [1, 2])

    def test_the_turn_is_smoothed_the_short_way_round(self):
        tracker = hand_finder.HandTracker()
        tracker.update([self.hand(200, angle=math.radians(170))])
        (later,) = tracker.update([self.hand(200, angle=math.radians(-170))])
        turn = math.degrees(hand_finder._wrap(later[1]["angle"] - math.radians(170)))
        self.assertTrue(0 < turn < 20)


class AssociateTests(unittest.TestCase):
    FACE = (200, 80, 280, 180)                                      # 80 wide, 100 tall, centre (240, 130)

    @staticmethod
    def hand(x, y, palm=70):
        return {"centre": (x, y), "palm_width": palm}

    def test_a_hand_in_reach_of_the_only_face_belongs_to_it(self):
        self.assertEqual(hand_finder.associate([(1, self.hand(300, 330))], [(1, self.FACE)]), {1: 1})

    def test_a_hand_out_of_reach_belongs_to_nobody(self):
        for x, y in ((240 + 4 * 80, 300), (240, 130 + 6 * 100), (240, 130 - 2 * 100)):
            with self.subTest(x=x, y=y):
                self.assertEqual(hand_finder.associate([(1, self.hand(x, y))], [(1, self.FACE)]), {1: None})

    def test_a_hand_the_wrong_size_for_the_face_belongs_to_nobody(self):
        for palm in (10, 400):
            with self.subTest(palm=palm):
                self.assertEqual(hand_finder.associate([(1, self.hand(300, 330, palm))], [(1, self.FACE)]), {1: None})

    def test_with_two_faces_a_hand_clearly_nearer_one_belongs_to_it(self):
        faces = [(1, self.FACE), (2, (600, 80, 680, 180))]
        self.assertEqual(hand_finder.associate([(1, self.hand(250, 320)), (2, self.hand(640, 320))], faces),
                         {1: 1, 2: 2})

    def test_a_hand_about_as_near_two_faces_belongs_to_neither(self):
        faces = [(1, self.FACE), (2, (400, 80, 480, 180))]
        self.assertEqual(hand_finder.associate([(1, self.hand(320, 320))], faces), {1: None})

    def test_no_faces_gives_none(self):
        self.assertEqual(hand_finder.associate([(1, self.hand(300, 330))], []), {1: None})


class ReaderToleranceTests(unittest.TestCase):
    """hand_geometry_features.measure() now asks for separate fingers a few rows above the palm top."""

    REFERENCE = {            # the template each synthetic hand made with the reader as it was before 1.56.0
        ("ref-0", 0): [
        83.0, 0.60241, 0.16867, 0.16627, 0.15181, 0.1494, 0.80723, 0.2, 0.19277, 0.18072,
        0.16867, 0.63855, 0.16867, 0.15663, 0.15181, 0.14458, 0.56627, 0.15663, 0.15663,
        0.14458, 0.13976],
        ("ref-3", 2): [
        86.0, 0.7093, 0.17209, 0.16279, 0.16047, 0.14884, 0.82558, 0.19767, 0.19767, 0.18605,
        0.17442, 0.65116, 0.15116, 0.13953, 0.13953, 0.12791, 0.46512, 0.15581, 0.15349,
        0.14884, 0.13721],
        ("ref-7", 1): [
        95.0, 0.66316, 0.18526, 0.17684, 0.17263, 0.17053, 0.74737, 0.17895, 0.17895, 0.17895,
        0.16842, 0.68421, 0.2, 0.19158, 0.18947, 0.18105, 0.49474, 0.15789, 0.14737, 0.14737,
        0.14316],
        ("ref-11", 3): [
        86.0, 0.69767, 0.18605, 0.17907, 0.17442, 0.17674, 0.72093, 0.2093, 0.19767, 0.19767,
        0.19767, 0.67442, 0.19767, 0.18605, 0.18372, 0.18372, 0.5, 0.14419, 0.13953, 0.13953,
        0.14186],
    }

    def test_synthetic_hands_give_the_templates_they_gave_before(self):
        for (seed, capture), vector in self.REFERENCE.items():
            with self.subTest(seed=seed, capture=capture):
                image = bs.generate_hand_pixels(seed, capture)
                self.assertEqual(hg.extract_from_pixels(image["width"], image["height"], image["pixels"]), vector)

    def test_gaps_that_close_two_rows_early_no_longer_hide_fingers(self):
        image = bs.generate_hand_pixels("tol-1", 0)
        width, height, pixels = image["width"], image["height"], bytearray(image["pixels"])
        base = hg.measure(width, height, bytes(pixels))
        top = base["palm_top"]
        mask = [[pixels[y * width + x] > 120 for x in range(width)] for y in range(height)]
        gaps = []
        for x in range(width):
            if not mask[top - 3][x] and mask[top - 3][x - 1] and x + 1 < width:
                end = x
                while end < width and not mask[top - 3][end]:
                    end += 1
                if end < width:
                    gaps.append((x, end))
        self.assertGreaterEqual(len(gaps), 3)
        for x0, x1 in gaps[:2]:                                   # close two of the three slits two rows early
            for y in (top - 2, top - 1):
                for x in range(x0, x1):
                    pixels[y * width + x] = hand_finder.FOREGROUND
        changed = hg.measure(width, height, bytes(pixels))
        self.assertEqual(len(changed["fingers"]), 4)
        self.assertEqual(changed["palm_top"], base["palm_top"])
        for a, b in zip(base["fingers"], changed["fingers"]):
            self.assertEqual(a["length"], b["length"])

    def test_a_palm_top_with_no_gap_at_all_is_still_refused(self):
        image = bs.generate_hand_pixels("tol-2", 0)
        width, height, pixels = image["width"], image["height"], bytearray(image["pixels"])
        top = hg.measure(width, height, bytes(pixels))["palm_top"]
        for y in range(top - 30, top + 1):                        # fuse the fingers for thirty rows
            for x in range(width // 4, 3 * width // 4):
                pixels[y * width + x] = hand_finder.FOREGROUND
        with self.assertRaises(hg.HandGeometryError):
            hg.measure(width, height, bytes(pixels))


class SkinTestAgreesTests(unittest.TestCase):
    def test_the_one_pixel_test_agrees_with_the_mask_on_a_grid_of_colours(self):
        steps = range(0, 256, 17)
        agree = checked = 0
        for r in steps:
            for g in steps:
                width = 4
                samples = bytearray()
                for b in range(0, 256, 64):
                    samples += bytes((b, g, r, 0))
                frame = {"pixel_format": "bgra32", "width": width, "height": 1, "samples": bytes(samples)}
                mask, _step = face_finder.skin_mask(frame, 4)
                for index, b in enumerate(range(0, 256, 64)):
                    checked += 1
                    agree += bool(mask[0][index]) == face_finder.skin_pixel(r, g, b)
        self.assertEqual(agree, checked)

    def test_the_full_picture_is_made_once_and_kept(self):
        frame, _ = picture()
        first = face_finder.full_rgb(frame)
        self.assertIs(face_finder.full_rgb(frame), first)
        self.assertEqual((first[0], first[1], len(first[2])), (WIDTH, HEIGHT, WIDTH * HEIGHT * 3))
        self.assertIsNone(face_finder.full_rgb({"pixel_format": "gray8", "width": 1, "height": 1, "samples": b"\0"}))


if __name__ == "__main__":
    unittest.main()
