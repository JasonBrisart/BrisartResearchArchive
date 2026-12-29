"""
File: biometrics/codecs/jpeg.py

Purpose
-------
A pure-Python baseline JPEG reader that returns 8-bit grayscale. Phones,
webcams, IP cameras, document scanners and most capture software save JPEG,
so a photo can be enrolled or verified as it comes off the device.

Only the luminance (Y) channel is reconstructed: the biometrics pipeline is
grayscale, so the colour channels are entropy-decoded (they have to be, to
stay in step with the bit stream) but never transformed. Large photos are
decoded at 1/2, 1/4 or 1/8 size straight from the DCT coefficients, which is
far faster than decoding at full size and shrinking afterwards. The EXIF
orientation tag is applied, so a portrait phone photo comes out upright.

Public interface:
- class JpegFormatError(ValueError) -- Raised for damaged files and for
  JPEG variants this reader does not handle.
- decode(data, max_pixels=MAX_OUTPUT_PIXELS) -- JPEG bytes -> ``{"width",
  "height", "pixels", "source_format", "scale", "orientation"}``.

Communication / relationships
-----------------------------
Standard library: math, struct.
Imported by: biometrics/codecs/image_loader.py.
Covered by tests: biometrics/tests/test_photo_formats.py.

Settings / parameters
---------------------
- MAX_DIMENSION = 65500 -- JPEG's own limit; larger is refused.
- MAX_SOURCE_PIXELS = 120_000_000 -- Refuses headers claiming more (a
  108-megapixel phone photo fits).
- MAX_OUTPUT_PIXELS = 1_500_000 -- decode() picks the smallest reduction
  (1, 2, 4 or 8) that brings the output under this; pass a larger value for
  more detail at the cost of time.

Edge cases
----------
- Restart intervals (DRI/RSTn), byte stuffing, fill bytes and non-interleaved
  baseline scans are handled.
- Any sampling factors; if Y is subsampled relative to another channel the
  Y plane is enlarged to the image size.
- Missing or truncated entropy data, undefined Huffman or quantisation
  tables, impossible codes and out-of-range coefficients are refused.
- EXIF orientations 2 to 8 are applied; a damaged EXIF block is ignored.
- A truncated file, or a header claiming more image than the data holds, is
  refused once MAX_PADDING_BYTES (64) zero bytes past the data would be
  needed, so a tiny file cannot force a full-size decode.

Known limitations
-----------------
- Progressive, lossless, hierarchical, arithmetic-coded and 12-bit JPEGs are
  refused with a message saying so. Most phone and camera photos are
  baseline; re-saving as baseline JPEG or PNG works for the rest.
- Adobe RGB/CMYK JPEGs without a YCbCr transform are read from their first
  channel, which is not true luminance.
- Pure Python: a 12-megapixel photo takes tens of seconds, nearly all of it
  Huffman decoding.

Examples
--------
::

    from biometrics.codecs import jpeg
    image = jpeg.decode(open("face.jpg", "rb").read())
"""

import math
import struct

MAX_DIMENSION = 65500
MAX_SOURCE_PIXELS = 120_000_000
MAX_OUTPUT_PIXELS = 1_500_000

ZIGZAG = (0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48,
          41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15,
          23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63)
LOOKAHEAD = 9
MAX_PADDING_BYTES = 64

_BASIS = {}


class JpegFormatError(ValueError):
    """Raised when data is not a JPEG this reader can decode."""


def _basis(n: int) -> list:
    """n x 8 matrix: the 8-point IDCT evaluated at the centres of n output pixels."""
    if n not in _BASIS:
        step = 8 // n
        rows = []
        for j in range(n):
            centre = j * step + (step - 1) / 2.0
            rows.append([(math.sqrt(0.5) if u == 0 else 1.0) / 2.0
                         * math.cos((2 * centre + 1) * u * math.pi / 16) for u in range(n)])
        _BASIS[n] = rows
    return _BASIS[n]


