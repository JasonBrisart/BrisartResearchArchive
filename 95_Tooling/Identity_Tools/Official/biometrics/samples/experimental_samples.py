"""
Brisart Research Archive -- Identity Tools: synthetic captures for the experimental modalities.

Purpose
-------
Deterministic synthetic captures, in the formats their readers take, for the
thirty-one EXPERIMENTAL modalities (thirty added in 1.51.0, chewing in
1.52.0), so each can be tried, tested and calibrated without the device that would capture it. As in
body_samples and record_samples, the seed is the person and ``capture`` > 0
is a re-capture of the same person with realistic differences (framing,
light, noise, a slightly different pulse or pace).

Communication / relationships
-----------------------------
- Writes pictures with biometrics.codecs.pgm, clips with
  biometrics.codecs.video, sound with biometrics.codecs.wave_tools, and
  body-odour recordings with record_samples.write_breath_sample (the same
  electronic-nose format, from a different seed).
- WRITERS maps each modality to (suffix, writer(path, seed, capture=0));
  biometrics.samples.sample_generator adds them to SAMPLE_FILES and CAPTURE_FILES.

Settings / parameters
---------------------
- TEXTURE_STYLE -- modality -> (components, smallest and largest stripe
  frequency in cycles per pixel); a frequency of 0 makes a smooth blob (heat
  maps, marks).
- IMAGE_SIDE = 96; CLIP = 32 x 24 pixels at 10 frames a second for 20 s.

Edge cases
----------
- ``capture`` must be a non-negative integer; anything else raises
  ValueError.

Known limitations
-----------------
- These are drawn patterns, not models of real anatomy or physiology; they
  show that a reader keeps synthetic people apart, not that it will keep
  real people apart.

Examples
--------
::

    from biometrics.samples import experimental_samples
    suffix, write = experimental_samples.WRITERS["pulse_wave"]
    write("alice_pulse" + suffix, "alice", capture=1)
"""

import csv
import math
import random

from biometrics.codecs import pgm, video, wave_tools
from biometrics.samples import record_samples

IMAGE_SIDE = 96
CLIP_WIDTH, CLIP_HEIGHT, CLIP_RATE, CLIP_SECONDS = 32, 24, 10, 20
TEXTURE_STYLE = {
    "toe_print": (9, 0.12, 0.20), "footprint": (9, 0.08, 0.16), "lip_print": (8, 0.10, 0.18),
    "tongue_print": (8, 0.05, 0.12), "nail_bed": (7, 0.14, 0.22), "dorsal_hand_vein": (6, 0.03, 0.07),
    "wrist_vein": (6, 0.03, 0.07), "retina": (8, 0.04, 0.10), "sclera_vein": (8, 0.05, 0.12),
    "eyebrow_shape": (6, 0.06, 0.14), "face_thermal": (6, 0.0, 0.0), "skin_texture": (10, 0.10, 0.25),
    "dental": (7, 0.04, 0.10), "marks_and_tattoos": (6, 0.0, 0.05),
}


def _rng(seed: str, modality: str, capture=None) -> random.Random:
    if capture is not None and (not isinstance(capture, int) or isinstance(capture, bool) or capture < 0):
        raise ValueError("capture must be a non-negative integer.")
    return random.Random(f"{seed}|{modality}" + ("" if capture is None else f"|capture|{capture}"))


def _clamp(value) -> int:
    return max(0, min(255, int(round(value))))


def _write_csv(path, header, rows) -> None:
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for row in rows:
            writer.writerow([f"{v:.6g}" if isinstance(v, float) else v for v in row])


