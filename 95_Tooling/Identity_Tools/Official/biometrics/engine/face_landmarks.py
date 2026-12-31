"""
File: biometrics/engine/face_landmarks.py

Purpose
-------
Finds where the pupils, the nostrils and the mouth really are on a face
whose eyes face_finder already found, in the gray picture of this frame,
so Live View's nose and lip outlines sit on the person's own nose and lips
and follow them: a nose turned to one side moves its outline, a smile lifts
the lip corners, an open mouth opens the outline. Brisart Research Archive
code with no outside library. Nothing here identifies anyone; it only
places the lines (the brows & eyelids, irises and ears are still identified
by their own modalities in live_identify).

Communication / relationships
-----------------------------
Depends on: nothing outside the standard library.
Imported by: gui/widgets/live_view.py (_follow, _draw).
Covered by tests: biometrics/tests/test_face_landmarks.py.

Settings / parameters
---------------------
- BROW_REACH = 0.3, LID_REACH = 0.28 -- half the width searched across an
  eye for its brow and lid, in d.
- DARKER = 18 -- how much darker than the search area's median a nostril
  or the gap between the lips must be (gray levels, 0-255).
- NOSE_BAND = (0.35, 0.95), MOUTH_BAND = (0.8, 1.65), MOUTH_REACH = 0.75
  -- where to look, in eye distances (d) below and beside the point
  between the eyes.
- SMOOTH = 0.5 -- each new reading moves a landmark half way (smooth()).

Public interface:
- find_pupil(gray, width, height, eye, d) -> (x, y): the darkest small
  spot within 0.12 d of the eye point.
- find_nose(gray, width, height, eyes) -> {"left": (x, y), "right": (x, y),
  "tip": (x, y)} or None: the two nostrils and the tip above them.
- find_mouth(gray, width, height, eyes) -> {"line": [(x, y), ...],
  "left": (x, y), "right": (x, y), "middle": (x, y), "open": gap} or None:
  the dark line between the lips followed column by column, its corners,
  its middle, and how many pixels the lips are apart there.
- find_brow(gray, width, height, eye, d) and find_lid(gray, width, height,
  eye, d) -> [(x, y), ...] or None: the eyebrow above one eye and that
  eye's upper lid (lash line), each followed across the eye.
- smooth(before, after) -> the same structure moved SMOOTH of the way.

Edge cases
----------
- A beard, shadow or poor light can hide the lip line or nostrils: then
  None is returned and nothing is drawn there, rather than a guessed shape.
- Points are clamped to the picture.

Known limitations
-----------------
- Darkness is all it uses: a moustache darker than the lip line can be
  taken for it, and side views lose one nostril (then no nose is drawn).
- It follows the line between the lips, not the outer edge of the lips;
  the lip thickness drawn around it is proportional to d.

Examples
--------
::

    mouth = face_landmarks.find_mouth(gray, 640, 480, eyes)
"""

DARKER = 18
NOSE_BAND = (0.35, 0.95)
MOUTH_BAND = (0.8, 1.65)
MOUTH_REACH = 0.75
SMOOTH = 0.5
BROW_REACH = 0.3           # half the width searched for a brow or lid, in eye distances
LID_REACH = 0.28


def _frame(eyes):
    (lx, ly), (rx, ry) = eyes
    d = max(8.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)
    return (lx + rx) / 2, (ly + ry) / 2, d


def _dark(gray, width, x, y):
    """3x3 mean around (x, y); the caller keeps (x, y) one pixel inside."""
    total = 0
    for yy in (y - 1, y, y + 1):
        row = yy * width
        total += gray[row + x - 1] + gray[row + x] + gray[row + x + 1]
    return total / 9


def _window(width, height, x0, y0, x1, y1):
    return max(1, int(x0)), max(1, int(y0)), min(width - 2, int(x1)), min(height - 2, int(y1))


