"""
File: gui/widgets/overlay.py

Purpose
-------
What Live View draws over the camera picture, worked out as plain data with no
window or Tk in it: corner brackets round each face and hand, one name chip
attached to each, small unlabelled markers on the parts that were read (the
irises, brows and lids, ears, nose and lips, the palm and fingertips), and a
short column of readings beside each face or hand. The window turns the commands
back into canvas calls (LiveViewWindow._paint), and tests and previews can
rasterise them without a display.

It replaces an overlay that wrote a caption on top of every part it drew, which
put "brows & eyelids: Ana 80%" and "irises: Ana 71%" over the eyes and over each
other, drew one-pixel lines with no contrast on any picture, and gave every kind
of part its own colour so the picture read as a rainbow. Here:
- Words never sit on the face. Readings go in a column outside the face box (right,
  else left, else inside the lower edge), placed so no two rectangles overlap.
- Every stroke has a dark halo under a lightened colour, so it shows on a dark room
  and on a bright window alike. The profile's own colour is kept for the chip and
  brackets (lightened for the strokes) so people stay distinguishable.
- Colour means a state, not a kind of part: green matched, red matched nobody, amber
  too close to call, grey not read or not enrolled. Geometry that only shows the
  tracker is working (nose, lips) is drawn white and thin.

Public interface:
- build(scene, measure=None) -> list of command dicts, in paint order. ``scene`` is
  ``{"width", "height", "people": [...], "hands": [...], "status": {...} or None}`` in
  screen pixels; a person is ``{"id", "box", "colour", "caption", "percent", "state",
  "checking", "rings", "lines", "readings"}`` and a hand ``{"id", "box", "colour",
  "caption", "percent", "state", "centre", "radius", "tips", "readings", "held"}`` (see
  the field notes below). ``measure(text, size, bold) -> pixels`` measures text for the
  window's own font; the default estimates it.
- Commands: ``{"op": "line", "points": [x, y, ...], "fill", "width", "smooth"}``,
  ``{"op": "rect", "box", "fill", "outline", "width"}``, ``{"op": "round", "box", "radius",
  "fill", "outline"}``, ``{"op": "oval", "box", "fill", "outline", "width"}`` and
  ``{"op": "text", "xy", "text", "fill", "size", "bold", "anchor"}``.
- STATE_COLOURS, HALO, bright(colour, mix), text_on(colour), estimate_width(text, size, bold),
  fit(text, limit, size, bold, measure), stroke(points, colour, width, smooth),
  brackets(box, colour, width), chip(...), readout(...), Placer -- the pieces build() is made of.

Field notes:
- state is one of "match", "unknown", "unsure", "wait" (not yet identified or not read).
- rings are ``{"cx", "cy", "r", "state"}`` (an iris); lines are ``{"points", "state"}`` with
  state ``"tracking"`` (white, thin) or a result state; readings are ``{"name", "text",
  "state"}`` -- the text is short ("71%", "Ana 82%").
- A hand's tips are ``[(x, y), ...]``, its centre (x, y) and radius the palm's, all in screen pixels.

Communication / relationships
-----------------------------
Depends on (project modules): none (standard library only).
Imported by: gui/widgets/live_view.py (LiveViewWindow._draw_overlay).
Covered by tests: gui/tests/test_overlay.py (no Tk needed).

Settings / parameters
---------------------
- FONT = 9 (chip text), SMALL = 8 (readings); CHIP_HEIGHT = 21, ROW_HEIGHT = 15, GAP = 6.
- STATE_COLOURS -- match #34d399, unknown #ff6b6b, unsure #fbbf24, wait #94a3b8, tracking #f1f5f9.
- HALO = #0d1117 drawn 2.5 px wider than the stroke; BRACKET_WIDTH = 3; arms are 22 percent of the
  box's short side, between 10 and 34 px.
- MAX_READINGS = 6 rows per face or hand; MAX_CHIP = 260 px.

Edge cases
----------
- A box partly or wholly outside the picture is drawn as given (the canvas clips it); its chip is moved
  inside the picture.
- A caption too long for MAX_CHIP is cut with an ellipsis, never wrapped.
- With no room beside a face the readings go inside its lower edge; with no room anywhere they are left out
  rather than drawn over another face's.
- A face that is only being followed (state "wait" and ``checking``) gets grey brackets and a small
  "checking..." chip; its readings are not drawn.
- A held hand (one missed this time) is drawn grey, without tips or readings.

Known limitations
-----------------
- Text is measured by an estimate unless the caller passes a measure; the estimate is a little wide, so
  chips are a little roomy rather than cut off.
- Overlaps are avoided between chips, readout columns, brackets and the status chip; they are not avoided
  against the picture's content (a busy background can still make a chip hard to read).
- Not drawn on a real display in development (no Tk); the commands are rasterised in previews and tested
  for geometry only (KI-067).

Examples
--------
Call shape only, not a runnable script: scene stands for a value the caller supplies.

::

    from gui.widgets import overlay
    for command in overlay.build(scene):
        paint(command)
"""

