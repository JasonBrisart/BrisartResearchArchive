"""
File: biometrics/samples/body_samples.py

Purpose
-------
Synthetic samples for the camera-captured body modalities added in 1.12.0 --
ear, palmprint, hand geometry and gait -- so they can be enrolled, verified,
tested and benchmarked without a camera.

Public interface:
- class BodySampleError(ValueError) -- Raised on invalid parameters.
- generate_ear_pixels(seed, capture=0) / write_ear_sample(path, seed,
  capture=0) -- A side-view ear crop (pixels dict / PGM file).
- generate_palm_pixels(seed, capture=0) / write_palm_sample(...) -- The
  centre of a palm with its principal lines and creases.
- generate_hand_pixels(seed, capture=0) / write_hand_sample(...) -- A flat
  right hand's silhouette on a dark platen.
- generate_gait_frames(seed, capture=0, frame_count=GAIT_FRAMES,
  frame_rate=GAIT_FRAME_RATE) / write_gait_sample(...) -- A figure walking
  left to right past a still camera (frames / BRVID file).

Design notes:

The seed sets the person: ear folds, palm lines, finger proportions, or body
proportions and walking style. ``capture`` 0 is a clean capture; any other
whole number is a deterministic re-capture of the same person with the
differences two real captures have -- a small shift, tilt, scale or lighting
change, a different point in the stride, sensor noise. Tests and the
benchmark enrol capture 0 and verify captures 1, 2, 3. write_samples() in
sample_generator.py writes capture 0. Seeds are hashed by
``random.Random(str)``, which is stable across Python runs.

None of this resembles a real ear, palm, hand or walk in detail. Each is drawn
from simple shapes sized and arranged like the real thing, which is enough to
exercise the extractors end to end.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm (PGM encoding)
- biometrics.codecs.video (BRVID writing)
Standard library: math, random.
Imported by:
- biometrics/samples/sample_generator.py (SAMPLE_FILES)
Covered by tests: biometrics/tests/test_body_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- EAR_WIDTH = 72 / EAR_HEIGHT = 104 -- Ear crop size.
- PALM_SIZE = 128 -- Palm square side.
- HAND_WIDTH = 192 / HAND_HEIGHT = 240 -- Hand image size.
- GAIT_WIDTH = 176 / GAIT_HEIGHT = 80 / GAIT_FRAMES = 30 / GAIT_FRAME_RATE
  = 15 -- Walking clip: two seconds, about two strides.

Edge cases
----------
- Every generator raises BodySampleError: "seed must be a non-empty string."
  and "capture must be a whole number of at least 0."
- generate_gait_frames() raises BodySampleError when frame_count is under 8 or
  frame_rate under 1.

Known limitations
-----------------
- Synthetic only; benchmark numbers from these samples say nothing about real
  captures.
- Drawing is pure Python: about 0.1-0.7 seconds per sample.

Examples
--------
::

    from biometrics.samples import body_samples
    body_samples.write_ear_sample("alice_ear.pgm", "alice")
    body_samples.write_ear_sample("alice_ear_2.pgm", "alice", capture=2)
"""

import math
import random

from biometrics.codecs import pgm, video

EAR_WIDTH = 72
EAR_HEIGHT = 104
PALM_SIZE = 128
HAND_WIDTH = 192
HAND_HEIGHT = 240
GAIT_WIDTH = 176
GAIT_HEIGHT = 80
GAIT_FRAMES = 30
GAIT_FRAME_RATE = 15


class BodySampleError(ValueError):
    """Raised on invalid body-sample parameters."""


def _rng(seed: str, salt: str) -> random.Random:
    if not isinstance(seed, str) or not seed:
        raise BodySampleError("seed must be a non-empty string.")
    return random.Random(f"{salt}:{seed}")


def _capture_rng(seed: str, salt: str, capture: int) -> random.Random:
    if isinstance(capture, bool) or not isinstance(capture, int) or capture < 0:
        raise BodySampleError("capture must be a whole number of at least 0.")
    return random.Random(f"{salt}:{seed}:capture:{capture}")


def _clip(value: float) -> int:
    return 0 if value < 0 else 255 if value > 255 else int(value)


