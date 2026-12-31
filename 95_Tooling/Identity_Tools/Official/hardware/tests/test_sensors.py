"""
File: hardware/tests/test_sensors.py

Purpose
-------
Checks Brisart's sensor drivers without the devices: the OpenBCI Cyton
packet decoder and connector, fed packets built byte by byte to the board's
data format through a stand-in serial port, and the sensor-lines connector
fed text through a stand-in port and a real local TCP socket.

Communication / relationships
-----------------------------
Depends on: hardware.sensors.openbci_cyton, hardware.sensors.sensor_lines,
hardware.connectors (contracts, loader, serial_port). Standard library:
math, socket, threading, unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Junk before a packet, a packet with a bad footer, a wrapped sample number
with a gap, banner lines, a line with the wrong number of values, a board
that sends nothing.

Known limitations
-----------------
No physical Cyton board or sensor was used.

Examples
--------
::

    python -m unittest hardware.tests.test_sensors -v
"""

import math
import socket
import threading
import unittest
from unittest import mock

from hardware.connectors import contracts, loader, serial_port
from hardware.sensors import openbci_cyton, sensor_lines


def packet(number, counts, footer=0xC0):
    body = b"".join((c & 0xFFFFFF).to_bytes(3, "big") for c in counts)
    return bytes([0xA0, number & 0xFF]) + body + bytes(6) + bytes([footer])


class FakePort:
    """A raw port that hands out prepared bytes in chunks and records writes."""

    def __init__(self, data=b"", chunk=500, gate=None):
        self.data, self.chunk, self.written, self.closed = data, chunk, [], False
        self.gate = gate              # bytes that must be written before anything is sent (a start command)

    def read(self, size=1, timeout=None):
        if self.gate is not None and self.gate not in self.written:
            return b""
        piece, self.data = self.data[:min(size, self.chunk)], self.data[min(size, self.chunk):]
        return piece

    def write(self, data):
        self.written.append(data)

    def close(self):
        self.closed = True


def eeg_stream(seconds, drop=()):
    data = b""
    for n in range(int(seconds * openbci_cyton.SAMPLE_RATE)):
        if n in drop:
            continue
        t = n / openbci_cyton.SAMPLE_RATE
        counts = [int(2000 * math.sin(2 * math.pi * (8 + c) * t) + 300 * math.sin(2 * math.pi * 21 * t))
                  for c in range(8)]
        data += packet(n, counts)
    return data


class CytonDecodeTests(unittest.TestCase):
    def test_counts_become_microvolts_and_sign_is_kept(self):
        packets, leftover, skipped = openbci_cyton.decode_packets(packet(7, [1, -1, 0x7FFFFF, -0x800000, 0, 0, 0, 0]))
        self.assertEqual((len(packets), leftover, skipped), (1, b"", 0))
        number, values = packets[0]
        self.assertEqual(number, 7)
        self.assertAlmostEqual(values[0], openbci_cyton.SCALE_UV)
        self.assertAlmostEqual(values[1], -openbci_cyton.SCALE_UV)
        self.assertAlmostEqual(values[2], 187500.0, places=0)        # 4.5 V / 24 at full scale
        self.assertLess(values[3], 0)

    def test_junk_bad_footer_and_split_packets(self):
        good = packet(1, [5] * 8)
        bad = packet(2, [5] * 8, footer=0x00)
        stream = b"OpenBCI V3 8-16 channel$$$" + bad + good + good[:10]
        packets, leftover, skipped = openbci_cyton.decode_packets(stream)
        self.assertEqual([p[0] for p in packets], [1])
        self.assertEqual(leftover, good[:10])
        self.assertGreater(skipped, 20)
        more, leftover, _ = openbci_cyton.decode_packets(leftover + good[10:])
        self.assertEqual((len(more), leftover), (1, b""))

    def test_channel_choices(self):
        self.assertEqual(openbci_cyton.parse_channels("1-8"), list(range(1, 9)))
        self.assertEqual(openbci_cyton.parse_channels("2-4,7"), [2, 3, 4, 7])
        for bad in ("0-3", "9", "a", ""):
            with self.assertRaises(contracts.ConnectorError):
                openbci_cyton.parse_channels(bad)


