"""
File: biometrics/engine/face_finder.py

Purpose
-------
Finds the faces in a colour camera picture, wherever they are and however
many there are, and keeps a steady number on each person from frame to
frame so Live View's boxes follow the faces they belong to. Brisart Research
Archive code with no outside library: skin-coloured regions are found on a
small copy of the picture (YCbCr skin range), joined into blobs, and the
blobs shaped like a head are kept as a box around the face. Colour is read
from the camera's own samples (pixel_formats.sample_rgb), so RGB, BGRA and
YUV cameras all work.

Public interface:
- find_faces(frame, max_faces=MAX_FACES) -> list of (left, top, right,
  bottom) in frame pixels, largest first; None when the frame is not 8-bit
  colour (the caller falls back to fixed boxes).
- skin_mask(frame, work_width=WORK_WIDTH) -> (rows, step) or None: the
  skin test find_faces uses, for a copy of any width (hand_finder uses 320);
  skin_pixel(r, g, b) -> bool, the same test for one pixel; full_rgb(frame)
  -> (w, h, RGB bytes) of every pixel, kept on the frame (hand_finder reads a
  hand's silhouette from it at full resolution); rgb_window(frame, box) ->
  (x0, y0, w, h, RGB bytes) of just one box at full resolution (appearance
  reads the regions of a face from it).
- class Tracker -- update(boxes) -> [(track_id, box), ...] for every face
  still followed: a box near where a face was last time keeps that face's
  number and moves smoothly; a face missed by a search keeps its box for
  up to KEEP_FRAMES searches, so boxes stay on screen instead of blinking.
- find_eyes(frame, box) -> ((x, y), (x, y)) or None; face_from_eyes(eyes,
  width, height) -> face box; eyes_near(frame, box); class SteadyEyes;
  gray_picture(frame) -> 8-bit gray bytes (checked frame's own, or made
  from its colour), kept on the frame.
- An eye is a dark iris-sized spot brighter on both sides and below; of
  the eight strongest, the level, face-centred pair is taken -- shadows
  and hair at the face's edge (bright on one side only) are not eyes.

Communication / relationships
-----------------------------
Depends on hardware.connectors.pixel_formats (sample_rgb). Standard
library: collections. Imported by gui/widgets/live_view.py;
the boxes go to biometrics.engine.live_identify.identify_people(boxes=...).
Covered by tests: biometrics/tests/test_face_finder.py.

Settings / parameters
---------------------
- WORK_WIDTH = 160 -- width of the copy searched (a 1080p frame is read
  every 12th pixel).
- Skin: Y > 40, 77 <= Cb <= 127, 133 <= Cr <= 173 (BT.601).
- MIN_AREA = 0.002 of the picture; head shape: height/width 0.7-2.6, at
  least 35% of its box skin-coloured.
- MAX_FACES = 10. Tracker: MATCH_DISTANCE = 1.0 box widths; SMOOTHING =
  0.85 (a box moves 85% of the way to the new face each search); a face
  unseen for more than KEEP_FRAMES = 10 searches (1 second in Live View)
  loses its box and number.

Edge cases
----------
- Gray, infrared, depth, 16-bit, Bayer and compressed (MJPEG) frames give
  None.
- A blob taller than a head (face, neck, bare shoulders) is cut to 1.3 head
  widths from its top, and its width is the head's, not the shoulders'.
- Hair, ears and other small skin pieces beside or inside a face's box are
  merged into that face (one_box_per_face), so one person gets one box; a
  held box that now overlaps a seen one is dropped.
- Cream, beige and wood (bedding, walls, furniture) are yellower than skin
  and are not skin: a cell is skin only when its red (Cr) is at least 0.8x
  its yellow (128 - Cb).
- Each head row is its widest run of skin, so stray skin at the side
  (a hand, a shoulder) does not widen the box.
- Person numbers are the lowest free number; a face that comes back where
  a face just left gets that number back (Tracker.lost).
- A skin area is a face only when find_eyes finds two eye-like dark spots
  at the same height in its upper part; the box is then built on the eyes
  (face_from_eyes), so it sits on the face, not on hair, neck or chest.
  Hands and arms have no eyes and are not boxed.
- Eye readings are noisy from frame to frame. SteadyEyes (one per followed
  face in Live View) follows the median of the last STEADY_WINDOW readings,
  holds still while that median is within 6% of where the eyes are, then
  moves 70% of the way and changes their spacing -- the size of every box -- by
  15% of the difference; a
  reading more than 1.0 eye distance away or 30% wider or narrower is set
  aside unless STEADY_TRUST readings in a row agree.
- Two faces touching become one blob and one box.

Known limitations
-----------------
- Skin colour depends on light and on the person; very dark or very
  bright faces, coloured lighting and skin-toned backgrounds (wood, sand)
  give misses or false boxes. A hand held up is found like a face; the
  face matcher then scores it low. Faces turned sideways keep less skin.
- Not a trained detector; see docs/KNOWN_ISSUES.md KI-053.

Examples
--------
::

    tracker = Tracker()
    for track_id, box in tracker.update(find_faces(frame) or []):
        print(track_id, box)
"""

