"""
File: biometrics/samples/record_samples.py

Purpose
-------
Synthetic recordings for the sensor and behaviour modalities added in
1.12.0 -- signature, keystroke, DNA, saliva and breath -- and the ECG added
in 1.19.0, written in the same CSV formats their extractors read, so each can
be tried and tested without a pen tablet, a key logger, a laboratory, a
spectrometer, an electronic nose or a heart monitor.

Public interface:
- class RecordSampleError(ValueError) -- Raised on invalid parameters.
- generate_signature_rows(seed, capture=0, timing_seed=None) /
  write_signature_sample(path, seed, capture=0) -- ``t_ms,x,y,pressure``.
- generate_keystroke_rows(seed, capture=0, phrase=KEYSTROKE_PHRASE) /
  write_keystroke_sample(...) -- ``key,down_ms,up_ms``.
- generate_dna_profile(seed, capture=0, source="saliva swab") /
  write_dna_sample(...) -- ``locus,allele_1,allele_2``.
- generate_saliva_spectrum(seed, capture=0) / write_saliva_sample(...) --
  ``wavenumber_cm1,intensity``.
- generate_breath_trace(seed, capture=0, rows=60) / write_breath_sample(...)
  -- ``time_s,MOX_1,...,MOX_8``.
- generate_ecg_trace(seed, capture=0, seconds=12) / write_ecg_sample(...) --
  ``time_s,ecg_mv`` at ECG_RATE_HZ (250).

Design notes:

As in body_samples.py, the seed is the person and ``capture`` > 0 is a
deterministic re-capture with realistic differences: a signature larger,
slanted or faster; typing on another day; a DNA re-test that leaves a few
loci untyped; saliva with different peak strengths, background and
calibration; a breath that is deeper or shallower, with a slightly different
compound mix and sensor drift. ``timing_seed`` writes one person's signature
shape at another person's pace -- a traced forgery for tests.

The DNA alleles are drawn evenly from 6 to 30 repeats with occasional
microvariants, not from population frequencies, and the loci are named after
the standard forensic set only so the file format is realistic. The saliva
peaks, breath compounds and heartbeat wave shapes are invented. No real person's data is involved.

Communication / relationships
-----------------------------
Standard library: math, random.
Imported by:
- biometrics/samples/sample_generator.py (SAMPLE_FILES)
Covered by tests: biometrics/tests/test_record_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- SIGNATURE_RATE_HZ = 100 -- Pen samples per second.
- KEYSTROKE_PHRASE = "brisart identity tools" -- Default typed phrase.
- SALIVA_START_CM = 400.0 / SALIVA_END_CM = 1800.0 -- Spectrum range,
  sampled every 1.5 cm-1.
- BREATH_SENSORS -- Eight metal-oxide sensor columns, MOX_1 to MOX_8.

Edge cases
----------
- Every generator raises RecordSampleError: "seed must be a non-empty
  string." and "capture must be a whole number of at least 0."
- generate_keystroke_rows() raises RecordSampleError for an empty phrase or
  one containing a comma (the CSV separator).
- generate_breath_trace() raises RecordSampleError when rows is under 24.

Known limitations
-----------------
- Synthetic only; benchmark numbers from these recordings say nothing about
  real people. In particular the saliva and breath generators assume a stable
  personal pattern that real samples may not have.

Examples
--------
::

    from biometrics.samples import record_samples
    record_samples.write_dna_sample("alice_dna.csv", "alice")
    forged = record_samples.generate_signature_rows("alice", 1, timing_seed="mallory")
"""

import math
import random

SIGNATURE_RATE_HZ = 100
KEYSTROKE_PHRASE = "brisart identity tools"


class RecordSampleError(ValueError):
    """Raised on invalid record-sample parameters."""


def _rng(seed: str, salt: str) -> random.Random:
    if not isinstance(seed, str) or not seed:
        raise RecordSampleError("seed must be a non-empty string.")
    return random.Random(f"{salt}:{seed}")


def _capture_rng(seed: str, salt: str, capture: int) -> random.Random:
    if isinstance(capture, bool) or not isinstance(capture, int) or capture < 0:
        raise RecordSampleError("capture must be a whole number of at least 0.")
    return random.Random(f"{salt}:{seed}:capture:{capture}")


