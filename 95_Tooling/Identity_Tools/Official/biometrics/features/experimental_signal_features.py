"""
Brisart Research Archive -- Identity Tools: experimental motion, sound and recording readers.

Purpose
-------
Templates for the EXPERIMENTAL modalities (1.51.0; chewing 1.52.0) that are read
from a clip, a WAV file or a CSV recording (see biometrics.engine.catalogue).
Every reader turns its input into one or more signals over time (or over
frequency or wavelength) and describes them with a fixed-length profile.
A repeating signal (pulse, heartbeat, speech) is described by
periodic_profile(): its rate, then the size and phase of each harmonic
relative to the first -- the shape of one cycle, whatever moment the
recording started at.

Clips (BRVID; regions are fractions of the frame, so frame the face to fill it):
- blink_pattern -- brightness of the eye band; blinks are dips. Profile:
  blink rate, mean blink length, spread of the gaps between blinks, and the
  band's rhythm.
- eye_movement -- position of the darkest pixels in the eye band (the
  pupils). Profile: jump (saccade) rate, mean jump size, the share of
  movement that is sideways, and how jump sizes are spread.
- lip_motion -- brightness of the mouth band while speaking. Profile: how
  much it changes from frame to frame, then its rhythm (periodic_profile).
- face_blood_flow -- brightness of the cheeks and forehead, 0.7-4 Hz.
  Profile: pulse rate and the shape of one beat (periodic_profile).
- chewing -- frame-to-frame change in the jaw band while eating, split
  into the left and right halves of the face. Profile: chewing rate and the
  shape of one chew (periodic_profile, 0.5-3 Hz), which side chews harder,
  how regular the chews are, and the share of the clip spent pausing
  (swallowing or between bites).
Sound (WAV):
- heart_sound -- the averaged spectrum of the recording in log-spaced
  bands (20-800 Hz), and the rate and shape of its loudness from beat to
  beat (periodic_profile).
- ear_echo -- the averaged spectrum (200 Hz - 7 kHz) of a click's echo.
Recordings (CSV, header row first):
- pulse_wave -- time_s,value: pulse rate and the shape of one beat
  (periodic_profile, five harmonics).
- brainwave -- time_s,<channel>...: power in sixteen 1-40 Hz bands from
  averaged 2-second spectra (welch_bands), averaged over channels.
- grip_pressure -- time_s,<sensor>...: how mean pressure spreads over the
  sensors (resampled to SENSOR_POINTS) and the tremor rhythm.
- bioimpedance -- frequency_hz,magnitude_ohm,phase_deg: log-magnitude and
  phase on a fixed 1 kHz - 1 MHz grid.
- skin_spectrum -- wavelength_nm,reflectance: the reflectance curve's shape
  on a fixed 400-1000 nm grid.
- mouse_dynamics -- t_ms,x,y[,buttons]: how speed, turns and pauses are spread.
- touch_dynamics -- t_ms,x,y,pressure,size: speed, turns, pressure and contact size.
- body_odor -- the electronic-nose reader of biometrics.features.breath_features
  (same time_s,<sensor>... format, same sensor-response template); the
  skin, not the breath, is what is sampled.

Communication / relationships
-----------------------------
- Reads clips with biometrics.codecs.video, WAV with
  biometrics.codecs.wave_tools; spectra with biometrics.codecs.dsp.
- READERS maps each modality to (extract_from_path, compare, vector length);
  biometrics.engine.modalities registers them.

Settings / parameters
---------------------
- MAX_FILE_BYTES = 8 MiB and MAX_ROWS = 200,000 for CSV; MIN_SECONDS per signal.
- SPECTRUM_BANDS = 12 per rhythm profile; SENSOR_POINTS = 16; GRID_POINTS = 24.
- RATE_WEIGHT = 3 -- a rate's weight in periodic_profile (rates differ
  between people by tenths of a hertz).
- JUMP_SIZE / JUMP_EDGES -- the eye movement that counts as a jump, and
  the jump-size histogram's edges, as fractions of the eye band's width.
- SCALES -- per-modality distance scale: score = exp(-scale * distance).

Edge cases
----------
- A missing header, non-numeric value, too few rows or channels, a clip
  shorter than MIN_SECONDS or a recording with no change raises
  ExperimentalSignalError.
- Templates of different lengths, or holding a non-number or a non-finite
  value, compare as 0.0 (guarded); scores are kept in [0, 1]. body_odor
  uses the breath reader's own compare, which raises for those instead.

Known limitations
-----------------
- Thresholds are set from synthetic captures only; none of these readers has
  been measured on real people, and behavioural and body signals change with
  mood, health, exercise and time of day.
- Clip readers use fixed bands of the frame rather than finding the eyes or
  mouth, and read brightness only (a colour camera's green channel would
  give a stronger pulse than grey).

Examples
--------
::

    from biometrics.features import experimental_signal_features as signals
    extract, compare, length = signals.READERS["pulse_wave"]
    score = compare(extract("ppg_a.csv"), extract("ppg_b.csv"))
"""

