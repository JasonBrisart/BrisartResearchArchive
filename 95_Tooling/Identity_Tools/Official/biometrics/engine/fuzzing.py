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
damaged in the ways files really get damaged or tampered with: bit flips,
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
- run(...) -- Both; returns ``{"cases", "findings"}``.
- summary_lines(report) -- Printable lines.

A finding is ``{"modality", "target", "mutation", "case", "problem"}``;
``case`` is the iteration number, so ``seed`` plus ``case`` reproduces it.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.modalities
- biometrics.features.capture_quality, presentation_attack
- biometrics.samples.dataset (person_seed), sample_generator (CAPTURE_FILES)
Standard library: math, random, struct, tempfile, time, pathlib.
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
from pathlib import Path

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
            original = valid.read_bytes()
            mutations = [m for m in MUTATIONS if m != "csv_cells" or suffix in _TEXT_SUFFIXES]
            for case in range(iterations):
                rng = random.Random(f"{seed}|{modality}|{case}")
                mutation = rng.choice(mutations)
                data = MUTATIONS[mutation](original, rng)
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


def run(modality_names=None, iterations: int = 200, seed: str = "fuzz",
        time_limit: float = 5.0) -> dict:
    """Input and compare() fuzzing together."""
    input_cases, input_findings = fuzz_inputs(modality_names, iterations, seed, time_limit)
    compare_cases, compare_findings = fuzz_compare(modality_names, iterations, seed)
    return {"seed": seed, "iterations": iterations, "modalities": _names(modality_names),
            "cases": input_cases + compare_cases, "findings": input_findings + compare_findings}


def summary_lines(report: dict, limit: int = 50) -> list:
    """The report as printable lines, listing at most ``limit`` findings."""
    findings = report["findings"]
    lines = [f"fuzzed {len(report['modalities'])} modalities, {report['cases']} cases, "
             f"seed {report['seed']!r}: {len(findings)} finding(s)"]
    for f in findings[:limit]:
        lines.append(f"  {f['modality']} {f['target']} ({f['mutation']}, case {f['case']}): {f['problem']}")
    if len(findings) > limit:
        lines.append(f"  ... and {len(findings) - limit} more (see --report-json)")
    return lines
