"""
File: biometrics/engine/fuzzing.py

Purpose
-------
Throw damaged, truncated, oversized and random input at every place the
biometrics code reads something it did not write itself -- each modality's
capture reader and feature extractor, the capture-quality checks, the
presentation-attack screen and every compare() -- and report anything that
fails the wrong way. A reader that is handed garbage must either return a
well-formed template or refuse with an ordinary error; it must never crash
with an unexpected exception, hang, return non-finite numbers, return a
template of the wrong length, or let a malformed template score above 0.

The inputs start from a valid synthetic capture of each modality and are
damaged in the ways files really get damaged or tampered with (images are
also tried as plain-text grayscale, black-and-white and 16-bit Netpbm, RGB PNG and 24-bit BMP, and
clips as compressed and uncompressed BRVID002, so every decoder is reached): bit flips,
truncation, bytes inserted or deleted, a block overwritten, header fields
replaced with huge, zero or negative sizes, CSV cells replaced with NaN,
infinity, huge numbers or text, and pure random bytes. Every mutation is
derived from the seed, so a finding can be replayed exactly.

Public interface:
- class FuzzError(ValueError) -- Raised on bad parameters.
- EXPECTED_ERRORS -- Exception types a reader may raise on bad input.
- fuzz_inputs(modality_names=None, iterations=200, seed="fuzz",
  time_limit=5.0, workdir=None) -- Mutated-file findings for the readers,
  quality checks and attack screen.
- fuzz_compare(modality_names=None, iterations=200, seed="fuzz") --
  Malformed-template findings for compare().
- run(..., workers=1) -- Both, one modality per worker process; returns
  ``{"cases", "cases_per_modality", "findings"}``.
- summary_lines(report) -- Printable lines.

A finding is ``{"modality", "target", "mutation", "case", "problem"}``;
``case`` is the iteration number, so ``seed`` plus ``case`` reproduces it.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm, video (alternate base formats)
- biometrics.engine.modalities
- biometrics.features.capture_quality, presentation_attack
- biometrics.samples.dataset (person_seed), sample_generator (CAPTURE_FILES)
Standard library: math, multiprocessing, random, struct, tempfile, time, zlib, pathlib.
Imported by: biometrics/app.py (``fuzz`` command).
Covered by tests: biometrics/tests/test_fuzzing.py.

Settings / parameters
---------------------
- iterations (default 200 per modality, 1 to 100,000).
- time_limit (default 5.0 s) -- A single read slower than this is a
  finding (a possible hang or resource-exhaustion input).
- MAX_SCORE_FOR_MALFORMED = 0.0 -- What compare() may give a template that
  is the wrong length or holds a non-finite number.

Edge cases
----------
- Reads run in this process, so a true infinite loop would stop the run
  rather than be reported; the time limit catches inputs that are slow but
  finish.
- An unknown modality or an out-of-range count raises FuzzError.

Known limitations
-----------------
- Mutation fuzzing from one valid seed file; it does not learn which inputs
  reach new code (no coverage guidance), so rare deep paths can be missed.
- Memory use is not measured, only time.

Examples
--------
::

    from biometrics.engine import fuzzing
    report = fuzzing.run(["face", "dna"], iterations=100)
    assert not report["findings"], report["findings"][:3]
"""

import math
import random
import struct
import tempfile
import time
import zlib
from pathlib import Path

from biometrics.codecs import pgm, png, video
from biometrics.engine import modalities
from biometrics.features import capture_quality, presentation_attack
from biometrics.samples import dataset, sample_generator

EXPECTED_ERRORS = (ValueError, OSError, EOFError, UnicodeDecodeError, struct.error)
MAX_SCORE_FOR_MALFORMED = 0.0
MAX_ITERATIONS = 100000
_TEXT_SUFFIXES = (".csv",)


class FuzzError(ValueError):
    """Raised on bad fuzzing parameters."""


def _names(modality_names) -> list:
    names = sorted(sample_generator.CAPTURE_FILES) if modality_names is None else list(dict.fromkeys(modality_names))
    unknown = [n for n in names if n not in sample_generator.CAPTURE_FILES]
    if not names or unknown:
        raise FuzzError(f"unknown modalities {unknown}.")
    return names


