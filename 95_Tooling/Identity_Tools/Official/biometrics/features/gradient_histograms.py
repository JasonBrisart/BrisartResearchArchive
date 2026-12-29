"""
File: biometrics/features/gradient_histograms.py

Purpose
-------
Image descriptors built from histograms of gradient direction, shared by the
image modalities that describe shape by its edges: face (one descriptor per
facial region) and ear (one descriptor for the whole ear).

Public interface:
- to_rows(width, height, pixels) -- Byte pixels as a list of float rows.
- local_normalise(rows, window, floor) -- Each pixel relative to the mean and
  spread of its own window x window neighbourhood, so lighting level and
  contrast matter little.
- gradient_field(rows, bins, soft=False) -- 3 x 3 box smoothing, then
  central-difference gradient magnitude and direction bin (``bins`` bins
  over 0-180 degrees) for every pixel; with ``soft``, each direction is
  shared between its two nearest bins (face since 1.21.0).
- cell_histograms(field, box, grid, bins, edge_floor, quality_scale) -- For a
  pixel box (x0, y0, x1, y1), one direction histogram per grid cell weighted
  by gradient magnitude (split between two bins for a soft field), scaled to unit length, plus a 0-1 quality: the share
  of edge pixels that are strong, relative to ``quality_scale``.
- correlation(x, y) -- Pearson correlation of two equal-length lists; -1.0
  when either is constant.

Design notes:

These are the steps face_features used privately in 1.11.0, moved here when
ear_features needed them. Hard binning (the default) is unchanged, so ear and
periocular templates are not affected by the soft option.

Communication / relationships
-----------------------------
Standard library: math.
Imported by:
- biometrics/features/ear_features.py, face_features.py, periocular_features.py,
  vein_features.py
Covered by tests: biometrics/tests/test_face_features.py,
biometrics/tests/test_body_modalities.py, biometrics/tests/test_reader_accuracy_121.py.

Settings / parameters
---------------------
No module-level constants; every caller passes its own window, bin count,
grid and floors.

Edge cases
----------
- A box that lies partly outside the field only counts the pixels inside it;
  a box wholly outside gives an all-zero histogram and quality 0.0.
- correlation() returns -1.0 (worst) rather than dividing by zero when either
  input has no spread.

Known limitations
-----------------
- Pure Python over nested lists: about a second per 100 x 100 image for the
  normalise-and-gradient pass, which bounds how large callers make their
  working images.

Examples
--------
::

    from biometrics.features import gradient_histograms as gh
    rows = gh.to_rows(width, height, pixels)
    field = gh.gradient_field(gh.local_normalise(rows, 15, 12.0), 8)
    descriptor, quality = gh.cell_histograms(field, (0, 0, width, height),
                                             (6, 4), 8, 0.25, 0.35)
"""

import math


def to_rows(width: int, height: int, pixels: bytes) -> list:
    """Byte pixels as ``height`` lists of ``width`` floats."""
    return [[float(v) for v in pixels[r * width:(r + 1) * width]] for r in range(height)]


def local_normalise(rows: list, window: int, floor: float) -> list:
    """Each pixel minus its neighbourhood mean, over the neighbourhood spread plus ``floor``."""
    height, width = len(rows), len(rows[0])
    sums = [[0.0] * (width + 1) for _ in range(height + 1)]
    squares = [[0.0] * (width + 1) for _ in range(height + 1)]
    for r in range(height):
        run = run_sq = 0.0
        for c in range(width):
            v = rows[r][c]
            run += v
            run_sq += v * v
            sums[r + 1][c + 1] = sums[r][c + 1] + run
            squares[r + 1][c + 1] = squares[r][c + 1] + run_sq
    half = window // 2
    out = []
    for r in range(height):
        r0, r1 = max(0, r - half), min(height, r + half + 1)
        line = []
        for c in range(width):
            c0, c1 = max(0, c - half), min(width, c + half + 1)
            area = (r1 - r0) * (c1 - c0)
            total = sums[r1][c1] - sums[r0][c1] - sums[r1][c0] + sums[r0][c0]
            total_sq = squares[r1][c1] - squares[r0][c1] - squares[r1][c0] + squares[r0][c0]
            mean = total / area
            spread = math.sqrt(max(total_sq / area - mean * mean, 0.0))
            line.append((rows[r][c] - mean) / (spread + floor))
        out.append(line)
    return out


