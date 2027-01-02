"""
File: gui/widgets/live_view.py

Purpose
-------
The Live View window: what happens after a camera is connected. It shows
the camera picture in colour and finds every face in it
(biometrics.engine.face_finder); each face gets a box that follows it as
it moves, drawn in that person's colour with their profile name and match
percentage. A person nobody recognises is red, a too-close-to-call face
amber, a face not yet checked a thin grey "checking..." outline. Each face
also gets smaller boxes for the eye region (periocular), each iris and each
ear, which move with the face and are identified with that modality
("no reading" / "none enrolled" when they cannot be). Every caption --
name and percentage -- sits on top of its rectangle. Next to the picture,
one row per person and part. Everything is automatic: identification
runs every IDENTIFY_SECONDS, at the camera's best picture, with no
settings to choose.

Enrolment is automatic and has no switch. While a vault is unlocked on
the Vault tab (vault_unlocked), every face followed is enrolled: a face
that matches a profile, whose closest profile is within MERGE_MARGIN of a
match, or that is still followed since it was tied to a profile, goes into
that profile; any other face starts a new numbered profile ("Profile N")
from one capture. When a face tied to an automatic profile then matches a
different profile, the two are taken as one person and the automatic one
is merged into the other (enrollment.merge_identities) and deleted. Every
GROW_SECONDS each followed face's picture and the pictures of its ticked
parts are saved, sealed, on its profile, and used to enrol or improve that
part's template. With the vault locked, Live View identifies and draws
everything and says once in the activity list that nothing is saved. With
the biometrics keyring locked, faces are still found, boxed and followed,
labelled "person N -- face found, keyring locked".

"Scan for" lists all fifty biometrics of biometrics.engine.catalogue
(all ticked by default, remembered in preferences scan_parts) and chooses
which are identified, drawn and enrolled. The catalogue filter bar
(gui.widgets.catalogue_filter) narrows the list -- Show everything, only
what this camera reads, only what needs its own device, established or
experimental readers, or one kind of file; one body Area; Sort by body
area, name, file kind or established first; Search -- and "Tick shown" /
"Untick shown" act on what is shown. Face, Brows & eyelids, Iris & pupil,
Ears, Hand shape and Palm print (CAMERA_PARTS) are read from the camera
picture; the rest are read from their own devices or files on the Biometrics
tab and stay ticked for them. Rows carry plain names; "Show: Experimental readers" lists the
experimental ones.

The overlay is thin lines, only where something was found this frame
(face_landmarks, in _find_marks; smoothed half way each search): a fine
oval round the face with a small name tag, each eyebrow and each upper
eyelid followed across the eye, a ring and dot on each iris and pupil, the
outer curve of each ear, the nose's bridge and nostril curve, and the line
between the lips with the edges of both lips. They move with the face, lift
with a smile, follow a squint and open with the mouth; a part that was not
found has no line. "Brows & eyelids" is the periocular modality -- the
brows, lids, lashes and eye corners, matched as one region (the stored
modality id stays "periocular", so existing profiles keep working). "Iris
& pupil" is the coloured ring of each eye; the pupil is its dark centre,
read as part of the iris. Under the decision line, the capture line
shows pictures saved per second (over PHOTO_WINDOW) and, for each profile
being built, how many of its 5 captures each part holds (CAPTURE_NOTE). The picture and controls column scrolls and the dividers can be
dragged. Controls -- Scan for, and the Camera picture resolution and frame
rate (remembered, applied by reopening the camera) -- are on the right.

Hands. While Hand shape or Palm print is ticked, Live View also finds the
hands in the picture (biometrics.engine.hand_finder: skin colour round a
palm with at least three separate fingers on one side; the faces followed
are left out), numbers them "hand 1", "hand 2" and follows them. A hand is
drawn as a thin ring on the palm and a line to each fingertip with a name
tag, and read two ways -- its silhouette by the hand-shape reader and the
centre of its palm by the palm-print reader -- against the profiles that
have them enrolled (live_identify.identify_hands). The two readings for a
profile are combined by fusion; the hand is "<name>'s hand 72%" when they
match a profile, red when they match nobody, amber when two profiles are about
equally close. A hand that matched nobody but is beside (and clearly nearer
to than any other face) a face that matched a profile is taken to be that
profile's and says "(by position)", with no percentage, because nothing about
the hand itself said so. Show an open hand, palm to the camera, fingers
spread and thumb out, within about half a metre; a hand that cannot be read
says why on its tag ("come closer", "spread the hand open").

Hands are enrolled with the same rules as faces but never start a profile: a
hand joins a profile that already exists, because its own readings matched it
(every reading is added, as for a face) or because it is beside that profile's
face and the profile does not have that reading yet (a first capture only, so a
second person's hand near the same face is never mixed into a template that
has one). A hand that matched one profile beside another's face is flagged and
nothing is saved from it. Nothing of a hand is saved without an open vault.

Appearance. With "Read appearance" ticked (the ``read_traits`` setting; off until a lab turns it
on) Live View also reads each face's look from the eyes it is already following
(biometrics.engine.appearance): eye colour, hair colour and length, facial hair, glasses, smile,
teeth, earrings, a nose ring, freckles and face width, and -- once ``biometrics traits calibrate``
has told it the camera's height, tilt and field of view -- how tall the person is. The readings are
listed under "Picking up" with their confidence, and when the face matched a profile a "look vs
profile" row says how well the look fits that profile's history (a description, never a decision).
While a vault is open each face's readings -- and the nail length and ink of hands that are its
owner's -- are added to the sealed history of the profile the face is tied to
(biometrics.engine.trait_history) at most every TRAIT_SECONDS, together with a weight guess from
the height unless a weight was told. Nothing here changes who is identified.

Right-hand side, top to bottom: controls; the decision line; "Profiles in
view" (one row per face followed: profile, likelihood, result, in that
person's box colour); "Picking up" (each face and face part -- eyes, irises,
ears -- with its modality and what it found); the activity list. Each box
keeps its last identification while the face is followed, with the
profile name and percentage on top of the rectangle.

Public interface:
- colour_ppm(frame, max_width) -> colour preview for RGB/BGR(A) frames, or
  None; region_caption(region) -> a region box's label.
- trait_summary(measured) -> "eye brown, hair black short, beard, glasses, about 178 cm"; trait_rows(
  tracked, measured, fits, locked) -> the "Picking up" rows for each face's appearance readings and
  how well the look fits the profile it matched. TRAIT_SECONDS, TRAIT_SHOW.
- hand_style(number, result, locked, held=False) -> (colour, caption) for a
  followed hand; hand_caption(region) -> one hand reading's label;
  hand_people_rows(hands, results, locked), hand_parts_rows(hands, results,
  locked) -> the hand rows of the two right-hand tables; hand_face_pairs(hands,
  results) -> [(hand number, face number)]. HAND_PARTS, HAND_SECONDS.
- class LiveViewWindow(tk.Toplevel)(master, source, name, identity_source,
  main_store=None, vault_unlocked=None) -- main_store is where enrolled
  identities are saved back when strengthened; vault_unlocked() says
  whether a vault is open (no callable means never, so nothing is saved).
  - ``source`` is a frame device source the Brisart Auto Detector can read
    (``camera:N``, ``tcp://...``).
  - ``identity_source()`` returns ``(records, master_key, store)`` -- every
    profile to identify against and the store new automatic profiles go
    to -- or raises ValueError with the reason (the keyring is locked).
- preview_ppm(width, height, pixels, max_width) -> (w, h, PGM bytes) for a
  Tk photo, shrunk by whole-pixel steps.
- DECISION_TEXT -- decision -> display sentence; decision_line(result).
- box_style(result) -> (colour, caption) for one person's box.
- colour_for(identity_id) -> the colour that profile is always drawn in;
  track_colour(n) -> person n's colour before they are identified.
- waiting_caption(n, locked), blocked_text(reason) -> captions for boxes
  not yet identified.
- people_rows(tracked, results, locked), parts_rows(tracked, results,
  width, height, locked) -> the rows of the two right-hand tables.
- SlotNames -- names[n] is "person n", the face tracker's number.
- class FrameReader(source) -- start(), stop(), .latest, .error: the
  background camera reader Live View and face unlock share.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.appearance (measure, measure_hand) and trait_history (the sealed look history)
- biometrics.engine.hand_finder (find_hands, HandTracker) and
  live_identify.identify_hands (hands)
- hardware.connectors.loader, contracts (reading frames)
- biometrics.engine.live_identify (boxes, identification)
- biometrics.engine.catalogue and gui.widgets.catalogue_filter ("Scan for")
- biometrics.engine.face_finder (find_faces, Tracker)
- biometrics.engine.auto_profiles (AUTO_PREFIX, is_auto, profile numbers)
- biometrics.engine.enrollment (create_identity, enroll_modality,
  add_captures, merge_identities); biometrics.engine.attachments
- gui.core.preferences (camera mode, scan_parts)
Standard library: hashlib, threading, time, tkinter.
Imported by: gui/tabs/tab_hardware.py, gui/widgets/face_unlock.py
(FrameReader, preview_ppm).
Covered by tests: gui/tests/test_live_view.py (preview, decision lines,
box colours and captions without a display; the window needs a display).

Settings / parameters
---------------------
- PREVIEW_WIDTH = 640 -- preview width in screen pixels (at most).
- IDENTIFY_SECONDS = 2.0 -- pause between identifications.
- POLL_MS = 15 -- how often the window looks for a new frame; each frame
  is drawn once. FIND_SECONDS = 0.1 -- faces are searched for (and the boxes
  moved) at most this often. TABLE_SECONDS = 0.5 -- the right-hand
  tables are refreshed at most this often. GRAY_SLOT -- the one middle box tried on
  cameras that send no colour; nothing is drawn there until a face is
  identified in it.
- HAND_SECONDS = 0.3 -- a hand search (70 to 100 ms of pure Python on a 640 x 360
  to 1920 x 1080 frame) is started
  on a worker thread at most this often and only while a hand part is ticked;
  its answer is taken up on the next frame (_follow_hands). HAND_GREY -- a hand
  followed but not yet read. CAMERA_PARTS = face, brows & eyelids, iris, ears
  and HAND_PARTS (hand shape, palm print).
- TRAIT_SECONDS = 10 -- a profile's appearance history gains an observation at most this often;
  TRAIT_SHOW -- the readings listed under "Picking up" (the rest are kept, not listed).
- MERGE_MARGIN = 0.15 -- a closest profile scoring this far under its
  threshold is taken as the same person (another view of them).
- FACE_TALL = 1.3 -- a face box with no eyes found is cut to at most this
  height for its width (face_box_limit); once the eyes were found, the
  last eye-placed box is kept instead, so boxes do not balloon.
- Face-part boxes are placed on the eyes found by face_finder.find_eyes
  (held steady per person by face_finder.SteadyEyes in _steady; the face
  box itself is rebuilt from those eyes, so face and parts move together;
  nose and lips from face_landmarks), each kind of
  part in its own colour (live_identify.PART_COLOURS) and kept small around
  that part, as thin lines through what was found (_draw_person). A part is drawn
  only when its own reader could read it; nose and mouth only when the eyes
  were found and Face is ticked. Each read part carries its name
  and match score (part_caption).
- One person, one profile: a face that made a profile (or matched one) is
  tied to it in _owners while it stays in view. Every GROW_SECONDS, while
  a vault is open, _grow enrols what was read of that face into that
  profile: the face, the brows & eyelids, each iris and each ear that is ticked
  under Scan for -- a part the
  profile does not have yet is enrolled (enrollment.enroll_modality), one
  it has gains a capture (enrollment.add_captures, CONTINUITY_MARGIN while
  the face is followed without a match). Every picture taken is kept as a
  sealed attachment on the profile ("live-<part>-<n>.pgm") whether or not
  it improved the template, PHOTOS_PER_PART per part, the oldest replaced.
  A new profile from which nothing could be enrolled is not kept. The tie ends when the face
  leaves the picture.
- LOG_LINES = 200 -- activity lines kept.
- PALETTE -- ten profile colours; UNKNOWN red, UNSURE amber, EMPTY grey.

Edge cases
----------
- Appearance is read on the identification thread, from the eyes the window already holds steady for
  each face (``_eyes``), so a face whose eyes were not found this time has no reading. A profile's
  history is loaded, added to and saved each TRAIT_SECONDS; the weight model across profiles
  (``_trait_model``) is rebuilt only when some profile's history has changed, and a damaged history is
  skipped. A trait problem is said once in the activity list and never stops the faces.
- A hand is followed by hand_finder.HandTracker (numbers kept while it moves,
  held for up to KEEP_SEARCHES searches when missed, drawn grey "out of view");
  only hands seen in the latest search are read or enrolled. With no hand part
  ticked no search runs and no hand is drawn. A camera with no colour finds no
  hands. A hand problem (a reader error) is said once in the activity list and
  the faces are still shown.
- The hand searches and the identification share one frame dictionary; the
  pictures made from it (gray, full colour) are cached on it, so a second
  thread that needs one waits for nothing and at worst makes it twice.
- Frames are read on one background thread and identification runs on
  another, so the window never waits for the camera or the matcher; only
  the newest frame is kept.
- A camera that stops sending frames shows the reason in the status line
  and the reader stops; Apply under Camera picture reopens it.
- A locked keyring or no enrolled faces is shown in the decision line;
  the preview, face boxes and both tables keep running.
- A face missed for a moment by the face finder keeps its box (face_finder
  Tracker, up to 1 second), so boxes do not blink.
- The same profile best-matching two boxes is shown only in the box that
  scores higher; the other is amber "same as ...".
- A face flagged as a photo or screen is not saved.
- Only automatic profiles are merged away; an enrolled identity is never
  deleted by a merge.
- Closing the window stops both threads. The camera itself stays
  connected; Disconnect in the Hardware tab closes it.

Known limitations
-----------------
- Reading appearance costs tens to a few hundred milliseconds per face (more with a larger face) on the
  identification thread, in addition to the faces' own identification.
- The appearance readings were made and tested on drawn heads only (KI-063); height needs a calibrated
  camera and a standing person (KI-065); the weight guess is a population prior until eight or more
  profiles have been told a weight (KI-064). The Read appearance box, the new rows and the history saving
  were exercised against a stand-in for Tk, never on a display.
- The hand finder, the hand overlay, the hand rows and the hand enrolment here
  have been run against drawn hands and a stand-in for Tk, never on a display
  with a camera and a real hand (KI-060). The pure parts (hand_style, the rows,
  live_identify.identify_hands, hand_finder) are tested.
- A hand's palm print is cut from whichever side faces the camera: Live View
  cannot tell a palm from the back of a hand (KI-061), so the first palm print
  enrolled for a profile may be a back of hand if that is what was shown.
- The figures for hand shape and palm print (same hand above the threshold in
  30 of 30 and 29 of 30 comparisons of ten drawn hands; a different hand in 0
  of 405 and 3 of 405) are for clean drawn silhouettes and palms. A real hand's
  outline against a real background is less clean, so they say little about a
  camera (KI-060).
- Hand searches run on a worker thread but share the interpreter with the
  window; on a slow computer the preview rate falls while a hand is in view.
- Cutting out a hand's pictures reads every pixel of the frame in pure Python:
  about 0.4 s per hand at 1280 x 720 and 0.8 s at 1920 x 1080, on the
  identification thread, so an identification with several hands in view takes
  correspondingly longer than one with faces alone (measured on one core of the
  development machine; the preview itself is not held up).
- Faces are found by skin colour (face_finder, KI-053); gray and infrared
  cameras are checked in the middle of the picture only.
- Face parts are placed from the eyes (KI-051); with no eyes found, no
  parts are drawn.
- Automatic enrolment trusts tracking: if the tracker moves from one
  person to another while followed, that view can go into the wrong
  profile (the CONTINUITY_MARGIN check limits this, it does not prevent it).
- Each face and each part costs one identification against every
  profile, so several people with parts on take many times as long as one
  face alone.
- The preview rate depends on the computer: frames are converted in pure
  Python, a few per second at 1280x720.
- The percentage is the matcher's similarity, not a probability; see
  biometrics/engine/live_identify.py.

Examples
--------
::

    LiveViewWindow(root, "camera:0", "Surface Camera Front", biometrics_tab.identity_source)
"""