def _iterations(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= MAX_ITERATIONS:
        raise FuzzError(f"iterations must be a whole number from 1 to {MAX_ITERATIONS}.")
    return value


# ---------------------------------------------------------------- mutations
def _flip_bits(data: bytes, rng) -> bytes:
    out = bytearray(data)
    for _ in range(rng.randint(1, 8)):
        if out:
            i = rng.randrange(len(out))
            out[i] ^= 1 << rng.randrange(8)
    return bytes(out)


def _truncate(data: bytes, rng) -> bytes:
    return data[:rng.randint(0, max(0, len(data) - 1))]


def _insert(data: bytes, rng) -> bytes:
    i = rng.randint(0, len(data))
    return data[:i] + bytes(rng.randrange(256) for _ in range(rng.randint(1, 64))) + data[i:]


def _delete(data: bytes, rng) -> bytes:
    if not data:
        return data
    i = rng.randrange(len(data))
    return data[:i] + data[i + rng.randint(1, 64):]


def _overwrite_block(data: bytes, rng) -> bytes:
    if not data:
        return data
    out = bytearray(data)
    i = rng.randrange(len(out))
    for j in range(i, min(len(out), i + rng.randint(1, 256))):
        out[j] = rng.choice((0, 255, rng.randrange(256)))
    return bytes(out)


def _header_numbers(data: bytes, rng) -> bytes:
    """Replace a number in the first 64 bytes with a huge, zero or negative one."""
    head, tail = data[:64], data[64:]
    text = head.decode("latin-1")
    digits = [i for i, ch in enumerate(text) if ch.isdigit()]
    if digits:
        i = rng.choice(digits)
        j = i
        while j < len(text) and text[j].isdigit():
            j += 1
        replacement = rng.choice(("0", "-1", "99999999", "4294967295", "18446744073709551616"))
        return (text[:i] + replacement + text[j:]).encode("latin-1") + tail
    # Binary headers: overwrite 4 bytes with an extreme 32-bit value.
    out = bytearray(data)
    if len(out) >= 8:
        i = rng.randrange(0, min(len(out) - 4, 60))
        out[i:i + 4] = struct.pack("<I", rng.choice((0, 1, 0x7FFFFFFF, 0xFFFFFFFF)))
    return bytes(out)


def _csv_cells(data: bytes, rng) -> bytes:
    try:
        lines = data.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return data
    if len(lines) < 2:
        return data
    for _ in range(rng.randint(1, 5)):
        r = rng.randrange(len(lines))
        cells = lines[r].split(",")
        cells[rng.randrange(len(cells))] = rng.choice(
            ("nan", "NaN", "inf", "-inf", "1e308", "-1e308", "1e400", "", "x", "0x10",
             "9" * 400, "-0", "\u00e9", "1,2"))
        lines[r] = ",".join(cells)
    if rng.random() < 0.2:
        lines = lines[:1] + lines[1:] * rng.randint(2, 50)   # many rows
    return ("\n".join(lines) + "\n").encode("utf-8")


def _random_bytes(_data: bytes, rng) -> bytes:
    return bytes(rng.randrange(256) for _ in range(rng.randint(0, 4096)))


MUTATIONS = {
    "flip_bits": _flip_bits, "truncate": _truncate, "insert": _insert, "delete": _delete,
    "overwrite_block": _overwrite_block, "header_numbers": _header_numbers,
    "csv_cells": _csv_cells, "random_bytes": _random_bytes,
}


# ---------------------------------------------------------------- checks
def _check_vector(modality, vector) -> str:
    if not isinstance(vector, list):
        return f"returned {type(vector).__name__}, not a list"
    expected = modalities.vector_length(modality)
    if expected and len(vector) != expected:
        return f"returned {len(vector)} values, expected {expected}"
    for value in vector:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            return f"returned a non-finite or non-numeric value {value!r}"
    return ""


def _attempt(call, time_limit):
    """(result, problem, slow) of calling ``call``; ordinary refusals are not problems."""
    start = time.perf_counter()
    try:
        result = call()
        problem = ""
    except EXPECTED_ERRORS:
        result, problem = None, ""
    except RecursionError as exc:
        result, problem = None, f"RecursionError: {exc}"
    except Exception as exc:  # noqa: BLE001 - any other exception is the finding
        result, problem = None, f"{type(exc).__name__}: {exc}"
    elapsed = time.perf_counter() - start
    return result, problem, elapsed > time_limit, elapsed


def _rgb_png(w: int, h: int, px: bytes) -> bytes:
    """The image as an RGB PNG with Sub filtering, so the colour PNG path is reached."""
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))
    rows = []
    for y in range(h):
        row = bytearray()
        for x in range(w):
            v = px[y * w + x]
            row += bytes((v, v, v))
        filtered = bytes(row[:3]) + bytes((row[i] - row[i - 3]) & 0xFF for i in range(3, len(row)))
        rows.append(b"\x01" + filtered)
    return (png.PNG_SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))


