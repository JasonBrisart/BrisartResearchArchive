"""
Brisart Research Archive -- Identity Tools: how each biometric is captured.

Purpose
-------
One capture plan per biometric in biometrics.engine.catalogue: what the
person does, which device reads it, which connector Identity Tools drives,
and what the capture must contain before its reader will accept it. The
plans are what biometrics/capture/acquire.py runs and what the command line
(``record --how``) and the desktop Capture Biometric window show.

Methods:
- picture -- several frames from a camera connector; the sharpest is kept
  as a PGM picture.
- clip -- ``seconds`` of frames from a camera connector at ``fps``, saved as
  a BRVID clip with the camera's own timestamps.
- recording -- one recording from a sample connector (a sensor), checked
  for its columns, length and sample rate, saved as CSV.
- sweep -- a recording over frequency or wavelength rather than time
  (bioimpedance, skin spectrum, saliva).
- sound -- a recording of ``time_s,amplitude`` from the microphone
  connector, saved as a 16-bit WAV.
- on_screen -- recorded by Identity Tools itself from the mouse, keyboard
  or pen on this computer (biometrics/capture/behaviour_recorder.py).
- import -- produced by a lab instrument's own software (DNA profiles);
  the file is imported, not captured.

Public interface:
- PLANS -- modality -> Plan; METHODS; SUFFIX -- method -> file suffix.
- plan(modality) -- one plan.
- how(modality) -- the plan as lines of text (what to do, connector, needs).
- connector_text(modality) -- the suggested connector as one editable line,
  ``name key=value ...``.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.catalogue.
Imported by: biometrics/capture/acquire.py, biometrics/app.py (record),
gui/widgets/record_dialog.py.
Covered by tests: biometrics/tests/test_capture_plans.py.

Settings / parameters
---------------------
- CAMERA -- the default camera connector: a Brisart Stream from the camera
  found on this computer. A near-infrared or thermal camera needs its own
  connector or stream; the plan's spectrum is checked on every frame.
- Plan fields: method, steps (what the person and operator do), connector
  (a built-in connector name and its suggested arguments), spectrum (the
  camera spectrum a picture or clip must have, or None for any), seconds,
  fps, min_rate (Hz), columns (the CSV header written), frames (frames
  tried for a picture), suffix.

Edge cases
----------
- plan() refuses a name that is not in the catalogue.
- Every catalogue entry has exactly one plan; the module refuses to import
  otherwise.

Known limitations
-----------------
- The suggested connector arguments (COM3, 115200 baud) are starting
  points; each lab sets its own port and device settings.
- Durations and rates are what the readers need, not clinical protocols.

Examples
--------
::

    from biometrics.capture import plans
    p = plans.plan("brainwave")
    print(p.method, p.connector, p.seconds)
    for step in p.steps:
        print("-", step)
"""

from collections import namedtuple

from biometrics.engine import catalogue

Plan = namedtuple("Plan", "method steps connector spectrum seconds fps min_rate columns frames suffix")

METHODS = ("picture", "clip", "recording", "sweep", "sound", "on_screen", "import")
SUFFIX = {"picture": ".pgm", "clip": ".brvid", "recording": ".csv", "sweep": ".csv", "sound": ".wav",
          "on_screen": ".csv", "import": ".csv"}
CAMERA = ("brisart-stream", {"source": "auto"})


def _p(method, steps, connector=CAMERA, spectrum=None, seconds=0.0, fps=10.0, min_rate=0.0, columns=None,
       frames=8):
    return Plan(method, tuple(steps), connector, spectrum, seconds, fps, min_rate, columns, frames, SUFFIX[method])


def _sensor(modality, columns, baud=115200, **extra):
    return ("sensor-lines", {"port": "COM3", "baud": baud, "modality": modality, "columns": columns, **extra})


