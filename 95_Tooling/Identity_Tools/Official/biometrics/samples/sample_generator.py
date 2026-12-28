"""
File: biometrics/samples/sample_generator.py

Purpose
-------
Synthetic sample generation for testing and demos.

Public interface:
- class SampleGeneratorError(ValueError) -- Raised on invalid sample generation
  parameters.
- generate_fingerprint_image(seed, size=DEFAULT_IMAGE_SIZE) -- Generate a
  synthetic grayscale "fingerprint-like" ridge pattern as PGM bytes.
- generate_voice_sample(seed, sample_rate=DEFAULT_SAMPLE_RATE,
  duration_seconds=DEFAULT_AUDIO_SECONDS) -- Generate a synthetic "voice-like"
  waveform as raw samples.
- write_voice_sample(path, seed, sample_rate=DEFAULT_SAMPLE_RATE) -- Generate
  and write a synthetic voice sample as a WAV file.
- generate_video_frames(seed, width=DEFAULT_IMAGE_SIZE,
  height=DEFAULT_IMAGE_SIZE, frame_count=DEFAULT_VIDEO_FRAME_COUNT) -- Generate
  a sequence of synthetic grayscale frames with seed-driven motion.
- write_video_sample(path, seed, width=DEFAULT_IMAGE_SIZE,
  height=DEFAULT_IMAGE_SIZE, frame_count=DEFAULT_VIDEO_FRAME_COUNT,
  frame_rate=DEFAULT_VIDEO_FRAME_RATE) -- Generate and write a synthetic video
  sample as a BRVID file.
- write_fingerprint_sample(path, seed, size=DEFAULT_IMAGE_SIZE) -- Generate and
  write a synthetic fingerprint-like image as a PGM file.
- generate_iris_pixels(seed, rotation_degrees=0.0, offset=(0, 0),
  pupil_scale=1.0, eyelid=0.0) / generate_iris_image(seed, **conditions) /
  write_iris_sample(path, seed) -- A synthetic eye (pixels dict, PGM bytes,
  PGM file). The keyword conditions turn, move, dilate and cover the eye the
  way a second capture of one person would differ.
- generate_face_pixels(seed, offset=(0, 0), light=0.0) /
  generate_face_image(seed, **conditions) / write_face_sample(path, seed) --
  A synthetic front-facing face crop, likewise.
- SAMPLE_FILES / write_samples(output_dir, seed, modalities=None) -- File
  suffix and writer per modality, and one call that writes
  ``<seed>_<modality><suffix>`` for each requested modality (all seventeen by
  default); used by the CLI's make-samples and the desktop's Make Samples.
- write_iris_capture(path, seed, capture=0) / write_face_capture(path, seed,
  capture=0) -- Repeat captures of an eye or face, varied the way a second
  sitting would be (capture 0 is the plain sample).
- CAPTURE_FILES -- File suffix and writer(path, seed, capture) for the
  fourteen modalities whose generators make varied repeat captures; used by
  biometrics/engine/benchmark.py.
  The 1.12.0 and 1.13.0 modalities' writers live in body_samples.py (ear,
  palmprint, hand_geometry, gait, periocular, finger_vein, palm_vein) and
  record_samples.py (signature, keystroke, dna, saliva, breath); this module
  only lists them.

Design notes:

Real biometric captures require real hardware (a microphone, a fingerprint
scanner, a camera). To exercise enrollment and verification without any of
that, this module deterministically generates PGM images, WAV audio, and BRVID
video from a seed string -- the same seed always produces the same sample, and
two different seeds produce visibly/audibly different samples, which is exactly
what the test suite and the CLI's "make-samples" command need: reproducible
positive and negative test fixtures with zero external dependencies (no camera,
no microphone, no image/audio library).

None of this is meant to resemble a real fingerprint, voice, eye, or face. It
is patterned synthetic data sized and shaped like the real thing, sufficient to
drive the feature extractors end-to-end. The eye has a dark pupil, an iris
ring with seed-placed crypts and streaks defined in ring coordinates, and a
bright sclera; the face has an oval, eyebrows, eyes, a nose and a mouth whose
sizes and positions come from the seed.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm (biometrics/codecs/pgm.py)
- biometrics.codecs.video (biometrics/codecs/video.py)
- biometrics.codecs.wave_tools (biometrics/codecs/wave_tools.py)
- biometrics.samples.body_samples / record_samples (writers for the 1.12.0
  and 1.13.0 modalities)
Standard library: math, pathlib, random.
Imported by:
- biometrics/app.py
- gui/tabs/tab_biometrics.py
Covered by tests: biometrics/tests/test_enrollment_overwrite.py,
biometrics/tests/test_liveness.py, biometrics/tests/test_multimodal_flow.py,
biometrics/tests/test_sealed_biometrics_flow.py,
biometrics/tests/test_video_support.py, biometrics/tests/test_iris_features.py,
biometrics/tests/test_face_features.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- DEFAULT_IMAGE_SIZE = 128
- DEFAULT_SAMPLE_RATE = 8000
- DEFAULT_AUDIO_SECONDS = 2
- DEFAULT_VIDEO_FRAME_COUNT = 10
- DEFAULT_VIDEO_FRAME_RATE = 5
- IRIS_WIDTH = 160 / IRIS_HEIGHT = 120 -- Size of a generated eye image.
- FACE_SIZE = 128 -- Side of a generated face crop.

Edge cases
----------
- _seed_to_int() raises SampleGeneratorError: "seed must be a non-empty
  string."; write_samples() checks the seed this way before writing
  anything, for every modality.
- write_samples() raises SampleGeneratorError: "no sample generator for
  {...}." for an unknown modality, before writing anything.
- generate_fingerprint_image() raises SampleGeneratorError: "size must be at
  least 8."
- generate_voice_sample() raises SampleGeneratorError: "sample_rate must be
  positive."
- generate_voice_sample() raises SampleGeneratorError: "duration_seconds must
  be positive."
- generate_video_frames() raises SampleGeneratorError: "width and height must
  be at least 8."
- generate_video_frames() raises SampleGeneratorError: "frame_count must be at
  least 1."

Known limitations
-----------------
- Tracked in docs/KNOWN_ISSUES.md: KI-001: Video liveness threshold is
  uncalibrated against real camera hardware

Examples
--------
Call shapes only, not a runnable script: seed, path stand for values the caller
supplies.

::

    from biometrics.samples.sample_generator import (
        generate_fingerprint_image,
        generate_voice_sample,
        write_voice_sample,
    )
    generate_fingerprint_image(seed)
    generate_voice_sample(seed)
    write_voice_sample(path, seed)
"""

