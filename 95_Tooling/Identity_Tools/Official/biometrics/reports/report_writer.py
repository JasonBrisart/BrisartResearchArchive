"""
File: biometrics/reports/report_writer.py

Purpose
-------
Audit-trail reports for enrollment and verification events.

Public interface:
- class ReportWriterError(ValueError) -- Raised when a report cannot be built
  or written.
- build_enrollment_report(identity_id, label, modalities_enrolled) -- Build a
  report describing an enrollment event.
- build_verification_report(verification_result) -- Build a report from a
  ``biometrics.engine.verification.verify_identity`` result.
- write_report(report_dir, report) -- Persist a report to ``report_dir``,
  returning the path written to.
- list_reports(report_dir, identity_id=None) -- List report file paths in
  ``report_dir``, sorted oldest first.

Design notes:

Every enroll or verify action that touches an identity is worth a durable
record independent of the identity file itself: a security review of "who was
verified, when, and did it match" should not require reconstructing history
from a mutable record that only holds current state. Reports are therefore
append-style -- one JSON file per event, named with a timestamp and a short
random suffix so concurrent events never collide -- rather than one growing log
file that a partial write could corrupt.

Communication / relationships
-----------------------------
Depends on (project modules):
- common.atomic_io (common/atomic_io.py)
- common.timestamps (common/timestamps.py)
Standard library: pathlib, secrets.
Imported by:
- biometrics/app.py
Covered by tests: biometrics/tests/test_report_writer.py.

Settings / parameters
---------------------
- REPORT_FORMAT = "brisart-identity-tools/biometrics-report/v1"
- _SUFFIX_BYTES = 4

Edge cases
----------
- build_enrollment_report() raises ReportWriterError: "modalities_enrolled must
  be a non-empty list."
- build_verification_report() raises ReportWriterError: "verification_result
  must contain 'identity_id' and 'results'."
- write_report() raises ReportWriterError: "report does not have the expected
  format marker."

Known limitations
-----------------
- Reports never contain sealed template bytes or feature vectors, only identity
  ids, modality names, scores, outcomes, whether the attack screen flagged a
  probe, and (from 1.13.0) the decision rule and combined score: enough to
  audit a decision without re-exposing the biometric data the decision was
  made about.

Examples
--------
Call shapes only, not a runnable script: identity_id, label,
modalities_enrolled, verification_result, report_dir stand for values the
caller supplies.

::

    from biometrics.reports.report_writer import (
        build_enrollment_report,
        build_verification_report,
        write_report,
    )
    report = build_enrollment_report(identity_id, label, modalities_enrolled)
    build_verification_report(verification_result)
    write_report(report_dir, report)
"""

import secrets
from pathlib import Path

from common.atomic_io import SENSITIVE_FILE_MODE, atomic_write_json
from common.timestamps import microsecond_timestamp, utc_now_iso

REPORT_FORMAT = "brisart-identity-tools/biometrics-report/v1"
_SUFFIX_BYTES = 4


class ReportWriterError(ValueError):
    """Raised when a report cannot be built or written."""


def _report_filename(event_type: str, identity_id: str) -> str:
    # Fix 1 (2026-09-09): use a microsecond-precision, filename-safe stamp
    # rather than the second-precision utc_now_iso() this previously derived
    # its name from. The random suffix already prevented outright collisions,
    # but two events in the same second sorted only by that random suffix;
    # microsecond precision makes list_reports() sort a burst of
    # enroll/verify events deterministically oldest-first, matching the
    # ordering guarantee list_reports()'s own docstring already states.
    timestamp = microsecond_timestamp()
    suffix = secrets.token_hex(_SUFFIX_BYTES)
    return f"{timestamp}_{event_type}_{identity_id}_{suffix}.json"


def _base_report(event_type: str, identity_id: str) -> dict:
    return {
        "format": REPORT_FORMAT,
        "event_type": event_type,
        "identity_id": identity_id,
        "recorded_at": utc_now_iso(),
    }


def build_enrollment_report(identity_id: str, label: str, modalities_enrolled: list) -> dict:
    """Build a report describing an enrollment event.

    ``modalities_enrolled`` is the list of modality names that were
    successfully attached during this enrollment call.
    """
    if not isinstance(modalities_enrolled, list) or not modalities_enrolled:
        raise ReportWriterError("modalities_enrolled must be a non-empty list.")
    report = _base_report("enrollment", identity_id)
    report["label"] = label
    report["modalities_enrolled"] = sorted(modalities_enrolled)
    return report


def build_verification_report(verification_result: dict) -> dict:
    """Build a report from a ``biometrics.engine.verification.verify_identity``
    result.

    Only the modality name, score, threshold, matched flag and whether the
    presentation-attack screen flagged the probe are kept from each
    per-modality result -- never the feature vectors that were compared. The
    decision rule and the combined (fusion) score are kept when present, with
    the combined method, clearance level and unmet clearance requirements.
    """
    if "identity_id" not in verification_result or "results" not in verification_result:
        raise ReportWriterError(
            "verification_result must contain 'identity_id' and 'results'."
        )
    report = _base_report("verification", verification_result["identity_id"])
    report["matched"] = bool(verification_result["matched"])
    report["modality_results"] = [
        {
            "modality": result["modality"],
            "score": result["score"],
            "threshold": result["threshold"],
            "matched": result["matched"],
            "presentation_attack": bool(
                result.get("presentation_attack", {}).get("is_attack", False)),
        }
        for result in verification_result["results"]
    ]
    if "decision" in verification_result:
        report["decision"] = verification_result["decision"]
    if "fusion" in verification_result:
        combined = verification_result["fusion"]
        report["combined_score"] = combined["score"]
        for key in ("method", "clearance", "policy_failures"):
            if key in combined:
                report[f"combined_{key}"] = combined[key]
    return report


def write_report(report_dir, report: dict) -> Path:
    """Persist a report to ``report_dir``, returning the path written to."""
    if report.get("format") != REPORT_FORMAT:
        raise ReportWriterError("report does not have the expected format marker.")
    directory = Path(report_dir)
    directory.mkdir(parents=True, exist_ok=True)
    filename = _report_filename(report["event_type"], report["identity_id"])
    path = directory / filename
    # Fix (2026-12-25, LTS-2028-1.3-SEC-13): owner-only; it names records and identities.
    atomic_write_json(path, report, file_mode=SENSITIVE_FILE_MODE)
    return path


def list_reports(report_dir, identity_id: str = None) -> list:
    """List report file paths in ``report_dir``, sorted oldest first.

    If ``identity_id`` is given, only reports whose filename contains that
    identity id are returned. Filtering by filename (rather than opening and
    parsing every file) keeps a large report directory cheap to browse.
    """
    directory = Path(report_dir)
    if not directory.is_dir():
        return []
    paths = sorted(directory.glob("*.json"))
    if identity_id is None:
        return paths
    return [path for path in paths if f"_{identity_id}_" in path.name]
