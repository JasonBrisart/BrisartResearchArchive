"""
File: biometrics/engine/hand_finder.py

Purpose
-------
Finds the hands in a colour camera picture, follows them from search to
search, and cuts out the pictures the hand readers expect, so Live View can
box a hand, say whose it is, and read its palm print and hand shape the same
way it reads a face. Brisart Research Archive code with no outside library,
in the same spirit as face_finder: skin-coloured regions are found on a copy of
the picture, and a region is a hand when it looks like one.

What makes a region a hand: round the centre of its widest part (the palm) the
region is crossed by thin fingers on one side and, at most, one thick arm on
the other. The palm's centre and radius come from the distance of each skin pixel
to the nearest non-skin pixel; two rings drawn round that centre (1.55 and 1.9
palm radii) cross every finger twice, as narrow stretches of skin, and the
thumb once. Three or more fingers on one side, and no thick arm on their side,
make a hand. The fingers' mean direction (the thumb, which stands apart from the
four by a wide gap at one end, left out) is the hand's axis, so the hand is found
however it is turned. The palm's centre is then rebuilt from the fingers -- across,
the middle of the four; along, one palm-drop below the line where the gaps between
the fingers end -- because the widest circle is pulled towards a thumb. A face is
left out before the search (Live View passes the faces it follows), so a face,
neck and shoulders are never a hand; a fist, a hand with the fingers together, an
arm and a sleeve have no separate fingers and are not found.

Public interface:
- find_hands(frame, faces=(), max_hands=MAX_HANDS) -> list of hand dicts, the
  largest palm first; None when the frame has no colour. A hand is ``{"box",
  "centre", "radius", "angle", "fingers", "thumb", "tips", "palm_width"}`` in
  frame pixels (angle in radians, the direction of the fingertips, y down;
  thumb "left", "right" or None, the side the thumb is on when the hand is turned
  upright) and the ``"_mask"`` it was cut from.
- class HandTracker -- update(hands) -> [(hand number, hand), ...]: a hand
  near where one was last time keeps its number and moves smoothly; a hand
  missed by a search is held (``"held": True``) for up to KEEP_SEARCHES searches.
- associate(hands, faces) -> {hand number: face number or None} -- which
  followed face a hand belongs to, by where it is (see below).
- hand_crops(frame, hand) -> (crops, notes) -- ``crops`` maps "hand_geometry" to
  a silhouette (w, h, pixels) and "palmprint" to a gray palm centre (w, h,
  pixels), for each the hand can supply; ``notes`` says why it could not, in
  words.
- palm_crop(frame, hand) and silhouette(frame, hand) -- the two crops on their own.

Design notes:

The hand is turned upright before it is cut out (fingers up) so the reader sees
it the way a scanner would. hand_geometry wants a silhouette with the hand
brighter than the background, four fingers separate and a thumb below the
finger bases: silhouette() draws it that way by testing, for every pixel of the
upright picture, the frame's own pixel for skin (so the thin gaps between fingers
survive), cut off below the palm so the forearm does not count, and mirrored when
the thumb is on the right so a left and a right hand give the same shape, as the
readers' "right hand" samples do. The gaps between the fingers of a camera's hand
end on rows a little apart, not on one row as on a flat scan; the hand-shape reader
allows for that (hand_geometry_features.GAP_TOLERANCE). Making them end on one row
here was tried and scored the same hand lower (KI-060). palmprint wants the centre of the
palm: palm_crop() takes a square of 1.3 palm radii, centred on the palm's centre,
from the camera's own gray picture at full resolution, turned upright and not
mirrored.

Which person a hand belongs to cannot be read from a picture of the hand alone
unless that hand has been enrolled. associate() says which followed face it
most likely belongs to: the hand must be within reach of the face (across
HAND_REACH_X face widths, from HAND_REACH_UP face heights above to
HAND_REACH_DOWN below), roughly a hand's size for that face, and clearly nearer
to it than to any other face (AMBIGUITY = 1.35 times). When two faces are about
equally near the answer is None, not a guess.

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.face_finder (skin_mask,
skin_pixel, full_rgb, gray_picture).
Standard library: math.
Imported by: biometrics/engine/live_identify.py (identify_hands),
gui/widgets/live_view.py (following hands).
Covered by tests: biometrics/tests/test_hand_finder.py.

Settings / parameters
---------------------
- HAND_WIDTH = 320 -- Width of the skin copy searched (a 1080p frame is read
  every 6th pixel). Wider than the face search's 160, because a finger is
  thin.
- MAX_HANDS = 4; MIN_AREA = 0.004 of the copy for a region to be considered;
  MIN_PALM_PX = 40 -- palm width in frame pixels for a hand to be found at all;
  READ_PALM_PX = 90 -- palm width for the palm print to be read (below that the
  lines are not resolved), MIN_SILHOUETTE_PALM_PX = 60 for the hand shape.
- RINGS = (1.55, 1.9) palm radii; RING_SAMPLES = 360; FINGER_ARC = (0.15, 0.85)
  palm radii wide; at least MIN_FINGERS = 3 fingers within FAN_LIMIT = 150 degrees;
  THUMB_GAP = 1.6 -- a finger this many times the usual gap from its neighbour
  at one end of the fan is the thumb.
- The silhouette is as wide as the palm is in the frame, between
  SILHOUETTE_MIN_PALM = 60 and SILHOUETTE_MAX_PALM = 120 px, on a canvas
  2.2 x 2.0 palm widths with the palm's centre 1.45 palm widths from the top;
  PALM_SIZE = 96 px square; PALM_SIDE = 1.3 palm radii; PALM_CUT = 1.0 palm radii
  below the centre where the silhouette stops; PALM_DROP = 1.05 -- how far below
  the finger bases (in palm radii) the palm's centre is put.
- Tracker: MATCH_DISTANCE = 1.5 palm widths, SMOOTHING = 0.6,
  KEEP_SEARCHES = 4.

Edge cases
----------
- Not 8-bit colour (gray, infrared, Bayer, compressed): find_hands() gives None.
- A hand partly out of the picture is found while three fingers show.
- A hand with the fingers together, a fist, a hand seen edge-on, a hand in
  front of the face (its skin joins the face's) and a hand held so close that
  its palm fills the picture are not found. A hand with a glove is not skin.
- Skin-coloured things -- wood, a cardboard box, a sandy wall -- can make a region;
  it is a hand only if it has fingers round a palm, which they rarely do.
- The thumb is missing from a hand whose thumb is tucked in: the hand is found
  and the palm print can be read, but hand_crops() gives no hand shape, because
  the side of the thumb decides the mirroring.
- hand_crops() gives no palm print for a hand with fewer than four fingers
  showing or a palm narrower than READ_PALM_PX, and says so in ``notes``.
- associate() never guesses between two faces that are equally near.

Known limitations
-----------------
- Not a trained detector (KI-060): skin colour depends on light and on the
  person, as for faces (KI-053), and the finder was developed and tested on
  synthetic hands drawn from the same model the readers' synthetic samples use,
  never on a real camera. How often it finds, misses or invents a hand on real
  video is unknown.
- It cannot tell the palm from the back of the hand, so a palm print is cut
  from whichever side faces the camera (KI-061). The palm print reader reports
  "no reading" when it finds too few lines, which the back of a hand often has,
  but that is not a test for the palm. Show the palm.
- Left and right hands are mirrored into one shape for the hand shape reader.
  A person's two hands are nearly mirror images, so a left hand can match a
  stored right hand; the palm print is not mirrored and tells them apart better.
- Speed: find_hands() takes 70 to 100 ms on a 640 x 360 to 1920 x 1080 frame,
  but hand_crops() reads every pixel of the frame in pure Python -- about 0.4 s per
  hand at 1280 x 720 and 0.8 s at 1920 x 1080 (measured on one development core).
- Webcam resolution: the lines of the palm need about READ_PALM_PX pixels
  across the palm, which is a hand held within about half a metre of a 720p
  camera.
- The forearm must be narrower than the palm for the palm's centre to be found
  on the palm; a very wide forearm (bare upper arm, a sleeve of skin colour)
  moves the centre onto the arm.

Examples
--------
Call shapes only, not a runnable script: frame and faces stand for values the
caller supplies.

::

    from biometrics.engine import hand_finder
    tracker = hand_finder.HandTracker()
    hands = hand_finder.find_hands(frame, faces=[box for _slot, box in faces])
    for number, hand in tracker.update(hands or []):
        crops, notes = hand_finder.hand_crops(frame, hand)
"""

