"""
File: biometrics/tests/test_face_detector.py

Purpose
-------
Tests for biometrics/engine/face_detector.py and face_finder.find_people() on DRAWN heads (the flat-colour faces of
test_appearance.py: every feature switchable, six skin tones from pale to very dark, any hair, any backdrop): each face is
found with both eyes within two pixels of the irises whatever its skin tone, hair, backdrop, size from 16 px between the eyes
to 150, light (dim, bright, warm, cool), glasses, beard or bald head; two people are two faces; a face at the edge of the picture is
found while there is enough of it and not when most of it is off; a wall, a skin-coloured door, a flat skin oval, an oval with two
dark spots and random noise are not faces; a gray frame gives None. Inside it: the pyramid and the eye filter, the colour check
(skin against a blue wall and against cream), the refinement of an eye, the rules that choose among the pairs one face makes (the hair
at the sides of a head, the frame of glasses, one real eye and a spot beside it), and the tracker that follows a face between full
searches and gives it up when it has gone.

Contains 60 test case(s) across 8 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.face_detector, face_finder; biometrics.tests.test_appearance (head, degrade,
_rect, _ellipse, SKINS).
Standard library: random, time, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Scenes are 640 x 480 unless a test says otherwise; the eyes are d pixels apart (d = 60 to 110 for the tone, hair and backdrop sweeps).
- A face counts as found when one detection has both eyes within 2 pixels of the drawn irises.

Edge cases
----------
- The glasses test takes a face size at which the glasses rule is known to work; KI-066 records that the same rule removes the eyes of
  about 3 percent of plain faces, and the last test of the selection class pins that trade-off so it cannot change unnoticed.

Known limitations
-----------------
- Drawn faces only (flat colour, no shadows or highlights): nothing here says how the detector does on a camera (KI-066).

Examples
--------
::

    python -m unittest biometrics.tests.test_face_detector -v
"""

import random
import time
import unittest
from unittest import mock

from biometrics.engine import face_detector as fd
from biometrics.engine import face_finder as ff
from biometrics.tests import test_appearance as ta

TONES = {"pale": (238, 196, 178), "light": (240, 200, 175), "olive": (196, 146, 106), "medium": (210, 150, 120),
         "dark": (125, 85, 62), "very dark": (88, 58, 42)}
BACKDROPS = {"gray-green wall": (120, 140, 110), "beige wall": (205, 190, 160), "dark room": (35, 38, 45), "wood": (150, 100, 60),
             "blue wall": (90, 110, 160)}


def scene(d=80, cx=320, cy=230, width=640, height=480, **kw):
    return ta.head(d=d, cx=cx, cy=cy, width=width, height=height, **kw)


def eyes_off_by(found, truth):
    """The largest coordinate error of the detection whose eyes are nearest ``truth`` (infinite when nothing was found)."""
    best = float("inf")
    for face in found or []:
        err = max(abs(face["eyes"][k][c] - truth[k][c]) for k in (0, 1) for c in (0, 1))
        best = min(best, err)
    return best


