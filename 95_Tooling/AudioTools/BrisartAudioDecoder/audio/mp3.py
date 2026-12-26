"""
Brisart Audio Decoder — pure-Python MP3 (MPEG-1/2/2.5 Layer III) decoder.

Purpose:
    Decodes MP3 files to mono floating-point audio without any third-party
    code: frame sync, side information, the bit reservoir, scale factors, Huffman
    decoding, requantization, joint/intensity stereo, alias reduction, IMDCT and
    the polyphase synthesis filterbank. Can decode everything, or only spans of
    each period ("listen to 15 s of every minute") while still walking every
    frame header, so timestamps stay exact.

Communication / relationships:
    Built from tables in audio/mp3_tables.py; ID3 tags read by audio/tags.py.
    Opened through audio/source.py.

Settings / parameters:
    Output is the average of the channels (mono), float in [-1, 1].
    spans(span, period, bandwidth) — seconds decoded per period (span ≥ period
    decodes everything). With a bandwidth, subbands above it are not synthesized,
    and when the bandwidth is at most a quarter of the sample rate only every
    second output sample is computed, so output_rate() is half the file's rate.
    WARMUP_FRAMES — frames decoded and discarded before each span so the bit
    reservoir, IMDCT overlap and synthesis history are valid when output starts.

Edge cases:
    ID3v2 tags (including ones repeated mid-file) and junk between frames are
    skipped by re-syncing on two consecutive valid headers. A frame whose bit
    reservoir points before the available data (first frames, or after a damaged
    region) outputs silence and is counted in `damaged_frames`. Corrupt Huffman
    data in one granule zeroes that granule instead of stopping the file.
    Xing/Info header frames decode as the silence they contain.
    Joint stereo frames that use mid/side only decode the mid channel, which is
    exact for the mono mix when both channels share block types.

Known limitations:
    Layer I and Layer II (.mp2) and free-format bitrates are rejected with a
    clear error. Intensity stereo is implemented from the standard but was not
    verified against real files: the encoders available for testing never emit it.
    Decoding everything costs about a quarter of real time on one core (measured
    on 44.1 kHz stereo); sampled listening costs proportionally less. The LAME
    gapless header is not applied, so timestamps include the encoder delay
    (about 50 ms).

Examples:
    source = Mp3Source.open("ep12.mp3")
    for start, samples in source.spans(15, 60):
        ...
"""

import math
import mmap
from operator import add, mul

from audio.mp3_tables import BIG_VALUE_CODES, COUNT1_A_CODES, LINBITS, SYNTH_WINDOW_HALF
from audio.tags import id3v2_size, read_id3


class Mp3Error(Exception):
    """Raised when a file is not decodable MP3 Layer III."""


WARMUP_FRAMES = 2
RESERVOIR_KEEP = 4096
BITRATES = {
    True: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),
    False: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160),
}
SAMPLE_RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}
_LONG_LSF = (0, 6, 12, 18, 24, 30, 36, 44, 54, 66, 80, 96, 116, 140, 168, 200, 238, 284, 336, 396, 464, 522, 576)
SFB_LONG = {
    44100: (0, 4, 8, 12, 16, 20, 24, 30, 36, 44, 52, 62, 74, 90, 110, 134, 162, 196, 238, 288, 342, 418, 576),
    48000: (0, 4, 8, 12, 16, 20, 24, 30, 36, 42, 50, 60, 72, 88, 106, 128, 156, 190, 230, 276, 330, 384, 576),
    32000: (0, 4, 8, 12, 16, 20, 24, 30, 36, 44, 54, 66, 82, 102, 126, 156, 194, 240, 296, 364, 448, 550, 576),
    22050: _LONG_LSF,
    24000: (0, 6, 12, 18, 24, 30, 36, 44, 54, 66, 80, 96, 114, 136, 162, 194, 232, 278, 332, 394, 464, 540, 576),
    16000: _LONG_LSF, 11025: _LONG_LSF, 12000: _LONG_LSF,
    8000: (0, 12, 24, 36, 48, 60, 72, 88, 108, 132, 160, 192, 232, 280, 336, 400, 476, 566, 568, 570, 572, 574, 576),
}
_SHORT_LOW = (0, 4, 8, 12, 18, 26, 36, 48, 62, 80, 104, 134, 174, 192)
SFB_SHORT = {
    44100: (0, 4, 8, 12, 16, 22, 30, 40, 52, 66, 84, 106, 136, 192),
    48000: (0, 4, 8, 12, 16, 22, 28, 38, 50, 64, 80, 100, 126, 192),
    32000: (0, 4, 8, 12, 16, 22, 30, 42, 58, 78, 104, 138, 180, 192),
    22050: (0, 4, 8, 12, 18, 24, 32, 42, 56, 74, 100, 132, 174, 192),
    24000: (0, 4, 8, 12, 18, 26, 36, 48, 62, 80, 104, 136, 180, 192),
    16000: _SHORT_LOW, 11025: _SHORT_LOW, 12000: _SHORT_LOW,
    8000: (0, 8, 16, 24, 36, 52, 72, 96, 124, 160, 162, 164, 166, 192),
}
PRETAB = (0,) * 11 + (1, 1, 1, 1, 2, 2, 3, 3, 3, 2, 0)
SLEN = ((0, 0), (0, 1), (0, 2), (0, 3), (3, 0), (1, 1), (1, 2), (1, 3),
        (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3), (4, 2), (4, 3))