class CytonConnectorTests(unittest.TestCase):
    def _record(self, data, **args):
        port = FakePort(data, gate=b"b")
        with mock.patch.object(serial_port, "open_port", return_value=port), mock.patch("time.sleep"):
            source = loader.load("openbci-cyton", {"port": "COM3", **args}, kind="samples")
            source.open()
            try:
                return contracts.check_recording(source.read_recording()), port
            finally:
                source.close()

    def test_a_recording_through_the_boundary(self):
        recording, port = self._record(eeg_stream(5), seconds=5, channels="1-3")
        self.assertEqual(recording["modality"], "brainwave")
        self.assertEqual(recording["columns"], ["time_s", "ch1", "ch2", "ch3"])
        self.assertEqual(len(recording["rows"]), 1250)
        self.assertAlmostEqual(recording["rows"][250][0], 1.0)
        self.assertIn(b"b", port.written)
        self.assertEqual(port.written[-1], b"s")
        self.assertTrue(port.closed)

    def test_a_small_gap_keeps_its_time_and_a_large_one_is_refused(self):
        recording, _ = self._record(eeg_stream(5, drop={100, 101}), seconds=5, channels="1")
        times = [r[0] for r in recording["rows"]]
        self.assertAlmostEqual(times[100] - times[99], 3 / openbci_cyton.SAMPLE_RATE)
        with self.assertRaises(contracts.ConnectorError):
            self._record(eeg_stream(5, drop=set(range(200, 400))), seconds=5)

    def test_a_silent_board_is_reported(self):
        with mock.patch.object(openbci_cyton, "START_TIMEOUT", 0.0):
            with self.assertRaises(contracts.ConnectorError) as caught:
                self._record(b"", seconds=1)
        self.assertIn("sent no data", str(caught.exception))


class SensorLineTests(unittest.TestCase):
    def _record(self, text, **args):
        port = FakePort(text.encode("ascii"), chunk=37)
        with mock.patch.object(serial_port, "open_port", return_value=port):
            source = loader.load("sensor-lines", {"port": "COM4", **args}, kind="samples")
            source.open()
            try:
                return contracts.check_recording(source.read_recording()), port
            finally:
                source.close()

    def test_parse_line(self):
        self.assertEqual(sensor_lines.parse_line("1, 2;3\t4 5"), [1.0, 2.0, 3.0, 4.0, 5.0])
        for text in ("", "ready", "1,x", "1,nan", "1e13"):
            self.assertIsNone(sensor_lines.parse_line(text))

    def test_values_without_time_get_time_from_the_rate(self):
        lines = "Pulse sensor v2 ready\r\n" + "".join(f"{500 + 100 * math.sin(n / 7):.1f}\r\n" for n in range(400))
        recording, port = self._record(lines, modality="pulse_wave", columns="time_s,value", rate=100, seconds=3,
                                       start="go", stop="halt")
        self.assertEqual(recording["columns"], ["time_s", "value"])
        self.assertAlmostEqual(recording["rows"][100][0], 1.0)
        self.assertGreaterEqual(recording["rows"][-1][0], 3.0)
        self.assertEqual((port.written[0], port.written[-1]), (b"go\n", b"halt\n"))

    def test_device_time_in_ms_is_converted(self):
        lines = "".join(f"{n * 10};{n % 7};{n % 5}\n" for n in range(50))
        recording, _ = self._record(lines, modality="grip_pressure", columns="time_s,a,b", seconds=0.3,
                                    time_unit="ms")
        self.assertAlmostEqual(recording["rows"][3][0], 0.03)

    def test_a_sweep_ends_at_end(self):
        lines = "".join(f"{1000 * 1.5 ** n}\t{500 - n}\t{-10 - n}\n" for n in range(12)) + "end\n" + "99 99 99\n"
        recording, _ = self._record(lines, modality="bioimpedance",
                                    columns="frequency_hz,magnitude_ohm,phase_deg", until="end")
        self.assertEqual(len(recording["rows"]), 12)

    def test_wrong_value_count_and_bad_settings_are_refused(self):
        with self.assertRaises(contracts.ConnectorError) as caught:
            self._record("1,2\n1,2,3\n", modality="pulse_wave", columns="time_s,value", seconds=5)
        self.assertIn("line 2", str(caught.exception))
        for args in ({"seconds": 0}, {"until": "forever"}, {"time_unit": "h", "seconds": 1}):
            with self.assertRaises(contracts.ConnectorError):
                loader.load("sensor-lines", {"port": "COM4", **args}, kind="samples")

    def test_a_network_sensor(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]

        def serve():
            conn, _ = server.accept()
            conn.recv(16)
            conn.sendall("".join(f"{n / 50:.2f},{n % 9}\n" for n in range(200)).encode())
            conn.close()
        threading.Thread(target=serve, daemon=True).start()
        source = loader.load("sensor-lines", {"port": f"tcp://127.0.0.1:{port}", "modality": "pulse_wave",
                                              "columns": "time_s,value", "seconds": 2, "start": "b"}, kind="samples")
        source.open()
        try:
            recording = source.read_recording()
        finally:
            source.close()
            server.close()
        self.assertGreaterEqual(recording["rows"][-1][0], 2.0)


if __name__ == "__main__":
    unittest.main()
