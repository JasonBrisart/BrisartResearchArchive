"""
Brisart Audio Analyzer — frame features: loudness and voice timbre (MFCC).

Purpose:
    Cuts mono audio into short overlapping frames and measures, per frame, its
    level in dBFS and, for frames loud enough to possibly be speech, 12
    mel-frequency cepstral coefficients (MFCC) — the standard compact
    description of a voice's timbre. Pure Python, including the FFT.

Communication / relationships:
    Used by listening/listen.py (recordings) and listening/voices.py (reference
    clips), so both are described identically and can be compared.

Settings / parameters:
    HOP_SECONDS — frame step (25 ms, 40 frames per second).
    Frame length — the largest power of two within 40 ms at the sample rate
    (1024 at 44.1/48 kHz, 512 at 16–24 kHz, 256 at 8 kHz), Hann windowed.
    MEL_BANDS — 24 triangular bands from LOW_HZ (100 Hz) to HIGH_HZ (5000 Hz, or
    95 % of Nyquist for 8 kHz audio). The top is kept at 5 kHz on purpose: low-bitrate
    MP3s and phone-quality guests lose the highs, and comparing voices on a band
    every recording still has makes matching far more stable.
    MFCC_GATE_DB — frames quieter than −55 dBFS skip the FFT (silence never
    needs a timbre description).

Edge cases:
    Audio shorter than one frame yields no frames. Digital silence is reported
    as −120 dBFS rather than −infinity.

Known limitations:
    Pure-Python FFT costs about 1 ms per frame; sampled listening keeps this
    to a few seconds per recording.

Examples:
    fx = FeatureExtractor(22050)
    for offset, db, mfcc in fx.frames(samples):
        ...
"""

import cmath
import math
from operator import mul

HOP_SECONDS = 0.025
MEL_BANDS = 24
MFCC_COUNT = 12
LOW_HZ, HIGH_HZ = 100.0, 5000.0
MFCC_GATE_DB = -55.0
SILENCE_DB = -120.0


def _mel(hz):
    return 2595 * math.log10(1 + hz / 700)


def _hz(mel):
    return 700 * (10 ** (mel / 2595) - 1)


class FeatureExtractor:
    def __init__(self, rate):
        self.rate = rate
        n = 256
        while n * 2 <= 0.04 * rate:
            n *= 2
        self.n, self.half = n, n // 2
        self.hop = max(1, int(round(rate * HOP_SECONDS)))
        self.window = [0.5 - 0.5 * math.cos(2 * math.pi * i / n) for i in range(n)]
        m = self.half
        bits = m.bit_length() - 1
        self.order = [int(format(i, f"0{bits}b")[::-1], 2) for i in range(m)]
        self.stages = []
        size = 2
        while size <= m:
            self.stages.append((size, [cmath.exp(-2j * math.pi * k / size) for k in range(size // 2)]))
            size *= 2
        self.split = [cmath.exp(-2j * math.pi * k / n) for k in range(m + 1)]
        self.filters = self._mel_filters()
        self.dct = [[math.cos(math.pi * c * (b + 0.5) / MEL_BANDS) for b in range(MEL_BANDS)]
                    for c in range(1, MFCC_COUNT + 1)]

    def _mel_filters(self):
        top = min(HIGH_HZ, 0.95 * self.rate / 2)
        points = [_hz(_mel(LOW_HZ) + (_mel(top) - _mel(LOW_HZ)) * i / (MEL_BANDS + 1)) for i in range(MEL_BANDS + 2)]
        bins = [p * self.n / self.rate for p in points]
        filters = []
        for b in range(MEL_BANDS):
            left, centre, right = bins[b], bins[b + 1], bins[b + 2]
            first = int(math.floor(left)) + 1
            weights = []
            for k in range(first, int(math.ceil(right))):
                weight = (k - left) / (centre - left) if k <= centre else (right - k) / (right - centre)
                weights.append(max(weight, 0.0))
            if not any(weights):
                first, weights = int(round(centre)), [1.0]
            filters.append((first, weights))
        return filters

    def power_spectrum(self, frame):
        """|X[k]|² for k = 0..n/2 of a real frame of length n."""
        m = self.half
        z = [complex(frame[2 * i], frame[2 * i + 1]) for i in range(m)]
        a = [z[i] for i in self.order]
        for size, twiddles in self.stages:
            half = size // 2
            for start in range(0, m, size):
                for k in range(half):
                    i, j = start + k, start + k + half
                    v = a[j] * twiddles[k]
                    u = a[i]
                    a[i], a[j] = u + v, u - v
        out = []
        split = self.split
        for k in range(m + 1):
            zk = a[k % m]
            zc = a[(m - k) % m].conjugate()
            even = (zk + zc) * 0.5
            odd = (zk - zc) * -0.5j
            x = even + split[k] * odd
            out.append(x.real * x.real + x.imag * x.imag)
        return out

    def mfcc(self, frame):
        windowed = list(map(mul, frame, self.window))
        power = self.power_spectrum(windowed)
        energies = []
        for first, weights in self.filters:
            energies.append(math.log(sum(map(mul, weights, power[first:first + len(weights)])) + 1e-10))
        return [sum(map(mul, row, energies)) for row in self.dct]

    def frames(self, samples):
        """Yield (offset_seconds, level_db, mfcc_or_None) for each frame."""
        n, hop, rate = self.n, self.hop, self.rate
        for start in range(0, len(samples) - n + 1, hop):
            frame = samples[start:start + n]
            energy = sum(map(mul, frame, frame)) / n
            db = 10 * math.log10(energy) if energy > 1e-12 else SILENCE_DB
            yield start / rate, db, (self.mfcc(frame) if db >= MFCC_GATE_DB else None)