# ---------------------------------------------------------------- ear
def _ear_model(seed: str) -> dict:
    rng = _rng(seed, "ear")
    return {
        "rx": rng.uniform(0.34, 0.45), "ry": rng.uniform(0.32, 0.41),
        "cy": rng.uniform(0.38, 0.47), "flare": rng.uniform(-0.10, 0.12),
        "lobe": rng.uniform(0.04, 0.18), "lobe_w": rng.uniform(0.35, 0.80),
        "rim": rng.uniform(0.08, 0.20),
        "ah_cx": rng.uniform(0.46, 0.62), "ah_cy": rng.uniform(0.36, 0.50),
        "ah_r": rng.uniform(0.16, 0.30), "ah_a0": rng.uniform(-2.8, -1.6), "ah_a1": rng.uniform(0.3, 1.4),
        "co_x": rng.uniform(0.40, 0.56), "co_y": rng.uniform(0.50, 0.64),
        "co_rx": rng.uniform(0.08, 0.17), "co_ry": rng.uniform(0.08, 0.17),
        "tragus_y": rng.uniform(0.50, 0.66), "tragus_r": rng.uniform(0.03, 0.08),
        "crus": rng.uniform(-0.8, 0.6), "skin": rng.uniform(150, 185),
        "tubercle": rng.uniform(-1.2, 0.2) if rng.random() < 0.6 else None,
        "tubercle_r": rng.uniform(0.03, 0.06),
    }


def generate_ear_pixels(seed: str, capture: int = 0) -> dict:
    """A synthetic side-view ear crop as ``{"width", "height", "pixels"}``.

    The seed sets the outline, rim width, antihelix arc, concha bowl, tragus
    and lobe. ``capture`` 0 is a clean capture; any other value is a
    deterministic re-capture with a small shift, tilt, lighting change and
    sensor noise, the way two photographs of one ear differ.
    """
    m = _ear_model(seed)
    cap = _capture_rng(seed, "ear", capture)
    varied = capture > 0
    shift_x = cap.uniform(-2.0, 2.0) if varied else 0.0
    shift_y = cap.uniform(-2.0, 2.0) if varied else 0.0
    tilt = math.radians(cap.uniform(-3, 3)) if varied else 0.0
    light = cap.uniform(-0.25, 0.25) if varied else 0.0
    noise = 4.0 if varied else 0.0
    w, h = EAR_WIDTH, EAR_HEIGHT
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)
    out = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            px, py = x - w / 2 - shift_x, y - h / 2 - shift_y
            u = (cos_t * px + sin_t * py) / w + 0.5
            v = (-sin_t * px + cos_t * py) / h + 0.5
            val = 105.0 + 20.0 * v
            dy = v - m["cy"]
            ry = m["ry"] * (1.0 + (m["flare"] if dy < 0 else 0.0))
            outline = ((u - 0.5) / m["rx"]) ** 2 + (dy / ry) ** 2
            lobe_v = m["cy"] + m["ry"] + m["lobe"]
            in_lobe = (dy > 0 and abs(u - 0.5) < m["rx"] * m["lobe_w"]
                       * math.sqrt(max(0.0, 1 - ((v - m["cy"] - m["ry"]) / max(m["lobe"], 1e-3)) ** 2))
                       and v < lobe_v)
            if outline <= 1.0 or in_lobe:
                val = m["skin"]
                depth = 1.0 - math.sqrt(outline) if outline <= 1.0 else 0.5
                if 0 < depth < m["rim"] * 0.45:
                    val = m["skin"] + 25
                elif m["rim"] * 0.45 <= depth < m["rim"] and u > 0.35:
                    val = m["skin"] - 55
                ar = math.hypot((u - m["ah_cx"]) / 0.9, v - m["ah_cy"])
                aa = math.atan2(v - m["ah_cy"], u - m["ah_cx"])
                if m["ah_a0"] <= aa <= m["ah_a1"] and abs(ar - m["ah_r"]) < 0.022:
                    val = m["skin"] + 20
                elif m["ah_a0"] <= aa <= m["ah_a1"] and 0.022 <= m["ah_r"] - ar < 0.045:
                    val = m["skin"] - 40
                if ((u - m["co_x"]) / m["co_rx"]) ** 2 + ((v - m["co_y"]) / m["co_ry"]) ** 2 <= 1.0:
                    val = m["skin"] - 75
                    if abs((v - m["co_y"]) - m["crus"] * (u - m["co_x"]) + 0.03) < 0.012:
                        val = m["skin"] - 20
            if m["tubercle"] is not None:
                tx = 0.5 + m["rx"] * math.cos(m["tubercle"])
                ty = m["cy"] + m["ry"] * (1 + m["flare"]) * math.sin(m["tubercle"])
                if math.hypot(u - tx, v - ty) < m["tubercle_r"]:
                    val = m["skin"] + 15
            if math.hypot(u - 0.2, v - m["tragus_y"]) < m["tragus_r"]:
                val = m["skin"] + 10
            val *= 1.0 + light * (u - 0.5)
            if noise:
                val += cap.gauss(0, noise)
            out[y * w + x] = _clip(val)
    return {"width": w, "height": h, "pixels": bytes(out)}


