"""
File: biometrics/tests/test_verify_command.py

Purpose
-------
Tests for the ``verify`` command's use of the attempt guard
(biometrics/app.py command_verify with biometrics/engine/verification.py
verify_guarded): a match exits 0 and clears the count; failures are counted,
warned about two attempts before the lockout, and the sixth attempt is refused
with a lockout message; a probe file presented twice is refused as a replay
when asked; the checks that clearance levels rely on cannot be switched off;
an unreadable probe costs no attempt. The sealed template store, the keyring
and the report folder are replaced, because the encryption library is not
part of this tree.

Contains 8 test case(s) across 1 TestCase class(es).

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.app (command_verify), biometrics.engine.attempt_guard,
  verification
Standard library: argparse, contextlib, io, json, pathlib, tempfile, unittest,
unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
A stand-in comparison (1.0 for equal vectors, less as they differ), a stored
vector of [0.1, 0.2], and a probe file that is never read for features because
the extractor is replaced.

Edge cases
----------
- The data and report folders are temporary folders, so the guard's state file
  is real and is read back to check what was counted.

Known limitations
-----------------
- The keyring unlock, the identity store and the template envelope are
  patched out, so this proves the command's wiring and messages, not a real
  enrolment; test_sealed_biometrics_flow.py covers that on a machine with the
  encryption folder.
- The desktop's verify (gui/tabs/tab_biometrics.py) calls the same
  verify_guarded but needs a display to run; it has no test here.

Examples
--------
::

    python -m unittest biometrics.tests.test_verify_command -v
"""

import argparse
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from biometrics import app
from biometrics.engine import attempt_guard, verification

STORED = [0.1, 0.2]
GOOD_PROBE = [0.12, 0.21]
BAD_PROBE = [0.9, 0.9]


def _similarity(modality, a, b):
    return max(0.0, 1.0 - sum(abs(x - y) for x, y in zip(a, b)) / max(1, len(a)))


class _Store:
    def __init__(self, record):
        self.record = record

    def load(self, identity_id):
        return self.record


class VerifyCommandTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "data").mkdir()
        self.probe = self.root / "probe.csv"
        self.probe.write_bytes(b"key,down_ms,up_ms\na,0,100\n")
        self.other = self.root / "other.csv"
        self.other.write_bytes(b"key,down_ms,up_ms\na,5,105\n")
        self.record = {"identity_id": "ann", "templates": {"keystroke": {}}}
        self.probe_vector = GOOD_PROBE

    def _args(self, **overrides):
        values = dict(identity_id="ann", badge_code=None, badge_port=None, badge_connector=None,
                      badge_card_connector=None, badge_stream=None, badge_card_stream=None,
                      any_match=False, clearance="standard", calibration=None, reject_replays=False,
                      allow_static=False, fusion=False, skip_attack_check=True)
        values.update(overrides)
        return argparse.Namespace(**values)

    def _verify(self, vector=None, probe=None, **overrides):
        """Run command_verify once; returns (exit code, printed text)."""
        vector = self.probe_vector if vector is None else vector
        probe = probe or self.probe
        payload = {"modality": "keystroke", "vector": STORED, "template_version": 1}
        out = io.StringIO()
        with mock.patch.object(app, "_load_or_create_keyring", return_value=object()), \
                mock.patch.object(app, "_unlock_keyring", return_value=b"k" * 32), \
                mock.patch.object(app, "_store", return_value=_Store(self.record)), \
                mock.patch.object(app, "_modality_sources", return_value={"keystroke": str(probe)}), \
                mock.patch.object(app.settings, "DATA_DIR", self.root / "data"), \
                mock.patch.object(app.settings, "REPORT_DIR", self.root / "reports"), \
                mock.patch.object(verification, "open_json", return_value=payload), \
                mock.patch.object(verification, "template_context", return_value=b""), \
                mock.patch.object(verification.modalities, "template_version", return_value=1), \
                mock.patch.object(verification.modalities, "extract_from_path", return_value=vector), \
                mock.patch.object(verification.modalities, "compare", side_effect=_similarity), \
                mock.patch.object(verification.modalities, "region_scores", return_value=None), \
                contextlib.redirect_stdout(out):
            code = app.command_verify(self._args(**overrides))
        return code, out.getvalue()

    def _state(self):
        path = self.root / "data" / app.settings.ATTEMPT_FILE_NAME
        return json.loads(path.read_text(encoding="utf-8"))["identities"]["ann"]

    def test_a_match_exits_zero_and_leaves_no_failures(self):
        code, text = self._verify()
        self.assertEqual(code, 0)
        self.assertIn("MATCH", text)
        self.assertEqual(self._state()["failures"], [])

    def test_failures_are_counted_and_warned_about_before_the_lockout(self):
        for attempt in range(1, attempt_guard.MAX_FAILURES + 1):
            code, text = self._verify(BAD_PROBE)
            self.assertEqual(code, 1)
            if attempt == attempt_guard.MAX_FAILURES - 2:
                self.assertIn("warning: 2 more failed attempt(s) will lock 'ann' out.", text)
            if attempt == attempt_guard.MAX_FAILURES - 1:
                self.assertIn("warning: 1 more failed attempt(s) will lock 'ann' out.", text)
        self.assertIn("is now locked out", text)

    def test_the_attempt_after_the_limit_is_refused_even_with_a_good_probe(self):
        for _ in range(attempt_guard.MAX_FAILURES):
            self._verify(BAD_PROBE)
        with self.assertRaises(app.AppError) as caught:
            self._verify()
        self.assertIn("locked", str(caught.exception))

    def test_a_match_in_between_resets_the_count(self):
        for _ in range(attempt_guard.MAX_FAILURES - 1):
            self._verify(BAD_PROBE)
        self.assertEqual(self._verify()[0], 0)
        for _ in range(attempt_guard.MAX_FAILURES - 1):
            self.assertEqual(self._verify(BAD_PROBE)[0], 1)

    def test_the_same_file_twice_is_refused_as_a_replay_when_asked(self):
        first_code, _ = self._verify(reject_replays=True)
        self.assertEqual(first_code, 0)
        code, text = self._verify(reject_replays=True)
        self.assertEqual(code, 1)
        self.assertIn("REPLAYED PROBE: the same keystroke file was presented before", text)
        self.assertIn("overall: NO MATCH", text)
        self.assertEqual(self._verify(probe=self.other, reject_replays=False)[0], 0)

    def test_replay_refusal_is_switched_on_above_standard_clearance(self):
        calls = []
        real = verification.verify_guarded

        def spy(*args, **kwargs):
            calls.append(kwargs)
            return real(*args, **kwargs)

        with mock.patch.object(verification, "verify_guarded", side_effect=spy):
            self._verify(clearance="elevated", skip_attack_check=False)
        self.assertTrue(calls[0]["reject_replays"])

    def test_above_standard_the_liveness_gate_and_attack_screen_cannot_be_switched_off(self):
        for index, extra in enumerate(({"allow_static": True}, {"skip_attack_check": True})):
            with self.subTest(extra=extra):
                probe = self.root / f"fresh{index}.csv"
                probe.write_bytes(b"key,down_ms,up_ms\na,%d,100\n" % index)
                options = {"skip_attack_check": False, "clearance": "elevated", **extra}
                with self.assertRaises(app.AppError) as caught:
                    self._verify(probe=probe, **options)
                self.assertIn("standard clearance", str(caught.exception))

    def test_an_unreadable_probe_is_reported_and_costs_no_attempt(self):
        with self.assertRaises(app.AppError) as caught:
            self._verify(probe=self.root / "missing.csv")
        self.assertIn("cannot read a probe", str(caught.exception))
        self.assertFalse((self.root / "data" / app.settings.ATTEMPT_FILE_NAME).exists())


if __name__ == "__main__":
    unittest.main()
