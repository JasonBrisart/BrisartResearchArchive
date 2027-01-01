"""
Brisart Research Archive -- Identity Tools: the biometric catalogue.

Purpose
-------
One list of every biometric Identity Tools reads, with what a person sees for
it: its label, the body area or signal it belongs to (CATEGORIES), the kind
of file it is read from, what it measures, the device that captures it, and
whether it is ESTABLISHED (reader in use since 1.20 or earlier, with
calibrated thresholds) or EXPERIMENTAL (reader added in 1.51.0 or later, thresholds
set from synthetic captures only). The engine registry, identity record,
fusion weights, sample writers, command-line flags, file pickers, quality
checks, folder sorting and both catalogue views (Live View "Scan for" and the
Biometrics enroll and verify dialog) all take their names from here, so a
modality is added in one place.

Communication / relationships
-----------------------------
- Imports nothing, so any module can import it without a cycle.
- biometrics.engine.modalities checks at import that its registry holds
  exactly these ids.
- gui.widgets.catalogue_filter shows ``view()`` with its Show, Area, Sort and
  search controls.

Settings / parameters
---------------------
- CATEGORIES -- Body areas and signals, in display order.
- KINDS -- File kinds: image, sound (WAV), video (BRVID), recording (CSV).
- ENTRIES -- id -> Entry(label, category, kind, reads, device, status, live).
- SHOW_OPTIONS / SORT_OPTIONS -- The choices the catalogue views offer.
- view(show, category, sort, text) -- the ids to show, in order;
  grouped(ids, sort) -- the same ids under their headings.

Edge cases
----------
- ``view()`` with an unknown show, sort or category raises ValueError.
- Search text matches the label, id, what is read and the device, ignoring
  case; empty text matches everything.

Known limitations
-----------------
- ``live`` marks what Live View reads from the camera picture today (face,
  brows & eyelids, iris & pupil, ears, and -- since 1.56.0, from a hand held
  open to the camera -- hand shape and palm print). Everything else is read
  from a file or a device recording.
- EXPERIMENTAL readers have not been measured on real people. They are not
  fit for unlocking anything until a lab has measured their error rates.

Examples
--------
::

    from biometrics.engine import catalogue
    catalogue.view(show="camera")        # ['ear', 'face', 'hand_geometry', 'palmprint', 'periocular', 'iris']
    catalogue.view(category="Feet", sort="name")      # ['footprint', 'toe_print']
    catalogue.view(show="recording", text="pulse")    # ['pulse_wave']
    catalogue.grouped(catalogue.view(sort="kind"), "kind")   # [('Pictures', [...]), ...]
"""

from collections import namedtuple

Entry = namedtuple("Entry", "label category kind reads device status live")

ESTABLISHED = "established"
EXPERIMENTAL = "experimental"

CATEGORIES = (
    "Face & head", "Eyes", "Hands & fingers", "Feet", "Veins & blood flow",
    "Body", "Body signals", "Chemistry", "Voice & behaviour",
)
KINDS = {"image": "Pictures", "sound": "Sound (WAV)", "video": "Video (BRVID)",
         "recording": "Recordings (CSV)"}


def _e(label, category, kind, reads, device, status=EXPERIMENTAL, live=False):
    return Entry(label, category, kind, reads, device, status, live)