import math

HALO = "#0d1117"
WHITE = "#ffffff"
STATE_COLOURS = {"match": "#34d399", "unknown": "#ff6b6b", "unsure": "#fbbf24", "wait": "#94a3b8",
                 "tracking": "#f1f5f9"}
FONT, SMALL = 9, 8
CHIP_HEIGHT, ROW_HEIGHT, GAP = 21, 15, 6
BRACKET_WIDTH = 3
MAX_READINGS = 6
MAX_CHIP = 260
HALO_EXTRA = 2.5


# ------------------------------------------------------------------ colour and text
def _rgb(colour):
    colour = colour.lstrip("#")
    return int(colour[0:2], 16), int(colour[2:4], 16), int(colour[4:6], 16)


def bright(colour: str, mix: float = 0.38) -> str:
    """``colour`` lightened towards white by ``mix`` (0 to 1): the profile's dark palette shows on a dark room."""
    r, g, b = _rgb(colour)
    return "#%02x%02x%02x" % tuple(int(round(c + (255 - c) * mix)) for c in (r, g, b))


def text_on(colour: str) -> str:
    """White or near-black, whichever reads better on ``colour``."""
    r, g, b = _rgb(colour)
    return HALO if 0.299 * r + 0.587 * g + 0.114 * b > 150 else WHITE


def estimate_width(text: str, size: int = FONT, bold: bool = False) -> float:
    """A slightly generous width in pixels for ``text`` in a sans-serif font of ``size`` points."""
    return len(text) * (size * 0.66 + 0.9) * (1.07 if bold else 1.0)


def fit(text: str, limit: float, size: int = FONT, bold: bool = False, measure=None) -> str:
    """``text`` cut with an ellipsis until it is no wider than ``limit`` pixels."""
    measure = measure or estimate_width
    if measure(text, size, bold) <= limit:
        return text
    while len(text) > 1 and measure(text + "...", size, bold) > limit:
        text = text[:-1]
    return text.rstrip() + "..."


# ------------------------------------------------------------------ drawing pieces
def stroke(points, colour, width=2.0, smooth=False):
    """A line with a dark halo under it: two ``line`` commands, halo first."""
    points = [float(v) for v in points]
    if len(points) < 4:
        return []
    return [{"op": "line", "points": points, "fill": HALO, "width": width + HALO_EXTRA, "smooth": smooth},
            {"op": "line", "points": points, "fill": colour, "width": width, "smooth": smooth}]


def brackets(box, colour, width=BRACKET_WIDTH):
    """Four corner brackets round ``box`` (left, top, right, bottom), each with a halo."""
    left, top, right, bottom = box
    arm = max(10.0, min(34.0, 0.22 * min(right - left, bottom - top)))
    arm = min(arm, (right - left) / 2.0, (bottom - top) / 2.0)
    commands = []
    for x, y, sx, sy in ((left, top, 1, 1), (right, top, -1, 1), (right, bottom, -1, -1), (left, bottom, 1, -1)):
        commands += stroke([x + sx * arm, y, x, y, x, y + sy * arm], colour, width)
    return commands


def _round(box, radius, fill, outline=None):
    return {"op": "round", "box": list(box), "radius": radius, "fill": fill, "outline": outline}


def chip(x, y, text, fill, size=FONT, measure=None, percent=None, limit=MAX_CHIP, padding=7):
    """(commands, (left, top, right, bottom)): a rounded chip of ``fill`` with ``text`` on it and, for a percent,
    a thin bar along its lower edge."""
    measure = measure or estimate_width
    text = fit(text, limit - 2 * padding, size, True, measure)
    width = measure(text, size, True) + 2 * padding
    box = (x, y, x + width, y + CHIP_HEIGHT)
    commands = [_round(box, 5, fill, HALO),
                {"op": "text", "xy": (x + padding, y + 8.5), "text": text, "fill": text_on(fill),
                 "size": size, "bold": True, "anchor": "w"}]
    if percent is not None:
        length = max(0.0, min(1.0, percent / 100.0)) * (width - 2 * padding)
        if length > 1:
            commands.append({"op": "line", "points": [x + padding, y + CHIP_HEIGHT - 3.5, x + padding + length, y + CHIP_HEIGHT - 3.5],
                             "fill": text_on(fill), "width": 1.6, "smooth": False})
    return commands, box