import math
import random
from pathlib import Path

from biometrics.codecs import pgm, video, wave_tools
from biometrics.samples import body_samples, record_samples

DEFAULT_IMAGE_SIZE = 128
DEFAULT_SAMPLE_RATE = 8000
DEFAULT_AUDIO_SECONDS = 2
DEFAULT_VIDEO_FRAME_COUNT = 10
DEFAULT_VIDEO_FRAME_RATE = 5
IRIS_WIDTH = 160
IRIS_HEIGHT = 120
FACE_SIZE = 128


class SampleGeneratorError(ValueError):
    """Raised on invalid sample generation parameters."""


def _seed_to_int(seed: str) -> int:
    """Turn an arbitrary seed string into a deterministic integer.

    Uses only ``struct``/built-in arithmetic (no hashlib requirement here,
    though hashlib would also be standard-library-only): a simple polynomial
    rolling accumulator is sufficient since this only needs to be
    deterministic and seed-sensitive, not cryptographically strong.
    """
    if not isinstance(seed, str) or not seed:
        raise SampleGeneratorError("seed must be a non-empty string.")
    accumulator = 0
    for character in seed:
        accumulator = (accumulator * 131 + ord(character)) & 0xFFFFFFFF
    return accumulator


def generate_fingerprint_image(seed: str, size: int = DEFAULT_IMAGE_SIZE) -> bytes:
    """Generate a synthetic grayscale "fingerprint-like" ridge pattern as PGM bytes.

    Produces concentric sinusoidal ridges whose frequency and phase are
    derived from the seed, which gives each seed a visually and numerically
    distinct ridge-orientation field -- the property
    ``fingerprint_features.py`` actually measures.
    """
    if size < 8:
        raise SampleGeneratorError("size must be at least 8.")
    seed_value = _seed_to_int(seed)
    frequency = 0.15 + (seed_value % 50) / 200.0
    phase = (seed_value % 628) / 100.0
    center = size / 2.0
    pixels = bytearray(size * size)
    for row in range(size):
        for col in range(size):
            distance = math.hypot(col - center, row - center)
            angle = math.atan2(row - center, col - center)
            value = math.sin(distance * frequency + angle * 2 + phase)
            pixels[row * size + col] = int((value + 1.0) * 127.5)
    return pgm.encode(size, size, bytes(pixels))