def _bmp24(w: int, h: int, px: bytes) -> bytes:
    """The image as a bottom-up 24-bit BMP."""
    stride = (w * 3 + 3) & ~3
    body = bytearray()
    for y in range(h - 1, -1, -1):
        row = bytearray()
        for x in range(w):
            v = px[y * w + x]
            row += bytes((v, v, v))
        body += row + bytes(stride - len(row))
    header = struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, 0, len(body), 0, 0, 0, 0)
    return b"BM" + struct.pack("<IHHI", 54 + len(body), 0, 0, 54) + header + bytes(body)


def _base_files(valid: Path, suffix: str) -> list:
    """The valid capture, plus the same capture in every other format the reader accepts.

    Images are also tried as plain grayscale (P2), black-and-white (P4) and
    16-bit binary (P5) Netpbm, RGB PNG and 24-bit BMP; clips also as BRVID002, compressed and not,
    with timestamps. Each case damages one of these, so the fuzzer reaches
    every decoder path, not only the one the generator writes.
    """
    original = valid.read_bytes()
    bases = [original]
    if suffix == ".pgm":
        image = pgm.decode(original)
        w, h, px = image["width"], image["height"], image["pixels"]
        bases.append(f"P2\n{w} {h}\n255\n".encode() + " ".join(map(str, px)).encode() + b"\n")
        bases.append(pgm.encode_pbm(w, h, px))
        bases.append(f"P5\n{w} {h}\n65535\n".encode() + b"".join(bytes((v, v)) for v in px))
        bases.append(_rgb_png(w, h, px))
        bases.append(_bmp24(w, h, px))
    elif suffix == ".brvid":
        clip = video.decode(original)
        count = len(clip["frames"])
        for compress in (True, False):
            bases.append(video.encode(clip["width"], clip["height"], clip["frame_rate"], clip["frames"],
                                      version=2, compress=compress,
                                      timestamps_us=[i * 100000 for i in range(count)]))
    return bases


def fuzz_inputs(modality_names=None, iterations: int = 200, seed: str = "fuzz",
                time_limit: float = 5.0, workdir=None) -> tuple:
    """(cases run, findings) for the readers, quality checks and attack screen."""
    names, iterations = _names(modality_names), _iterations(iterations)
    findings, cases = [], 0
    with tempfile.TemporaryDirectory(dir=workdir) as tmp:
        for modality in names:
            suffix, writer = sample_generator.CAPTURE_FILES[modality]
            valid = Path(tmp) / f"valid{suffix}"
            writer(valid, dataset.person_seed(seed, 0), 1)
            bases = _base_files(valid, suffix)
            mutations = [m for m in MUTATIONS if m != "csv_cells" or suffix in _TEXT_SUFFIXES]
            for case in range(iterations):
                rng = random.Random(f"{seed}|{modality}|{case}")
                mutation = rng.choice(mutations)
                data = MUTATIONS[mutation](bases[case % len(bases)], rng)
                path = Path(tmp) / f"case{suffix}"
                path.write_bytes(data)
                targets = [("extract", lambda: modalities.extract_from_path(modality, path)),
                           ("quality", lambda: capture_quality.assess(modality, path))]
                if presentation_attack.applies_to(modality):
                    targets.append(("attack_screen", lambda: presentation_attack.assess_image(path)))
                for target, call in targets:
                    cases += 1
                    result, problem, slow, elapsed = _attempt(call, time_limit)
                    if not problem and result is not None and target == "extract":
                        problem = _check_vector(modality, result)
                    if slow:
                        problem = (problem + "; " if problem else "") + f"took {elapsed:.1f} s"
                    if problem:
                        findings.append({"modality": modality, "target": target, "mutation": mutation,
                                         "case": case, "problem": problem})
    return cases, findings