import hashlib
import threading
import time
import tkinter as tk
from tkinter import ttk

from biometrics.engine import appearance, catalogue, face_detector, live_identify, trait_history
from gui.widgets import overlay

PREVIEW_WIDTH = 640
IDENTIFY_SECONDS = 2.0
POLL_MS = 15
LOG_LINES = 200
PALETTE = ("#2e7d32", "#1565c0", "#6a1b9a", "#00838f", "#ad1457", "#ef6c00", "#5d4037", "#558b2f",
           "#283593", "#00695c")
UNKNOWN, UNSURE, EMPTY = "#d32f2f", "#f9a825", "#9e9e9e"
FIND_SECONDS = 0.1
TABLE_SECONDS = 0.5
GROW_SECONDS = 3           # a followed face adds a capture to its profile at most this often
PHOTOS_PER_PART = 40       # sealed pictures kept per profile per part; the oldest is replaced
MERGE_MARGIN = 0.15        # a closest profile this far under its threshold is taken as the same person
HAND_PARTS = ("hand_geometry", "palmprint")            # read from a hand the camera sees (hand_finder)
CAMERA_PARTS = ("face", "periocular", "iris", "ear") + HAND_PARTS   # read from the live picture today
HAND_SECONDS = 0.3         # hands are searched for at most this often, on a worker thread
HAND_GREY = "#607d8b"      # a hand followed but not yet read
TRAIT_SECONDS = 10         # a profile's appearance history gains an observation at most this often
TRAIT_SHOW = ("eye_colour", "hair_colour", "hair_length", "facial_hair", "glasses", "height_cm", "smile",
              "earrings", "nose_ring", "skin_marks")   # the readings listed under "Picking up" (the rest are kept)
CAPTURE_NOTE = ("A part joins a profile from its first readable picture. Each part's template holds up to "
                "5 captures: the first stays as the anchor and the newest 4 rotate in, so new angles and light "
                "keep it current. Matching is steadiest once a part has all 5.")
PHOTO_WINDOW = 10.0        # seconds over which the pictures-per-second rate is measured
SCAN_COLUMNS = 5
FACE_TALL = 1.3            # a face box without eyes is at most this tall for its width
GRAY_SLOT = 0              # the one middle box tried on cameras without colour


class SlotNames:
    """names[n] -> "person n": the tracker's number for each face."""

    def __getitem__(self, slot):
        return f"person {slot}"
DECISION_TEXT = {
    "match": "Identified: {label} ({percent}% match)",
    "ambiguous": "Too close to call between {label} and {second} -- not identified",
    "no_match": "No enrolled profile matches (closest: {label}, {percent}%)",
    "no_faces_enrolled": "No identity has a face enrolled yet",
    "duplicate": "Same profile as another box ({label}, {percent}%) -- not counted twice",
}


def face_box_limit(box: tuple) -> tuple:
    """A skin-colour box with no eyes found yet, cut to a face's shape: no
    taller than FACE_TALL times its width, kept at the top (the head), so
    neck, shoulders or a pillow do not stretch it."""
    left, top, right, bottom = box
    return (left, top, right, min(bottom, top + int(FACE_TALL * (right - left))))