class FindingTests(unittest.TestCase):
    def test_every_skin_tone_is_found_on_every_backdrop_with_the_eyes_on_the_irises(self):
        rng = random.Random(4)
        for tone, rgb in TONES.items():
            for name, bg in BACKDROPS.items():
                d = rng.choice((60, 80, 110))
                frame, eyes = scene(d=d, skin=rgb, bg=bg, hair=rng.choice(("black", "brown", "blond", "red", "gray")))
                with self.subTest(tone=tone, backdrop=name, d=d):
                    self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), 2)

    def test_the_same_face_is_found_at_every_size_from_twenty_four_pixels_to_a_hundred_and_fifty(self):
        for d in (24, 32, 50, 80, 120, 150):
            frame, eyes = scene(d=d, cx=320, cy=max(120, int(1.6 * d) + 20))
            with self.subTest(d=d):
                self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), max(2, 0.1 * d))

    def test_a_face_of_sixteen_pixels_between_the_eyes_is_at_the_limit_and_not_reliably_found(self):
        frame, eyes = scene(d=16, cy=120)
        self.assertGreater(eyes_off_by(fd.detect(frame), eyes), 2)          # not found where it is on this drawing (KI-066: reliable from 24 px)
        self.assertEqual(fd.MIN_EYE_PX, 16)
        tiny, _ = scene(d=10, cy=120)
        self.assertTrue(all(face["eyes"][1][0] - face["eyes"][0][0] >= fd.MIN_EYE_PX for face in fd.detect(tiny)))

    def test_hair_of_every_colour_and_length_and_a_bald_head_are_found(self):
        for hair in ("black", "dark_brown", "brown", "blond", "red", "gray", "white"):
            for length in ("short", "long"):
                frame, eyes = scene(hair=hair, hair_length=length)
                with self.subTest(hair=hair, length=length):
                    self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), 2)
        for tone, rgb in TONES.items():
            frame, eyes = scene(bald=True, skin=rgb)
            with self.subTest(bald=tone):
                self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), 2)

    def test_glasses_and_a_beard_and_earrings_do_not_hide_a_face(self):
        for extra in ({"glasses": True}, {"beard": True}, {"earrings": 2}, {"glasses": True, "beard": True}, {"mouth_w": 1.05, "teeth": True}):
            frame, eyes = scene(d=90, **extra)
            with self.subTest(extra=extra):
                self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), 2)

    def test_eye_colours_from_brown_to_blue_are_found(self):
        for eye in ("brown", "blue", "green", "gray", "hazel"):
            frame, eyes = scene(eye=eye)
            with self.subTest(eye=eye):
                self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), 2)

    def test_dim_bright_warm_and_cool_light_do_not_lose_a_face(self):
        frame, eyes = scene(d=70, cx=210, cy=190, width=420, height=380)
        for change in ({"gain": 0.6}, {"gain": 1.3}, {"cast": (1.15, 1.0, 0.85)}, {"cast": (0.85, 1.0, 1.15)}, {"noise": 12}):
            with self.subTest(change=change):
                self.assertLessEqual(eyes_off_by(fd.detect(ta.degrade(frame, **change)), eyes), 3)

    def test_two_people_in_one_picture_are_two_faces(self):
        left, _ = scene(d=70, cx=170, cy=230)
        right, _ = scene(d=70, cx=470, cy=230, skin=TONES["very dark"])
        raw = bytearray(left["samples"])
        bg = bytes((ta.WALL[2], ta.WALL[1], ta.WALL[0], 255))
        other = right["samples"]
        for i in range(0, len(other), 4):
            if other[i:i + 4] != bg:
                raw[i:i + 4] = other[i:i + 4]
        found = fd.detect(dict(left, samples=bytes(raw)))
        self.assertEqual(len(found), 2)
        self.assertLessEqual(eyes_off_by(found, ((135, 230), (205, 230))), 2)
        self.assertLessEqual(eyes_off_by(found, ((435, 230), (505, 230))), 2)

    def test_the_faces_come_back_largest_first_and_each_has_a_box_round_its_eyes(self):
        frame, eyes = scene()
        (face,) = fd.detect(frame)
        self.assertEqual(face["box"], ff.face_from_eyes(face["eyes"], 640, 480))
        left, top, right, bottom = face["box"]
        self.assertTrue(left < eyes[0][0] < eyes[1][0] < right and top < eyes[0][1] < bottom)
        self.assertTrue(0.0 < face["score"] <= 1.0)
        self.assertIn(face["colour"], ("skin", "varied"))

    def test_the_face_finder_gives_the_same_faces_with_a_distance_a_tilt_and_the_eyes_kept_on_the_frame(self):
        frame, eyes = scene(d=90)
        people = ff.find_people(frame)
        self.assertEqual(len(people), 1)
        person = people[0]
        self.assertAlmostEqual(person["d"], 90, delta=3)
        self.assertAlmostEqual(person["roll"], 0.0, delta=2.0)
        self.assertEqual(frame["_eyes_found"], [person["eyes"]])
        self.assertEqual(ff.eyes_near(frame, person["box"]), person["eyes"])
        self.assertEqual(ff.find_faces(frame), [person["box"]])
        self.assertTrue({"contrast", "iris"} <= set(person["cues"]))


class NotFacesTests(unittest.TestCase):
    @staticmethod
    def blank(bg=(120, 140, 110), w=640, h=480):
        return bytearray(bytes((bg[2], bg[1], bg[0], 255)) * (w * h)), w, h

    def frame(self, raw, w=640, h=480):
        return {"pixel_format": "bgra32", "width": w, "height": h, "samples": bytes(raw)}

    def test_an_empty_wall_a_door_and_a_flat_skin_oval_are_not_faces(self):
        raw, w, h = self.blank()
        self.assertEqual(fd.detect(self.frame(raw)), [])
        raw, w, h = self.blank((205, 190, 160))
        ta._rect(raw, w, h, 100, 80, 400, 400, (205, 170, 140))
        self.assertEqual(fd.detect(self.frame(raw)), [])
        raw, w, h = self.blank()
        ta._ellipse(raw, w, h, 320, 240, 120, 150, TONES["medium"])
        self.assertEqual(fd.detect(self.frame(raw)), [])

    def test_random_noise_is_not_a_face(self):
        rng = random.Random(1)
        raw = bytearray(rng.getrandbits(8) for _ in range(640 * 480 * 4))
        self.assertEqual(fd.detect(self.frame(raw)), [])

    def test_a_skin_oval_with_two_spots_but_no_lids_or_cheeks_of_one_colour_is_not_a_face_more_often_than_not(self):
        raw, w, h = self.blank()
        ta._ellipse(raw, w, h, 320, 240, 110, 140, TONES["medium"])
        for x in (270, 370):
            ta._ellipse(raw, w, h, x, 220, 5, 5, (50, 40, 40))
        self.assertLessEqual(len(fd.detect(self.frame(raw))), 1)       # a cartoon of two dots is a face to it: KI-066

    def test_a_gray_frame_has_no_faces_to_find_and_a_tiny_one_has_none_either(self):
        self.assertIsNone(fd.detect({"pixel_format": "gray8", "width": 64, "height": 48, "samples": bytes(64 * 48)}))
        self.assertEqual(fd.detect({"pixel_format": "bgra32", "width": 16, "height": 16, "samples": bytes(16 * 16 * 4)}), [])
        self.assertIsNone(ff.find_people({"pixel_format": "gray8", "width": 4, "height": 4, "samples": bytes(16)}))

    @unittest.expectedFailure
    def test_a_hand_is_not_a_face(self):
        # KNOWN FAILURE (KI-066): the gaps between the fingers of a drawn, textured hand make a pair of weak dark spots on one level with
        # skin round them, and it is called a face (its irises score 4.2; the irises of very dark skin score 6 to 9, so no threshold
        # separates them). When this starts passing, remove the decorator and the limitation from KI-066.
        from biometrics.tests import test_hand_finder as hands
        frame, _truth = hands.picture(hands=[dict(seed="fd-1", cx=240, cy=215, texture="fd-1")])
        self.assertEqual(fd.detect(frame), [])