def _box_smooth(rows: list) -> list:
    height, width = len(rows), len(rows[0])
    out = []
    for r in range(height):
        line = []
        for c in range(width):
            total = count = 0
            for y in range(max(0, r - 1), min(height, r + 2)):
                for x in range(max(0, c - 1), min(width, c + 2)):
                    total += rows[y][x]
                    count += 1
            line.append(total / count)
        out.append(line)
    return out


def gradient_field(rows: list, bins: int, soft: bool = False) -> tuple:
    """(magnitude rows, direction-bin rows) after 3 x 3 box smoothing.

    With ``soft``, (magnitude rows, lower-bin rows, fraction rows): each
    direction is split between its two nearest bin centres (wrapping at 180
    degrees), so an edge turning slightly moves weight gradually between bins
    instead of jumping from one to the next.
    """
    rows = _box_smooth(rows)
    height, width = len(rows), len(rows[0])
    magnitude = [[0.0] * width for _ in range(height)]
    direction = [[0] * width for _ in range(height)]
    fraction = [[0.0] * width for _ in range(height)] if soft else None
    for r in range(height):
        for c in range(width):
            gx = rows[r][min(c + 1, width - 1)] - rows[r][max(c - 1, 0)]
            gy = rows[min(r + 1, height - 1)][c] - rows[max(r - 1, 0)][c]
            magnitude[r][c] = math.hypot(gx, gy)
            angle = math.atan2(gy, gx) % math.pi
            if soft:
                position = angle / math.pi * bins - 0.5
                low = math.floor(position)
                direction[r][c] = low % bins
                fraction[r][c] = position - low
            else:
                direction[r][c] = min(bins - 1, int(angle / math.pi * bins))
    return (magnitude, direction, fraction) if soft else (magnitude, direction)


def cell_histograms(field: tuple, box: tuple, grid: tuple, bins: int,
                    edge_floor: float, quality_scale: float) -> tuple:
    """(unit-length histogram list, quality) for pixel box ``(x0, y0, x1, y1)``."""
    magnitude, direction = field[0], field[1]
    fraction = field[2] if len(field) == 3 else None
    height, width = len(magnitude), len(magnitude[0])
    x0, y0, x1, y1 = box
    cols, rows = grid
    out = [0.0] * (cols * rows * bins)
    strong = total = 0
    for r in range(max(0, y0), min(height, y1)):
        cell_r = min(rows - 1, (r - y0) * rows // max(1, y1 - y0))
        for c in range(max(0, x0), min(width, x1)):
            cell_c = min(cols - 1, (c - x0) * cols // max(1, x1 - x0))
            m = magnitude[r][c]
            if m < edge_floor:
                continue
            base = (cell_r * cols + cell_c) * bins
            if fraction is None:
                out[base + direction[r][c]] += m
            else:
                f = fraction[r][c]
                out[base + direction[r][c]] += m * (1.0 - f)
                out[base + (direction[r][c] + 1) % bins] += m * f
            total += 1
            strong += m > 2 * edge_floor
    norm = math.sqrt(sum(v * v for v in out))
    if norm > 0:
        out = [v / norm for v in out]
    quality = min(1.0, strong / total / quality_scale) if total else 0.0
    return out, quality


def correlation(x: list, y: list) -> float:
    """Pearson correlation of two equal-length lists; -1.0 if either is constant."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
    sxx = sum((p - mx) ** 2 for p in x)
    syy = sum((q - my) ** 2 for q in y)
    if sxx <= 0 or syy <= 0:
        return -1.0
    return sxy / math.sqrt(sxx * syy)