LSF_SFB_COUNTS = (
    ((6, 5, 5, 5), (9, 9, 9, 9), (6, 9, 9, 9)),
    ((6, 5, 7, 3), (9, 9, 12, 6), (6, 9, 12, 6)),
    ((11, 10, 0, 0), (18, 18, 0, 0), (15, 18, 0, 0)),
    ((7, 7, 7, 0), (12, 12, 12, 0), (6, 15, 12, 0)),
    ((6, 6, 6, 3), (12, 9, 9, 6), (6, 12, 9, 6)),
    ((8, 8, 5, 0), (15, 12, 9, 0), (6, 18, 9, 0)),
)
POW43 = [i ** (4.0 / 3.0) for i in range(8207)]
SQRT_HALF = math.sqrt(0.5)


def _huffman_table(codes, size, quad=False):
    table = {}
    for index, code in enumerate(codes.split()):
        if quad:
            table[code] = ((index >> 3) & 1, (index >> 2) & 1, (index >> 1) & 1, index & 1)
        else:
            table[code] = (index // size, index % size)
    fast = {}
    for code, symbol in table.items():
        if len(code) <= 8:
            pad = 8 - len(code)
            for tail in range(1 << pad):
                fast[code + (format(tail, f"0{pad}b") if pad else "")] = (symbol, len(code))
    lengths = sorted({len(code) for code in table})
    return table, fast, lengths[0], lengths[-1]


_BASE = {n: _huffman_table(codes, size) for n, (size, codes) in BIG_VALUE_CODES.items()}
HUFFMAN = [None] * 32
for _n in range(1, 32):
    _source = 16 if 16 <= _n <= 23 else 24 if _n >= 24 else _n
    if _source in _BASE:
        HUFFMAN[_n] = (_BASE[_source], LINBITS.get(_n, 0))
COUNT1_A = _huffman_table(COUNT1_A_CODES, 0, quad=True)
COUNT1_B = _huffman_table(" ".join(format(15 - i, "04b") for i in range(16)), 0, quad=True)

COS36 = [[math.cos(math.pi / 72 * (2 * i + 19) * (2 * k + 1)) for k in range(18)] for i in range(36)]
COS12 = [[math.cos(math.pi / 24 * (2 * i + 7) * (2 * k + 1)) for k in range(6)] for i in range(12)]
_SINE36 = [math.sin(math.pi / 36 * (i + 0.5)) for i in range(36)]
_SINE12 = [math.sin(math.pi / 12 * (i + 0.5)) for i in range(12)]
WINDOWS = {
    0: _SINE36,
    1: _SINE36[:18] + [1.0] * 6 + _SINE12[6:12] + [0.0] * 6,
    3: [0.0] * 6 + _SINE12[0:6] + [1.0] * 6 + _SINE36[18:],
}
ALIAS_C = (-0.6, -0.535, -0.33, -0.185, -0.095, -0.041, -0.0142, -0.0037)
ALIAS_CS = [1 / math.sqrt(1 + c * c) for c in ALIAS_C]
ALIAS_CA = [c / math.sqrt(1 + c * c) for c in ALIAS_C]
SYNTH_N = [[math.cos((16 + i) * (2 * k + 1) * math.pi / 64) for k in range(32)] for i in range(64)]
SYNTH_N_LOW, SYNTH_N_HIGH = SYNTH_N[0:16], SYNTH_N[33:49]


def _synthesis_window():
    window = [0.0] * 512
    for i, value in enumerate(SYNTH_WINDOW_HALF):
        window[i] = value / 65536
        if i:
            window[512 - i] = (value if i % 64 == 0 else -value) / 65536
    return window


SYNTH_D = _synthesis_window()
SYNTH_D_PARTS = {step: [(SYNTH_D[64 * m:64 * m + 32:step], SYNTH_D[64 * m + 32:64 * m + 64:step]) for m in range(8)]
                 for step in (1, 2)}


class Header:
    __slots__ = ("mpeg1", "rate", "bitrate", "crc", "mode", "mode_ext", "length", "channels", "samples", "key")


def parse_header(b0, b1, b2, b3):
    if b0 != 0xFF or (b1 & 0xE0) != 0xE0:
        return None
    version = (b1 >> 3) & 3
    if version == 1 or ((b1 >> 1) & 3) != 1:
        return None
    bitrate_index, rate_index = b2 >> 4, (b2 >> 2) & 3
    if bitrate_index in (0, 15) or rate_index == 3:
        return None
    h = Header()
    h.mpeg1 = version == 3
    h.rate = SAMPLE_RATES[version][rate_index]
    h.bitrate = BITRATES[h.mpeg1][bitrate_index] * 1000
    h.crc = not (b1 & 1)
    h.mode = b3 >> 6
    h.mode_ext = (b3 >> 4) & 3
    h.channels = 1 if h.mode == 3 else 2
    h.length = (144 if h.mpeg1 else 72) * h.bitrate // h.rate + ((b2 >> 1) & 1)
    h.samples = 1152 if h.mpeg1 else 576
    h.key = (version, rate_index, h.channels)
    return h


def _layer_of(b0, b1):
    if b0 == 0xFF and (b1 & 0xE0) == 0xE0 and ((b1 >> 3) & 3) != 1:
        return {1: 3, 2: 2, 3: 1}.get((b1 >> 1) & 3)
    return None


class _Bits:
    __slots__ = ("s", "p")

    def __init__(self, data):
        self.s = format(int.from_bytes(data, "big"), f"0{len(data) * 8}b") if data else ""
        self.p = 0

    def read(self, n):
        if not n:
            return 0
        p = self.p
        self.p = p + n
        chunk = self.s[p:p + n]
        if len(chunk) < n:
            raise Mp3Error("ran out of bits")
        return int(chunk, 2)


class _Granule:
    __slots__ = ("part23", "big_values", "gain", "sfc", "block_type", "mixed", "tables", "subgain",
                 "region1", "region2", "preflag", "sfscale", "count1")


def _side_info(data, h):
    bits = _Bits(data)
    nch = h.channels
    if h.mpeg1:
        begin = bits.read(9)
        bits.read(5 if nch == 1 else 3)
        scfsi = [[bits.read(1) for _ in range(4)] for _ in range(nch)]
        granules = 2
    else:
        begin = bits.read(8)
        bits.read(1 if nch == 1 else 2)
        scfsi = None
        granules = 1
    sfb_long = SFB_LONG[h.rate]
    out = []
    for _ in range(granules):
        row = []
        for _ in range(nch):
            g = _Granule()
            g.part23, g.big_values, g.gain = bits.read(12), bits.read(9), bits.read(8)
            g.sfc = bits.read(4 if h.mpeg1 else 9)
            if bits.read(1):
                g.block_type, g.mixed = bits.read(2), bits.read(1)
                g.tables = (bits.read(5), bits.read(5), 0)
                g.subgain = (bits.read(3), bits.read(3), bits.read(3))
                if g.block_type == 0:
                    raise Mp3Error("window switching with block type 0")
                if g.block_type == 2 and not g.mixed:
                    g.region1 = SFB_SHORT[h.rate][3] * 3
                else:
                    g.region1 = sfb_long[8]
                g.region2 = 576
            else:
                g.block_type, g.mixed = 0, 0
                g.tables = (bits.read(5), bits.read(5), bits.read(5))
                g.subgain = (0, 0, 0)
                r0, r1 = bits.read(4), bits.read(3)
                g.region1 = sfb_long[min(r0 + 1, 22)]
                g.region2 = sfb_long[min(r0 + r1 + 2, 22)]
            g.preflag = bits.read(1) if h.mpeg1 else 0
            g.sfscale, g.count1 = bits.read(1), bits.read(1)
            row.append(g)
        out.append(row)
    return begin, scfsi, out


def _scalefactors_mpeg1(bits, g, gr, ch, scfsi, previous):
    slen1, slen2 = SLEN[g.sfc]
    long_sf, short_sf = [0] * 22, [[0, 0, 0] for _ in range(13)]
    if g.block_type == 2:
        first_short = 0
        if g.mixed:
            for sfb in range(8):
                long_sf[sfb] = bits.read(slen1)
            first_short = 3
        for sfb in range(first_short, 12):
            size = slen1 if sfb < 6 else slen2
            short_sf[sfb] = [bits.read(size), bits.read(size), bits.read(size)]
    else:
        for band, (lo, hi) in enumerate(((0, 6), (6, 11), (11, 16), (16, 21))):
            size = slen1 if band < 2 else slen2
            if gr == 1 and scfsi[ch][band] and previous is not None:
                long_sf[lo:hi] = previous[lo:hi]
            else:
                for sfb in range(lo, hi):
                    long_sf[sfb] = bits.read(size)
    return long_sf, short_sf, None


def _scalefactors_lsf(bits, g, intensity_right):
    sfc = g.sfc
    if not intensity_right:
        if sfc < 400:
            slen, table = ((sfc >> 4) // 5, (sfc >> 4) % 5, (sfc & 15) >> 2, sfc & 3), 0
        elif sfc < 500:
            sfc -= 400
            slen, table = ((sfc >> 2) // 5, (sfc >> 2) % 5, sfc & 3, 0), 1
        else:
            sfc -= 500
            slen, table = (sfc // 3, sfc % 3, 0, 0), 2
            g.preflag = 1
    else:
        sfc >>= 1
        if sfc < 180:
            slen, table = (sfc // 36, (sfc % 36) // 6, (sfc % 36) % 6, 0), 3
        elif sfc < 244:
            sfc -= 180
            slen, table = ((sfc & 63) >> 4, (sfc & 15) >> 2, sfc & 3, 0), 4
        else:
            sfc -= 244
            slen, table = (sfc // 3, sfc % 3, 0, 0), 5
    block = 0 if g.block_type != 2 else (2 if g.mixed else 1)
    values, limits = [], []
    for size, count in zip(slen, LSF_SFB_COUNTS[table][block]):
        for _ in range(count):
            values.append(bits.read(size))
            limits.append((1 << size) - 1)
    long_sf, short_sf = [0] * 22, [[0, 0, 0] for _ in range(13)]
    long_max, short_max = [0] * 22, [[0, 0, 0] for _ in range(13)]
    i = 0
    if block == 0:
        for sfb in range(min(21, len(values))):
            long_sf[sfb], long_max[sfb] = values[sfb], limits[sfb]
    else:
        first_short = 0
        if block == 2:
            for sfb in range(6):
                long_sf[sfb], long_max[sfb] = values[i], limits[i]
                i += 1
            first_short = 3
        for sfb in range(first_short, 12):
            for w in range(3):
                if i < len(values):
                    short_sf[sfb][w], short_max[sfb][w] = values[i], limits[i]
                i += 1
    return long_sf, short_sf, (long_max, short_max)


def _huffman(bits, g, end):
    out = [0] * 576
    s = bits.s
    pos = bits.p
    big_end = min(g.big_values * 2, 576)
    bounds = ((0, min(g.region1, big_end)), (min(g.region1, big_end), min(g.region2, big_end)),
              (min(g.region2, big_end), big_end))
    for (lo, hi), table_number in zip(bounds, g.tables):
        entry = HUFFMAN[table_number]
        if entry is None:
            continue
        (table, fast, shortest, longest), linbits = entry
        i = lo
        while i < hi:
            hit = fast.get(s[pos:pos + 8])
            if hit is not None:
                (x, y), length = hit
                pos += length
            else:
                length = shortest
                while True:
                    symbol = table.get(s[pos:pos + length])
                    if symbol is not None:
                        break
                    length += 1
                    if length > longest:
                        raise Mp3Error("bad Huffman code")
                x, y = symbol
                pos += length
            if linbits and x == 15:
                x += int(s[pos:pos + linbits], 2)
                pos += linbits
            if x:
                if s[pos] == "1":
                    x = -x
                pos += 1
            if linbits and y == 15:
                y += int(s[pos:pos + linbits], 2)
                pos += linbits
            if y:
                if s[pos] == "1":
                    y = -y
                pos += 1
            out[i] = x
            out[i + 1] = y
            i += 2
    i = big_end
    table, fast, _, longest = COUNT1_B if g.count1 else COUNT1_A
    while i <= 572 and pos < end:
        hit = fast.get(s[pos:pos + 8])
        if hit is None:
            length = 1
            while s[pos:pos + length] not in table:
                length += 1
                if length > longest:
                    raise Mp3Error("bad count1 code")
            quad, step = table[s[pos:pos + length]], length
        else:
            quad, step = hit
        p = pos + step
        values = []
        for value in quad:
            if value:
                value = -1 if s[p:p + 1] == "1" else 1
                p += 1
            values.append(value)
        if p > end:
            break
        pos = p
        out[i:i + 4] = values
        i += 4
    bits.p = end
    nonzero = i
    while nonzero > 0 and not out[nonzero - 1]:
        nonzero -= 1
    return out, nonzero


def _requantize(values, nonzero, g, long_sf, short_sf, rate):
    xr = [0.0] * 576
    if not nonzero:
        return xr
    multiplier = 0.5 * (1 + g.sfscale)
    base = g.gain - 210
    sfb_long, sfb_short = SFB_LONG[rate], SFB_SHORT[rate]
    long_end = 0
    if g.block_type != 2:
        long_end = 576
    elif g.mixed:
        long_end = 36
    if long_end:
        sfb = 0
        while sfb < 22 and sfb_long[sfb] < min(long_end, nonzero):
            lo, hi = sfb_long[sfb], min(sfb_long[sfb + 1], long_end, nonzero)
            factor = 2.0 ** (0.25 * base - multiplier * (long_sf[sfb] + g.preflag * PRETAB[sfb]))
            for i in range(lo, hi):
                v = values[i]
                if v:
                    xr[i] = factor * POW43[v] if v > 0 else -factor * POW43[-v]
            sfb += 1
    if long_end < 576:
        sfb = 0
        while sfb_short[sfb] * 3 < long_end:
            sfb += 1
        while sfb < 13:
            width = sfb_short[sfb + 1] - sfb_short[sfb]
            start = sfb_short[sfb] * 3
            if start >= nonzero:
                break
            scales = short_sf[min(sfb, 12)]
            for w in range(3):
                factor = 2.0 ** (0.25 * (base - 8 * g.subgain[w]) - multiplier * scales[w])
                lo = start + w * width
                for i in range(lo, min(lo + width, nonzero)):
                    v = values[i]
                    if v:
                        xr[i] = factor * POW43[v] if v > 0 else -factor * POW43[-v]
            sfb += 1
    return xr


def _reorder(xr, g, rate):
    if g.block_type != 2:
        return xr
    sfb_short = SFB_SHORT[rate]
    out = list(xr)
    sfb = 0
    if g.mixed:
        while sfb_short[sfb] * 3 < 36:
            sfb += 1
    while sfb < 13:
        lo, width = sfb_short[sfb] * 3, sfb_short[sfb + 1] - sfb_short[sfb]
        for w in range(3):
            for j in range(width):
                out[lo + 3 * j + w] = xr[lo + w * width + j]
        sfb += 1
    return out


def _intensity_ratios(g_right, right_values, right_nonzero, long_sf, short_sf, limits, h):
    """Per-line (k_left, k_right) for lines in the intensity region, else None."""
    ratios = {}
    sfb_long, sfb_short = SFB_LONG[h.rate], SFB_SHORT[h.rate]
    lsf_scale = 2 ** -0.25 if (g_right.sfc & 1) else 2 ** -0.5

    def factors(position, limit):
        if h.mpeg1:
            if position >= 7:
                return None
            if position == 6:
                return 1.0, 0.0
            t = math.tan(position * math.pi / 12)
            return t / (1 + t), 1 / (1 + t)
        if position == limit:
            return None
        if position == 0:
            return 1.0, 1.0
        if position & 1:
            return lsf_scale ** ((position + 1) // 2), 1.0
        return 1.0, lsf_scale ** (position // 2)

    if g_right.block_type != 2:
        first = 0
        while first < 22 and sfb_long[first] < right_nonzero:
            first += 1
        for sfb in range(first, 22):
            source = min(sfb, 20)
            limit = limits[0][source] if limits else 7
            k = factors(long_sf[source], limit)
            if k:
                for i in range(sfb_long[sfb], sfb_long[sfb + 1]):
                    ratios[i] = k
        return ratios
    for w in range(3):
        last = -1
        for sfb in range(13):
            lo, width = sfb_short[sfb] * 3, sfb_short[sfb + 1] - sfb_short[sfb]
            if any(right_values[lo + w * width + j] for j in range(width)):
                last = sfb
        for sfb in range(max(last + 1, 3 if g_right.mixed else 0), 13):
            source = min(sfb, 11)
            limit = limits[1][source][w] if limits else 7
            k = factors(short_sf[source][w], limit)
            if k:
                lo, width = sfb_short[sfb] * 3, sfb_short[sfb + 1] - sfb_short[sfb]
                for j in range(width):
                    ratios[lo + w * width + j] = k
    return ratios


def _alias_reduce(xr, g, limit):
    if g.block_type == 2 and not g.mixed:
        return
    last = 2 if g.block_type == 2 else min(32, limit)
    for sb in range(1, last):
        base = 18 * sb
        for i in range(8):
            lo, hi = xr[base - 1 - i], xr[base + i]
            if lo or hi:
                xr[base - 1 - i] = lo * ALIAS_CS[i] - hi * ALIAS_CA[i]
                xr[base + i] = hi * ALIAS_CS[i] + lo * ALIAS_CA[i]


def _imdct(xr, g, limit, accumulate):
    """Add each subband's 36 windowed IMDCT samples into `accumulate`."""
    for sb in range(limit):
        block = xr[18 * sb:18 * sb + 18]
        if not any(block):
            continue
        out = accumulate[sb]
        if g.block_type == 2 and not (g.mixed and sb < 2):
            for w in range(3):
                spectrum = block[w::3]
                half = [sum(map(mul, COS12[i], spectrum)) for i in (0, 1, 2, 6, 7, 8)]
                y = [half[0], half[1], half[2], -half[2], -half[1], -half[0],
                     half[3], half[4], half[5], half[5], half[4], half[3]]
                offset = 6 + 6 * w
                for i in range(12):
                    out[offset + i] += y[i] * _SINE12[i]
        else:
            window = WINDOWS[0 if (g.block_type == 2 or g.mixed and sb < 2) else g.block_type]
            first = [sum(map(mul, COS36[i], block)) for i in range(9)]
            second = [sum(map(mul, COS36[18 + j], block)) for j in range(9)]
            x = first + [-v for v in reversed(first)] + second + second[::-1]
            for i in range(36):
                out[i] += x[i] * window[i]


class Mp3Source:
    format = "MP3"

    def __init__(self, data, first, header, tags, handle=None):
        self.data, self.first, self._handle = data, first, handle
        self.rate, self.channels = header.rate, header.channels
        self.tags = tags
        self.key = header.key
        self.damaged_frames = 0
        self.duration = None

    @classmethod
    def open(cls, path):
        handle = open(path, "rb")
        try:
            data = mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ)
        except ValueError:
            handle.close()
            raise Mp3Error("empty file") from None
        tags = read_id3(data[:min(len(data), id3v2_size(data) or 0)] or b"") if data[:3] == b"ID3" else {}
        if len(data) >= 128 and data[-128:-125] == b"TAG":
            tags = {**read_id3(data[-128:]), **tags}
        start = id3v2_size(data)
        first = _find_sync(data, start)
        if first is None:
            layer = _sniff_layer(data, start)
            data.close()
            handle.close()
            if layer in (1, 2):
                raise Mp3Error(f"MPEG Layer {'I' * layer} audio is not supported; only Layer III (MP3)")
            raise Mp3Error("no MP3 frames found")
        header = parse_header(data[first], data[first + 1], data[first + 2], data[first + 3])
        return cls(data, first, header, tags, handle)

    def close(self):
        self.data.close()
        if self._handle:
            self._handle.close()

    def _frames(self):
        data, pos, end = self.data, self.first, len(self.data)
        while pos + 4 <= end:
            h = parse_header(data[pos], data[pos + 1], data[pos + 2], data[pos + 3])
            if h is not None and h.key == self.key and pos + h.length <= end:
                yield pos, h
                pos += h.length
                continue
            skip = id3v2_size(data, pos) if data[pos:pos + 3] == b"ID3" else 0
            if skip:
                pos += skip
                continue
            following = _find_sync(data, pos + 1, self.key)
            if following is None:
                return
            self.damaged_frames += 1
            pos = following

    def output_rate(self, bandwidth=None):
        return self.rate // 2 if bandwidth and bandwidth * 4 <= self.rate else self.rate

    def spans(self, span, period, bandwidth=None):
        """Yield (start_seconds, mono samples at output_rate(bandwidth)) for each span."""
        continuous = span >= period
        bands = 32 if not bandwidth else max(1, min(32, math.ceil(bandwidth / (self.rate / 64))))
        state = _DecoderState(bands, 2 if self.output_rate(bandwidth) != self.rate else 1)
        buffer, buffer_start, t = [], None, 0.0
        frame_seconds = None
        for pos, h in self._frames():
            frame_seconds = h.samples / h.rate
            phase = t % period
            inside = continuous or phase < span
            warm = not inside and (period - phase) <= WARMUP_FRAMES * frame_seconds + 1e-9
            if inside or warm:
                samples = self._decode(state, pos, h)
                if inside:
                    if buffer_start is None:
                        buffer_start = t
                    buffer.extend(samples)
            else:
                state.feed_only(self.data, pos, h)
            if not inside and buffer:
                yield buffer_start, buffer
                buffer, buffer_start = [], None
            t += frame_seconds
        if buffer:
            yield buffer_start, buffer
        self.duration = t

    def _decode(self, state, pos, h):
        try:
            return state.decode(self.data, pos, h)
        except (Mp3Error, IndexError, ValueError, KeyError):
            self.damaged_frames += 1
            state.reset_history()
            return [0.0] * h.samples


def _find_sync(data, pos, key=None):
    end = len(data) - 4
    while True:
        pos = data.find(b"\xff", pos)
        if pos < 0 or pos > end:
            return None
        h = parse_header(data[pos], data[pos + 1], data[pos + 2], data[pos + 3])
        if h is not None and (key is None or h.key == key):
            nxt = pos + h.length
            if nxt == len(data):
                return pos
            if nxt + 4 <= len(data):
                n = parse_header(data[nxt], data[nxt + 1], data[nxt + 2], data[nxt + 3])
                if n is not None and n.key == h.key:
                    return pos
        pos += 1


def _sniff_layer(data, pos):
    for i in range(pos, min(len(data) - 1, pos + 65536)):
        if data[i] == 0xFF:
            layer = _layer_of(data[i], data[i + 1])
            if layer:
                return layer
    return None


class _DecoderState:
    def __init__(self, bands=32, step=1):
        self.reservoir = b""
        self.bands, self.step = bands, step
        self.reset_history()

    def reset_history(self):
        self.overlap = [[0.0] * 18 for _ in range(32)]
        self.history = [[0.0] * 64 for _ in range(16)]
        self.previous_sf = {}

    def _split(self, data, pos, h):
        p = pos + 4 + (2 if h.crc else 0)
        side_length = (17 if h.channels == 1 else 32) if h.mpeg1 else (9 if h.channels == 1 else 17)
        return data[p:p + side_length], data[p + side_length:pos + h.length]

    def feed_only(self, data, pos, h):
        _, main = self._split(data, pos, h)
        self.reservoir = (self.reservoir + main)[-RESERVOIR_KEEP:]

    def decode(self, data, pos, h):
        side, main = self._split(data, pos, h)
        begin, scfsi, granules = _side_info(side, h)
        if begin > len(self.reservoir):
            self.reservoir = (self.reservoir + main)[-RESERVOIR_KEEP:]
            raise Mp3Error("bit reservoir underflow")
        buffer = (self.reservoir[len(self.reservoir) - begin:] if begin else b"") + main
        self.reservoir = (self.reservoir + main)[-RESERVOIR_KEEP:]
        bits = _Bits(buffer)
        ms = h.channels == 2 and h.mode == 1 and bool(h.mode_ext & 2)
        intensity = h.channels == 2 and h.mode == 1 and bool(h.mode_ext & 1)
        same_blocks = all(row[0].block_type == row[1].block_type and row[0].mixed == row[1].mixed
                          for row in granules) if h.channels == 2 else True
        mid_only = ms and not intensity and same_blocks
        output = []
        for gr, row in enumerate(granules):
            spectra = []
            for ch, g in enumerate(row):
                start = bits.p
                end = start + g.part23
                if ch == 1 and mid_only:
                    bits.p = end
                    continue
                try:
                    if h.mpeg1:
                        long_sf, short_sf, limits = _scalefactors_mpeg1(bits, g, gr, ch, scfsi, self.previous_sf.get(ch))
                    else:
                        long_sf, short_sf, limits = _scalefactors_lsf(bits, g, intensity and ch == 1)
                    self.previous_sf[ch] = long_sf
                    values, nonzero = _huffman(bits, g, end)
                except (Mp3Error, IndexError, ValueError):
                    bits.p = end
                    values, nonzero, long_sf, short_sf, limits = [0] * 576, 0, [0] * 22, [[0] * 3] * 13, None
                spectra.append((g, values, nonzero, long_sf, short_sf, limits))
            output.extend(self._granule(h, spectra, ms, intensity, mid_only))
        return output

    def _granule(self, h, spectra, ms, intensity, mid_only):
        accumulate = [[0.0] * 36 for _ in range(32)]
        if h.channels == 1 or mid_only:
            g, values, nonzero, long_sf, short_sf, _ = spectra[0]
            xr = _requantize(values, nonzero, g, long_sf, short_sf, h.rate)
            if mid_only:
                xr = [v * SQRT_HALF for v in xr]
            self._hybrid(xr, g, nonzero, h, accumulate)
        else:
            (g0, v0, n0, l0, s0, _), (g1, v1, n1, l1, s1, lim1) = spectra
            left = _requantize(v0, n0, g0, l0, s0, h.rate)
            right = _requantize(v1, n1, g1, l1, s1, h.rate)
            ratios = _intensity_ratios(g1, v1, n1, l1, s1, lim1, h) if intensity else {}
            limit = max(n0, n1)
            for i in range(limit):
                if i in ratios:
                    kl, kr = ratios[i]
                    value = left[i]
                    left[i], right[i] = value * kl, value * kr
                elif ms:
                    m, s = left[i], right[i]
                    left[i], right[i] = (m + s) * SQRT_HALF, (m - s) * SQRT_HALF
            if g0.block_type == g1.block_type and g0.mixed == g1.mixed:
                mono = [0.5 * (a + b) for a, b in zip(left, right)]
                self._hybrid(mono, g0, limit, h, accumulate)
            else:
                self._hybrid([0.5 * v for v in left], g0, limit, h, accumulate)
                self._hybrid([0.5 * v for v in right], g1, limit, h, accumulate)
        return self._synthesize(accumulate)

    def _hybrid(self, xr, g, nonzero, h, accumulate):
        xr = _reorder(xr, g, h.rate)
        limit = 32 if g.block_type == 2 else min(32, nonzero // 18 + 2)
        _alias_reduce(xr, g, limit)
        _imdct(xr, g, limit, accumulate)

    def _synthesize(self, accumulate):
        overlap = self.overlap
        subbands = []
        active = 0
        for sb in range(self.bands):
            raw, previous = accumulate[sb], overlap[sb]
            samples = list(map(add, raw[:18], previous))
            overlap[sb] = raw[18:]
            if sb & 1:
                samples[1::2] = [-v for v in samples[1::2]]
            if any(samples):
                active = sb + 1
            subbands.append(samples)
        out = []
        history = self.history
        zero = [0.0] * 64
        for t in range(18):
            if active:
                column = [subbands[sb][t] for sb in range(active)]
                low = [sum(map(mul, row, column)) for row in SYNTH_N_LOW]
                high = [sum(map(mul, row, column)) for row in SYNTH_N_HIGH]
                vector = low + [0.0] + [-v for v in low[:0:-1]] + [-low[0]] + high + high[-2::-1]
            else:
                vector = zero
            history.pop()
            history.insert(0, vector)
            products = []
            step = self.step
            for m in range(8):
                d_low, d_high = SYNTH_D_PARTS[step][m]
                products.append(map(mul, history[2 * m][0:32:step], d_low))
                products.append(map(mul, history[2 * m + 1][32:64:step], d_high))
            out.extend(map(sum, zip(*products)))
        return out
