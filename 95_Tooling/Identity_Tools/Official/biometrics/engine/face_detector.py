"""
File: biometrics/engine/face_detector.py

Purpose
-------
Find the faces in a colour camera picture by their EYES, not by their skin colour. The search it replaces (a fixed
skin-colour range, then blobs, then eyes inside them) found none of the two darkest drawn skin tones, lost faces
against a wood-coloured backdrop and placed the eyes several pixels out; this one looks for the structure every face
has -- two iris-sized spots on one level, skin between and round them, cheeks and a forehead of one colour -- at every
size, and uses colour only as a check on the candidate's own forehead and cheeks, so it does not depend on which skin
tone a person has. Brisart Research Archive code with no outside library.

Public interface:
- detect(frame, max_faces=MAX_FACES) -> list of ``{"box", "eyes", "score", "colour", "level", "contrast", "iris"}`` for the
  faces found, best first; None when the frame has no colour (the caller falls back to fixed boxes). ``eyes`` is
  ((x, y), (x, y)), left then right, in frame pixels, refined at full resolution; ``score`` is 0 to 1; ``colour`` is the
  colour check's verdict ("skin", "varied" or "unchecked"); ``iris`` is how dark and compact the weaker iris is (about 40 to
  150 for a real eye; None when it could not be measured).
- track(frame, face) -> the face followed into a new frame, or None when it is no longer there.
- class FaceDetector(keep=SEARCH_SECONDS) -- .update(frame, now) searches in full at most every ``keep`` seconds and in
  between only follows each known face with track() (a few milliseconds), searching in full again at once when one is lost.
- pyramid(row, width, height) -> [(rows, w, h, scale)]; blob_scores(...); _structure(...); the building blocks, exposed
  for the tests.

Design notes:

The picture is reduced to a pyramid of gray images (the green channel of a packed colour frame, within a few gray
levels of its luma), each half the size of the one before, the first about BASE_WIDTH wide. At every level one small filter
looks for an eye: a 3 x 2 window darker than the windows to its left and right and below it (the iris between the whites of
the eye and the cheek). The strongest such spots, kept apart, are paired: two spots FACE_SPACING of a level's pixels
apart and level with each other. A pair is scored by what a face has round it, in units of the spacing d between the eyes,
using cues that do not depend on the skin tone -- the white of the eye is brighter than very dark skin and darker than pale
skin, so nothing here says the eyes must be darker or lighter than the face:
  - the eyes' own contrast (how much darker the iris is than both sides of it),
  - texture (the eye windows are busy, the cheeks and forehead flat),
  - the cheeks and forehead, three windows of about one brightness,
  - the bridge of the nose, which is skin and so about the skin's brightness,
  - brows and a mouth, each different from the skin round it (they add to the score, but a face without them -- a beard,
    a hand over the mouth -- is not refused).
Then gates: the colour check on the full-resolution pixels of the forehead and the two cheeks (at least two of the three windows
skin-like -- red above green above blue, moderately saturated, redder than it is yellow, which is true of every skin tone and
not of a blue or gray wall, cream bedding or blond hair -- and of one chromaticity; it does not bound the brightness, so pale and
very dark skin pass alike), the share of the face ellipse that is of that chromaticity, the strength of the weaker iris, and the
ring round each eye being skin or the white of the eye.

Choosing among the candidates is where most of the work is. Several pairs can be made from one face: its eyes, the two sides of its
hair, the frame of its glasses, its nostrils, the corners of its mouth, one real eye and one spot beside it. Wider pairs that
enclose a narrower pair are removed when they are centred on it or when their irises are much weaker (the hair at the sides of a head scores
as well as the eyes, and has no iris); small pairs inside a strong bigger face are removed (the frame of glasses); the rest are grouped where they share a feature, and within a
group each of the best few is refined to the full-resolution irises and scored by its structure times how alike the two irises are
(one real iris and a weak spot beside it has one iris many times the other). Finally each eye is refined at full resolution by a
centre-surround test at the size the pair implies -- the darkest compact spot, whichever way up, darker than any skin -- so the eyes
are on the irises to within a pixel or two.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.face_finder (rgb_window, gray_picture for frames that are not packed colour,
face_from_eyes, _overlap).
Standard library: itertools, math, time.
Imported by: biometrics/engine/face_finder.py (find_people, find_faces), gui/widgets/live_view.py (through face_finder).
Covered by tests: biometrics/tests/test_face_detector.py.

Settings / parameters
---------------------
- BASE_WIDTH = 320 -- width of the first pyramid level; LEVELS = 4 levels at most, the last at least MIN_LEVEL_WIDTH = 28 wide.
- Eye filter: FILTER_W x FILTER_H = 3 x 2 pixels; EYE_MIN = 12 (the least contrast); KEEP_PER_LEVEL = 40 spots per level;
  NMS_RADIUS = 3.
- FACE_SPACING = (7.5, 24.0) level pixels; LEVEL_TOLERANCE = 0.14 of the spacing plus LEVEL_SLACK = 1 level pixel (the quantisation of a
  coarse level); BRIDGE_OFF_MAX = 0.35 (the bridge of the nose may differ from the skin by this share of its brightness); PAIR_MIN =
  0.5 (the score a pair needs).
- Colour: CHROMA_TOLERANCE = 0.06 (the most two windows' chromaticity may differ), SKIN_SAT = (0.10, 0.85), SKIN_RB_MIN = 16 (red over
  blue), SKIN_RED_OVER_YELLOW = 0.6 (red minus green must be at least 0.6 of green minus blue: cream, beige and blond hair fail it, skin
  of every tone passes); the face ellipse must be COVERAGE_MIN = 0.5 of the swatches' chromaticity (within COVERAGE_CHROMA = 0.07);
  EYE_CONTRAST_MIN = 24 (the least contrast of the weaker eye spot); SURROUND_MIN = 0.6 (the share of the ring round each eye that must be
  skin or the white of the eye).
- SYMMETRY_FLOOR = 0.5, ARBITRATE_TOP = 4 (of candidates that clash, the best four are refined and the one with the best score x (0.5 + 0.5 x
  weaker refined iris / stronger) wins); STRONG_PAIR = 0.75 (the score a wider pair needs to remove the small pairs inside its face); IRIS_EMPTY = 3 (a wide pair whose weaker refined iris is under this has none: it is the hair or the background, so
  it loses to a narrower pair inside it).
- Smallest and largest face: the eyes 16 px to 0.45 of the picture width apart. Between 16 and 24 px a drawn face is found on some pictures and
  missed (or given a wider false pair) on others, so 24 is the size it is reliable from. MIN_INSIDE = 0.6 -- the share of the face box a pair implies that
  must lie inside the picture; MAX_FACES = 10. DARK_WEIGHT = 0.8 (the refinement's preference for a dark centre). FaceDetector:
  SEARCH_SECONDS = 0.8; track() keeps a face whose eyes are still at least TRACK_KEEP = 0.5 as dark as they were.

Edge cases
----------
- Not 8-bit colour (gray, infrared, Bayer, compressed): None.
- A face whose eyes are closed, behind dark glasses or in hard side light has no iris spot and is not found; a face turned more than
  about 35 degrees shows one eye and is not found.
- Two eyes of different people who stand level at a plausible spacing are a candidate; the bridge, cheek, colour and surround checks decide
  and usually refuse.
- A face at the edge of the picture loses a cheek or the forehead window: windows outside the picture do not count and a face needs two
  windows inside it, and a pair whose face is mostly off the picture is refused.
- A face on a backdrop of its own skin colour (wood, sand) is found as well as on any other: the backdrop is not part of the search.
- Hands, arms, cushions and doors have no pair of eyes and are not found.

Known limitations
-----------------
- Not a trained detector (KI-053, KI-066): it was developed and measured on drawn faces (flat colour, ellipse heads, no shadows, specular
  highlights or motion blur) and on nothing else. On a real camera the eyes are darker or lighter than drawn, lids shade the iris, glasses
  reflect and side light changes the checks; how often it finds or invents a face on real video is unknown.
- The rule that removes small pairs inside a strong bigger face (glasses) removes the real eyes of about 3 percent of plain faces, when a
  strong false pair sits on the hairline above them; see KI-066 for the measured rates and why it was kept.
- A cartoon of two dark dots on a skin-coloured oval is a face to it.
- A pure-Python search on one core, measured with a large face in the picture, takes about 200 ms at 640 x 480, 350 ms at 1280 x 720 and
  700 ms at 1920 x 1080 (70 to 100 ms when the picture is empty, and less with a smaller face); FaceDetector follows the known eyes in
  between in 7 to 44 ms.
- It reads colour, so it does not help a gray or infrared camera.

Examples
--------
Call shapes only, not a runnable script: frame stands for a checked camera frame.

::

    from biometrics.engine import face_detector
    for face in face_detector.detect(frame) or []:
        print(face["box"], face["eyes"], face["score"])
"""