def _malformed_vectors(length: int, rng) -> list:
    good = [rng.uniform(-1, 1) for _ in range(length)]
    variants = []
    for bad in (float("nan"), float("inf"), float("-inf")):
        v = list(good)
        v[rng.randrange(length)] = bad
        variants.append(("non-finite", v))
    variants.append(("huge", [1e308 * rng.choice((1, -1)) for _ in range(length)]))
    variants.append(("strings", ["x"] * length))
    variants.append(("none", [None] * length))
    variants.append(("short", good[:-1]))
    variants.append(("long", good + [0.0]))
    variants.append(("empty", []))
    return [(name, good, v) for name, v in variants]


def fuzz_compare(modality_names=None, iterations: int = 200, seed: str = "fuzz") -> tuple:
    """(cases run, findings) for compare() with malformed templates."""
    names, iterations = _names(modality_names), _iterations(iterations)
    findings, cases = [], 0
    for modality in names:
        length = modalities.vector_length(modality)
        for case in range(max(1, iterations // 20)):
            rng = random.Random(f"{seed}|compare|{modality}|{case}")
            for name, good, bad in _malformed_vectors(length, rng):
                for a, b in ((good, bad), (bad, good)):
                    cases += 1
                    try:
                        score = modalities.compare(modality, a, b)
                    except EXPECTED_ERRORS + (TypeError,):
                        continue
                    except Exception as exc:  # noqa: BLE001
                        problem = f"{type(exc).__name__}: {exc}"
                    else:
                        if (isinstance(score, bool) or not isinstance(score, (int, float))
                                or not math.isfinite(score) or not 0.0 <= score <= 1.0):
                            problem = f"score {score!r} is outside [0, 1]"
                        elif name not in ("huge",) and score > MAX_SCORE_FOR_MALFORMED:
                            problem = f"malformed template ({name}) scored {score:.4f}"
                        else:
                            continue
                    findings.append({"modality": modality, "target": "compare", "mutation": name,
                                     "case": case, "problem": problem})
    return cases, findings


def _one_modality(job) -> tuple:
    modality, iterations, seed, time_limit = job
    input_cases, input_findings = fuzz_inputs([modality], iterations, seed, time_limit)
    compare_cases, compare_findings = fuzz_compare([modality], iterations, seed)
    return modality, input_cases + compare_cases, input_findings + compare_findings


def run(modality_names=None, iterations: int = 200, seed: str = "fuzz",
        time_limit: float = 5.0, workers: int = 1) -> dict:
    """Input and compare() fuzzing together, one modality per worker process.

    ``workers`` above 1 runs modalities in parallel processes (each modality's
    cases stay in order, so results are the same as with one worker).
    """
    names, iterations = _names(modality_names), _iterations(iterations)
    if isinstance(workers, bool) or not isinstance(workers, int) or not 1 <= workers <= 64:
        raise FuzzError("workers must be a whole number from 1 to 64.")
    jobs = [(m, iterations, seed, time_limit) for m in names]
    if workers == 1 or len(jobs) == 1:
        results = [_one_modality(job) for job in jobs]
    else:
        import multiprocessing
        with multiprocessing.Pool(min(workers, len(jobs))) as pool:
            results = pool.map(_one_modality, jobs)
    per_modality = {m: cases for m, cases, _f in results}
    findings = [f for _m, _c, fs in results for f in fs]
    return {"seed": seed, "iterations": iterations, "modalities": names,
            "cases": sum(per_modality.values()), "cases_per_modality": per_modality,
            "findings": findings}


def summary_lines(report: dict, limit: int = 50) -> list:
    """The report as printable lines, listing at most ``limit`` findings."""
    findings = report["findings"]
    lines = [f"fuzzed {len(report['modalities'])} modalities, {report['cases']} cases, "
             f"seed {report['seed']!r}: {len(findings)} finding(s)"]
    for modality, cases in report.get("cases_per_modality", {}).items():
        lines.append(f"  {modality}: {cases} cases")
    for f in findings[:limit]:
        lines.append(f"  {f['modality']} {f['target']} ({f['mutation']}, case {f['case']}): {f['problem']}")
    if len(findings) > limit:
        lines.append(f"  ... and {len(findings) - limit} more (see --report-json)")
    return lines