# ------------------------------------------------------------------ pictures
def _texture_writer(modality: str):
    count, low, high = TEXTURE_STYLE[modality]

    def write(path, seed: str, capture: int = 0) -> None:
        person = _rng(seed, modality)
        parts = [(person.uniform(0.15, 0.85) * IMAGE_SIDE, person.uniform(0.15, 0.85) * IMAGE_SIDE,
                  person.uniform(0.10, 0.25) * IMAGE_SIDE, person.uniform(low, high),
                  person.uniform(0, math.pi), person.uniform(0, 2 * math.pi), person.uniform(0.6, 1.0))
                 for _ in range(count)]
        shot = _rng(seed, modality, capture)
        dx, dy = (shot.uniform(-2, 2), shot.uniform(-2, 2)) if capture else (0.0, 0.0)
        gain, offset = (shot.uniform(0.88, 1.12), shot.uniform(-12, 12)) if capture else (1.0, 0.0)
        noise = 5.0 if capture else 2.0
        pixels = bytearray(IMAGE_SIDE * IMAGE_SIDE)
        for y in range(IMAGE_SIDE):
            for x in range(IMAGE_SIDE):
                value = 0.0
                for cx, cy, sigma, freq, angle, phase, amp in parts:
                    ux, uy = x - cx - dx, y - cy - dy
                    envelope = math.exp(-(ux * ux + uy * uy) / (2 * sigma * sigma))
                    wave = math.cos(2 * math.pi * freq * (ux * math.cos(angle) + uy * math.sin(angle)) + phase) \
                        if freq else 1.0
                    value += amp * envelope * wave
                pixels[y * IMAGE_SIDE + x] = _clamp(128 + gain * 60 * value + offset + shot.gauss(0, noise))
        pgm.write_pgm(path, IMAGE_SIDE, IMAGE_SIDE, bytes(pixels))
    return write


def _silhouette_writer(modality: str):
    def write(path, seed: str, capture: int = 0) -> None:
        person = _rng(seed, "body")
        # half-widths at head, neck, shoulders, chest, waist, hips, knees, feet (fractions of height)
        widths = [person.uniform(0.050, 0.070), person.uniform(0.025, 0.035), person.uniform(0.11, 0.15),
                  person.uniform(0.09, 0.12), person.uniform(0.07, 0.10), person.uniform(0.08, 0.12),
                  person.uniform(0.05, 0.07), person.uniform(0.04, 0.06)]
        marks = [0.0, 0.13, 0.18, 0.30, 0.42, 0.52, 0.75, 1.0]
        lean, hunch = person.uniform(-0.06, 0.06), person.uniform(-0.05, 0.05)
        shot = _rng(seed, modality, capture)
        width, height = 64, 128
        tall = height * (shot.uniform(0.86, 0.92) if capture else 0.9)
        top = (height - tall) / 2 + (shot.uniform(-2, 2) if capture else 0)
        centre = width / 2 + (shot.uniform(-3, 3) if capture else 0)
        jitter = [1 + (shot.uniform(-0.03, 0.03) if capture else 0) for _ in widths]
        pixels = bytearray(width * height)
        for y in range(height):
            t = (y - top) / tall
            for x in range(width):
                value = 30
                if 0 <= t <= 1:
                    k = max(i for i in range(len(marks)) if marks[i] <= t) if t < 1 else len(marks) - 2
                    k = min(k, len(marks) - 2)
                    f = (t - marks[k]) / (marks[k + 1] - marks[k])
                    half = (widths[k] * jitter[k] * (1 - f) + widths[k + 1] * jitter[k + 1] * f) * tall
                    mid = centre + (lean * (1 - t) + hunch * math.sin(math.pi * t)) * tall
                    if abs(x - mid) <= half:
                        value = 200
                pixels[y * width + x] = _clamp(value + shot.gauss(0, 4))
        pgm.write_pgm(path, width, height, bytes(pixels))
    return write