import math
import time
from itertools import accumulate

from biometrics.engine import face_finder

BASE_WIDTH = 320
LEVELS = 4
MIN_LEVEL_WIDTH = 28
FILTER_W, FILTER_H = 3, 2
EYE_MIN = 12
KEEP_PER_LEVEL = 40
NMS_RADIUS = 3
FACE_SPACING = (7.5, 24.0)
LEVEL_TOLERANCE = 0.14
LEVEL_SLACK = 1.0
BRIDGE_OFF_MAX = 0.35
PAIR_MIN = 0.5
CHROMA_TOLERANCE = 0.06
COVERAGE_CHROMA, COVERAGE_MIN = 0.07, 0.5
EYE_CONTRAST_MIN = 24
SURROUND_MIN = 0.6
SKIN_SAT = (0.10, 0.85)
SKIN_RB_MIN = 16
SKIN_RED_OVER_YELLOW = 0.6
MIN_EYE_PX = 16
MAX_EYE_FRACTION = 0.45
MAX_FACES = 10
MIN_INSIDE = 0.6
DARK_WEIGHT = 0.8
SYMMETRY_FLOOR = 0.5
ARBITRATE_TOP = 4
STRONG_PAIR = 0.75
IRIS_EMPTY = 3.0
SEARCH_SECONDS = 0.8
TRACK_KEEP = 0.5


# ------------------------------------------------------------------- the pyramid
def _integral(rows):
    """Integral image (h + 1 rows of w + 1 ints) of rows of ints."""
    w = len(rows[0]) if rows else 0
    prev = [0] * (w + 1)
    out = [prev]
    for row in rows:
        acc = list(accumulate(row, initial=0))
        prev = [p + c for p, c in zip(prev, acc)]
        out.append(prev)
    return out


