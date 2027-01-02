"""
File: biometrics/engine/appearance.py

Purpose
-------
Read the look of a person from one colour camera frame: eye colour, hair colour
and length, facial hair, glasses, smile and teeth, earrings and a nose ring,
freckles and moles, the width of the face, and -- when the camera's height, tilt
and field of view are known -- how tall they are; and, from a hand the hand
finder found, how long the nails are and whether there is ink on the palm. These
are SOFT biometrics: many change in a week (hair colour, hair length, facial
hair, glasses, earrings, nails) and none separates two people the way a
fingerprint does, so they are read with a confidence, stored with the profile's
history (biometrics/engine/trait_history.py) and used to describe and narrow, not
to decide.

Brisart Research Archive code with no outside library, in the same spirit as
face_finder: each trait is a direct measurement of a small region of the picture
placed from the two eyes, not a trained model.

Public interface:
- TRAITS, HAND_TRAITS, STABLE, CHANGEABLE, EXPRESSION, VALUES -- The trait names,
  the three kinds (see below) and the values each categorical trait can take.
- measure(frame, eyes, calibration=None, parts=None) -> {"traits": {name:
  {"value", "confidence", "detail"}}, "unavailable": {name: why not}, "eye_distance":
  px, "white_balance": gains or None} -- every trait of TRAITS read from the face
  whose two eyes are ``eyes`` (((x, y), (x, y)), left then right, in frame pixels);
  ``parts`` limits it to some traits; ``calibration`` is {"camera_height_cm",
  "camera_pitch_deg", "camera_vfov_deg"} or None.
- estimate_height(eyes, width, height, calibration) -> (centimetres, sd, confidence,
  detail) or (None, reason) -- the geometry on its own.
- measure_hand(frame, hand) -> {"traits", "unavailable"} for HAND_TRAITS from a
  hand_finder hand.
- describe(reading) -> a short phrase ("brown", "about 178 cm, give or take 5").
- classify_eye(pixels), classify_hair(pixels) -> the colour names, for the tests.
- EYE_COLOURS, HAIR_COLOURS, HAIR_LENGTHS, FACIAL_HAIR, NAIL_LENGTHS -- The values.

Kinds of trait: STABLE (eye colour, height, face width) hardly changes; CHANGEABLE
(hair colour and length, facial hair, glasses, earrings, nose ring, nail length,
ink, freckle count) can change in days or be taken off; EXPRESSION (smile, teeth
visible, teeth shade) changes from one frame to the next. trait_history compares
stable traits strongly, changeable ones weakly and expressions hardly at all.

Design notes:

Everything is placed from the eyes. With the distance between the pupils as the unit
``d`` (about 63 mm on an adult), a face has its hairline about 0.95 d above the eye
line, its cheeks 0.3 to 0.9 d below and beside, its lips about 1.2 d below, and its
chin about 1.9 d below; the regions are those proportions. The skin colour is taken
from the person's own forehead and cheeks, not a fixed range, so a hair or beard pixel
is "unlike this person's skin", which works for any skin tone and for blond hair a
fixed skin range would call skin.

The white of the eye is the white reference: it is the one thing on a face that is
white whatever the light, so its colour is the light's cast and its brightness the
exposure, and every pixel is corrected by it before any colour is named. Sensor noise
is kept from becoming a reading: the mouth is read on a 3 x 3 smoothed copy, and
earrings and a nose ring need a cluster of accent-coloured pixels, none of which may be
the colour of the person's hair (red hair is as saturated as gold).

Resolution decides what can be read. The iris is about 0.19 d across, so eye colour
needs d of about 60 px or more to have a dozen pixels of iris; the lips and teeth,
earrings and nostril need d of about 40 px. Below that a trait is "unavailable", with the
reason, not guessed. The confidence of each reading rises with the pixels it was made from.

Height is geometry, not a guess from the size of the head: the distance to the face
comes from the pixel distance between the eyes against a typical 63 mm (sd 3.5 mm), the
direction from where the eyes sit in the picture, and the camera's height above the floor,
its tilt and its field of view turn that into the eyes' height above the floor; standing
stature is that plus 11.5 cm (sd 1.2 cm). It assumes the person is standing, facing the
camera, and the three calibration numbers are right. The stated sd combines four errors:
the typical eye gap together with where the eyes were put (1 px), the eye-to-top constant,
a degree of tilt and 1.5 cm of camera height.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.face_finder (rgb_window, skin_pixel).
Standard library: colorsys, math.
Imported by: biometrics/engine/trait_history.py (the value lists), gui/widgets/live_view.py
(measuring each face followed), biometrics/app.py (``traits`` commands).
Covered by tests: biometrics/tests/test_appearance.py.

Settings / parameters
---------------------
- IPD_CM = 6.3 (sd IPD_SD_CM = 0.35); EYE_TO_STATURE_CM = 11.5 (sd 1.2); EYE_LOCATION_SD_PX = 1 --
  the error of the pixel distance between the eyes, added to the stated sd (it dominates when
  the face is small).
- MIN_IRIS_PX = 6 -- least iris width (0.19 d) for an eye colour; MIN_D_FOR_MOUTH = 36,
  MIN_D_FOR_HEIGHT = 24, MIN_D_FOR_SKIN = 40 -- least eye distance in px for each group.
- SKIN_GAP = 30 -- colour distance (0 to 441) beyond which a pixel is not this person's skin;
  HAIR_GAP = 40 -- within which a pixel is the same colour as the hair.
- SMILE_WIDTH = 0.92 -- mouth width over eye distance at which a mouth counts as smiling
  (a relaxed mouth is about 0.8); TEETH_MIN_FRACTION = 0.06; teeth are pixels nearly colourless
  (saturation TEETH_MAX_SATURATION = 0.22 or less) and at least as bright as the person's skin
  less 20 and as TEETH_MIN_LUMA = 150 (a cutoff fixed above the skin's brightness drops the edge
  rows of a strip only 4 pixels tall).
- ROLL_LIMIT_DEG = 12 -- a tilt of the eye line past this halves the height's confidence.
- Confidence ceilings: eye colour 0.85, hair 0.8, facial hair 0.7, glasses 0.7, smile 0.7,
  earrings 0.35, nose ring 0.3, freckles 0.4, face width 0.4, height 0.8, nails and ink 0.3.

Edge cases
----------
- eyes is None, or the eyes are closer than 8 px: nothing is read, and ``unavailable``
  says so for every trait.
- A region partly outside the picture is read for the part that is inside; if too little is
  left the trait is unavailable.
- Hair is the same colour as the skin (very light blond on pale skin) or covers the forehead:
  the hairline band looks like skin and hair colour is unavailable ("no hair seen"), hair length
  bald. A hat or a hood reads as hair of its own colour.
- Hair the colour of the wall behind the head: hair length is given with a quarter of its
  confidence and a note.
- Glasses are read from a dark frame 0.38 to 0.56 d from each eye; rimless glasses, a thin light
  frame and sunglasses that cover the whole eye are not told apart from none / from eyes.
- A person who is not facing the camera squeezes the distance between the eyes; height, face width
  and the mouth read larger and less reliably (the confidence falls with the tilt of the eye line,
  not with the turn of the head, which a single frame cannot see).

Known limitations
-----------------
- Every reading was made and tested on drawn heads and drawn hands with flat colour, not on a
  real camera, real light or real people (KI-063). Colour in particular depends on white balance,
  light and the camera's own processing; the readings have no known accuracy on real video.
- Earrings, a nose ring, freckles, face width, nails and ink are weak readings (confidence at
  most 0.4) because a webcam gives them a few pixels each.
- Height needs the camera's height, tilt and field of view, measured by the user, and a person
  standing; a seated, stooped or leaning person reads wrong without saying so (KI-065).
- Nails from a palm-side view are mostly hidden: the reading sees only a colour change at the
  fingertip, so it is a weak guess.
- Teeth shade from a webcam is mostly the camera's white balance.
- Speed: measure() takes tens to a few hundred milliseconds per face (pure Python, one
  development core; it grows with the face's size in pixels); two traits cost a fraction of that.
- In Live View the eyes come from face_finder, whose skin-colour range decides which faces are
  found at all (KI-053).
- It does not read breasts, buttocks, the abdomen or any bare body area, and never will here:
  measuring a person's body under or instead of their clothes is not something this tool does.

Examples
--------
Call shapes only, not a runnable script: frame and eyes stand for values the caller supplies.

::

    from biometrics.engine import appearance
    result = appearance.measure(frame, eyes, calibration={"camera_height_cm": 150,
                                                          "camera_pitch_deg": 8,
                                                          "camera_vfov_deg": 50})
    for name, reading in result["traits"].items():
        print(name, appearance.describe(reading))
"""

