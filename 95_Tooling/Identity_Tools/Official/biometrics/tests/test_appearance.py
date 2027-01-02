"""
File: biometrics/tests/test_appearance.py

Purpose
-------
Tests for biometrics/engine/appearance.py and face_finder.rgb_window() on DRAWN
heads -- flat-colour faces with every feature switchable (eye colour, hair colour
and length, a bald head, facial hair, glasses, a smile with teeth, earrings, a nose
ring, freckles) -- and drawn hands: each reading matches what was drawn across three
skin tones and every colour; a reading is "unavailable" with a reason, not a guess, when
the face is too small, the eyes are missing or the frame has no colour; white balance from
the white of the eye keeps the readings right under a warm or cool cast and dim or bright
light, and cluster tests keep sensor noise from making earrings or a wide mouth; a
background the colour of the hair lowers hair length's confidence; height is exact
against a pinhole camera projection, refused when the camera is not calibrated or the
eyes are too near each other, and within its stated uncertainty when the tilt is a degree out;
nails and ink are read from a hand.

Contains 54 test case(s) across 8 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.appearance, face_finder (rgb_window)
- biometrics.tests.test_hand_finder (the drawn hands)
Standard library: math, random, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Heads are drawn in a 480 x 400 frame with the eyes 80 pixels apart unless a test says otherwise.
- Skin tones (r, g, b): light (240, 200, 175), medium (210, 150, 120), dark (125, 85, 62).
- The pinhole camera: 150 cm high, tilted 8 degrees down, 50 degrees of vertical view.

Edge cases
----------
- Hair of about the colour of the wall is read with a quarter of its confidence and a note.
- The drawn freckles are darker than the medium and light skin but too near the dark skin to be seen
  on it, so the freckle counts are checked on two of the three tones.

Known limitations
-----------------
- Everything here is drawn: flat colour with at most added noise, a cast, a gain and a blur. It says the
  arithmetic is right and the readings survive those changes; it says nothing about a real camera, real
  light or real faces (KI-063).
- A 3 x 3 blur removes a 2-pixel nose ring; the test for it records that it does, not that it should.

Examples
--------
::

    python -m unittest biometrics.tests.test_appearance -v
"""

import math
import random
import unittest

from biometrics.engine import appearance as ap
from biometrics.engine import face_finder
from biometrics.tests import test_hand_finder as hands

SKINS = {"light": (240, 200, 175), "medium": (210, 150, 120), "dark": (125, 85, 62)}
HAIRS = {"black": (25, 22, 22), "dark_brown": (60, 38, 28), "brown": (105, 70, 45), "blond": (215, 180, 110),
         "red": (150, 55, 30), "gray": (130, 130, 132), "white": (235, 235, 238)}
IRISES = {"brown": (90, 55, 30), "blue": (70, 110, 190), "green": (80, 140, 90), "gray": (140, 145, 150)}
WALL = (120, 140, 110)
W, H, D, CX, CY = 480, 400, 80, 240, 200


# ------------------------------------------------------------------- drawing
def _put(raw, w, h, x, y, c):
    if 0 <= x < w and 0 <= y < h:
        i = (y * w + x) * 4
        raw[i], raw[i + 1], raw[i + 2], raw[i + 3] = c[2], c[1], c[0], 255


def _ellipse(raw, w, h, cx, cy, rx, ry, c):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                _put(raw, w, h, x, y, c)