def _integral_sq(rows):
    """Integral image of the squares of the values, for a window's variance."""
    return _integral([[v * v for v in row] for row in rows])


def _sd(I, I2, x0, y0, x1, y1, w, h):
    """(mean, standard deviation) of the window, or (None, None) when it is outside the picture."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if x1 <= x0 or y1 <= y0:
        return None, None
    n = float((x1 - x0) * (y1 - y0))
    m = (I[y1][x1] - I[y0][x1] - I[y1][x0] + I[y0][x0]) / n
    m2 = (I2[y1][x1] - I2[y0][x1] - I2[y1][x0] + I2[y0][x0]) / n
    return m, math.sqrt(max(0.0, m2 - m * m))


def _mean(I, x0, y0, x1, y1, w, h):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if x1 <= x0 or y1 <= y0:
        return None
    return (I[y1][x1] - I[y0][x1] - I[y1][x0] + I[y0][x0]) / float((x1 - x0) * (y1 - y0))


def _row_reader(frame):
    """row(y) -> the y-th row as bytes of the frame's width, or None: the green channel of a packed colour frame, which is within a
    few gray levels of its luma for a face and is read by one slice per row (about four times cheaper than converting every pixel to
    luma); the frame's luma otherwise (YUV and the rest, through face_finder.gray_picture)."""
    from hardware.connectors import pixel_formats
    width, height = frame["width"], frame["height"]
    fmt = frame.get("pixel_format")
    if fmt in pixel_formats.PACKED and fmt in pixel_formats.COLOUR_FORMATS:
        size, _, (_r, g, _b), _ = pixel_formats.PACKED[fmt]
        buf = frame.get("raw_samples", frame.get("samples", b""))
        stride = frame.get("stride") or width * size
        if len(buf) < stride * (height - 1) + width * size:
            return None
        return lambda y: buf[y * stride + g:y * stride + width * size:size]
    gray = face_finder.gray_picture(frame)
    if gray is None:
        return None
    return lambda y: gray[y * width:(y + 1) * width]