# ------------------------------------------------------------------ clips
def _clip(signal_at, region, seed, modality, capture, dot=None):
    """Frames whose ``region`` (x0, y0, x1, y1 fractions) brightness is base + signal_at(t);
    ``dot(t)`` -> (x, y) fractions of a dark pupil drawn in the frame."""
    shot = _rng(seed, modality, capture)
    count = CLIP_RATE * CLIP_SECONDS
    x0, y0, x1, y1 = (int(region[0] * CLIP_WIDTH), int(region[1] * CLIP_HEIGHT),
                      int(region[2] * CLIP_WIDTH), int(region[3] * CLIP_HEIGHT))
    frames = []
    for n in range(count):
        t = n / CLIP_RATE
        level = signal_at(t)
        frame = bytearray(CLIP_WIDTH * CLIP_HEIGHT)
        for y in range(CLIP_HEIGHT):
            for x in range(CLIP_WIDTH):
                base = 110 + 30 * y / CLIP_HEIGHT
                if x0 <= x < x1 and y0 <= y < y1:
                    base += level
                frame[y * CLIP_WIDTH + x] = _clamp(base + shot.gauss(0, 1.0))
        if dot is not None:
            px, py = dot(t)
            for yy in range(int(py * CLIP_HEIGHT), int(py * CLIP_HEIGHT) + 2):
                for xx in range(int(px * CLIP_WIDTH), int(px * CLIP_WIDTH) + 2):
                    if 0 <= xx < CLIP_WIDTH and 0 <= yy < CLIP_HEIGHT:
                        frame[yy * CLIP_WIDTH + xx] = 20
        frames.append(bytes(frame))
    return frames


def write_blink_pattern(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "blink_pattern")
    gap, length, regularity = person.uniform(1.5, 5.0), person.uniform(0.15, 0.45), person.uniform(0.1, 0.5)
    shot = _rng(seed, "blink_pattern", capture)
    blinks, t = [], shot.uniform(0.2, gap)
    while t < CLIP_SECONDS:
        blinks.append(t)
        t += max(0.5, gap * (1 + shot.uniform(-regularity, regularity)))
    frames = _clip(lambda s: -45 if any(b <= s < b + length for b in blinks) else 0,
                   (0.2, 0.27, 0.8, 0.5), seed, "blink_pattern", capture)
    video.write_video(path, CLIP_WIDTH, CLIP_HEIGHT, CLIP_RATE, frames)


def write_eye_movement(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "eye_movement")
    rest, reach, sideways = person.uniform(0.3, 1.2), person.uniform(0.12, 0.3), person.uniform(0.1, 0.9)
    shot = _rng(seed, "eye_movement", capture)
    path_points, t, x, y = [], 0.0, 0.5, 0.38
    while t < CLIP_SECONDS:
        path_points.append((t, x, y))
        t += max(0.1, rest * (1 + shot.uniform(-0.4, 0.4)))
        angle = shot.uniform(0, 2 * math.pi)
        step = reach * shot.uniform(0.6, 1.4)
        nx = x + step * math.cos(angle) * (0.5 + sideways)
        ny = y + step * math.sin(angle) * (1.5 - sideways) * 0.3
        x = min(0.72, max(0.28, nx if 0.28 <= nx <= 0.72 else 2 * x - nx))   # turn back at the edge
        y = min(0.44, max(0.31, ny if 0.31 <= ny <= 0.44 else 2 * y - ny))

    def at(s):
        current = path_points[0]
        for point in path_points:
            if point[0] <= s:
                current = point
        return current[1], current[2]
    frames = _clip(lambda s: 0, (0, 0, 0, 0), seed, "eye_movement", capture, dot=at)
    video.write_video(path, CLIP_WIDTH, CLIP_HEIGHT, CLIP_RATE, frames)


def write_lip_motion(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "lip_motion")
    syllables, depth, second = person.uniform(1.0, 3.0), person.uniform(10, 25), person.uniform(0.0, 0.8)
    shot = _rng(seed, "lip_motion", capture)
    rate = syllables * (1 + (shot.uniform(-0.03, 0.03) if capture else 0))
    phase = shot.uniform(0, 2 * math.pi)
    frames = _clip(lambda s: depth * (math.sin(2 * math.pi * rate * s + phase)
                                      + second * math.sin(4 * math.pi * rate * s + 2 * phase)),
                   (0.3, 0.62, 0.7, 0.88), seed, "lip_motion", capture)
    video.write_video(path, CLIP_WIDTH, CLIP_HEIGHT, CLIP_RATE, frames)


