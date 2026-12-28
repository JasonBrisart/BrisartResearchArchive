"""
File: biometrics/features/dna_features.py

Purpose
-------
Compare DNA profiles of the kind forensic laboratories report: the allele
pair (repeat counts) at each of up to 23 short tandem repeat (STR) loci plus
the Amelogenin sex marker. The sample may come from a saliva or cheek swab,
blood or anything else typed into the same report; this module only reads
the report.

Public interface:
- class DnaProfileError(ValueError) -- Raised when a profile or template
  cannot be processed.
- LOCI / AUTOSOMAL -- Supported loci in template order.
- parse_profile(text) -- ``{locus: (low allele, high allele)}``.
- vector_from_genotypes(genotypes) / extract_from_text(text) /
  extract_from_file(path) -- Template.
- locus_comparison(vector_a, vector_b) -- Loci compared, matched and
  mismatched, and whether the sex markers agree.
- compare(vector_a, vector_b) -- Similarity in [0.0, 1.0].

A profile is a CSV with the header ``locus,allele_1,allele_2``. Locus names
are matched without case, spaces or hyphens (``Penta D`` = ``PENTAD``), with
aliases AMEL, THO1, PENTA_D and PENTA_E. An allele is a repeat count from 1 to
99, optionally with a .1-.3 microvariant (``9.3``); Amelogenin takes X or Y.
One allele means homozygous. The template holds two values per locus in LOCI
order (0, 0 when untyped).

compare() looks only at autosomal loci typed in both profiles. Its score is
the share whose genotypes agree exactly; with fewer than MIN_COMPARED_LOCI
in common it is 0.0, and a sex-marker disagreement caps it at
SEX_MISMATCH_CAP.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.text_tables (text reading and CSV parsing)
Standard library: math, re.
Imported by:
- biometrics/engine/modalities.py (registers extract_from_file and compare)
Covered by tests: biometrics/tests/test_record_modalities.py,
biometrics/tests/test_new_modalities_flow.py.

Settings / parameters
---------------------
- LOCI -- The 20 CODIS core loci, Penta D, Penta E, SE33, then Amelogenin.
- MIN_ENROL_LOCI = 8 / MIN_COMPARED_LOCI = 8 -- Typed autosomal loci needed
  in a profile, and in common for a comparison.
- SEX_MISMATCH_CAP = 0.5 / MAX_FILE_BYTES = 64 KiB.
- FEATURE_VECTOR_LENGTH = 48.
- The default match threshold, 0.95, lives in biometrics/engine/modalities.py:
  with 20 loci in common, one disagreeing locus is tolerated (a typing error
  or a lost allele); two are not.

Edge cases
----------
- parse_profile() raises DnaProfileError for a wrong header, an unknown or
  repeated locus, a locus with no allele, an invalid allele, or fewer than
  MIN_ENROL_LOCI typed autosomal loci; a malformed CSV raises
  text_tables.TextTableError (a ValueError).
- compare() raises DnaProfileError when the vectors differ in length; it
  returns 0.0 for a wrong-length template or values outside 0-100.

Known limitations
-----------------
- Exact genotype agreement, not a likelihood ratio: there are no population
  allele frequencies, so the score does not say how rare a profile is.
  Identical twins share a profile, and close relatives share many loci
  (KI-026).
- Mixtures of more than one person, allele drop-out, stutter and other lab
  artefacts are not handled; the report is taken as correct.
- Nothing reads DNA: a profile comes from a laboratory, takes hours to days,
  and the report file can be forged by anyone who can write a CSV. Useful
  as a record-keeping and matching tool, not as a live check at a door
  (KI-024).
- DNA profiles are highly sensitive personal data; templates are sealed like
  every other template, but the source report on disk is not.

Examples
--------
::

    from biometrics.features import dna_features
    a = dna_features.extract_from_file("alice_dna.csv")
    b = dna_features.extract_from_file("retest.csv")
    dna_features.locus_comparison(a, b)  # {"compared": 20, "matched": 20, ...}
"""

import math
import re

from biometrics.codecs import text_tables

LOCI = (
    "CSF1PO", "D3S1358", "D5S818", "D7S820", "D8S1179", "D13S317", "D16S539",
    "D18S51", "D21S11", "FGA", "TH01", "TPOX", "VWA", "D1S1656", "D2S441",
    "D2S1338", "D10S1248", "D12S391", "D19S433", "D22S1045",
    "PENTAD", "PENTAE", "SE33", "AMELOGENIN",
)
AUTOSOMAL = LOCI[:-1]
ALIASES = {"AMEL": "AMELOGENIN", "THO1": "TH01", "PENTA_D": "PENTAD", "PENTA_E": "PENTAE"}
SEX_CODES = {"X": 1.0, "Y": 2.0}
MIN_ENROL_LOCI = 8
MIN_COMPARED_LOCI = 8
MAX_FILE_BYTES = 64 * 1024
SEX_MISMATCH_CAP = 0.5
FEATURE_VECTOR_LENGTH = len(LOCI) * 2
_ALLELE = re.compile(r"^(\d{1,2})(?:\.([1-3]))?$")
_WHAT = "DNA profile"