def readout(x, y, rows, measure=None, accent=None):
    """(commands, box): a dark column of ``rows`` ({"name", "text", "state"}) with a state dot in front of each. With ``accent`` (the
    owner's colour) the box is outlined in it and has a strip of it along the top, so a column that lands in the gap between two faces is
    still read as belonging to the one whose chip and brackets are that colour."""
    measure = measure or estimate_width
    rows = rows[:MAX_READINGS]
    if not rows:
        return [], (x, y, x, y)
    labels = [f"{row['name']} {row['text']}".strip() for row in rows]
    width = max(measure(label, SMALL, False) for label in labels) + 22
    height = len(rows) * ROW_HEIGHT + 4
    box = (x, y, x + width, y + height)
    commands = [_round(box, 5, "#161b22", accent or HALO)]
    if accent:
        commands.append({"op": "rect", "box": [x + 5, y + 0.5, x + width - 5, y + 3], "fill": accent, "outline": None, "width": 0})
    for index, (row, label) in enumerate(zip(rows, labels)):
        cy = y + 2 + ROW_HEIGHT * index + ROW_HEIGHT / 2.0
        commands.append({"op": "oval", "box": [x + 6, cy - 3.5, x + 13, cy + 3.5], "fill": STATE_COLOURS.get(row["state"], STATE_COLOURS["wait"]),
                         "outline": None, "width": 0})
        commands.append({"op": "text", "xy": (x + 17, cy), "text": label, "fill": WHITE, "size": SMALL, "bold": False, "anchor": "w"})
    return commands, box


# ------------------------------------------------------------------ placing rectangles
def _overlap(a, b, margin=2):
    return not (a[2] + margin <= b[0] or b[2] + margin <= a[0] or a[3] + margin <= b[1] or b[3] + margin <= a[1])


def _area(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0.0, w) * max(0.0, h)


class Placer:
    """Puts rectangles where they fit: inside the picture and clear of what is already taken."""

    def __init__(self, width, height):
        self.width, self.height = width, height
        self.taken = []

    def take(self, box):
        self.taken.append(tuple(box))

    def fits(self, box):
        return (box[0] >= 2 and box[1] >= 2 and box[2] <= self.width - 2 and box[3] <= self.height - 2
                and not any(_overlap(box, other) for other in self.taken))

    def place(self, w, h, candidates, allow_overlap=False):
        """The first (left, top) of ``candidates`` at which a w x h rectangle fits, else (when ``allow_overlap``) the
        least-overlapping one moved inside the picture, else None."""
        for x, y in candidates:
            if self.fits((x, y, x + w, y + h)):
                return x, y
        if not allow_overlap:
            return None
        best = None
        for x, y in candidates:
            x = min(max(2, x), max(2, self.width - w - 2))
            y = min(max(2, y), max(2, self.height - h - 2))
            box = (x, y, x + w, y + h)
            cost = sum(_area(box, other) for other in self.taken)
            if best is None or cost < best[0]:
                best = (cost, x, y)
        return None if best is None else (best[1], best[2])


# ------------------------------------------------------------------ one face, one hand
def _frame_colour(state, colour):
    return STATE_COLOURS["wait"] if state == "wait" else bright(colour)


def _person(person, placer, measure):
    commands = []
    box = tuple(person["box"])
    colour = person["colour"]
    checking = person.get("checking")
    edge = _frame_colour("wait", colour) if checking else bright(colour)
    commands += brackets(box, edge, 2 if checking else BRACKET_WIDTH)
    for ring in person.get("rings", []):
        shade = STATE_COLOURS.get(ring["state"], STATE_COLOURS["wait"])
        r = max(2.5, ring["r"])
        commands += stroke(_circle(ring["cx"], ring["cy"], r), shade, 1.8, True)
        commands.append({"op": "oval", "box": [ring["cx"] - 1.6, ring["cy"] - 1.6, ring["cx"] + 1.6, ring["cy"] + 1.6],
                         "fill": shade, "outline": None, "width": 0})
    for line in person.get("lines", []):
        shade = STATE_COLOURS.get(line["state"], STATE_COLOURS["tracking"])
        commands += stroke(line["points"], shade, 1.3 if line["state"] == "tracking" else 1.8, True)
    caption = "checking..." if checking else person["caption"]
    left, top = box[0], box[1]
    w = min(MAX_CHIP, measure(fit(caption, MAX_CHIP - 14, FONT, True, measure), FONT, True) + 14)
    spot = placer.place(w, CHIP_HEIGHT, [(left, top - CHIP_HEIGHT - 3), (left, box[3] + 3), (left + 3, top + 3)], True)
    chip_commands, chip_box = chip(spot[0], spot[1], caption, colour if not checking else "#475569", measure=measure,
                                   percent=None if checking else person.get("percent"))
    commands += chip_commands
    placer.take(chip_box)
    rows = [] if checking else person.get("readings", [])
    commands += _column(rows, box, placer, measure, None if checking else bright(colour))
    return commands