_S = ESTABLISHED
ENTRIES = {
    # Face & head
    "face": _e("Face", "Face & head", "image", "the layout and texture of the face", "camera", _S, True),
    "video": _e("Face video", "Face & head", "video", "the face across a short clip", "camera", _S),
    "ear": _e("Ears", "Face & head", "image", "the outer curve and folds of the ear", "camera", _S, True),
    "eyebrow_shape": _e("Eyebrow shape", "Face & head", "image", "the outline and thickness of a brow",
                        "camera"),
    "face_thermal": _e("Face heat map", "Face & head", "image", "heat pattern of the face's blood vessels",
                       "thermal camera"),
    "lip_print": _e("Lip print", "Face & head", "image", "grooves on the lips", "close-up camera or impression"),
    "tongue_print": _e("Tongue print", "Face & head", "image", "surface texture of the tongue",
                       "close-up camera"),
    "dental": _e("Teeth and bite", "Face & head", "image", "shape and position of the teeth",
                 "dental photo or bite scan"),
    "lip_motion": _e("Lip movement", "Face & head", "video", "how the lips move while speaking", "camera"),
    "chewing": _e("Chewing pattern", "Face & head", "video", "how the jaw and mouth move while eating", "camera"),
    "marks_and_tattoos": _e("Scars, marks and tattoos", "Face & head", "image",
                            "position and shape of marks on the skin", "camera"),
    # Eyes
    "iris": _e("Iris & pupil", "Eyes", "image", "the coloured ring of the eye", "camera", _S, True),
    "periocular": _e("Brows & eyelids", "Eyes", "image", "brows, lids, lashes and eye corners", "camera",
                     _S, True),
    "retina": _e("Retina", "Eyes", "image", "blood vessels at the back of the eye", "retinal camera"),
    "sclera_vein": _e("Eye-white veins", "Eyes", "image", "vessels in the white of the eye",
                      "high-resolution eye camera"),
    "eye_movement": _e("Eye movement", "Eyes", "video", "how the eyes jump and settle", "eye tracker or camera"),
    "blink_pattern": _e("Blink pattern", "Eyes", "video", "timing and length of blinks", "camera"),
    # Hands & fingers
    "fingerprint": _e("Fingerprint", "Hands & fingers", "image", "friction ridges of a finger",
                      "fingerprint reader", _S),
    "palmprint": _e("Palm print", "Hands & fingers", "image", "lines and ridges of the palm", "camera or scanner",
                    _S, True),
    "hand_geometry": _e("Hand shape", "Hands & fingers", "image", "finger lengths and widths", "camera", _S, True),
    "knuckle": _e("Knuckles", "Hands & fingers", "image", "creases over a finger's middle knuckle", "camera",
                  _S),
    "nail_bed": _e("Nail bed", "Hands & fingers", "image", "ridges under a fingernail", "macro camera"),
    "grip_pressure": _e("Grip pressure", "Hands & fingers", "recording",
                        "how pressure spreads across a held handle", "pressure-sensing grip"),
    # Feet
    "toe_print": _e("Toe prints", "Feet", "image", "friction ridges of a toe", "print scanner"),
    "footprint": _e("Footprint / sole", "Feet", "image", "ridges and creases of the sole",
                    "pressure plate or flatbed scan"),
    # Veins & blood flow
    "finger_vein": _e("Finger veins", "Veins & blood flow", "image", "veins inside a finger",
                      "near-infrared reader", _S),
    "palm_vein": _e("Palm veins", "Veins & blood flow", "image", "veins under the palm",
                    "near-infrared reader", _S),
    "dorsal_hand_vein": _e("Back-of-hand veins", "Veins & blood flow", "image",
                           "veins on the back of the hand", "near-infrared camera"),
    "wrist_vein": _e("Wrist veins", "Veins & blood flow", "image", "veins on the inner wrist",
                     "near-infrared camera"),
    "face_blood_flow": _e("Face pulse (rPPG)", "Veins & blood flow", "video",
                          "the pulse seen as brightness changes in the skin", "camera"),
    "pulse_wave": _e("Pulse wave (PPG)", "Veins & blood flow", "recording",
                     "the shape of the pulse at a fingertip or wrist", "pulse oximeter or watch"),
    # Body
    "gait": _e("Walk (gait)", "Body", "video", "how a person walks", "camera", _S),
    "body_shape": _e("Body proportions", "Body", "image", "height-relative widths of head, shoulders and hips",
                     "camera (full-body silhouette)"),
    "posture": _e("Posture", "Body", "image", "how a person stands: lean and alignment",
                  "camera (side silhouette)"),
    "skin_texture": _e("Skin texture", "Body", "image", "pores and fine lines of a skin patch", "macro camera"),
    # Body signals
    "ecg": _e("Heartbeat (ECG)", "Body signals", "recording", "the electrical shape of each heartbeat",
              "ECG sensor", _S),
    "heart_sound": _e("Heart sounds", "Body signals", "sound", "the sound of each heartbeat",
                      "digital stethoscope"),
    "brainwave": _e("Brainwaves (EEG)", "Body signals", "recording", "resting brain rhythms", "EEG headset"),
    "bioimpedance": _e("Bioimpedance", "Body signals", "recording", "how the body conducts small currents",
                       "impedance analyser"),
    "ear_echo": _e("Ear-canal echo", "Body signals", "sound", "how a click echoes inside the ear canal",
                   "earbud with microphone"),
    # Chemistry
    "dna": _e("DNA", "Chemistry", "recording", "short tandem repeat profile", "lab STR profile", _S),
    "saliva": _e("Saliva", "Chemistry", "recording", "the spectrum of a saliva sample", "spectrometer", _S),
    "breath": _e("Breath", "Chemistry", "recording", "compounds in exhaled breath", "electronic nose", _S),
    "body_odor": _e("Body odour", "Chemistry", "recording", "compounds given off by the skin", "electronic nose"),
    "skin_spectrum": _e("Skin spectrum", "Chemistry", "recording", "how the skin reflects many wavelengths",
                        "spectrometer"),
    # Voice & behaviour
    "voice": _e("Voice", "Voice & behaviour", "sound", "the sound of the voice", "microphone", _S),
    "signature": _e("Signature", "Voice & behaviour", "recording", "how a signature is written", "pen tablet",
                    _S),
    "keystroke": _e("Typing rhythm", "Voice & behaviour", "recording", "the timing of typed keys", "keyboard",
                    _S),
    "mouse_dynamics": _e("Mouse movement", "Voice & behaviour", "recording",
                         "speed, turns and pauses of mouse use", "any mouse"),
    "touch_dynamics": _e("Touch and swipe", "Voice & behaviour", "recording",
                         "speed, pressure and size of swipes", "touchscreen"),
}