def write_chewing(path, seed: str, capture: int = 0) -> None:
    """Someone eating: the jaw band brightens and darkens with each chew, the
    person's favoured side moving more, with a pause to swallow now and then."""
    person = _rng(seed, "chewing")
    chews, depth, side = person.uniform(0.9, 2.0), person.uniform(15, 30), person.uniform(-0.6, 0.6)
    second, jitter, every = person.uniform(0.0, 0.7), person.uniform(0.02, 0.2), person.uniform(5.0, 10.0)
    shot = _rng(seed, "chewing", capture)
    rate = chews * (1 + (shot.uniform(-0.03, 0.03) if capture else 0))
    phase, start = shot.uniform(0, 2 * math.pi), shot.uniform(0, every)
    wobble = [1 + shot.uniform(-jitter, jitter) for _ in range(CLIP_SECONDS * 4)]
    count = CLIP_RATE * CLIP_SECONDS
    mid = CLIP_WIDTH // 2
    y0, y1 = int(0.6 * CLIP_HEIGHT), int(0.95 * CLIP_HEIGHT)
    x0, x1 = int(0.2 * CLIP_WIDTH), int(0.8 * CLIP_WIDTH)
    frames, cycle = [], phase
    for n in range(count):
        t = n / CLIP_RATE
        pausing = (t - start) % every < 1.2
        cycle += 2 * math.pi * rate * wobble[min(len(wobble) - 1, int(t * 4))] / CLIP_RATE
        level = 0.0 if pausing else depth * (math.sin(cycle) + second * math.sin(2 * cycle))
        frame = bytearray(CLIP_WIDTH * CLIP_HEIGHT)
        for y in range(CLIP_HEIGHT):
            for x in range(CLIP_WIDTH):
                value = 110 + 30 * y / CLIP_HEIGHT
                if y0 <= y < y1 and x0 <= x < x1:
                    value += level * ((1 + side) if x < mid else (1 - side))
                frame[y * CLIP_WIDTH + x] = _clamp(value + shot.gauss(0, 1.0))
        frames.append(bytes(frame))
    video.write_video(path, CLIP_WIDTH, CLIP_HEIGHT, CLIP_RATE, frames)


def write_face_blood_flow(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "face_blood_flow")
    beat, notch = person.uniform(0.9, 1.6), person.uniform(0.1, 0.7)
    shot = _rng(seed, "face_blood_flow", capture)
    rate = beat * (1 + (shot.uniform(-0.03, 0.03) if capture else 0))
    frames = _clip(lambda s: 4 * (math.sin(2 * math.pi * rate * s) + notch * math.sin(4 * math.pi * rate * s)),
                   (0.25, 0.12, 0.75, 0.62), seed, "face_blood_flow", capture)
    video.write_video(path, CLIP_WIDTH, CLIP_HEIGHT, CLIP_RATE, frames)


# ------------------------------------------------------------------ sound
def write_heart_sound(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "heart_sound")
    beat, first, second = person.uniform(0.9, 1.5), person.uniform(35, 90), person.uniform(60, 160)
    split, overtone = person.uniform(0.25, 0.38), person.uniform(0.1, 0.6)
    shot = _rng(seed, "heart_sound", capture)
    rate, seconds = 2000, 6
    beat *= 1 + (shot.uniform(-0.04, 0.04) if capture else 0)
    samples = []
    for n in range(rate * seconds):
        t = n / rate
        within = (t * beat) % 1.0 / beat
        value = 0.0
        for start, freq in ((0.0, first), (split, second)):
            age = within - start
            if 0 <= age < 0.12:
                value += math.exp(-age * 35) * (math.sin(2 * math.pi * freq * age)
                                                + overtone * math.sin(2 * math.pi * 2.7 * freq * age))
        samples.append(int(9000 * value + shot.gauss(0, 150)))
    wave_tools.write_wave(path, rate, samples)


def write_ear_echo(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "ear_echo")
    modes = [(person.uniform(600, 6500), person.uniform(150, 900), person.uniform(0.3, 1.0)) for _ in range(6)]
    shot = _rng(seed, "ear_echo", capture)
    rate = 16000
    shift = 1 + (shot.uniform(-0.01, 0.01) if capture else 0)
    samples = []
    for n in range(int(rate * 0.3)):
        t = n / rate
        value = sum(a * math.exp(-d * t) * math.sin(2 * math.pi * f * shift * t) for f, d, a in modes)
        samples.append(int(7000 * value + shot.gauss(0, 60)))
    wave_tools.write_wave(path, rate, samples)


