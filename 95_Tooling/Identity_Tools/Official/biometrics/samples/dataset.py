"""
File: biometrics/samples/dataset.py

Purpose
-------
Write a complete synthetic test data set that a lab can generate on its own
machine, inspect, share and feed to the other tools: several synthetic people,
several varied captures of each, for any or all of the seventeen modalities,
plus presentation-attack versions of the camera captures. The folders follow
the layout ``evaluate`` reads, so one command makes the data and another
measures it, with no network and no real person's biometrics involved.

Layout of ``output_dir``::

    manifest.json
    <modality>/person-001/capture-1.<ext>   (capture 1 is the clean one)
    <modality>/person-001/capture-2.<ext>   (later captures vary)
    ...
    attacks/<modality>/person-001/screen_replay-2.pgm
    attacks/<modality>/person-001/halftone_print-2.pgm

``python cli.py biometrics evaluate face <output_dir>/face`` then measures
face on it directly. Attacks are kept in their own tree so they never count as
genuine captures; feed them to ``quality`` or ``verify`` to test the attack
screen.

``manifest.json`` records the format, the tool version that wrote it, the
seed, the counts, and for every file its path, modality, person, capture,
kind (``capture`` or the attack name), size and SHA-256, so a lab can check a
copied data set is complete and unchanged, and anyone with the same version
and seed can regenerate it byte for byte.

Public interface:
- class DatasetError(ValueError) -- Raised on bad parameters or an output
  folder that is not empty.
- DATASET_FORMAT -- Format string written to the manifest.
- person_seed(seed, index) -- The generator seed of person ``index``; shared
  with biometrics/engine/benchmark.py so both make the same people.
- write_dataset(output_dir, modalities=None, people=10, captures=3,
  seed="dataset", attacks=True, progress=None) -- Write everything; return
  the manifest dict.
- verify_dataset(output_dir) -- Re-hash every file the manifest lists;
  return a list of problems (empty when the data set is intact).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.codecs.pgm
- biometrics.features.presentation_attack (applies_to)
- biometrics.samples.attack_samples, sample_generator (CAPTURE_FILES)
- version (``__version__`` for the manifest)
Standard library: hashlib, json, pathlib.
Imported by:
- biometrics/app.py (``make-dataset`` and ``check-dataset`` commands)
- biometrics/engine/benchmark.py (person_seed)
Covered by tests: biometrics/tests/test_dataset.py.

Settings / parameters
---------------------
- people (default 10, 2 to MAX_PEOPLE = 1000) -- Synthetic people.
- captures (default 3, 2 to MAX_CAPTURES = 20) -- Captures per person and
  modality; two is the least ``evaluate`` can use.
- modalities (default: all seventeen) -- Any of sample_generator.CAPTURE_FILES.
- attacks (default True) -- Write a screen replay and a halftone print of
  every later capture of the camera modalities (iris, face, ear, palmprint,
  periocular, finger vein, palm vein).
- progress -- Optional callable(modality, done_people, total_people) for a
  progress display.

Edge cases
----------
- An output folder that exists and is not empty raises DatasetError, so a
  data set is never mixed into other files or written over.
- An unknown modality, or people or captures out of range, raises DatasetError
  before anything is written.
- verify_dataset() reports a missing manifest, a wrong format, a missing file,
  a changed file and a path that leaves the data set folder.

Known limitations
-----------------
- Synthetic people only. Real captures vary more within a person (lighting,
  pose, illness, sensors) and less between people than these do; a data set
  from this module tests software and settings, not real-world accuracy.
- Fingerprint and video captures use smaller placement changes than a real
  sensor sees (fingerprint turns up to 6 degrees, video framing up to 2
  pixels); fingerprint matching loses accuracy beyond that (KI-032).
- Images and gait clips take about a second each in pure Python: all
  seventeen modalities for 10 people x 3 captures take a few minutes.
- DNA, saliva and breath files are file formats this tool defines; they are
  not the output of real analysers (KI-024, KI-025).

Examples
--------
::

    from biometrics.samples import dataset
    manifest = dataset.write_dataset("lab_data", ["face", "iris"], people=20)
    print(len(manifest["files"]), "files")
    assert dataset.verify_dataset("lab_data") == []
"""

import hashlib
import json
from pathlib import Path

from biometrics.codecs import pgm
from biometrics.features import presentation_attack
from biometrics.samples import attack_samples, sample_generator
from version import __version__

