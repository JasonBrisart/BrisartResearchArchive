"""
File: biometrics/engine/modalities.py

Purpose
-------
Per-modality dispatch table: feature extraction, comparison, and thresholds.

Public interface:
- class UnsupportedModalityError(ValueError) -- Raised when a modality name has
  no registered extractor.
- supported_modalities() -- List every modality name with a registered
  extractor, sorted.
- extract_from_path(modality, path) -- Extract a feature vector for
  ``modality`` from a file at ``path``.
- compare(modality, vector_a, vector_b) -- Compare two feature vectors for
  ``modality``, returning a similarity score.
- vector_length(modality) -- Return the fixed feature-vector length for
  ``modality``.
- default_threshold(modality) -- Return the default match-acceptance threshold
  for ``modality``.
- template_version(modality) -- Return the version of the template the
  current extractor for ``modality`` produces.
- region_scores(modality, vector_a, vector_b) -- Per-region similarity for a
  modality that scores regions (face), or None for every other modality.

Design notes:

``enrollment.py`` and ``verification.py`` both need to answer "given a modality
name, how do I turn raw input into a template, and how do I compare two
templates?" without hardcoding a chain of if/elif branches for each
modality. This module is the single place that answers that question: each
of the seventeen modalities is one entry in _MODALITIES, built by
_entry_for() from its feature module's extractor, compare() and
FEATURE_VECTOR_LENGTH; finger_vein and palm_vein, which share
vein_features.py, are written out directly.

The modalities fall into three groups by what they read:
- Images, audio and video: voice (WAV); fingerprint, iris, face,
  periocular, ear, palmprint, finger_vein, palm_vein and hand_geometry
  (PGM/PNG); video and gait (BRVID).
- Behaviour recordings: signature (pen-tablet CSV) and keystroke (key-timing
  CSV).
- Laboratory and sensor reports: dna (STR profile CSV), saliva (spectrum CSV)
  and breath (electronic-nose CSV). Nothing in these tools reads DNA, saliva
  or breath from a device; the file is the input.

Default match thresholds are deliberately conservative (biased toward rejecting
a genuine match rather than accepting an impostor) since this is a
research/reference implementation, not a tuned production biometric system.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.features.breath_features, dna_features, ear_features,
  face_features, fingerprint_features, gait_features,
  hand_geometry_features, iris_features, keystroke_features,
  palmprint_features, periocular_features, saliva_features,
  signature_features, vein_features, video_features, voice_features
  (biometrics/features/<name>.py)
Standard library: none.
Imported by:
- biometrics/app.py
- biometrics/engine/enrollment.py
- biometrics/engine/verification.py
- gui/widgets/dialogs.py
Covered by tests: biometrics/tests/test_recognition_accuracy.py,
biometrics/tests/test_new_modalities_flow.py,
biometrics/tests/test_body_modalities.py,
biometrics/tests/test_record_modalities.py,
biometrics/tests/test_new_modalities_119.py.

Settings / parameters
---------------------
- DEFAULT_THRESHOLDS -- voice 0.85, fingerprint 0.80, video 0.75, iris 0.72,
  face 0.93, ear 0.79, palmprint 0.42, hand_geometry 0.32, gait 0.56,
  signature 0.45, keystroke 0.50, dna 0.95, saliva 0.92, breath 0.88,
  periocular 0.89, finger_vein 0.83, palm_vein 0.70, knuckle 0.43, ecg 0.82.
  Scores are on each module's own scale, so the numbers are not comparable
  across modalities. The 1.12.0, 1.13.0, 1.19.0 and 1.21.0 thresholds were chosen on
  one set of synthetic subjects and measured on another (see
  docs/CHANGELOG.md); dna 0.95 tolerates one differing locus in twenty.
- TEMPLATE_VERSIONS -- voice 2, fingerprint 2, ear 2 and periocular 2 (area
  resizing since 1.19.0), face 2 and breath 2 (new extractors in 1.21.0),
  every other modality 1.
  Raised whenever an extractor changes what its values mean. Enrolment
  stores it with the template; verification refuses a template of another
  version, which catches a change that keeps the template length. Templates
  sealed before versions were stored count as version 1.
- _MODALITIES -- Registry mapping each modality name to its
  extract_from_path function, its compare function, its expected
  vector_length and, for face, its region_scores function.
  supported_modalities() returns these keys, sorted.

Edge cases
----------
- _entry() raises UnsupportedModalityError: "unsupported modality {...};
  expected one of {...}."

Known limitations
-----------------
- identity_record.SUPPORTED_MODALITIES repeats the registry's names because
  the identity layer does not import the engine; a test keeps the two equal.

Examples
--------
Call shapes only, not a runnable script: modality, path, vector_a, vector_b
stand for values the caller supplies.

::

    from biometrics.engine.modalities import (
        supported_modalities,
        extract_from_path,
        compare,
    )
    supported_modalities()
    extract_from_path(modality, path)
    compare(modality, vector_a, vector_b)
"""