class _Huffman:
    def __init__(self, counts: bytes, symbols: bytes):
        self.fast = [None] * (1 << LOOKAHEAD)
        self.maxcode = [-1] * 18
        self.valptr = [0] * 17
        self.mincode = [0] * 17
        self.symbols = symbols
        code = 0
        k = 0
        for length in range(1, 17):
            n = counts[length - 1]
            self.valptr[length] = k
            self.mincode[length] = code
            if code + n > (1 << length):
                raise JpegFormatError("Huffman table has more codes than its lengths allow.")
            for _ in range(n):
                if length <= LOOKAHEAD:
                    pad = LOOKAHEAD - length
                    for low in range(1 << pad):
                        self.fast[(code << pad) | low] = (length, symbols[k])
                code += 1
                k += 1
            self.maxcode[length] = code - 1 if n else -1
            code <<= 1
        self.maxcode[17] = 0x7FFFFFFF


class _Bits:
    """Entropy-coded data reader: removes byte stuffing and stops at markers."""

    def __init__(self, data: bytes, pos: int):
        self.data = data
        self.pos = pos
        self.acc = 0
        self.n = 0
        self.marker = None
        self.padding = 0

    def _fill(self):
        data = self.data
        while self.n <= 24:
            byte = 0
            if self.marker is None and self.pos < len(data):
                byte = data[self.pos]
                if byte == 0xFF:
                    nxt = data[self.pos + 1] if self.pos + 1 < len(data) else 0xD9
                    if nxt == 0x00:
                        self.pos += 2
                    elif nxt == 0xFF:
                        self.pos += 1          # fill byte
                        continue
                    else:
                        self.marker = nxt
                        byte = 0
                else:
                    self.pos += 1
            elif self.marker is None:
                self.marker = 0xD9             # ran off the end: treat as EOI
            if self.marker is not None:
                # Fix (1.18.0): past the end of the entropy data only zeros are
                # fed. A few are normal look-ahead; many mean the header claims
                # a bigger image than the data holds, which would otherwise
                # let a tiny file cost a full-size decode.
                self.padding += 1
                if self.padding > MAX_PADDING_BYTES:
                    raise JpegFormatError("entropy data ends before the image does (truncated file).")
            self.acc = ((self.acc & ((1 << self.n) - 1)) << 8) | byte
            self.n += 8

    def bits(self, count: int) -> int:
        if count == 0:
            return 0
        if self.n < count:
            self._fill()
        self.n -= count
        return (self.acc >> self.n) & ((1 << count) - 1)

    def decode(self, table: _Huffman) -> int:
        if self.n < 16:
            self._fill()
        peek = (self.acc >> (self.n - LOOKAHEAD)) & ((1 << LOOKAHEAD) - 1)
        hit = table.fast[peek]
        if hit is not None:
            self.n -= hit[0]
            return hit[1]
        code = (self.acc >> (self.n - 16)) & 0xFFFF
        for length in range(LOOKAHEAD + 1, 17):
            value = code >> (16 - length)
            if value <= table.maxcode[length]:
                self.n -= length
                return table.symbols[table.valptr[length] + value - table.mincode[length]]
        raise JpegFormatError("entropy data holds a code that is in no Huffman table.")

    def restart(self, expected: int):
        """Discard the partial byte and consume the expected RSTn marker."""
        self.acc = 0
        self.n = 0
        self.padding = 0
        if self.marker is None:
            # skip to the next marker
            while self.pos + 1 < len(self.data) and not (
                    self.data[self.pos] == 0xFF and self.data[self.pos + 1] not in (0x00, 0xFF)):
                self.pos += 1
            if self.pos + 1 >= len(self.data):
                raise JpegFormatError("entropy data ended before a restart marker.")
            self.marker = self.data[self.pos + 1]
        if self.marker != 0xD0 + expected:
            raise JpegFormatError("restart marker missing or out of order.")
        self.pos += 2
        self.marker = None


def _extend(value: int, size: int) -> int:
    return value - (1 << size) + 1 if size and value < (1 << (size - 1)) else value


