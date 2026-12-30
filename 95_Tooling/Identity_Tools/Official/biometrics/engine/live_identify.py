"""
File: biometrics/engine/live_identify.py

Purpose
-------
Live identification from a camera: take a checked camera frame, cut out the
face inside each on-screen box, and score it against the face template of
every enrolled identity, so the desktop can show who is in front of the
camera -- up to MAX_PEOPLE people side by side, one box each -- and how
closely each enrolled profile matches. Every score comes from
biometrics.engine.verification.verify_modality -- the same sealed-template
opening, presentation-attack screen, replay check and thresholds as a
normal face verification; nothing here is a separate matcher. With
regions on, the eyes (periocular), each iris and each ear inside or beside
a face box are identified with their own modality in the same pass.

Public interface:
- REGIONS, region_boxes(face_box, width, height, eyes=None) (on the eyes
  when given, see eye_region_boxes); landmark_boxes(eyes, width, height)
  (nose and mouth, drawn only); PART_COLOURS -- the colour of each kind
  of part; part_found(modality, w, h, pixels) -- whether that part's own
  reader can read a crop; shape_points(shape, box) -- the outline drawn
  for a part instead of a rectangle ("oval", "almond", "nose", "lips");
  eye_outlines(eyes, width, height) -- one almond per eye; lip_waves(box,
  phase) -- moving lines across the lips while they move;
  mouth_motion(before, after) -- how much the mouth crop changed;
  identify_regions(frame,
  gray, face_box, records, master_key) -- the face parts checked with their
  own modality; identify_people(..., regions=True) adds them per person.
- GUIDE -- the guide box as fractions of the frame (left, top, right,
  bottom), a portrait box in the middle of the picture.
- guide_box(width, height) -> (left, top, right, bottom) in pixels.
- crop(width, height, pixels, box) -> (w, h, pixels) of that box.
- face_crop(frame) -> (w, h, pixels): the guide-box crop of a checked
  frame (contracts.BoundaryGuard output), as 8-bit gray.
- identify(frame, records, master_key) -> {"box", "results", "best",
  "decision", "skipped"}; results are sorted best first, each
  {"identity_id", "label", "score", "percent", "threshold", "matched",
  "regions"} (plus "presentation_attack" when the probe was flagged).
  decision is "match", "ambiguous" (two or more identities pass within
  AMBIGUITY_MARGIN of each other), "no_match", or "no_faces_enrolled".
- percent(score) -> the score as a whole percentage, 0-100.
- slots(width, height, people=MAX_PEOPLE) -> list of boxes: the guide box
  in the middle and, where the frame is wide enough, one either side.
- has_face(w, h, pixels) -> bool: whether a crop shows enough facial
  structure to be worth identifying (the face extractor accepts it).
- identify_people(frame, records, master_key, people=MAX_PEOPLE,
  regions=False, boxes=None) -- boxes from face_finder follow the faces;
  {"people": [...], "empty": [box, ...]}: one identify()-style result per
  box that holds a face, each with "slot" (0 = left) and "box". When the
  same profile is the best match in two boxes, only the higher-scoring box
  keeps it; the other is marked "duplicate" (its best result is cleared).

Communication / relationships
-----------------------------
Depends on: biometrics.engine.verification (verify_modality),
biometrics.identity.identity_record (has_modality), biometrics.codecs.pgm
(write_pgm), hardware.connectors.contracts (eight_bit),
biometrics.features.face_features (has_face).
Standard library: os, shutil, tempfile.
Imported by: gui/widgets/live_view.py, gui/widgets/dialogs.py,
biometrics/engine/auto_profiles.py (crop and box for unknown faces),
biometrics/engine/biometric_unlock.py.
Covered by tests: biometrics/tests/test_live_identify.py.

Settings / parameters
---------------------
- GUIDE = (0.34, 0.12, 0.66, 0.88) before the box is made 3:4 and kept
  inside the frame.
- AMBIGUITY_MARGIN = 0.03 -- two passing scores closer than this are not
  told apart.
- MAX_PEOPLE = 3 -- boxes across the frame. On a wide frame the side boxes
  are the guide box's size, edge to edge with it; on a narrower one (4:3)
  three smaller 3:4 boxes share the width, so faces must be smaller in the
  picture. Below 48x64 pixels per box only the guide box is used.

Edge cases
----------
- The probe is written to a private temporary folder (owner-only) only for
  the length of the call and removed afterwards, also on errors.
- A record without a face template is listed in "skipped"; a record whose
  template cannot be opened or compared is listed there with the reason
  and does not stop the others.
- A flagged presentation attack scores 0 for that record, as in
  verification.
- Replays are refused (reject_replays=True): a probe identical to an
  enrolled capture scores 0.

Known limitations
-----------------
- There is no face finder: each face must be inside one of the fixed boxes,
  front facing and filling most of it, like the crops faces are enrolled
  from. A face that straddles two boxes may be found in neither.
- has_face() asks whether a crop has face-like structure, not whether it
  is a face; a busy background can pass it and is then scored (it will
  normally score below every threshold).
- The percentage is the matcher's similarity score, not a probability that
  the person is who the profile says. Decisions use each modality's
  calibrated threshold, which has only been calibrated on synthetic data
  (KI-013).
- 1:N identification compares against every enrolled face; with many
  enrolled people the chance of a wrong match grows with their number.

Examples
--------
::

    result = identify(frame, store.list_records(), keyring.master_key)
    if result["decision"] == "match":
        print(result["best"]["label"], result["best"]["percent"], "%")
"""

