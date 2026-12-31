"""
File: biometrics/features/capture_quality.py

Purpose
-------
Decide whether a capture is good enough to enrol, before a template is made
from it. A blurred, washed-out, clipped, tiny or near-silent capture produces a
poor template, and a poor template causes false rejections for as long as it
is enrolled.

Public interface:
- class CaptureQualityError(ValueError) -- Raised when a file cannot be read
  for assessment.
- assess(modality, path) -- ``{"modality", "checked", "acceptable",
  "problems", "measures"}``.
- assess_image_pixels(modality, width, height, pixels) -- The image checks on
  decoded pixels.
- IMAGE_MODALITIES / AUDIO_MODALITIES / VIDEO_MODALITIES -- Which checks run
  (the experimental picture, sound and clip modalities of 1.51.0 included;
  CSV recordings are checked by their readers, not here)
  for which modality.

Images (fingerprint, iris, face, ear, palmprint, hand geometry, periocular,
finger vein, palm vein, knuckle) are measured for:
- size -- the shorter side, at least MIN_IMAGE_SIDE pixels;
- contrast -- the standard deviation of the grey levels, at least
  MIN_CONTRAST_SD;
- clipping -- the share of pixels at pure black or pure white, at most
  MAX_CLIPPED_SHARE;
- sharpness -- how much detail a further 5 x 5 blur removes (the blur metric
  of Crete-Roffet et al., 2007): close to 1 for a sharp image, lower for an
  already blurred one. The minimum depends on the modality
  (MIN_SHARPNESS); fingerprint, hand geometry and the two vein modalities
  have none, because their genuine images are smooth by nature.

Voice recordings are measured for duration (MIN_AUDIO_SECONDS), loudness (RMS
as a share of full scale, MIN_AUDIO_RMS) and clipping (MAX_AUDIO_CLIPPED).
Video and gait clips are measured for frame count (MIN_VIDEO_FRAMES) and the
contrast of their middle frame. Signature, keystroke, DNA, saliva, breath and
ECG files are not assessed here (``checked`` is False): their extractors already
refuse malformed or too-short recordings.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.image_loader, biometrics.codecs.wave_tools,
  biometrics.codecs.video (decoding)
Standard library: math.
Imported by:
- biometrics/engine/enrollment.py (refuses a capture with problems unless
  told to allow it)
- biometrics/app.py (the ``quality`` command)
Covered by tests: biometrics/tests/test_capture_quality.py.

Settings / parameters
---------------------
- MIN_IMAGE_SIDE = 32, MIN_CONTRAST_SD = 8.0, MAX_CLIPPED_SHARE = 0.25.
- MIN_SHARPNESS -- iris 0.45, face 0.5, ear 0.55, palmprint 0.4, periocular
  0.55. On synthetic captures (6 people x 3 captures) genuine images scored
  at least 0.62 (iris),
  0.83 (face), 0.79 (ear), 0.45 (palmprint) and 0.80 (periocular); the same
  images blurred with a 5 x 5 box scored at most 0.26, 0.28, 0.43, 0.36 and
  0.41.
- MIN_AUDIO_SECONDS = 0.5, MIN_AUDIO_RMS = 0.01, MAX_AUDIO_CLIPPED = 0.01.
- MIN_VIDEO_FRAMES = 4, MIN_VIDEO_CONTRAST_SD = 4.0.

Edge cases
----------
- assess() raises CaptureQualityError when the file cannot be decoded; the
  message carries the decoder's reason.
- An unknown modality name is reported as not checked rather than raising, so
  the engine's own validation produces the error message.
- A completely flat image has contrast 0 and sharpness 0 and fails both.

Known limitations
-----------------
- These are signal checks. They cannot tell whether the image shows the right
  body part, whether it is centred, or whether the person is the claimed one.
- Sharpness thresholds come from synthetic captures; a real camera's noise
  raises the sharpness figure, so a noisy and blurred image can pass.
- Large images are measured in pure Python: about a second per megapixel.

Examples
--------
::

    from biometrics.features import capture_quality
    report = capture_quality.assess("face", "alice_face.pgm")
    if not report["acceptable"]:
        print("; ".join(report["problems"]))
"""