from biometrics.features import (
    breath_features,
    dna_features,
    ear_features,
    ecg_features,
    face_features,
    fingerprint_features,
    gait_features,
    hand_geometry_features,
    iris_features,
    keystroke_features,
    knuckle_features,
    palmprint_features,
    periocular_features,
    saliva_features,
    signature_features,
    vein_features,
    video_features,
    voice_features,
)

DEFAULT_THRESHOLDS = {
    "voice": 0.85,
    "fingerprint": 0.80,
    "video": 0.75,
    "iris": 0.72,
    "face": 0.93,
    "ear": 0.79,
    "palmprint": 0.42,
    "hand_geometry": 0.32,
    "gait": 0.56,
    "signature": 0.45,
    "keystroke": 0.50,
    "dna": 0.95,
    "saliva": 0.92,
    "breath": 0.88,
    "periocular": 0.89,
    "finger_vein": 0.83,
    "palm_vein": 0.70,
    "knuckle": 0.43,
    "ecg": 0.82,
}

TEMPLATE_VERSIONS = {
    "voice": 2,
    "fingerprint": 2,
    "video": 1,
    "iris": 1,
    "face": 2,
    "ear": 2,
    "palmprint": 1,
    "hand_geometry": 1,
    "gait": 1,
    "signature": 1,
    "keystroke": 1,
    "dna": 1,
    "saliva": 1,
    "breath": 2,
    "periocular": 2,
    "finger_vein": 1,
    "palm_vein": 1,
    "knuckle": 1,
    "ecg": 1,
}


class UnsupportedModalityError(ValueError):
    """Raised when a modality name has no registered extractor."""


def _entry_for(module, extract, **extra) -> dict:
    return {"extract_from_path": extract, "compare": module.compare,
            "vector_length": module.FEATURE_VECTOR_LENGTH, **extra}


_MODALITIES = {
    "voice": _entry_for(voice_features, voice_features.extract_from_wav),
    "fingerprint": _entry_for(fingerprint_features, fingerprint_features.extract_from_image),
    "video": _entry_for(video_features, video_features.extract_from_video),
    "iris": _entry_for(iris_features, iris_features.extract_from_image),
    "face": _entry_for(face_features, face_features.extract_from_image,
                       region_scores=face_features.region_scores),
    "ear": _entry_for(ear_features, ear_features.extract_from_image),
    "palmprint": _entry_for(palmprint_features, palmprint_features.extract_from_image),
    "hand_geometry": _entry_for(hand_geometry_features, hand_geometry_features.extract_from_image),
    "gait": _entry_for(gait_features, gait_features.extract_from_video),
    "signature": _entry_for(signature_features, signature_features.extract_from_file),
    "keystroke": _entry_for(keystroke_features, keystroke_features.extract_from_file),
    "dna": _entry_for(dna_features, dna_features.extract_from_file),
    "saliva": _entry_for(saliva_features, saliva_features.extract_from_file),
    "breath": _entry_for(breath_features, breath_features.extract_from_file),
    "periocular": _entry_for(periocular_features, periocular_features.extract_from_image),
    "finger_vein": {"extract_from_path": vein_features.extract_finger_vein_from_image,
                    "compare": vein_features.compare_finger_vein,
                    "vector_length": vein_features.FINGER_VECTOR_LENGTH},
    "palm_vein": {"extract_from_path": vein_features.extract_palm_vein_from_image,
                  "compare": vein_features.compare_palm_vein,
                  "vector_length": vein_features.PALM_VECTOR_LENGTH},
    "knuckle": _entry_for(knuckle_features, knuckle_features.extract_from_image),
    "ecg": _entry_for(ecg_features, ecg_features.extract_from_file),
}


def supported_modalities() -> list:
    """List every modality name with a registered extractor, sorted."""
    return sorted(_MODALITIES.keys())


def _entry(modality: str) -> dict:
    entry = _MODALITIES.get(modality)
    if entry is None:
        raise UnsupportedModalityError(
            f"unsupported modality {modality!r}; expected one of "
            f"{supported_modalities()}."
        )
    return entry


def extract_from_path(modality: str, path) -> list:
    """Extract a feature vector for ``modality`` from a file at ``path``."""
    return _entry(modality)["extract_from_path"](path)


def compare(modality: str, vector_a: list, vector_b: list) -> float:
    """Compare two feature vectors for ``modality``, returning a similarity score."""
    return _entry(modality)["compare"](vector_a, vector_b)


def vector_length(modality: str) -> int:
    """Return the fixed feature-vector length for ``modality``."""
    return _entry(modality)["vector_length"]


def region_scores(modality: str, vector_a: list, vector_b: list):
    """Per-region similarity for modalities that score regions (face), else None."""
    scorer = _entry(modality).get("region_scores")
    return scorer(vector_a, vector_b) if scorer is not None else None


def default_threshold(modality: str) -> float:
    """Return the default match-acceptance threshold for ``modality``."""
    _entry(modality)  # validates the modality name
    return DEFAULT_THRESHOLDS[modality]


def template_version(modality: str) -> int:
    """Return the template version the current ``modality`` extractor produces."""
    _entry(modality)  # validates the modality name
    return TEMPLATE_VERSIONS[modality]
