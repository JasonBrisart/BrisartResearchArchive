"""
File: hardware/tests/test_sound_card.py

Purpose
-------
Checks the parts of Brisart's microphone driver that do not need a sound
card: the click train, 16-bit byte conversion, the Windows WAVEFORMATEX
and WAVEHDR layouts, the connector's argument checks, and its recording
shape with the platform call replaced.

Communication / relationships
-----------------------------
Depends on: hardware.audio.sound_card, hardware.connectors (contracts,
loader). Standard library: ctypes, unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Silence is refused; rates and lengths outside the limits are refused.

Known limitations
-----------------
winmm and ALSA themselves are not called (no sound card here).

Examples
--------
::

    python -m unittest hardware.tests.test_sound_card -v
"""

import ctypes
import unittest
from unittest import mock

from hardware.audio import sound_card
from hardware.connectors import contracts, loader


class SoundCardTests(unittest.TestCase):
    def test_click_train(self):
        clicks = sound_card.click_train(44100, 1.0)
        self.assertEqual(len(clicks), 44100)
        starts = [n for n in range(1, len(clicks)) if clicks[n] and not clicks[n - 1]]
        self.assertEqual(len(starts), 20)
        self.assertEqual(starts[1] - starts[0], int(44100 * sound_card.CLICK_EVERY))

    def test_bytes_round_trip(self):
        samples = [0, 1, -1, 32767, -32768, 1234]
        self.assertEqual(sound_card.samples_from_bytes(sound_card._bytes_from_samples(samples)), samples)
        self.assertEqual(sound_card.samples_from_bytes(b"\x01\x00\x02"), [1])

    def test_windows_structure_layouts(self):
        fmt = sound_card.wave_format(16000)
        self.assertEqual(ctypes.sizeof(fmt), 18)
        self.assertEqual((fmt.nSamplesPerSec, fmt.nAvgBytesPerSec, fmt.nBlockAlign, fmt.wBitsPerSample),
                         (16000, 32000, 2, 16))
        self.assertEqual(sound_card.WAVEFORMATEX.cbSize.offset, 16)
        if ctypes.sizeof(ctypes.c_void_p) == 8:
            self.assertEqual(ctypes.sizeof(sound_card.WAVEHDR), 48)
            self.assertEqual(sound_card.WAVEHDR.dwFlags.offset, 24)

    def test_arguments_are_checked(self):
        for args in ({"modality": "face"}, {"rate": 12345}, {"seconds": 0.1}, {"seconds": 40},
                     {"rate": 48000, "seconds": 5}):
            with self.assertRaises(contracts.ConnectorError):
                loader.load("microphone", args, kind="samples")

    def test_recording_shape_and_silence(self):
        source = loader.load("microphone", {"modality": "ear_echo", "rate": 44100, "seconds": 0.5, "click": True},
                             kind="samples")
        with mock.patch.object(sound_card, "record", return_value=[0, 5, -5] * 7350) as call:
            source.open()
            recording = contracts.check_recording(source.read_recording())
        self.assertIsNotNone(call.call_args.args[3])                  # the click train was played
        self.assertEqual(recording["columns"], ["time_s", "amplitude"])
        self.assertEqual(len(recording["rows"]), 22050)
        with mock.patch.object(sound_card, "record", return_value=[0] * 100):
            with self.assertRaises(contracts.ConnectorError):
                source.read_recording()


if __name__ == "__main__":
    unittest.main()