import math

from biometrics.engine import face_finder

HAND_WIDTH = 320
MAX_HANDS = 4
MIN_AREA = 0.004
MIN_PALM_PX = 40
READ_PALM_PX = 90
MIN_SILHOUETTE_PALM_PX = 60
RINGS = (1.55, 1.9)
RING_SAMPLES = 360
FINGER_ARC = (0.15, 0.85)
MIN_FINGERS = 3
FAN_LIMIT = math.radians(150)
MATCH_ANGLE = math.radians(14)
THUMB_MIN_TURN = math.radians(25)
THUMB_GAP = 1.6
SILHOUETTE_MIN_PALM = 60
SILHOUETTE_MAX_PALM = 120
SILHOUETTE_WIDTH = 2.2          # picture width, in palm widths
SILHOUETTE_HEIGHT = 2.0
SILHOUETTE_CENTRE = 1.45        # the palm's centre this many palm widths from the top
PALM_SIZE = 96
PALM_SIDE = 1.3
PALM_CUT = 1.0
PALM_DROP = 1.05
FOREGROUND, BACKGROUND = 205, 35
MATCH_DISTANCE = 1.5
SMOOTHING = 0.6
KEEP_SEARCHES = 4
HAND_REACH_X = 3.2
HAND_REACH_UP = 1.2
HAND_REACH_DOWN = 4.5
HAND_SIZE = (0.3, 2.5)
AMBIGUITY = 1.35
FACE_MARGIN = 0.15