def write_ear_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic side-view ear crop as a PGM file."""
    image = generate_ear_pixels(seed, capture)
    with open(path, "wb") as handle:
        handle.write(pgm.encode(image["width"], image["height"], image["pixels"]))


# ---------------------------------------------------------------- palmprint
def _bezier(p0, p1, p2, steps):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (i / steps for i in range(steps + 1))]


def _palm_model(seed: str) -> dict:
    rng = _rng(seed, "palm")
    j = lambda a, b: rng.uniform(a, b)  # noqa: E731 -- local shorthand
    principal = [
        # heart line: across the top, from the little-finger edge
        ((j(0.95, 1.05), j(0.18, 0.30)), (j(0.55, 0.70), j(0.15, 0.35)), (j(0.15, 0.35), j(0.10, 0.25)), j(55, 75), j(1.6, 2.4)),
        # head line: across the middle
        ((j(0.05, 0.15), j(0.30, 0.42)), (j(0.45, 0.60), j(0.40, 0.55)), (j(0.85, 1.0), j(0.50, 0.70)), j(55, 75), j(1.6, 2.4)),
        # life line: curving round the thumb base
        ((j(0.10, 0.22), j(0.32, 0.42)), (j(0.40, 0.55), j(0.55, 0.75)), (j(0.30, 0.45), j(1.0, 1.1)), j(55, 75), j(1.6, 2.4)),
    ]
    wrinkles = []
    for _ in range(rng.randint(24, 36)):
        x, y = j(0.05, 0.95), j(0.05, 0.95)
        angle, length = j(0, math.pi), j(0.06, 0.20)
        bend = j(-0.04, 0.04)
        dx, dy = math.cos(angle) * length / 2, math.sin(angle) * length / 2
        wrinkles.append(((x - dx, y - dy), (x - dy * 0 + bend, y + bend), (x + dx, y + dy), j(18, 34), j(0.8, 1.2)))
    return {"lines": principal + wrinkles, "skin": j(160, 190)}


def generate_palm_pixels(seed: str, capture: int = 0) -> dict:
    """A synthetic palmprint region (the square centre of the palm).

    The seed sets the heart, head and life lines and 24-36 finer creases;
    ``capture`` > 0 adds a deterministic shift, slight rotation, lighting and
    contrast change, crease-depth change and sensor noise.
    """
    m = _palm_model(seed)
    cap = _capture_rng(seed, "palm", capture)
    varied = capture > 0
    size = PALM_SIZE
    shift = (cap.uniform(-3, 3), cap.uniform(-3, 3)) if varied else (0.0, 0.0)
    turn = math.radians(cap.uniform(-3, 3)) if varied else 0.0
    gain = cap.uniform(0.85, 1.15) if varied else 1.0
    depth = cap.uniform(0.85, 1.15) if varied else 1.0
    cos_t, sin_t = math.cos(turn), math.sin(turn)
    dark = [0.0] * (size * size)
    for p0, p1, p2, strength, width in m["lines"]:
        points = _bezier(p0, p1, p2, 80)
        reach = int(math.ceil(width * 2.5))
        for u, v in points:
            px, py = (u - 0.5) * size, (v - 0.5) * size
            x = cos_t * px - sin_t * py + size / 2 + shift[0]
            y = sin_t * px + cos_t * py + size / 2 + shift[1]
            for yy in range(max(0, int(y) - reach), min(size, int(y) + reach + 2)):
                for xx in range(max(0, int(x) - reach), min(size, int(x) + reach + 2)):
                    d2 = (xx - x) ** 2 + (yy - y) ** 2
                    value = strength * depth * math.exp(-d2 / (2 * width * width))
                    if value > dark[yy * size + xx]:
                        dark[yy * size + xx] = value
    out = bytearray(size * size)
    for y in range(size):
        for x in range(size):
            val = (m["skin"] * (0.92 + 0.08 * math.sin(x / 40 + y / 55)) - dark[y * size + x]) * gain
            if varied:
                val += cap.gauss(0, 5)
            out[y * size + x] = _clip(val)
    return {"width": size, "height": size, "pixels": bytes(out)}


def write_palm_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic palmprint region as a PGM file."""
    image = generate_palm_pixels(seed, capture)
    with open(path, "wb") as handle:
        handle.write(pgm.encode(image["width"], image["height"], image["pixels"]))