def _median(values):
    values = sorted(values)
    return values[len(values) // 2] if values else 0


def find_pupil(gray, width, height, eye, d):
    x0, y0, x1, y1 = _window(width, height, eye[0] - 0.12 * d, eye[1] - 0.12 * d,
                             eye[0] + 0.12 * d, eye[1] + 0.12 * d)
    best, where = 256, (int(eye[0]), int(eye[1]))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            value = _dark(gray, width, x, y)
            if value < best:
                best, where = value, (x, y)
    return where


def find_nose(gray, width, height, eyes):
    cx, cy, d = _frame(eyes)
    x0, y0, x1, y1 = _window(width, height, cx - 0.35 * d, cy + NOSE_BAND[0] * d,
                             cx + 0.35 * d, cy + NOSE_BAND[1] * d)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None
    step = max(1, int(d // 50))
    cells = [(x, y, _dark(gray, width, x, y)) for y in range(y0, y1 + 1, step) for x in range(x0, x1 + 1, step)]
    median = _median([c[2] for c in cells])
    # the nostrils sit either side of the nose's own middle, which may be off the eyes' middle
    darkest = min(cells, key=lambda c: c[2])
    if darkest[2] > median - DARKER:
        return None
    gap = 0.12 * d
    side = [c for c in cells if abs(c[1] - darkest[1]) <= 0.12 * d and abs(c[0] - darkest[0]) >= gap]
    if not side:
        return None
    other = min(side, key=lambda c: c[2])
    if other[2] > median - DARKER or abs(other[0] - darkest[0]) > 0.6 * d:
        return None
    left, right = sorted(((darkest[0], darkest[1]), (other[0], other[1])))
    tip = ((left[0] + right[0]) / 2, (left[1] + right[1]) / 2 - 0.1 * d)
    return {"left": left, "right": right, "tip": tip}


def _dark_line(gray, width, height, x0, y0, x1, y1, d, anchor_x, step):
    """The dark line running across the window (lip gap, brow, lash line):
    for each column its darkest point, kept where clearly darker than that
    column; the run of such columns through ``anchor_x`` whose heights stay
    close together. [(x, y), ...] left to right, or None."""
    x0, y0, x1, y1 = _window(width, height, x0, y0, x1, y1)
    if x1 - x0 < 6 or y1 - y0 < 3:
        return None, []
    columns = []
    for x in range(x0, x1 + 1, step):
        values = [(_dark(gray, width, x, y), y) for y in range(y0, y1 + 1)]
        columns.append((x, min(values), _median([v for v, _ in values])))
    marked = [(x, v, y) for x, (v, y), med in columns if v <= med - DARKER]
    if not marked:
        return None, columns
    start = min(range(len(marked)), key=lambda n: abs(marked[n][0] - anchor_x))
    run = [marked[start]]
    for direction in (-1, 1):                      # widen while the next column is marked and close in height
        n = start + direction
        while 0 <= n < len(marked):
            edge = run[-1] if direction > 0 else run[0]
            if abs(marked[n][0] - edge[0]) > 2 * step or abs(marked[n][2] - edge[2]) > 0.08 * d:
                break
            if direction > 0:
                run.append(marked[n])
            else:
                run.insert(0, marked[n])
            n += direction
    return _even([(x, y) for x, _, y in run], 5), columns


def find_mouth(gray, width, height, eyes):
    cx, cy, d = _frame(eyes)
    step = max(1, int(d // 30))
    line, columns = _dark_line(gray, width, height, cx - MOUTH_REACH * d, cy + MOUTH_BAND[0] * d,
                               cx + MOUTH_REACH * d, cy + MOUTH_BAND[1] * d, d, cx, step)
    if not line or line[-1][0] - line[0][0] < 0.3 * d:
        return None
    mid = min(line, key=lambda p: abs(p[0] - cx))
    # how far the lips are apart: dark rows below the line at the middle
    gap, threshold = 0, _median([c[2] for c in columns]) - DARKER
    x, y = int(mid[0]), int(mid[1]) + 1
    limit = min(height - 2, int(cy + MOUTH_BAND[1] * d))
    while y < limit and _dark(gray, width, x, y) <= threshold:
        gap, y = gap + 1, y + 1
    return {"line": line, "left": line[0], "right": line[-1], "middle": mid, "open": gap}


def find_brow(gray, width, height, eye, d):
    """The eyebrow above one eye: the dark line 0.15 to 0.5 d above it,
    followed across the eye's width; None when it cannot be seen."""
    step = max(1, int(d // 40))
    line, _ = _dark_line(gray, width, height, eye[0] - BROW_REACH * d, eye[1] - 0.5 * d,
                         eye[0] + BROW_REACH * d, eye[1] - 0.15 * d, d, eye[0], step)
    return line if line and line[-1][0] - line[0][0] >= 0.2 * d else None


def find_lid(gray, width, height, eye, d):
    """The upper lid (lash line) over one eye: the dark line from just above
    the pupil to just below it, followed towards both corners; it bends
    with the eye's own shape, so a squint or a wide-open eye shows."""
    step = max(1, int(d // 40))
    line, _ = _dark_line(gray, width, height, eye[0] - LID_REACH * d, eye[1] - 0.14 * d,
                         eye[0] + LID_REACH * d, eye[1] - 0.02 * d, d, eye[0], step)
    return line if line and line[-1][0] - line[0][0] >= 0.15 * d else None


def _even(points, window):
    """The line with each height replaced by the median of its neighbours."""
    half = window // 2
    ys = [p[1] for p in points]
    return [(points[n][0], _median(ys[max(0, n - half):n + half + 1])) for n in range(len(points))]


def smooth(before, after):
    """``after`` moved SMOOTH of the way from ``before`` (same structure);
    a missing or differently shaped ``before`` gives ``after`` itself."""
    if before is None or after is None:
        return after
    if isinstance(after, dict):
        if not isinstance(before, dict) or set(before) != set(after):
            return after
        return {k: smooth(before[k], after[k]) for k in after}
    if isinstance(after, list):
        if not isinstance(before, list) or len(before) != len(after):
            return after
        return [smooth(b, a) for b, a in zip(before, after)]
    if isinstance(after, tuple):
        return tuple(b + SMOOTH * (a - b) for b, a in zip(before, after))
    if isinstance(after, (int, float)):
        return before + SMOOTH * (after - before)
    return after