def _orientation(payload: bytes) -> int:
    """EXIF orientation (1-8) from an APP1 payload, or 1."""
    try:
        if payload[:6] != b"Exif\x00\x00":
            return 1
        tiff = payload[6:]
        endian = {b"II": "<", b"MM": ">"}[tiff[:2]]
        ifd = struct.unpack_from(endian + "I", tiff, 4)[0]
        count = struct.unpack_from(endian + "H", tiff, ifd)[0]
        for i in range(min(count, 512)):
            tag, kind, _, value = struct.unpack_from(endian + "HHI4s", tiff, ifd + 2 + 12 * i)
            if tag == 0x0112 and kind == 3:
                result = struct.unpack_from(endian + "H", value)[0]
                return result if 1 <= result <= 8 else 1
    except (KeyError, struct.error, IndexError):
        pass
    return 1


def _orient(width: int, height: int, pixels: bytes, orientation: int) -> tuple:
    if orientation == 1:
        return width, height, pixels
    rows = [pixels[y * width:(y + 1) * width] for y in range(height)]
    if orientation in (2, 4):
        rows = [r[::-1] for r in rows] if orientation == 2 else rows[::-1]
        return width, height, b"".join(rows)
    if orientation == 3:
        return width, height, b"".join(r[::-1] for r in rows[::-1])
    # 5-8 swap axes: transpose first
    cols = [bytes(rows[y][x] for y in range(height)) for x in range(width)]
    if orientation == 6:      # rotate 90 clockwise
        cols = [c[::-1] for c in cols]
    elif orientation == 7:    # transverse
        cols = [c[::-1] for c in cols[::-1]]
    elif orientation == 8:    # rotate 90 counter-clockwise
        cols = cols[::-1]
    return height, width, b"".join(cols)