_STILL = "Hold still for a moment while several frames are taken; the sharpest is kept."
PLANS = {
    # Face & head
    "face": _p("picture", ("Face the camera from about an arm's length, face filling most of the frame.",
                           "Even light from the front; no hat or sunglasses.", _STILL)),
    "video": _p("clip", ("Face the camera and move your head slightly, as in a normal conversation.",),
                seconds=5),
    "ear": _p("picture", ("Turn your head 90 degrees so one ear faces the camera; move hair away.", _STILL)),
    "eyebrow_shape": _p("picture", ("Face the camera close up so both brows fill the frame; relax the face.",
                                    _STILL)),
    "face_thermal": _p("picture", ("Stand in front of the thermal camera for a minute first so the face settles.",
                                   "Face the camera with the face filling the frame.", _STILL),
                       spectrum="thermal_infrared"),
    "lip_print": _p("picture", ("Close the lips gently and relax them; bring the close-up camera 5-10 cm away.",
                                "Alternatively press the lips on lipstick-free paper and photograph the print.",
                                _STILL)),
    "tongue_print": _p("picture", ("Put the tongue out and relax it; bring the close-up camera 5-10 cm away.",
                                   _STILL)),
    "dental": _p("picture", ("Smile with the teeth together, or photograph a bite impression on a dark "
                             "background.", _STILL)),
    "lip_motion": _p("clip", ("Face the camera close up so the mouth is in the lower third of the frame.",
                              "Say the same phrase each time, for example your name and today's date."),
                     seconds=6),
    "chewing": _p("clip", ("Face the camera with the whole lower face in view; sit upright.",
                           "Eat a bite of the same kind of food each time (or chew gum) for the whole "
                           "recording; swallowing during it is fine."), seconds=20),
    "marks_and_tattoos": _p("picture", ("Show the mark or tattoo to the camera so it fills the frame, "
                                        "flat and evenly lit.", _STILL)),
    # Eyes
    "iris": _p("picture", ("Bring one eye 15-30 cm from the camera; open the eye wide and look into the lens.",
                           "A near-infrared camera gives the clearest iris; a visible camera works for "
                           "light irises.", _STILL), frames=12),
    "periocular": _p("picture", ("Face the camera so both eyes and brows fill the frame; look into the lens.",
                                 _STILL)),
    "retina": _p("picture", ("Use a retinal (fundus) camera; rest the chin and forehead on its supports.",
                             "Look at the fixation light; the operator focuses and takes the picture."),
                 frames=4),
    "sclera_vein": _p("picture", ("Bring one eye close to a high-resolution camera and look far to the left "
                                  "so the white of the eye shows.", _STILL), frames=12),
    "eye_movement": _p("clip", ("Face the camera close up; keep the head still on a chin rest if there is one.",
                                "Read the same paragraph, or follow the same moving dot, each time."),
                       seconds=20),
    "blink_pattern": _p("clip", ("Face the camera and look at the screen naturally; do not try to blink or "
                                 "hold blinks back.",), seconds=30),
    # Hands & fingers
    "fingerprint": _p("picture", ("Place the finger flat on the reader's glass and press lightly; do not roll.",
                                  "The reader's connector delivers the impression."), frames=3),
    "palmprint": _p("picture", ("Lay the hand palm-up (or palm-down on a scanner), fingers together, "
                                "filling the frame.", _STILL)),
    "hand_geometry": _p("picture", ("Lay the hand flat on a plain background with the fingers spread, camera "
                                    "straight above.", _STILL)),
    "knuckle": _p("picture", ("Bend the finger slightly and show the middle knuckle close to the camera.",
                              _STILL)),
    "nail_bed": _p("picture", ("Rest the fingertip under the macro camera, nail facing up, in even light.",
                               _STILL)),
    "grip_pressure": _p("recording", ("Hold the pressure-sensing handle as you normally would.",
                                      "Squeeze firmly and hold the grip steady until recording stops."),
                        connector=_sensor("grip_pressure", "time_s,s1,s2,s3,s4,s5,s6,s7,s8", rate=100),
                        seconds=10, min_rate=50, columns=None),
    # Feet
    "toe_print": _p("picture", ("Clean and dry the big toe; place it flat on the print scanner's glass.",
                                _STILL), frames=3),
    "footprint": _p("picture", ("Stand on the pressure plate (or place the sole on the flatbed scanner) with "
                                "weight spread evenly.", _STILL), frames=3),
    # Veins & blood flow
    "finger_vein": _p("picture", ("Put the finger in the near-infrared reader's slot, resting it on the guide.",),
                      spectrum="near_infrared", frames=4),
    "palm_vein": _p("picture", ("Hold the palm 5 cm over the near-infrared reader, fingers slightly apart.",),
                    spectrum="near_infrared", frames=4),
    "dorsal_hand_vein": _p("picture", ("Make a loose fist, back of the hand toward the near-infrared camera.",
                                       _STILL), spectrum="near_infrared"),
    "wrist_vein": _p("picture", ("Turn the inner wrist toward the near-infrared camera, hand relaxed.", _STILL),
                     spectrum="near_infrared"),
    "face_blood_flow": _p("clip", ("Sit still facing the camera in bright, even light; do not talk.",
                                   "Breathe normally; the pulse is read from tiny changes in skin brightness."),
                          seconds=30, fps=15),
    "pulse_wave": _p("recording", ("Put the finger in the pulse sensor's clip (or wear the watch snugly).",
                                   "Rest the hand on the table and keep still until recording stops."),
                     connector=_sensor("pulse_wave", "time_s,value", rate=100), seconds=30, min_rate=25,
                     columns=("time_s", "value")),
    # Body
    "gait": _p("clip", ("Walk across the camera's view at a normal pace, side-on, the whole body in frame.",
                        "Walk the same path each time."), seconds=8),
    "body_shape": _p("picture", ("Stand facing the camera against a plain background, arms slightly away from "
                                 "the body, whole body in frame.", _STILL)),
    "posture": _p("picture", ("Stand side-on to the camera against a plain background, relaxed, whole body in "
                              "frame.", _STILL)),
    "skin_texture": _p("picture", ("Hold the same patch of skin (for example the back of the hand) under the "
                                   "macro camera.", _STILL)),
    # Body signals
    "ecg": _p("recording", ("Attach the ECG sensor's electrodes (or hold its two finger pads).",
                            "Sit still and relaxed; do not talk until recording stops."),
              connector=_sensor("ecg", "time_s,ecg_mv", rate=250), seconds=30, min_rate=250,
              columns=("time_s", "ecg_mv")),
    "heart_sound": _p("sound", ("Place the digital stethoscope on the chest, left of the breastbone.",
                                "Sit still and breathe quietly; the stethoscope is used as a microphone."),
                      connector=("microphone", {"modality": "heart_sound", "rate": 4000}), seconds=15,
                      min_rate=2000),
    "brainwave": _p("recording", ("Fit the EEG headset; check every electrode touches the scalp.",
                                  "Sit relaxed with the eyes closed and stay still until recording stops."),
                    connector=("openbci-cyton", {"port": "COM3", "channels": "1-8"}), seconds=60,
                    min_rate=128),
    "bioimpedance": _p("sweep", ("Attach the analyser's electrodes to the same spots each time (for example "
                                 "wrist and ankle).", "Lie still while the analyser sweeps its frequencies."),
                       connector=_sensor("bioimpedance", "frequency_hz,magnitude_ohm,phase_deg", until="end"),
                       columns=("frequency_hz", "magnitude_ohm", "phase_deg")),
    "ear_echo": _p("sound", ("Put the earbud with its microphone snugly in the same ear each time.",
                             "Stay quiet while it plays a short series of clicks and records their echo."),
                   connector=("microphone", {"modality": "ear_echo", "rate": 44100, "click": True}),
                   seconds=1, min_rate=16000),
    # Chemistry
    "dna": _p("import", ("Collect the swab and run it through the lab's genetic analyser.",
                         "Export the STR profile as locus,allele_1,allele_2 and import that file."),
              connector=None, columns=("locus", "allele_1", "allele_2")),
    "saliva": _p("sweep", ("Place the saliva sample in the spectrometer and start its scan.",),
                 connector=_sensor("saliva", "wavenumber_cm1,intensity", until="end"),
                 columns=("wavenumber_cm1", "intensity")),
    "breath": _p("recording", ("Breathe out steadily into the electronic nose's mouthpiece when asked.",
                               "Recording starts on clean air, so wait for the prompt."),
                 connector=_sensor("breath", "time_s,s1,s2,s3,s4,s5,s6,s7,s8", rate=2), seconds=30, min_rate=1),
    "body_odor": _p("recording", ("Hold the electronic nose's hood over the inner wrist or underarm.",
                                  "Keep still until recording stops; no perfume that day."),
                    connector=_sensor("body_odor", "time_s,s1,s2,s3,s4,s5,s6,s7,s8", rate=2), seconds=30,
                    min_rate=1),
    "skin_spectrum": _p("sweep", ("Press the spectrometer's probe gently on the same patch of skin each time.",),
                        connector=_sensor("skin_spectrum", "wavelength_nm,reflectance", until="end"),
                        columns=("wavelength_nm", "reflectance")),
    # Voice & behaviour
    "voice": _p("sound", ("Speak the same phrase each time at a normal volume, 20-30 cm from the microphone.",),
                connector=("microphone", {"modality": "voice", "rate": 16000}), seconds=5, min_rate=8000),
    "signature": _p("on_screen", ("Sign in the box with the pen or mouse, as you normally sign.",),
                    connector=None, columns=("t_ms", "x", "y", "pressure")),
    "keystroke": _p("on_screen", ("Type the shown phrase at your normal speed and press Enter.",),
                    connector=None, columns=("key", "down_ms", "up_ms")),
    "mouse_dynamics": _p("on_screen", ("Click each target as it appears, moving the mouse as you normally would.",),
                         connector=None, seconds=20, columns=("t_ms", "x", "y", "buttons")),
    "touch_dynamics": _p("recording", ("On the touchscreen device, swipe through the same set of screens each "
                                       "time.", "Its logger sends t_ms,x,y,pressure,size rows."),
                         connector=("brisart-stream", {"source": "auto"}), seconds=20,
                         columns=("t_ms", "x", "y", "pressure", "size")),
}