def generate_voice_sample(
    seed: str,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    duration_seconds: float = DEFAULT_AUDIO_SECONDS,
) -> dict:
    """Generate a synthetic "voice-like" waveform as raw samples.

    Returns ``{"sample_rate", "samples"}`` ready for
    ``biometrics.codecs.wave_tools.write_wave``. The waveform is a sum of a
    few harmonics whose base frequency and amplitude envelope are derived
    from the seed, giving each seed a distinct pitch and spectral profile
    for ``voice_features.py`` to measure. The tone fades in over the first
    50 ms and is then held at full level for the whole duration.
    """
    if sample_rate <= 0:
        raise SampleGeneratorError("sample_rate must be positive.")
    if duration_seconds <= 0:
        raise SampleGeneratorError("duration_seconds must be positive.")
    seed_value = _seed_to_int(seed)
    base_frequency = 80.0 + (seed_value % 120)
    sample_count = int(sample_rate * duration_seconds)
    samples = []
    for index in range(sample_count):
        time = index / sample_rate
        envelope = 0.5 * (1.0 - math.cos(math.pi * min(time / 0.05, 1.0)))
        value = (
            math.sin(2 * math.pi * base_frequency * time)
            + 0.5 * math.sin(2 * math.pi * base_frequency * 2 * time)
            + 0.25 * math.sin(2 * math.pi * base_frequency * 3 * time)
        )
        samples.append(int(value * envelope * 8000))
    return {"sample_rate": sample_rate, "samples": samples}


def write_voice_sample(path, seed: str, sample_rate: int = DEFAULT_SAMPLE_RATE) -> None:
    """Generate and write a synthetic voice sample as a WAV file."""
    generated = generate_voice_sample(seed, sample_rate)
    wave_tools.write_wave(path, generated["sample_rate"], generated["samples"])


def generate_video_frames(
    seed: str,
    width: int = DEFAULT_IMAGE_SIZE,
    height: int = DEFAULT_IMAGE_SIZE,
    frame_count: int = DEFAULT_VIDEO_FRAME_COUNT,
) -> list:
    """Generate a sequence of synthetic grayscale frames with seed-driven motion.

    Each frame is a moving sinusoidal pattern; the direction and speed of
    motion are derived from the seed, giving ``video_features.py``'s
    motion-energy summary something seed-distinct to measure across frames.
    """
    if width < 8 or height < 8:
        raise SampleGeneratorError("width and height must be at least 8.")
    if frame_count < 1:
        raise SampleGeneratorError("frame_count must be at least 1.")
    seed_value = _seed_to_int(seed)
    frequency = 0.1 + (seed_value % 40) / 200.0
    drift_x = ((seed_value % 7) - 3) * 0.6
    drift_y = ((seed_value % 5) - 2) * 0.6
    frames = []
    for frame_index in range(frame_count):
        pixels = bytearray(width * height)
        offset_x = frame_index * drift_x
        offset_y = frame_index * drift_y
        for row in range(height):
            for col in range(width):
                value = math.sin((col + offset_x) * frequency) * math.cos(
                    (row + offset_y) * frequency
                )
                pixels[row * width + col] = int((value + 1.0) * 127.5)
        frames.append(bytes(pixels))
    return frames


def write_video_sample(
    path,
    seed: str,
    width: int = DEFAULT_IMAGE_SIZE,
    height: int = DEFAULT_IMAGE_SIZE,
    frame_count: int = DEFAULT_VIDEO_FRAME_COUNT,
    frame_rate: int = DEFAULT_VIDEO_FRAME_RATE,
) -> None:
    """Generate and write a synthetic video sample as a BRVID file."""
    frames = generate_video_frames(seed, width, height, frame_count)
    video.write_video(path, width, height, frame_rate, frames)