# ---------------------------------------------------------------- hand geometry
def _hand_model(seed: str) -> dict:
    rng = _rng(seed, "hand")
    palm_w = rng.uniform(78, 96)
    return {
        "palm_w": palm_w, "palm_h": rng.uniform(0.95, 1.15) * palm_w,
        # index, middle, ring, little: length and width as multiples of palm width
        "lengths": [rng.uniform(0.62, 0.76), rng.uniform(0.70, 0.86), rng.uniform(0.64, 0.80), rng.uniform(0.48, 0.62)],
        "widths": [rng.uniform(0.17, 0.21), rng.uniform(0.17, 0.22), rng.uniform(0.16, 0.20), rng.uniform(0.14, 0.18)],
        "taper": rng.uniform(0.75, 0.92),
        "thumb_len": rng.uniform(0.50, 0.62), "thumb_w": rng.uniform(0.20, 0.25),
    }


def _capsule_distance(px, py, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - (x0 + t * vx), py - (y0 + t * vy)), t


def generate_hand_pixels(seed: str, capture: int = 0) -> dict:
    """A synthetic silhouette of a flat right hand on a dark platen.

    Fingers point up and the thumb points out to the left, below the finger
    bases. The seed sets palm size and each finger's length, width and taper;
    ``capture`` > 0 adds a deterministic shift, a small change of scale (hand
    pressed a little differently), finger spread and sensor noise.
    """
    m = _hand_model(seed)
    cap = _capture_rng(seed, "hand", capture)
    varied = capture > 0
    scale = cap.uniform(0.97, 1.03) if varied else 1.0
    shift = (cap.uniform(-4, 4), cap.uniform(-4, 4)) if varied else (0.0, 0.0)
    spread = [cap.uniform(-0.04, 0.04) if varied else 0.0 for _ in range(4)]
    w, h = HAND_WIDTH, HAND_HEIGHT
    pw, ph = m["palm_w"] * scale, m["palm_h"] * scale
    left = w / 2 - pw / 2 + shift[0] + 9
    top = h - ph - 9 + shift[1]
    fingers = []
    for index in range(4):
        base_x = left + pw * (0.13 + 0.245 * index)
        angle = (index - 1.5) * 0.06 + spread[index]
        length = m["lengths"][index] * pw
        fingers.append((base_x, top + 9, base_x + math.sin(angle) * length,
                        top + 9 - math.cos(angle) * length, m["widths"][index] * pw / 2))
    thumb_base = (left + 6, top + ph * 0.55)
    thumb_tip = (thumb_base[0] - m["thumb_len"] * pw * 0.8, thumb_base[1] - m["thumb_len"] * pw * 0.45)
    out = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            inside = left <= x <= left + pw and top <= y <= top + ph + 15
            if inside and y < top + 12:
                # rounded top corners of the palm
                inside = not ((x < left + 12 and math.hypot(x - left - 12, y - top - 12) > 12)
                              or (x > left + pw - 12 and math.hypot(x - left - pw + 12, y - top - 12) > 12))
            if not inside:
                for x0, y0, x1, y1, radius in fingers:
                    d, t = _capsule_distance(x, y, x0, y0, x1, y1)
                    if d <= radius * (1 - (1 - m["taper"]) * t):
                        inside = True
                        break
            if not inside:
                d, t = _capsule_distance(x, y, *thumb_base, *thumb_tip)
                inside = d <= m["thumb_w"] * pw / 2 * (1 - 0.15 * t)
            val = 205.0 if inside else 35.0
            if varied:
                val += cap.gauss(0, 6)
            out[y * w + x] = _clip(val)
    return {"width": w, "height": h, "pixels": bytes(out)}