import csv
import io
import math
import os

from biometrics.codecs import dsp, video, wave_tools
from biometrics.features import breath_features

MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_ROWS = 200_000
SPECTRUM_BANDS = 12
SENSOR_POINTS = 16
GRID_POINTS = 24
RATE_WEIGHT = 3.0          # a pulse or speech rate differs between people by tenths of a hertz
MIN_SECONDS = {"clip": 4.0, "pulse_wave": 4.0, "brainwave": 4.0, "grip_pressure": 2.0, "heart_sound": 2.0,
               "ear_echo": 0.05}
SCALES = {"chewing": 0.8, "blink_pattern": 0.9, "eye_movement": 0.9, "lip_motion": 0.8, "face_blood_flow": 0.8,
          "heart_sound": 0.35, "ear_echo": 0.35, "pulse_wave": 0.6, "brainwave": 0.5, "grip_pressure": 0.8,
          "bioimpedance": 1.2, "skin_spectrum": 0.6, "mouse_dynamics": 2.5, "touch_dynamics": 2.5}


class ExperimentalSignalError(ValueError):
    """Raised for a clip, sound or recording an experimental reader cannot use."""


# ------------------------------------------------------------------ helpers
def _mean(values):
    return sum(values) / len(values) if values else 0.0


def _spread(values):
    centre = _mean(values)
    return math.sqrt(_mean([(v - centre) ** 2 for v in values]))


def _centred_log(values):
    logs = [math.log(v + 1e-12) for v in values]
    centre = _mean(logs)
    return [v - centre for v in logs]


def band_profile(signal: list, rate: float, low: float, high: float, bands: int = SPECTRUM_BANDS) -> list:
    """Centred log power of ``signal`` in ``bands`` log-spaced bands from low to high Hz.

    A signal sampled far faster than ``high`` is first averaged down to
    about four samples per cycle of ``high``, which keeps the direct
    transform quick without losing the bands it measures."""
    factor = int(rate / (4 * high))
    if factor > 1:
        signal = [_mean(signal[i:i + factor]) for i in range(0, len(signal) - factor + 1, factor)]
        rate /= factor
    centre = _mean(signal)
    values = [v - centre for v in signal]
    count = len(values)
    edges = [low * (high / low) ** (i / bands) for i in range(bands + 1)]
    powers = []
    for b in range(bands):
        total = 0.0
        for step in range(4):
            freq = edges[b] + (edges[b + 1] - edges[b]) * (step + 0.5) / 4
            w = 2 * math.pi * freq / rate
            re = sum(v * math.cos(w * n) for n, v in enumerate(values))
            im = sum(v * math.sin(w * n) for n, v in enumerate(values))
            total += (re * re + im * im) / count
        powers.append(total)
    return _centred_log(powers)


