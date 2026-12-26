"""
Brisart Audio Decoder — pure-Python FLAC decoder.

Purpose:
    Decodes FLAC files to mono floating-point audio: metadata (STREAMINFO,
    Vorbis comments), frame headers with CRC-8 checking, constant, verbatim,
    fixed and LPC subframes, Rice-coded residuals, wasted bits and all stereo
    decorrelation modes. Sampled listening jumps between spans by scanning for
    the next valid frame header instead of decoding everything in between.

Communication / relationships:
    Opened through audio/source.py. Vorbis comments parsed by audio/tags.py.

Settings / parameters:
    spans(span, period) — as for every source: seconds decoded per period,
    span ≥ period decodes the whole file. Timestamps come from the frame
    headers, so they are exact even when frames are skipped.

Edge cases:
    A leading ID3v2 tag is skipped. Frames that fail to decode (damaged data,
    or a false sync code that passed the CRC-8 check) are counted in
    damaged_frames and decoding resumes at the next valid header. Up to 32
    channels are averaged to mono.

Known limitations:
    The per-frame CRC-16 and the stream MD5 are not checked (pure-Python
    checksums would double decoding time). Decoding everything costs about a
    fifth of real time on one core for 44.1 kHz stereo.

Examples:
    source = FlacSource.open("ep04.flac")
    print(source.rate, source.duration, source.tags)
"""

import mmap
from operator import mul

from audio.tags import id3v2_size, parse_vorbis_comments


RESYNC_BYTES = 1 << 20


class FlacError(Exception):
    """Raised when a file is not decodable FLAC."""


BLOCK_SIZES = {1: 192, 2: 576, 3: 1152, 4: 2304, 5: 4608, **{n: 256 << (n - 8) for n in range(8, 16)}}
RATES = {1: 88200, 2: 176400, 3: 192000, 4: 8000, 5: 16000, 6: 22050, 7: 24000, 8: 32000,
         9: 44100, 10: 48000, 11: 96000}
SAMPLE_BITS = {1: 8, 2: 12, 4: 16, 5: 20, 6: 24, 7: 32}


def _crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


class _Bits:
    __slots__ = ("s", "p")

    def __init__(self, data):
        self.s = format(int.from_bytes(data, "big"), f"0{len(data) * 8}b")
        self.p = 0

    def read(self, n):
        if not n:
            return 0
        p = self.p
        self.p = p + n
        if self.p > len(self.s):
            raise FlacError("frame ends early")
        return int(self.s[p:p + n], 2)

    def signed(self, n):
        if not n:
            return 0
        value = self.read(n)
        return value - (1 << n) if value >> (n - 1) else value

    def unary(self):
        one = self.s.find("1", self.p)
        if one < 0:
            raise FlacError("frame ends early")
        count = one - self.p
        self.p = one + 1
        return count