from collections import deque

WORK_WIDTH = 160
MIN_AREA = 0.002
MAX_FACES = 10
MATCH_DISTANCE = 1.0
KEEP_FRAMES = 10
SMOOTHING = 0.85


def _skin_mask(frame, work_width=WORK_WIDTH):
    from hardware.connectors import pixel_formats
    width = frame.get("width", 0)
    step = max(1, width // work_width)
    sampled = pixel_formats.sample_rgb(frame, step)
    if sampled is None:
        return None
    w, h, rgb = sampled
    mask, luma = [], []
    for y in range(h):
        row = rgb[y * w * 3:(y + 1) * w * 3]
        line, lum = bytearray(w), bytearray(w)
        for i, (r, g, b) in enumerate(zip(row[0::3], row[1::3], row[2::3])):
            lum[i] = (77 * r + 150 * g + 29 * b) >> 8
            if lum[i] <= 40:
                continue
            cb = (-43 * r - 85 * g + 128 * b) // 256 + 128
            cr = (128 * r - 107 * g - 21 * b) // 256 + 128
            if 77 <= cb <= 127 and 133 <= cr <= 173 and (cr - 128) * 5 >= (128 - cb) * 4:
                # red more than yellow: skin, not cream, beige or wood
                line[i] = 1
        mask.append(line)
        luma.append(lum)
    _skin_mask.luma = luma
    return mask, step


def skin_pixel(r: int, g: int, b: int) -> bool:
    """Whether one RGB pixel is skin by the same test _skin_mask applies to every pixel (keep the two
    in step; biometrics/tests/test_hand_finder.py checks they agree on a grid of colours)."""
    if ((77 * r + 150 * g + 29 * b) >> 8) <= 40:
        return False
    cb = (-43 * r - 85 * g + 128 * b) // 256 + 128
    cr = (128 * r - 107 * g - 21 * b) // 256 + 128
    return 77 <= cb <= 127 and 133 <= cr <= 173 and (cr - 128) * 5 >= (128 - cb) * 4


def full_rgb(frame: dict):
    """(width, height, RGB bytes) of every pixel of a colour frame, made once and kept on the frame
    (like gray_picture); None when the frame has no colour."""
    if "_rgb" not in frame:
        from hardware.connectors import pixel_formats
        frame["_rgb"] = pixel_formats.sample_rgb(frame, 1)
    return frame["_rgb"]


def rgb_window(frame: dict, box: tuple):
    """(x0, y0, width, height, RGB bytes) of the pixels inside ``box`` (left, top, right, bottom),
    clamped to the picture, at full resolution; None for a frame with no colour or an empty box.
    Packed colour frames are read row by row from just the window (about a hundredth of the cost
    of full_rgb); other colour frames are cut from the whole picture."""
    width, height = frame.get("width", 0), frame.get("height", 0)
    left, top = max(0, int(box[0])), max(0, int(box[1]))
    right, bottom = min(width, int(box[2])), min(height, int(box[3]))
    if right <= left or bottom <= top:
        return None
    from hardware.connectors import pixel_formats
    fmt = frame.get("pixel_format")
    if fmt not in pixel_formats.COLOUR_FORMATS:
        return None
    if fmt in pixel_formats.PACKED:
        size, _, (r, g, b), _ = pixel_formats.PACKED[fmt]
        buf = frame.get("raw_samples", frame.get("samples", b""))
        stride = frame.get("stride") or width * size
        if len(buf) < stride * (height - 1) + width * size:
            return None
        out = bytearray()
        for y in range(top, bottom):
            row = buf[y * stride + left * size:y * stride + right * size]
            line = bytearray((right - left) * 3)
            line[0::3], line[1::3], line[2::3] = row[r::size], row[g::size], row[b::size]
            out += line
        return left, top, right - left, bottom - top, bytes(out)
    full = full_rgb(frame)
    if full is None:
        return None
    fw, _fh, data = full
    out = bytearray()
    for y in range(top, bottom):
        out += data[(y * fw + left) * 3:(y * fw + right) * 3]
    return left, top, right - left, bottom - top, bytes(out)


def skin_mask(frame: dict, work_width: int = WORK_WIDTH):
    """([rows of 0/1 bytes], step): the skin-coloured pixels of a colour frame, read every
    ``step``-th pixel so the copy is about ``work_width`` wide (the same skin test the face
    search uses); None for a frame with no colour. hand_finder searches a wider copy than
    the face search does, because fingers are thin."""
    return _skin_mask(frame, work_width)


def _looks_like_a_face(mask, luma, x0, y0, x1, y1):
    """A face has structure: darker eyes, brows and mouth inside the skin
    region, and visible texture. A wall or door of skin colour is flat."""
    skin = [luma[y][x] for y in range(y0, y1) for x in range(x0, x1) if mask[y][x]]
    if len(skin) < 12:
        return False
    mean = sum(skin) / len(skin)
    spread = (sum((v - mean) ** 2 for v in skin) / len(skin)) ** 0.5
    upper = y0 + max(1, (y1 - y0) * 3 // 4)                 # eyes, brows, nose, mouth
    inner = [(x, y) for y in range(y0, upper) for x in range(x0 + (x1 - x0) // 8, x1 - (x1 - x0) // 8)]
    dark = sum(1 for x, y in inner if luma[y][x] < mean - 35)     # eyes, brows, mouth: much darker
    return spread >= 9 and dark >= max(2, len(inner) * 0.02)


def _blobs(mask):
    h, w = len(mask), len(mask[0]) if mask else 0
    seen = [bytearray(w) for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or seen[y][x]:
                continue
            seen[y][x] = 1
            queue, count = deque([(x, y)]), 0
            x0 = x1 = x
            y0 = y1 = y
            while queue:
                cx, cy = queue.popleft()
                count += 1
                x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and mask[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = 1
                        queue.append((nx, ny))
            yield count, x0, y0, x1 + 1, y1 + 1


def eyes_near(frame: dict, box: tuple):
    """The eyes find_faces found for the face nearest box (within one box
    width), or None."""
    cx, cy, w = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0]
    best = None
    for eyes in frame.get("_eyes_found", []):
        (lx, ly), (rx, ry) = eyes
        d = (((lx + rx) / 2 - cx) ** 2 + ((ly + ry) / 2 - cy) ** 2) ** 0.5
        if d <= w and (best is None or d < best[0]):
            best = (d, eyes)
    return best[1] if best else None


STEADY_MOVE = 0.7          # eyes move most of the way to the median reading each search
STEADY_SCALE = 0.15        # the eye distance -- the size of every box -- changes slowly
STEADY_JUMP = 1.0          # a reading whose centre moved more than this many eye distances,
STEADY_STRETCH = 0.3       # or whose eye distance changed by more than 30%, is set aside
STEADY_TRUST = 3           # ... unless that many readings in a row agree: then the face really moved
STEADY_WINDOW = 3          # the last readings whose median is followed
STEADY_STILL = 0.06        # a centre within this many eye distances counts as not moved
STEADY_SIZE_STILL = 0.06   # an eye distance within 6% counts as the same size


class SteadyEyes:
    """Eye positions held steady between searches, so the face box and the
    part boxes built from them sit still on a still face instead of
    jumping and zooming with each noisy reading. One per followed face.

    update(new) -> eyes to draw (or None). A reading close to the last one
    moves the eyes half way to it and changes their spacing slowly; a
    reading far off (a shadow taken for an eye) is set aside, and only
    accepted when STEADY_TRUST readings in a row say the same."""

    def __init__(self):
        self.eyes, self.odd, self.recent = None, [], []

    @staticmethod
    def _shape(eyes):
        (lx, ly), (rx, ry) = eyes
        d = max(1.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)
        return (lx + rx) / 2, (ly + ry) / 2, d, (rx - lx) / d, (ry - ly) / d

    def update(self, new):
        if new is None:
            return self.eyes
        if self.eyes is None:
            self.eyes = new
            return new
        cx, cy, d, ux, uy = self._shape(self.eyes)
        nx, ny, nd, nux, nuy = self._shape(new)
        if ((nx - cx) ** 2 + (ny - cy) ** 2) ** 0.5 > STEADY_JUMP * d or abs(nd / d - 1) > STEADY_STRETCH:
            if self.odd:
                ox, oy, od, _, _ = self._shape(self.odd[-1])
                if ((nx - ox) ** 2 + (ny - oy) ** 2) ** 0.5 > STEADY_JUMP * od:
                    self.odd = []                        # odd readings that disagree with each other
            self.odd.append(new)
            if len(self.odd) < STEADY_TRUST:
                return self.eyes                         # one odd reading: ignore it
            self.eyes, self.odd, self.recent = new, [], []   # several agree: the face moved
            return new
        self.odd = []
        self.recent = (getattr(self, "recent", []) + [(nx, ny, nd, nux, nuy)])[-STEADY_WINDOW:]
        mid = lambda k: sorted(r[k] for r in self.recent)[len(self.recent) // 2]   # median: one bad reading can't pull it
        mx, my, md = mid(0), mid(1), mid(2)
        if ((mx - cx) ** 2 + (my - cy) ** 2) ** 0.5 > STEADY_STILL * d:      # moved: follow; else hold still
            cx, cy = cx + STEADY_MOVE * (mx - cx), cy + STEADY_MOVE * (my - cy)
        if abs(md / d - 1) > STEADY_SIZE_STILL:                                 # nearer or further: resize; else hold
            d = d + STEADY_SCALE * (md - d)
        ux, uy = ux + 0.2 * (mid(3) - ux), uy + 0.2 * (mid(4) - uy)
        n = max(1e-6, (ux * ux + uy * uy) ** 0.5)
        ux, uy = ux / n, uy / n
        half = d / 2
        self.eyes = ((int(round(cx - ux * half)), int(round(cy - uy * half))),
                     (int(round(cx + ux * half)), int(round(cy + uy * half))))
        return self.eyes


def find_faces(frame: dict, max_faces: int = MAX_FACES):
    found = _skin_mask(frame)
    if found is None:
        return None
    mask, step = found
    total = len(mask) * (len(mask[0]) if mask else 0)
    boxes = []
    for count, x0, y0, x1, y1 in _blobs(mask):
        bw, bh = x1 - x0, y1 - y0
        if count < MIN_AREA * total or bw < 3 or bh < 3:
            continue
        fl, ft, fr, fb = _face_extent(mask, x0, y0, x1, y1)  # the face itself, not neck and shoulders
        fw, fh = fr - fl, fb - ft
        if fw < 3 or fh < 3 or not 0.7 <= fh / fw <= 2.6:
            continue
        if sum(mask[y][x] for y in range(ft, fb) for x in range(fl, fr)) < 0.35 * fw * fh:
            continue
        if not _looks_like_a_face(mask, _skin_mask.luma, fl, ft, fr, fb):
            continue                                         # flat skin-coloured background
        left, top = int(max(0, fl * step)), int(max(0, ft * step))
        right, bottom = int(min(frame["width"], fr * step)), int(min(frame["height"], fb * step))
        if right - left < 16 or bottom - top < 16:
            continue
        eyes = find_eyes(frame, (left, top, right, bottom))
        if eyes is None:
            continue                                     # no pair of eyes: a hand, an arm, a cushion
        frame.setdefault("_eyes_found", []).append(eyes)
        boxes.append((count, face_from_eyes(eyes, frame["width"], frame["height"])))
    boxes.sort(key=lambda item: -_area(item[1]))
    return one_box_per_face([box for _, box in boxes])[:max_faces]


def _area(box):
    return max(0, box[2] - box[0]) * max(0, box[3] - box[1])


def _overlap(small, big):
    """Share of small's area that lies inside big."""
    w = min(small[2], big[2]) - max(small[0], big[0])
    h = min(small[3], big[3]) - max(small[1], big[1])
    return (w * h) / max(1, _area(small)) if w > 0 and h > 0 else 0.0


def one_box_per_face(boxes: list) -> list:
    """Largest first; a box mostly inside a larger one, or a small piece
    (hair, ear, hand) next to a face four or more times its size, is part
    of that face, not another person."""
    kept = []
    for box in sorted(boxes, key=_area, reverse=True):
        part_of = False
        for big in kept:
            bw, bh = big[2] - big[0], big[3] - big[1]
            around = (big[0] - bw // 2, big[1] - bh // 2, big[2] + bw // 2, big[3] + bh // 2)
            if _overlap(box, big) >= 0.3 or (_area(box) * 4 <= _area(big) and _overlap(box, around) >= 0.5):
                part_of = True
                break
        if not part_of:
            kept.append(box)
    return kept


def _row_run(line, x0, x1, gap=3):
    """(left, right) of the widest run of skin in a row between x0 and x1,
    bridging gaps of up to `gap` cells (eyes, brows, beard)."""
    best, start, last = None, None, None
    for x in range(x0, x1):
        if not line[x]:
            continue
        if start is None or x - last > gap + 1:
            start = x
        last = x
        if best is None or last + 1 - start > best[1] - best[0]:
            best = (start, last + 1)
    return best


def _face_extent(mask, x0, y0, x1, y1):
    """(left, top, right, bottom) of the head in a skin blob, in mask cells.
    Each row is measured by its widest run of skin, so stray pixels at the
    side do not widen it; rows from the first wide-enough row down to about
    1.3 head widths are the head, so the neck, chest and shoulders below
    are left out."""
    rows = []
    for y in range(y0, y1):
        run = _row_run(mask[y], x0, x1)
        if run and run[1] - run[0] >= 3:
            rows.append((y, run[0], run[1]))
    if not rows:
        return x0, y0, x1, y1
    widths = sorted(r - l for _, l, r in rows[: max(3, len(rows) // 2)])
    face_w = max(3, widths[int(len(widths) * 0.8)])
    top = next(y for y, l, r in rows if r - l >= face_w * 0.4)
    bottom = min(y1, top + int(face_w * 1.35) + 1)
    head = [(l, r) for y, l, r in rows if top <= y < bottom and r - l >= face_w * 0.5]
    if not head:
        return x0, top, x1, bottom
    lefts, rights = sorted(l for l, _ in head), sorted(r for _, r in head)
    return lefts[len(lefts) // 5], top, rights[-1 - len(rights) // 5], bottom


def gray_picture(frame: dict):
    """8-bit gray picture, one byte per pixel: the checked frame's own gray
    samples, else made from its colour samples; None when neither works.
    Kept on the frame so the eyes of several faces share one conversion."""
    if "_gray" in frame:
        return frame["_gray"]
    gray = None
    try:
        from hardware.connectors import contracts
        gray = contracts.eight_bit(frame)
    except Exception:                                    # noqa: BLE001 - not a checked frame
        from hardware.connectors import pixel_formats
        sampled = pixel_formats.sample_rgb(frame, 1)
        if sampled is not None:
            rgb = sampled[2]
            gray = bytes((77 * r + 150 * g + 29 * b) >> 8 for r, g, b in zip(rgb[0::3], rgb[1::3], rgb[2::3]))
    if gray is not None and len(gray) < frame.get("width", 0) * frame.get("height", 0):
        gray = None
    frame["_gray"] = gray
    return gray


def find_eyes(frame: dict, box: tuple):
    """((x, y), (x, y)) -- the centres of the two eyes inside a face box, in
    picture pixels, left one first -- or None. An eye is an iris-sized patch
    darker than the skin or eye-white on both sides of it and below it; a
    shadow or hair at the edge of the face is bright on one side only and
    does not count. Of the eight strongest such spots in the face's band
    from 15% to 60% of its height, the pair chosen is the one that is level
    (within 12% of their spacing), 25-60% of the face width apart, and
    centred on the face."""
    width, height = frame.get("width", 0), frame.get("height", 0)
    gray = gray_picture(frame)
    if gray is None:
        return None
    left, top, right, bottom = (int(v) for v in box)
    w, h = right - left, bottom - top
    if w < 24 or h < 24:
        return None
    step = max(1, w // 80)
    y0, y1 = top + int(h * 0.15), top + int(h * 0.60)
    ys = list(range(max(0, y0), min(height, y1), step))
    xs = list(range(max(0, left), min(width, right), step))
    rows = [[gray[y * width + x] for x in xs] for y in ys]
    R, C = len(rows), len(xs)
    if R < 6 or C < 12:
        return None
    I = [[0] * (C + 1) for _ in range(R + 1)]
    for r in range(R):
        run = 0
        for c in range(C):
            run += rows[r][c]
            I[r + 1][c + 1] = I[r][c + 1] + run
    def mean(r0, c0, r1, c1):
        r0, c0, r1, c1 = max(0, r0), max(0, c0), min(R, r1), min(C, c1)
        if r1 <= r0 or c1 <= c0:
            return None
        return (I[r1][c1] - I[r0][c1] - I[r1][c0] + I[r0][c0]) / ((r1 - r0) * (c1 - c0))
    ew = max(2, int(C * 0.07)); eh = max(2, int(C * 0.05))
    cands = []
    for r in range(0, R - eh + 1):
        for c in range(0, C - ew + 1):
            inner = mean(r, c, r + eh, c + ew)
            # brighter on both sides (sclera, skin) and above-below ring
            lft = mean(r, c - ew, r + eh, c); rgt = mean(r, c + ew, r + eh, c + 2 * ew)
            below = mean(r + eh, c, r + 2 * eh, c + ew)
            if lft is None or rgt is None or below is None:
                continue
            score = min(lft, rgt) - inner + 0.5 * (below - inner)   # dark spot with brightness both sides
            cands.append((score, r + eh / 2, c + ew / 2))
    cands.sort(reverse=True)
    picked = []
    for sc, r, c in cands:
        if sc < 12:
            break
        if all(abs(r - pr) > eh or abs(c - pc) > ew for _, pr, pc in picked):
            picked.append((sc, r, c))
        if len(picked) >= 8:
            break
    mid = C / 2
    best = None
    for i, (s1, r1, c1) in enumerate(picked):
        for s2, r2, c2 in picked[i + 1:]:
            (sa, ra, ca), (sb, rb, cb) = sorted(((s1, r1, c1), (s2, r2, c2)), key=lambda t: t[2])
            apart = cb - ca
            if not 0.25 * C <= apart <= 0.6 * C or abs(ra - rb) > 0.12 * apart:
                continue
            sym = abs((ca + cb) / 2 - mid) / C                     # midpoint near the face's middle
            total = sa + sb - 60 * sym - 6 * abs(ra - rb)
            if best is None or total > best[0]:
                best = (total, (ca, ra), (cb, rb))
    if best is None:
        return None
    to_px = lambda c, r: (int(xs[0] + c * step), int(ys[0] + r * step))
    return to_px(*best[1]), to_px(*best[2])


def face_from_eyes(eyes, width: int, height: int) -> tuple:
    """The face box from its two eyes: about 2.3 eye-distances wide, from
    1.2 above the eyes (forehead) to 1.9 below (chin)."""
    (lx, ly), (rx, ry) = eyes
    d = max(8.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)
    cx, cy = (lx + rx) / 2, (ly + ry) / 2
    return (int(max(0, cx - 1.15 * d)), int(max(0, cy - 1.2 * d)),
            int(min(width, cx + 1.15 * d)), int(min(height, cy + 1.9 * d)))


class Tracker:
    def __init__(self):
        self.tracks = {}                         # id -> [box, frames unseen]
        self.lost = {}                           # id -> last box, for faces that just left

    def update(self, boxes: list) -> list:
        """[(track id, box)] for every face still being followed: faces seen
        in this search, moved smoothly towards where they are now, and faces
        missed for up to KEEP_FRAMES searches, held where they were last
        seen so their boxes do not blink."""
        free = dict(self.tracks)
        for box in boxes:
            cx, cy, width = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0]
            best, distance = None, MATCH_DISTANCE * width
            for track_id, (old, _) in free.items():
                d = ((cx - (old[0] + old[2]) / 2) ** 2 + (cy - (old[1] + old[3]) / 2) ** 2) ** 0.5
                if d <= distance:
                    best, distance = track_id, d
            if best is None:                     # someone who just left, back where they were?
                back = [i for i, old in self.lost.items() if i not in self.tracks and _overlap(box, old) >= 0.3]
                best = back[0] if back else self._free_number()
                self.lost.pop(best, None)
            else:
                old = free.pop(best)[0]
                box = tuple(int(round(o + SMOOTHING * (n - o))) for o, n in zip(old, box))
            self.tracks[best] = [box, 0]
        for track_id in list(free):
            self.tracks[track_id][1] += 1
            seen = [b for i, (b, unseen) in self.tracks.items() if i != track_id and unseen == 0]
            held = self.tracks[track_id][0]
            if self.tracks[track_id][1] > KEEP_FRAMES or any(_overlap(held, b) >= 0.3 for b in seen):
                self.lost[track_id] = self.tracks.pop(track_id)[0]   # gone, or now part of another box
        if len(self.lost) > 4 * MAX_FACES:
            self.lost.pop(next(iter(self.lost)))
        return sorted((track_id, box) for track_id, (box, _) in self.tracks.items())

    def _free_number(self) -> int:
        """The lowest person number not on screen and not just left, so
        numbers stay small (person 1, 2, 3) instead of counting up for ever."""
        n = 1
        while n in self.tracks or n in self.lost:
            n += 1
        if n > 4 * MAX_FACES:                    # many people came and went: reuse the oldest
            n = next(iter(self.lost))
            self.lost.pop(n)
        return n