def _peak_frequency(signal: list, rate: float, low: float, high: float, steps: int = 60) -> float:
    centre = _mean(signal)
    values = [v - centre for v in signal]
    best, best_freq = -1.0, low
    for i in range(steps + 1):
        freq = low + (high - low) * i / steps
        w = 2 * math.pi * freq / rate
        re = sum(v * math.cos(w * n) for n, v in enumerate(values))
        im = sum(v * math.sin(w * n) for n, v in enumerate(values))
        if re * re + im * im > best:
            best, best_freq = re * re + im * im, freq
    return best_freq


def _dft(values: list, rate: float, freq: float) -> complex:
    w = 2 * math.pi * freq / rate
    return complex(sum(v * math.cos(w * n) for n, v in enumerate(values)),
                   -sum(v * math.sin(w * n) for n, v in enumerate(values)))


def periodic_profile(signal: list, rate: float, low: float, high: float, harmonics: int = 4) -> list:
    """Rhythm of a repeating signal: its rate (RATE_WEIGHT x Hz, refined around the
    strongest peak between low and high), then for each harmonic k = 2..
    its log size relative to the first and its phase relative to the first
    (as cosine and sine), which together describe the shape of one cycle
    independently of when the recording started."""
    centre = _mean(signal)
    values = [v - centre for v in signal]
    coarse = _peak_frequency(values, rate, low, high)
    step = (high - low) / 60
    freq = _peak_frequency(values, rate, max(low, coarse - step), min(high, coarse + step), 20)
    first = _dft(values, rate, freq)
    size, angle = abs(first) or 1e-12, math.atan2(first.imag, first.real)
    out = [RATE_WEIGHT * freq]
    for k in range(2, harmonics + 1):
        if k * freq >= rate / 2:
            out += [-1.5, 0.0, 0.0]
            continue
        h = _dft(values, rate, k * freq)
        relative = math.atan2(h.imag, h.real) - k * angle
        share = abs(h) / size
        weight = min(1.0, 2 * share)        # a harmonic lost in noise has no meaningful phase
        out += [max(-1.5, math.log(share + 1e-6) / 2), weight * math.cos(relative), weight * math.sin(relative)]
    return out


def welch_bands(signal: list, rate: float, low: float, high: float, bands: int, size: int = 256) -> list:
    """Centred log power in ``bands`` log-spaced bands, from spectra of
    half-overlapping Hamming-windowed segments averaged together."""
    limit = max(2, min(size, len(signal)))
    size = 2
    while size * 2 <= limit:
        size *= 2
    centre = _mean(signal)
    values = [v - centre for v in signal]
    total = [0.0] * (size // 2 + 1)
    for start in range(0, len(values) - size + 1, size // 2):
        spectrum = dsp.power_spectrum(dsp.apply_hamming_window(values[start:start + size]), size)
        total = [t + v for t, v in zip(total, spectrum)]
    edges = [low * (high / low) ** (i / bands) for i in range(bands + 1)]
    powers = []
    for b in range(bands):
        lo_bin = int(edges[b] * size / rate)
        hi_bin = max(lo_bin + 1, int(math.ceil(edges[b + 1] * size / rate)))
        powers.append(sum(total[lo_bin:hi_bin]) / (hi_bin - lo_bin))
    return _centred_log(powers)


def _resample(xs: list, ys: list, grid: list) -> list:
    """Linear interpolation of (xs, ys) at grid points, clamped at the ends."""
    pairs = sorted(zip(xs, ys))
    out = []
    j = 0
    for g in grid:
        if g <= pairs[0][0]:
            out.append(pairs[0][1])
            continue
        if g >= pairs[-1][0]:
            out.append(pairs[-1][1])
            continue
        while pairs[j + 1][0] < g:
            j += 1
        (x0, y0), (x1, y1) = pairs[j], pairs[j + 1]
        out.append(y0 if x1 == x0 else y0 + (y1 - y0) * (g - x0) / (x1 - x0))
    return out


def _distance_compare(scale: float):
    def compare(vector_a: list, vector_b: list) -> float:
        if len(vector_a) != len(vector_b) or not vector_a:
            return 0.0
        distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(vector_a, vector_b)) / len(vector_a))
        return math.exp(-scale * distance)
    return compare