import os
import shutil
import tempfile

from biometrics.codecs import pgm
from biometrics.engine import verification
from biometrics.identity.identity_record import has_modality
from hardware.connectors import contracts

GUIDE = (0.34, 0.12, 0.66, 0.88)
AMBIGUITY_MARGIN = 0.03
MAX_PEOPLE = 3


def guide_box(width: int, height: int) -> tuple:
    top = min(int(GUIDE[1] * height), height - 1)
    bottom = max(top + 1, int(GUIDE[3] * height))
    box_h = bottom - top
    box_w = min(width, max(1, (box_h * 3) // 4))
    left = max(0, (width - box_w) // 2)
    return left, top, left + box_w, bottom


def crop(width: int, height: int, pixels: bytes, box: tuple) -> tuple:
    left, top, right, bottom = box
    if not (0 <= left < right <= width and 0 <= top < bottom <= height):
        raise ValueError("the crop box is outside the picture.")
    rows = [pixels[y * width + left:y * width + right] for y in range(top, bottom)]
    return right - left, bottom - top, b"".join(rows)


def face_crop(frame: dict) -> tuple:
    width, height = frame["width"], frame["height"]
    return crop(width, height, contracts.eight_bit(frame), guide_box(width, height))


def percent(score: float) -> int:
    return max(0, min(100, int(round(score * 100))))


def slots(width: int, height: int, people: int = MAX_PEOPLE) -> list:
    middle = guide_box(width, height)
    left, top, right, bottom = middle
    box_w = right - left
    if people < 3:
        return [middle]
    if left - box_w >= 0 and right + box_w <= width:
        return [(left - box_w, top, left, bottom), middle, (right, top, right + box_w, bottom)]
    box_w = width // 3                                    # narrower frame: three smaller boxes
    box_h = min(height, (box_w * 4) // 3)
    if box_w < 48 or box_h < 64:
        return [middle]
    top = (height - box_h) // 2
    first = (width - 3 * box_w) // 2
    return [(first + i * box_w, top, first + (i + 1) * box_w, top + box_h) for i in range(3)]


# Parts of a face box checked as their own modality: (name, modality, left, top, right, bottom)
# as fractions of the face box; ears reach a little outside it and are clipped to the picture.
REGIONS = (
    ("eyes", "periocular", 0.08, 0.24, 0.92, 0.52),
    ("left iris", "iris", 0.20, 0.30, 0.44, 0.48),
    ("right iris", "iris", 0.56, 0.30, 0.80, 0.48),
    ("left ear", "ear", -0.12, 0.30, 0.14, 0.72),
    ("right ear", "ear", 0.86, 0.30, 1.12, 0.72),
)


def eye_region_boxes(eyes, width: int, height: int) -> list:
    """(name, modality, box) placed on the eyes themselves: each iris box
    centred on its eye, the eye-area box around both, and each ear box
    beside the face at eye level. d is the distance between the eyes."""
    (lx, ly), (rx, ry) = eyes
    d = max(8.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)
    cx, cy = (lx + rx) / 2, (ly + ry) / 2
    raw = (("eyes", "periocular", lx - 0.35 * d, cy - 0.22 * d, rx + 0.35 * d, cy + 0.22 * d),
           ("left iris", "iris", lx - 0.15 * d, ly - 0.11 * d, lx + 0.15 * d, ly + 0.11 * d),
           ("right iris", "iris", rx - 0.15 * d, ry - 0.11 * d, rx + 0.15 * d, ry + 0.11 * d),
           ("left ear", "ear", cx - 1.40 * d, cy, cx - 1.12 * d, cy + 0.75 * d),
           ("right ear", "ear", cx + 1.12 * d, cy, cx + 1.40 * d, cy + 0.75 * d))
    found = []
    for name, modality, x0, y0, x1, y1 in raw:
        box = (int(max(0, x0)), int(max(0, y0)), int(min(width, x1)), int(min(height, y1)))
        if box[2] - box[0] >= 4 and box[3] - box[1] >= 4:
            found.append((name, modality, box))
    return found


def landmark_boxes(eyes, width: int, height: int) -> list:
    """(name, box) for the nose and mouth, placed from the eyes: drawn so
    the whole face is marked, not identified on their own."""
    (lx, ly), (rx, ry) = eyes
    d = max(8.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)
    cx, cy = (lx + rx) / 2, (ly + ry) / 2
    raw = (("nose", cx - 0.2 * d, cy + 0.3 * d, cx + 0.2 * d, cy + 0.8 * d),
           ("mouth", cx - 0.42 * d, cy + 0.95 * d, cx + 0.42 * d, cy + 1.22 * d))
    return [(name, (int(max(0, x0)), int(max(0, y0)), int(min(width, x1)), int(min(height, y1))))
            for name, x0, y0, x1, y1 in raw]


# The colour each kind of part is drawn in, so the eye area, irises, ears,
# nose and mouth can be told apart at a glance (the face box keeps the
# profile's own colour).
PART_COLOURS = {"periocular": "#a3e635", "iris": "#facc15", "ear": "#fb923c",
                "nose": "#22d3ee", "mouth": "#e879f9"}

_READERS = {"periocular": "periocular_features", "iris": "iris_features", "ear": "ear_features"}


def part_found(modality: str, w: int, h: int, pixels: bytes) -> bool:
    """True when the modality's own reader can read this crop -- the part
    is really there and usable, not just where a face says it should be."""
    import importlib
    try:
        importlib.import_module(f"biometrics.features.{_READERS[modality]}").extract_from_pixels(w, h, pixels)
    except (ValueError, KeyError, ZeroDivisionError):
        return False
    return True


# The outline each part is drawn with, instead of a rectangle.
PART_SHAPES = {"face": "oval", "periocular": "almond", "iris": "oval", "ear": "oval",
               "nose": "nose", "mouth": "lips"}
SPEAKING_CHANGE = 9.0      # mean gray change of the mouth crop that counts as the lips moving


def shape_points(shape: str, box: tuple, steps: int = 24) -> list:
    """Flat [x0, y0, x1, y1, ...] tracing ``shape`` inside ``box``, for a
    smoothed canvas polygon. oval: an ellipse; almond: an eye's lens shape,
    pointed at both corners; nose: bridge, wings and tip; lips: the upper
    lip with its bow, then the lower lip's curve."""
    import math
    left, top, right, bottom = box
    w, h = max(1.0, right - left), max(1.0, bottom - top)
    cx, cy = left + w / 2, top + h / 2
    if shape == "almond":
        upper = [(left + w * i / steps, cy - h / 2 * math.sin(math.pi * i / steps)) for i in range(steps + 1)]
        lower = [(left + w * i / steps, cy + h / 2 * math.sin(math.pi * i / steps)) for i in range(steps, -1, -1)]
        pts = upper + lower[1:-1]
    elif shape == "nose":
        pts = [(cx, top), (cx - w * 0.12, top + h * 0.55), (left, bottom - h * 0.2), (cx - w * 0.2, bottom),
               (cx, bottom - h * 0.08), (cx + w * 0.2, bottom), (right, bottom - h * 0.2),
               (cx + w * 0.12, top + h * 0.55)]
    elif shape == "lips":
        pts = [(left, cy), (left + w * 0.3, top), (cx, top + h * 0.22), (right - w * 0.3, top), (right, cy),
               (right - w * 0.25, bottom), (cx, bottom), (left + w * 0.25, bottom)]
    else:
        pts = [(cx + w / 2 * math.cos(2 * math.pi * i / steps), cy + h / 2 * math.sin(2 * math.pi * i / steps))
               for i in range(steps)]
    return [round(v, 1) for point in pts for v in point]


def eye_outlines(eyes, width: int, height: int) -> list:
    """An almond box on each eye, sized from the distance between them."""
    (lx, ly), (rx, ry) = eyes
    d = max(8.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)
    return [(max(0, x - 0.3 * d), max(0, y - 0.13 * d), min(width, x + 0.3 * d), min(height, y + 0.13 * d))
            for x, y in ((lx, ly), (rx, ry))]


def lip_waves(box: tuple, phase: float, lines: int = 3, steps: int = 16) -> list:
    """Wavy lines across the lips, shifted by ``phase`` each frame, drawn
    while the mouth is moving (talking)."""
    import math
    left, top, right, bottom = box
    w, h = max(1.0, right - left), max(1.0, bottom - top)
    waves = []
    for k in range(lines):
        base = top + h * (k + 1) / (lines + 1)
        waves.append([round(v, 1) for i in range(steps + 1)
                      for v in (left + w * i / steps,
                                base + h * 0.12 * math.sin(4 * math.pi * i / steps + phase + k))])
    return waves


def mouth_motion(before: bytes, after: bytes) -> float:
    """Mean absolute change between two same-size gray crops of the mouth;
    0.0 when they cannot be compared."""
    if not before or not after or len(before) != len(after):
        return 0.0
    return sum(abs(a - b) for a, b in zip(before, after)) / len(after)


def region_boxes(face_box: tuple, width: int, height: int, eyes=None) -> list:
    """(name, modality, box) for each REGION of face_box inside the picture:
    placed on the eyes when they were found (eye_region_boxes), else by
    face proportions."""
    if eyes:
        return eye_region_boxes(eyes, width, height)
    left, top, right, bottom = face_box
    w, h = right - left, bottom - top
    found = []
    for name, modality, x0, y0, x1, y1 in REGIONS:
        box = (max(0, left + int(x0 * w)), max(0, top + int(y0 * h)),
               min(width, left + int(x1 * w)), min(height, top + int(y1 * h)))
        if box[2] - box[0] >= 8 and box[3] - box[1] >= 8:
            found.append((name, modality, box))
    return found


def identify_regions(frame: dict, gray: bytes, face_box: tuple, records: list, master_key: bytes,
                     parts=None) -> list:
    """Each REGION of one face identified with its own modality against the
    profiles that have it enrolled. A region whose crop the reader cannot
    use (an iris too small to find at webcam resolution, an ear hidden by
    hair) is "no_reading"; a part that was read but that no profile has
    enrolled yet is "not_enrolled". Parts are only placed when the eyes
    were found, so no part is guessed from the face box alone."""
    from biometrics.engine import face_finder
    out = []
    eyes = face_finder.find_eyes(frame, face_box)
    if not eyes:
        return out
    for name, modality, box in region_boxes(face_box, frame["width"], frame["height"], eyes):
        if parts is not None and modality not in parts:
            continue                                    # not ticked under "Scan for"
        enrolled = [r for r in records if has_modality(r, modality)]
        w, h, pixels = crop(frame["width"], frame["height"], gray, box)
        if not enrolled:
            seen = part_found(modality, w, h, pixels)
            out.append({"region": name, "modality": modality, "box": box, "results": [], "best": None,
                        "decision": "not_enrolled" if seen else "no_reading", "skipped": []})
            continue
        result = _identify_crop(box, w, h, pixels, enrolled, master_key, modality)
        if not result["results"]:
            result["decision"] = "no_reading"
        result.update(region=name, modality=modality)
        out.append(result)
    return out


def has_face(w: int, h: int, pixels: bytes) -> bool:
    from biometrics.features import face_features
    try:
        face_features.extract_from_pixels(w, h, pixels)
    except ValueError:
        return False
    return True


def identify(frame: dict, records: list, master_key: bytes) -> dict:
    box = guide_box(frame["width"], frame["height"])
    w, h, pixels = face_crop(frame)
    return _identify_crop(box, w, h, pixels, records, master_key)


def identify_people(frame: dict, records: list, master_key: bytes, people: int = MAX_PEOPLE,
                    regions: bool = False, boxes: list = None, parts=None) -> dict:
    """Identify each face. boxes, when given, is [(track_id, box), ...]
    from face_finder (the track id becomes the result's "slot"); without it
    the fixed slots() boxes are used. parts, when given, limits the face
    parts identified to those modalities."""
    gray = contracts.eight_bit(frame)
    found, empty = [], []
    placed = boxes if boxes is not None else list(enumerate(slots(frame["width"], frame["height"], people)))
    for slot, box in placed:
        w, h, pixels = crop(frame["width"], frame["height"], gray, box)
        if not has_face(w, h, pixels):
            empty.append(box)
            continue
        result = _identify_crop(box, w, h, pixels, records, master_key)
        result["slot"] = slot
        if regions:
            result["regions"] = identify_regions(frame, gray, box, records, master_key, parts)
        found.append(result)
    owners = {}
    for result in sorted(found, key=lambda r: -(r["best"] or {}).get("score", 0.0)):
        if result["decision"] != "match":
            continue
        who = result["best"]["identity_id"]
        if who in owners:
            result.update(decision="duplicate", duplicate_of=owners[who])
        else:
            owners[who] = result["slot"]
    return {"people": found, "empty": empty}


def _identify_crop(box, w, h, pixels, records, master_key, modality="face") -> dict:
    folder = tempfile.mkdtemp(prefix="brisart-live-")
    results, skipped = [], []
    try:
        os.chmod(folder, 0o700)
        probe = os.path.join(folder, f"{modality}.pgm")
        pgm.write_pgm(probe, w, h, pixels)
        for record in records:
            who = record.get("identity_id", "?")
            if not has_modality(record, modality):
                skipped.append({"identity_id": who, "reason": f"no {modality} enrolled"})
                continue
            try:
                outcome = verification.verify_modality(record, modality, probe, master_key, reject_replays=True)
            except (verification.VerificationError, ValueError) as exc:
                skipped.append({"identity_id": who, "reason": str(exc)})
                continue
            entry = {"identity_id": who, "label": record.get("label", who), "score": outcome["score"],
                     "percent": percent(outcome["score"]), "threshold": outcome["threshold"],
                     "matched": outcome["matched"], "regions": outcome.get("regions", {})}
            if (outcome.get("presentation_attack") or {}).get("is_attack"):
                # only a flagged probe is marked; every face probe is screened
                entry["presentation_attack"] = outcome["presentation_attack"]
            results.append(entry)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    results.sort(key=lambda r: r["score"], reverse=True)
    passing = [r for r in results if r["matched"]]
    if not results:
        decision = "no_faces_enrolled"
    elif not passing:
        decision = "no_match"
    elif len(passing) > 1 and passing[0]["score"] - passing[1]["score"] < AMBIGUITY_MARGIN:
        decision = "ambiguous"
    else:
        decision = "match"
    return {"box": box, "results": results, "best": results[0] if results else None,
            "decision": decision, "skipped": skipped}