import colorsys
import math

from biometrics.engine import face_finder

IPD_CM, IPD_SD_CM = 6.3, 0.35
EYE_TO_STATURE_CM, EYE_TO_STATURE_SD = 11.5, 1.2
EYE_LOCATION_SD_PX = 1.0
MIN_IRIS_PX = 6
MIN_D_FOR_MOUTH, MIN_D_FOR_HEIGHT, MIN_D_FOR_SKIN = 36, 24, 40
SKIN_GAP, HAIR_GAP = 30, 40
SMILE_WIDTH, TEETH_MIN_FRACTION = 0.92, 0.06
TEETH_MIN_LUMA, TEETH_MAX_SATURATION = 150, 0.22
ROLL_LIMIT_DEG = 12.0

EYE_COLOURS = ("brown", "hazel", "green", "blue", "gray")
HAIR_COLOURS = ("black", "dark_brown", "brown", "red", "blond", "gray", "white")
HAIR_LENGTHS = ("bald", "short", "medium", "long")
FACIAL_HAIR = ("none", "moustache", "beard")
NAIL_LENGTHS = ("short", "medium", "long")
VALUES = {      # every value a categorical trait can take (trait_history checks what a person types against these)
    "eye_colour": EYE_COLOURS, "hair_colour": HAIR_COLOURS, "hair_length": HAIR_LENGTHS, "facial_hair": FACIAL_HAIR,
    "glasses": ("yes", "no"), "smile": ("smiling", "neutral"), "teeth_shade": ("white", "natural", "yellowish"),
    "earrings": ("none", "one", "both"), "nose_ring": ("yes", "no"), "skin_marks": ("none", "few", "many"),
    "nail_length": NAIL_LENGTHS, "ink": ("none", "likely"),
}
TRAITS = ("eye_colour", "hair_colour", "hair_length", "facial_hair", "glasses", "smile", "teeth_visible",
          "teeth_shade", "earrings", "nose_ring", "skin_marks", "face_width_ratio", "height_cm")
