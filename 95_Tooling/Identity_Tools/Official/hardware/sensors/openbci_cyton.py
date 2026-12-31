"""
File: hardware/sensors/openbci_cyton.py

Purpose
-------
Brisart's driver for the OpenBCI Cyton EEG board (8 channels, 250 samples
a second, through its USB dongle's serial port at 115200 baud). It is a
SampleSource connector: Identity Tools opens the port, stops any stream the
board was already sending, starts streaming, decodes the board's 33-byte
packets itself, converts each channel to microvolts and hands back a
``brainwave`` recording (``time_s,ch1,...``) through the connector boundary.

Packet layout (Cyton data format): byte 0 = 0xA0; byte 1 = sample number
(0-255, wrapping); bytes 2-25 = eight channels, each a 24-bit big-endian
two's-complement count; bytes 26-31 = accelerometer or other auxiliary
data (ignored); byte 32 = 0xC0-0xCF footer. Commands are single ASCII
characters: ``b`` starts streaming, ``s`` stops it.

Public interface:
- SAMPLE_RATE = 250; PACKET_SIZE = 33; SCALE_UV -- microvolts per count at
  the board's default gain of 24.
- parse_channels(text) -- "1-8", "1,3,5" or "2-4,7" -> sorted channel
  numbers 1-8.
- decode_packets(buffer) -> (packets, leftover, skipped): complete packets
  as (sample_number, [eight microvolt values]), the bytes kept for the next
  call, and the bytes thrown away while finding the next packet start.
- class CytonSampleSource(SampleSource) -- the connector (built-in name
  ``openbci-cyton``): port (COM3 or /dev/ttyUSB0), seconds (60), channels
  ("1-8"), baud (115200).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts (SampleSource, ConnectorError),
hardware.connectors.serial_port (open_port). Standard library: time.
Imported by: hardware/connectors/loader.py (``openbci-cyton``);
biometrics/capture/plans.py names it for brainwave.
Covered by tests: hardware/tests/test_sensors.py (packets built byte by
byte and fed through a stand-in port).

Settings / parameters
---------------------
- seconds -- length of the recording (1 to 600).
- channels -- which of the eight channels to keep.
- START_TIMEOUT = 5 s -- longest wait for the first packet before giving up.
- MAX_DROPPED = 0.05 -- the share of samples that may be missing (by
  sample-number gaps) before the recording is refused.

Edge cases
----------
- Bytes before the first 0xA0, and a packet whose footer is not 0xCn, are
  skipped and counted; decoding resumes at the next 0xA0.
- A gap in the sample numbers counts the missing samples; the timestamps
  keep the gap (time comes from the sample count, not the host clock), so
  the reader sees the real spacing.
- A board that sends nothing within START_TIMEOUT, or stops sending for
  START_TIMEOUT mid-recording, raises ConnectorError; ``s`` is always sent
  on close.

Known limitations
-----------------
- Written from the board's published data format and not yet run against a
  physical Cyton; the decoding is tested with packets built to that format.
- The Daisy add-on (16 channels at 125 Hz, alternating packets), the WiFi
  shield and the Ganglion are not supported.
- Gain is assumed to be the default 24; a lab that changes channel
  settings must scale the values itself.

Examples
--------
::

    record brain.csv --modality brainwave --connector openbci-cyton \\
        --connector-arg port=COM3 --connector-arg seconds=60
"""

import time

from hardware.connectors.contracts import ConnectorError, SampleSource

SAMPLE_RATE = 250
PACKET_SIZE = 33
HEADER = 0xA0
SCALE_UV = 4.5 / 24 / (2 ** 23 - 1) * 1e6
START_TIMEOUT = 5.0
MAX_DROPPED = 0.05