_COS = [math.cos(2 * math.pi * k / RING_SAMPLES) for k in range(RING_SAMPLES)]
_SIN = [math.sin(2 * math.pi * k / RING_SAMPLES) for k in range(RING_SAMPLES)]


# ------------------------------------------------------------------ helpers
def _wrap(angle: float) -> float:
    """The angle in (-pi, pi]."""
    while angle <= -math.pi:
        angle += 2 * math.pi
    while angle > math.pi:
        angle -= 2 * math.pi
    return angle


def _mean_angle(angles) -> float:
    return math.atan2(sum(math.sin(a) for a in angles), sum(math.cos(a) for a in angles))


def _padded(mask) -> tuple:
    """(flat padded bytearray, padded width, width, height) of rows of 0/1 bytes."""
    h, w = len(mask), (len(mask[0]) if mask else 0)
    pw = w + 2
    flat = bytearray(pw * (h + 2))
    for y, row in enumerate(mask):
        flat[(y + 1) * pw + 1:(y + 1) * pw + 1 + w] = row
    return flat, pw, w, h


def _blank_faces(flat, pw, w, h, faces, step):
    """Clear the skin inside each face box (grown a little) so a face and its neck are not a hand."""
    for left, top, right, bottom in faces:
        grow_x, grow_y = (right - left) * FACE_MARGIN, (bottom - top) * FACE_MARGIN
        x0, x1 = max(0, int((left - grow_x) / step)), min(w, int((right + grow_x) / step) + 1)
        y0, y1 = max(0, int((top - grow_y) / step)), min(h, int((bottom + grow_y) / step) + 1)
        if x1 > x0:
            blank = bytes(x1 - x0)
            for y in range(y0, y1):
                flat[(y + 1) * pw + 1 + x0:(y + 1) * pw + 1 + x1] = blank