def _column(rows, box, placer, measure, accent=None):
    if not rows:
        return []
    probe, size = readout(0, 0, rows, measure)
    w, h = size[2] - size[0], size[3] - size[1]
    left, top, right, bottom = box
    candidates = [(right + GAP, top), (left - GAP - w, top), (right + GAP, bottom - h), (left - GAP - w, bottom - h),
                  (left + 4, bottom - h - 4)]
    spot = placer.place(w, h, candidates)
    if spot is None:
        return []
    commands, taken = readout(spot[0], spot[1], rows, measure, accent)
    placer.take(taken)
    return commands


def _circle(cx, cy, r, n=20):
    return [v for k in range(n + 1) for v in (cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))]


def _hand(hand, placer, measure):
    commands = []
    box = tuple(hand["box"])
    held = hand.get("held")
    colour = hand["colour"]
    edge = STATE_COLOURS["wait"] if held else bright(colour)
    commands += brackets(box, edge, 2 if held else BRACKET_WIDTH)
    if not held:
        cx, cy = hand["centre"]
        ring = max(4.0, hand["radius"])
        for tx, ty in hand.get("tips", []):                 # each finger runs from the palm's edge to its tip
            length = math.hypot(tx - cx, ty - cy) or 1.0
            commands += stroke([cx + (tx - cx) / length * ring, cy + (ty - cy) / length * ring, tx, ty], edge, 2.0)
        for tx, ty in hand.get("tips", []):
            commands += [{"op": "oval", "box": [tx - 3.5, ty - 3.5, tx + 3.5, ty + 3.5], "fill": edge, "outline": HALO, "width": 1.5}]
        commands += stroke(_circle(cx, cy, ring, 28), edge, 1.4, True)
    caption = hand["caption"]
    w = min(MAX_CHIP, measure(fit(caption, MAX_CHIP - 14, FONT, True, measure), FONT, True) + 14)
    spot = placer.place(w, CHIP_HEIGHT, [(box[0], box[1] - CHIP_HEIGHT - 3), (box[0], box[3] + 3), (box[0] + 3, box[1] + 3)], True)
    chip_commands, chip_box = chip(spot[0], spot[1], caption, colour if not held else "#475569", measure=measure,
                                   percent=None if held else hand.get("percent"))
    commands += chip_commands
    placer.take(chip_box)
    commands += _column([] if held else hand.get("readings", []), box, placer, measure, None if held else bright(colour))
    return commands


def _status(status, placer, measure):
    if not status or not status.get("text"):
        return []
    fill = {"ok": "#14532d", "warn": "#713f12"}.get(status.get("state"), "#1e293b")
    dot = STATE_COLOURS["match"] if status.get("state") == "ok" else STATE_COLOURS["unsure"] if status.get("state") == "warn" else STATE_COLOURS["wait"]
    text = fit(status["text"], MAX_CHIP - 24, SMALL, False, measure)
    w = measure(text, SMALL, False) + 24
    box = (6, 6, 6 + w, 6 + CHIP_HEIGHT - 2)
    placer.take(box)
    return [_round(box, 5, fill, HALO), {"op": "oval", "box": [13, 12.5, 20, 19.5], "fill": dot, "outline": None, "width": 0},
            {"op": "text", "xy": (25, 6 + (CHIP_HEIGHT - 2) / 2.0), "text": text, "fill": WHITE, "size": SMALL, "bold": False, "anchor": "w"}]


def build(scene: dict, measure=None) -> list:
    """The commands that draw ``scene``: the status chip, then every hand, then every face (so a face is never hidden
    by a hand), each with its own chip and readings. Every face and hand is reserved first, so no chip or column of any of
    them is placed on another face."""
    measure = measure or estimate_width
    placer = Placer(scene["width"], scene["height"])
    commands = _status(scene.get("status"), placer, measure)
    for item in list(scene.get("hands", [])) + list(scene.get("people", [])):
        placer.take(item["box"])                            # every face and hand is reserved before any chip or column is placed
    for hand in scene.get("hands", []):
        commands += _hand(hand, placer, measure)
    for person in scene.get("people", []):
        commands += _person(person, placer, measure)
    return commands