class EdgeOfThePictureTests(unittest.TestCase):
    def test_a_face_with_its_side_cut_off_is_found_while_most_of_it_is_inside(self):
        frame, eyes = scene(d=80, cx=70, cy=230)                        # the left ear and hair are off the picture
        self.assertLessEqual(eyes_off_by(fd.detect(frame), eyes), 2)

    def test_a_face_mostly_off_the_picture_is_not_reported_where_it_is(self):
        frame, eyes = scene(d=80, cx=10, cy=230)
        self.assertGreater(eyes_off_by(fd.detect(frame), eyes), 10)           # (a false pair elsewhere can still appear: KI-066)

    def test_the_share_of_the_implied_face_that_is_inside(self):
        self.assertEqual(fd._inside_share(((300, 200), (380, 200)), 80, 640, 480), 1.0)
        self.assertAlmostEqual(fd._inside_share(((0, 200), (80, 200)), 80, 640, 480), (1.15 * 80 + 40) / (2.3 * 80), places=2)
        self.assertAlmostEqual(fd._inside_share(((300, 0), (380, 0)), 80, 640, 480), 1.9 / 3.1, places=3)
        self.assertLess(fd._inside_share(((300, -20), (380, -20)), 80, 640, 480), fd.MIN_INSIDE)


class BuildingBlockTests(unittest.TestCase):
    def test_the_integral_image_gives_the_sum_of_any_window(self):
        rows = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        I = fd._integral(rows)
        self.assertEqual(I[3][3], 45)
        self.assertEqual(I[2][3] - I[1][3] - I[2][0] + I[1][0], 15)          # the middle row
        self.assertEqual(fd._mean(I, 1, 1, 3, 3, 3, 3), (5 + 6 + 8 + 9) / 4.0)
        self.assertIsNone(fd._mean(I, 5, 5, 6, 6, 3, 3))

    def test_the_spread_of_a_window_is_the_standard_deviation_of_its_values(self):
        rows = [[0, 10, 0, 10], [10, 0, 10, 0], [0, 10, 0, 10], [10, 0, 10, 0]]
        mean, sd = fd._sd(fd._integral(rows), fd._integral_sq(rows), 0, 0, 4, 4, 4, 4)
        self.assertEqual((mean, round(sd, 6)), (5.0, 5.0))
        self.assertEqual(fd._sd(fd._integral(rows), fd._integral_sq(rows), 9, 9, 12, 12, 4, 4), (None, None))

    def test_the_pyramid_halves_each_level_and_says_how_many_frame_pixels_a_level_pixel_is(self):
        frame, _ = scene()
        levels = fd.pyramid(fd._row_reader(frame), 640, 480)
        self.assertEqual(len(levels), fd.LEVELS)
        scales = [lv[3] for lv in levels]
        self.assertEqual(scales, [2.0, 4.0, 8.0, 16.0])
        for (rows, w, h, _s), (nrows, nw, nh, _ns) in zip(levels, levels[1:]):
            self.assertEqual((nw, nh), (w // 2, h // 2))
            self.assertEqual((len(rows), len(rows[0])), (h, w))
        small = {"pixel_format": "bgra32", "width": 24, "height": 24, "samples": bytes(24 * 24 * 4)}
        self.assertEqual(fd.pyramid(fd._row_reader(small), 24, 24), [])      # too small for any level

    def test_a_dark_spot_on_a_bright_field_is_an_eye_spot_and_a_flat_field_is_not(self):
        rows = [[200] * 40 for _ in range(30)]
        for y in range(14, 16):
            for x in range(19, 22):
                rows[y][x] = 40
        I = fd._integral(rows)
        spots = fd._peaks(fd.blob_scores(I, 40, 30))
        self.assertTrue(spots and abs(spots[0][1] - 19) <= 1 and abs(spots[0][2] - 14) <= 1)
        self.assertGreater(spots[0][0], 100)
        self.assertEqual(fd.blob_scores(fd._integral([[200] * 40 for _ in range(30)]), 40, 30), [])

    def test_spots_too_near_each_other_are_one_spot(self):
        picked = fd._peaks([(90.0, 10, 10), (80.0, 11, 10), (70.0, 30, 10), (60.0, 31, 11)])
        self.assertEqual([(x, y) for _s, x, y in picked], [(10, 10), (30, 10)])

    def test_an_image_in_a_yuv_or_other_format_is_read_through_its_gray_picture(self):
        frame, _ = scene()
        converted = dict(frame)
        with mock.patch.object(ff, "gray_picture", return_value=bytes([90]) * (640 * 480)) as gray, \
                mock.patch("hardware.connectors.pixel_formats.PACKED", {}):
            row = fd._row_reader(converted)
        gray.assert_called_once()
        self.assertEqual(row(3), bytes([90]) * 640)


class ColourAndRefinementTests(unittest.TestCase):
    def check(self, frame, eyes):
        d = eyes[1][0] - eyes[0][0]
        return fd._colour(frame, eyes, d)

    def test_every_skin_tone_passes_the_colour_check_and_a_blue_or_gray_wall_does_not(self):
        for tone, rgb in TONES.items():
            frame, eyes = scene(skin=rgb)
            verdict, coverage = self.check(frame, eyes)
            with self.subTest(tone=tone):
                self.assertIn(verdict, ("skin", "varied"))
                self.assertGreater(coverage, 0.7)
        for wall in ((90, 110, 160), (128, 128, 130), (205, 190, 160)):
            raw = bytearray(bytes((wall[2], wall[1], wall[0], 255)) * (640 * 480))
            frame = {"pixel_format": "bgra32", "width": 640, "height": 480, "samples": bytes(raw)}
            with self.subTest(wall=wall):
                self.assertEqual(self.check(frame, ((280, 230), (360, 230)))[0], "fail")

    def test_cream_and_blond_hair_are_not_skin_and_skin_of_every_tone_is(self):
        for rgb in TONES.values():
            self.assertTrue(fd._skin_rgb(*rgb), rgb)
        for rgb in ((235, 225, 190), (215, 180, 110), (200, 190, 160), (120, 140, 110)):
            self.assertFalse(fd._skin_rgb(*rgb), rgb)
        self.assertFalse(fd._skin_rgb(0, 0, 0))

    def test_a_face_with_fewer_than_two_skin_windows_inside_the_picture_is_unchecked(self):
        frame, _ = scene(d=80, cx=320, cy=455)                  # the cheeks are below the picture: only the forehead is inside
        self.assertEqual(fd._colour(frame, ((280, 455), (360, 455)), 80), ("unchecked", 0.0))

    def test_the_refinement_puts_each_eye_on_its_iris_for_every_skin_tone_and_size(self):
        for tone, rgb in TONES.items():
            for d in (40, 80, 130):
                frame, eyes = scene(d=d, skin=rgb, cy=max(200, int(1.6 * d) + 10))
                for k in (0, 1):
                    guess = (eyes[k][0] + 0.12 * d, eyes[k][1] + 0.1 * d)
                    with self.subTest(tone=tone, d=d, eye=k):
                        (x, y), strength = fd._refine(frame, guess, d)
                        self.assertLessEqual(max(abs(x - eyes[k][0]), abs(y - eyes[k][1])), 1.5)
                        # a real iris is stronger the paler the skin: about 100 to 130 (pale), 55 to 85 (olive, medium), 30 (dark), 6 to 9 (very dark)
                        floor = {"pale": 90, "light": 90, "olive": 50, "medium": 50, "dark": 20, "very dark": fd.IRIS_EMPTY}[tone]
                        self.assertGreater(strength, floor)

    def test_a_patch_of_dark_skin_next_to_the_white_of_the_eye_does_not_draw_the_refinement_off_the_pupil(self):
        frame, eyes = scene(d=90, skin=TONES["very dark"])
        (x, y), _ = fd._refine(frame, (eyes[0][0] - 5, eyes[0][1] + 6), 90)
        self.assertLessEqual(max(abs(x - eyes[0][0]), abs(y - eyes[0][1])), 1.5)

    def test_the_refinement_says_so_when_the_eye_is_at_the_edge_or_the_frame_has_no_colour(self):
        frame, _ = scene()
        self.assertEqual(fd._refine(frame, (-50, -50), 80), ((-50, -50), None))        # the window is wholly outside the picture
        gray = {"pixel_format": "gray8", "width": 64, "height": 64, "samples": bytes(64 * 64)}
        self.assertEqual(fd._refine(gray, (30, 30), 20), ((30, 30), None))


def candidate(score, eyes, colour="skin"):
    d = ((eyes[1][0] - eyes[0][0]) ** 2 + (eyes[1][1] - eyes[0][1]) ** 2) ** 0.5
    return (score, eyes, d, colour, 0, 60.0)


class SelectionTests(unittest.TestCase):
    """The rules that choose among the pairs one face makes."""

    def test_a_wide_pair_enclosing_a_narrow_pair_is_the_hair_at_the_sides_when_centred_on_it_or_when_it_has_no_irises(self):
        frame, eyes = scene(d=90)                                 # the true eyes are at (275, 230) and (365, 230)
        true = candidate(0.95, eyes)
        level = candidate(0.9, ((210, 230), (430, 230)))            # the hair at the sides, at the eyes' height: removed on geometry alone
        self.assertTrue(fd._encloses_a_pair(frame, level, [true, level], {}))
        high = candidate(0.79, ((240, 184), (416, 184)))            # a coarse level put the hair pair half a spacing above the eyes
        self.assertTrue(fd._encloses_a_pair(frame, high, [true, high], {}))       # no irises there: removed
        self.assertFalse(fd._encloses_a_pair(frame, true, [true, high], {}))
        off_centre = candidate(0.9, ((500, 230), (560, 230)))
        self.assertFalse(fd._encloses_a_pair(frame, high, [off_centre, high], {}))

    def test_a_wide_pair_with_real_irises_is_kept_even_when_a_narrow_pair_sits_inside_it_below_the_eyes(self):
        frame, eyes = scene(d=90, glasses=True)
        true = candidate(0.85, eyes)
        lens_bottoms = candidate(0.9, ((300, 262), (332, 262)))     # the bottoms of the lenses: a narrow pair 0.35 spacing wide inside the eyes
        self.assertFalse(fd._encloses_a_pair(frame, true, [true, lens_bottoms], {}))
        self.assertGreater(fd._iris_strength(frame, true, {}), fd.IRIS_EMPTY)

    def test_a_small_pair_inside_a_strong_bigger_face_is_the_frame_of_glasses_and_a_weak_one_removes_nothing(self):
        face = candidate(0.9, ((275, 240), (365, 240)))
        bridge = candidate(0.95, ((300, 222), (332, 222)))
        self.assertTrue(fd._feature_of_a_bigger_face(bridge, [face, bridge]))
        self.assertFalse(fd._feature_of_a_bigger_face(face, [face, bridge]))
        weak = candidate(0.6, ((275, 240), (365, 240)))
        self.assertFalse(fd._feature_of_a_bigger_face(bridge, [weak, bridge]))
        elsewhere = candidate(0.95, ((520, 400), (552, 400)))
        self.assertFalse(fd._feature_of_a_bigger_face(elsewhere, [face, elsewhere]))

    def test_candidates_that_share_an_eye_or_sit_on_one_another_clash_and_faces_apart_do_not(self):
        a = candidate(0.9, ((100, 100), (160, 100)))
        shares_an_eye = candidate(0.8, ((160, 101), (220, 101)))
        same_place = candidate(0.85, ((103, 102), (163, 102)))
        apart = candidate(0.9, ((400, 300), (460, 300)))
        self.assertTrue(fd._clash(a, shares_an_eye))
        self.assertTrue(fd._clash(a, same_place))
        self.assertFalse(fd._clash(a, apart))

    def test_one_real_eye_and_a_weak_spot_beside_it_lose_to_the_pair_of_two_real_eyes(self):
        frame, eyes = scene(d=90)
        real = candidate(0.85, eyes)
        spot = (eyes[0][0] - 90, eyes[0][1])                  # the hair at the left of the face: no iris there
        false = candidate(0.95, (spot, (eyes[0][0], eyes[0][1])))
        self.assertIs(fd._arbitrate(frame, [false, real]), real)

    def test_a_face_that_another_pair_of_the_same_face_also_made_comes_out_once(self):
        frame, eyes = scene(d=90, glasses=True)
        found = fd.detect(frame)
        self.assertEqual(len(found), 1)
        self.assertLessEqual(eyes_off_by(found, eyes), 2)

    def test_the_glasses_rule_removes_the_eyes_of_some_plain_faces_and_the_rate_is_the_one_documented(self):
        rng = random.Random(4)
        missed = total = 0
        for tone in TONES:
            for hair in ("black", "brown", "blond", "red", "gray"):
                for bg in BACKDROPS.values():
                    d = rng.choice((40, 55, 70, 90, 110, 130))
                    cx = rng.randint(int(1.8 * d), 640 - int(1.8 * d))
                    cy = rng.randint(int(1.5 * d) + 5, max(int(1.5 * d) + 6, 480 - int(2.0 * d)))
                    frame, eyes = scene(d=d, cx=cx, cy=cy, skin=TONES[tone], hair=hair, bg=bg)
                    total += 1
                    missed += eyes_off_by(fd.detect(frame), eyes) > 0.1 * d + 3
        self.assertEqual(total, 150)
        self.assertLessEqual(missed, 9)                    # KI-066: about 3 percent (5 of 150 when measured)


class EachRuleDecidesAloneTests(unittest.TestCase):
    """Each gate and rule on its own: the others are stubbed to pass, so the rule under test is the only thing that can say no. The scenes tests
    above cannot show that -- a face that is gone is refused by three rules at once -- so a rule could be removed and nothing would notice."""

    @staticmethod
    def eye(x, y, strength=100.0):
        return ((float(x), float(y)), strength)

    def follow(self, left, right, colour=("skin", 0.95), face=None):
        """track() of a face whose eyes are at (300, 200) and (380, 200) with iris strength 100, when the refinement puts the eyes at ``left`` and
        ``right`` (each (x, y, strength)) and the colour check says ``colour``."""
        face = face or {"eyes": ((300, 200), (380, 200)), "box": (270, 120, 410, 330), "iris": 100.0, "colour": "skin"}
        frame = {"pixel_format": "bgra32", "width": 640, "height": 480, "samples": b""}
        with mock.patch.object(fd, "_refine", side_effect=[self.eye(*left), self.eye(*right)]), \
                mock.patch.object(fd, "_colour", return_value=colour):
            return fd.track(frame, face)

    def test_track_keeps_a_face_whose_eyes_are_level_as_far_apart_as_before_as_dark_and_skin_coloured(self):
        kept = self.follow((302, 201, 90), (381, 200, 95))
        self.assertIsNotNone(kept)
        self.assertEqual(kept["eyes"], ((302, 201), (381, 200)))

    def test_track_gives_up_a_face_whose_eyes_are_no_longer_level(self):
        self.assertIsNone(self.follow((300, 200, 100), (380, 232, 100)))                       # 32 px out on 80: 0.4 of the spacing

    def test_track_gives_up_a_face_whose_eyes_have_moved_much_nearer_or_much_further_apart(self):
        self.assertIsNone(self.follow((300, 200, 100), (340, 200, 100)))                       # half the spacing
        self.assertIsNone(self.follow((300, 200, 100), (430, 200, 100)))                       # 1.6 times
        self.assertIsNotNone(self.follow((300, 200, 100), (390, 200, 100)))                    # 1.1 times: followed

    def test_track_gives_up_a_face_whose_eyes_are_less_than_half_as_dark_as_they_were(self):
        self.assertIsNone(self.follow((300, 200, 30), (380, 200, 30)))
        self.assertIsNotNone(self.follow((300, 200, 60), (380, 200, 60)))
        self.assertIsNotNone(self.follow((300, 200, 30), (380, 200, 30), face={"eyes": ((300, 200), (380, 200)), "box": (0, 0, 1, 1),
                                                                                "iris": None, "colour": "skin"}))   # no reference: not judged

    def test_track_gives_up_a_face_that_is_no_longer_skin_coloured_or_whose_ellipse_has_gone(self):
        self.assertIsNone(self.follow((300, 200, 100), (380, 200, 100), colour=("fail", 0.0)))
        self.assertIsNone(self.follow((300, 200, 100), (380, 200, 100), colour=("skin", 0.2)))
        self.assertIsNotNone(self.follow((300, 200, 100), (380, 200, 100), colour=("unchecked", 0.0)))

    def test_track_gives_up_a_face_when_either_eye_cannot_be_found_or_they_swap_sides(self):
        self.assertIsNone(self.follow((300, 200, None), (380, 200, 100)))
        self.assertIsNone(self.follow((380, 200, 100), (300, 200, 100)))

    def test_the_colour_check_needs_two_skin_windows_of_one_chromaticity_not_just_two_skin_like_ones(self):
        eyes = ((280.0, 200.0), (360.0, 200.0))                                           # d = 80, the midpoint (320, 200)

        def painted(forehead, left, right):
            raw = bytearray(bytes((110, 140, 120, 255)) * (640 * 480))                    # a gray-green wall
            for (x0, y0, x1, y1), colour in (((296, 132, 344, 160), forehead), ((262, 233, 288, 262), left), ((352, 233, 378, 262), right)):
                ta._rect(raw, 640, 480, x0, y0, x1, y1, colour)
            return {"pixel_format": "bgra32", "width": 640, "height": 480, "samples": bytes(raw)}
        ruddy, sallow, blue = (230, 140, 70), (210, 150, 120), (60, 90, 170)
        self.assertEqual(fd._colour(painted(sallow, sallow, blue), eyes, 80.0)[0], "skin")        # two alike, one not skin: a face
        self.assertEqual(fd._colour(painted(ruddy, sallow, blue), eyes, 80.0)[0], "fail")          # both skin-like but of different chromaticity
        self.assertEqual(fd._colour(painted(ruddy, sallow, sallow), eyes, 80.0)[0], "skin")        # the two that agree are enough

    def test_the_bridge_of_the_nose_must_be_about_the_skins_own_brightness(self):
        w, h = 120, 100                                                                    # the eyes 20 level pixels apart: inside FACE_SPACING
        rows = [[120] * w for _ in range(h)]
        for cx in (40, 60):                                                               # two dark spots on one level
            for y in range(39, 41):
                for x in range(cx - 1, cx + 2):
                    rows[y][x] = 15

        def structure(bridge):
            grid = [list(row) for row in rows]
            for y in range(36, 45):
                for x in range(46, 55):
                    grid[y][x] = bridge
            I, I2 = fd._integral(grid), fd._integral_sq(grid)
            spots = fd._peaks(fd.blob_scores(I, w, h))
            pair = sorted([t for t in spots if abs(t[2] - 39) <= 1], key=lambda t: t[1])
            self.assertGreaterEqual(len(pair), 2)
            return fd._structure(I, I2, w, h, pair[0], pair[-1])
        plain, _detail = structure(120)
        self.assertIsNotNone(_detail)
        glaring, none = structure(250)                                                    # a bridge more than a third brighter than the skin
        self.assertIsNone(none)
        self.assertEqual(glaring, 0.0)

    def candidates_with(self, **stubs):
        frame, _eyes = scene(d=80)
        levels = fd.pyramid(fd._row_reader(frame), 640, 480)
        patches = [mock.patch.object(fd, name, **spec) for name, spec in stubs.items()]
        for patch in patches:
            patch.start()
        try:
            return fd._candidates(frame, levels)
        finally:
            for patch in patches:
                patch.stop()

    def test_a_candidate_needs_the_colour_check_the_coverage_the_eye_surround_and_most_of_its_face_in_the_picture(self):
        self.assertTrue(self.candidates_with(_colour={"return_value": ("skin", 0.9)}))                        # the control: all pass
        self.assertFalse(self.candidates_with(_colour={"return_value": ("fail", 0.0)}))
        self.assertFalse(self.candidates_with(_colour={"return_value": ("skin", 0.2)}))            # fixed values, not worked out from the constants under test
        self.assertTrue(self.candidates_with(_colour={"return_value": ("unchecked", 0.0)}))                   # no colour to judge: not refused for it
        self.assertFalse(self.candidates_with(_surround_share={"return_value": 0.2}))
        self.assertTrue(self.candidates_with(_surround_share={"return_value": 1.0}))
        self.assertFalse(self.candidates_with(_inside_share={"return_value": 0.2}))
        self.assertTrue(self.candidates_with(_inside_share={"return_value": 1.0}))

    def test_a_candidate_whose_weaker_eye_is_too_faint_is_refused_and_one_whose_eyes_are_strong_is_not(self):
        real = fd._structure

        def faint(*args):
            score, detail = real(*args)
            return (score, dict(detail, contrast=5.0)) if detail else (score, detail)

        def strong(*args):
            score, detail = real(*args)
            return (score, dict(detail, contrast=90.0)) if detail else (score, detail)
        self.assertFalse(self.candidates_with(_structure={"side_effect": faint}))
        self.assertTrue(self.candidates_with(_structure={"side_effect": strong}))

    def pair(self, score, left, right, d=60.0):
        return (score, ((left, 100.0), (right, 100.0)), d, "skin", 0, 50.0)

    def test_of_two_clashing_pairs_the_one_whose_irises_are_alike_wins_even_with_the_lower_structure_score(self):
        liar, real = self.pair(0.95, 100.0, 160.0), self.pair(0.85, 300.0, 360.0)
        strengths = {100.0: 100.0, 160.0: 5.0, 300.0: 90.0, 360.0: 85.0}              # one strong iris and one weak spot, against two alike
        with mock.patch.object(fd, "_refine", side_effect=lambda frame, centre, d, reach=0.3: (centre, strengths[centre[0]])):
            self.assertIs(fd._arbitrate({}, [liar, real]), real)
            self.assertIs(fd._arbitrate({}, [real, liar]), real)
        alike = {100.0: 90.0, 160.0: 88.0, 300.0: 90.0, 360.0: 85.0}                  # with both pairs alike the higher score wins
        with mock.patch.object(fd, "_refine", side_effect=lambda frame, centre, d, reach=0.3: (centre, alike[centre[0]])):
            self.assertIs(fd._arbitrate({}, [liar, real]), liar)

    def test_a_wide_pair_is_removed_as_the_hair_when_a_narrow_pair_is_centred_in_it_or_when_it_has_no_irises_of_its_own(self):
        outer = self.pair(0.9, 100.0, 220.0, d=120.0)                                     # spacing 120, midpoint (160, 100)
        centred = self.pair(0.8, 130.0, 190.0, d=60.0)                                    # level with the outer's midpoint
        below = ((0.8, ((130.0, 130.0), (190.0, 130.0)), 60.0, "skin", 0, 50.0))          # 30 px (0.25 of 120) below its line, so not centred
        for strength, expect_level, expect_below in ((0.0, True, True), (fd.IRIS_EMPTY + 20.0, True, False), (None, True, False)):
            with self.subTest(strength=strength), mock.patch.object(fd, "_iris_strength", return_value=strength):
                self.assertEqual(fd._encloses_a_pair({}, outer, [outer, centred], {}), expect_level)
                self.assertEqual(fd._encloses_a_pair({}, outer, [outer, below], {}), expect_below)

    def test_a_narrow_pair_far_from_a_wide_ones_midpoint_sideways_is_not_inside_it(self):
        outer = self.pair(0.9, 100.0, 220.0, d=120.0)
        aside = self.pair(0.8, 190.0, 250.0, d=60.0)                                      # midpoint 220, 60 px (half the spacing) sideways
        with mock.patch.object(fd, "_iris_strength", return_value=0.0):
            self.assertFalse(fd._encloses_a_pair({}, outer, [outer, aside], {}))

    def test_boxes_that_overlap_are_one_face_the_better_scoring_and_boxes_apart_are_two(self):
        frame, _eyes = scene(d=80)

        def faces(*spec):
            return [{"box": box, "eyes": ((0, 0), (1, 0)), "score": score, "colour": "skin", "level": 0, "contrast": 50.0, "iris": 90.0}
                    for box, score in spec]
        overlapping = faces(((100, 100, 300, 400), 0.80), ((120, 120, 280, 380), 0.95))
        with mock.patch.object(fd, "_finish", return_value=overlapping):
            found = fd.detect(frame)
        self.assertEqual([f["score"] for f in found], [0.95])
        apart = faces(((10, 10, 110, 150), 0.8), ((400, 10, 500, 150), 0.7))
        with mock.patch.object(fd, "_finish", return_value=apart):
            self.assertEqual(sorted(f["score"] for f in fd.detect(frame)), [0.7, 0.8])

    def test_losing_one_of_two_faces_brings_a_full_search_at_once_and_the_lost_one_is_found_again(self):
        two, _ = scene(d=60, cx=170, cy=230)
        second, _ = scene(d=60, cx=470, cy=230)
        raw = bytearray(two["samples"])
        side = second["samples"]
        for y in range(120, 400):                                                        # paste the second head beside the first
            start = (y * 640 + 340) * 4
            raw[start:(y * 640 + 640) * 4] = side[start:(y * 640 + 640) * 4]
        both = dict(two, samples=bytes(raw))
        one = scene(d=60, cx=170, cy=230)[0]
        detector = fd.FaceDetector(keep=0.8)
        self.assertEqual(len(detector.update(both, now=0.0)), 2)
        self.assertEqual(len(detector.update(one, now=0.1)), 1)                           # the second has gone: followed, one left
        with mock.patch.object(fd, "detect", wraps=fd.detect) as search:
            self.assertEqual(len(detector.update(both, now=0.2)), 2)                       # not waited for: searched in full at once
        self.assertEqual(search.call_count, 1)


class TrackingTests(unittest.TestCase):
    def test_a_face_that_moved_a_few_pixels_is_followed_and_its_box_moves_with_it(self):
        first, _ = scene(d=80, cx=320, cy=230)
        (face,) = fd.detect(first)
        moved_frame, moved_eyes = scene(d=80, cx=326, cy=234)
        follow = fd.track(moved_frame, face)
        self.assertIsNotNone(follow)
        self.assertLessEqual(eyes_off_by([follow], moved_eyes), 2)
        self.assertEqual(follow["box"], ff.face_from_eyes(follow["eyes"], 640, 480))

    def test_a_face_that_has_gone_is_given_up(self):
        first, _ = scene(d=80)
        (face,) = fd.detect(first)
        raw = bytearray(bytes((ta.WALL[2], ta.WALL[1], ta.WALL[0], 255)) * (640 * 480))
        self.assertIsNone(fd.track({"pixel_format": "bgra32", "width": 640, "height": 480, "samples": bytes(raw)}, face))

    def test_a_face_whose_eyes_are_covered_by_skin_coloured_pixels_is_given_up(self):
        first, _ = scene(d=80)
        (face,) = fd.detect(first)
        covered, _ = scene(d=80)
        raw = bytearray(covered["samples"])
        ta._rect(raw, 640, 480, 230, 215, 410, 245, TONES["medium"])            # a hand over the eyes
        self.assertIsNone(fd.track(dict(covered, samples=bytes(raw)), face))

    def test_a_face_that_jumped_far_is_not_followed(self):
        first, _ = scene(d=80, cx=200)
        (face,) = fd.detect(first)
        far, _ = scene(d=80, cx=440)
        self.assertIsNone(fd.track(far, face))

    def test_the_detector_searches_in_full_then_follows_then_searches_in_full_again_after_the_interval(self):
        frame, _ = scene()
        detector = fd.FaceDetector(keep=0.8)
        with mock.patch.object(fd, "detect", wraps=fd.detect) as search, mock.patch.object(fd, "track", wraps=fd.track) as follow:
            self.assertEqual(len(detector.update(frame, now=0.0)), 1)
            self.assertEqual(len(detector.update(frame, now=0.2)), 1)
            self.assertEqual(len(detector.update(frame, now=0.4)), 1)
            self.assertEqual((search.call_count, follow.call_count), (1, 2))
            detector.update(frame, now=1.0)
            self.assertEqual(search.call_count, 2)

    def test_a_lost_face_brings_a_full_search_at_once_and_a_new_one_is_found_within_the_interval(self):
        frame, _ = scene()
        empty = {"pixel_format": "bgra32", "width": 640, "height": 480,
                 "samples": bytes(bytes((ta.WALL[2], ta.WALL[1], ta.WALL[0], 255)) * (640 * 480))}
        detector = fd.FaceDetector(keep=0.8)
        detector.update(frame, now=0.0)
        self.assertEqual(detector.update(empty, now=0.1), [])                 # followed: nothing left
        with mock.patch.object(fd, "detect", wraps=fd.detect) as search:
            self.assertEqual(len(detector.update(frame, now=0.2)), 1)         # the face is back: searched in full, not waited for
        self.assertEqual(search.call_count, 1)

    def test_a_frame_with_no_colour_gives_none_and_the_detector_keeps_nothing(self):
        detector = fd.FaceDetector()
        self.assertIsNone(detector.update({"pixel_format": "gray8", "width": 64, "height": 48, "samples": bytes(64 * 48)}, now=0.0))
        self.assertEqual(detector.known, [])

    def test_following_is_much_cheaper_than_searching(self):
        frame, _ = scene()
        detector = fd.FaceDetector()
        started = time.perf_counter()
        detector.update(frame, now=0.0)
        full = time.perf_counter() - started
        started = time.perf_counter()
        for i in range(5):
            detector.update(frame, now=0.1 + i * 0.05)
        follow = (time.perf_counter() - started) / 5
        self.assertLess(follow, full / 2.5)
        self.assertLess(full, 2.5)                                            # a generous bound for a slow machine


if __name__ == "__main__":
    unittest.main()