def write_fingerprint_sample(path, seed: str, size: int = DEFAULT_IMAGE_SIZE) -> None:
    """Generate and write a synthetic fingerprint-like image as a PGM file."""
    encoded = generate_fingerprint_image(seed, size)
    with open(path, "wb") as handle:
        handle.write(encoded)


# ---------------------------------------------------------------- iris
def _iris_model(seed: str) -> dict:
    """Seed-derived iris size, pupil ratio, base tone and texture features.

    The texture is 70 crypt-like blobs and 5 radial streak patterns placed in
    ring coordinates; together they give each seed its own iris code.
    """
    rng = random.Random(_seed_to_int(seed) ^ 0x1215)
    blobs = [(rng.uniform(-38, 38), rng.uniform(0.05, 0.95), rng.uniform(0, 2 * math.pi),
              rng.uniform(0.05, 0.12), rng.uniform(0.04, 0.14)) for _ in range(70)]
    streaks = [(rng.uniform(5, 12), rng.randint(6, 30), rng.uniform(0, 2 * math.pi),
                rng.uniform(0.2, 0.9)) for _ in range(5)]
    return {"iris_radius": rng.uniform(40, 48), "pupil_ratio": rng.uniform(0.3, 0.42),
            "base": rng.uniform(95, 125), "blobs": blobs, "streaks": streaks}


def _wrap_angle(delta: float) -> float:
    return (delta + math.pi) % (2 * math.pi) - math.pi


def generate_iris_pixels(seed: str, rotation_degrees: float = 0.0, offset: tuple = (0, 0),
                         pupil_scale: float = 1.0, eyelid: float = 0.0) -> dict:
    """Render a synthetic eye as ``{"width", "height", "pixels"}`` (grayscale).

    The iris texture is defined in ring coordinates (fraction of the way from
    pupil to iris edge, and angle), so ``pupil_scale`` dilates or constricts
    the pupil without moving the texture, as in a real eye. ``rotation_degrees``
    turns the eye (head tilt), ``offset`` moves it in the frame, and
    ``eyelid`` (0 to 1) lowers an upper eyelid over the iris.
    """
    if not isinstance(pupil_scale, (int, float)) or not 0.3 <= pupil_scale <= 2.0:
        raise SampleGeneratorError("pupil_scale must be between 0.3 and 2.0.")
    if not isinstance(eyelid, (int, float)) or not 0.0 <= eyelid <= 1.0:
        raise SampleGeneratorError("eyelid must be between 0 and 1.")
    m = _iris_model(seed)
    w, h = IRIS_WIDTH, IRIS_HEIGHT
    cx, cy = w / 2.0 + offset[0], h / 2.0 + offset[1]
    R = m["iris_radius"]
    rp = R * min(0.7, m["pupil_ratio"] * pupil_scale)
    rot = math.radians(rotation_degrees)
    lid = cy - R * (1.0 - 1.4 * eyelid)
    out = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d < rp:
                v = 18.0
            elif d < R:
                rho = (d - rp) / (R - rp)
                th = math.atan2(dy, dx) - rot
                v = m["base"]
                for amp, r0, t0, sr, st in m["blobs"]:
                    dt = _wrap_angle(th - t0)
                    v += amp * math.exp(-((rho - r0) ** 2) / (2 * sr * sr) - dt * dt / (2 * st * st))
                for amp, k, ph, r0 in m["streaks"]:
                    v += amp * math.cos(k * th + ph) * math.exp(-((rho - r0) ** 2) / 0.08)
                v *= 0.85 + 0.15 * rho
            else:
                v = 205.0 - 0.15 * (d - R)
            if eyelid > 0 and y < lid + 0.002 * (x - cx) ** 2:
                v = 150.0
            out[y * w + x] = max(0, min(255, int(v)))
    return {"width": w, "height": h, "pixels": bytes(out)}


def generate_iris_image(seed: str, **conditions) -> bytes:
    """Generate a synthetic eye image as PGM bytes (see generate_iris_pixels)."""
    image = generate_iris_pixels(seed, **conditions)
    return pgm.encode(image["width"], image["height"], image["pixels"])


def write_iris_sample(path, seed: str) -> None:
    """Generate and write a synthetic eye image as a PGM file."""
    with open(path, "wb") as handle:
        handle.write(generate_iris_image(seed))