def decode(data: bytes, max_pixels: int = MAX_OUTPUT_PIXELS) -> dict:
    """Decode a baseline JPEG to 8-bit grayscale, reduced if larger than ``max_pixels``."""
    if not isinstance(data, (bytes, bytearray)):
        raise JpegFormatError("JPEG data must be bytes.")
    data = bytes(data)
    if data[:2] != b"\xff\xd8":
        raise JpegFormatError("not a JPEG file (missing SOI marker).")
    qt = {}
    dc_tables, ac_tables = {}, {}
    frame = None
    restart_interval = 0
    orientation = 1
    plane = None
    pos = 2
    scans = 0
    while True:
        while pos < len(data) and data[pos] != 0xFF:
            pos += 1
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            break
        marker = data[pos]
        pos += 1
        if marker == 0xD9:
            break
        if 0xD0 <= marker <= 0xD7 or marker == 0x01:
            continue
        if pos + 2 > len(data):
            raise JpegFormatError("segment header is truncated.")
        length = struct.unpack_from(">H", data, pos)[0]
        if length < 2 or pos + length > len(data):
            raise JpegFormatError("segment length runs past the end of the file.")
        seg = data[pos + 2:pos + length]
        pos += length
        if marker == 0xDB:
            i = 0
            while i < len(seg):
                precision, tid = seg[i] >> 4, seg[i] & 15
                size = 128 if precision else 64
                if tid > 3 or i + 1 + size > len(seg):
                    raise JpegFormatError("quantisation table is malformed.")
                if precision:
                    values = struct.unpack_from(">64H", seg, i + 1)
                else:
                    values = seg[i + 1:i + 65]
                table = [0] * 64
                for k in range(64):
                    table[ZIGZAG[k]] = values[k]
                qt[tid] = table
                i += 1 + size
        elif marker == 0xC4:
            i = 0
            while i < len(seg):
                if i + 17 > len(seg):
                    raise JpegFormatError("Huffman table is truncated.")
                cls, tid = seg[i] >> 4, seg[i] & 15
                counts = seg[i + 1:i + 17]
                total = sum(counts)
                if cls > 1 or tid > 3 or i + 17 + total > len(seg) or total > 256:
                    raise JpegFormatError("Huffman table is malformed.")
                table = _Huffman(counts, seg[i + 17:i + 17 + total])
                (ac_tables if cls else dc_tables)[tid] = table
                i += 17 + total
        elif marker == 0xDD:
            if len(seg) < 2:
                raise JpegFormatError("DRI segment is truncated.")
            restart_interval = struct.unpack_from(">H", seg)[0]
        elif marker == 0xE1 and orientation == 1:
            orientation = _orientation(seg)
        elif marker in (0xC0, 0xC1):
            if frame is not None:
                raise JpegFormatError("more than one frame header.")
            if len(seg) < 6:
                raise JpegFormatError("frame header is truncated.")
            precision, height, width, ncomp = struct.unpack_from(">BHHB", seg)
            if precision != 8:
                raise JpegFormatError(f"{precision}-bit JPEG is not supported; only 8-bit.")
            if width == 0 or height == 0:
                raise JpegFormatError("JPEG with zero or deferred (DNL) height is not supported.")
            if width > MAX_DIMENSION or height > MAX_DIMENSION or width * height > MAX_SOURCE_PIXELS:
                raise JpegFormatError("image is larger than the supported maximum.")
            if ncomp not in (1, 3, 4) or len(seg) < 6 + 3 * ncomp:
                raise JpegFormatError("frame header has an unsupported component count.")
            comps = []
            for c in range(ncomp):
                cid, sampling, tq = seg[6 + 3 * c:9 + 3 * c]
                h, v = sampling >> 4, sampling & 15
                if not (1 <= h <= 4 and 1 <= v <= 4) or tq > 3:
                    raise JpegFormatError("frame header has invalid sampling or table numbers.")
                comps.append({"id": cid, "h": h, "v": v, "tq": tq, "pred": 0})
            hmax = max(c["h"] for c in comps)
            vmax = max(c["v"] for c in comps)
            mcux = -(-width // (8 * hmax))
            mcuy = -(-height // (8 * vmax))
            y = comps[0]
            scale = 1
            while scale < 8 and (width // scale) * (height // scale) > max_pixels:
                scale *= 2
            n = 8 // scale
            pw, ph = mcux * y["h"] * n, mcuy * y["v"] * n
            plane = bytearray(pw * ph)
            frame = {"width": width, "height": height, "comps": comps, "hmax": hmax, "vmax": vmax,
                     "mcux": mcux, "mcuy": mcuy, "n": n, "scale": scale, "pw": pw, "ph": ph}
        elif marker in (0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            kind = "progressive" if marker in (0xC2, 0xC6, 0xCA, 0xCE) else (
                "lossless" if marker in (0xC3, 0xC7, 0xCB, 0xCF) else "hierarchical")
            coding = " arithmetic-coded" if marker >= 0xC9 else ""
            raise JpegFormatError(f"{kind}{coding} JPEG is not supported; save it as baseline "
                                  f"JPEG or PNG.")
        elif marker == 0xDA:
            if frame is None:
                raise JpegFormatError("scan before the frame header.")
            if not seg or len(seg) < 1 + 2 * seg[0] + 3:
                raise JpegFormatError("scan header is truncated.")
            scan_comps = []
            for i in range(seg[0]):
                cid, tables = seg[1 + 2 * i], seg[2 + 2 * i]
                comp = next((c for c in frame["comps"] if c["id"] == cid), None)
                if comp is None:
                    raise JpegFormatError("scan names a component the frame does not have.")
                td, ta = tables >> 4, tables & 15
                if td not in dc_tables or ta not in ac_tables or comp["tq"] not in qt:
                    raise JpegFormatError("scan uses a Huffman or quantisation table that was "
                                          "never defined.")
                scan_comps.append((comp, dc_tables[td], ac_tables[ta], qt[comp["tq"]]))
            pos = _decode_scan(data, pos, frame, scan_comps, restart_interval, plane)
            scans += 1
        # APPn, COM and anything else: skipped
    if frame is None or scans == 0:
        raise JpegFormatError("JPEG has no frame or no scan.")
    return _finish(frame, plane, orientation)


def _decode_scan(data, pos, frame, scan_comps, restart_interval, plane) -> int:
    for comp, _, _, _ in scan_comps:
        comp["pred"] = 0
    bits = _Bits(data, pos)
    n = frame["n"]
    pw = frame["pw"]
    basis = _basis(n)
    luma = frame["comps"][0]
    single = len(scan_comps) == 1
    if single:
        comp = scan_comps[0][0]
        bw = -(-(-(-frame["width"] * comp["h"] // frame["hmax"])) // 8)
        bh = -(-(-(-frame["height"] * comp["v"] // frame["vmax"])) // 8)
        units = [((bx, by),) for by in range(bh) for bx in range(bw)]
    else:
        units = None
        total = frame["mcux"] * frame["mcuy"]
    count = len(units) if single else total
    restart_index = 0
    for unit in range(count):
        if restart_interval and unit and unit % restart_interval == 0:
            bits.restart(restart_index)
            restart_index = (restart_index + 1) & 7
            for c, _, _, _ in scan_comps:
                c["pred"] = 0
        for comp, dc, ac, q in scan_comps:
            if single:
                blocks = units[unit]
            else:
                mx, my = unit % frame["mcux"], unit // frame["mcux"]
                blocks = [(mx * comp["h"] + bx, my * comp["v"] + by)
                          for by in range(comp["v"]) for bx in range(comp["h"])]
            for bx, by in blocks:
                keep = comp is luma
                coef = [0] * 64 if keep else None
                size = bits.decode(dc)
                if size > 11:
                    raise JpegFormatError("DC coefficient size is out of range.")
                comp["pred"] += _extend(bits.bits(size), size)
                if keep:
                    coef[0] = comp["pred"] * q[0]
                k = 1
                while k < 64:
                    rs = bits.decode(ac)
                    run, size = rs >> 4, rs & 15
                    if size == 0:
                        if run != 15:
                            break
                        k += 16
                        continue
                    k += run
                    if k > 63 or size > 10:
                        raise JpegFormatError("AC coefficient run or size is out of range.")
                    value = _extend(bits.bits(size), size)
                    if keep:
                        z = ZIGZAG[k]
                        if (z >> 3) < n and (z & 7) < n:
                            coef[z] = value * q[z]
                    k += 1
                if keep:
                    _idct_into(coef, n, basis, plane, pw, bx * n, by * n)
    # leave pos at the marker that ended the scan
    p = bits.pos
    return p


def _idct_into(coef, n, basis, plane, pw, ox, oy):
    if n == 1:
        v = int(round(coef[0] / 8.0 + 128))
        plane[oy * pw + ox] = 0 if v < 0 else 255 if v > 255 else v
        return
    tmp = []
    for v in range(n):
        row = coef[v * 8:v * 8 + n]
        if any(row):
            tmp.append([sum(b[u] * row[u] for u in range(n)) for b in basis])
        else:
            tmp.append(None)
    for y in range(n):
        by = basis[y]
        base = (oy + y) * pw + ox
        for x in range(n):
            s = 128.0
            for v in range(n):
                t = tmp[v]
                if t is not None:
                    s += by[v] * t[x]
            val = int(s + 0.5) if s > 0 else 0
            plane[base + x] = 255 if val > 255 else val


def _finish(frame, plane, orientation) -> dict:
    scale = frame["scale"]
    width = -(-frame["width"] // scale)
    height = -(-frame["height"] // scale)
    luma = frame["comps"][0]
    pw = frame["pw"]
    fx = frame["hmax"] // luma["h"] if frame["hmax"] % luma["h"] == 0 else None
    fy = frame["vmax"] // luma["v"] if frame["vmax"] % luma["v"] == 0 else None
    if fx is None or fy is None:
        raise JpegFormatError("luminance sampling factors do not divide the maximum.")
    out = bytearray(width * height)
    for y in range(height):
        src = (y // fy) * pw
        if fx == 1:
            out[y * width:(y + 1) * width] = plane[src:src + width]
        else:
            out[y * width:(y + 1) * width] = bytes(plane[src + x // fx] for x in range(width))
    width, height, pixels = _orient(width, height, bytes(out), orientation)
    kind = "gray" if len(frame["comps"]) == 1 else "colour"
    return {"width": width, "height": height, "pixels": pixels,
            "source_format": f"jpeg_baseline_{kind}", "scale": scale, "orientation": orientation}