def write_hand_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic hand silhouette as a PGM file."""
    image = generate_hand_pixels(seed, capture)
    with open(path, "wb") as handle:
        handle.write(pgm.encode(image["width"], image["height"], image["pixels"]))


# ---------------------------------------------------------------- gait
def _gait_model(seed: str) -> dict:
    rng = _rng(seed, "gait")
    return {
        "height": rng.uniform(52, 66), "leg": rng.uniform(0.44, 0.52), "torso_w": rng.uniform(0.10, 0.15),
        "head": rng.uniform(0.065, 0.085), "stride": rng.uniform(0.35, 0.60), "knee": rng.uniform(0.25, 0.65),
        "arm_swing": rng.uniform(0.15, 0.55), "lean": rng.uniform(-0.06, 0.10),
        "cycle": rng.uniform(0.95, 1.25), "bounce": rng.uniform(0.01, 0.03),
        "limb": rng.uniform(0.035, 0.05),
    }


def _stamp_capsule(buffer, width, height, x0, y0, x1, y1, radius, value):
    for y in range(max(0, int(min(y0, y1) - radius)), min(height, int(max(y0, y1) + radius) + 2)):
        for x in range(max(0, int(min(x0, x1) - radius)), min(width, int(max(x0, x1) + radius) + 2)):
            if _capsule_distance(x, y, x0, y0, x1, y1 + 1e-9)[0] <= radius:
                buffer[y * width + x] = value


def generate_gait_frames(seed: str, capture: int = 0, frame_count: int = GAIT_FRAMES,
                         frame_rate: int = GAIT_FRAME_RATE) -> list:
    """Frames of a synthetic figure walking left to right past a still camera.

    The seed sets body proportions, stride, knee bend, arm swing, lean and
    walking rhythm (seconds per two steps). ``capture`` > 0 starts at another
    point in the stride and place in the frame, walks a few percent faster or
    slower, and adds lighting change and sensor noise.
    """
    if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 8:
        raise BodySampleError("frame_count must be at least 8.")
    if isinstance(frame_rate, bool) or not isinstance(frame_rate, int) or frame_rate < 1:
        raise BodySampleError("frame_rate must be at least 1.")
    m = _gait_model(seed)
    cap = _capture_rng(seed, "gait", capture)
    varied = capture > 0
    phase0 = cap.uniform(0, 2 * math.pi) if varied else 0.0
    start_x = cap.uniform(14, 22) if varied else 18.0
    tempo = cap.uniform(0.96, 1.04) if varied else 1.0
    light = cap.uniform(-15, 15) if varied else 0.0
    w, h = GAIT_WIDTH, GAIT_HEIGHT
    scene = random.Random("gait-scene")
    background = [_clip(60 + 25 * math.sin(x / 9.0) * math.cos(y / 13.0) + scene.uniform(-6, 6) + light)
                  for y in range(h) for x in range(w)]
    body = _clip(200 + light)
    H = m["height"]
    ground = h - 6
    cycle = m["cycle"] / tempo
    step = 2 * m["leg"] * H * math.sin(0.9 * m["stride"])
    speed = 2 * step / cycle  # pixels per second: two steps per cycle
    frames = []
    for index in range(frame_count):
        t = index / frame_rate
        phase = phase0 + 2 * math.pi * t / cycle
        hip_x = start_x + speed * t
        hip_y = ground - m["leg"] * H * (1 - m["bounce"] * abs(math.cos(phase)))
        buffer = list(background)
        thigh = shin = m["leg"] * H / 2
        for side in (1, -1):
            swing = side * m["stride"] * 0.9 * math.sin(phase)
            bend = m["knee"] * max(0.0, -side * math.cos(phase)) + 0.05
            knee = (hip_x + math.sin(swing) * thigh, hip_y + math.cos(swing) * thigh)
            foot = (knee[0] + math.sin(swing - bend) * shin, knee[1] + math.cos(swing - bend) * shin)
            _stamp_capsule(buffer, w, h, hip_x, hip_y, *knee, m["limb"] * H * 1.15, body)
            _stamp_capsule(buffer, w, h, *knee, *foot, m["limb"] * H, body)
        torso = 0.30 * H
        shoulder = (hip_x + m["lean"] * torso, hip_y - torso)
        _stamp_capsule(buffer, w, h, hip_x, hip_y, *shoulder, m["torso_w"] * H, body)
        for side in (1, -1):
            arm = -side * m["arm_swing"] * math.sin(phase)
            hand = (shoulder[0] + math.sin(arm) * 0.32 * H, shoulder[1] + math.cos(arm) * 0.32 * H)
            _stamp_capsule(buffer, w, h, *shoulder, *hand, m["limb"] * H * 0.8, body)
        head_y = shoulder[1] - m["head"] * H * 1.6
        _stamp_capsule(buffer, w, h, shoulder[0], head_y, shoulder[0], head_y, m["head"] * H, body)
        if varied:
            buffer = [_clip(v + cap.gauss(0, 4)) for v in buffer]
        frames.append(bytes(buffer))
    return frames


def write_gait_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic walking clip as a BRVID file."""
    frames = generate_gait_frames(seed, capture)
    video.write_video(path, GAIT_WIDTH, GAIT_HEIGHT, GAIT_FRAME_RATE, frames)