def pyramid(row, width, height):
    """[(rows, w, h, scale)] for a picture given by ``row(y)``: the first level is the picture reduced to about BASE_WIDTH wide by
    averaging 2 x 2 samples, each next level half of that; ``scale`` is frame pixels per level pixel."""
    s = max(1, width // BASE_WIDTH)
    w0, h0 = (width - 1) // s, (height - 1) // s
    if w0 < MIN_LEVEL_WIDTH or h0 < 8:
        return []
    rows = []
    stop = w0 * s
    for y in range(h0):
        top, bottom = row(y * s), row(y * s + 1)
        rows.append([(a + b + c + d) >> 2 for a, b, c, d in
                     zip(top[0:stop:s], top[1:1 + stop:s], bottom[0:stop:s], bottom[1:1 + stop:s])])
    levels = [(rows, w0, h0, float(s))]
    scale = float(s)
    while len(levels) < LEVELS:
        prev_rows, pw, ph, _ = levels[-1]
        w, h = pw // 2, ph // 2
        if w < MIN_LEVEL_WIDTH or h < 8:
            break
        rows = [[(a + b + c + d) >> 2 for a, b, c, d in
                 zip(prev_rows[2 * y][0:2 * w:2], prev_rows[2 * y][1:2 * w:2],
                     prev_rows[2 * y + 1][0:2 * w:2], prev_rows[2 * y + 1][1:2 * w:2])] for y in range(h)]
        scale *= 2
        levels.append((rows, w, h, scale))
    return levels


def blob_scores(I, w, h, ew=FILTER_W, eh=FILTER_H, row_step=1, x_from=0, x_to=None, y_from=0, y_to=None):
    """[(score, x, y)] for every position (x, y) of an ew x eh window in an image with integral ``I`` whose score is how much
    darker it is than the windows left, right and below it: min(left, right) - inner + 0.5 (below - inner), in gray levels. (x, y)
    is the window's top left."""
    x_to = w - 2 * ew if x_to is None else x_to
    y_to = h - 2 * eh if y_to is None else y_to
    x_from = max(ew, x_from)
    area = float(ew * eh)
    out = []
    for y in range(y_from, y_to, row_step):
        a, b, c = I[y], I[y + eh], I[y + 2 * eh]
        cs = [q - p for p, q in zip(a, b)]
        cb = [q - p for p, q in zip(b, c)]
        inner = [cs[x + ew] - cs[x] for x in range(0, w + 1 - ew)]
        below = [cb[x + ew] - cb[x] for x in range(0, w + 1 - ew)]
        for x in range(x_from, min(x_to, w - 2 * ew)):
            i = inner[x]
            left, right = inner[x - ew], inner[x + ew]
            lr = left if left < right else right
            score = ((lr - i) + 0.5 * (below[x] - i)) / area
            if score >= EYE_MIN:
                out.append((score, x, y))
    return out


def _peaks(scores, keep=KEEP_PER_LEVEL, radius=NMS_RADIUS):
    scores.sort(reverse=True)
    picked = []
    for s, x, y in scores[:600]:
        if all(abs(x - px) > radius or abs(y - py) > radius for _s, px, py in picked):
            picked.append((s, x, y))
            if len(picked) >= keep:
                break
    return picked


# ------------------------------------------------------------------- scoring a pair
def _structure(I, I2, w, h, p, q):
    """(score 0..1, detail) for the eye spots p and q = (score, x, y): what a face has round them. Nothing here assumes the eyes are
    darker or lighter than the skin, so the cues are contrast, texture and flatness, which hold for every skin tone."""
    (sa, xa, ya), (sb, xb, yb) = sorted((p, q), key=lambda t: t[1])
    ex, ey = FILTER_W / 2.0, FILTER_H / 2.0
    ax, ay, bx, by = xa + ex, ya + ey, xb + ex, yb + ey
    d = bx - ax
    if not FACE_SPACING[0] <= d <= FACE_SPACING[1] or abs(by - ay) > LEVEL_TOLERANCE * d + LEVEL_SLACK:
        return 0.0, None
    cx, cy = (ax + bx) / 2.0, (ay + by) / 2.0
    eye_a, sd_a = _sd(I, I2, ax - 0.22 * d, ay - 0.08 * d, ax + 0.22 * d, ay + 0.08 * d, w, h)
    eye_b, sd_b = _sd(I, I2, bx - 0.22 * d, by - 0.08 * d, bx + 0.22 * d, by + 0.08 * d, w, h)
    bridge = _mean(I, cx - 0.09 * d, cy - 0.08 * d, cx + 0.09 * d, cy + 0.08 * d, w, h)
    if None in (eye_a, eye_b, bridge):
        return 0.0, None
    cheek_l, sd_l = _sd(I, I2, cx - 0.72 * d, cy + 0.42 * d, cx - 0.32 * d, cy + 0.78 * d, w, h)
    cheek_r, sd_r = _sd(I, I2, cx + 0.32 * d, cy + 0.42 * d, cx + 0.72 * d, cy + 0.78 * d, w, h)
    forehead, sd_f = _sd(I, I2, cx - 0.3 * d, cy - 0.85 * d, cx + 0.3 * d, cy - 0.5 * d, w, h)
    pairs = [(m, v) for m, v in ((cheek_l, sd_l), (cheek_r, sd_r), (forehead, sd_f)) if m is not None]
    if len(pairs) < 2:
        return 0.0, None
    means = [m for m, _v in pairs]
    skin = sum(means) / len(means)
    spread = (max(means) - min(means)) / max(skin, 1.0)
    skin_sd = sum(v for _m, v in pairs) / len(pairs)
    eye_sd = (sd_a + sd_b) / 2.0
    bridge_off = abs(bridge - skin) / max(skin, 1.0)          # the bridge of the nose is skin: about the skin's brightness
    if bridge_off > BRIDGE_OFF_MAX:
        return 0.0, None
    brow_a = _mean(I, ax - 0.14 * d, ay - 0.26 * d, ax + 0.14 * d, ay - 0.16 * d, w, h)
    brow_b = _mean(I, bx - 0.14 * d, by - 0.26 * d, bx + 0.14 * d, by - 0.16 * d, w, h)
    mouth = _mean(I, cx - 0.22 * d, cy + 1.12 * d, cx + 0.22 * d, cy + 1.28 * d, w, h)
    contrast = min(1.0, ((sa + sb) / 2.0 - EYE_MIN) / 70.0)
    texture = max(0.0, min(1.0, (eye_sd - 1.5 * skin_sd) / 25.0))      # eyes are busy, cheeks and forehead are flat
    flat = max(0.0, 1.0 - spread / 0.35)                              # cheeks and forehead of one brightness
    bridge_part = max(0.0, 1.0 - bridge_off / BRIDGE_OFF_MAX)
    brows = 0.0
    if None not in (brow_a, brow_b):
        brows = max(0.0, min(1.0, (skin - (brow_a + brow_b) / 2.0) / 40.0))
    mouth_part = 0.0 if mouth is None else max(0.0, min(1.0, abs(skin - mouth) / 35.0))
    score = 0.32 * contrast + 0.22 * texture + 0.22 * flat + 0.10 * bridge_part + 0.07 * brows + 0.07 * mouth_part
    return score, {"d": d, "centre": (cx, cy), "eyes": ((ax, ay), (bx, by)), "spread": spread, "skin": skin,
                   "contrast": min(sa, sb)}


def _skin_rgb(r, g, b):
    """Whether a pixel has skin's chromaticity: red above green above blue, moderately saturated, redder than it is yellow."""
    top = max(r, g, b)
    if top <= 0:
        return False
    sat = (top - min(r, g, b)) / float(top)
    return (r >= g - 2 and g >= b - 6 and r - b >= SKIN_RB_MIN and SKIN_SAT[0] <= sat <= SKIN_SAT[1]
            and (r - g) >= SKIN_RED_OVER_YELLOW * (g - b))


def _colour(frame, eyes, d):
    """(verdict, coverage): the chromaticity check on the full-resolution pixels of the forehead and the two cheeks of a face whose
    eyes are ``eyes`` (frame pixels), ``d`` apart. verdict is "skin" or "varied" (brightness differs a lot between windows), "fail", or
    "unchecked" when fewer than two windows are inside the picture; coverage is the share of the face ellipse of the swatches'
    chromaticity (0.0 for fail and unchecked)."""
    (ax, ay), (bx, by) = eyes
    cx, cy = (ax + bx) / 2.0, (ay + by) / 2.0
    boxes = ((cx - 0.3 * d, cy - 0.85 * d, cx + 0.3 * d, cy - 0.5 * d),
             (cx - 0.72 * d, cy + 0.42 * d, cx - 0.32 * d, cy + 0.78 * d),
             (cx + 0.32 * d, cy + 0.42 * d, cx + 0.72 * d, cy + 0.78 * d))
    swatches = []
    for box in boxes:
        window = face_finder.rgb_window(frame, box)
        if window is None:
            continue
        _x0, _y0, ww, hh, data = window
        if ww * hh < 6:
            continue
        step = max(1, int(math.sqrt(ww * hh / 400.0)))
        if step > 1:
            picked = bytearray()
            for row in range(0, hh, step):
                line = data[row * ww * 3:(row + 1) * ww * 3]
                picked += b"".join(line[i:i + 3] for i in range(0, len(line) - 2, 3 * step))
            data = bytes(picked)
        n = len(data) // 3
        swatches.append((sum(data[0::3]) / n, sum(data[1::3]) / n, sum(data[2::3]) / n))
    if len(swatches) < 2:
        return "unchecked", 0.0

    def chroma(c):
        t = sum(c) or 1.0
        return c[0] / t, c[1] / t

    best = None
    for i in range(len(swatches)):
        for j in range(i + 1, len(swatches)):
            a, b = swatches[i], swatches[j]
            (ra, ga), (rb, gb) = chroma(a), chroma(b)
            if (_skin_rgb(*a) and _skin_rgb(*b) and abs(ra - rb) <= CHROMA_TOLERANCE and abs(ga - gb) <= CHROMA_TOLERANCE):
                la, lb = sum(a), sum(b)
                best = "skin" if max(la, lb) <= 2.2 * min(la, lb) else "varied"
                break
        if best:
            break
    if best is None:
        return "fail", 0.0
    return best, _coverage(frame, eyes, d, swatches)


def _coverage(frame, eyes, d, swatches):
    """The share of the face ellipse (centre 0.4 d below the eyes, 0.9 d wide and 1.35 d tall on each side) whose pixels are of the
    swatches' chromaticity and not much darker or lighter: a face fills its own ellipse with one skin colour, while a false pair on the
    edge of the hair straddles hair and wall."""
    (ax, ay), (bx, by) = eyes
    cx, cy = (ax + bx) / 2.0, (ay + by) / 2.0 + 0.4 * d
    window = face_finder.rgb_window(frame, (cx - 0.9 * d, cy - 1.35 * d, cx + 0.9 * d, cy + 1.35 * d))
    if window is None:
        return 0.0
    x0, y0, ww, hh, data = window
    mean = [sum(c[i] for c in swatches) / len(swatches) for i in range(3)]
    total = sum(mean) or 1.0
    ref_r, ref_g, ref_l = mean[0] / total, mean[1] / total, total
    step = max(1, int(math.sqrt(ww * hh / 500.0)))
    inside = total_pts = 0
    for yy in range(0, hh, step):
        for xx in range(0, ww, step):
            ex, ey = (x0 + xx - cx) / (0.9 * d), (y0 + yy - cy) / (1.35 * d)
            if ex * ex + ey * ey > 1.0:
                continue
            k = (yy * ww + xx) * 3
            r_, g_, b_ = data[k], data[k + 1], data[k + 2]
            t = (r_ + g_ + b_) or 1
            total_pts += 1
            if abs(r_ / t - ref_r) <= COVERAGE_CHROMA and abs(g_ / t - ref_g) <= COVERAGE_CHROMA and 0.4 * ref_l <= t <= 2.2 * ref_l:
                inside += 1
    return inside / float(total_pts) if total_pts else 0.0


def _surround_share(frame, eye, d):
    """The share of the ring round an eye (0.14 to 0.34 d from its centre, outside the iris) that is skin or the white of the eye: a real
    eye is surrounded by skin, lid and sclera, while a pocket of background beside a neck or between two bedcovers is surrounded partly
    by other things."""
    ex, ey = eye
    window = face_finder.rgb_window(frame, (ex - 0.34 * d, ey - 0.34 * d, ex + 0.34 * d + 1, ey + 0.34 * d + 1))
    if window is None:
        return 0.0
    x0, y0, ww, hh, data = window
    step = max(1, int(ww / 16))
    good = total = 0
    for yy in range(0, hh, step):
        for xx in range(0, ww, step):
            dist = math.hypot(x0 + xx - ex, y0 + yy - ey) / d
            if not 0.14 <= dist <= 0.34:
                continue
            k = (yy * ww + xx) * 3
            r_, g_, b_ = data[k], data[k + 1], data[k + 2]
            total += 1
            top = max(r_, g_, b_)
            white = top >= 110 and (top - min(r_, g_, b_)) <= 0.2 * top
            if white or _skin_rgb(r_, g_, b_):
                good += 1
    return good / float(total) if total else 0.0


# ------------------------------------------------------------------- refining an eye
def _refine(frame, centre, d_px, reach_share=0.3):
    """((x, y), score): the eye near ``centre`` (frame pixels) at full resolution. The iris and pupil are the darkest compact thing round an
    eye whatever the skin: the position, within ``reach_share`` of the eye spacing, where a square 0.12 d wide is darkest against the ring of
    square 0.5 d wide round it and dark in itself -- ring minus (1 + DARK_WEIGHT) x centre, so a patch of dark skin next to the white of the
    eye, which is also dark against a bright surround, loses to the pupil, which is darker than any skin. The test is symmetric, so it has no
    lean. Found coarsely and then to the pixel. The score is that test's value there (about 100 or more for a real eye); (centre, None) when
    the window leaves the picture or the frame has no colour."""
    width, height = frame["width"], frame["height"]
    r = max(1, int(round(0.06 * d_px)))                      # half the centre square (0.12 d wide: inside the iris)
    big = max(r + 2, int(round(0.25 * d_px)))                # half the ring (0.5 d wide)
    reach = int(reach_share * d_px) + 2
    cx, cy = int(round(centre[0])), int(round(centre[1]))
    window = face_finder.rgb_window(frame, (cx - reach - big, cy - reach - big, cx + reach + big + 1, cy + reach + big + 1))
    if window is None:
        return centre, None
    x0, y0, w, h, data = window
    if w < 2 * big + 3 or h < 2 * big + 3:
        return centre, None
    green = data[1::3]
    I = _integral([list(green[rr * w:(rr + 1) * w]) for rr in range(h)])

    def score(px, py):
        ix, iy = px - x0, py - y0
        if ix - big < 0 or iy - big < 0 or ix + big + 1 > w or iy + big + 1 > h:
            return None
        inner = (I[iy + r + 1][ix + r + 1] - I[iy - r][ix + r + 1] - I[iy + r + 1][ix - r] + I[iy - r][ix - r])
        outer = (I[iy + big + 1][ix + big + 1] - I[iy - big][ix + big + 1] - I[iy + big + 1][ix - big] + I[iy - big][ix - big])
        n_in, n_out = (2 * r + 1) ** 2, (2 * big + 1) ** 2
        ring = (outer - inner) / float(n_out - n_in)
        centre_mean = inner / float(n_in)
        return ring - centre_mean - DARK_WEIGHT * centre_mean

    best, best_score, raw = None, None, None
    stride = max(1, int(d_px / 40))

    def search(lo_x, hi_x, lo_y, hi_y, step):
        nonlocal best, best_score, raw
        for py in range(lo_y, hi_y + 1, step):
            for px in range(lo_x, hi_x + 1, step):
                if abs(px - cx) > reach or abs(py - cy) > reach:
                    continue
                sc = score(px, py)
                if sc is None:
                    continue
                adjusted = sc - 0.01 * (abs(px - cx) + abs(py - cy))     # a tie goes to the position nearest the coarse estimate
                if best_score is None or adjusted > best_score:
                    best, best_score, raw = (px, py), adjusted, sc

    search(cx - reach, cx + reach, cy - reach, cy + reach, stride)
    if best is not None and stride > 1:
        search(best[0] - stride, best[0] + stride, best[1] - stride, best[1] + stride, 1)
    return ((float(best[0]), float(best[1])), raw) if best else (centre, None)


# ------------------------------------------------------------------- the search
def _inside_share(eyes, d, width, height):
    """The share of the face box the eyes imply (face_from_eyes before clamping) that is inside the picture."""
    cx, cy = (eyes[0][0] + eyes[1][0]) / 2.0, (eyes[0][1] + eyes[1][1]) / 2.0
    left, right, top, bottom = cx - 1.15 * d, cx + 1.15 * d, cy - 1.2 * d, cy + 1.9 * d
    inside_w = max(0.0, min(right, width) - max(left, 0.0))
    inside_h = max(0.0, min(bottom, height) - max(top, 0.0))
    return (inside_w * inside_h) / ((right - left) * (bottom - top))


def _candidates(frame, levels):
    """[(score, eyes, d, colour, level, contrast)] for every plausible face, before choosing among them."""
    width, height = frame["width"], frame["height"]
    out = []
    for index, (rows, w, h, scale) in enumerate(levels):
        I = _integral(rows)
        I2 = _integral_sq(rows)
        spots = _peaks(blob_scores(I, w, h, row_step=2 if index == 0 else 1))
        for i in range(len(spots)):
            for j in range(i + 1, len(spots)):
                score, detail = _structure(I, I2, w, h, spots[i], spots[j])
                if score < PAIR_MIN or detail is None:
                    continue
                (ax, ay), (bx, by) = detail["eyes"]
                eyes = (((ax + 0.5) * scale, (ay + 0.5) * scale), ((bx + 0.5) * scale, (by + 0.5) * scale))
                d_px = math.hypot(eyes[1][0] - eyes[0][0], eyes[1][1] - eyes[0][1])
                if d_px < MIN_EYE_PX or d_px > MAX_EYE_FRACTION * width:
                    continue
                if _inside_share(eyes, d_px, width, height) < MIN_INSIDE:
                    continue                                  # most of the face it implies is off the picture
                verdict, coverage = _colour(frame, eyes, d_px)
                if verdict == "fail" or (verdict != "unchecked" and coverage < COVERAGE_MIN):
                    continue
                if detail["contrast"] < EYE_CONTRAST_MIN:
                    continue
                if verdict != "unchecked" and min(_surround_share(frame, e, d_px) for e in eyes) < SURROUND_MIN:
                    continue
                out.append((score + (0.06 if verdict == "skin" else 0.0), eyes, d_px, verdict, index, detail["contrast"]))
    return out


def _iris_strength(frame, cand, cache):
    """The weaker of the two refined irises of ``cand`` (fd._refine's score: about 100 or more for pale skin, about 30 for dark skin, 6 to 9 for
    very dark skin, and 0 for the edge of the hair or a spot of background), or None when it cannot be measured. Cached for the candidate."""
    key = id(cand)
    if key not in cache:
        _a, sa = _refine(frame, cand[1][0], cand[2])
        _b, sb = _refine(frame, cand[1][1], cand[2])
        cache[key] = None if sa is None or sb is None else min(sa, sb)
    return cache[key]


def _encloses_a_pair(frame, outer, candidates, cache):
    """Whether ``outer`` is a wider pair with a valid narrower pair inside it -- 0.3 to 0.62 of its spacing, sideways within 0.2 of it, and either
    about level with its midpoint (within 0.2) or, when it sits up to 0.35 below or 0.15 above the outer's line, only if the outer has no irises at all
    (its weaker refined iris under IRIS_EMPTY: the hair and the background score zero against any skin, a real iris does not, and an absolute test is
    the only safe one -- the frame of glasses inside the eyes is darker than an iris, so "weaker than the inner pair" would remove the eyes). The eyes are the innermost plausible pair: the dark hair at the two sides of a head is a pair about twice the eye
    spacing, with flat cheeks between, and scores as well as the eyes; at a coarse level its quantised position can be half an eye spacing
    above them."""
    big = outer[2]
    mid = ((outer[1][0][0] + outer[1][1][0]) / 2.0, (outer[1][0][1] + outer[1][1][1]) / 2.0)
    for inner in candidates:
        if inner is outer or not 0.3 * big <= inner[2] <= 0.62 * big:
            continue
        m2 = ((inner[1][0][0] + inner[1][1][0]) / 2.0, (inner[1][0][1] + inner[1][1][1]) / 2.0)
        dx, dy = abs(mid[0] - m2[0]), m2[1] - mid[1]
        if dx > 0.2 * big:
            continue
        if math.hypot(dx, dy) <= 0.2 * big:
            return True
        if -0.15 * big <= dy <= 0.35 * big:
            strength = _iris_strength(frame, outer, cache)
            if strength is not None and strength < IRIS_EMPTY:
                return True
    return False


def _feature_of_a_bigger_face(inner, candidates):
    """Whether ``inner`` is a pair of features of a bigger face: its midpoint lies in the face box another candidate's eyes imply, its spacing
    is at most 0.62 of that candidate's, and that candidate is itself a strong pair (score at least STRONG_PAIR). The two spots of a glasses
    frame at the bridge of the nose, the lens bottoms, the nostrils or the corners of a mouth are such pairs, and outscore the eyes on structure.
    (A wider pair that encloses a centred narrower one is the opposite case -- the hair at the sides of a head -- and was removed before this
    by _encloses_a_pair. A weak wide pair does not remove anything.) This trades one failure for another and is documented as KI-066: a
    glasses frame crosses the cheek windows and lowers the true eyes' own score below STRONG_PAIR, so it is often a strong pair on the hair
    above them that removes the frame -- and the same geometry is a strong false pair on the hairline removing the true eyes below it in
    about 3 percent of plain faces. Giving the rule an iris test (a wide pair with no irises removes nothing) cured those 3 percent and lost
    most glasses (16 of 43 faces found became 8), so it was not kept."""
    mx, my = (inner[1][0][0] + inner[1][1][0]) / 2.0, (inner[1][0][1] + inner[1][1][1]) / 2.0
    for outer in candidates:
        if outer is inner or inner[2] > 0.62 * outer[2] or outer[0] < STRONG_PAIR:
            continue
        ox, oy = (outer[1][0][0] + outer[1][1][0]) / 2.0, (outer[1][0][1] + outer[1][1][1]) / 2.0
        d = outer[2]
        if ox - 1.15 * d <= mx <= ox + 1.15 * d and oy - 1.2 * d <= my <= oy + 1.9 * d:
            return True
    return False


def _clash(a, b):
    """Whether two candidates are the same face or share a feature: their midpoints are within 0.9 of the larger spacing, or an eye of one is
    within 0.4 of it of an eye of the other."""
    ma = ((a[1][0][0] + a[1][1][0]) / 2.0, (a[1][0][1] + a[1][1][1]) / 2.0)
    mb = ((b[1][0][0] + b[1][1][0]) / 2.0, (b[1][0][1] + b[1][1][1]) / 2.0)
    reach = max(a[2], b[2])
    if math.hypot(ma[0] - mb[0], ma[1] - mb[1]) <= 0.9 * reach:
        return True
    return any(math.hypot(e[0] - o[0], e[1] - o[1]) <= 0.4 * reach for e in a[1] for o in b[1])


def _arbitrate(frame, group):
    """The candidate of ``group`` (candidates that clash) that is most likely the eyes: each of the best ARBITRATE_TOP is refined to the
    full-resolution irises and scored by its structure score times how alike the two irises are. A pair made of one real iris and one weak spot
    beside it -- the edge of the hair, an ear -- outscores the real pair on structure (its windows fall on flat skin) but not on this: one
    iris is many times stronger than the other. Judged here, on the refined irises, because at a coarse level the two real irises differ by
    sampling alone."""
    best, best_value = None, -1.0
    for cand in group[:ARBITRATE_TOP]:
        _a, sa = _refine(frame, cand[1][0], cand[2])
        _b, sb = _refine(frame, cand[1][1], cand[2])
        if sa is None or sb is None or sa <= 0 or sb <= 0:
            value = cand[0] * SYMMETRY_FLOOR * 0.5
        else:
            value = cand[0] * (SYMMETRY_FLOOR + (1 - SYMMETRY_FLOOR) * min(sa, sb) / max(sa, sb))
        if value > best_value:
            best, best_value = cand, value
    return best


def _dedupe(frame, candidates, limit):
    """One candidate for each face: wider pairs that enclose a centred narrower pair are removed (_encloses_a_pair -- the hair at the sides of a
    head), then small pairs inside a strong bigger face (_feature_of_a_bigger_face -- the frame of glasses), the rest are grouped by _clash, each
    group arbitrated (_arbitrate), and the winner removes its group."""
    remaining = sorted(candidates, key=lambda c: -c[0])
    cache = {}
    remaining = [a for a in remaining if not _encloses_a_pair(frame, a, remaining, cache)]
    remaining = [a for a in remaining if not _feature_of_a_bigger_face(a, remaining)]
    kept = []
    while remaining and len(kept) < limit * 2:
        first = remaining[0]
        group = [c for c in remaining if c is first or _clash(c, first)]
        chosen = _arbitrate(frame, group) if len(group) > 1 else first
        kept.append(chosen)
        remaining = [c for c in remaining if c not in group and not _clash(c, chosen)]
    return kept


def _finish(frame, picked):
    width, height = frame["width"], frame["height"]
    faces = []
    for score, eyes, d_px, verdict, level, contrast in picked:
        a, sa = _refine(frame, eyes[0], d_px)
        b, sb = _refine(frame, eyes[1], d_px)
        if a[0] >= b[0] or abs(b[1] - a[1]) > 0.25 * (b[0] - a[0]):
            a, b, sa, sb = eyes[0], eyes[1], None, None         # the refinement disagreed: keep the coarse pair
        box = face_finder.face_from_eyes((a, b), width, height)
        faces.append({"box": box, "eyes": ((int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1])))),
                      "score": round(min(1.0, score), 3), "colour": verdict, "level": level, "contrast": round(contrast, 1),
                      "iris": None if sa is None or sb is None else round((sa + sb) / 2.0, 1)})
    return faces


