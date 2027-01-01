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
  when given, see eye_region_boxes); PART_COLOURS -- the colour of each kind
  of part; part_found(modality, w, h, pixels) -- whether that part's own
  reader can read a crop; oval_points(box, start, end) -- part or all
  of an ellipse, drawn as a thin line (the face, the curve of an ear);
  nose_lines(nose, eyes) and lip_lines(mouth, eyes) -- thin open lines
  drawn through the nostrils and lip line face_landmarks found this frame;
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
- identify_hands(frame, hands, records, master_key, parts=None, faces=None,
  people=None) -> one result per hand seen: its hand shape and palm print
  (from hand_finder's crops) identified against the profiles that have them,
  combined by fusion.fuse, with ``owner``, ``owner_label`` and ``by`` ("print":
  the hand itself matched; "position": it did not, but it is near a face that
  matched). HAND_REGIONS, HAND_AMBIGUITY.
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
    ("brows & eyelids", "periocular", 0.08, 0.24, 0.92, 0.52),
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
    raw = (("brows & eyelids", "periocular", lx - 0.35 * d, cy - 0.22 * d, rx + 0.35 * d, cy + 0.22 * d),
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


# The colour each kind of part is drawn in, so the brows & eyelids, irises, ears,
# nose and mouth can be told apart at a glance (the face box keeps the
# profile's own colour).
PART_COLOURS = {"periocular": "#a3e635", "iris": "#facc15", "ear": "#fb923c",
                "nose": "#22d3ee", "mouth": "#e879f9", "palmprint": "#f87171", "hand_geometry": "#60a5fa"}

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


def oval_points(box: tuple, start: float = 0.0, end: float = 1.0, steps: int = 32) -> list:
    """Flat points along the ellipse inside ``box``, from ``start`` to
    ``end`` (fractions of a turn, 0 = rightmost point, 0.25 = bottom), for
    a thin line: the whole face, or just the outer curve of an ear."""
    import math
    left, top, right, bottom = box
    cx, cy, rx, ry = (left + right) / 2, (top + bottom) / 2, (right - left) / 2, (bottom - top) / 2
    n = max(2, int(steps * (end - start)))
    return [round(v, 1) for i in range(n + 1)
            for v in (cx + rx * math.cos(2 * math.pi * (start + (end - start) * i / n)),
                      cy + ry * math.sin(2 * math.pi * (start + (end - start) * i / n)))]


def _eye_distance(eyes):
    (lx, ly), (rx, ry) = eyes
    return max(8.0, ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5)


def nose_lines(nose: dict, eyes) -> list:
    """Two open lines for a nose found this frame: the bridge from between
    the eyes down to the tip, and the nostril curve from one wing under the
    tip to the other. Each is a flat [x0, y0, x1, y1, ...]."""
    d = _eye_distance(eyes)
    (lx, ly), (rx, ry) = eyes
    (nlx, nly), (nrx, nry), (tx, ty) = nose["left"], nose["right"], nose["tip"]
    bridge = [((lx + rx) / 2, (ly + ry) / 2 + 0.15 * d), (tx, ty)]
    base = [(nlx - 0.1 * d, nly - 0.04 * d), (nlx, nly + 0.06 * d), (tx, ty + 0.14 * d),
            (nrx, nry + 0.06 * d), (nrx + 0.1 * d, nry - 0.04 * d)]
    return [_flat(bridge), _flat(base)]


def lip_lines(mouth: dict, eyes) -> list:
    """Three open lines for lips found this frame: the line between the lips
    as found, the edge of the upper lip with its bow, and the edge of the
    lower lip dropped by the opening. The corners are the found line's own
    ends, so a smile lifts all three."""
    d = _eye_distance(eyes)
    line, gap = mouth["line"], mouth.get("open", 0)
    mx = mouth["middle"][0]
    half = max(1.0, (line[-1][0] - line[0][0]) / 2)
    bulge = [1 - (abs(x - mx) / half) ** 2 for x, _ in line]
    upper = [(x, y - 0.1 * d * b - (0.025 * d if abs(x - mx) < 0.07 * d else 0)) for (x, y), b in zip(line, bulge)]
    lower = [(x, y + gap + 0.13 * d * b) for (x, y), b in zip(line, bulge)]
    return [_flat(line), _flat(upper), _flat(lower)]


def _flat(points) -> list:
    return [round(v, 1) for p in points for v in p]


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


HAND_REGIONS = {"hand_geometry": "hand shape", "palmprint": "palm print"}
HAND_AMBIGUITY = 0.1          # two profiles whose combined hand evidence is this close are "ambiguous"


def identify_hands(frame: dict, hands: list, records: list, master_key: bytes, parts=None, faces=None,
                   people=None) -> list:
    """Identify each hand of ``hands`` = [(hand number, hand)] from hand_finder, against the profiles that
    have its readers enrolled, and say whose hand it is.

    Each hand is read as a hand shape and a palm print (whichever of them ``parts`` allows and the hand can
    supply); every reading goes through verification.verify_modality like a face's. The readings for one
    profile are combined by fusion.fuse (standard clearance), so a hand matches a profile only when the
    combined evidence does. A hand is never checked for replays: a hand held still gives the same
    silhouette frame after frame.

    Returns one dict per hand that was seen this time (a held hand is skipped): ``{"hand", "box", "slot",
    "regions", "decision", "best", "owner", "owner_label", "by", "conflict", "reasons"}``. ``decision`` is
    "match", "ambiguous", "no_match", "not_enrolled" (nobody has a hand reader enrolled) or "no_reading".
    ``owner`` is the profile id the hand is taken to be, and ``by`` how: "print" (the hand's own
    readings matched it) or "position" (the hand is near a face that matched that profile and the
    hand itself matched nobody); ``conflict`` is True when the hand matched one profile and the face
    it is near another, in which case the hand's own match stands. ``slot`` is the face the hand is
    near (hand_finder.associate). ``people`` maps a face slot to its identification result.
    """
    from biometrics.engine import fusion, hand_finder
    seen = [(number, hand) for number, hand in hands if not hand.get("held")]
    near = hand_finder.associate(seen, faces or [])
    out = []
    for number, hand in seen:
        crops, notes = hand_finder.hand_crops(frame, hand)
        regions, candidates = [], {}
        for modality, name in HAND_REGIONS.items():
            if parts is not None and modality not in parts:
                continue
            base = {"region": name, "modality": modality, "box": hand["box"], "results": [], "best": None,
                    "skipped": []}
            if modality not in crops:
                regions.append(dict(base, decision="no_reading", reason=notes.get(modality, "")))
                continue
            enrolled = [r for r in records if has_modality(r, modality)]
            if not enrolled:
                regions.append(dict(base, decision="not_enrolled"))
                continue
            w, h, pixels = crops[modality]
            result = _identify_crop(hand["box"], w, h, pixels, enrolled, master_key, modality, replays="none")
            if not result["results"]:
                result["decision"] = "no_reading"
            result.update(region=name, modality=modality)
            regions.append(result)
            for found in result["results"]:
                entry = candidates.setdefault(found["identity_id"], {"label": found["label"], "readings": []})
                entry["readings"].append({"modality": modality, "score": found["score"],
                                          "threshold": found["threshold"]})
        ranked = []
        for identity_id, entry in candidates.items():
            try:
                combined = fusion.fuse(entry["readings"])
            except fusion.FusionError:
                continue
            ranked.append({"identity_id": identity_id, "label": entry["label"], "score": combined["score"],
                           "matched": combined["matched"],
                           "percent": percent(max(r["score"] for r in entry["readings"])),
                           "threshold": combined["threshold"], "regions": {}})
        ranked.sort(key=lambda item: item["score"], reverse=True)
        passing = [item for item in ranked if item["matched"]]
        if not ranked:
            decision = "not_enrolled" if any(r["decision"] == "not_enrolled" for r in regions) else "no_reading"
        elif not passing:
            decision = "no_match"
        elif len(passing) > 1 and passing[0]["score"] - passing[1]["score"] < HAND_AMBIGUITY:
            decision = "ambiguous"
        else:
            decision = "match"
        slot = near.get(number)
        face = (people or {}).get(slot) or {}
        face_owner = (face.get("best") or {}).get("identity_id") if face.get("decision") == "match" else None
        owner, by, conflict = None, None, False
        if decision == "match":
            owner, by = passing[0]["identity_id"], "print"
            conflict = face_owner is not None and face_owner != owner
        elif decision in ("no_match", "not_enrolled", "no_reading") and face_owner:
            owner, by = face_owner, "position"
        owner_label = next((r.get("label", r["identity_id"]) for r in records if r.get("identity_id") == owner), None)
        if owner_label is None and owner is not None and owner == face_owner:
            owner_label = (face.get("best") or {}).get("label")
        out.append({"hand": number, "box": hand["box"], "slot": slot, "regions": regions, "decision": decision,
                    "best": ranked[0] if ranked else None, "results": ranked, "owner": owner, "by": by,
                    "owner_label": owner_label, "conflict": conflict, "reasons": notes, "_crops": crops})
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


def _identify_crop(box, w, h, pixels, records, master_key, modality="face", replays="exact") -> dict:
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
                # A camera's next frame of a still subject is close to the last: only a frame whose features
                # are exactly a stored capture's is a replay here (near_copies=False), and hands, whose
                # silhouette can repeat exactly from one frame to the next, are not checked at all.
                outcome = verification.verify_modality(record, modality, probe, master_key,
                                                       reject_replays=replays != "none", near_copies=False)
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