def _rect(raw, w, h, x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            _put(raw, w, h, x, y, c)


def _ring(raw, w, h, cx, cy, r, t, c):
    for y in range(int(cy - r - t) - 1, int(cy + r + t) + 2):
        for x in range(int(cx - r - t) - 1, int(cx + r + t) + 2):
            if r - t / 2 <= math.hypot(x - cx, y - cy) <= r + t / 2:
                _put(raw, w, h, x, y, c)


def head(d=D, cx=CX, cy=CY, width=W, height=H, bg=WALL, skin=SKINS["medium"], hair="brown", hair_length="short",
         bald=False, eye="brown", mouth_w=0.8, teeth=False, teeth_rgb=(240, 240, 235), beard=False, moustache=False,
         glasses=False, earrings=0, nose_ring=False, freckles=0, lip=(170, 60, 70)):
    """(frame, eyes): a head whose eyes are at (cx -/+ d/2, cy), drawn to the proportions appearance.py reads."""
    raw = bytearray(bytes((bg[2], bg[1], bg[0], 255)) * (width * height))
    hc = HAIRS.get(hair, hair)
    if bald:
        _ellipse(raw, width, height, cx, cy - 0.3 * d, 1.15 * d, 1.3 * d, skin)
    else:
        _ellipse(raw, width, height, cx, cy - 0.3 * d, 1.3 * d, 1.35 * d, hc)
        if hair_length in ("medium", "long"):
            bottom = {"medium": cy + 1.0 * d, "long": cy + 2.6 * d}[hair_length]
            _rect(raw, width, height, cx - 1.42 * d, cy - 0.2 * d, cx - 1.0 * d, bottom, hc)
            _rect(raw, width, height, cx + 1.0 * d, cy - 0.2 * d, cx + 1.42 * d, bottom, hc)
    _ellipse(raw, width, height, cx, cy + 0.475 * d, 1.15 * d, 1.425 * d, skin)
    for sign in (-1, 1):
        _ellipse(raw, width, height, cx + sign * 1.18 * d, cy + 0.33 * d, 0.12 * d, 0.36 * d, skin)
    if not bald:
        _rect(raw, width, height, cx - 1.2 * d, cy - 1.15 * d, cx + 1.2 * d, cy - 0.92 * d, hc)
    for sign in (-1, 1):
        ex = cx + sign * d / 2
        _ellipse(raw, width, height, ex, cy, 0.2 * d, 0.09 * d, (245, 245, 245))
        if eye == "hazel":
            _ellipse(raw, width, height, ex, cy, 0.095 * d, 0.095 * d, (95, 60, 30))
            for k in range(0, 360, 60):
                a = math.radians(k)
                _ellipse(raw, width, height, ex + 0.065 * d * math.cos(a), cy + 0.065 * d * math.sin(a),
                         0.02 * d, 0.02 * d, (90, 140, 80))
        else:
            _ellipse(raw, width, height, ex, cy, 0.095 * d, 0.095 * d, IRISES[eye])
        _ellipse(raw, width, height, ex, cy, 0.04 * d, 0.04 * d, (10, 10, 10))
        _rect(raw, width, height, ex - 0.2 * d, cy - 0.32 * d, ex + 0.2 * d, cy - 0.27 * d, (60, 40, 30))
        _ellipse(raw, width, height, cx + sign * 0.1 * d, cy + 0.75 * d, 0.035 * d, 0.02 * d, (90, 50, 40))
    if nose_ring:
        _ring(raw, width, height, cx + 0.14 * d, cy + 0.76 * d, 0.05 * d, max(1.5, 0.02 * d), (235, 235, 240))
    for sign in ((-1,) if earrings == 1 else (-1, 1) if earrings == 2 else ()):
        _ellipse(raw, width, height, cx + sign * 1.18 * d, cy + 0.58 * d, 0.045 * d, 0.045 * d, (230, 190, 60))
    if moustache or beard:
        _rect(raw, width, height, cx - 0.3 * d, cy + 0.9 * d, cx + 0.3 * d, cy + 1.02 * d, (40, 30, 25))
    _ellipse(raw, width, height, cx, cy + 1.2 * d, mouth_w * d / 2, 0.07 * d, lip)
    if teeth:
        _rect(raw, width, height, cx - 0.35 * mouth_w * d, cy + 1.2 * d - 0.035 * d, cx + 0.35 * mouth_w * d,
              cy + 1.2 * d + 0.035 * d, teeth_rgb)
    if beard:
        for y in range(int(cy + 1.45 * d), int(cy + 1.95 * d)):
            for x in range(int(cx - 0.6 * d), int(cx + 0.6 * d)):
                if ((x - cx) / d) ** 2 + ((y - (cy + 0.7 * d)) / (1.3 * d)) ** 2 <= 1 and y > cy + 1.4 * d:
                    _put(raw, width, height, x, y, (40, 30, 25))
    if glasses:
        for sign in (-1, 1):
            _ring(raw, width, height, cx + sign * d / 2, cy, 0.46 * d, max(2, 0.035 * d), (25, 25, 30))
    rng = random.Random(5)
    for _ in range(freckles):
        sign = rng.choice((-1, 1))
        _ellipse(raw, width, height, cx + sign * rng.uniform(0.4, 0.75) * d, cy + rng.uniform(0.3, 0.8) * d,
                 max(1.6, 0.03 * d), max(1.6, 0.03 * d), (110, 70, 50))
    frame = {"pixel_format": "bgra32", "width": width, "height": height, "samples": bytes(raw)}
    return frame, ((cx - d / 2, cy), (cx + d / 2, cy))


def degrade(frame, noise=0.0, cast=(1.0, 1.0, 1.0), gain=1.0, blur=False, seed=1):
    """The frame as a camera might make it: a 3 x 3 blur, a colour cast and a gain on each channel, then noise."""
    w, h = frame["width"], frame["height"]
    s = bytearray(frame["samples"])
    rng = random.Random(seed)
    if blur:
        src = bytes(s)
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                for c in range(3):
                    s[(y * w + x) * 4 + c] = sum(src[((y + dy) * w + x + dx) * 4 + c]
                                                 for dy in (-1, 0, 1) for dx in (-1, 0, 1)) // 9
    for i in range(0, len(s), 4):
        b, g, r = s[i], s[i + 1], s[i + 2]
        r, g, b = r * cast[0] * gain, g * cast[1] * gain, b * cast[2] * gain
        if noise:
            r, g, b = r + rng.gauss(0, noise), g + rng.gauss(0, noise), b + rng.gauss(0, noise)
        s[i], s[i + 1], s[i + 2] = (max(0, min(255, int(b))), max(0, min(255, int(g))), max(0, min(255, int(r))))
    return dict(frame, samples=bytes(s))


def read(frame, eyes, *parts, **kwargs):
    return ap.measure(frame, eyes, parts=list(parts) or None, **kwargs)


def value(result, trait):
    reading = result["traits"].get(trait)
    return None if reading is None else reading["value"]


# ------------------------------------------------------------------- the window reader
class WindowTests(unittest.TestCase):
    @staticmethod
    def frame(fmt="bgra32", w=64, h=48):
        size = {"bgra32": 4, "rgba32": 4, "bgr24": 3, "rgb24": 3}[fmt]
        buf = bytearray()
        for y in range(h):
            for x in range(w):
                channels = {"r": (x + y) % 256, "g": y % 256, "b": x % 256}
                order = {"bgra32": "bgra", "rgba32": "rgba", "bgr24": "bgr", "rgb24": "rgb"}[fmt]
                buf += bytes(channels.get(c, 255) for c in order)
        return {"pixel_format": fmt, "width": w, "height": h, "samples": bytes(buf)}

    def test_a_window_holds_exactly_the_pixels_asked_for_in_every_packed_format(self):
        for fmt in ("bgra32", "rgba32", "bgr24", "rgb24"):
            with self.subTest(fmt=fmt):
                x0, y0, w, h, data = face_finder.rgb_window(self.frame(fmt), (10, 5, 30, 20))
                self.assertEqual((x0, y0, w, h, len(data)), (10, 5, 20, 15, 20 * 15 * 3))
                for j in range(h):
                    for i in range(w):
                        x, y = 10 + i, 5 + j
                        self.assertEqual(tuple(data[(j * w + i) * 3:(j * w + i) * 3 + 3]), ((x + y) % 256, y % 256, x % 256))

    def test_a_box_is_clamped_to_the_picture_and_an_empty_one_is_nothing(self):
        frame = self.frame()
        self.assertEqual(face_finder.rgb_window(frame, (-20, -20, 10, 10))[:4], (0, 0, 10, 10))
        self.assertEqual(face_finder.rgb_window(frame, (50, 40, 500, 500))[:4], (50, 40, 14, 8))
        self.assertIsNone(face_finder.rgb_window(frame, (10, 10, 10, 30)))
        self.assertIsNone(face_finder.rgb_window(frame, (100, 100, 200, 200)))

    def test_a_frame_with_no_colour_or_too_few_bytes_gives_nothing(self):
        self.assertIsNone(face_finder.rgb_window({"pixel_format": "gray8", "width": 4, "height": 4, "samples": bytes(16)},
                                                 (0, 0, 4, 4)))
        short = dict(self.frame(), samples=b"\0" * 100)
        self.assertIsNone(face_finder.rgb_window(short, (0, 0, 10, 10)))

    def test_a_stride_wider_than_the_row_is_honoured(self):
        row = bytes(range(0, 24)) + b"\xff" * 8                 # 6 bgra pixels and 8 bytes of padding
        frame = {"pixel_format": "bgra32", "width": 6, "height": 2, "stride": 32, "samples": row * 2}
        _x0, _y0, w, h, data = face_finder.rgb_window(frame, (1, 1, 3, 2))
        self.assertEqual((w, h, tuple(data[:3])), (2, 1, (6, 5, 4)))      # bgra (4, 5, 6, 7) -> rgb (6, 5, 4)


# ------------------------------------------------------------------- the colours
class ColourTests(unittest.TestCase):
    def test_iris_pixels_are_named_by_their_own_colour_mix(self):
        cases = {"brown": [(90, 55, 30)] * 20, "blue": [(70, 110, 190)] * 20, "green": [(80, 140, 90)] * 20,
                 "gray": [(140, 145, 150)] * 20, "hazel": [(90, 55, 30)] * 12 + [(80, 140, 90)] * 8}
        for name, pixels in cases.items():
            with self.subTest(name=name):
                self.assertEqual(ap.classify_eye(pixels)[0], name)
        self.assertEqual(ap.classify_eye([]), (None, {}))

    def test_hair_pixels_are_named_from_their_median_colour(self):
        for name, rgb in HAIRS.items():
            with self.subTest(name=name):
                self.assertEqual(ap.classify_hair([rgb] * 30)[0], name)
        mixed = [HAIRS["black"]] * 10 + [HAIRS["blond"]] * 3
        self.assertEqual(ap.classify_hair(mixed)[0], "black")          # the median, not the mean

    def test_every_value_a_reading_can_have_is_listed_for_validation(self):
        self.assertEqual(set(ap.VALUES["eye_colour"]), set(ap.EYE_COLOURS))
        self.assertTrue({"hair_colour", "hair_length", "facial_hair", "glasses", "smile", "earrings", "nose_ring",
                         "skin_marks", "nail_length", "ink", "teeth_shade"} <= set(ap.VALUES))
        kinds = [set(ap.STABLE), set(ap.CHANGEABLE), set(ap.EXPRESSION)]
        self.assertEqual(set().union(*kinds), set(ap.TRAITS) | set(ap.HAND_TRAITS))        # every trait has a kind
        self.assertEqual(sum(len(k) for k in kinds), len(set().union(*kinds)))                 # and only one


# ------------------------------------------------------------------- the face
class FaceReadingTests(unittest.TestCase):
    def test_every_eye_colour_is_read_on_every_skin_tone(self):
        for skin, rgb in SKINS.items():
            for eye in ("brown", "blue", "green", "gray", "hazel"):
                with self.subTest(skin=skin, eye=eye):
                    frame, eyes = head(skin=rgb, eye=eye)
                    self.assertEqual(value(read(frame, eyes, "eye_colour"), "eye_colour"), eye)

    def test_every_hair_colour_and_length_is_read_on_every_skin_tone(self):
        for skin, rgb in SKINS.items():
            for hair in HAIRS:
                for length in ("short", "medium", "long"):
                    with self.subTest(skin=skin, hair=hair, length=length):
                        frame, eyes = head(skin=rgb, hair=hair, hair_length=length)
                        result = read(frame, eyes, "hair_colour", "hair_length")
                        self.assertEqual(value(result, "hair_colour"), hair)
                        reading = result["traits"]["hair_length"]
                        if hair == "gray":                       # the gray of the wall: right, or said to be doubtful
                            self.assertTrue(reading["value"] == length or reading["confidence"] < 0.25, reading)
                        else:
                            self.assertEqual(reading["value"], length)
                            self.assertGreater(reading["confidence"], 0.4)

    def test_hair_the_colour_of_the_wall_behind_is_read_with_a_quarter_of_the_confidence(self):
        frame, eyes = head(hair="brown", hair_length="short", bg=(108, 74, 48))
        result = read(frame, eyes, "hair_length")
        normal = read(*head(hair="brown", hair_length="short"), "hair_length")
        self.assertAlmostEqual(result["traits"]["hair_length"]["confidence"],
                               normal["traits"]["hair_length"]["confidence"] / 4, places=2)
        self.assertIn("background", result["traits"]["hair_length"]["detail"]["note"])
        self.assertEqual(normal["traits"]["hair_length"]["detail"]["note"], "")

    def test_a_bald_head_has_no_hair_colour_and_a_hair_length_of_bald(self):
        for skin, rgb in SKINS.items():
            with self.subTest(skin=skin):
                frame, eyes = head(skin=rgb, bald=True)
                result = read(frame, eyes, "hair_colour", "hair_length")
                self.assertEqual(value(result, "hair_length"), "bald")
                self.assertNotIn("hair_colour", result["traits"])
                self.assertIn("no hair seen", result["unavailable"]["hair_colour"])

    def test_facial_hair_is_none_a_moustache_or_a_beard(self):
        for skin, rgb in SKINS.items():
            for kwargs, truth in (({}, "none"), ({"moustache": True}, "moustache"), ({"beard": True}, "beard")):
                with self.subTest(skin=skin, truth=truth):
                    frame, eyes = head(skin=rgb, **kwargs)
                    self.assertEqual(value(read(frame, eyes, "facial_hair"), "facial_hair"), truth)

    def test_glasses_are_seen_and_their_absence_is_too(self):
        for skin, rgb in SKINS.items():
            for on in (False, True):
                with self.subTest(skin=skin, glasses=on):
                    frame, eyes = head(skin=rgb, glasses=on)
                    self.assertEqual(value(read(frame, eyes, "glasses"), "glasses"), "yes" if on else "no")

    def test_a_frame_of_any_radius_in_the_searched_range_is_seen(self):
        for radius in (0.40, 0.46, 0.54):
            with self.subTest(radius=radius):
                frame, eyes = head()
                raw = bytearray(frame["samples"])
                for sign in (-1, 1):
                    _ring(raw, W, H, CX + sign * D / 2, CY, radius * D, 3, (25, 25, 30))
                self.assertEqual(value(read(dict(frame, samples=bytes(raw)), eyes, "glasses"), "glasses"), "yes")

    def test_a_smile_is_a_wide_mouth_or_teeth_and_teeth_have_a_shade(self):
        for skin, rgb in SKINS.items():
            with self.subTest(skin=skin):
                neutral = read(*head(skin=rgb, mouth_w=0.8), "smile", "teeth_visible", "teeth_shade")
                self.assertEqual((value(neutral, "smile"), value(neutral, "teeth_visible")), ("neutral", False))
                self.assertIn("teeth_shade", neutral["unavailable"])
                wide = read(*head(skin=rgb, mouth_w=1.05), "smile", "teeth_visible")
                self.assertEqual((value(wide, "smile"), value(wide, "teeth_visible")), ("smiling", False))
                grin = read(*head(skin=rgb, mouth_w=0.85, teeth=True), "smile", "teeth_visible", "teeth_shade")
                self.assertEqual((value(grin, "smile"), value(grin, "teeth_visible"), value(grin, "teeth_shade")),
                                 ("smiling", True, "white"))

    def test_teeth_are_told_yellowish_from_white(self):
        frame, eyes = head(mouth_w=1.0, teeth=True, teeth_rgb=(232, 222, 184))
        self.assertEqual(value(read(frame, eyes, "teeth_shade"), "teeth_shade"), "yellowish")

    def test_earrings_are_none_one_or_both_even_against_red_hair(self):
        for hair in ("brown", "red", "blond"):
            for count, truth in ((0, "none"), (1, "one"), (2, "both")):
                with self.subTest(hair=hair, count=count):
                    frame, eyes = head(hair=hair, hair_length="medium", earrings=count)
                    self.assertEqual(value(read(frame, eyes, "earrings"), "earrings"), truth)

    def test_an_ear_hidden_by_hair_is_not_called_bare(self):
        frame, eyes = head(hair="black", hair_length="long")
        raw = bytearray(frame["samples"])
        for sign in (-1, 1):
            _rect(raw, W, H, CX + sign * 1.0 * D - (0 if sign > 0 else 0.4 * D), CY, CX + sign * 1.0 * D + (0.5 * D if sign > 0 else 0),
                  CY + 1.2 * D, HAIRS["black"])
        result = read(dict(frame, samples=bytes(raw)), eyes, "earrings")
        self.assertIn("earrings", result["unavailable"])

    def test_a_nose_ring_is_seen_and_a_bare_nostril_is_not(self):
        for on in (False, True):
            with self.subTest(ring=on):
                frame, eyes = head(nose_ring=on)
                self.assertEqual(value(read(frame, eyes, "nose_ring"), "nose_ring"), "yes" if on else "no")

    def test_freckles_are_counted_on_skin_they_show_on(self):
        for skin in ("light", "medium"):
            with self.subTest(skin=skin):
                clear = read(*head(skin=SKINS[skin]), "skin_marks")
                marked = read(*head(skin=SKINS[skin], freckles=8), "skin_marks")
                self.assertEqual(value(clear, "skin_marks"), "none")
                self.assertEqual(value(marked, "skin_marks"), "many")
                self.assertGreaterEqual(marked["traits"]["skin_marks"]["detail"]["count"], 4)

    def test_the_width_of_the_face_is_the_same_with_glasses_and_freckles(self):
        plain = value(read(*head(), "face_width_ratio"), "face_width_ratio")
        busy = value(read(*head(glasses=True, freckles=8), "face_width_ratio"), "face_width_ratio")
        self.assertAlmostEqual(plain, 2.3, delta=0.25)
        self.assertAlmostEqual(busy, plain, delta=0.1)
        wide = value(read(*head(), "face_width_ratio"), "face_width_ratio")
        self.assertEqual(wide, plain)

    def test_a_face_scales_its_pixels_not_its_readings(self):
        for d in (60, 100, 130):
            with self.subTest(d=d):
                frame, eyes = head(d=d, cx=260, cy=220, width=560, height=480, eye="blue", hair="blond",
                                   hair_length="long", beard=True, glasses=True)
                result = read(frame, eyes, "eye_colour", "hair_colour", "hair_length", "facial_hair", "glasses")
                self.assertEqual([value(result, t) for t in ("eye_colour", "hair_colour", "hair_length", "facial_hair", "glasses")],
                                 ["blue", "blond", "long", "beard", "yes"])

    def test_confidence_rises_with_the_face_size(self):
        small = read(*head(d=48, cx=200, cy=180, width=400, height=360), "hair_colour", "glasses")
        large = read(*head(d=100, cx=260, cy=230, width=520, height=500), "hair_colour", "glasses")
        for trait in ("hair_colour", "glasses"):
            self.assertLess(small["traits"][trait]["confidence"], large["traits"][trait]["confidence"])

    def test_the_confidence_of_the_weak_readings_is_capped_low(self):
        result = read(*head(earrings=2, nose_ring=True, freckles=8))
        caps = {"earrings": 0.35, "nose_ring": 0.3, "skin_marks": 0.4, "face_width_ratio": 0.4, "eye_colour": 0.85,
                "hair_colour": 0.8, "facial_hair": 0.7, "glasses": 0.7}
        for trait, cap in caps.items():
            self.assertLessEqual(result["traits"][trait]["confidence"], cap + 1e-9, trait)


class ResolutionAndRefusalTests(unittest.TestCase):
    def test_a_face_too_small_for_the_skin_readings_says_so_but_still_reads_the_eyes(self):
        frame, eyes = head(d=36, cx=150, cy=150, width=300, height=300, eye="blue")
        result = read(frame, eyes)
        self.assertEqual(value(result, "eye_colour"), "blue")
        for trait in ("hair_colour", "glasses", "smile", "earrings", "skin_marks"):
            self.assertIn("too small", result["unavailable"][trait])

    def test_a_face_too_small_for_the_iris_says_how_many_pixels_it_has(self):
        frame, eyes = head(d=24, cx=120, cy=120, width=240, height=240)
        result = read(frame, eyes, "eye_colour")
        self.assertIn("px across", result["unavailable"]["eye_colour"])

    def test_no_eyes_or_eyes_on_top_of_each_other_read_nothing(self):
        frame, _eyes = head()
        for eyes in (None, ((240.0, 200.0), (244.0, 200.0))):
            with self.subTest(eyes=eyes):
                result = read(frame, eyes)
                self.assertEqual(result["traits"], {})
                self.assertEqual(set(result["unavailable"]), set(ap.TRAITS))

    def test_a_frame_with_no_colour_reads_nothing_but_the_eye_distance(self):
        result = ap.measure({"pixel_format": "gray8", "width": 480, "height": 400, "samples": bytes(480 * 400)},
                            ((200.0, 200.0), (280.0, 200.0)))
        self.assertEqual(result["traits"], {})
        self.assertEqual(result["eye_distance"], 80.0)

    def test_a_face_at_the_edge_of_the_picture_reads_what_is_inside(self):
        frame, eyes = head(cx=60, cy=200)                         # the left side of the head is off the picture
        result = read(frame, eyes)
        self.assertEqual(value(result, "eye_colour"), "brown")
        self.assertIsNotNone(result["traits"].get("hair_colour") or result["unavailable"].get("hair_colour"))

    def test_only_the_traits_asked_for_are_read(self):
        result = read(*head(), "glasses", "eye_colour")
        self.assertEqual(set(result["traits"]), {"glasses", "eye_colour"})
        self.assertEqual(set(result["unavailable"]), set())


# ------------------------------------------------------------------- light and noise
class RobustnessTests(unittest.TestCase):
    """The readings that must survive what a camera does to a picture (smaller frames, for speed)."""

    @classmethod
    def setUpClass(cls):
        cls.scenes = []
        for eye, hair, length, extra in (
                ("brown", "black", "short", {}),
                ("blue", "blond", "long", {"beard": True, "glasses": True, "mouth_w": 1.05, "teeth": True,
                                           "earrings": 2, "nose_ring": True, "freckles": 8})):
            frame, eyes = head(d=70, cx=210, cy=190, width=420, height=380, eye=eye, hair=hair, hair_length=length, **extra)
            truth = {"eye_colour": eye, "hair_colour": hair, "hair_length": length,
                     "facial_hair": "beard" if extra.get("beard") else "none", "glasses": "yes" if extra.get("glasses") else "no",
                     "smile": "smiling" if extra.get("teeth") else "neutral", "teeth_visible": bool(extra.get("teeth")),
                     "earrings": "both" if extra.get("earrings") else "none", "nose_ring": "yes" if extra.get("nose_ring") else "no",
                     "skin_marks": "many" if extra.get("freckles") else "none"}
            cls.scenes.append((frame, eyes, truth))

    def check(self, **change):
        for frame, eyes, truth in self.scenes:
            result = read(degrade(frame, **change), eyes, *truth)
            for trait, expected in truth.items():
                with self.subTest(change=change, trait=trait):
                    self.assertEqual(value(result, trait), expected)

    def test_sensor_noise_does_not_change_a_reading(self):
        self.check(noise=16)

    def test_a_warm_or_a_cool_cast_does_not_change_a_reading(self):
        self.check(cast=(1.15, 1.0, 0.85))
        self.check(cast=(0.85, 1.0, 1.15))

    def test_dim_and_bright_light_do_not_change_a_reading(self):
        self.check(gain=0.6)
        self.check(gain=1.3)

    def test_a_neutral_mouth_and_a_wide_one_are_told_apart_through_heavy_noise(self):
        for mouth, truth in ((0.8, "neutral"), (1.05, "smiling"), (0.8, "neutral"), (1.1, "smiling")):
            frame, eyes = head(d=70, cx=210, cy=190, width=420, height=380, mouth_w=mouth)
            for seed in (1, 2):
                with self.subTest(mouth=mouth, seed=seed):
                    noisy = degrade(frame, noise=28, seed=seed)
                    self.assertEqual(value(read(noisy, eyes, "smile"), "smile"), truth)

    def test_the_white_of_the_eye_sets_the_white_balance(self):
        frame, eyes, _truth = self.scenes[0]
        plain = ap.measure(frame, eyes, parts=["eye_colour", "hair_colour"])
        dim = ap.measure(degrade(frame, gain=0.6), eyes, parts=["eye_colour", "hair_colour"])
        warm = ap.measure(degrade(frame, cast=(1.15, 1.0, 0.85)), eyes, parts=["eye_colour", "hair_colour"])
        self.assertEqual(plain["white_balance"], (1.0, 1.0, 1.0))
        self.assertAlmostEqual(dim["white_balance"][0], 1.6, delta=0.05)
        self.assertLess(warm["white_balance"][0], warm["white_balance"][2])          # a warm cast: less red, more blue

    def test_a_thin_nose_ring_is_lost_in_a_blur_and_the_test_says_so(self):
        frame, eyes, _truth = self.scenes[1]
        blurred = degrade(frame, blur=True)
        self.assertEqual(value(read(blurred, eyes, "nose_ring"), "nose_ring"), "no")     # a known limit, see KI-063

    def test_one_odd_pixel_is_not_an_earring(self):
        frame, eyes = head(d=70, cx=210, cy=190, width=420, height=380)
        raw = bytearray(frame["samples"])
        for k in range(12):                                                  # scattered white and gold specks
            _put(raw, 420, 380, int(210 + 1.18 * 70 + (k % 4) * 3 - 6), int(190 + 0.4 * 70 + (k // 4) * 5),
                 (255, 255, 255) if k % 2 else (240, 200, 40))
        self.assertEqual(value(read(dict(frame, samples=bytes(raw)), eyes, "earrings"), "earrings"), "none")


# ------------------------------------------------------------------- height
def project(stature, ground_cm, cal, width=1280, height=720, ipd=6.3, eye_to_top=11.5):
    """The eyes' pixel positions of a person ``stature`` cm tall standing ``ground_cm`` in front of the camera."""
    hc, pitch = cal["camera_height_cm"], math.radians(cal["camera_pitch_deg"])
    focal = (height / 2.0) / math.tan(math.radians(cal["camera_vfov_deg"]) / 2.0)
    up, ahead = (stature - eye_to_top) - hc, ground_cm
    z = ahead * math.cos(pitch) - up * math.sin(pitch)
    y = -ahead * math.sin(pitch) - up * math.cos(pitch)
    v, px = height / 2.0 + focal * y / z, focal * ipd / z
    return ((width / 2.0 - px / 2.0, v), (width / 2.0 + px / 2.0, v))


CAL = {"camera_height_cm": 150.0, "camera_pitch_deg": 8.0, "camera_vfov_deg": 50.0}


class HeightTests(unittest.TestCase):
    def test_height_is_exact_against_a_pinhole_camera_for_people_of_every_height_and_distance(self):
        for width, height in ((1280, 720), (1920, 1080)):
            for stature in (150, 165, 180, 195):
                for distance in (150, 200, 300):
                    eyes = project(stature, distance, CAL, width, height)
                    outcome = ap.estimate_height(eyes, width, height, CAL)
                    if outcome[0] is None:
                        self.assertIn("px apart", outcome[1])
                        continue
                    with self.subTest(size=(width, height), stature=stature, distance=distance):
                        self.assertAlmostEqual(outcome[0], stature, delta=0.2)

    def test_it_is_right_for_a_tilted_and_a_level_camera_and_for_a_low_one(self):
        for cal in ({"camera_height_cm": 150, "camera_pitch_deg": 0, "camera_vfov_deg": 60},
                    {"camera_height_cm": 90, "camera_pitch_deg": -5, "camera_vfov_deg": 50},
                    {"camera_height_cm": 220, "camera_pitch_deg": 25, "camera_vfov_deg": 70}):
            with self.subTest(cal=cal):
                eyes = project(172, 150, cal, 1920, 1080)
                self.assertAlmostEqual(ap.estimate_height(eyes, 1920, 1080, cal)[0], 172, delta=0.2)

    def test_a_person_with_a_different_eye_gap_reads_off_by_the_amount_the_sd_allows_for(self):
        eyes = project(175, 200, CAL, 1920, 1080, ipd=6.7)
        cm, sd, _conf, _detail = ap.estimate_height(eyes, 1920, 1080, CAL)
        self.assertLess(abs(cm - 175), sd)

    def test_a_calibration_a_degree_out_is_inside_the_stated_uncertainty(self):
        eyes = project(175, 200, CAL, 1920, 1080)
        wrong = dict(CAL, camera_pitch_deg=CAL["camera_pitch_deg"] + 1.0)
        cm, sd, _c, _d = ap.estimate_height(eyes, 1920, 1080, wrong)
        self.assertGreater(abs(cm - 175), 1.0)
        self.assertLess(abs(cm - 175), sd)

    def test_the_stated_uncertainty_grows_as_the_face_shrinks(self):
        near = ap.estimate_height(project(175, 120, CAL, 1920, 1080), 1920, 1080, CAL)
        far = ap.estimate_height(project(175, 250, CAL, 1920, 1080), 1920, 1080, CAL)
        self.assertIsNotNone(near[0])
        self.assertIsNotNone(far[0])
        self.assertLess(near[1], far[1])

    def test_the_stated_uncertainty_combines_the_four_sources_of_error(self):
        steep = {"camera_height_cm": 220.0, "camera_pitch_deg": 25.0, "camera_vfov_deg": 70.0}     # a lever arm that is long
        for cal, stature, distance in ((CAL, 175, 200), (steep, 172, 150), (steep, 160, 120)):
            with self.subTest(cal=cal, distance=distance):
                eyes = project(stature, distance, cal, 1920, 1080)
                cm, sd, _conf, detail = ap.estimate_height(eyes, 1920, 1080, cal)
                px = abs(eyes[1][0] - eyes[0][0])
                pitch = math.radians(cal["camera_pitch_deg"])
                focal = 540.0 / math.tan(math.radians(cal["camera_vfov_deg"]) / 2.0)
                depth = focal * 6.3 / px
                lever = depth * (math.sin(pitch) + ((eyes[0][1] - 540.0) / focal) * math.cos(pitch))
                expected = math.sqrt((abs(lever) * math.sqrt((0.35 / 6.3) ** 2 + (1.0 / px) ** 2)) ** 2 + 1.2 ** 2 + 1.5 ** 2
                                     + (depth * math.radians(1.0)) ** 2)
                self.assertAlmostEqual(sd, expected, delta=0.06)
                self.assertAlmostEqual(detail["distance_cm"], depth, delta=1.0)
        eyes = project(172, 150, steep, 1920, 1080)
        self.assertGreater(ap.estimate_height(eyes, 1920, 1080, steep)[1], 3.0)

    def test_without_the_cameras_height_tilt_and_view_height_is_not_measured(self):
        eyes = project(175, 200, CAL, 1920, 1080)
        for cal in (None, {}, {"camera_height_cm": 150}, dict(CAL, camera_vfov_deg=None)):
            with self.subTest(cal=cal):
                outcome = ap.estimate_height(eyes, 1920, 1080, cal)
                self.assertIsNone(outcome[0])
                self.assertIn("not set", outcome[1])

    def test_eyes_too_near_each_other_are_refused_with_the_number_of_pixels(self):
        eyes = project(175, 500, CAL, 1280, 720)
        outcome = ap.estimate_height(eyes, 1280, 720, CAL)
        self.assertIsNone(outcome[0])
        self.assertIn("px apart", outcome[1])

    def test_an_impossible_answer_asks_for_the_calibration_to_be_checked(self):
        eyes = project(175, 200, CAL, 1920, 1080)
        outcome = ap.estimate_height(eyes, 1920, 1080, dict(CAL, camera_height_cm=400))
        self.assertIsNone(outcome[0])
        self.assertIn("check the calibration", outcome[1])

    def test_a_tilted_head_halves_the_confidence(self):
        level = project(175, 200, CAL, 1920, 1080)
        (lx, ly), (rx, ry) = level
        mid_x, mid_y, half = (lx + rx) / 2, (ly + ry) / 2, (rx - lx) / 2
        turn = math.radians(20)                                    # the same gap, the line of the eyes tilted 20 degrees
        tilted = ((mid_x - half * math.cos(turn), mid_y - half * math.sin(turn)),
                  (mid_x + half * math.cos(turn), mid_y + half * math.sin(turn)))
        self.assertAlmostEqual(ap.estimate_height(tilted, 1920, 1080, CAL)[2], 0.5 * ap.estimate_height(level, 1920, 1080, CAL)[2],
                               places=3)

    def test_measure_reads_height_without_a_picture_of_the_face(self):
        frame = {"pixel_format": "gray8", "width": 1920, "height": 1080, "samples": bytes(10)}
        result = ap.measure(frame, project(180, 220, CAL, 1920, 1080), calibration=CAL, parts=["height_cm"])
        self.assertAlmostEqual(result["traits"]["height_cm"]["value"], 180, delta=0.2)
        self.assertIn("sd", result["traits"]["height_cm"]["detail"])
        self.assertIn("about 180 cm", ap.describe(result["traits"]["height_cm"]))


# ------------------------------------------------------------------- hands
def paint_nails(frame, hand, ratio, rgb=(240, 230, 230)):
    """The frame with a pale nail ``ratio`` finger-widths long at each fingertip of ``hand``."""
    w = frame["width"]
    samples = bytearray(frame["samples"])
    cx, cy = hand["centre"]
    finger = 0.19 * hand["palm_width"]
    for tx, ty in hand["tips"][:hand["fingers"]]:
        length = math.hypot(tx - cx, ty - cy)
        ux, uy = (tx - cx) / length, (ty - cy) / length
        for step in range(int(ratio * finger)):
            for across in range(-int(0.09 * hand["palm_width"]), int(0.09 * hand["palm_width"]) + 1):
                x, y = int(tx - ux * step - uy * across), int(ty - uy * step + ux * across)
                if 0 <= x < w and 0 <= y < frame["height"]:
                    i = (y * w + x) * 4
                    samples[i], samples[i + 1], samples[i + 2] = rgb[2], rgb[1], rgb[0]
    return dict(frame, samples=bytes(samples))


def hand_finder_hand(frame):
    from biometrics.engine import hand_finder
    return hand_finder.find_hands(frame)[0]


class HandTraitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame, _ = hands.picture(hands=[dict(seed="ap-1", cx=240, cy=215, texture="ap-1")])
        cls.hand = hand_finder_hand(cls.frame)

    def test_a_bare_fingertip_is_short_and_a_pale_nail_is_longer(self):
        plain = ap.measure_hand(self.frame, self.hand)["traits"]["nail_length"]
        self.assertEqual(plain["value"], "short")
        medium = ap.measure_hand(paint_nails(self.frame, self.hand, 0.2), self.hand)["traits"]["nail_length"]
        long_ = ap.measure_hand(paint_nails(self.frame, self.hand, 0.6), self.hand)["traits"]["nail_length"]
        self.assertEqual((medium["value"], long_["value"]), ("medium", "long"))
        self.assertLess(plain["detail"]["ratio"], medium["detail"]["ratio"])
        self.assertLess(medium["detail"]["ratio"], long_["detail"]["ratio"])

    def test_a_nail_reading_is_never_more_than_weakly_confident(self):
        for ratio in (0.0, 0.3, 0.7):
            reading = ap.measure_hand(paint_nails(self.frame, self.hand, ratio), self.hand)["traits"]["nail_length"]
            self.assertLessEqual(reading["confidence"], 0.3)

    def test_a_clean_palm_has_no_ink_and_a_dark_blue_patch_is_ink(self):
        self.assertEqual(ap.measure_hand(self.frame, self.hand)["traits"]["ink"]["value"], "none")
        samples = bytearray(self.frame["samples"])
        cx, cy = self.hand["centre"]
        for y in range(int(cy - 0.5 * self.hand["radius"]), int(cy + 0.3 * self.hand["radius"])):
            for x in range(int(cx - 0.5 * self.hand["radius"]), int(cx + 0.5 * self.hand["radius"])):
                i = (y * self.frame["width"] + x) * 4
                samples[i], samples[i + 1], samples[i + 2] = 120, 60, 30
        inked = ap.measure_hand(dict(self.frame, samples=bytes(samples)), self.hand)["traits"]["ink"]
        self.assertEqual(inked["value"], "likely")
        self.assertGreater(inked["detail"]["share"], 0.08)

    def test_a_hand_too_small_to_read_says_so(self):
        small = dict(self.hand, palm_width=40.0)
        result = ap.measure_hand(self.frame, small)
        self.assertEqual(result["traits"], {})
        self.assertIn("small", result["unavailable"]["nail_length"])

    def test_a_frame_with_no_colour_gives_no_hand_traits(self):
        gray = {"pixel_format": "gray8", "width": 480, "height": 360, "samples": bytes(480 * 360)}
        self.assertIn("no colour", ap.measure_hand(gray, self.hand)["unavailable"]["ink"])


class DescribeTests(unittest.TestCase):
    def test_readings_read_as_short_phrases(self):
        self.assertEqual(ap.describe({"value": "dark_brown", "confidence": 0.8, "detail": {}}), "dark brown")
        self.assertEqual(ap.describe({"value": True, "confidence": 0.7, "detail": {}}), "showing")
        self.assertEqual(ap.describe({"value": False, "confidence": 0.7, "detail": {}}), "not showing")
        self.assertEqual(ap.describe({"value": 2.3, "confidence": 0.4, "detail": {}}), "2.30")
        self.assertEqual(ap.describe({"value": 178.4, "confidence": 0.7, "detail": {"sd": 4.6}}), "about 178 cm, give or take 5")
        self.assertEqual(ap.describe(None), "not read")


if __name__ == "__main__":
    unittest.main()
