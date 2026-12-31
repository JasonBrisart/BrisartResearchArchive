"""
Brisart Research Archive -- Identity Tools: tests for biometrics/capture/connection_trials.py.

Purpose
-------
Runs a few hundred mock connection trials for every biometric and checks
each connects in at least 80% of trials with no wrong outcome (every
correct link delivers its exact data and every broken one is refused);
that results repeat for a seed; that the parts of a run merge correctly;
and that the trials catch a driver that corrupts data.

Communication / relationships
-----------------------------
Depends on: biometrics.capture (connection_trials, plans),
hardware.sensors.sensor_lines. Standard library: unittest, unittest.mock.

Settings / parameters
---------------------
TRIALS = 300 per biometric.

Edge cases
----------
A driver made to drop a value is caught as silent corruption.

Known limitations
-----------------
Mock devices only; see the module's header.

Examples
--------
::

    python -m unittest biometrics.tests.test_connection_trials -v
"""

import unittest
from unittest import mock

from biometrics.capture import connection_trials, plans
from hardware.sensors import sensor_lines

TRIALS = 300


class ConnectionTrialTests(unittest.TestCase):
    def test_every_biometric_connects_and_never_takes_wrong_data(self):
        for modality in sorted(plans.PLANS):
            with self.subTest(modality=modality):
                result = connection_trials.run(modality, TRIALS, seed=1)
                self.assertGreaterEqual(result["connection_rate"], 0.8)
                self.assertEqual(result["correct_connection_rate"], 1.0)
                self.assertEqual((result["wrong"], result["silent_corruption"]), (0, 0))
                self.assertEqual(result["delivered"] + result["refused_broken"], TRIALS)

    def test_a_seed_repeats_and_parts_add_up(self):
        first = connection_trials.run("ecg", 200, seed=5)
        again = connection_trials.run("ecg", 200, seed=5)
        self.assertEqual({k: v for k, v in first.items() if k != "seconds"},
                         {k: v for k, v in again.items() if k != "seconds"})
        # run_many's process pool is not started here: which start method a Python uses
        # (fork, forkserver or spawn) differs between versions, and the pieces it
        # joins -- the parts and their merge -- are what is checked.
        parts = [connection_trials.run("voice", size, seed=f"3/{n}") for n, size in enumerate((151, 150))]
        merged = connection_trials._merge(parts)
        self.assertEqual(merged["trials"], 301)
        self.assertEqual(merged["delivered"] + merged["refused_broken"], 301)
        self.assertEqual(merged["delivered"], sum(p["delivered"] for p in parts))
        single = connection_trials.run_many(["voice", "face"], 50, seed=1, workers=1)
        self.assertEqual([r["modality"] for r in single], ["voice", "face"])

    def test_a_corrupting_driver_is_caught(self):
        real = sensor_lines.parse_line

        def drop_last_digit(text):
            values = real(text)
            return [round(v, 1) for v in values] if values else values
        with mock.patch.object(sensor_lines, "parse_line", drop_last_digit):
            result = connection_trials.run("pulse_wave", 200, seed=2)
        self.assertGreater(result["silent_corruption"], 0)
        with self.assertRaises(ValueError):
            connection_trials.run("face", 0)


if __name__ == "__main__":
    unittest.main()