def read_table(path, min_columns: int, min_rows: int = 8) -> tuple:
    """(header names, numeric rows) of a CSV recording."""
    if os.path.getsize(path) > MAX_FILE_BYTES:
        raise ExperimentalSignalError(f"the recording is larger than {MAX_FILE_BYTES} bytes.")
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(io.StringIO(handle.read()))
        rows = [r for r in reader if r and any(c.strip() for c in r)]
    if not rows:
        raise ExperimentalSignalError("the recording is empty.")
    header = [c.strip() for c in rows[0]]
    if len(header) < min_columns:
        raise ExperimentalSignalError(f"the recording needs at least {min_columns} columns; it has "
                                      f"{len(header)}.")
    body = rows[1:]
    if len(body) > MAX_ROWS:
        raise ExperimentalSignalError(f"the recording has more than {MAX_ROWS} rows.")
    if len(body) < min_rows:
        raise ExperimentalSignalError(f"the recording has {len(body)} rows; at least {min_rows} are needed.")
    numbers = []
    for n, row in enumerate(body, start=2):
        if len(row) < len(header):
            raise ExperimentalSignalError(f"row {n} has {len(row)} values; {len(header)} are expected.")
        try:
            values = [float(c) for c in row[:len(header)]]
        except ValueError as exc:
            raise ExperimentalSignalError(f"row {n} has a value that is not a number.") from exc
        if not all(math.isfinite(v) for v in values):
            raise ExperimentalSignalError(f"row {n} has a value that is not finite.")
        numbers.append(values)
    return header, numbers


def _rate(times: list, scale: float = 1.0) -> float:
    gaps = [b - a for a, b in zip(times, times[1:])]
    if not gaps or min(gaps) <= 0:
        raise ExperimentalSignalError("time must increase down the recording.")
    return 1.0 / (_mean(gaps) * scale)


# ------------------------------------------------------------------ clips
CLIP_BANDS = {"eye": (0.25, 0.30, 0.75, 0.48), "mouth": (0.30, 0.62, 0.70, 0.88),
              "skin": (0.25, 0.12, 0.75, 0.62), "jaw_left": (0.20, 0.60, 0.50, 0.95),
              "jaw_right": (0.50, 0.60, 0.80, 0.95)}
CHEW_PAUSE = 0.25          # a frame moving less than this share of the clip's median motion is a pause


def _read_clip(path) -> tuple:
    try:
        clip = video.read_video(path)
    except (OSError, video.VideoFormatError) as exc:
        raise ExperimentalSignalError(f"cannot read the clip: {exc}") from exc
    rate = float(clip["frame_rate"])
    frames = clip["frames"]
    if rate <= 0 or len(frames) < MIN_SECONDS["clip"] * rate:
        raise ExperimentalSignalError(f"the clip is {len(frames)} frames; at least "
                                      f"{MIN_SECONDS['clip']:.0f} seconds are needed.")
    return clip["width"], clip["height"], frames, rate


def _box(width, height, band):
    x0, y0, x1, y1 = band
    return int(x0 * width), int(y0 * height), max(int(x0 * width) + 1, int(x1 * width)), \
        max(int(y0 * height) + 1, int(y1 * height))


def _region_means(width, height, frames, band):
    x0, y0, x1, y1 = _box(width, height, band)
    area = (x1 - x0) * (y1 - y0)
    return [sum(sum(f[y * width + x0:y * width + x1]) for y in range(y0, y1)) / area for f in frames]


def _check_moves(series, what):
    if _spread(series) < 1e-6:
        raise ExperimentalSignalError(f"nothing changes in the {what} through the clip.")


