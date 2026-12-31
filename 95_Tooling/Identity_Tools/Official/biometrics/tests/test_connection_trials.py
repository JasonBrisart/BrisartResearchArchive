"""
Brisart Research Archive -- Identity Tools: tests for biometrics/capture/connection_trials.py.

Purpose
-------
Runs a few hundred mock connection trials for every biometric and checks
each connects in at least 80% of trials with no wrong outcome (every
correct link delivers its exact data and every broken one is refused);
that results repeat for a seed; that work split over processes adds up;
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
        merged = connection_trials.run_many(["voice"], 301, seed=3, workers=2)[0]
        self.assertEqual(merged["trials"], 301)
        self.assertEqual(merged["delivered"] + merged["refused_broken"], 301)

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