# ---------------------------------------------------------------- face
def _face_model(seed: str) -> dict:
    """Seed-derived geometry of the eyebrows, eyes, nose and mouth, and skin tone.

    Values are fractions of the crop side (skin is a gray level).
    """
    rng = random.Random(_seed_to_int(seed) ^ 0xFACE)
    return {k: rng.uniform(*r) for k, r in {
        "eye_y": (0.37, 0.43), "eye_dx": (0.15, 0.21), "eye_w": (0.07, 0.11), "eye_h": (0.025, 0.045),
        "brow_y": (0.25, 0.31), "brow_w": (0.10, 0.15), "brow_t": (0.012, 0.03), "brow_tilt": (-0.04, 0.04),
        "nose_len": (0.12, 0.22), "nose_w": (0.05, 0.09), "mouth_y": (0.74, 0.80), "mouth_w": (0.12, 0.2),
        "mouth_curve": (-0.03, 0.03), "mouth_t": (0.012, 0.028), "face_rx": (0.36, 0.44), "skin": (140, 190),
        "pupil": (0.012, 0.022)}.items()}


def generate_face_pixels(seed: str, offset: tuple = (0, 0), light: float = 0.0) -> dict:
    """Render a synthetic front-facing face crop as ``{"width", "height", "pixels"}``.

    The seed sets the size and placement of the eyebrows, eyes, nose and
    mouth and the skin tone. ``offset`` moves the face in the frame and
    ``light`` (-1 to 1) lights one side more than the other.
    """
    if not isinstance(light, (int, float)) or not -1.0 <= light <= 1.0:
        raise SampleGeneratorError("light must be between -1 and 1.")
    m = _face_model(seed)
    S = FACE_SIZE
    out = bytearray(S * S)
    for y in range(S):
        for x in range(S):
            u, v = (x - offset[0]) / S, (y - offset[1]) / S
            val = 50.0
            if ((u - 0.5) / m["face_rx"]) ** 2 + ((v - 0.54) / 0.46) ** 2 <= 1:
                val = m["skin"] * (1 + light * (u - 0.5))
                for side in (-1, 1):
                    ex = 0.5 + side * m["eye_dx"]
                    e = ((u - ex) / m["eye_w"]) ** 2 + ((v - m["eye_y"]) / m["eye_h"]) ** 2
                    if e <= 1:
                        val = 235.0
                        if math.hypot(u - ex, v - m["eye_y"]) < m["pupil"] * 1.8:
                            val = 40.0
                    by = m["brow_y"] + side * m["brow_tilt"] * (u - ex) / m["brow_w"]
                    if abs(u - ex) <= m["brow_w"] and abs(v - by) <= m["brow_t"]:
                        val = 60.0
                if abs(u - 0.5) < m["nose_w"] * 0.35 and m["eye_y"] + 0.04 < v < m["eye_y"] + 0.04 + m["nose_len"]:
                    val *= 0.85
                ny = m["eye_y"] + 0.04 + m["nose_len"]
                for side in (-1, 1):
                    if math.hypot(u - (0.5 + side * m["nose_w"] * 0.6), v - ny) < 0.018:
                        val = 55.0
                mx = (u - 0.5) / m["mouth_w"]
                if abs(mx) <= 1:
                    my = m["mouth_y"] + m["mouth_curve"] * (1 - mx * mx)
                    if abs(v - my) <= m["mouth_t"]:
                        val = 75.0
            out[y * S + x] = max(0, min(255, int(val)))
    return {"width": S, "height": S, "pixels": bytes(out)}


def generate_face_image(seed: str, **conditions) -> bytes:
    """Generate a synthetic face crop as PGM bytes (see generate_face_pixels)."""
    image = generate_face_pixels(seed, **conditions)
    return pgm.encode(image["width"], image["height"], image["pixels"])


def write_face_sample(path, seed: str) -> None:
    """Generate and write a synthetic face crop as a PGM file."""
    with open(path, "wb") as handle:
        handle.write(generate_face_image(seed))