# ------------------------------------------------------------------ recordings
def write_pulse_wave(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "pulse_wave")
    beat = person.uniform(0.9, 1.6)
    shape = [(person.uniform(0.2, 1.0), person.uniform(0, 2 * math.pi)) for _ in range(4)]
    shot = _rng(seed, "pulse_wave", capture)
    beat *= 1 + (shot.uniform(-0.03, 0.03) if capture else 0)
    rate = 100
    rows = []
    for n in range(rate * 12):
        t = n / rate
        value = sum(a / (k + 1) * math.sin(2 * math.pi * beat * (k + 1) * t + p) for k, (a, p) in enumerate(shape))
        rows.append((round(t, 3), value + 0.2 * math.sin(2 * math.pi * 0.25 * t) + shot.gauss(0, 0.03)))
    _write_csv(path, ("time_s", "ppg"), rows)


def write_brainwave(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "brainwave")
    alpha, alpha_amp = person.uniform(8.0, 12.0), person.uniform(1.0, 3.0)
    theta_amp, beta_amp, beta = person.uniform(0.3, 1.5), person.uniform(0.2, 1.0), person.uniform(16, 26)
    shot = _rng(seed, "brainwave", capture)
    rate, seconds, channels = 128, 8, 4
    components = []
    for c in range(channels):
        parts = []
        for freq, amp in ((alpha, alpha_amp), (6.0, theta_amp), (beta, beta_amp), (2.0, 1.0)):
            for _ in range(3):
                parts.append((freq * shot.uniform(0.97, 1.03), amp / 3, shot.uniform(0, 2 * math.pi)))
        components.append(parts)
    rows = []
    for n in range(rate * seconds):
        t = n / rate
        rows.append([round(t, 4)] + [sum(a * math.sin(2 * math.pi * f * t + p) for f, a, p in parts)
                                     + shot.gauss(0, 0.3) for parts in components])
    _write_csv(path, ["time_s"] + [f"ch{c + 1}" for c in range(channels)], rows)


def write_grip_pressure(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "grip_pressure")
    sensors = 16
    profile = [person.uniform(0.2, 1.0) for _ in range(sensors)]
    tremor, tremor_amp = person.uniform(6.0, 12.0), person.uniform(0.02, 0.08)
    shot = _rng(seed, "grip_pressure", capture)
    squeeze = shot.uniform(0.85, 1.15) if capture else 1.0
    rate = 50
    rows = []
    for n in range(rate * 4):
        t = n / rate
        wobble = 1 + tremor_amp * math.sin(2 * math.pi * tremor * t)
        rows.append([round(t, 3)] + [max(0.0, squeeze * wobble * p + shot.gauss(0, 0.02)) for p in profile])
    _write_csv(path, ["time_s"] + [f"s{c + 1}" for c in range(sensors)], rows)


def write_bioimpedance(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "bioimpedance")
    r0, rinf = person.uniform(450, 750), person.uniform(200, 400)
    tau, alpha = 10 ** person.uniform(-6.2, -4.8), person.uniform(0.6, 0.9)
    shot = _rng(seed, "bioimpedance", capture)
    rows = []
    for k in range(30):
        freq = 10 ** (3 + 3 * k / 29)
        jw = complex(0, 2 * math.pi * freq * tau)
        z = rinf + (r0 - rinf) / (1 + jw ** alpha)
        noise = 1 + (shot.gauss(0, 0.01) if capture else 0)
        rows.append((round(freq, 2), abs(z) * noise, math.degrees(math.atan2(z.imag, z.real)) + shot.gauss(0, 0.2)))
    _write_csv(path, ("frequency_hz", "magnitude_ohm", "phase_deg"), rows)