def _components(flat, pw, h, min_area):
    """Lists of flat indices, one per 4-connected region of at least min_area, biggest first."""
    work = bytearray(flat)
    regions = []
    for y in range(1, h + 1):
        base = y * pw
        row = work[base:base + pw]
        if not any(row):
            continue
        for x in range(1, pw - 1):
            i = base + x
            if not work[i]:
                continue
            work[i] = 0
            stack, found = [i], [i]
            while stack:
                j = stack.pop()
                for k in (j - 1, j + 1, j - pw, j + pw):
                    if work[k]:
                        work[k] = 0
                        stack.append(k)
                        found.append(k)
            if len(found) >= min_area:
                regions.append(found)
    regions.sort(key=len, reverse=True)
    return regions


def _palm(indices, pw):
    """(x, y, radius) in mask pixels of the widest part of a region: the centre of the biggest
    circle that fits inside it, found on a copy shrunk by two."""
    xs = [i % pw for i in indices]
    ys = [i // pw for i in indices]
    x0, y0 = min(xs), min(ys)
    lw, lh = (max(xs) - x0) // 2 + 3, (max(ys) - y0) // 2 + 3
    counts = [0] * (lw * lh)
    for x, y in zip(xs, ys):
        counts[((y - y0) // 2 + 1) * lw + (x - x0) // 2 + 1] += 1
    far = 1 << 20
    dist = [far if c >= 2 else 0 for c in counts]
    for y in range(1, lh - 1):
        row = y * lw
        for x in range(1, lw - 1):
            i = row + x
            if dist[i]:
                a, b, c, d = dist[i - 1] + 3, dist[i - lw] + 3, dist[i - lw - 1] + 4, dist[i - lw + 1] + 4
                dist[i] = min(dist[i], a, b, c, d)
    for y in range(lh - 2, 0, -1):
        row = y * lw
        for x in range(lw - 2, 0, -1):
            i = row + x
            if dist[i]:
                a, b, c, d = dist[i + 1] + 3, dist[i + lw] + 3, dist[i + lw + 1] + 4, dist[i + lw - 1] + 4
                dist[i] = min(dist[i], a, b, c, d)
    top = max(dist)
    if top <= 0:
        return None
    near = [i for i, v in enumerate(dist) if v >= 0.9 * top]
    cx = sum(i % lw for i in near) / len(near)
    cy = sum(i // lw for i in near) / len(near)
    return x0 + (cx - 1) * 2 + 0.5, y0 + (cy - 1) * 2 + 0.5, max(2.0, (top / 3 - 0.5) * 2)


def _ring(flat, pw, w, h, cx, cy, radius):
    """0/1 per sample round the circle: is there skin there."""
    out = bytearray(RING_SAMPLES)
    for k in range(RING_SAMPLES):
        x, y = int(cx + radius * _COS[k] + 0.5), int(cy + radius * _SIN[k] + 0.5)
        if 0 <= x < w and 0 <= y < h:
            out[k] = flat[(y + 1) * pw + x + 1]
    return out


def _arcs(ring) -> list:
    """[(centre angle, length in samples)] for each run of skin round a ring (runs one sample
    apart are joined, and a run may wrap past the start)."""
    n = len(ring)
    if not any(ring):
        return []
    if all(ring):
        return [(0.0, n)]
    padded = bytearray(ring)
    for k in range(n):
        if not padded[k] and ring[k - 1] and ring[(k + 1) % n]:
            padded[k] = 1
    start = next(k for k in range(n) if not padded[k])
    runs, k = [], 1
    while k <= n:
        i = (start + k) % n
        if padded[i]:
            first = k
            while k <= n and padded[(start + k) % n]:
                k += 1
            runs.append(((start + first + (k - first - 1) / 2) % n, k - first))
        else:
            k += 1
    return [(centre * 2 * math.pi / n, length) for centre, length in runs]


def _palm_centre(flat, pw, w, h, cx, cy, radius, axis, fingers, arcs):
    """(x, y): the palm's centre in mask pixels. The widest-circle centre is pulled towards a thumb or a
    wide wrist, so the centre is rebuilt from the fingers: across, the middle of the four fingers; along, one palm-drop below the
    line where the gaps between the fingers end (the webbing), found by walking down each gap."""
    fx, fy = math.cos(axis), math.sin(axis)
    rx, ry = -fy, fx
    ring = RINGS[1] * radius
    across = []
    for _inner, outer_angle in fingers:
        across.append(ring * math.cos(outer_angle) * rx + ring * math.sin(outer_angle) * ry)
    shift = sum(across) / len(across)
    ordered = sorted(((centre, length) for centre, length in arcs
                      if min(abs(_wrap(centre - inner)) for inner, _outer in fingers) <= MATCH_ANGLE),
                     key=lambda arc: _wrap(arc[0] - axis))
    webs = []
    radius_in = RINGS[0] * radius
    for (a0, n0), (a1, n1) in zip(ordered, ordered[1:]):
        mid = a0 + _wrap((a1 - n1 * math.pi / RING_SAMPLES) - (a0 + n0 * math.pi / RING_SAMPLES)) / 2 \
            + n0 * math.pi / RING_SAMPLES
        gx, gy = cx + radius_in * math.cos(mid), cy + radius_in * math.sin(mid)
        along = (gx - cx) * fx + (gy - cy) * fy
        for _ in range(int(2.5 * radius)):
            x, y = int(gx + 0.5), int(gy + 0.5)
            if 0 <= x < w and 0 <= y < h and flat[(y + 1) * pw + x + 1]:
                webs.append(along)
                break
            gx, gy, along = gx - fx, gy - fy, along - 1
        else:
            continue
    base = sorted(webs)[len(webs) // 2] if webs else 1.0 * radius
    x, y = cx + shift * rx, cy + shift * ry
    drop = base - PALM_DROP * radius
    return x + drop * fx, y + drop * fy


def _tip(flat, pw, w, h, cx, cy, angle, start):
    """How far out along ``angle`` from the palm centre the skin goes (stops at a 3 pixel gap)."""
    dx, dy = math.cos(angle), math.sin(angle)
    reach, gap = start, 0
    r = start
    while r < start * 3:
        x, y = int(cx + dx * r + 0.5), int(cy + dy * r + 0.5)
        if 0 <= x < w and 0 <= y < h and flat[(y + 1) * pw + x + 1]:
            reach, gap = r, 0
        else:
            gap += 1
            if gap > 3:
                break
        r += 1
    return reach


def _analyse(indices, flat, pw, w, h, step):
    """A hand dict for one skin region, or None when it is not a hand."""
    palm = _palm(indices, pw)
    if palm is None:
        return None
    cx, cy, radius = palm
    if 2 * radius * step < MIN_PALM_PX:
        return None
    rings = []
    for scale in RINGS:
        here = []
        for angle, length in _arcs(_ring(flat, pw, w, h, cx, cy, scale * radius)):
            width = length * 2 * math.pi / RING_SAMPLES * scale * radius
            here.append((angle, width / radius))
        rings.append(here)
    inner, outer = rings
    inner_arcs = _arcs(_ring(flat, pw, w, h, cx, cy, RINGS[0] * radius))
    thin = [(a, w_) for a, w_ in inner if FINGER_ARC[0] <= w_ <= FINGER_ARC[1]]
    thick = [a for a, w_ in inner if w_ > FINGER_ARC[1]]
    fingers, spare = [], []
    for angle, _width in thin:
        match = [b for b, w2 in outer if FINGER_ARC[0] <= w2 <= FINGER_ARC[1]
                 and abs(_wrap(b - angle)) <= MATCH_ANGLE]
        (fingers if match else spare).append((angle, min(match, key=lambda b: abs(_wrap(b - angle))) if match else None))
    if len(fingers) < MIN_FINGERS:
        return None
    axis = _mean_angle([outer_angle for _inner, outer_angle in fingers])
    thumb = None
    if len(fingers) >= 4:                                   # a thumb that reaches both rings stands apart at one end
        ordered = sorted(fingers, key=lambda pair: _wrap(pair[1] - axis))
        gaps = [_wrap(b[1] - a[1]) for a, b in zip(ordered, ordered[1:])]
        for end, gap, others in ((0, gaps[0], gaps[1:]), (-1, gaps[-1], gaps[:-1])):
            middle = sorted(others)[len(others) // 2]
            if gap >= THUMB_GAP * middle and gap > THUMB_MIN_TURN / 2:
                thumb = ordered[end][0]
                fingers.remove(ordered[end])
                break
        if thumb is not None:
            axis = _mean_angle([outer_angle for _inner, outer_angle in fingers])
    if max(abs(_wrap(outer_angle - axis)) for _inner, outer_angle in fingers) > FAN_LIMIT / 2:
        return None
    if any(abs(_wrap(a - axis)) < math.radians(60) for a in thick):
        return None                                        # an arm or a body on the fingers' side
    if thumb is None:
        turned = [(abs(_wrap(a - axis)), a) for a, _b in spare if abs(_wrap(a - axis)) >= THUMB_MIN_TURN]
        if turned:
            thumb = max(turned)[1]
    side = None if thumb is None else ("right" if _wrap(thumb - axis) > 0 else "left")
    cx, cy = _palm_centre(flat, pw, w, h, cx, cy, radius, axis, fingers, inner_arcs)
    tips = []
    for _inner, outer_angle in fingers:
        reach = _tip(flat, pw, w, h, cx, cy, outer_angle, RINGS[1] * radius)
        tips.append((cx + math.cos(outer_angle) * reach, cy + math.sin(outer_angle) * reach))
    if thumb is not None:
        reach = _tip(flat, pw, w, h, cx, cy, thumb, RINGS[0] * radius)
        tips.append((cx + math.cos(thumb) * reach, cy + math.sin(thumb) * reach))
    xs = [cx - radius, cx + radius] + [t[0] for t in tips]
    ys = [cy - radius, cy + radius] + [t[1] for t in tips]
    return {
        "box": (max(0, int(min(xs) * step)), max(0, int(min(ys) * step)),
                int((max(xs) + 1) * step), int((max(ys) + 1) * step)),
        "centre": (cx * step, cy * step), "radius": radius * step, "angle": axis, "fingers": len(fingers),
        "thumb": side, "tips": [(x * step, y * step) for x, y in tips], "palm_width": 2 * radius * step,
        "_mask": (flat, pw, w, h, step, (cx, cy, radius)),
    }


def find_hands(frame: dict, faces=(), max_hands: int = MAX_HANDS):
    """The hands in a colour frame, largest palm first, or None when the frame has no colour.
    ``faces`` are the face boxes (left, top, right, bottom) to leave out."""
    found = face_finder.skin_mask(frame, HAND_WIDTH)
    if found is None:
        return None
    mask, step = found
    flat, pw, w, h = _padded(mask)
    _blank_faces(flat, pw, w, h, list(faces), step)
    hands = []
    for indices in _components(flat, pw, h, max(8, int(MIN_AREA * w * h)))[:max_hands * 3]:
        hand = _analyse(indices, flat, pw, w, h, step)
        if hand is not None:
            hand["box"] = (hand["box"][0], hand["box"][1], min(frame["width"], hand["box"][2]),
                           min(frame["height"], hand["box"][3]))
            hands.append(hand)
    hands.sort(key=lambda hand: -hand["palm_width"])
    return hands[:max_hands]


# ------------------------------------------------------------------ following
class HandTracker:
    def __init__(self):
        self.tracks = {}                                   # number -> [hand, searches unseen]

    def update(self, hands) -> list:
        """[(hand number, hand)] for every hand followed: hands seen in this search, moved smoothly
        towards where they are now, and hands missed for up to KEEP_SEARCHES searches, held."""
        pairs = []
        for number, (old, _unseen) in self.tracks.items():
            for index, hand in enumerate(hands):
                d = math.hypot(hand["centre"][0] - old["centre"][0], hand["centre"][1] - old["centre"][1])
                if d <= MATCH_DISTANCE * max(old["palm_width"], hand["palm_width"]):
                    pairs.append((d, number, index))
        pairs.sort()
        taken_numbers, taken_hands = set(), set()
        for _d, number, index in pairs:
            if number in taken_numbers or index in taken_hands:
                continue
            taken_numbers.add(number)
            taken_hands.add(index)
            self.tracks[number] = [self._smooth(self.tracks[number][0], hands[index]), 0]
        for index, hand in enumerate(hands):
            if index not in taken_hands:
                number = 1
                while number in self.tracks:
                    number += 1
                self.tracks[number] = [dict(hand, held=False), 0]
                taken_numbers.add(number)
        for number in list(self.tracks):
            if number not in taken_numbers:
                self.tracks[number][1] += 1
                if self.tracks[number][1] > KEEP_SEARCHES:
                    del self.tracks[number]
                else:
                    self.tracks[number][0] = dict(self.tracks[number][0], held=True)
        return sorted((number, hand) for number, (hand, _unseen) in self.tracks.items())

    @staticmethod
    def _smooth(old: dict, new: dict) -> dict:
        def towards(a, b):
            return a + SMOOTHING * (b - a)
        hand = dict(new, held=False)
        hand["centre"] = (towards(old["centre"][0], new["centre"][0]), towards(old["centre"][1], new["centre"][1]))
        hand["radius"] = towards(old["radius"], new["radius"])
        hand["palm_width"] = 2 * hand["radius"]
        hand["angle"] = old["angle"] + SMOOTHING * _wrap(new["angle"] - old["angle"])
        hand["box"] = tuple(int(round(towards(o, n))) for o, n in zip(old["box"], new["box"]))
        return hand


def associate(hands, faces) -> dict:
    """{hand number: face number or None} for hands = [(number, hand)] and faces = [(number, box)]:
    the face each hand most likely belongs to, or None when it is out of reach of every face, the wrong
    size for the nearest, or about as near to a second face."""
    out = {}
    for number, hand in hands:
        hx, hy = hand["centre"]
        scored = []
        for slot, (left, top, right, bottom) in faces:
            fw, fh = max(1, right - left), max(1, bottom - top)
            dx, dy = (hx - (left + right) / 2) / fw, (hy - (top + bottom) / 2) / fh
            size = hand["palm_width"] / fw
            if (abs(dx) <= HAND_REACH_X and -HAND_REACH_UP <= dy <= HAND_REACH_DOWN
                    and HAND_SIZE[0] <= size <= HAND_SIZE[1]):
                scored.append((math.hypot(dx, dy / 1.3), slot))
        scored.sort()
        nearest = scored[0] if scored else None
        out[number] = nearest[1] if nearest and (len(scored) == 1 or scored[1][0] >= AMBIGUITY * nearest[0]) else None
    return out


# ------------------------------------------------------------------ crops
def _axes(hand):
    angle = hand["angle"]
    return (math.cos(angle), math.sin(angle)), (-math.sin(angle), math.cos(angle))    # fingers, right


def silhouette(frame: dict, hand: dict):
    """(width, height, pixels): the hand turned upright, skin bright on dark, cut below the palm and
    mirrored so the thumb is on the left, for the hand shape reader; None when the hand has no thumb
    side or the frame has no colour. Every pixel is a skin test on the frame's own pixel, so the thin
    gaps between fingers survive; the picture is as wide as the palm is in the frame (at most
    SILHOUETTE_MAX_PALM, at least SILHOUETTE_MIN_PALM pixels) so no gap is thinned by shrinking."""
    rgb = face_finder.full_rgb(frame)
    if hand.get("thumb") is None or rgb is None:
        return None
    fw, fh, data = rgb
    cx, cy = hand["centre"]
    radius = hand["radius"]
    palm = int(max(SILHOUETTE_MIN_PALM, min(SILHOUETTE_MAX_PALM, hand["palm_width"])))
    width, height = int(SILHOUETTE_WIDTH * palm), int(SILHOUETTE_HEIGHT * palm)
    ox, oy = width / 2, SILHOUETTE_CENTRE * palm
    scale = radius / (palm / 2)
    (fx, fy), (rx, ry) = _axes(hand)
    mirror = -1 if hand["thumb"] == "right" else 1
    out = bytearray([BACKGROUND]) * (width * height)
    skin = face_finder.skin_pixel
    for j in range(height):
        up = (oy - j) * scale
        if up < -PALM_CUT * radius:
            continue
        for i in range(width):
            across = (i - ox) * scale * mirror
            x, y = int(cx + across * rx + up * fx + 0.5), int(cy + across * ry + up * fy + 0.5)
            if 0 <= x < fw and 0 <= y < fh:
                p = (y * fw + x) * 3
                if skin(data[p], data[p + 1], data[p + 2]):
                    out[j * width + i] = FOREGROUND
    return width, height, bytes(out)


def palm_crop(frame: dict, hand: dict, gray=None):
    """(size, size, pixels): the square centre of the palm from the frame's gray picture, turned upright,
    or None when the frame has no gray picture."""
    gray = gray if gray is not None else face_finder.gray_picture(frame)
    if gray is None:
        return None
    width, height = frame["width"], frame["height"]
    cx, cy = hand["centre"]
    side = PALM_SIDE * hand["radius"]
    (fx, fy), (rx, ry) = _axes(hand)
    size = PALM_SIZE
    out = bytearray(size * size)
    for j in range(size):
        up = (size / 2 - 0.5 - j) / size * side
        for i in range(size):
            across = (i - size / 2 + 0.5) / size * side
            x, y = cx + across * rx + up * fx, cy + across * ry + up * fy
            x0, y0 = int(x), int(y)
            if 0 <= x0 < width - 1 and 0 <= y0 < height - 1:
                ax, ay = x - x0, y - y0
                p = y0 * width + x0
                out[j * size + i] = int((gray[p] * (1 - ax) + gray[p + 1] * ax) * (1 - ay)
                                        + (gray[p + width] * (1 - ax) + gray[p + width + 1] * ax) * ay + 0.5)
    return size, size, bytes(out)


def hand_crops(frame: dict, hand: dict) -> tuple:
    """({"hand_geometry": (w, h, pixels), "palmprint": (w, h, pixels)}, {modality: why not}) for a hand:
    only the readers the hand can supply are in the first dict."""
    crops, notes = {}, {}
    if hand.get("held"):
        return crops, {m: "hand not seen this time" for m in ("hand_geometry", "palmprint")}
    if hand["fingers"] < 4:
        notes["hand_geometry"] = notes["palmprint"] = f"only {hand['fingers']} finger(s) showing -- spread the hand open"
        return crops, notes
    if hand["palm_width"] < MIN_SILHOUETTE_PALM_PX:
        notes["hand_geometry"] = "hand too small -- come closer"
    elif hand.get("thumb") is None:
        notes["hand_geometry"] = "thumb not showing -- spread the thumb out"
    else:
        shape = silhouette(frame, hand)
        if shape is not None:
            crops["hand_geometry"] = shape
    if hand["palm_width"] < READ_PALM_PX:
        notes["palmprint"] = "palm too small to read its lines -- come closer"
    else:
        palm = palm_crop(frame, hand)
        if palm is None:
            notes["palmprint"] = "no gray picture"
        else:
            crops["palmprint"] = palm
    return crops, notes