# File suffix and writer for each modality, used by write_samples().
SAMPLE_FILES = {
    "voice": (".wav", write_voice_sample),
    "fingerprint": (".pgm", write_fingerprint_sample),
    "video": (".brvid", write_video_sample),
    "iris": (".pgm", write_iris_sample),
    "face": (".pgm", write_face_sample),
    "ear": (".pgm", body_samples.write_ear_sample),
    "palmprint": (".pgm", body_samples.write_palm_sample),
    "hand_geometry": (".pgm", body_samples.write_hand_sample),
    "gait": (".brvid", body_samples.write_gait_sample),
    "signature": (".csv", record_samples.write_signature_sample),
    "keystroke": (".csv", record_samples.write_keystroke_sample),
    "dna": (".csv", record_samples.write_dna_sample),
    "saliva": (".csv", record_samples.write_saliva_sample),
    "breath": (".csv", record_samples.write_breath_sample),
    "periocular": (".pgm", body_samples.write_periocular_sample),
    "finger_vein": (".pgm", body_samples.write_finger_vein_sample),
    "palm_vein": (".pgm", body_samples.write_palm_vein_sample),
}


# ---------------------------------------------------------------- repeat captures
def _capture_conditions(seed: str, salt: str, capture: int) -> random.Random:
    return random.Random(f"{seed}|{salt}|capture|{int(capture)}")


def write_iris_capture(path, seed: str, capture: int = 0) -> None:
    """Write capture number ``capture`` of an eye: capture 0 is the plain image,
    later ones turn the head up to 8 degrees, shift the eye up to 3 pixels and
    dilate or constrict the pupil by up to 10%."""
    conditions = {}
    if capture:
        rng = _capture_conditions(seed, "iris", capture)
        conditions = {"rotation_degrees": rng.uniform(-8.0, 8.0),
                      "offset": (rng.randint(-3, 3), rng.randint(-3, 3)),
                      "pupil_scale": rng.uniform(0.9, 1.1)}
    with open(path, "wb") as handle:
        handle.write(generate_iris_image(seed, **conditions))


def write_face_capture(path, seed: str, capture: int = 0) -> None:
    """Write capture number ``capture`` of a face: later captures shift the face
    up to 3 pixels and light one side by up to 30%."""
    conditions = {}
    if capture:
        rng = _capture_conditions(seed, "face", capture)
        conditions = {"offset": (rng.randint(-3, 3), rng.randint(-3, 3)),
                      "light": rng.uniform(-0.3, 0.3)}
    with open(path, "wb") as handle:
        handle.write(generate_face_image(seed, **conditions))


# File suffix and writer(path, seed, capture) for every modality whose
# generator can make repeat captures that differ like real ones; used by
# biometrics/engine/benchmark.py. Voice, fingerprint and video generators make
# the same sample every time, so they are not here.
CAPTURE_FILES = {
    "iris": (".pgm", write_iris_capture),
    "face": (".pgm", write_face_capture),
    "ear": (".pgm", body_samples.write_ear_sample),
    "palmprint": (".pgm", body_samples.write_palm_sample),
    "hand_geometry": (".pgm", body_samples.write_hand_sample),
    "gait": (".brvid", body_samples.write_gait_sample),
    "signature": (".csv", record_samples.write_signature_sample),
    "keystroke": (".csv", record_samples.write_keystroke_sample),
    "dna": (".csv", record_samples.write_dna_sample),
    "saliva": (".csv", record_samples.write_saliva_sample),
    "breath": (".csv", record_samples.write_breath_sample),
    "periocular": (".pgm", body_samples.write_periocular_sample),
    "finger_vein": (".pgm", body_samples.write_finger_vein_sample),
    "palm_vein": (".pgm", body_samples.write_palm_vein_sample),
}


def write_samples(output_dir, seed: str, modalities=None) -> list:
    """Write one sample per modality as ``<seed>_<modality><suffix>``; return the paths.

    ``modalities`` defaults to every modality in SAMPLE_FILES.
    """
    _seed_to_int(seed)  # one seed check for every generator
    chosen = list(SAMPLE_FILES) if modalities is None else list(modalities)
    unknown = [name for name in chosen if name not in SAMPLE_FILES]
    if unknown:
        raise SampleGeneratorError(f"no sample generator for {unknown}.")
    written = []
    for name in chosen:
        suffix, writer = SAMPLE_FILES[name]
        path = Path(output_dir) / f"{seed}_{name}{suffix}"
        writer(path, seed)
        written.append(path)
    return written