class FlacSource:
    format = "FLAC"

    def __init__(self, path, handle, data, first, info, tags):
        self.path, self._handle, self.data, self.first = path, handle, data, first
        self.rate, self.channels, self.bits, self.total, self.block = info
        self.tags = tags
        self.damaged_frames = 0
        self.duration = self.total / self.rate if self.total else None

    @classmethod
    def open(cls, path):
        handle = open(path, "rb")
        try:
            data = mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ)
        except ValueError:
            handle.close()
            raise FlacError("empty file") from None
        start = id3v2_size(data)
        if data[start:start + 4] != b"fLaC":
            data.close()
            handle.close()
            raise FlacError("not a FLAC file")
        pos, info, tags = start + 4, None, {}
        while pos + 4 <= len(data):
            header = data[pos]
            size = int.from_bytes(data[pos + 1:pos + 4], "big")
            body = data[pos + 4:pos + 4 + size]
            if header & 0x7F == 0:
                fields = int.from_bytes(body[10:18], "big")
                info = (fields >> 44, ((fields >> 41) & 7) + 1, ((fields >> 36) & 31) + 1,
                        fields & ((1 << 36) - 1), int.from_bytes(body[0:2], "big"))
            elif header & 0x7F == 4:
                tags = parse_vorbis_comments(body)
            pos += 4 + size
            if header & 0x80:
                break
        if info is None or not info[0]:
            data.close()
            handle.close()
            raise FlacError("FLAC file has no usable STREAMINFO")
        return cls(path, handle, data, pos, info, tags)

    def close(self):
        self.data.close()
        self._handle.close()

    def output_rate(self, bandwidth=None):
        return self.rate

    def _header(self, pos):
        """(header_length, sample_number, block_size, rate, channel_mode, bits) or None."""
        d = self.data
        if pos + 6 > len(d) or d[pos] != 0xFF or (d[pos + 1] & 0xFE) != 0xF8:
            return None
        variable = d[pos + 1] & 1
        size_code, rate_code = d[pos + 2] >> 4, d[pos + 2] & 15
        channel_mode, bits_code = d[pos + 3] >> 4, (d[pos + 3] >> 1) & 7
        if size_code == 0 or rate_code == 15 or channel_mode > 10 or bits_code == 3 or d[pos + 3] & 1:
            return None
        p = pos + 4
        first = d[p]
        if first < 0x80:
            number, extra = first, 0
        elif 0xC0 <= first < 0xFE:
            extra = 1 if first < 0xE0 else 2 if first < 0xF0 else 3 if first < 0xF8 else 4 if first < 0xFC else 5
            number = first & (0x3F >> extra)
        elif first == 0xFE:
            number, extra = 0, 6
        else:
            return None
        for i in range(extra):
            byte = d[p + 1 + i]
            if byte & 0xC0 != 0x80:
                return None
            number = (number << 6) | (byte & 0x3F)
        p += 1 + extra
        if size_code == 6:
            block, p = d[p] + 1, p + 1
        elif size_code == 7:
            block, p = int.from_bytes(d[p:p + 2], "big") + 1, p + 2
        else:
            block = BLOCK_SIZES[size_code]
        if rate_code == 0:
            rate = self.rate
        elif rate_code == 12:
            rate, p = d[p] * 1000, p + 1
        elif rate_code == 13:
            rate, p = int.from_bytes(d[p:p + 2], "big"), p + 2
        elif rate_code == 14:
            rate, p = int.from_bytes(d[p:p + 2], "big") * 10, p + 2
        else:
            rate = RATES[rate_code]
        if p >= len(d) or _crc8(d[pos:p]) != d[p]:
            return None
        bits = self.bits if bits_code == 0 else SAMPLE_BITS[bits_code]
        sample = number if variable else number * self.block
        return p + 1 - pos, sample, block, rate, channel_mode, bits

    def _next_header(self, pos, expected=None):
        """Next valid frame header at or after pos. With `expected` (a sample number),
        headers that disagree are treated as false syncs unless nothing better
        turns up within RESYNC_BYTES."""
        start, fallback = pos, None
        while True:
            pos = self.data.find(b"\xff", pos)
            if pos < 0 or (fallback and pos > start + RESYNC_BYTES):
                return fallback or (None, None)
            header = self._header(pos)
            if header is not None:
                if expected is None or header[1] == expected:
                    return pos, header
                fallback = fallback or (pos, header)
            pos += 1

    def spans(self, span, period, bandwidth=None):
        continuous = span >= period
        buffer, buffer_start = [], None
        pos, header = self._next_header(self.first)
        last_end = 0.0
        while header is not None:
            length, sample, block, rate, mode, bits = header
            t = sample / self.rate
            inside = continuous or (t % period) < span
            if inside:
                try:
                    samples, end = self._decode(pos + length, block, mode, bits)
                except (FlacError, IndexError, ValueError, KeyError):
                    self.damaged_frames += 1
                    pos, header = self._next_header(pos + 1)
                    continue
                if buffer_start is None:
                    buffer_start = t
                buffer.extend(samples)
                last_end = t + block / self.rate
                pos, header = (end, self._header(end))
                if header is None and end < len(self.data):
                    self.damaged_frames += 1
                    pos, header = self._next_header(end, sample + block)
            else:
                if buffer:
                    yield buffer_start, buffer
                    buffer, buffer_start = [], None
                pos, header = self._next_header(pos + length, sample + block)
        if buffer:
            yield buffer_start, buffer
        if self.duration is None:
            self.duration = last_end

    def _decode(self, start, block, mode, bits):
        channels = mode + 1 if mode < 8 else 2
        # Generous upper bound on frame size; the bit reader stops at the real end.
        window = self.data[start:start + block * channels * (bits + 1) // 8 + 64 * channels + 16]
        reader = _Bits(window)
        decoded = []
        for ch in range(channels):
            extra = 1 if (mode == 8 and ch == 1) or (mode == 9 and ch == 0) or (mode == 10 and ch == 1) else 0
            decoded.append(_subframe(reader, block, bits + extra))
        if mode == 8:
            left, side = decoded
            mono = [l + l - s for l, s in zip(left, side)]
        elif mode == 9:
            side, right = decoded
            mono = [r + r + s for s, r in zip(side, right)]
        elif mode == 10:
            mid, side = decoded
            mono = [(m << 1) | (s & 1) for m, s in zip(mid, side)]
        elif channels == 1:
            mono = decoded[0]
        else:
            mono = [sum(values) for values in zip(*decoded)]
        divisor = (1 << (bits - 1)) * (2 if mode >= 8 else channels)
        scale = 1 / divisor
        end = start + (reader.p + 7) // 8 + 2
        return [v * scale for v in mono], end


def _subframe(reader, block, bits):
    if reader.read(1):
        raise FlacError("bad subframe padding")
    kind = reader.read(6)
    wasted = 0
    if reader.read(1):
        wasted = reader.unary() + 1
        bits -= wasted
    if kind == 0:
        samples = [reader.signed(bits)] * block
    elif kind == 1:
        samples = [reader.signed(bits) for _ in range(block)]
    elif 8 <= kind <= 12:
        order = kind - 8
        samples = [reader.signed(bits) for _ in range(order)]
        residual = _residual(reader, block, order)
        _fixed(samples, residual, order)
    elif kind >= 32:
        order = kind - 31
        samples = [reader.signed(bits) for _ in range(order)]
        precision = reader.read(4) + 1
        if precision == 16:
            raise FlacError("bad LPC precision")
        shift = reader.signed(5)
        coefficients = [reader.signed(precision) for _ in range(order)]
        residual = _residual(reader, block, order)
        reversed_coefficients = coefficients[::-1]
        for r in residual:
            prediction = sum(map(mul, reversed_coefficients, samples[-order:]))
            samples.append(r + (prediction >> shift if shift >= 0 else prediction << -shift))
    else:
        raise FlacError("reserved subframe type")
    if wasted:
        samples = [v << wasted for v in samples]
    return samples


def _fixed(samples, residual, order):
    if order == 0:
        samples.extend(residual)
    elif order == 1:
        a = samples[-1]
        for r in residual:
            a += r
            samples.append(a)
    elif order == 2:
        a, b = samples[-1], samples[-2]
        for r in residual:
            a, b = 2 * a - b + r, a
            samples.append(a)
    elif order == 3:
        a, b, c = samples[-1], samples[-2], samples[-3]
        for r in residual:
            a, b, c = 3 * a - 3 * b + c + r, a, b
            samples.append(a)
    else:
        a, b, c, d = samples[-1], samples[-2], samples[-3], samples[-4]
        for r in residual:
            a, b, c, d = 4 * a - 6 * b + 4 * c - d + r, a, b, c
            samples.append(a)


def _residual(reader, block, order):
    method = reader.read(2)
    if method > 1:
        raise FlacError("reserved residual coding")
    parameter_bits, escape = (4, 15) if method == 0 else (5, 31)
    partition_order = reader.read(4)
    partitions = 1 << partition_order
    out = []
    s = reader.s
    for partition in range(partitions):
        count = (block >> partition_order) - (order if partition == 0 else 0)
        if count < 0:
            raise FlacError("bad partition size")
        k = reader.read(parameter_bits)
        if k == escape:
            width = reader.read(5)
            out.extend(reader.signed(width) for _ in range(count))
            continue
        p = reader.p
        find = s.find
        if k == 0:
            for _ in range(count):
                one = find("1", p)
                if one < 0:
                    raise FlacError("frame ends early")
                u = one - p
                p = one + 1
                out.append((u >> 1) ^ -(u & 1))
        else:
            for _ in range(count):
                one = find("1", p)
                if one < 0:
                    raise FlacError("frame ends early")
                u = ((one - p) << k) | int(s[one + 1:one + 1 + k], 2)
                p = one + 1 + k
                out.append((u >> 1) ^ -(u & 1))
        if p > len(s):
            raise FlacError("frame ends early")
        reader.p = p
    return out
