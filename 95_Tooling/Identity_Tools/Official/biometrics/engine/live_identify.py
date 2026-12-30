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
- REGIONS, region_boxes(face_box, width, height), identify_regions(frame,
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


def region_boxes(face_box: tuple, width: int, height: int) -> list:
    """(name, modality, box) for each REGION of face_box inside the picture."""
    left, top, right, bottom = face_box
    w, h = right - left, bottom - top
    found = []
    for name, modality, x0, y0, x1, y1 in REGIONS:
        box = (max(0, left + int(x0 * w)), max(0, top + int(y0 * h)),
               min(width, left + int(x1 * w)), min(height, top + int(y1 * h)))
        if box[2] - box[0] >= 8 and box[3] - box[1] >= 8:
            found.append((name, modality, box))
    return found


def identify_regions(frame: dict, gray: bytes, face_box: tuple, records: list, master_key: bytes) -> list:
    """Each REGION of one face identified with its own modality against the
    profiles that have it enrolled. A region whose crop the reader cannot
    use (an iris too small to find at webcam resolution, an ear hidden by
    hair) is "no_reading"; a modality nobody enrolled is "not_enrolled"."""
    out = []
    for name, modality, box in region_boxes(face_box, frame["width"], frame["height"]):
        enrolled = [r for r in records if has_modality(r, modality)]
        if not enrolled:
            out.append({"region": name, "modality": modality, "box": box, "results": [], "best": None,
                        "decision": "not_enrolled", "skipped": []})
            continue
        w, h, pixels = crop(frame["width"], frame["height"], gray, box)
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
                    regions: bool = False, boxes: list = None) -> dict:
    """Identify each face. boxes, when given, is [(track_id, box), ...]
    from face_finder (the track id becomes the result's "slot"); without it
    the fixed slots() boxes are used."""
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
            result["regions"] = identify_regions(frame, gray, box, records, master_key)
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
            if outcome.get("presentation_attack"):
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