def detect(frame, max_faces=MAX_FACES):
    """The faces of a colour frame, best first (see the module notes); None when the frame has no colour."""
    if face_finder.rgb_window(frame, (0, 0, 2, 2)) is None:
        return None
    row = _row_reader(frame)
    if row is None:
        return None
    levels = pyramid(row, frame["width"], frame["height"])
    if not levels:
        return []
    picked = _dedupe(frame, _candidates(frame, levels), max_faces)
    faces = _finish(frame, picked)
    # one box per face, the best-scoring winning: a box that overlaps a better one's is the same face seen at another size, or a false pair
    # made with one of its features
    kept = []
    for face in sorted(faces, key=lambda f: -f["score"]):
        if all(max(face_finder._overlap(face["box"], other["box"]), face_finder._overlap(other["box"], face["box"])) < 0.3
               for other in kept):
            kept.append(face)
    kept.sort(key=lambda f: -((f["box"][2] - f["box"][0]) * (f["box"][3] - f["box"][1])))
    return kept[:max_faces]


def track(frame, face):
    """``face`` (a detect() result) followed into a new frame, or None when it is no longer there: each eye is found again within 0.35 of the
    eye spacing of where it was (_refine), and the face is kept only if both eyes are still as dark as half what they were, still level and
    about as far apart (within a fifth), and the face ellipse is still skin coloured. No pyramid is built, so this costs 7 to 44 ms where a
    full search costs 200 ms to 700 ms (see the module notes)."""
    (ax, ay), (bx, by) = face["eyes"]
    d = math.hypot(bx - ax, by - ay)
    a, sa = _refine(frame, (ax, ay), d, 0.35)
    b, sb = _refine(frame, (bx, by), d, 0.35)
    if sa is None or sb is None or a[0] >= b[0]:
        return None
    new_d = math.hypot(b[0] - a[0], b[1] - a[1])
    if abs(b[1] - a[1]) > 0.2 * new_d or not 0.8 * d <= new_d <= 1.25 * d:
        return None
    ref = face.get("iris")
    if ref is not None and (sa + sb) / 2.0 < TRACK_KEEP * ref:
        return None
    verdict, coverage = _colour(frame, (a, b), new_d)
    if verdict == "fail" or (verdict != "unchecked" and coverage < COVERAGE_MIN):
        return None
    moved = dict(face)
    moved["eyes"] = ((int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1]))))
    moved["box"] = face_finder.face_from_eyes(moved["eyes"], frame["width"], frame["height"])
    moved["colour"] = verdict
    return moved


class FaceDetector:
    """detect() that remembers: a full search at most every ``keep`` seconds, and between them only track() of each face already known, so a
    scene with faces in it is cheap to follow and a new face is still found within ``keep`` seconds."""

    def __init__(self, keep=SEARCH_SECONDS):
        self.keep = keep
        self.known = []                 # the faces of the last search or tracking
        self.last_full = -1e9

    def update(self, frame, now=None, max_faces=MAX_FACES):
        now = time.monotonic() if now is None else now
        if not self.known or now - self.last_full >= self.keep:
            found = detect(frame, max_faces)
            if found is None:
                return None
            self.known, self.last_full = found, now
            return found
        followed = [moved for moved in (track(frame, old) for old in self.known) if moved is not None]
        if len(followed) < len(self.known):
            self.last_full = -1e9                     # a face was lost: search everywhere next time
        self.known = followed
        return followed