SHOW_OPTIONS = {
    "all": "Everything",
    "camera": "Read from this camera",
    "device": "Needs its own device or file",
    "established": "Established readers",
    "experimental": "Experimental readers",
    "image": "Pictures", "sound": "Sound (WAV)", "video": "Video (BRVID)", "recording": "Recordings (CSV)",
}
SORT_OPTIONS = {"category": "By body area", "name": "By name (A-Z)", "kind": "By file kind",
                "status": "Established first"}


def ids() -> list:
    """Every modality id, sorted."""
    return sorted(ENTRIES)


def label(modality: str) -> str:
    entry = ENTRIES.get(modality)
    return entry.label if entry else modality.replace("_", " ").capitalize()


def with_kind(kind: str) -> list:
    """Ids read from files of ``kind``, sorted."""
    return sorted(m for m, e in ENTRIES.items() if e.kind == kind)


def experimental() -> list:
    return sorted(m for m, e in ENTRIES.items() if e.status == EXPERIMENTAL)


def _shown(entry: Entry, show: str) -> bool:
    if show == "all":
        return True
    if show == "camera":
        return entry.live
    if show == "device":
        return not entry.live
    if show in (ESTABLISHED, EXPERIMENTAL):
        return entry.status == show
    return entry.kind == show


def view(show: str = "all", category: str = "", sort: str = "category", text: str = "") -> list:
    """Ids matching ``show`` (a SHOW_OPTIONS key), ``category`` ("" for any)
    and search ``text``, in ``sort`` order (a SORT_OPTIONS key)."""
    if show not in SHOW_OPTIONS:
        raise ValueError(f"unknown show option {show!r}; expected one of {sorted(SHOW_OPTIONS)}.")
    if sort not in SORT_OPTIONS:
        raise ValueError(f"unknown sort option {sort!r}; expected one of {sorted(SORT_OPTIONS)}.")
    if category and category not in CATEGORIES:
        raise ValueError(f"unknown area {category!r}; expected one of {list(CATEGORIES)}.")
    needle = text.strip().lower()
    chosen = [m for m, e in ENTRIES.items()
              if _shown(e, show) and (not category or e.category == category)
              and (not needle or any(needle in s.lower() for s in (m, e.label, e.reads, e.device)))]
    kinds = list(KINDS)
    keys = {
        "category": lambda m: (CATEGORIES.index(ENTRIES[m].category), ENTRIES[m].label.lower()),
        "name": lambda m: ENTRIES[m].label.lower(),
        "kind": lambda m: (kinds.index(ENTRIES[m].kind), ENTRIES[m].label.lower()),
        "status": lambda m: (ENTRIES[m].status != ESTABLISHED, ENTRIES[m].label.lower()),
    }
    return sorted(chosen, key=keys[sort])


def group_of(modality: str, sort: str) -> str:
    """Heading a modality sits under in ``sort`` order ("" for name order)."""
    entry = ENTRIES[modality]
    if sort == "category":
        return entry.category
    if sort == "kind":
        return KINDS[entry.kind]
    if sort == "status":
        return "Established" if entry.status == ESTABLISHED else "Experimental (synthetic-only thresholds)"
    return ""


def grouped(modalities: list, sort: str) -> list:
    """[(heading, [ids])] for ids already in ``sort`` order; one group with
    heading "" when sorting by name."""
    groups = []
    for modality in modalities:
        heading = group_of(modality, sort)
        if not groups or groups[-1][0] != heading:
            groups.append((heading, []))
        groups[-1][1].append(modality)
    return groups