if set(PLANS) != set(catalogue.ENTRIES):
    raise RuntimeError("biometrics.capture.plans and biometrics.engine.catalogue list different biometrics: "
                       f"{sorted(set(PLANS) ^ set(catalogue.ENTRIES))}")


def plan(modality: str) -> Plan:
    """The capture plan for ``modality``."""
    try:
        return PLANS[modality]
    except KeyError:
        raise ValueError(f"no capture plan for {modality!r}.") from None


def connector_text(modality: str) -> str:
    """The plan's connector as one editable line: ``name key=value ...`` ("" when it has none)."""
    p = plan(modality)
    if p.connector is None:
        return ""
    name, args = p.connector
    return " ".join([name] + [f"{k}={v}" for k, v in args.items()])


def how(modality: str) -> list:
    """Lines describing how to capture ``modality``, for the command line and the desktop."""
    p, entry = plan(modality), catalogue.ENTRIES[modality]
    lines = [f"{entry.label} -- reads {entry.reads}; captured with: {entry.device}."]
    lines += [f"  {n}. {step}" for n, step in enumerate(p.steps, 1)]
    if p.connector:
        lines.append("  Connector: " + connector_text(modality))
    else:
        lines.append("  Connector: none -- " + ("recorded in the Capture Biometric window."
                                                 if p.method == "on_screen" else "import the instrument's file."))
    need = []
    if p.spectrum:
        need.append(f"{p.spectrum.replace('_', '-')} camera")
    if p.seconds:
        need.append(f"{p.seconds:g} s")
    if p.method == "clip":
        need.append(f"{p.fps:g} frames a second")
    if p.min_rate:
        need.append(f"at least {p.min_rate:g} samples a second")
    if need:
        lines.append("  Needs: " + ", ".join(need) + f"; saved as {p.suffix}.")
    return lines
