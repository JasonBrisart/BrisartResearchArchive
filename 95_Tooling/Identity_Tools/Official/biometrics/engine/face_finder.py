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
- class Tracker -- update(boxes) -> [(track_id, box), ...]: a box near
  where a face was last time keeps that face's number.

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
- MAX_FACES = 10. Tracker: MATCH_DISTANCE = 0.75 box widths; a face unseen
  for KEEP_FRAMES updates loses its number.

Edge cases
----------
- Gray, infrared, depth, 16-bit, Bayer and compressed (MJPEG) frames give
  None.
- A blob taller than a head (face and neck, face and arm) is cut to 1.3x
  its width from the top.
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
MATCH_DISTANCE = 0.75
KEEP_FRAMES = 5


def _skin_mask(frame):
    from hardware.connectors import pixel_formats
    width = frame.get("width", 0)
    step = max(1, width // WORK_WIDTH)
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
            if 77 <= cb <= 127 and 133 <= cr <= 173:
                line[i] = 1
        mask.append(line)
        luma.append(lum)
    _skin_mask.luma = luma
    return mask, step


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
    dark = sum(1 for x, y in inner if not mask[y][x] and luma[y][x] < mean - 25)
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
        bh = min(bh, int(bw * 1.3) + 1)                      # face, not face and neck
        if not 0.7 <= bh / bw <= 2.6 or count < 0.35 * bw * bh:
            continue
        if not _looks_like_a_face(mask, _skin_mask.luma, x0, y0, x1, y0 + bh):
            continue                                         # flat skin-coloured background
        cx, cy = (x0 + x1) / 2 * step, (y0 + bh / 2) * step
        box_w = bw * step * 1.05                             # the face itself, a little margin
        box_h = max(bh * step * 1.1, box_w * 1.2)
        left, top = int(max(0, cx - box_w / 2)), int(max(0, cy - box_h / 2))
        right = int(min(frame["width"], cx + box_w / 2))
        bottom = int(min(frame["height"], cy + box_h / 2))
        if right - left >= 16 and bottom - top >= 16:
            boxes.append((count, (left, top, right, bottom)))
    boxes.sort(key=lambda item: -item[0])
    return [box for _, box in boxes[:max_faces]]


class Tracker:
    def __init__(self):
        self.tracks, self._next = {}, 1          # id -> [box, frames unseen]

    def update(self, boxes: list) -> list:
        out, free = [], dict(self.tracks)
        for box in boxes:
            cx, cy, width = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0]
            best, distance = None, MATCH_DISTANCE * width
            for track_id, (old, _) in free.items():
                d = ((cx - (old[0] + old[2]) / 2) ** 2 + (cy - (old[1] + old[3]) / 2) ** 2) ** 0.5
                if d <= distance:
                    best, distance = track_id, d
            if best is None:
                best, self._next = self._next, self._next + 1
            else:
                free.pop(best)
            self.tracks[best] = [box, 0]
            out.append((best, box))
        for track_id in free:
            self.tracks[track_id][1] += 1
            if self.tracks[track_id][1] > KEEP_FRAMES:
                del self.tracks[track_id]
        return out