def write_skin_spectrum(path, seed: str, capture: int = 0) -> None:
    person = _rng(seed, "skin_spectrum")
    melanin, blood, water = person.uniform(0.1, 0.8), person.uniform(0.05, 0.3), person.uniform(0.0, 0.2)
    shot = _rng(seed, "skin_spectrum", capture)
    scale = shot.uniform(0.9, 1.1) if capture else 1.0
    rows = []
    for wavelength in range(400, 1001, 5):
        value = 0.6 - melanin * math.exp(-(wavelength - 400) / 180) * 0.5
        value -= blood * (math.exp(-((wavelength - 542) / 12) ** 2) + math.exp(-((wavelength - 576) / 12) ** 2))
        value -= water * math.exp(-((wavelength - 970) / 25) ** 2)
        rows.append((wavelength, scale * value + shot.gauss(0, 0.004)))
    _write_csv(path, ("wavelength_nm", "reflectance"), rows)


def _pointer_rows(seed, modality, capture, touch):
    person = _rng(seed, modality)
    speed, bend, pause = person.uniform(250, 1800), person.uniform(0.0, 0.9), person.uniform(0.05, 0.8)
    pressure, size = person.uniform(0.25, 0.75), person.uniform(0.25, 0.75)
    shot = _rng(seed, modality, capture)
    rows, t, x, y = [], 0.0, 400.0, 300.0
    for _stroke in range(25):
        tx, ty = shot.uniform(0, 1200), shot.uniform(0, 800)
        distance = math.hypot(tx - x, ty - y)
        steps = max(4, int(distance / (speed * 0.01)))
        sx, sy = x, y
        nx, ny = -(ty - sy) / (distance or 1), (tx - sx) / (distance or 1)
        for i in range(1, steps + 1):
            f = i / steps
            curve = bend * distance * 0.25 * math.sin(math.pi * f)
            x, y = sx + (tx - sx) * f + nx * curve, sy + (ty - sy) * f + ny * curve
            t += 10 * shot.uniform(0.9, 1.1)
            row = [round(t, 1), round(x + shot.gauss(0, 0.6), 1), round(y + shot.gauss(0, 0.6), 1)]
            if touch:
                row += [min(1.0, max(0.0, pressure + shot.gauss(0, 0.05))),
                        min(1.0, max(0.0, size + shot.gauss(0, 0.05)))]
            else:
                row.append(0)
            rows.append(row)
        rest = max(0.02, pause * shot.uniform(0.6, 1.4))
        for _ in range(max(1, int(rest / 0.05))):
            t += 50
            rows.append([round(t, 1), round(x, 1), round(y, 1)] + ([pressure, size] if touch else [0]))
    return rows


def write_mouse_dynamics(path, seed: str, capture: int = 0) -> None:
    _write_csv(path, ("t_ms", "x", "y", "buttons"), _pointer_rows(seed, "mouse_dynamics", capture, False))


def write_touch_dynamics(path, seed: str, capture: int = 0) -> None:
    _write_csv(path, ("t_ms", "x", "y", "pressure", "size"), _pointer_rows(seed, "touch_dynamics", capture, True))


def write_body_odor(path, seed: str, capture: int = 0) -> None:
    _rng(seed, "body_odor", capture)
    record_samples.write_breath_sample(path, f"{seed}|body_odor", capture)


WRITERS = {m: (".pgm", _texture_writer(m)) for m in TEXTURE_STYLE}
WRITERS.update({m: (".pgm", _silhouette_writer(m)) for m in ("body_shape", "posture")})
WRITERS.update({
    "blink_pattern": (".brvid", write_blink_pattern), "eye_movement": (".brvid", write_eye_movement),
    "lip_motion": (".brvid", write_lip_motion), "face_blood_flow": (".brvid", write_face_blood_flow),
    "chewing": (".brvid", write_chewing),
    "heart_sound": (".wav", write_heart_sound), "ear_echo": (".wav", write_ear_echo),
    "pulse_wave": (".csv", write_pulse_wave), "brainwave": (".csv", write_brainwave),
    "grip_pressure": (".csv", write_grip_pressure), "bioimpedance": (".csv", write_bioimpedance),
    "skin_spectrum": (".csv", write_skin_spectrum), "mouse_dynamics": (".csv", write_mouse_dynamics),
    "touch_dynamics": (".csv", write_touch_dynamics), "body_odor": (".csv", write_body_odor),
})