DATASET_FORMAT = "brisart-identity-tools/synthetic-dataset/v1"
MANIFEST_NAME = "manifest.json"
MAX_PEOPLE = 1000
MAX_CAPTURES = 20


class DatasetError(ValueError):
    """Raised on bad parameters or an output folder that is not empty."""


def person_seed(seed: str, index: int) -> str:
    """The generator seed of synthetic person number ``index``."""
    return f"{seed}-person-{index}"


def _whole(value, low, high, name) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise DatasetError(f"{name} must be a whole number from {low} to {high}.")
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 16), b""):
            digest.update(block)
    return digest.hexdigest()


def _entry(root: Path, path: Path, modality, person, capture, kind) -> dict:
    return {"path": path.relative_to(root).as_posix(), "modality": modality,
            "person": person, "capture": capture, "kind": kind,
            "bytes": path.stat().st_size, "sha256": _sha256(path)}


def write_dataset(output_dir, modalities=None, people: int = 10, captures: int = 3,
                  seed: str = "dataset", attacks: bool = True, progress=None) -> dict:
    """Write a synthetic data set to ``output_dir``; return its manifest."""
    names = list(sample_generator.CAPTURE_FILES) if modalities is None else list(dict.fromkeys(modalities))
    unknown = [n for n in names if n not in sample_generator.CAPTURE_FILES]
    if not names or unknown:
        raise DatasetError(f"unknown modalities {unknown}; choose from "
                           f"{', '.join(sorted(sample_generator.CAPTURE_FILES))}.")
    _whole(people, 2, MAX_PEOPLE, "people")
    _whole(captures, 2, MAX_CAPTURES, "captures")
    if not isinstance(seed, str) or not seed.strip():
        raise DatasetError("seed must be a non-empty string.")
    root = Path(output_dir)
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise DatasetError(f"{str(root)!r} exists and is not an empty folder; choose a new one.")
    root.mkdir(parents=True, exist_ok=True)
    width = max(3, len(str(people)))
    files = []
    for modality in names:
        suffix, writer = sample_generator.CAPTURE_FILES[modality]
        screened = attacks and presentation_attack.applies_to(modality)
        for index in range(people):
            person = f"person-{index + 1:0{width}d}"
            folder = root / modality / person
            folder.mkdir(parents=True, exist_ok=True)
            for capture in range(captures):
                path = folder / f"capture-{capture + 1}{suffix}"
                writer(path, person_seed(seed, index), capture)
                files.append(_entry(root, path, modality, person, capture + 1, "capture"))
                if screened and capture:
                    image = pgm.read_pgm(path)
                    attack_folder = root / "attacks" / modality / person
                    attack_folder.mkdir(parents=True, exist_ok=True)
                    for name, make in attack_samples.ATTACKS.items():
                        fake = make(image)
                        attack_path = attack_folder / f"{name}-{capture + 1}.pgm"
                        pgm.write_pgm(attack_path, fake["width"], fake["height"], fake["pixels"])
                        files.append(_entry(root, attack_path, modality, person, capture + 1, name))
            if progress is not None:
                progress(modality, index + 1, people)
    manifest = {
        "format": DATASET_FORMAT,
        "tool_version": __version__,
        "seed": seed,
        "people": people,
        "captures": captures,
        "modalities": names,
        "attacks": bool(attacks),
        "synthetic": True,
        "note": ("Synthetic people generated by Brisart Identity Tools. Not real biometrics; "
                 "rates measured on this data describe the software, not a deployment."),
        "files": files,
    }
    (root / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify_dataset(output_dir) -> list:
    """Problems found re-checking every file the manifest lists ([] when intact)."""
    root = Path(output_dir).resolve()
    try:
        manifest = json.loads((root / MANIFEST_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"cannot read {MANIFEST_NAME}: {exc}"]
    if not isinstance(manifest, dict) or manifest.get("format") != DATASET_FORMAT:
        return [f"{MANIFEST_NAME} is not a synthetic data set manifest."]
    problems = []
    for entry in manifest.get("files", []):
        relative = str(entry.get("path", ""))
        path = (root / relative).resolve()
        if root not in path.parents:
            problems.append(f"{relative}: path leaves the data set folder.")
        elif not path.is_file():
            problems.append(f"{relative}: missing.")
        elif _sha256(path) != entry.get("sha256"):
            problems.append(f"{relative}: changed since it was written.")
    return problems