def extract_blink_pattern(path) -> list:
    width, height, frames, rate = _read_clip(path)
    series = _region_means(width, height, frames, CLIP_BANDS["eye"])
    _check_moves(series, "eye band")
    ordered = sorted(series)
    median = ordered[len(ordered) // 2]
    mad = _mean([abs(v - median) for v in series]) or 1.0
    closed = [v < median - 2.5 * mad for v in series]
    starts, lengths, run = [], [], 0
    for n, shut in enumerate(closed):
        if shut:
            if run == 0:
                starts.append(n)
            run += 1
        elif run:
            lengths.append(run)
            run = 0
    if run:
        lengths.append(run)
    seconds = len(series) / rate
    gaps = [(b - a) / rate for a, b in zip(starts, starts[1:])]
    stats = [len(starts) / seconds * 10, _mean(lengths) / rate * 10 if lengths else 0.0,
             (_spread(gaps) / _mean(gaps)) if len(gaps) > 1 else 0.0]
    return stats + [0.25 * v for v in band_profile(series, rate, 0.1, min(3.0, rate / 2.2))]


JUMP_SIZE = 0.03                       # of the eye band's width, between two frames
JUMP_EDGES = [0.06, 0.1, 0.15, 0.22, 0.32]


def _dark_centre(frame, width, box):
    x0, y0, x1, y1 = box
    values = [(frame[y * width + x], x, y) for y in range(y0, y1) for x in range(x0, x1)]
    values.sort()
    darkest = values[:max(1, len(values) // 20)]
    return _mean([v[1] for v in darkest]), _mean([v[2] for v in darkest])


def extract_eye_movement(path) -> list:
    width, height, frames, rate = _read_clip(path)
    box = _box(width, height, CLIP_BANDS["eye"])
    points = [_dark_centre(f, width, box) for f in frames]
    scale = (box[2] - box[0]) or 1
    moves = [((b[0] - a[0]) / scale, (b[1] - a[1]) / scale) for a, b in zip(points, points[1:])]
    sizes = [math.hypot(dx, dy) for dx, dy in moves]
    _check_moves(sizes, "eye band")
    jumps = [n for n, size in enumerate(sizes) if size > JUMP_SIZE]
    sideways = sum(abs(moves[n][0]) for n in jumps)
    upways = sum(abs(moves[n][1]) for n in jumps)
    seconds = len(frames) / rate
    return [len(jumps) / seconds, 5 * _mean([sizes[n] for n in jumps]) if jumps else 0.0,
            2 * sideways / ((sideways + upways) or 1.0)] + _histogram([sizes[n] for n in jumps], JUMP_EDGES)


def extract_lip_motion(path) -> list:
    width, height, frames, rate = _read_clip(path)
    x0, y0, x1, y1 = _box(width, height, CLIP_BANDS["mouth"])
    area = (x1 - x0) * (y1 - y0)
    change = [sum(abs(a[y * width + x] - b[y * width + x]) for y in range(y0, y1) for x in range(x0, x1)) / area
              for a, b in zip(frames, frames[1:])]
    _check_moves(change, "mouth band")
    level = _mean(_region_means(width, height, frames, CLIP_BANDS["mouth"]))
    brightness = [v - level for v in _region_means(width, height, frames, CLIP_BANDS["mouth"])]
    return [_mean(change) / 10] + periodic_profile(brightness, rate, 0.5, min(6.0, rate / 2.2), 3)


def extract_face_blood_flow(path) -> list:
    width, height, frames, rate = _read_clip(path)
    series = _region_means(width, height, frames, CLIP_BANDS["skin"])
    _check_moves(series, "skin")
    return periodic_profile(series, rate, 0.7, min(4.0, rate / 2.2), 3)


def _motion(width, height, frames, band):
    x0, y0, x1, y1 = _box(width, height, band)
    area = (x1 - x0) * (y1 - y0)
    return [sum(abs(a[y * width + x] - b[y * width + x]) for y in range(y0, y1) for x in range(x0, x1)) / area
            for a, b in zip(frames, frames[1:])]


def _peaks(series):
    """Indices of local maxima above the series' mean."""
    level = _mean(series)
    return [n for n in range(1, len(series) - 1)
            if series[n] > level and series[n] >= series[n - 1] and series[n] > series[n + 1]]


def extract_chewing(path) -> list:
    width, height, frames, rate = _read_clip(path)
    left = _motion(width, height, frames, CLIP_BANDS["jaw_left"])
    right = _motion(width, height, frames, CLIP_BANDS["jaw_right"])
    both = [a + b for a, b in zip(left, right)]
    _check_moves(both, "jaw band")
    total = sum(left) + sum(right) or 1.0
    side = (sum(left) - sum(right)) / total
    ordered = sorted(both)
    median = ordered[len(ordered) // 2] or 1e-9
    pauses = sum(1 for v in both if v < CHEW_PAUSE * median) / len(both)
    jaw = [a + b for a, b in zip(_region_means(width, height, frames, CLIP_BANDS["jaw_left"]),
                                 _region_means(width, height, frames, CLIP_BANDS["jaw_right"]))]
    peaks = _peaks([v - _mean(jaw) for v in jaw])
    gaps = [(b - a) / rate for a, b in zip(peaks, peaks[1:])]
    regularity = (_spread(gaps) / _mean(gaps)) if len(gaps) > 1 else 1.0
    return [3 * side, 2 * pauses, regularity] + periodic_profile(jaw, rate, 0.5, min(3.0, rate / 2.2), 3)


# ------------------------------------------------------------------ sound
def _sound_spectrum(path, low, high, bands, min_seconds):
    try:
        wave = wave_tools.read_wave(path)
    except (OSError, wave_tools.WaveFormatError) as exc:
        raise ExperimentalSignalError(f"cannot read the recording: {exc}") from exc
    rate, samples = wave["sample_rate"], wave["samples"]
    if len(samples) < min_seconds * rate:
        raise ExperimentalSignalError(f"the recording is {len(samples) / rate:.2f} s; at least "
                                      f"{min_seconds} s is needed.")
    if not any(samples):
        raise ExperimentalSignalError("the recording is silent.")
    size = 1024 if rate >= 8000 else 512
    hop = size // 2
    total = [0.0] * (size // 2 + 1)
    frames = 0
    for start in range(0, max(1, len(samples) - size + 1), hop):
        spectrum = dsp.power_spectrum(dsp.apply_hamming_window([float(s) for s in samples[start:start + size]]),
                                      size)
        total = [t + s for t, s in zip(total, spectrum)]
        frames += 1
        if frames >= 400:
            break
    high = min(high, rate / 2 * 0.95)
    edges = [low * (high / low) ** (i / bands) for i in range(bands + 1)]
    powers = []
    for b in range(bands):
        lo_bin = int(edges[b] * size / rate)
        hi_bin = max(lo_bin + 1, int(edges[b + 1] * size / rate))
        powers.append(sum(total[lo_bin:hi_bin]) / (hi_bin - lo_bin))
    return samples, rate, _centred_log(powers)


def extract_heart_sound(path) -> list:
    samples, rate, spectrum = _sound_spectrum(path, 20.0, 800.0, 16, MIN_SECONDS["heart_sound"])
    step = max(1, int(rate / 50))
    envelope = [_mean([abs(s) for s in samples[i:i + step]]) for i in range(0, len(samples) - step, step)]
    return spectrum + periodic_profile(envelope, rate / step, 0.7, 3.0, 4)


def extract_ear_echo(path) -> list:
    return _sound_spectrum(path, 200.0, 7000.0, 24, MIN_SECONDS["ear_echo"])[2]


# ------------------------------------------------------------------ recordings
def extract_pulse_wave(path) -> list:
    _header, rows = read_table(path, 2, 32)
    times = [r[0] for r in rows]
    rate = _rate(times)
    signal = [r[1] for r in rows]
    if len(signal) / rate < MIN_SECONDS["pulse_wave"]:
        raise ExperimentalSignalError(f"the recording is under {MIN_SECONDS['pulse_wave']:.0f} seconds.")
    _check_moves(signal, "pulse")
    return periodic_profile(signal[:int(rate * 30)], rate, 0.7, min(3.5, rate / 2.2), 5)


def extract_brainwave(path) -> list:
    header, rows = read_table(path, 2, 64)
    rate = _rate([r[0] for r in rows])
    if len(rows) / rate < MIN_SECONDS["brainwave"]:
        raise ExperimentalSignalError(f"the recording is under {MIN_SECONDS['brainwave']:.0f} seconds.")
    channels = [[r[c] for r in rows[:int(rate * 30)]] for c in range(1, len(header))]
    profiles = [welch_bands(ch, rate, 1.0, min(40.0, rate / 2.2), 16, size=int(rate * 2))
                for ch in channels if _spread(ch) > 0]
    if not profiles:
        raise ExperimentalSignalError("no channel changes through the recording.")
    return [_mean([p[i] for p in profiles]) for i in range(16)]


def extract_grip_pressure(path) -> list:
    header, rows = read_table(path, 3, 16)
    rate = _rate([r[0] for r in rows])
    sensors = len(header) - 1
    means = [_mean([r[c] for r in rows]) for c in range(1, sensors + 1)]
    total = sum(abs(m) for m in means)
    if total <= 0:
        raise ExperimentalSignalError("no sensor reads any pressure.")
    spread = _resample([i / (sensors - 1) for i in range(sensors)], [m / total * sensors for m in means],
                       [i / (SENSOR_POINTS - 1) for i in range(SENSOR_POINTS)])
    squeeze = [sum(r[1:]) for r in rows]
    tremor = welch_bands(squeeze, rate, 1.0, min(20.0, rate / 2.2), 8, size=64) if _spread(squeeze) > 0 \
        else [0.0] * 8
    return spread + [0.25 * t for t in tremor]


BIOIMPEDANCE_GRID = [3 + 3 * i / (GRID_POINTS - 1) for i in range(GRID_POINTS)]      # log10 Hz, 1 kHz - 1 MHz
SKIN_GRID = [400 + 600 * i / (GRID_POINTS - 1) for i in range(GRID_POINTS)]          # nm


def extract_bioimpedance(path) -> list:
    _header, rows = read_table(path, 3, 6)
    if min(r[0] for r in rows) <= 0 or min(r[1] for r in rows) <= 0:
        raise ExperimentalSignalError("frequency and magnitude must be positive.")
    freqs = [math.log10(r[0]) for r in rows]
    magnitude = _resample(freqs, [math.log(r[1]) for r in rows], BIOIMPEDANCE_GRID)
    phase = _resample(freqs, [r[2] / 30.0 for r in rows], BIOIMPEDANCE_GRID)
    centre = _mean(magnitude)
    return [m - centre for m in magnitude] + [centre / 3] + phase


def extract_skin_spectrum(path) -> list:
    _header, rows = read_table(path, 2, 10)
    curve = _resample([r[0] for r in rows], [r[1] for r in rows], SKIN_GRID)
    spread = _spread(curve)
    if spread <= 0:
        raise ExperimentalSignalError("the reflectance does not change with wavelength.")
    centre = _mean(curve)
    return [(v - centre) / spread for v in curve]


def _histogram(values, edges):
    counts = [0.0] * (len(edges) + 1)
    for v in values:
        counts[sum(1 for e in edges if v >= e)] += 1
    total = sum(counts) or 1.0
    return [c / total for c in counts]


SPEED_EDGES = [50, 100, 200, 400, 700, 1100, 1700, 2600]              # pixels per second
TURN_EDGES = [0.005, 0.01, 0.02, 0.04, 0.08, 0.3]                     # radians per step
PAUSE_EDGES = [0.1, 0.2, 0.4, 0.8, 1.6]                              # seconds


def _pointer_profile(rows):
    times = [r[0] / 1000.0 for r in rows]
    _rate(times)
    speeds, turns, pauses = [], [], []
    heading = None
    for a, b in zip(rows, rows[1:]):
        dt = (b[0] - a[0]) / 1000.0
        dx, dy = b[1] - a[1], b[2] - a[2]
        dist = math.hypot(dx, dy)
        if dist < 0.5:
            pauses.append(dt)
            continue
        speeds.append(dist / dt)
        angle = math.atan2(dy, dx)
        if heading is not None:
            turn = abs((angle - heading + math.pi) % (2 * math.pi) - math.pi)
            turns.append(turn)
        heading = angle
    if len(speeds) < 4:
        raise ExperimentalSignalError("the pointer hardly moves in the recording.")
    return _histogram(speeds, SPEED_EDGES) + _histogram(turns, TURN_EDGES) + _histogram(pauses or [0.0],
                                                                                          PAUSE_EDGES)


def extract_mouse_dynamics(path) -> list:
    _header, rows = read_table(path, 3, 20)
    return _pointer_profile(rows)


def extract_touch_dynamics(path) -> list:
    _header, rows = read_table(path, 5, 20)
    profile = _pointer_profile(rows)
    pressures = [r[3] for r in rows]
    sizes = [r[4] for r in rows]
    return profile + _histogram(pressures, [0.2, 0.35, 0.5, 0.65, 0.8]) + \
        _histogram(sizes, [0.2, 0.35, 0.5, 0.65, 0.8])


_EXTRACT = {
    "blink_pattern": (extract_blink_pattern, 3 + SPECTRUM_BANDS),
    "eye_movement": (extract_eye_movement, 3 + 6),
    "lip_motion": (extract_lip_motion, 1 + 1 + 2 * 3),
    "face_blood_flow": (extract_face_blood_flow, 1 + 2 * 3),
    "chewing": (extract_chewing, 3 + 1 + 2 * 3),
    "heart_sound": (extract_heart_sound, 16 + 1 + 3 * 3),
    "ear_echo": (extract_ear_echo, 24),
    "pulse_wave": (extract_pulse_wave, 1 + 4 * 3),
    "brainwave": (extract_brainwave, 16),
    "grip_pressure": (extract_grip_pressure, SENSOR_POINTS + 8),
    "bioimpedance": (extract_bioimpedance, 2 * GRID_POINTS + 1),
    "skin_spectrum": (extract_skin_spectrum, GRID_POINTS),
    "mouse_dynamics": (extract_mouse_dynamics, 9 + 7 + 6),
    "touch_dynamics": (extract_touch_dynamics, 9 + 7 + 6 + 6 + 6),
}

def guarded(compare):
    """``compare`` made safe for any two templates: different lengths, a
    non-number, a non-finite value or values too large to compare score
    0.0, and the score is kept in
    [0, 1]. Templates come out of sealed storage, so a damaged one must
    lower the score, never raise or return NaN."""
    def safe(vector_a, vector_b) -> float:
        try:
            if len(vector_a) != len(vector_b) or not vector_a:
                return 0.0
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in list(vector_a) + list(vector_b)):
                return 0.0
        except TypeError:
            return 0.0
        try:
            score = compare(vector_a, vector_b)
        except (OverflowError, ZeroDivisionError):        # values too large to square
            return 0.0
        return min(1.0, max(0.0, score)) if math.isfinite(score) else 0.0
    safe.__name__ = getattr(compare, "__name__", "compare")
    return safe


# What each CSV recording holds, for command-line help and file pickers.
COLUMNS = {
    "pulse_wave": "time_s,value", "brainwave": "time_s,<channel>...", "grip_pressure": "time_s,<sensor>...",
    "bioimpedance": "frequency_hz,magnitude_ohm,phase_deg", "skin_spectrum": "wavelength_nm,reflectance",
    "mouse_dynamics": "t_ms,x,y[,buttons]", "touch_dynamics": "t_ms,x,y,pressure,size",
    "body_odor": "time_s,<sensor>... (electronic nose)",
}

READERS = {m: (extract, guarded(_distance_compare(SCALES[m])), length) for m, (extract, length) in _EXTRACT.items()}
READERS["body_odor"] = (breath_features.extract_from_file, breath_features.compare,
                        breath_features.FEATURE_VECTOR_LENGTH)