def _write(path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


# ---------------------------------------------------------------- signature
def _signature_shape(seed: str) -> list:
    rng = _rng(seed, "signature-shape")
    strokes = []
    for index in range(rng.randint(2, 3)):
        strokes.append({
            "x0": index * 1.6 + rng.uniform(-0.2, 0.2), "run": rng.uniform(1.0, 1.8),
            "ax": [(rng.uniform(0.05, 0.35) / k, rng.uniform(0, 2 * math.pi), k) for k in range(2, 6)],
            "ay": [(rng.uniform(0.2, 0.7) / k ** 0.7, rng.uniform(0, 2 * math.pi), k) for k in range(1, 6)],
        })
    return strokes


def _signature_timing(seed: str, strokes: int) -> dict:
    rng = _rng(seed, "signature-timing")
    return {
        "durations": [rng.uniform(0.45, 1.1) for _ in range(strokes)],
        "gaps": [rng.uniform(0.08, 0.3) for _ in range(strokes)],
        "rhythm": [(rng.uniform(0.2, 0.6), rng.randint(2, 6), rng.uniform(0, 2 * math.pi)) for _ in range(strokes)],
        "pressure": [(rng.uniform(0.45, 0.75), rng.uniform(0.1, 0.25), rng.randint(1, 4)) for _ in range(strokes)],
    }


def generate_signature_rows(seed: str, capture: int = 0, timing_seed: str = None) -> str:
    """A pen-tablet recording of a synthetic signature as CSV text.

    Columns are ``t_ms,x,y,pressure``; pressure 0 marks the pen lifted
    between strokes. The seed sets the shape and, unless ``timing_seed`` is
    given, the writing rhythm; passing another person's seed as
    ``timing_seed`` imitates a forger tracing the shape at their own pace.
    ``capture`` > 0 changes size, slant, position, speed and adds small shape
    wobble, the way two signatures by one person differ.
    """
    shape = _signature_shape(seed)
    timing = _signature_timing(timing_seed or seed, len(shape))
    cap = _capture_rng(seed + "|" + (timing_seed or ""), "signature", capture)
    varied = capture > 0
    scale = cap.uniform(0.9, 1.1) if varied else 1.0
    slant = math.radians(cap.uniform(-3, 3)) if varied else 0.0
    speed = cap.uniform(0.9, 1.1) if varied else 1.0
    wobble = [(cap.uniform(-0.04, 0.04), cap.uniform(0, 2 * math.pi)) for _ in range(4)] if varied else []
    origin = (cap.uniform(250, 350), cap.uniform(450, 550)) if varied else (300.0, 500.0)
    lines = ["t_ms,x,y,pressure"]
    t = 0.0
    step = 1.0 / SIGNATURE_RATE_HZ
    for index, stroke in enumerate(shape):
        duration = timing["durations"][index] / speed
        amp, freq, phase = timing["rhythm"][index]
        # time spent per unit of path parameter s follows the person's rhythm
        weights = [1 + amp * math.sin(2 * math.pi * freq * k / 200 + phase) for k in range(200)]
        total = sum(weights)
        cumulative, acc = [], 0.0
        for wgt in weights:
            acc += wgt / total
            cumulative.append(acc)
        elapsed = 0.0
        position = 0
        while elapsed <= duration:
            fraction = elapsed / duration
            while position < 199 and cumulative[position] < fraction:
                position += 1
            s = position / 199
            x = stroke["x0"] + stroke["run"] * s + sum(a * math.sin(2 * math.pi * k * s + p) for a, p, k in stroke["ax"])
            y = sum(a * math.sin(2 * math.pi * k * s + p) for a, p, k in stroke["ay"])
            for a, p in wobble:
                x += a * math.sin(2 * math.pi * s + p)
                y += a * math.cos(3 * math.pi * s + p)
            rx = math.cos(slant) * x - math.sin(slant) * y
            ry = math.sin(slant) * x + math.cos(slant) * y
            p_base, p_amp, p_freq = timing["pressure"][index]
            pressure = p_base + p_amp * math.sin(math.pi * p_freq * s)
            if varied:
                pressure += cap.gauss(0, 0.02)
            lines.append(f"{t * 1000:.0f},{origin[0] + 100 * scale * rx:.1f},"
                         f"{origin[1] - 100 * scale * ry:.1f},{max(0.01, min(1.0, pressure)):.3f}")
            elapsed += step
            t += step
        gap = timing["gaps"][index] / speed
        lines.append(f"{t * 1000:.0f},0,0,0")
        t += gap
    return "\n".join(lines) + "\n"


def write_signature_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic signature recording as a CSV file."""
    _write(path, generate_signature_rows(seed, capture))


# ---------------------------------------------------------------- keystroke
def generate_keystroke_rows(seed: str, capture: int = 0, phrase: str = KEYSTROKE_PHRASE) -> str:
    """Key-press timings of a synthetic person typing ``phrase``, as CSV text.

    Columns are ``key,down_ms,up_ms``; a space is written as ``space``. The
    seed sets the person's overall pace, how long they hold each key and how
    quickly they move between particular pairs of keys; ``capture`` > 0 adds
    the session-to-session variation of real typing.
    """
    if not isinstance(phrase, str) or not phrase or "," in phrase:
        raise RecordSampleError("phrase must be non-empty and contain no commas.")
    person = _rng(seed, "keystroke")
    pace = person.uniform(0.75, 1.35)
    hold = person.uniform(70, 125)
    cap = _capture_rng(seed, "keystroke", capture)
    varied = capture > 0
    session = cap.uniform(0.93, 1.07) if varied else 1.0
    lines = ["key,down_ms,up_ms"]
    t = 0.0
    previous = None
    for char in phrase:
        key_rng = random.Random(f"keystroke-key:{seed}:{char}")
        dwell = hold * key_rng.uniform(0.75, 1.3)
        if previous is not None:
            pair_rng = random.Random(f"keystroke-pair:{seed}:{previous}{char}")
            flight = pace * pair_rng.uniform(90, 260)
            if varied:
                flight *= session * math.exp(cap.gauss(0, 0.10))
            t += flight
        if varied:
            dwell *= math.exp(cap.gauss(0, 0.10))
        key = "space" if char == " " else char
        lines.append(f"{key},{t:.0f},{t + dwell:.0f}")
        previous = char
    return "\n".join(lines) + "\n"


def write_keystroke_sample(path, seed: str, capture: int = 0) -> None:
    """Write synthetic keystroke timings as a CSV file."""
    _write(path, generate_keystroke_rows(seed, capture))


# ---------------------------------------------------------------- DNA
_DNA_LOCI = (
    "CSF1PO", "D3S1358", "D5S818", "D7S820", "D8S1179", "D13S317", "D16S539",
    "D18S51", "D21S11", "FGA", "TH01", "TPOX", "vWA", "D1S1656", "D2S441",
    "D2S1338", "D10S1248", "D12S391", "D19S433", "D22S1045",
    "Penta D", "Penta E", "SE33",
)


def _dna_genotype(seed: str) -> dict:
    rng = _rng(seed, "dna")
    genotype = {}
    for locus in _DNA_LOCI:
        alleles = []
        for _ in range(2):
            value = float(rng.randint(6, 30))
            if rng.random() < 0.08:
                value += rng.choice((0.1, 0.2, 0.3))
            alleles.append(round(value, 1))
        genotype[locus] = sorted(alleles)
    genotype["Amelogenin"] = ["X", rng.choice(("X", "Y"))]
    return genotype


def generate_dna_profile(seed: str, capture: int = 0, source: str = "saliva swab") -> str:
    """A synthetic STR profile report as text: ``locus,allele_1,allele_2`` lines.

    The seed sets the genotype. ``capture`` 0 types every locus; any other
    value is a deterministic re-test of the same person that leaves a few
    loci untyped, as a weaker sample would. Allele values are drawn evenly
    from 6 to 30 repeats, not from population frequencies.
    """
    genotype = _dna_genotype(seed)
    cap = _capture_rng(seed, "dna", capture)
    skipped = set(cap.sample(_DNA_LOCI, cap.randint(1, 4))) if capture > 0 else set()
    lines = [f"# synthetic STR profile, sample source: {source}", "locus,allele_1,allele_2"]
    for locus, alleles in genotype.items():
        if locus in skipped:
            continue
        text = [f"{a:g}" if isinstance(a, float) else a for a in alleles]
        lines.append(f"{locus},{text[0]},{text[1]}")
    return "\n".join(lines) + "\n"


def write_dna_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic STR profile as a CSV file."""
    _write(path, generate_dna_profile(seed, capture))


# ---------------------------------------------------------------- saliva
SALIVA_START_CM = 400.0
SALIVA_END_CM = 1800.0
_SALIVA_SHARED_PEAKS = [
    (480 + i * 62 + (17 if i % 3 == 0 else 0), 7 + (i % 4) * 2) for i in range(21)
]


def generate_saliva_spectrum(seed: str, capture: int = 0) -> str:
    """A synthetic Raman-style saliva spectrum as CSV text: ``wavenumber,intensity``.

    Every person shares the same peak positions; the seed sets how strong
    each is, plus a few peaks of their own. ``capture`` > 0 changes peak
    strengths by up to about 15% (diet, hydration, time of day), adds a
    different fluorescence background, a small wavenumber calibration shift
    and detector noise.
    """
    person = _rng(seed, "saliva")
    strengths = [math.exp(person.gauss(0, 0.45)) * 100 for _ in _SALIVA_SHARED_PEAKS]
    own = [(person.uniform(450, 1750), person.uniform(6, 12), person.uniform(30, 90)) for _ in range(5)]
    cap = _capture_rng(seed, "saliva", capture)
    varied = capture > 0
    drift = cap.uniform(-2.0, 2.0) if varied else 0.0
    background = [cap.uniform(200, 600), cap.uniform(-0.3, 0.3), cap.uniform(-1e-4, 1e-4)] if varied else [400, 0, 0]
    today = [s * math.exp(cap.gauss(0, 0.12)) if varied else s for s in strengths]
    lines = ["wavenumber_cm1,intensity"]
    position = SALIVA_START_CM
    while position <= SALIVA_END_CM:
        value = background[0] + background[1] * (position - 1100) + background[2] * (position - 1100) ** 2
        for (centre, width), strength in zip(_SALIVA_SHARED_PEAKS, today):
            value += strength * math.exp(-((position - centre - drift) ** 2) / (2 * width * width))
        for centre, width, strength in own:
            value += strength * math.exp(-((position - centre - drift) ** 2) / (2 * width * width))
        if varied:
            value += cap.gauss(0, 3)
        lines.append(f"{position:.1f},{value:.2f}")
        position += 1.5
    return "\n".join(lines) + "\n"


def write_saliva_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic saliva spectrum as a CSV file."""
    _write(path, generate_saliva_spectrum(seed, capture))


# ---------------------------------------------------------------- breath
BREATH_SENSORS = ("MOX_1", "MOX_2", "MOX_3", "MOX_4", "MOX_5", "MOX_6", "MOX_7", "MOX_8")
_BREATH_COMPOUNDS = 6


def generate_breath_trace(seed: str, capture: int = 0, rows: int = 60) -> str:
    """A synthetic electronic-nose recording of one exhalation as CSV text.

    Columns are ``time_s`` then one resistance reading per metal-oxide
    sensor. The first quarter is clean air (the baseline); the exhaled
    breath then lowers each sensor's resistance by an amount set by the
    sensor's sensitivity (the same array for everyone) and the person's mix
    of volatile compounds (from the seed). ``capture`` > 0 changes how hard
    the person breathes (overall strength), their compound mix by up to 20%
    (day-to-day variation), sensor drift and noise.
    """
    if isinstance(rows, bool) or not isinstance(rows, int) or rows < 24:
        raise RecordSampleError("rows must be at least 24.")
    person = _rng(seed, "breath")
    mix = [person.uniform(0.2, 1.0) ** 2 for _ in range(_BREATH_COMPOUNDS)]
    array = random.Random("breath-sensor-array")
    sensitivity = [[array.uniform(0.0, 1.0) ** 2 for _ in range(_BREATH_COMPOUNDS)] for _ in BREATH_SENSORS]
    baseline = [array.uniform(80, 200) for _ in BREATH_SENSORS]
    cap = _capture_rng(seed, "breath", capture)
    varied = capture > 0
    strength = cap.uniform(0.6, 1.5) if varied else 1.0
    today = [m * (cap.uniform(0.85, 1.15) if varied else 1.0) for m in mix]
    drift = [cap.uniform(-0.02, 0.02) if varied else 0.0 for _ in BREATH_SENSORS]
    noise = 0.006 if varied else 0.003
    lines = ["time_s," + ",".join(BREATH_SENSORS)]
    onset = rows // 4
    for k in range(rows):
        if k < onset:
            exposure = 0.0
        else:
            exposure = (1 - math.exp(-(k - onset) / 4.0)) * math.exp(-max(0, k - onset - 25) / 12.0)
        values = []
        for i in range(len(BREATH_SENSORS)):
            response = sum(s * m for s, m in zip(sensitivity[i], today)) * strength * exposure * 0.5
            values.append(baseline[i] * (1 - response + drift[i] * k / rows + cap.gauss(0, noise)))
        lines.append(f"{k * 0.5:.1f}," + ",".join(f"{v:.3f}" for v in values))
    return "\n".join(lines) + "\n"


def write_breath_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic electronic-nose breath recording as a CSV file."""
    _write(path, generate_breath_trace(seed, capture))


# ---------------------------------------------------------------- ECG (heartbeat)
ECG_RATE_HZ = 250
ECG_SECONDS = 12


def _ecg_model(seed: str) -> dict:
    rng = _rng(seed, "ecg")
    j = rng.uniform
    # (centre in seconds from the R peak, width in seconds, amplitude in mV) for P, Q, R, S, T
    waves = [(j(-0.22, -0.15), j(0.020, 0.032), j(0.08, 0.22)),
             (j(-0.045, -0.025), j(0.008, 0.014), -j(0.05, 0.25)),
             (0.0, j(0.009, 0.016), j(0.8, 1.8)),
             (j(0.025, 0.045), j(0.008, 0.016), -j(0.10, 0.45)),
             (j(0.22, 0.32), j(0.035, 0.060), j(0.15, 0.45))]
    return {"waves": waves, "heart_rate": j(55, 85)}


def generate_ecg_trace(seed: str, capture: int = 0, seconds: float = ECG_SECONDS) -> str:
    """A synthetic single-lead ECG as CSV text: ``time_s,ecg_mv`` at ECG_RATE_HZ.

    Each heartbeat is a sum of five Gaussian waves (P, Q, R, S, T) whose
    timing, width and height are set by the seed. ``capture`` > 0 changes the
    heart rate by up to 12% (with the T wave moving closer at faster rates, as
    it does), overall amplitude by up to 20%, each wave by up to 6%, and adds
    beat-to-beat variation, baseline wander and noise.
    """
    m = _ecg_model(seed)
    cap = _capture_rng(seed, "ecg", capture)
    varied = capture > 0
    rate = m["heart_rate"] * (cap.uniform(0.88, 1.12) if varied else 1.0)
    gain = cap.uniform(0.8, 1.2) if varied else 1.0
    waves = [(c * (math.sqrt(m["heart_rate"] / rate) if c > 0.1 else 1.0),
              w, a * gain * (cap.uniform(0.94, 1.06) if varied else 1.0)) for c, w, a in m["waves"]]
    wander_f, wander_a = (cap.uniform(0.15, 0.4), cap.uniform(0.02, 0.12)) if varied else (0.25, 0.03)
    noise = 0.02 if varied else 0.008
    beats = []
    t = cap.uniform(0.2, 0.6)
    while t < seconds + 1:
        beats.append(t)
        t += 60.0 / rate * (cap.uniform(0.96, 1.04) if varied else 1.0)
    lines = ["time_s,ecg_mv"]
    count = int(seconds * ECG_RATE_HZ)
    for k in range(count):
        time = k / ECG_RATE_HZ
        value = wander_a * math.sin(2 * math.pi * wander_f * time) + cap.gauss(0, noise)
        for beat in beats:
            offset = time - beat
            if -0.4 < offset < 0.6:
                for c, w, a in waves:
                    value += a * math.exp(-((offset - c) ** 2) / (2 * w * w))
        lines.append(f"{time:.4f},{value:.4f}")
    return "\n".join(lines) + "\n"


def write_ecg_sample(path, seed: str, capture: int = 0) -> None:
    """Write a synthetic single-lead ECG recording as a CSV file."""
    _write(path, generate_ecg_trace(seed, capture))