def colour_ppm(frame: dict, max_width: int = PREVIEW_WIDTH):
    """(w, h, PPM bytes) in colour, shrunk by whole-pixel steps, from the
    camera's own samples (pixel_formats.sample_rgb: RGB/BGR(A), YUV 4:2:2,
    NV12/NV21); None for frames without colour (use preview_ppm)."""
    from hardware.connectors import pixel_formats
    step = max(1, -(-frame.get("width", 1) // max_width))
    sampled = pixel_formats.sample_rgb(frame, step)
    if sampled is None:
        return None
    w, h, rgb = sampled
    return w, h, b"P6\n%d %d\n255\n" % (w, h) + rgb


def region_caption(region: dict) -> str:
    best = region.get("best") or {}
    if region["decision"] == "not_enrolled":
        return f"{region['region']}: none enrolled"
    if region["decision"] == "no_reading":
        return f"{region['region']}: no reading"
    if region["decision"] == "match":
        return f"{region['region']}: {best['label']} {best['percent']}%"
    return f"{region['region']}: unknown {best.get('percent', 0)}%"


def part_caption(region: dict) -> str:
    """Short caption drawn on a face part: just the percentage, with the
    name only when it matched ("Jason 82%"), so captions do not overlap."""
    best = region.get("best") or {}
    if region["decision"] == "not_enrolled":
        return f"{region['region']} -- new"
    if region["decision"] == "match":
        return f"{region['region']}: {best['label']} {best['percent']}%"
    return f"{region['region']}: unknown {best.get('percent', 0)}%"


def preview_ppm(width: int, height: int, pixels: bytes, max_width: int = PREVIEW_WIDTH) -> tuple:
    step = max(1, -(-width // max_width))
    rows = [pixels[y * width:(y + 1) * width:step] for y in range(0, height, step)]
    out_w, out_h = len(rows[0]), len(rows)
    return out_w, out_h, b"P5\n%d %d\n255\n" % (out_w, out_h) + b"".join(rows)


def decision_line(result: dict) -> str:
    best = result.get("best") or {}
    second = result["results"][1]["label"] if len(result.get("results", [])) > 1 else ""
    return DECISION_TEXT[result["decision"]].format(label=best.get("label", ""), percent=best.get("percent", 0),
                                                    second=second)


def colour_for(identity_id: str) -> str:
    return PALETTE[hashlib.sha256(identity_id.encode("utf-8")).digest()[0] % len(PALETTE)]


def box_style(result: dict) -> tuple:
    best = result.get("best") or {}
    decision = result["decision"]
    if decision == "match":
        return colour_for(best["identity_id"]), f"{best['label']} {best['percent']}%"
    if decision == "ambiguous":
        return UNSURE, "not sure"
    if decision == "duplicate":
        return UNSURE, f"same as {best.get('label', '')}"
    if any((r.get("presentation_attack") or {}).get("is_attack") for r in result.get("results", [])):
        return UNKNOWN, "photo/screen?"
    return UNKNOWN, f"unknown - closest {best['label']} {best['percent']}%" if best else "unknown"


def track_colour(slot: int) -> str:
    """The colour of a face box before it is identified: each person in
    view has their own."""
    return PALETTE[slot % len(PALETTE)]


def waiting_caption(slot: int, locked) -> str:
    """locked: False while identifying, else the reason it cannot run."""
    return f"person {slot} -- face found, {blocked_text(locked)}" if locked else f"person {slot} -- identifying..."


def blocked_text(reason) -> str:
    return "keyring locked" if "keyring" in str(reason).lower() else "cannot identify"


def people_rows(tracked: list, results: dict, locked: bool) -> list:
    """(person, profile, likelihood, result, colour) for the "Profiles in
    view" table: one row per face followed on screen."""
    rows = []
    for slot, _box in tracked:
        person = results.get(slot)
        if person is None:
            rows.append((f"person {slot}", "-", "-", blocked_text(locked) if locked else "identifying...",
                         track_colour(slot)))
            continue
        colour, _ = box_style(person)
        best = person.get("best") or {}
        profile = best.get("label", "-") if person["decision"] == "match" else (
            f"unknown (closest {best['label']})" if best else "unknown")
        rows.append((f"person {slot}", profile, f"{best['percent']}%" if best else "-",
                     person["decision"].replace("_", " "), colour))
    return rows


def parts_rows(tracked: list, results: dict, width: int, height: int, locked: bool) -> list:
    """(person, part, modality, what it found) for the "Picking up" table:
    the face and every face part placed on each face followed."""
    rows = []
    for slot, box in tracked:
        person = results.get(slot)
        idle = f"found -- {blocked_text(locked)}" if locked else "found -- identifying..."
        if person is None:
            face = idle
        else:
            face = box_style(person)[1]
        rows.append((f"person {slot}", "face", "face", face))
        for region in (person or {}).get("regions", []):
            if region["decision"] == "no_reading":
                continue                                    # not seen: not listed, not drawn
            found = region_caption(region).split(": ", 1)[1]
            rows.append((f"person {slot}", region["region"], region["modality"], found))
    return rows


def hand_style(number: int, result, locked, held: bool = False) -> tuple:
    """(colour, caption) for one followed hand. A hand that matched a profile by its own readings is
    drawn in that profile's colour with "<name>'s hand <percent>%"; one taken to be a profile's because it
    is beside that profile's face says "(by position)"; a hand nobody matches is red, too close to call
    amber, and a hand not yet read grey with what it is waiting for or why it cannot be read."""
    if held:
        return HAND_GREY, f"hand {number} -- out of view"
    if result is None:
        return HAND_GREY, (f"hand {number} -- found, {blocked_text(locked)}" if locked
                           else f"hand {number} -- identifying...")
    best, owner, decision = result.get("best") or {}, result.get("owner"), result["decision"]
    if decision == "match" and owner:
        name = best.get("label", owner)
        flag = " -- face says someone else" if result.get("conflict") else ""
        return colour_for(owner), f"{name}'s hand {best.get('percent', 0)}%{flag}"
    if owner and result.get("by") == "position":
        label = next((r["label"] for r in result.get("results", []) if r["identity_id"] == owner), None)
        return colour_for(owner), f"{label or result.get('owner_label') or owner}'s hand (by position)"
    if decision == "ambiguous":
        return UNSURE, f"hand {number} -- not sure"
    if decision == "no_match":
        return UNKNOWN, f"hand {number} -- unknown (closest {best.get('label', '?')} {best.get('percent', 0)}%)"
    if decision == "not_enrolled":
        return HAND_GREY, f"hand {number} -- read, no hand enrolled yet"
    reasons = [v for v in (result.get("reasons") or {}).values() if v]
    return HAND_GREY, f"hand {number} -- " + (reasons[0] if reasons else "no reading")


def hand_caption(region: dict) -> str:
    """One hand reading as "palm print: Ana 72%" (or why not), like region_caption for a face part."""
    best = region.get("best") or {}
    if region["decision"] == "not_enrolled":
        return f"{region['region']}: none enrolled"
    if region["decision"] == "no_reading":
        return f"{region['region']}: {region.get('reason') or 'no reading'}"
    if region["decision"] == "match":
        return f"{region['region']}: {best['label']} {best['percent']}%"
    return f"{region['region']}: unknown {best.get('percent', 0)}%"


def hand_people_rows(hands: list, results: dict, locked) -> list:
    """(hand, profile, likelihood, result, colour) rows for the "Profiles in view" table, one per hand
    followed, after the faces' rows."""
    rows = []
    for number, hand in hands:
        result = results.get(number)
        colour, _caption = hand_style(number, result, locked, hand.get("held", False))
        if result is None or hand.get("held"):
            rows.append((f"hand {number}", "-", "-", "out of view" if hand.get("held") else
                         (blocked_text(locked) if locked else "identifying..."), colour))
            continue
        best = result.get("best") or {}
        if result.get("owner"):
            label = next((r["label"] for r in result.get("results", []) if r["identity_id"] == result["owner"]),
                         result["owner"])
            note = "by print" if result.get("by") == "print" else "by position"
            rows.append((f"hand {number}", label, f"{best['percent']}%" if best and result.get("by") == "print" else "-",
                         f"{result['decision'].replace('_', ' ')}, {note}", colour))
        else:
            rows.append((f"hand {number}", f"unknown (closest {best['label']})" if best else "unknown",
                         f"{best['percent']}%" if best else "-", result["decision"].replace("_", " "), colour))
    return rows


def hand_parts_rows(hands: list, results: dict, locked) -> list:
    """(hand, part, modality, what it found) rows for the "Picking up" table: the hand and each reading
    of it (hand shape, palm print)."""
    rows = []
    for number, hand in hands:
        result = results.get(number)
        _colour, caption = hand_style(number, result, locked, hand.get("held", False))
        rows.append((f"hand {number}", "hand", "hand", caption.split(" -- ", 1)[-1] if " -- " in caption else caption))
        for region in (result or {}).get("regions", []):
            rows.append((f"hand {number}", region["region"], region["modality"], hand_caption(region).split(": ", 1)[1]))
    return rows


def hand_face_pairs(hands: list, results: dict) -> list:
    """[(hand number, face number)] for hands read as near a face: what the right-hand tables and the
    activity line can say about whose hand it is."""
    return [(number, results[number]["slot"]) for number, _hand in hands
            if results.get(number) and results[number].get("slot") is not None]


def trait_summary(measured: dict) -> str:
    """One line of what was read of a face: "eye brown, hair black short, beard, glasses, about 178 cm"; "" when
    nothing was."""
    traits = (measured or {}).get("traits", {})
    bits = []
    if "eye_colour" in traits:
        bits.append(f"eye {appearance.describe(traits['eye_colour'])}")
    hair = [appearance.describe(traits[k]) for k in ("hair_colour", "hair_length") if k in traits]
    if hair:
        bits.append("hair " + " ".join(hair))
    if traits.get("facial_hair", {}).get("value") not in (None, "none"):
        bits.append(appearance.describe(traits["facial_hair"]))
    if traits.get("glasses", {}).get("value") == "yes":
        bits.append("glasses")
    if "height_cm" in traits:
        bits.append(appearance.describe(traits["height_cm"]))
    return ", ".join(bits)


def trait_rows(tracked: list, measured: dict, fits: dict, locked) -> list:
    """(person, part, modality, what it found) rows for the "Picking up" table: each trait read of each face
    followed, and -- when the face matched a profile -- how well the look fits that profile."""
    rows = []
    for slot, _box in tracked:
        name = f"person {slot}"
        found = measured.get(slot)
        if found is None:
            continue
        for trait in TRAIT_SHOW:
            reading = found["traits"].get(trait)
            if reading is not None:
                rows.append((name, trait.replace("_", " "), "appearance",
                             f"{appearance.describe(reading)} ({int(reading['confidence'] * 100)}%)"))
        fit = fits.get(slot)
        if fit and fit.get("score") is not None:
            rows.append((name, "look vs profile", "appearance",
                         f"{fit['label']}: {int(fit['score'] * 100)}% over {fit['used']} traits"))
        if "height_cm" in found["unavailable"] and "height_cm" in TRAIT_SHOW and not locked:
            rows.append((name, "height", "appearance", found["unavailable"]["height_cm"]))
    return rows


def decision_state(decision) -> str:
    """The overlay state ("match", "unknown", "unsure" or "wait") of an identification decision."""
    return {"match": "match", "no_match": "unknown", "no_faces_enrolled": "unknown", "ambiguous": "unsure",
            "duplicate": "unsure", "not_enrolled": "wait", "no_reading": "wait"}.get(decision, "wait")


def reading_text(region: dict) -> str:
    """The short text of one reading beside a face or hand: "Ana 71%", "unknown 30%", "none enrolled", or why not."""
    best = region.get("best") or {}
    decision = region["decision"]
    if decision == "not_enrolled":
        return "none enrolled"
    if decision == "no_reading":
        return region.get("reason") or "no reading"
    if decision == "match":
        return f"{best.get('label', '')} {best.get('percent', 0)}%".strip()
    return f"unknown {best.get('percent', 0)}%"


def part_reading(name: str, regions: list):
    """One row for a kind of part that has several regions (two irises, two ears): the one with the highest percentage
    among those that were read, or None when none was."""
    read = [r for r in regions if r["decision"] != "no_reading"]
    if not read:
        return None
    best = max(read, key=lambda r: (r["decision"] == "match", (r.get("best") or {}).get("percent", 0)))
    return {"name": name, "text": reading_text(best), "state": decision_state(best["decision"])}


def face_marks(frame, eyes) -> dict:
    """What face_landmarks finds on one face in this frame: the pupils, brows, lids, nose and lips."""
    from biometrics.engine import face_finder, face_landmarks
    gray = face_finder.gray_picture(frame)
    if gray is None:
        return {}
    w, h = frame["width"], frame["height"]
    d = max(8.0, ((eyes[1][0] - eyes[0][0]) ** 2 + (eyes[1][1] - eyes[0][1]) ** 2) ** 0.5)
    return {"pupils": [face_landmarks.find_pupil(gray, w, h, eye, d) for eye in eyes],
            "brows": [face_landmarks.find_brow(gray, w, h, eye, d) for eye in eyes],
            "lids": [face_landmarks.find_lid(gray, w, h, eye, d) for eye in eyes],
            "nose": face_landmarks.find_nose(gray, w, h, eyes),
            "mouth": face_landmarks.find_mouth(gray, w, h, eyes)}


def person_scene(track_id, box, person, colour, caption, eyes, marks, scan_parts, scale, frame_size) -> dict:
    """The overlay description of one face (see gui.widgets.overlay): its box and caption, a ring on each iris that was
    read, lines for the brows and lids, ears, nose and lips, and one short reading per kind of part. Everything in screen
    pixels (``scale`` frame pixels per screen pixel). A face not yet identified is "checking"."""
    shrink = lambda flat: [v / scale for v in flat]
    best = (person or {}).get("best") or {}
    scene = {"id": track_id, "box": tuple(v / scale for v in box), "colour": colour, "caption": caption,
             "percent": best.get("percent") if person else None,
             "state": decision_state(person["decision"]) if person else "wait", "checking": person is None,
             "rings": [], "lines": [], "readings": []}
    if not eyes:
        return scene                                        # parts are only drawn where the eyes were found
    marks = marks or {}
    regions = {r["region"]: r for r in (person or {}).get("regions", []) if r["decision"] != "no_reading"}
    width, height = frame_size
    if "face" in scan_parts:
        if marks.get("nose"):
            scene["lines"] += [{"points": shrink(f), "state": "tracking"} for f in live_identify.nose_lines(marks["nose"], eyes)]
        if marks.get("mouth"):
            scene["lines"] += [{"points": shrink(f), "state": "tracking"} for f in live_identify.lip_lines(marks["mouth"], eyes)]
    if "periocular" in scan_parts:
        state = decision_state(regions["brows & eyelids"]["decision"]) if "brows & eyelids" in regions else "wait"
        for key in ("brows", "lids"):
            scene["lines"] += [{"points": shrink([v for p in found for v in p]), "state": state}
                               for found in (marks.get(key) or []) if found]
    pupils = marks.get("pupils") or []
    for name, part in ((n, b) for n, _m, b in live_identify.region_boxes(box, width, height, eyes)):
        region = regions.get(name)
        if region is None or region["modality"] not in scan_parts:
            continue
        state = decision_state(region["decision"])
        left, top, right, bottom = part
        if region["modality"] == "iris":
            pupil = pupils[0 if name == "left iris" else -1] if pupils else None
            cx, cy = pupil if pupil else ((left + right) / 2, (top + bottom) / 2)
            scene["rings"].append({"cx": cx / scale, "cy": cy / scale, "r": min(right - left, bottom - top) / 2 / scale, "state": state})
        elif region["modality"] == "ear":
            outer = (0.75, 1.25) if name == "left ear" else (0.25, 0.75)
            scene["lines"].append({"points": shrink(live_identify.oval_points(part, *outer, 24)), "state": state})
    for label, modality in (("brows", "periocular"), ("irises", "iris"), ("ears", "ear")):
        if modality in scan_parts:
            row = part_reading(label, [r for r in (person or {}).get("regions", []) if r["modality"] == modality])
            if row:
                scene["readings"].append(row)
    return scene


def hand_scene(number, hand, result, locked, scale) -> dict:
    """The overlay description of one followed hand: its box and caption (hand_style), the palm, each fingertip and one
    short reading per reading made (or why it could not be). A hand missed this time is drawn held."""
    colour, caption = hand_style(number, result, locked, hand.get("held", False))
    state = "unknown" if colour == UNKNOWN else "unsure" if colour == UNSURE else "wait" if colour == HAND_GREY else "match"
    best = (result or {}).get("best") or {}
    readings = []
    for region in (result or {}).get("regions", []):
        readings.append({"name": region["region"], "text": reading_text(region), "state": decision_state(region["decision"])})
    cx, cy = hand["centre"]
    return {"id": number, "box": tuple(v / scale for v in hand["box"]), "colour": colour, "caption": caption,
            "percent": best.get("percent") if state == "match" and (result or {}).get("by") == "print" else None,
            "state": state, "centre": (cx / scale, cy / scale), "radius": hand["radius"] / scale,
            "tips": [(x / scale, y / scale) for x, y in hand.get("tips", [])], "readings": readings,
            "held": bool(hand.get("held"))}


def _rounded(box, r):
    """The points of a rounded rectangle, for a smoothed Tk polygon."""
    x0, y0, x1, y1 = box
    r = min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0)
    return [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r,
            x0, y0 + r, x0, y0]


class FrameReader:
    """Reads checked frames from a camera source on a background thread and
    keeps only the newest: .latest is (frame, time) or None, .error the
    reason the camera stopped or None. start() again after an error
    restarts it; stop() ends it. Shared by Live View and face unlock."""

    def __init__(self, source, max_fps: int = 0):
        self.source, self.max_fps = source, max_fps
        self.latest, self.error = None, None
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return
        self.error = None
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        from hardware.connectors import contracts, loader
        try:
            connector = loader.load("brisart-stream", {"source": self.source}, kind="frame")
            guard = contracts.BoundaryGuard("frame")
            connector.open()
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            self.error = str(exc)
            return
        try:
            while not self._stop.is_set():
                try:
                    started = time.monotonic()
                    self.latest = (guard.accept(connector.read_frame()), time.monotonic())
                    if self.max_fps:
                        self._stop.wait(max(0.0, 1.0 / self.max_fps - (time.monotonic() - started)))
                except contracts.ConnectorError as exc:
                    if "blank or nearly uniform" in str(exc):
                        continue                            # a dark moment, not a failure
                    raise
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            self.error = str(exc)
        finally:
            try:
                connector.close()
            except Exception:                               # noqa: BLE001 - closing must not hide the error
                pass


class LiveViewWindow(tk.Toplevel):
    def __init__(self, master, source, name, identity_source, main_store=None, vault_unlocked=None):
        super().__init__(master)
        self.title(f"Live View -- {name}")
        self.source, self.identity_source, self.main_store = source, identity_source, main_store
        self.vault_unlocked = vault_unlocked or (lambda: False)
        self._said_locked = False
        self._strengthened = {}               # identity id -> time.monotonic() of the last live capture added
        self._stop = threading.Event()
        self._identifying = False
        self._last_identify = 0.0
        self._photo = None
        self._scale = 1
        from gui.core import preferences
        self._reader = FrameReader(source, max_fps=preferences.load()["camera_fps"])
        self._owners = {}                     # person number -> the profile that face is being built into
        self._last_face = {}                  # person number -> last face box placed from the eyes
        self._photo_times = []                # time.monotonic() of each picture saved
        self._counts = {}                     # profile id -> (label, {modality: captures held})
        self._marks = {}                      # person number -> {"nose", "mouth", "pupils"} found this search
        self._scan_parts = list(preferences.load()["scan_parts"])
        from biometrics.engine.face_finder import Tracker
        self._tracker, self._tracked, self._tracked_size, self._found_at = Tracker(), [], None, -1e9
        self._face_detector, self._detector_size = face_detector.FaceDetector(), None    # the worker's searcher, new for each picture size
        self._faces_found, self._faces_busy = None, False      # a finished face search waiting to be taken up / one running
        self._eyes, self._steady = {}, {}                       # person number -> the steady eyes found on their face
        self._results = {}                    # person number -> their latest identification, kept while followed
        from biometrics.engine import hand_finder
        self._hand_tracker, self._hands = hand_finder.HandTracker(), []     # [(hand number, hand)] followed
        self._hand_results = {}               # hand number -> its latest identification, kept while followed
        self._hands_found, self._hands_busy, self._hands_at = None, False, 0.0
        self._trait_results, self._trait_fits = {}, {}      # person number -> what was read / how it fits its profile
        self._trait_times, self._trait_stamp, self._trait_fitted = {}, None, None
        self._locked = None                   # why identification cannot run (keyring locked), or None
        self._table_at = 0.0
        self._build()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._start_reader()
        self.after(POLL_MS, self._tick)

    # ------------------------------------------------------------ layout
    def _build(self):
        # picture and controls | results, with a divider that can be dragged
        panes = ttk.Panedwindow(self, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=10, pady=10)
        left = self._scrolling_column(panes)
        right = ttk.Panedwindow(panes, orient="vertical")      # results / table / activity, each resizable
        panes.add(left.outer, weight=3)
        panes.add(right, weight=2)

        self.canvas = tk.Canvas(left, width=PREVIEW_WIDTH, height=270, background="black", highlightthickness=0)
        self.canvas.pack(anchor="w")
        ttk.Label(left, text="Every face in the picture is found and followed.").pack(anchor="w", pady=(4, 0))
        self.status = ttk.Label(left, text="Starting the camera...")
        self.status.pack(anchor="w")

        controls = ttk.Frame(right, padding=(8, 0, 0, 0))     # every control sits on the right
        from gui.core import preferences
        self._build_scan_choice(controls)
        self._build_camera_settings(controls, preferences.load())
        top = ttk.Frame(right, padding=(8, 0, 0, 0))
        self.decision = ttk.Label(top, text="Waiting for the first identification...",
                                  font=("TkDefaultFont", 11, "bold"), wraplength=380, justify="left")
        self.decision.pack(anchor="w", fill="x")
        self.captures = ttk.Label(top, text=CAPTURE_NOTE, wraplength=380, justify="left")
        self.captures.pack(anchor="w", fill="x", pady=(4, 0))
        top.bind("<Configure>", lambda e: (self.decision.configure(wraplength=max(200, e.width - 12)),
                                           self.captures.configure(wraplength=max(200, e.width - 12))))
        middle = ttk.Frame(right, padding=(8, 0, 0, 0))
        ttk.Label(middle, text="Profiles in view").pack(anchor="w", pady=(4, 0))
        self.table = self._table(middle, (("person", "Person", 80), ("profile", "Profile", 170),
                                          ("match", "Likelihood", 75), ("result", "Result", 110)), 5)
        parts = ttk.Frame(right, padding=(8, 0, 0, 0))
        ttk.Label(parts, text="Picking up -- every face and face part being followed").pack(anchor="w", pady=(4, 0))
        self.parts = self._table(parts, (("person", "Person", 80), ("part", "Part", 90),
                                         ("modality", "Modality", 85), ("found", "What it found", 180)), 8)
        bottom = ttk.Frame(right, padding=(8, 0, 0, 0))
        ttk.Label(bottom, text="Activity -- what was enrolled and saved").pack(anchor="w", pady=(4, 0))
        self.activity = tk.Listbox(bottom, height=7, activestyle="none")
        activity_scroll = ttk.Scrollbar(bottom, orient="vertical", command=self.activity.yview)
        self.activity.configure(yscrollcommand=activity_scroll.set)
        activity_scroll.pack(side="right", fill="y")
        self.activity.pack(fill="both", expand=True)
        for pane, weight in ((controls, 0), (top, 0), (middle, 2), (parts, 3), (bottom, 1)):
            right.add(pane, weight=weight)

    @staticmethod
    def _table(parent, columns, height):
        table = ttk.Treeview(parent, columns=[c[0] for c in columns], show="headings", height=height)
        for key, title, width in columns:
            table.heading(key, text=title)
            table.column(key, width=width, anchor="w")
        scroll = ttk.Scrollbar(parent, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        table.pack(fill="both", expand=True)
        return table

    def _refresh_tables(self, frame):
        """Both right-hand tables, from the faces followed right now."""
        self._table_at = time.monotonic()
        locked = self._locked or False
        self.table.delete(*self.table.get_children())
        every = people_rows(self._tracked, self._results, locked) + hand_people_rows(
            self._hands, self._hand_results, locked)
        for person, profile, match, result, colour in every:
            self.table.tag_configure(f"c{colour}", foreground=colour)
            self.table.insert("", "end", values=(person, profile, match, result), tags=(f"c{colour}",))
        self.parts.delete(*self.parts.get_children())
        groups = {}                                          # one package per person, parts inside it
        for row in (parts_rows(self._tracked, self._results, frame["width"], frame["height"], locked)
                    + hand_parts_rows(self._hands, self._hand_results, locked)
                    + trait_rows(self._tracked, self._trait_results, self._trait_fits, locked)):
            if row[0] not in groups:
                groups[row[0]] = self.parts.insert("", "end", values=(row[0], "all parts", "", ""), open=True)
            self.parts.insert(groups[row[0]], "end", values=("",) + tuple(row[1:]))

    @staticmethod
    def _check(parent, text, variable, command):
        """A check box whose text wraps instead of being cut off."""
        box = tk.Checkbutton(parent, text=text, variable=variable, command=command, wraplength=420,
                             justify="left", anchor="w")
        box.pack(anchor="w", fill="x", pady=(4, 0))
        return box

    def _scrolling_column(self, parent):
        """A frame inside a canvas: the scroll bar, the mouse wheel, or
        dragging an empty spot with the mouse moves it up and down."""
        outer = ttk.Frame(parent)
        holder = tk.Canvas(outer, highlightthickness=0)
        bar = ttk.Scrollbar(outer, orient="vertical", command=holder.yview)
        holder.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        holder.pack(side="left", fill="both", expand=True)
        inner = ttk.Frame(holder)
        holder.create_window(0, 0, window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: holder.configure(scrollregion=holder.bbox("all")))
        holder.bind("<Enter>", lambda e: holder.bind_all(
            "<MouseWheel>", lambda w: holder.yview_scroll(-1 if w.delta > 0 else 1, "units")))
        holder.bind("<Leave>", lambda e: holder.unbind_all("<MouseWheel>"))
        for widget in (holder, inner):
            widget.bind("<ButtonPress-1>", lambda e: holder.scan_mark(0, e.y))
            widget.bind("<B1-Motion>", lambda e: holder.scan_dragto(0, e.y, gain=1))
        inner.outer = outer
        return inner

    def _build_camera_settings(self, parent, remembered):
        from hardware.cameras import system_cameras
        box = ttk.LabelFrame(parent, text="Camera picture", padding=6)
        box.pack(fill="x", pady=(6, 0))
        sizes = ["Camera best"] + [f"{w}x{h}" for w, h in system_cameras.STANDARD_SIZES]
        current = (f"{remembered['camera_width']}x{remembered['camera_height']}"
                   if remembered["camera_width"] else "Camera best")
        if current not in sizes:
            sizes.append(current)
        self.size_choice = tk.StringVar(value=current)
        rates = ["Camera best", "5", "10", "15", "24", "30", "60"]
        self.rate_choice = tk.StringVar(value=str(remembered["camera_fps"]) if remembered["camera_fps"]
                                        else "Camera best")
        row = ttk.Frame(box)
        row.pack(fill="x")
        ttk.Label(row, text="Resolution").pack(side="left")
        ttk.Combobox(row, textvariable=self.size_choice, values=sizes, state="readonly", width=12).pack(
            side="left", padx=4)
        ttk.Label(row, text="Frames/s").pack(side="left", padx=(6, 0))
        ttk.Combobox(row, textvariable=self.rate_choice, values=rates, state="readonly", width=11).pack(
            side="left", padx=4)
        ttk.Button(row, text="Apply", command=self.apply_camera_settings).pack(side="left", padx=4)

    def apply_camera_settings(self):
        """Remember the chosen resolution and frame rate and reopen the camera in that mode."""
        from gui.core import preferences
        from hardware.cameras import system_cameras
        choice, rate = self.size_choice.get(), self.rate_choice.get()
        width, height = (0, 0) if choice == "Camera best" else (int(v) for v in choice.split("x"))
        fps = 0 if rate == "Camera best" else int(rate)
        preferences.update(camera_width=width, camera_height=height, camera_fps=fps)
        system_cameras.set_mode(width, height, fps)
        self._reader.stop()
        try:
            system_cameras.release(system_cameras.parse_source(self.source))
        except Exception:                                   # noqa: BLE001 - not a built-in camera; restart only
            pass
        self._reader = FrameReader(self.source, max_fps=fps)
        self._reader.start()
        self._tracker, self._tracked, self._tracked_size = type(self._tracker)(), [], None
        self._faces_found = None                            # a search of the old settings is no answer
        self._log(f"camera set to {choice}, {rate} frames per second; reopening")

    def save_allowed(self) -> bool:
        """Everything is always shown; profiles are created or strengthened
        only while a vault is unlocked on the Vault tab."""
        return bool(self.vault_unlocked())

    def _build_scan_choice(self, parent):
        """"Scan for": one tick per biometric in biometrics.engine.catalogue,
        under the catalogue filter bar (Show / Area / Sort / Search; the
        "Read from this camera" choice lists just CAMERA_PARTS). Only the
        ticked ones are identified, drawn and enrolled; the ones not in
        CAMERA_PARTS are read from their own devices or files and are kept
        for those. "Tick shown" and "Untick shown" act on what the filter
        shows. Remembered in preferences (scan_parts)."""
        from gui.widgets import catalogue_filter
        box = ttk.LabelFrame(parent, text=f"Scan for -- {len(catalogue.ENTRIES)} biometrics", padding=6)
        box.pack(fill="x")
        self._scan_filter = catalogue_filter.CatalogueFilter(box, on_change=self._show_scan_rows)
        self._scan_filter.pack(fill="x")
        actions = ttk.Frame(box)
        actions.pack(fill="x", pady=(4, 0))
        ttk.Button(actions, text="Tick shown", command=lambda: self._tick_shown(True)).pack(side="left")
        ttk.Button(actions, text="Untick shown", command=lambda: self._tick_shown(False)).pack(side="left",
                                                                                            padx=(4, 0))
        self._scan_rows_frame = ttk.Frame(box)
        self._scan_rows_frame.pack(fill="x")
        self._scan_vars, self._scan_boxes, self._scan_headings = {}, {}, {}
        for modality in catalogue.ENTRIES:
            var = tk.BooleanVar(value=modality in self._scan_parts)
            self._scan_vars[modality] = var
            self._scan_boxes[modality] = ttk.Checkbutton(
                self._scan_rows_frame, text=catalogue_filter.row_label(modality), variable=var,
                command=self._scan_changed)
        ttk.Label(box, text="Read from this camera now: " + ", ".join(catalogue.label(m) for m in CAMERA_PARTS)
                            + ". The others are read from their own devices or files (Biometrics tab) and "
                              "are kept ticked for them.",
                  wraplength=520, justify="left").pack(fill="x", pady=(4, 0))
        from biometrics.engine import profile_storage
        self._traits_var = tk.BooleanVar(value=bool(profile_storage.load().get("read_traits")))
        tk.Checkbutton(box, text="Read appearance: eye and hair colour, hair length, facial hair, glasses, smile, earrings, "
                                 "freckles, and height once the camera is calibrated (biometrics traits calibrate). "
                                 "Kept on the profile while a vault is open.",
                       variable=self._traits_var, command=self._traits_changed, wraplength=520, justify="left",
                       anchor="w").pack(fill="x", pady=(6, 0))
        ttk.Button(box, text="Typing profile...", command=self._open_typing).pack(anchor="w", pady=(6, 0))
        ttk.Label(box, text="Learns (or recognises) how you type from anything typed in its own box; it cannot see any other "
                            "program.", wraplength=520, justify="left").pack(fill="x")
        self._show_scan_rows()

    def _show_scan_rows(self):
        from gui.widgets import catalogue_filter
        chosen = self._scan_filter.selection()
        catalogue_filter.place_rows(self._scan_rows_frame, self._scan_boxes, self._scan_filter.ids(),
                                    chosen["sort"], SCAN_COLUMNS, self._scan_headings)

    def _tick_shown(self, ticked: bool):
        for modality in self._scan_filter.ids():
            self._scan_vars[modality].set(ticked)
        self._scan_changed()

    def _capture_text(self) -> str:
        now = time.monotonic()
        self._photo_times = [t for t in self._photo_times if now - t < PHOTO_WINDOW]
        rate = len(self._photo_times) / PHOTO_WINDOW
        lines = [f"Taking {rate:.1f} pictures a second" + ("" if self.save_allowed() else
                                                            " (none -- unlock a vault to save)") + "."]
        for label, counts in self._counts.values():
            if counts:
                lines.append(f"{label}: " + ", ".join(f"{catalogue.label(m)} {n} of 5"
                                                      for m, n in counts.items()))
        return "\n".join(lines + [CAPTURE_NOTE])

    def _open_typing(self):
        """Open the typing profile window (one at a time): learn or recognise a person's typing rhythm from free text."""
        from gui.widgets.typing_window import TypingWindow
        existing = self.__dict__.get("_typing")
        try:
            if existing is not None and existing.winfo_exists():
                existing.lift()
                return
        except Exception:                                   # noqa: BLE001 - a closed window: open a new one
            pass
        self._typing = TypingWindow(self, self.identity_source)

    def _traits_changed(self):
        from biometrics.engine import profile_storage
        on = bool(self._traits_var.get())
        profile_storage.update(read_traits=on)
        self._log("appearance traits " + ("are read and kept" if on else "are not read"))

    def _scan_changed(self):
        from gui.core import preferences
        self._scan_parts = [m for m, var in self._scan_vars.items() if var.get()]
        preferences.update(scan_parts=self._scan_parts)
        self._log("scanning for: " + (", ".join(catalogue.label(m) for m in self._scan_parts) or "nothing"))

    # ------------------------------------------------------------ threads
    def _start_reader(self):
        self._reader.start()

    def _identify(self, frame, boxes, parts, can_save=False, hands=(), looks=()):
        """Identify every followed face, then -- while a vault is open --
        enrol it automatically. A face that matches a profile, or whose
        closest profile is within MERGE_MARGIN of a match, or that is still
        followed since it was tied to a profile, goes into that profile; any
        other face starts a new numbered profile from this one capture. When
        a face tied to one profile then matches another, the two are one
        person and the automatic one is merged into the other (_merge)."""
        try:
            records, key, store = self.identity_source()
            result = live_identify.identify_people(frame, records, key, regions=True, boxes=boxes, parts=parts)
            result["made"] = []
            if can_save:
                present = {p["slot"] for p in result["people"]}
                owners = self._owners
                for slot in list(owners):
                    if slot not in present:
                        owners.pop(slot)                     # left the picture: the tie ends
                for person in result["people"]:
                    result["made"] += self._enrol(frame, person, records, key, store, parts)
            result["hands"] = self._identify_hands(frame, boxes, parts, hands, records, key, store, result, can_save)
            self._read_traits(frame, looks, hands, records, key, store, result, can_save)
        except Exception as exc:                            # noqa: BLE001 - shown in the window
            result = {"error": str(exc)}
        self.after(0, lambda: self._show_result(result))

    def _trait_model(self, records, key):
        """The weight model and height correction fitted across every profile's appearance history, rebuilt only when
        some profile's history has changed."""
        stamp = tuple(sorted((r["identity_id"], ((r.get("attachments") or {}).get(trait_history.ATTACHMENT) or {})
                              .get("sha256", "")) for r in records))
        if stamp != self._trait_stamp:
            samples = []
            for record in records:
                try:
                    sample = trait_history.labelled_sample(trait_history.load(record, key))
                except trait_history.TraitError:
                    continue
                if sample:
                    samples.append(sample)
            try:
                model = trait_history.fit_model(samples)
            except trait_history.TraitError:
                model = None
            self._trait_stamp, self._trait_fitted = stamp, model
        return self._trait_fitted

    def _read_traits(self, frame, looks, hands, records, key, store, result, can_save):
        """Read the look of every face followed (appearance.measure), say how well it fits the profile it matched, and
        -- while a vault is open -- add it to the history of the profile the face is tied to. Off unless the
        ``read_traits`` setting is on; a problem is said in the activity list and never stops the faces."""
        from biometrics.engine import profile_storage
        values = profile_storage.load()
        if not values.get("read_traits") or not looks:
            return
        try:
            calibration = profile_storage.calibration(values)
            measured, fits = {}, {}
            for slot, eyes in looks:
                measured[slot] = appearance.measure(frame, eyes, calibration=calibration)
            hand_traits = {number: appearance.measure_hand(frame, hand)["traits"] for number, hand in hands}
            by_id = {r["identity_id"]: r for r in records}
            for person in result["people"]:
                slot, best = person["slot"], person.get("best") or {}
                target = best.get("identity_id") if person["decision"] == "match" else self._owners.get(slot)
                if slot in measured and target in by_id:
                    agg = trait_history.aggregate(trait_history.load(by_id[target], key))
                    fit = trait_history.compare(measured[slot]["traits"], agg)
                    fits[slot] = dict(fit, label=by_id[target].get("label", target))
            result["traits"], result["trait_fits"] = measured, fits
            if can_save:
                result["made"] += self._keep_traits(measured, hand_traits, result.get("hands", []), records, key, store)
        except Exception as exc:                            # noqa: BLE001 - traits must not stop the faces
            result.setdefault("hand_errors", []).append(f"appearance: {exc}")

    def _keep_traits(self, measured, hand_traits, hand_results, records, key, store) -> list:
        """Add what was read of each face (and of the hands that are its owner's) to the history of the profile the face is
        tied to, with a fresh weight guess, at most every TRAIT_SECONDS per profile."""
        lines = []
        for slot, found in measured.items():
            who = self._owners.get(slot)
            record = next((r for r in records if r["identity_id"] == who), None)
            if record is None or not found["traits"] or time.monotonic() - self._trait_times.get(who, -1e9) < TRAIT_SECONDS:
                continue
            readings = dict(found["traits"])
            for entry in hand_results:
                if entry.get("owner") == who and not entry.get("conflict") and entry["hand"] in hand_traits:
                    readings.update(hand_traits[entry["hand"]])
            self._trait_times[who] = time.monotonic()
            doc = trait_history.observe(trait_history.load(record, key), readings)
            agg = trait_history.aggregate(doc)
            model = self._trait_model(records, key)
            if "height_cm" in agg and not agg["height_cm"].get("known"):
                height = trait_history.correct_height(float(agg["height_cm"]["value"]), model)
            else:
                height = (agg.get("height_cm") or {}).get("value")
            if height is not None and doc["known"].get("weight_kg") is None:
                doc = trait_history.record_guess(doc, trait_history.estimate_weight(
                    {"height_cm": height, "face_width_ratio": (agg.get("face_width_ratio") or {}).get("value")}, model))
            record = trait_history.save(record, doc, key)
            self._store_for(who, store).save(record)
            records[:] = [record if r["identity_id"] == who else r for r in records]
            lines.append(f"{record.get('label', who)}: {len(readings)} appearance reading(s) noted")
        return lines

    def _identify_hands(self, frame, boxes, parts, hands, records, key, store, result, can_save) -> list:
        """Identify every hand followed and, while a vault is open, add what was read of each hand to the
        profile it belongs to. A hand never starts a profile: it joins one that already exists, because
        its own readings matched it or because it is beside that profile's face (_enrol_hands). A problem
        with hands is said in the activity list and does not stop the faces being shown."""
        if not hands or not any(m in parts for m in HAND_PARTS):
            return []
        try:
            people = {p["slot"]: p for p in result["people"]}
            found = live_identify.identify_hands(frame, hands, records, key, parts, faces=boxes, people=people)
            if can_save:
                result["made"] += self._enrol_hands(found, records, key, store, parts)
            return found
        except Exception as exc:                            # noqa: BLE001 - hands must not stop the faces
            result.setdefault("hand_errors", []).append(f"hands: {exc}")
            return []

    def _enrol_hands(self, entries, records, key, store, parts) -> list:
        """Each hand read this time is added to its owner's profile (never a new one): every reading when
        the hand matched the owner by its print; when it is only beside the owner's face, just the readings
        the owner's profile does not have yet (a first capture, never a second hand mixed into a template
        that already has one). At most every GROW_SECONDS per profile."""
        from biometrics.engine import attachments, enrollment
        import os
        import shutil
        import tempfile
        from biometrics.codecs import pgm
        lines = []
        for entry in entries:
            who = entry.get("owner")
            record = next((r for r in records if r["identity_id"] == who), None)
            if record is None or entry.get("conflict") or entry.get("decision") == "ambiguous":
                continue
            if time.monotonic() - self._strengthened.get((who, "hand"), -1e9) < GROW_SECONDS:
                continue
            wanted = [m for m in entry.get("_crops", {}) if m in parts
                      and (entry["decision"] == "match" or not live_identify.has_modality(record, m))]
            if not wanted:
                continue
            self._strengthened[(who, "hand")] = time.monotonic()
            label, folder, improved, photos = record.get("label", who), tempfile.mkdtemp(prefix="brisart-hand-"), [], 0
            try:
                os.chmod(folder, 0o700)
                for modality in wanted:
                    w, h, pixels = entry["_crops"][modality]
                    path = os.path.join(folder, f"{modality}.pgm")
                    pgm.write_pgm(path, w, h, pixels)
                    try:
                        with open(path, "rb") as handle:
                            record = self._keep_photo(record, modality, handle.read(), key, attachments)
                        photos += 1
                        self._photo_times.append(time.monotonic())
                        if not live_identify.has_modality(record, modality):
                            record = enrollment.enroll_modality(record, modality, [path], key, allow_low_quality=True)
                            improved.append(f"{modality} enrolled")
                        else:
                            record, count, _refused = enrollment.add_captures(
                                record, modality, [path], key, allow_low_quality=True, margin=0.0)
                            if count:
                                improved.append(modality)
                    except (enrollment.EnrollmentError, ValueError, OSError):
                        continue
            finally:
                shutil.rmtree(folder, ignore_errors=True)
            if photos:
                counts = self._counts.get(who, (label, {}))[1]
                for modality in wanted:
                    try:
                        counts[modality] = enrollment.capture_count(record, modality, key)
                    except Exception:                       # noqa: BLE001 - the count is informational
                        pass
                self._counts[who] = (label, counts)
                self._store_for(who, store).save(record)
                records[:] = [record if r["identity_id"] == who else r for r in records]
                how = "its print" if entry["decision"] == "match" else "its place beside the face"
                lines.append(f"{label}'s hand (by {how}): {photos} picture(s) saved"
                             + (f"; improved {', '.join(improved)}" if improved else ""))
        return lines

    def _enrol(self, frame, person, records, key, store, parts) -> list:
        from biometrics.engine import auto_profiles, enrollment
        slot, best = person["slot"], person.get("best") or {}
        ids = {r["identity_id"] for r in records}
        tied = self._owners.get(slot) if self._owners.get(slot) in ids else None
        lines = []
        if any((r.get("presentation_attack") or {}).get("is_attack") for r in person.get("results", [])):
            return [f"person {slot}: not saved -- the face check flagged a photo or screen"]
        if person["decision"] == "match":
            who, matched = best["identity_id"], True
            if tied and tied != who and auto_profiles.is_auto(tied):
                lines += self._merge(tied, who, records, key, store)
        elif tied:
            who, matched = tied, False
        elif best and best.get("score", 0) >= best.get("threshold", 1) - MERGE_MARGIN:
            who, matched = best["identity_id"], False         # close enough: the same person, another view
        elif person["decision"] in ("no_match", "no_faces_enrolled"):
            who = next(auto_profiles._next_numbers(ids))
            who = f"{auto_profiles.AUTO_PREFIX}{who:04d}"
            record = enrollment.create_identity(who, f"Profile {int(who[len(auto_profiles.AUTO_PREFIX):])}", key)
            records.append(record)
            lines.append(f"person {slot}: new profile {record['label']} started")
            matched = True                                   # its first capture becomes the anchor
        else:
            return lines                                     # ambiguous or a duplicate: wait for a clearer view
        self._owners[slot] = who
        return lines + self._grow(frame, person, who, records, key, store, parts, matched)

    def _merge(self, source_id, target_id, records, key, store) -> list:
        from biometrics.engine import enrollment
        source = next((r for r in records if r["identity_id"] == source_id), None)
        target = next((r for r in records if r["identity_id"] == target_id), None)
        if source is None or target is None:
            return []
        try:
            merged, moved = enrollment.merge_identities(target, source, key)
        except Exception as exc:                            # noqa: BLE001 - reported, nothing deleted
            return [f"{source.get('label', source_id)} not merged into {target.get('label', target_id)}: {exc}"]
        self._store_for(target_id, store).save(merged)
        store.delete(source_id)
        records[:] = [merged if r["identity_id"] == target_id else r for r in records if r["identity_id"] != source_id]
        return [f"{source.get('label', source_id)} was the same person: merged into "
                f"{target.get('label', target_id)} ({', '.join(moved) or 'nothing new'})"]

    def _store_for(self, who, store):
        main_ids = set(self.main_store.list_identity_ids()) if self.main_store is not None else set()
        return self.main_store if who in main_ids and self.main_store is not None else store

    def _grow(self, frame, person, who, records, key, store, parts, matched=False) -> list:
        """Enrol what was read of a face into profile ``who``, at most every
        GROW_SECONDS: the face and each ticked part its reader could read.
        A part the profile lacks is enrolled; one it has gains a capture
        when it matches that part's first capture (CONTINUITY_MARGIN lower
        when the face is followed but not matched). Every picture taken is
        kept, sealed, on the profile whether or not it improved a template
        (_keep_photo). Saved to the store the profile came from."""
        import os
        import shutil
        import tempfile
        from biometrics.codecs import pgm
        from biometrics.engine import attachments, enrollment, face_finder
        record = next((r for r in records if r["identity_id"] == who), None)
        if record is None or time.monotonic() - self._strengthened.get(who, -1e9) < GROW_SECONDS:
            return []
        self._strengthened[who] = time.monotonic()
        label = record.get("label", who)
        margin = 0.0 if matched else enrollment.CONTINUITY_MARGIN
        gray = face_finder.gray_picture(frame)
        if gray is None:
            return []
        shots = [("face", "face", person["box"])] if "face" in parts else []
        shots += [(r["region"], r["modality"], r["box"]) for r in person.get("regions", [])
                  if r["decision"] != "no_reading" and r["modality"] in parts]
        folder = tempfile.mkdtemp(prefix="brisart-enrol-")
        improved, photos, lines = [], 0, []
        try:
            os.chmod(folder, 0o700)
            for name, modality, box in shots:
                try:
                    w, h, pixels = live_identify.crop(frame["width"], frame["height"], gray, box)
                    path = os.path.join(folder, f"{modality}.pgm")
                    pgm.write_pgm(path, w, h, pixels)
                    with open(path, "rb") as handle:
                        record = self._keep_photo(record, name, handle.read(), key, attachments)
                    photos += 1
                    self._photo_times.append(time.monotonic())
                    if not live_identify.has_modality(record, modality):
                        record = enrollment.enroll_modality(record, modality, [path], key, allow_low_quality=True)
                        improved.append(f"{name} enrolled")
                    else:
                        record, count, _refused = enrollment.add_captures(record, modality, [path], key,
                                                                          allow_low_quality=True, margin=margin)
                        if count:
                            improved.append(name)
                except (enrollment.EnrollmentError, ValueError, OSError) as exc:
                    if name == "face" and not live_identify.has_modality(record, "face"):
                        lines.append(f"{label}: face not enrolled yet -- {exc}")
            if not record.get("templates"):
                # nothing could be enrolled from this face: no empty profile is kept
                records[:] = [r for r in records if r["identity_id"] != who or r.get("templates")]
                return lines
            if photos:
                counts = {}
                for name, modality, _box in shots:
                    try:
                        counts[modality] = enrollment.capture_count(record, modality, key)
                    except Exception:                       # noqa: BLE001 - the count is informational
                        pass
                self._counts[who] = (label, counts)
                self._store_for(who, store).save(record)
                records[:] = [record if r["identity_id"] == who else r for r in records]
                if not any(r["identity_id"] == who for r in records):
                    records.append(record)
                lines.append(f"{label}: {photos} picture(s) saved"
                             + (f"; improved {', '.join(improved)}" if improved else ""))
            return lines
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def _keep_photo(self, record, part, data, key, attachments):
        """Seal one capture's picture onto the profile as
        live-<part>-<n>.pgm, cycling n through PHOTOS_PER_PART so the oldest
        is replaced and a profile cannot grow without limit."""
        counters = self.__dict__.setdefault("_photo_n", {})
        slot = (record["identity_id"], part)
        n = counters.get(slot, sum(1 for f in record.get("attachments", {})
                                   if f.startswith(f"live-{part.replace(' ', '_')}-")))
        counters[slot] = n + 1
        name = f"live-{part.replace(' ', '_')}-{n % PHOTOS_PER_PART + 1:02d}.pgm"
        return attachments.attach_bytes(record, name, data, key)

    def _log(self, text):
        line = time.strftime("%H:%M:%S ") + text
        self.activity.insert("end", line)
        while self.activity.size() > LOG_LINES:
            self.activity.delete(0)
        self.activity.see("end")

    # ------------------------------------------------------------ UI updates
    def _tick(self):
        if self._stop.is_set():
            return
        latest = self._reader.latest
        if self._reader.error:
            self.status.configure(text=f"Camera stopped: {self._reader.error}")
        elif latest is not None and latest[1] != getattr(self, "_drawn_at", None):
            self._drawn_at = latest[1]                      # draw each new frame once
            self._draw(latest[0])
            now = time.monotonic()
            self._shown_times = [t for t in getattr(self, "_shown_times", []) if now - t < 2.0] + [now]
            rate = (len(self._shown_times) - 1) / max(0.001, now - self._shown_times[0])
            self.status.configure(text=f"{latest[0]['width']}x{latest[0]['height']} -- live, about {rate:.0f} fps shown")
            if (not self._identifying
                    and time.monotonic() - self._last_identify >= IDENTIFY_SECONDS):
                self.identify_now()
        self.after(POLL_MS, self._tick)

    def _draw(self, frame):
        from hardware.connectors import contracts
        limit = PREVIEW_WIDTH
        picture = colour_ppm(frame, limit) or preview_ppm(frame["width"], frame["height"],
                                                         contracts.eight_bit(frame), limit)
        w, h, data = picture
        self._scale = frame["width"] / w
        self._photo = tk.PhotoImage(data=data, format="PPM")
        self.canvas.configure(width=w, height=h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self._photo, anchor="nw")
        tracked = self._follow(frame)
        self._paint(overlay.build(self._scene(frame, tracked), self._measure))
        if time.monotonic() - self._table_at >= TABLE_SECONDS:
            self._refresh_tables(frame)

    def _scene(self, frame, tracked) -> dict:
        """Everything on the picture as a gui.widgets.overlay scene: every hand, every face followed and a status chip."""
        scale, locked = self._scale, self._locked or False
        scene = {"width": frame["width"] / scale, "height": frame["height"] / scale, "people": [], "hands": [], "status": None}
        for number, hand in self._hands:
            scene["hands"].append(hand_scene(number, hand, self._hand_results.get(number), locked, scale))
        for track_id, box in tracked:
            person = self._results.get(track_id)
            if person is None and track_id == GRAY_SLOT:
                continue                                    # nothing shown until a face is identified there
            if person is None:
                colour, caption = track_colour(track_id), waiting_caption(track_id, locked)
            else:
                colour, caption = box_style(person)
            scene["people"].append(person_scene(track_id, box, person, colour, caption, self._eyes.get(track_id),
                                                self._marks.get(track_id), self._scan_parts, scale,
                                                (frame["width"], frame["height"])))
        if scene["people"] or scene["hands"]:
            if locked:
                scene["status"] = {"text": blocked_text(locked) + " - nothing is identified", "state": "warn"}
            elif self.save_allowed():
                scene["status"] = {"text": "vault open - saving what is seen", "state": "ok"}
            else:
                scene["status"] = {"text": "no vault open - nothing is saved", "state": "neutral"}
        return scene

    def _measure(self, text, size, bold) -> float:
        """The width in pixels of ``text`` in the window's own font (an estimate where Tk fonts are not available)."""
        try:
            from tkinter import font as tkfont
            key = (size, bool(bold))
            fonts = self.__dict__.setdefault("_fonts", {})
            if key not in fonts:
                fonts[key] = tkfont.Font(family="TkDefaultFont", size=size, weight="bold" if bold else "normal")
            return float(fonts[key].measure(text))
        except Exception:                                   # noqa: BLE001 - no Tk fonts: the estimate will do
            return overlay.estimate_width(text, size, bold)

    def _paint(self, commands):
        """Draw gui.widgets.overlay commands on the canvas."""
        canvas = self.canvas
        for command in commands:
            op = command["op"]
            if op == "line":
                canvas.create_line(command["points"], fill=command["fill"], width=command["width"],
                                   smooth=command.get("smooth", False), capstyle="round", joinstyle="round")
            elif op == "round":
                canvas.create_polygon(_rounded(command["box"], command["radius"]), smooth=True, fill=command["fill"],
                                      outline=command.get("outline") or "")
            elif op == "rect":
                canvas.create_rectangle(*command["box"], fill=command.get("fill") or "", outline=command.get("outline") or "",
                                        width=command.get("width", 1))
            elif op == "oval":
                canvas.create_oval(*command["box"], fill=command.get("fill") or "", outline=command.get("outline") or "",
                                   width=command.get("width", 1))
            elif op == "text":
                canvas.create_text(*command["xy"], text=command["text"], fill=command["fill"], anchor=command["anchor"],
                                   font=("TkDefaultFont", command["size"], "bold" if command["bold"] else "normal"))

    def _search_hands(self, frame, faces):
        """Worker thread: find the hands in a frame. The window takes the answer up in _follow_hands, so the
        search (70 to 100 ms in pure Python) never holds up the picture."""
        from biometrics.engine import hand_finder
        try:
            found = hand_finder.find_hands(frame, faces)
        except Exception:                                   # noqa: BLE001 - a bad frame is no hands
            found = None
        self._hands_found = [] if found is None else found
        self._hands_busy = False

    def _follow_hands(self, frame):
        """Follow the hands while a hand part is ticked under Scan for: take up a finished search, and start
        the next one (HAND_SECONDS apart) with this frame and the faces followed, which are left out."""
        if not any(m in self._scan_parts for m in HAND_PARTS):
            if self._hands:
                from biometrics.engine import hand_finder
                self._hands, self._hand_results, self._hand_tracker = [], {}, hand_finder.HandTracker()
            return
        found, self._hands_found = self._hands_found, None
        if found is not None:
            self._hands = self._hand_tracker.update(found)
            following = {number for number, _hand in self._hands}
            self._hand_results = {n: r for n, r in self._hand_results.items() if n in following}
        now = time.monotonic()
        if not self._hands_busy and now - self._hands_at >= HAND_SECONDS:
            self._hands_busy, self._hands_at = True, now
            threading.Thread(target=self._search_hands, args=(frame, [box for _slot, box in self._tracked]),
                             daemon=True).start()

    def _search_faces(self, frame):
        """Worker thread: find the faces in a frame and what is on each (the eyes, the pupils, brows, nose and lips), so
        the window -- which only tracks and smooths -- is never held up by a search of a few hundred milliseconds."""
        from biometrics.engine import face_finder
        try:
            size = (frame["width"], frame["height"])
            if getattr(self, "_detector_size", None) != size:
                self._face_detector, self._detector_size = face_detector.FaceDetector(), size      # faces of another size are no help
            people = face_finder.as_people(self._face_detector.update(frame))       # a full search now and then, a track in between
            marks = None if people is None else [face_marks(frame, person["eyes"]) for person in people]
        except Exception:                                   # noqa: BLE001 - a bad frame is no faces
            people, marks = [], []
        self._faces_found = (people, marks, (frame["width"], frame["height"]))
        self._faces_busy = False

    def _follow(self, frame) -> list:
        """[(person number, box)] for this frame: every face face_detector finds, numbered by the tracker so a box keeps its
        person as they move. The search runs on a worker thread, at most every FIND_SECONDS; the boxes in between are the
        last ones. Frames with no gray picture use one fixed box."""
        size = (frame["width"], frame["height"])
        if self._tracked_size != size:
            self._tracked_size = size
            self._faces_found = None                        # a search of another picture size is no answer
        taken, self._faces_found = self._faces_found, None
        if taken is not None and taken[2] == size:
            self._apply_faces(frame, *taken[:2])
        now = time.monotonic()
        if not self._faces_busy and now - self._found_at >= FIND_SECONDS:
            self._faces_busy, self._found_at = True, now
            threading.Thread(target=self._search_faces, args=(frame,), daemon=True).start()
        self._follow_hands(frame)
        return self._tracked

    def _apply_faces(self, frame, people, marks):
        """Take up a finished search: number the faces, hold their eyes steady, smooth what was found on them."""
        from biometrics.engine import face_finder, face_landmarks
        if people is None:                                  # no gray picture: try the middle of the picture only
            self._tracked = [(GRAY_SLOT, live_identify.guide_box(frame["width"], frame["height"]))]
        else:
            self._tracked = self._tracker.update([person["box"] for person in people])
        steady = self._steady
        self._steady = {slot: steady.get(slot) or face_finder.SteadyEyes() for slot, _ in self._tracked}
        self._eyes, placed = {}, []
        for slot, box in self._tracked:
            index = None
            if people:
                cx, cy, w = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0]
                near = [(((p["box"][0] + p["box"][2]) / 2 - cx) ** 2 + ((p["box"][1] + p["box"][3]) / 2 - cy) ** 2, i)
                        for i, p in enumerate(people)]
                if near and min(near)[0] ** 0.5 <= w:
                    index = min(near)[1]
            eyes = self._steady[slot].update(people[index]["eyes"] if index is not None else None)
            self._eyes[slot] = eyes
            # face box and part boxes both come from the steady eyes, so they move together
            if eyes:
                box = face_finder.face_from_eyes(eyes, frame["width"], frame["height"])
                self._last_face[slot] = box
                found = marks[index] if index is not None and marks else {}
                before = self._marks.get(slot, {})
                self._marks[slot] = {k: face_landmarks.smooth(before.get(k), v) for k, v in found.items()}
            else:
                self._marks.pop(slot, None)
                box = self._last_face.get(slot) or face_box_limit(box)
            placed.append((slot, box))
        self._tracked = placed
        following = {slot for slot, _ in self._tracked}
        self._results = {slot: p for slot, p in self._results.items() if slot in following}

    def _scene(self, frame, tracked) -> dict:
        """Everything on the picture as a gui.widgets.overlay scene: every hand, every face followed and a status chip."""
        scale, locked = self._scale, self._locked or False
        scene = {"width": frame["width"] / scale, "height": frame["height"] / scale, "people": [], "hands": [], "status": None}
        for number, hand in self._hands:
            scene["hands"].append(hand_scene(number, hand, self._hand_results.get(number), locked, scale))
        for track_id, box in tracked:
            person = self._results.get(track_id)
            if person is None and track_id == GRAY_SLOT:
                continue                                    # nothing shown until a face is identified there
            if person is None:
                colour, caption = track_colour(track_id), waiting_caption(track_id, locked)
            else:
                colour, caption = box_style(person)
            scene["people"].append(person_scene(track_id, box, person, colour, caption, self._eyes.get(track_id),
                                                self._marks.get(track_id), self._scan_parts, scale,
                                                (frame["width"], frame["height"])))
        if scene["people"] or scene["hands"]:
            if locked:
                scene["status"] = {"text": blocked_text(locked) + " - nothing is identified", "state": "warn"}
            elif self.save_allowed():
                scene["status"] = {"text": "vault open - saving what is seen", "state": "ok"}
            else:
                scene["status"] = {"text": "no vault open - nothing is saved", "state": "neutral"}
        return scene

    def _measure(self, text, size, bold) -> float:
        """The width in pixels of ``text`` in the window's own font (an estimate where Tk fonts are not available)."""
        try:
            from tkinter import font as tkfont
            key = (size, bool(bold))
            fonts = self.__dict__.setdefault("_fonts", {})
            if key not in fonts:
                fonts[key] = tkfont.Font(family="TkDefaultFont", size=size, weight="bold" if bold else "normal")
            return float(fonts[key].measure(text))
        except Exception:                                   # noqa: BLE001 - no Tk fonts: the estimate will do
            return overlay.estimate_width(text, size, bold)

    def _paint(self, commands):
        """Draw gui.widgets.overlay commands on the canvas."""
        canvas = self.canvas
        for command in commands:
            op = command["op"]
            if op == "line":
                canvas.create_line(command["points"], fill=command["fill"], width=command["width"],
                                   smooth=command.get("smooth", False), capstyle="round", joinstyle="round")
            elif op == "round":
                canvas.create_polygon(_rounded(command["box"], command["radius"]), smooth=True, fill=command["fill"],
                                      outline=command.get("outline") or "")
            elif op == "rect":
                canvas.create_rectangle(*command["box"], fill=command.get("fill") or "", outline=command.get("outline") or "",
                                        width=command.get("width", 1))
            elif op == "oval":
                canvas.create_oval(*command["box"], fill=command.get("fill") or "", outline=command.get("outline") or "",
                                   width=command.get("width", 1))
            elif op == "text":
                canvas.create_text(*command["xy"], text=command["text"], fill=command["fill"], anchor=command["anchor"],
                                   font=("TkDefaultFont", command["size"], "bold" if command["bold"] else "normal"))

    def _search_hands(self, frame, faces):
        """Worker thread: find the hands in a frame. The window takes the answer up in _follow_hands, so the
        search (70 to 100 ms in pure Python) never holds up the picture."""
        from biometrics.engine import hand_finder
        try:
            found = hand_finder.find_hands(frame, faces)
        except Exception:                                   # noqa: BLE001 - a bad frame is no hands
            found = None
        self._hands_found = [] if found is None else found
        self._hands_busy = False

    def _follow_hands(self, frame):
        """Follow the hands while a hand part is ticked under Scan for: take up a finished search, and start
        the next one (HAND_SECONDS apart) with this frame and the faces followed, which are left out."""
        if not any(m in self._scan_parts for m in HAND_PARTS):
            if self._hands:
                from biometrics.engine import hand_finder
                self._hands, self._hand_results, self._hand_tracker = [], {}, hand_finder.HandTracker()
            return
        found, self._hands_found = self._hands_found, None
        if found is not None:
            self._hands = self._hand_tracker.update(found)
            following = {number for number, _hand in self._hands}
            self._hand_results = {n: r for n, r in self._hand_results.items() if n in following}
        now = time.monotonic()
        if not self._hands_busy and now - self._hands_at >= HAND_SECONDS:
            self._hands_busy, self._hands_at = True, now
            threading.Thread(target=self._search_hands, args=(frame, [box for _slot, box in self._tracked]),
                             daemon=True).start()

    def _follow(self, frame) -> list:
        """[(person number, box)] for this frame: every face face_finder
        finds, numbered by the tracker so a box keeps its person as they
        move. Frames it cannot search (gray, infrared) use three fixed boxes.
        Searched at most every FIND_SECONDS; boxes in between are the last."""
        from biometrics.engine import face_finder
        now = time.monotonic()
        if now - self._found_at >= FIND_SECONDS or not self._tracked_size == (frame["width"], frame["height"]):
            self._found_at, self._tracked_size = now, (frame["width"], frame["height"])
            faces = face_finder.find_faces(frame)
            if faces is None:                               # no colour: try the middle of the picture only
                self._tracked = [(GRAY_SLOT, live_identify.guide_box(frame["width"], frame["height"]))]
            else:
                self._tracked = self._tracker.update(faces)
            steady = getattr(self, "_steady", {})
            self._steady = {slot: steady.get(slot) or face_finder.SteadyEyes() for slot, _ in self._tracked}
            self._eyes, placed = {}, []
            for slot, box in self._tracked:
                eyes = self._steady[slot].update(face_finder.eyes_near(frame, box))
                self._eyes[slot] = eyes
                # face box and part boxes both come from the steady eyes, so they move together
                if eyes:
                    box = face_finder.face_from_eyes(eyes, frame["width"], frame["height"])
                    self._last_face[slot] = box
                    self._find_marks(frame, slot, eyes)
                else:
                    self._marks.pop(slot, None)
                    box = self._last_face.get(slot) or face_box_limit(box)
                placed.append((slot, box))
            self._tracked = placed
            following = {slot for slot, _ in self._tracked}
            self._results = {slot: p for slot, p in self._results.items() if slot in following}
        self._follow_hands(frame)
        return self._tracked

    def identify_now(self):
        latest = self._reader.latest
        if latest is None or self._identifying:
            return
        self._identifying = True
        self._last_identify = time.monotonic()
        can_save = self.save_allowed()
        if not can_save and not self._said_locked:
            self._said_locked = True
            self._log("identifying only: nothing is enrolled or saved until a vault is unlocked on the Vault tab")
        elif can_save and self._said_locked:
            self._said_locked = False
            self._log("vault open: enrolling and saving automatically")
        boxes = list(self._follow(latest[0]))
        hands = [(n, h) for n, h in self._hands if not h.get("held")]
        looks = [(slot, eyes) for slot, eyes in self._eyes.items() if eyes]
        threading.Thread(target=self._identify, args=(latest[0], boxes, list(self._scan_parts), can_save, hands, looks),
                         daemon=True).start()

    def _show_result(self, result):
        self._identifying = False
        self._last_identify = time.monotonic()
        if self._stop.is_set():
            return
        if "error" in result:
            if self._locked != result["error"]:             # said once, not every identification
                self._log(result["error"])
            self._locked = result["error"]
            self._results = {}
            self.decision.configure(text=f"{len(self._tracked)} face(s) found and followed. {result['error']} "
                                         "Names and likelihoods appear once it is unlocked.")
            return
        if self._locked is not None:
            self._log("identifying again")
        self._locked = None
        names = SlotNames()
        following = {slot for slot, _ in self._tracked}
        for person in result["people"]:
            if person["slot"] in following:
                self._results[person["slot"]] = person   # kept on its box until the next identification
        hands_followed = {number for number, _hand in self._hands}
        for entry in result.get("hands", []):
            if entry["hand"] in hands_followed:
                self._hand_results[entry["hand"]] = entry
        for slot, found in result.get("traits", {}).items():
            if slot in following:
                self._trait_results[slot] = found
                if slot in result.get("trait_fits", {}):
                    self._trait_fits[slot] = result["trait_fits"][slot]
        self._trait_results = {k: v for k, v in self._trait_results.items() if k in following}
        self._trait_fits = {k: v for k, v in self._trait_fits.items() if k in following}
        for line in result.get("hand_errors", []):
            if line != getattr(self, "_said_hand_error", None):
                self._said_hand_error = line
                self._log(line)
        if not result["people"] and self._tracked:
            text = (f"{len(self._tracked)} face(s) followed, but none could be read this time -- "
                    "face the camera, come a little closer, or add light.")
        elif not result["people"]:
            text = "No face in view."
        elif len(result["people"]) == 1:
            text = decision_line(result["people"][0])
        else:
            known = sum(1 for p in result["people"] if p["decision"] == "match")
            text = f"{len(result['people'])} people in view: {known} identified."
        looks = [f"person {slot}: {trait_summary(found)}" for slot, found in sorted(result.get("traits", {}).items())
                 if slot in following and trait_summary(found)]
        if looks:
            text += "\n" + "; ".join(looks)
        hands = [entry for entry in result.get("hands", []) if entry["hand"] in hands_followed]
        if hands:
            text += "\n" + "; ".join(hand_style(e["hand"], e, False)[1] for e in hands)
        if result.get("made"):
            text += "\nSaved: " + "; ".join(result["made"])
        self.decision.configure(text=text)
        self.captures.configure(text=self._capture_text())
        for line in result.get("made", []):
            self._log(line)

    def close(self):
        self._stop.set()
        self._reader.stop()
        self.destroy()