HAND_TRAITS = ("nail_length", "ink")
STABLE = ("eye_colour", "height_cm", "face_width_ratio")
CHANGEABLE = ("hair_colour", "hair_length", "facial_hair", "glasses", "earrings", "nose_ring", "skin_marks",
              "nail_length", "ink")
EXPRESSION = ("smile", "teeth_visible", "teeth_shade")


# ------------------------------------------------------------------- colour helpers
def _median(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def _med_rgb(pixels):
    return (_median([p[0] for p in pixels]), _median([p[1] for p in pixels]), _median([p[2] for p in pixels]))


def _dist(a, b) -> float:
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _luma(p) -> float:
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def _hsv(p):
    return colorsys.rgb_to_hsv(p[0] / 255.0, p[1] / 255.0, p[2] / 255.0)


class _View:
    """One window of a frame at full resolution, read by frame coordinates and (once the white of the eye has
    been read) corrected by the gains in ``gain``."""

    def __init__(self, frame, box):
        window = face_finder.rgb_window(frame, box)
        self.ok = window is not None
        self.gain = None                 # (r, g, b) multipliers once the white of the eye has been read
        if self.ok:
            self.x0, self.y0, self.w, self.h, self.data = window

    def pixel(self, x, y):
        i, j = int(x) - self.x0, int(y) - self.y0
        if 0 <= i < self.w and 0 <= j < self.h:
            k = (j * self.w + i) * 3
            if self.gain is None:
                return (self.data[k], self.data[k + 1], self.data[k + 2])
            gr, gg, gb = self.gain
            return (min(255, int(self.data[k] * gr)), min(255, int(self.data[k + 1] * gg)),
                    min(255, int(self.data[k + 2] * gb)))
        return None

    def region(self, left, top, right, bottom, step=1):
        """[(x, y, (r, g, b))] for the pixels of the box that are inside the window."""
        out = []
        x_from, x_to = max(int(left), self.x0), min(int(right), self.x0 + self.w)
        y_from, y_to = max(int(top), self.y0), min(int(bottom), self.y0 + self.h)
        gain = self.gain
        for y in range(y_from, y_to, step):
            base = ((y - self.y0) * self.w - self.x0) * 3
            for x in range(x_from, x_to, step):
                k = base + x * 3
                if gain is None:
                    out.append((x, y, (self.data[k], self.data[k + 1], self.data[k + 2])))
                else:
                    out.append((x, y, (min(255, int(self.data[k] * gain[0])), min(255, int(self.data[k + 1] * gain[1])),
                                       min(255, int(self.data[k + 2] * gain[2])))))
        return out


def _smoothed(view, left, top, right, bottom):
    """[(x, y, (r, g, b))] for the box with every pixel replaced by the mean of its 3 x 3 neighbourhood: sensor
    noise shrinks to a third while a lip, several pixels tall, is kept."""
    x_from, x_to = max(int(left), view.x0 + 1), min(int(right), view.x0 + view.w - 1)
    y_from, y_to = max(int(top), view.y0 + 1), min(int(bottom), view.y0 + view.h - 1)
    if x_to <= x_from or y_to <= y_from:
        return []
    rows = {}
    for y in range(y_from - 1, y_to + 1):
        rows[y] = {x: view.pixel(x, y) for x in range(x_from - 1, x_to + 1)}
    out = []
    for y in range(y_from, y_to):
        for x in range(x_from, x_to):
            total = [0, 0, 0]
            for dy in (-1, 0, 1):
                line = rows[y + dy]
                for dx in (-1, 0, 1):
                    p = line[x + dx]
                    total[0] += p[0]
                    total[1] += p[1]
                    total[2] += p[2]
            out.append((x, y, (total[0] // 9, total[1] // 9, total[2] // 9)))
    return out


def _step(d):
    return max(1, int(d // 40))


def _reading(value, confidence, **detail):
    return {"value": value, "confidence": round(max(0.0, min(1.0, confidence)), 3), "detail": detail}


# ------------------------------------------------------------------- classifying colours
def classify_eye(pixels) -> tuple:
    """(colour name or None, {colour: share}) for iris pixels (r, g, b): brown, hazel (brown and green
    mixed), green, blue or gray; sclera, eyelid-bright and near-black pixels are left out by the caller."""
    votes = dict.fromkeys(("brown", "blue", "green", "gray"), 0)
    for p in pixels:
        h, s, v = _hsv(p)
        if s < 0.18:
            votes["gray"] += 1
        elif 0.5 <= h <= 0.75:
            votes["blue"] += 1
        elif 0.19 <= h < 0.5:
            votes["green"] += 1
        else:
            votes["brown"] += 1
    total = sum(votes.values())
    if not total:
        return None, {}
    share = {k: v / total for k, v in votes.items()}
    if share["blue"] >= 0.5:
        return "blue", share
    if share["green"] >= 0.5:
        return "green", share
    if share["green"] >= 0.2 and share["brown"] >= 0.2:
        return "hazel", share
    if share["brown"] >= 0.4:
        return "brown", share
    if share["gray"] >= 0.5:
        return "gray", share
    return None, share


def classify_hair(pixels) -> tuple:
    """(colour name, (h, s, v)) for hair pixels (r, g, b): black, dark_brown, brown, red, blond, gray or white,
    from their median colour."""
    rgb = _med_rgb(pixels)
    h, s, v = _hsv(rgb)
    if v < 0.2:
        return "black", (h, s, v)
    if s < 0.16:
        return ("white" if v > 0.72 else "gray"), (h, s, v)
    if (h < 0.04 or h > 0.93) and s >= 0.5 and v >= 0.4:
        return "red", (h, s, v)
    if v >= 0.62 and 0.08 <= h <= 0.2:
        return "blond", (h, s, v)
    return ("brown" if v >= 0.38 else "dark_brown"), (h, s, v)


def _is_accent(p, reference) -> bool:
    """A pixel that is neither skin nor hair-dark: bright silver/white, or a saturated metal or stone colour."""
    h, s, v = _hsv(p)
    if v >= 0.9 and s <= 0.14 and _dist(p, reference) > 45:
        return True
    return s >= 0.55 and v >= 0.55 and _dist(p, reference) > 70 and not (0.0 <= h <= 0.07 and s < 0.7)


# ------------------------------------------------------------------- the traits
def _skin_reference(view, cx, cy, d):
    windows = ((cx - 0.3 * d, cy - 0.85 * d, cx + 0.3 * d, cy - 0.55 * d),
               (cx - 0.75 * d, cy + 0.3 * d, cx - 0.45 * d, cy + 0.7 * d),
               (cx + 0.45 * d, cy + 0.3 * d, cx + 0.75 * d, cy + 0.7 * d))
    pixels = []
    for box in windows:
        pixels += [p for _x, _y, p in view.region(*box, step=_step(d))]
    return _med_rgb(pixels) if len(pixels) >= 12 else None


def _white_balance(view, eyes, d, ref_raw):
    """The gains that make the white of the eye neutral and bright, or None: the sclera is the one thing
    on a face that is white whatever the light, so its colour is the light's cast and its brightness the
    exposure. Only pixels that are bright, nearly colourless and unlike the person's skin count."""
    r_i = 0.095 * d
    found = []
    for ex, ey in eyes:
        for sign in (-1, 1):
            x_a, x_b = sorted((ex + sign * 1.15 * r_i, ex + sign * 1.9 * r_i))
            for _x, _y, p in view.region(x_a, ey - 0.35 * r_i, x_b + 1, ey + 0.35 * r_i + 1):
                h, s, v = _hsv(p)
                if v > 0.55 and s < 0.25 and _dist(p, ref_raw) > 40:
                    found.append(p)
    if len(found) < 6:
        return None
    sr, sg, sb = _med_rgb(found)
    mean = (sr + sg + sb) / 3.0
    if mean < 60:
        return None
    lift = 235.0 / mean if mean < 200 else 1.0
    return tuple(max(0.5, min(2.0, lift * mean / c)) if c else 1.0 for c in (sr, sg, sb))


def _eye_colour(view, eyes, d):
    r_i = 0.095 * d
    if 2 * r_i < MIN_IRIS_PX:
        return None, f"the iris is {2 * r_i:.0f} px across; at least {MIN_IRIS_PX} are needed"
    pixels = []
    for ex, ey in eyes:
        for x, y, p in view.region(ex - r_i, ey - r_i, ex + r_i + 1, ey + r_i + 1):
            radius = math.hypot(x - ex, y - ey)
            if not 0.5 * r_i <= radius <= 0.95 * r_i:
                continue
            h, s, v = _hsv(p)
            if v < 0.12 or (v > 0.8 and s < 0.2):
                continue
            pixels.append(p)
    if len(pixels) < 8:
        return None, "too few iris pixels could be read (eyes closed, covered or glare)"
    name, share = classify_eye(pixels)
    if name is None:
        return None, "the iris colour is unclear"
    confidence = min(0.85, 0.85 * min(1.0, 2 * r_i / 16) * min(1.0, len(pixels) / 40))
    return _reading(name, confidence, share={k: round(v, 2) for k, v in share.items()}, pixels=len(pixels)), None


def _hair(view, cx, cy, d, ref):
    """(colour reading, bald reading, hair rgb, why not): the band above the forehead is hair when it is
    unlike this person's skin, and bald when it is not."""
    band = view.region(cx - 0.6 * d, cy - 1.25 * d, cx + 0.6 * d, cy - 0.95 * d, step=_step(d))
    if len(band) < 12:
        return None, None, None, "the top of the head is outside the picture"
    hair = [p for _x, _y, p in band if _dist(p, ref) > SKIN_GAP]
    if len(hair) < 0.5 * len(band):
        return (None, _reading("bald", 0.5, band_unlike_skin=round(len(hair) / len(band), 2)), None,
                "no hair seen (the top of the head is skin coloured)")
    name, hsv = classify_hair(hair)
    median = _med_rgb(hair)
    confidence = 0.8 * min(1.0, d / 60.0)
    return _reading(name, confidence, rgb=median, hsv=tuple(round(x, 2) for x in hsv)), None, median, None


def _hair_length(view, cx, cy, d, hair_rgb):
    step = _step(d)

    def share(left, top, right, bottom):
        pixels = [p for _x, _y, p in view.region(left, top, right, bottom, step)]
        return (sum(1 for p in pixels if _dist(p, hair_rgb) < HAIR_GAP) / len(pixels)) if len(pixels) >= 12 else None

    sides = []
    for sign in (-1, 1):
        x_a, x_b = sorted((cx + sign * 1.2 * d, cx + sign * 1.55 * d))
        sides.append((share(x_a, cy + 0.3 * d, x_b, cy + 1.0 * d), share(x_a, cy + 1.3 * d, x_b, cy + 2.2 * d)))
    middle = max((s[0] for s in sides if s[0] is not None), default=None)
    low = max((s[1] for s in sides if s[1] is not None), default=None)
    if middle is None and low is None:
        return None, "the sides of the head are outside the picture"
    value = "long" if (low or 0) >= 0.3 else "medium" if (middle or 0) >= 0.35 else "short"
    outside = view.region(cx - 2.1 * d, cy + 0.3 * d, cx - 1.8 * d, cy + 1.0 * d, step) + \
        view.region(cx + 1.8 * d, cy + 0.3 * d, cx + 2.1 * d, cy + 1.0 * d, step)
    confidence, note = 0.65 * min(1.0, d / 60.0), ""
    if len(outside) >= 12 and _dist(_med_rgb([p for _x, _y, p in outside]), hair_rgb) < HAIR_GAP:
        confidence, note = confidence / 4, "the background is the colour of the hair"
    return _reading(value, confidence, side_share=(None if middle is None else round(middle, 2),
                                                  None if low is None else round(low, 2)), note=note), None


def _facial_hair(view, cx, cy, d, ref):
    step = _step(d)
    dark = _luma(ref) - 30

    def share(left, top, right, bottom):
        pixels = view.region(left, top, right, bottom, step)
        if len(pixels) < 12:
            return None
        return sum(1 for _x, _y, p in pixels if _dist(p, ref) > 45 and _luma(p) < dark and p[0] - p[1] < 45) / len(pixels)

    lip = share(cx - 0.35 * d, cy + 0.88 * d, cx + 0.35 * d, cy + 1.04 * d)
    chin = share(cx - 0.45 * d, cy + 1.5 * d, cx + 0.45 * d, cy + 1.85 * d)
    if lip is None and chin is None:
        return None, "the lower face is outside the picture"
    value = "beard" if (chin or 0) >= 0.4 else "moustache" if (lip or 0) >= 0.35 else "none"
    return _reading(value, 0.7 * min(1.0, d / 60.0), lip_share=lip, chin_share=chin), None


def _glasses(view, eyes, d, ref):
    dark = _luma(ref) - 50
    shares = []
    for ex, ey in eyes:
        hits = total = 0
        for k in range(0, 23):
            angle = math.radians(-20 + k * 10)                  # the sides and the lower half of the frame
            seen = []
            for tenth in range(38, 57, 2):                      # a frame may sit anywhere from 0.38 d to 0.56 d out
                p = view.pixel(ex + tenth / 100.0 * d * math.cos(angle), ey + tenth / 100.0 * d * math.sin(angle))
                if p is not None:
                    seen.append(_luma(p))
            if len(seen) >= 6:
                total += 1
                hits += min(seen) < dark
        if total < 16:
            return None, "the eyes are too near the edge of the picture"
        shares.append(hits / total)
    value = "yes" if min(shares) >= 0.6 else "no"
    return _reading(value, 0.7 * min(1.0, d / 60.0), ring_share=[round(s, 2) for s in shares]), None


def _mouth(view, cx, cy, d, ref):
    ref_red = ref[0] - ref[1]
    band = _smoothed(view, cx - 0.75 * d, cy + 0.85 * d, cx + 0.75 * d, cy + 1.6 * d)
    lips = [(x, y) for x, y, p in band if (p[0] - p[1]) - ref_red >= 25 and _dist(p, ref) > 25]
    if len(lips) < 8:
        return None, "the lips could not be found"
    row = _median([y for _x, y in lips])
    reach = 0.12 * d
    inside = _smoothed(view, cx - 0.75 * d, row - reach, cx + 0.75 * d, row + reach + 1)
    cutoff = max(TEETH_MIN_LUMA, _luma(ref) - 20)           # nearly colourless, and not much darker than the skin
    teeth = [(x, y) for x, y, p in inside if _luma(p) >= cutoff and _hsv(p)[1] <= TEETH_MAX_SATURATION]
    mouth_pixels = [(x, y) for x, y, p in inside if ((p[0] - p[1]) - ref_red >= 25 and _dist(p, ref) > 25)] + teeth
    if len(mouth_pixels) < 8:
        return None, "the mouth could not be measured"
    xs = sorted({x for x, _y in mouth_pixels})
    runs, start, last = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - last > 0.1 * d:
            runs.append((start, last))
            start = x
        last = x
    runs.append((start, last))
    left, right = max(runs, key=lambda run: run[1] - run[0])
    width = (right - left + 1) / d
    area = max(1, int((right - left + 1) * (2 * reach)))
    fraction = len(teeth) / area
    visible = len(teeth) >= 10 and fraction >= TEETH_MIN_FRACTION
    shade = None
    if visible:
        teeth_at = set(teeth)
        colours = [p for x, y, p in inside if (x, y) in teeth_at]
        warm = _median([p[0] - p[2] for p in colours])
        brightness = _median([_luma(p) for p in colours])
        shade = "yellowish" if warm >= 45 else "white" if (warm < 25 and brightness > 215) else "natural"
    return {"width": width, "teeth_fraction": fraction, "visible": visible, "shade": shade}, None


def _accents(view, cx, cy, d, ref, box, hair=None):
    """(accent pixel count, skin share) in one window: pieces of metal or stone on skin. A pixel counts only
    if two of its eight neighbours are accents too, so sensor noise (one odd pixel at a time) does not, and a
    pixel the colour of the person's hair (red hair is as saturated as gold) never counts."""
    pixels = view.region(*box, step=1)
    if len(pixels) < 12:
        return None, 0.0
    skin = sum(1 for _x, _y, p in pixels if _dist(p, ref) < SKIN_GAP + 15)
    spots = {(x, y) for x, y, p in pixels if _is_accent(p, ref) and (hair is None or _dist(p, hair) >= HAIR_GAP)}
    count = sum(1 for (x, y) in spots
                if sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and (x + dx, y + dy) in spots) >= 2)
    return count, skin / len(pixels)


def _earrings(view, cx, cy, d, ref, hair=None):
    found, seen = [], 0
    for sign in (-1, 1):
        x_a, x_b = sorted((cx + sign * 1.05 * d, cx + sign * 1.32 * d))
        count, skin = _accents(view, cx, cy, d, ref, (x_a, cy + 0.42 * d, x_b, cy + 0.98 * d), hair)
        if count is None or skin < 0.3:
            found.append(None)
            continue
        seen += 1
        found.append(count >= 3)
    if not seen:
        return None, "both ears are covered or outside the picture"
    worn = sum(1 for f in found if f)
    value = "both" if worn == 2 else "one" if worn == 1 else "none"
    return _reading(value, 0.35 * min(1.0, d / 70.0), ears_seen=seen), None


def _nose_ring(view, cx, cy, d, ref, hair=None):
    count, skin = _accents(view, cx, cy, d, ref, (cx - 0.32 * d, cy + 0.62 * d, cx + 0.32 * d, cy + 0.88 * d), hair)
    if count is None or skin < 0.3:
        return None, "the nostrils could not be seen"
    return _reading("yes" if count >= 2 else "no", 0.3 * min(1.0, d / 70.0), accents=count), None


def _skin_marks(view, cx, cy, d, ref):
    dark, marks, seen = _luma(ref) - 28, 0, 0
    lo, hi = max(3, int(math.pi * (0.02 * d) ** 2)), math.pi * (0.12 * d) ** 2
    for sign in (-1, 1):
        x_a, x_b = sorted((cx + sign * 0.3 * d, cx + sign * 0.85 * d))
        pixels = view.region(x_a, cy + 0.15 * d, x_b, cy + 0.95 * d, 1)
        if len(pixels) < 50:
            continue
        seen += 1
        xs, ys = {p[0] for p in pixels}, {p[1] for p in pixels}
        left, right, top, bottom = min(xs), max(xs), min(ys), max(ys)
        spot = {(x, y) for x, y, p in pixels if _dist(p, ref) > 35 and _luma(p) < dark}
        done = set()
        for start in spot:
            if start in done:
                continue
            stack, blob, edge = [start], [], False
            done.add(start)
            while stack:
                x, y = stack.pop()
                blob.append((x, y))
                edge = edge or x in (left, right) or y in (top, bottom)
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if n in spot and n not in done:
                        done.add(n)
                        stack.append(n)
            if lo <= len(blob) <= hi and not edge:
                marks += 1
    if not seen:
        return None, "the cheeks could not be seen"
    value = "none" if marks == 0 else "few" if marks <= 3 else "many"
    return _reading(value, 0.4 * min(1.0, d / 70.0), count=marks, cheeks_seen=seen), None


def _face_width(view, cx, cy, d, ref):
    y = cy + 0.62 * d                      # below a glasses frame and above the mouth
    tolerance = max(4, int(0.1 * d))        # a freckle or a mole does not end the face

    def reach(sign):
        gap, x = 0, cx
        while abs(x - cx) < 1.8 * d:
            p = view.pixel(x, y)
            if p is None:
                return None
            gap = gap + 1 if _dist(p, ref) >= 40 else 0
            if gap >= tolerance:
                return abs(x - cx) - tolerance + 1
            x += sign
        return None

    left, right = reach(-1), reach(1)
    if left is None or right is None:
        return None, "the edges of the face could not be found"
    return _reading(round((left + right) / d, 3), 0.4 * min(1.0, d / 70.0)), None


def estimate_height(eyes, width, height, calibration):
    """(stature cm, sd cm, confidence, detail) for a standing person facing the camera, from the eyes'
    place in the picture and the camera's height, tilt and field of view; (None, reason) when it cannot."""
    if not calibration or any(calibration.get(k) is None for k in ("camera_height_cm", "camera_pitch_deg",
                                                                   "camera_vfov_deg")):
        return None, "the camera's height, tilt and field of view are not set (biometrics traits calibrate)"
    (lx, ly), (rx, ry) = eyes
    px = math.hypot(rx - lx, ry - ly)
    if px < MIN_D_FOR_HEIGHT:
        return None, f"the eyes are {px:.0f} px apart; at least {MIN_D_FOR_HEIGHT} are needed"
    hc, pitch = float(calibration["camera_height_cm"]), math.radians(float(calibration["camera_pitch_deg"]))
    vfov = math.radians(float(calibration["camera_vfov_deg"]))
    f = (height / 2.0) / math.tan(vfov / 2.0)
    v = (ly + ry) / 2.0 - height / 2.0
    depth = f * IPD_CM / px
    t = v / f
    eye_height = hc - depth * (math.sin(pitch) + t * math.cos(pitch))
    stature = eye_height + EYE_TO_STATURE_CM
    lever = depth * (math.sin(pitch) + t * math.cos(pitch))
    relative = math.sqrt((IPD_SD_CM / IPD_CM) ** 2 + (EYE_LOCATION_SD_PX / px) ** 2)   # the typical eye gap and where the eyes were put
    parts = (abs(lever) * relative, EYE_TO_STATURE_SD, 1.5, abs(depth) * math.radians(1.0))
    sd = math.sqrt(sum(p * p for p in parts))
    roll = abs(math.degrees(math.atan2(ry - ly, rx - lx)))
    roll = min(roll, 180 - roll)
    confidence = 0.8 * (0.5 if roll > ROLL_LIMIT_DEG else 1.0) * min(1.0, px / 40.0)
    if not 100 <= stature <= 230:
        return None, f"the result ({stature:.0f} cm) is outside 100 to 230 cm: check the calibration"
    return round(stature, 1), round(sd, 1), confidence, {"distance_cm": round(depth, 0), "roll_deg": round(roll, 1)}


# ------------------------------------------------------------------- measuring a face
def measure(frame, eyes, calibration=None, parts=None) -> dict:
    """Read every trait of TRAITS (or ``parts``) from the face whose eyes are ``eyes``."""
    wanted = set(TRAITS if parts is None else parts) & set(TRAITS)
    result = {"traits": {}, "unavailable": {}, "eye_distance": 0.0}

    def fail(names, why):
        for name in names:
            if name in wanted:
                result["unavailable"][name] = why

    if not eyes:
        fail(TRAITS, "no eyes were found")
        return result
    (lx, ly), (rx, ry) = eyes
    d = math.hypot(rx - lx, ry - ly)
    result["eye_distance"] = round(d, 1)
    if d < 8:
        fail(TRAITS, f"the eyes are {d:.0f} px apart")
        return result
    cx, cy = (lx + rx) / 2.0, (ly + ry) / 2.0

    def put(name, outcome):
        if name not in wanted:
            return
        reading, why = outcome
        if reading is None:
            result["unavailable"][name] = why
        else:
            result["traits"][name] = reading

    if "height_cm" in wanted:
        outcome = estimate_height(eyes, frame["width"], frame["height"], calibration)
        if outcome[0] is None:
            result["unavailable"]["height_cm"] = outcome[1]
        else:
            cm, sd, confidence, detail = outcome
            result["traits"]["height_cm"] = _reading(cm, confidence, sd=sd, **detail)
    needs_view = wanted - {"height_cm"}
    if not needs_view:
        return result
    view = _View(frame, (cx - 2.4 * d, cy - 2.0 * d, cx + 2.4 * d, cy + 2.8 * d))
    if not view.ok:
        fail(needs_view, "the frame has no colour")
        return result
    small = d < MIN_D_FOR_SKIN
    skin_traits = needs_view - {"eye_colour"}
    if not small and 2 * 0.095 * d >= MIN_IRIS_PX:
        ref_raw = _skin_reference(view, cx, cy, d)
        if ref_raw is not None:
            view.gain = _white_balance(view, eyes, d, ref_raw)
            result["white_balance"] = None if view.gain is None else tuple(round(g, 2) for g in view.gain)
    ref = None if small else _skin_reference(view, cx, cy, d)
    if small or ref is None:
        if "eye_colour" in wanted:
            put("eye_colour", _eye_colour(view, eyes, d))        # the iris needs no skin reference, only its own pixels
        fail(skin_traits, f"the face is too small ({d:.0f} px between the eyes; {MIN_D_FOR_SKIN} needed)" if small
             else "the skin could not be sampled (forehead and cheeks outside the picture)")
        return result
    if "eye_colour" in wanted:
        put("eye_colour", _eye_colour(view, eyes, d))
    hair_rgb = None
    if wanted & {"hair_colour", "hair_length", "earrings", "nose_ring"}:
        colour, bald, median, why = _hair(view, cx, cy, d, ref)
        hair_rgb = median
        if colour is None:
            if "hair_colour" in wanted:
                result["unavailable"]["hair_colour"] = why
            if "hair_length" in wanted:
                if bald is not None:
                    result["traits"]["hair_length"] = bald
                else:
                    result["unavailable"]["hair_length"] = why
        else:
            if "hair_colour" in wanted:
                result["traits"]["hair_colour"] = colour
            if "hair_length" in wanted:
                put("hair_length", _hair_length(view, cx, cy, d, median))
    if "facial_hair" in wanted:
        put("facial_hair", _facial_hair(view, cx, cy, d, ref))
    if "glasses" in wanted:
        put("glasses", _glasses(view, eyes, d, ref))
    if wanted & {"smile", "teeth_visible", "teeth_shade"}:
        if d < MIN_D_FOR_MOUTH:
            fail(("smile", "teeth_visible", "teeth_shade"), f"the face is too small for the mouth ({d:.0f} px)")
        else:
            mouth, why = _mouth(view, cx, cy, d, ref)
            if mouth is None:
                fail(("smile", "teeth_visible", "teeth_shade"), why)
            else:
                confidence = 0.7 * min(1.0, d / 60.0)
                if "smile" in wanted:
                    smiling = mouth["width"] >= SMILE_WIDTH or mouth["visible"]
                    result["traits"]["smile"] = _reading("smiling" if smiling else "neutral", confidence,
                                                         width=round(mouth["width"], 2))
                if "teeth_visible" in wanted:
                    result["traits"]["teeth_visible"] = _reading(mouth["visible"], confidence,
                                                                 fraction=round(mouth["teeth_fraction"], 3))
                if "teeth_shade" in wanted:
                    if mouth["shade"]:
                        result["traits"]["teeth_shade"] = _reading(mouth["shade"], confidence * 0.5)
                    else:
                        result["unavailable"]["teeth_shade"] = "the teeth are not showing"
    if "earrings" in wanted:
        put("earrings", _earrings(view, cx, cy, d, ref, hair_rgb))
    if "nose_ring" in wanted:
        put("nose_ring", _nose_ring(view, cx, cy, d, ref, hair_rgb))
    if "skin_marks" in wanted:
        put("skin_marks", _skin_marks(view, cx, cy, d, ref))
    if "face_width_ratio" in wanted:
        put("face_width_ratio", _face_width(view, cx, cy, d, ref))
    return result


# ------------------------------------------------------------------- hands
def measure_hand(frame, hand) -> dict:
    """Read HAND_TRAITS from a hand_finder hand: the colour change at each fingertip (nail length) and the
    share of the palm disc that is not skin coloured (ink)."""
    result = {"traits": {}, "unavailable": {}}
    cx, cy = hand["centre"]
    radius, palm = hand["radius"], hand["palm_width"]
    if palm < 60:
        why = f"the hand is small ({palm:.0f} px across the palm)"
        result["unavailable"] = {"nail_length": why, "ink": why}
        return result
    tips = hand.get("tips", [])[:hand.get("fingers", 0)]
    margin = 0.4 * palm
    view = _View(frame, (cx - 2.5 * radius - margin, cy - 2.5 * radius - margin,
                         cx + 2.5 * radius + margin, cy + 2.5 * radius + margin))
    if not view.ok:
        why = "the frame has no colour"
        result["unavailable"] = {"nail_length": why, "ink": why}
        return result
    finger = 0.19 * palm
    ratios = []
    for tx, ty in tips:
        length = math.hypot(tx - cx, ty - cy) or 1.0
        ux, uy = (tx - cx) / length, (ty - cy) / length
        pad = []
        for k in range(6):
            back = (1.0 + 0.1 * k) * finger
            p = view.pixel(tx - ux * back, ty - uy * back)
            if p is not None:
                pad.append(p)
        if len(pad) < 4:
            continue
        pad_rgb = _med_rgb(pad)
        run = gap = 0
        for step in range(0, int(1.2 * finger)):
            p = view.pixel(tx - ux * step, ty - uy * step)
            if p is None:
                break
            if _dist(p, pad_rgb) > 35:
                run, gap = step + 1, 0
            else:
                gap += 1
                if gap > 2:
                    break
        ratios.append(run / finger)
    if len(ratios) >= 2:
        ratio = _median(ratios)
        value = "short" if ratio < 0.10 else "medium" if ratio < 0.30 else "long"
        result["traits"]["nail_length"] = _reading(value, 0.3, ratio=round(ratio, 2), fingers=len(ratios))
    else:
        result["unavailable"]["nail_length"] = "the fingertips could not be read"
    skin = face_finder.skin_pixel
    inside = [(x, y, p) for x, y, p in view.region(cx - 0.9 * radius, cy - 0.9 * radius, cx + 0.9 * radius,
                                                   cy + 0.9 * radius, step=max(1, int(radius // 25)))
              if math.hypot(x - cx, y - cy) <= 0.9 * radius]
    if len(inside) >= 40:
        ink = sum(1 for _x, _y, p in inside if not skin(p[0], p[1], p[2])) / len(inside)
        result["traits"]["ink"] = _reading("likely" if ink >= 0.08 else "none", 0.3, share=round(ink, 3))
    else:
        result["unavailable"]["ink"] = "the palm could not be read"
    return result


def describe(reading) -> str:
    """A short phrase for one reading."""
    if reading is None:
        return "not read"
    value = reading["value"]
    detail = reading.get("detail") or {}
    if isinstance(value, bool):
        return "showing" if value else "not showing"
    if isinstance(value, (int, float)) and "sd" in detail:
        return f"about {value:.0f} cm, give or take {detail['sd']:.0f}"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value).replace("_", " ")