import math

from biometrics.codecs import image_loader, video, wave_tools

IMAGE_MODALITIES = (
    "fingerprint", "iris", "face", "ear", "palmprint", "hand_geometry",
    "periocular", "finger_vein", "palm_vein", "knuckle",
    "toe_print", "footprint", "lip_print", "tongue_print", "nail_bed", "dorsal_hand_vein", "wrist_vein",
    "retina", "sclera_vein", "eyebrow_shape", "face_thermal", "skin_texture", "dental", "marks_and_tattoos",
    "body_shape", "posture",
)
AUDIO_MODALITIES = ("voice", "heart_sound", "ear_echo")
VIDEO_MODALITIES = ("video", "gait", "blink_pattern", "eye_movement", "lip_motion", "face_blood_flow",
                    "chewing")

MIN_IMAGE_SIDE = 32
MIN_CONTRAST_SD = 8.0
MAX_CLIPPED_SHARE = 0.25
MIN_SHARPNESS = {
    "iris": 0.45, "face": 0.5, "ear": 0.55, "palmprint": 0.4, "periocular": 0.55,
}
REBLUR_RADIUS = 2
MIN_AUDIO_SECONDS = 0.5
SHORT_AUDIO_SECONDS = {"ear_echo": 0.05}     # one click's echo is a fraction of a second
MIN_AUDIO_RMS = 0.01
MAX_AUDIO_CLIPPED = 0.01
MIN_VIDEO_FRAMES = 4
MIN_VIDEO_CONTRAST_SD = 4.0


class CaptureQualityError(ValueError):
    """Raised when a capture cannot be decoded for assessment."""


def _report(modality: str, checked: bool, problems: list, measures: dict) -> dict:
    return {"modality": modality, "checked": checked, "acceptable": not problems,
            "problems": problems, "measures": measures}


def _spread(values) -> float:
    n = len(values)
    if not n:
        return 0.0
    mean = sum(values) / n
    return math.sqrt(sum((v - mean) ** 2 for v in values) / n)


def _sharpness(width: int, height: int, pixels: bytes) -> float:
    """Share of neighbour differences that a further box blur removes."""
    r = REBLUR_RADIUS
    sums = [[0] * (width + 1) for _ in range(height + 1)]
    for y in range(height):
        run = 0
        for x in range(width):
            run += pixels[y * width + x]
            sums[y + 1][x + 1] = sums[y][x + 1] + run
    blurred = [0.0] * (width * height)
    for y in range(height):
        y0, y1 = max(0, y - r), min(height, y + r + 1)
        for x in range(width):
            x0, x1 = max(0, x - r), min(width, x + r + 1)
            total = sums[y1][x1] - sums[y0][x1] - sums[y1][x0] + sums[y0][x0]
            blurred[y * width + x] = total / ((y1 - y0) * (x1 - x0))
    original = removed = 0.0
    for y in range(height):
        for x in range(width):
            i = y * width + x
            for j in ((i - 1) if x else None, (i - width) if y else None):
                if j is None:
                    continue
                d_orig = abs(pixels[i] - pixels[j])
                d_blur = abs(blurred[i] - blurred[j])
                original += d_orig
                removed += max(0.0, d_orig - d_blur)
    return removed / original if original else 0.0