class DnaProfileError(ValueError):
    """Raised when a DNA profile cannot be read or compared."""


def _locus_key(name: str) -> str:
    key = re.sub(r"[\s\-]", "", name.strip().upper())
    return ALIASES.get(key, key)


def _allele_value(locus: str, text: str, line: int) -> float:
    text = text.strip().upper()
    if locus == "AMELOGENIN":
        if text not in SEX_CODES:
            raise DnaProfileError(f"{_WHAT} line {line}: Amelogenin must be X or Y, got {text!r}.")
        return SEX_CODES[text]
    match = _ALLELE.match(text)
    if not match or int(match.group(1)) < 1:
        raise DnaProfileError(
            f"{_WHAT} line {line}: invalid allele {text!r} at {locus}; "
            "expected a repeat number such as 12 or 9.3.")
    return round(int(match.group(1)) + (int(match.group(2)) / 10.0 if match.group(2) else 0.0), 1)


def parse_profile(text: str) -> dict:
    """``{locus: (low allele, high allele)}`` from ``locus,allele_1,allele_2`` text."""
    header, rows = text_tables.parse_table(text, _WHAT)
    if header[:1] != ["locus"] or len(header) != 3:
        raise DnaProfileError(f"{_WHAT} header must be 'locus,allele_1,allele_2'.")
    genotypes = {}
    for line, (name, first, second) in rows:
        locus = _locus_key(name)
        if locus not in LOCI:
            raise DnaProfileError(f"{_WHAT} line {line}: unknown locus {name!r}.")
        if locus in genotypes:
            raise DnaProfileError(f"{_WHAT} line {line}: locus {name!r} is listed twice.")
        alleles = [a for a in (first, second) if a]
        if not alleles:
            raise DnaProfileError(f"{_WHAT} line {line}: {name} has no alleles.")
        values = sorted(_allele_value(locus, a, line) for a in alleles)
        if len(values) == 1:
            values = values * 2  # one allele reported: homozygous
        genotypes[locus] = (values[0], values[1])
    typed = sum(1 for locus in genotypes if locus != "AMELOGENIN")
    if typed < MIN_ENROL_LOCI:
        raise DnaProfileError(
            f"{_WHAT} types {typed} autosomal loci; at least {MIN_ENROL_LOCI} are required.")
    return genotypes


def vector_from_genotypes(genotypes: dict) -> list:
    """Template: two allele values per locus in LOCI order; 0.0, 0.0 for an untyped locus."""
    vector = []
    for locus in LOCI:
        low, high = genotypes.get(locus, (0.0, 0.0))
        vector.extend([float(low), float(high)])
    return vector


def extract_from_text(text: str) -> list:
    """Template from profile text."""
    return vector_from_genotypes(parse_profile(text))


def extract_from_file(path) -> list:
    """Template from a profile file."""
    return extract_from_text(text_tables.read_text(path, MAX_FILE_BYTES, _WHAT))


def _genotypes(vector: list) -> dict:
    out = {}
    for index, locus in enumerate(LOCI):
        low, high = vector[2 * index], vector[2 * index + 1]
        if low or high:
            out[locus] = (low, high)
    return out


def locus_comparison(vector_a: list, vector_b: list) -> dict:
    """Loci typed in both, those whose genotypes agree, those that differ, and sex agreement."""
    a, b = _genotypes(vector_a), _genotypes(vector_b)
    compared, matched, mismatched = 0, 0, []
    for locus in AUTOSOMAL:
        if locus in a and locus in b:
            compared += 1
            if a[locus] == b[locus]:
                matched += 1
            else:
                mismatched.append(locus)
    sex_agrees = not ("AMELOGENIN" in a and "AMELOGENIN" in b and a["AMELOGENIN"] != b["AMELOGENIN"])
    return {"compared": compared, "matched": matched, "mismatched": mismatched, "sex_agrees": sex_agrees}


def _valid(values: list) -> bool:
    return all(math.isfinite(v) and 0.0 <= v < 100.0 for v in values)


def compare(vector_a: list, vector_b: list) -> float:
    """Share of loci typed in both whose genotypes agree exactly, in [0, 1]."""
    if len(vector_a) != len(vector_b):
        raise DnaProfileError("feature vectors must be the same length.")
    if len(vector_a) != FEATURE_VECTOR_LENGTH:
        return 0.0
    try:
        a = [float(v) for v in vector_a]
        b = [float(v) for v in vector_b]
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if not (_valid(a) and _valid(b)):
        return 0.0
    result = locus_comparison(a, b)
    if result["compared"] < MIN_COMPARED_LOCI:
        return 0.0
    score = result["matched"] / result["compared"]
    return score if result["sex_agrees"] else min(score, SEX_MISMATCH_CAP)