def parse_channels(text) -> list:
    """Channel numbers from "1-8", "1,3,5" or "2-4,7"."""
    chosen = set()
    for part in str(text).replace(" ", "").split(","):
        if not part:
            continue
        low, _, high = part.partition("-")
        try:
            first, last = int(low), int(high or low)
        except ValueError:
            raise ConnectorError(f"channels must look like 1-8 or 1,3,5; got {text!r}.") from None
        if not 1 <= first <= last <= 8:
            raise ConnectorError("Cyton channels are numbered 1 to 8.")
        chosen.update(range(first, last + 1))
    if not chosen:
        raise ConnectorError("choose at least one channel.")
    return sorted(chosen)


def _count(three: bytes) -> int:
    value = int.from_bytes(three, "big")
    return value - (1 << 24) if value & 0x800000 else value


def decode_packets(buffer: bytes):
    """(packets, leftover, skipped) from a byte buffer."""
    packets, start, skipped = [], 0, 0
    while True:
        at = buffer.find(bytes([HEADER]), start)
        if at < 0:
            skipped += len(buffer) - start
            return packets, b"", skipped
        skipped += at - start
        if len(buffer) - at < PACKET_SIZE:
            return packets, buffer[at:], skipped
        packet = buffer[at:at + PACKET_SIZE]
        if packet[-1] & 0xF0 != 0xC0:
            skipped += 1
            start = at + 1
            continue
        values = [_count(packet[2 + 3 * c:5 + 3 * c]) * SCALE_UV for c in range(8)]
        packets.append((packet[1], values))
        start = at + PACKET_SIZE


class CytonSampleSource(SampleSource):
    """OpenBCI Cyton over its USB dongle's serial port."""

    def __init__(self, port="COM3", seconds=60, channels="1-8", baud=115200):
        self._port_name = str(port)
        try:
            self._seconds = float(seconds)
        except (TypeError, ValueError):
            raise ConnectorError("seconds must be a number.") from None
        if not 1 <= self._seconds <= 600:
            raise ConnectorError("seconds must be between 1 and 600.")
        self._channels = parse_channels(channels)
        self._baud = int(baud)
        self._port = None

    def open(self) -> None:
        from hardware.connectors import serial_port
        self._port = serial_port.open_port(self._port_name, self._baud, writable=True)
        self._port.write(b"s")                 # stop a stream left running
        time.sleep(0.2)
        while self._port.read(4096, timeout=0.1):
            pass

    def close(self) -> None:
        if self._port is not None:
            try:
                self._port.write(b"s")
            except Exception:
                pass
            self._port.close()
            self._port = None

    def describe(self) -> dict:
        return {"connector": "openbci-cyton", "port": self._port_name, "rate_hz": str(SAMPLE_RATE),
                "channels": ",".join(str(c) for c in self._channels)}

    def read_recording(self) -> dict:
        if self._port is None:
            raise ConnectorError("the Cyton connector is not open.")
        wanted = int(self._seconds * SAMPLE_RATE)
        self._port.write(b"b")
        rows, buffer, last_number, position, dropped = [], b"", None, 0, 0
        quiet_since = time.monotonic()
        try:
            while position < wanted:
                chunk = self._port.read(4096, timeout=0.5)
                if not chunk:
                    if time.monotonic() - quiet_since > START_TIMEOUT:
                        raise ConnectorError("the Cyton board sent no data; check it is switched on (PC "
                                             "position), the dongle is plugged in and the port is right.")
                    continue
                quiet_since = time.monotonic()
                packets, buffer, _skipped = decode_packets(buffer + chunk)
                for number, values in packets:
                    if last_number is not None:
                        gap = (number - last_number - 1) % 256
                        dropped += gap
                        position += gap
                    last_number = number
                    rows.append([round(position / SAMPLE_RATE, 6)] +
                                [round(values[c - 1], 3) for c in self._channels])
                    position += 1
        finally:
            self._port.write(b"s")
        if dropped > MAX_DROPPED * position:
            raise ConnectorError(f"{dropped} of {position} samples were lost on the way from the board; move "
                                 "the dongle closer and record again.")
        return {"modality": "brainwave", "columns": ["time_s"] + [f"ch{c}" for c in self._channels],
                "rows": rows}