def assess_image_pixels(modality: str, width: int, height: int, pixels: bytes) -> dict:
    """Size, contrast, clipping and (where it applies) sharpness of an image."""
    problems = []
    side = min(width, height)
    contrast = _spread(pixels)
    clipped = sum(1 for v in pixels if v == 0 or v == 255) / max(1, len(pixels))
    measures = {"width": width, "height": height, "contrast_sd": round(contrast, 2),
                "clipped_share": round(clipped, 4)}
    if side < MIN_IMAGE_SIDE:
        problems.append(f"the image is {width} x {height}; at least "
                        f"{MIN_IMAGE_SIDE} pixels a side is needed.")
    if contrast < MIN_CONTRAST_SD:
        problems.append(f"contrast is too low (grey-level spread {contrast:.1f}, "
                        f"needs {MIN_CONTRAST_SD:.0f}); check exposure and lighting.")
    if clipped > MAX_CLIPPED_SHARE:
        problems.append(f"{clipped:.0%} of pixels are pure black or white; the "
                        f"capture is over- or under-exposed.")
    floor = MIN_SHARPNESS.get(modality)
    if floor is not None and side >= MIN_IMAGE_SIDE:
        sharpness = _sharpness(width, height, pixels)
        measures["sharpness"] = round(sharpness, 3)
        if sharpness < floor:
            problems.append(f"the image is blurred (sharpness {sharpness:.2f}, "
                            f"needs {floor:.2f}); refocus or hold still.")
    return _report(modality, True, problems, measures)


def _assess_audio(modality: str, path) -> dict:
    try:
        decoded = wave_tools.read_wave(path)
    except (OSError, wave_tools.WaveFormatError) as exc:
        raise CaptureQualityError(f"cannot read {path!r}: {exc}") from exc
    samples = decoded["samples"]
    full_scale = float(2 ** (8 * decoded["sample_width"] - 1))
    seconds = len(samples) / decoded["sample_rate"]
    rms = math.sqrt(sum(s * s for s in samples) / len(samples)) / full_scale if samples else 0.0
    clipped = (sum(1 for s in samples if abs(s) >= full_scale - 1) / len(samples)) if samples else 0.0
    problems = []
    shortest = SHORT_AUDIO_SECONDS.get(modality, MIN_AUDIO_SECONDS)
    if seconds < shortest:
        problems.append(f"the recording is {seconds:.2f} s; at least "
                        f"{shortest} s is needed.")
    if rms < MIN_AUDIO_RMS:
        problems.append(f"the recording is too quiet (RMS {rms:.4f} of full scale, "
                        f"needs {MIN_AUDIO_RMS}).")
    if clipped > MAX_AUDIO_CLIPPED:
        problems.append(f"{clipped:.1%} of samples are clipped; lower the input gain.")
    return _report(modality, True, problems, {
        "seconds": round(seconds, 3), "rms": round(rms, 4), "clipped_share": round(clipped, 4)})


def _assess_video(modality: str, path) -> dict:
    try:
        decoded = video.read_video(path)
    except (OSError, video.VideoFormatError) as exc:
        raise CaptureQualityError(f"cannot read {path!r}: {exc}") from exc
    frames = decoded["frames"]
    problems = []
    contrast = _spread(frames[len(frames) // 2]) if frames else 0.0
    if len(frames) < MIN_VIDEO_FRAMES:
        problems.append(f"the clip has {len(frames)} frames; at least "
                        f"{MIN_VIDEO_FRAMES} are needed.")
    if contrast < MIN_VIDEO_CONTRAST_SD:
        problems.append(f"the clip's contrast is too low (grey-level spread "
                        f"{contrast:.1f}, needs {MIN_VIDEO_CONTRAST_SD:.0f}).")
    return _report(modality, True, problems, {
        "frames": len(frames), "contrast_sd": round(contrast, 2)})


def assess(modality: str, path) -> dict:
    """Assess one capture file for ``modality``."""
    if modality in IMAGE_MODALITIES:
        try:
            loaded = image_loader.load_image(path)
        except (OSError, ValueError) as exc:
            raise CaptureQualityError(f"cannot read {path!r}: {exc}") from exc
        return assess_image_pixels(modality, loaded["width"], loaded["height"], loaded["pixels"])
    if modality in AUDIO_MODALITIES:
        return _assess_audio(modality, path)
    if modality in VIDEO_MODALITIES:
        return _assess_video(modality, path)
    return _report(modality, False, [], {})
