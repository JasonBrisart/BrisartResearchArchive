"""
File: hardware/sensors/sensor_lines.py

Purpose
-------
Brisart's driver for sensors that send their readings as lines of numbers:
microcontroller boards (pulse sensors, ECG front ends, pressure-sensing
grips, electronic noses, impedance analysers) and instruments that print
or export a scan over a serial port or a network socket. It is a
SampleSource connector: Identity Tools opens the port or socket, sends an
optional start command, reads the lines, adds timestamps when the device
sends none, and hands back a recording in the columns the modality's
reader expects.

A line is numbers separated by commas, semicolons, tabs or spaces
(``512,498,377``). Lines that are not all numbers (a board's start-up
banner, a "ready" prompt) are skipped.

Public interface:
- parse_line(text) -> list of floats, or None when the line is not numbers.
- class SensorLineSampleSource(SampleSource) -- the connector (built-in
  name ``sensor-lines``).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts (SampleSource, ConnectorError),
hardware.connectors.serial_port (open_port). Standard library: re,
socket, time.
Imported by: hardware/connectors/loader.py (``sensor-lines``);
biometrics/capture/plans.py names it for pulse wave, ECG, grip pressure,
breath, body odour, bioimpedance, skin spectrum and saliva.
Covered by tests: hardware/tests/test_sensors.py.

Settings / parameters
---------------------
- port -- COM3, /dev/ttyACM0, or tcp://HOST:PORT for a sensor on the
  network (a lab bridge or instrument).
- baud (115200) -- serial speed.
- modality -- the recording's modality name.
- columns -- the CSV header, comma-separated (for example
  ``time_s,value``).
- rate (Hz, 0 = none) -- when the first column is time and the device sends
  one value fewer than the columns, time is added as sample n / rate; with
  rate 0 it comes from the computer's clock.
- time_unit (``s`` or ``ms``) -- the unit of a time the device sends
  itself; ms is converted when the column is ``time_s``.
- seconds -- for timed recordings: stop once the recording covers this
  long.
- until -- for scans (frequency or wavelength sweeps): ``end`` reads until
  the device sends a line ``end``, and refuses a scan that goes quiet
  before it (a cable pulled mid-sweep); ``quiet`` is for instruments that
  send no end line, and ends the scan when the device has been quiet for
  QUIET_SECONDS after sending data.
- start / stop -- text sent when recording starts and ends (``\\n`` is
  added); empty sends nothing.
- MAX_SKIPPED = 2000 lines that are not numbers; QUIET_SECONDS = 3.

Edge cases
----------
- A line with the wrong number of values is refused with its line number,
  so a loose wire or a garbled line is not silently recorded. The first
  line of numbers fixes whether the device sends its own time; a later
  line with a different count is refused, so a line with one value too
  many is never read as a device timestamp (1.53.0).
- A device that sends nothing for 10 seconds raises ConnectorError.
- With ``seconds`` and ``until`` both unset the connector refuses to start,
  rather than recording forever.

Known limitations
-----------------
- Not run against physical sensors here; tested with stand-in ports.
- Binary protocols are not lines; those devices need their own driver
  (as the OpenBCI Cyton has) or a lab connector.

Examples
--------
::

    record pulse.csv --modality pulse_wave --connector sensor-lines \\
        --connector-arg port=COM4 --connector-arg columns=time_s,value \\
        --connector-arg rate=100 --connector-arg seconds=30
"""

import re
import socket
import time

from hardware.connectors.contracts import ConnectorError, SampleSource

MAX_SKIPPED = 2000
QUIET_SECONDS = 3.0
NO_DATA_SECONDS = 10.0
_SPLIT = re.compile(r"[,;\t ]+")


def parse_line(text: str):
    """The numbers on one line, or None when it is not a line of numbers."""
    cells = [c for c in _SPLIT.split(text.strip()) if c]
    if not cells:
        return None
    try:
        values = [float(c) for c in cells]
    except ValueError:
        return None
    return values if all(abs(v) < 1e12 and v == v for v in values) else None


class _Socket:
    def __init__(self, host, port):
        try:
            self._sock = socket.create_connection((host, port), timeout=10)
        except OSError as exc:
            raise ConnectorError(f"cannot reach the sensor at {host}:{port}: {exc}") from exc

    def read(self, size=4096, timeout=1.0):
        self._sock.settimeout(timeout)
        try:
            data = self._sock.recv(size)
        except socket.timeout:
            return b""
        if not data:
            raise ConnectorError("the sensor closed the connection.")
        return data

    def write(self, data):
        self._sock.sendall(data)

    def close(self):
        self._sock.close()


def _open(port: str, baud: int):
    match = re.fullmatch(r"tcp://([\w.\-]+):(\d{1,5})", port)
    if match:
        return _Socket(match.group(1), int(match.group(2)))
    from hardware.connectors import serial_port
    return serial_port.open_port(port, baud, writable=True)


class SensorLineSampleSource(SampleSource):
    """A sensor that sends lines of numbers over a serial port or socket."""

    def __init__(self, port="COM3", modality="pulse_wave", columns="time_s,value", baud=115200, rate=0,
                 seconds=0, until="", start="", stop="", time_unit="s"):
        self._port_name, self._baud = str(port), int(baud)
        self._modality = str(modality)
        self._columns = [c.strip() for c in str(columns).split(",") if c.strip()]
        if not self._columns or not self._modality.isidentifier():
            raise ConnectorError("give modality=NAME and columns=a,b,c.")
        try:
            self._rate, self._seconds = float(rate), float(seconds)
        except (TypeError, ValueError):
            raise ConnectorError("rate and seconds must be numbers.") from None
        self._until = str(until).lower()
        if self._until not in ("", "end", "quiet"):
            raise ConnectorError("until must be end, quiet or left out.")
        if not self._seconds and not self._until:
            raise ConnectorError("give seconds=N for a timed recording or until=end (or quiet) for a scan.")
        if not 0 <= self._seconds <= 3600 or not 0 <= self._rate <= 100000:
            raise ConnectorError("seconds must be 0-3600 and rate 0-100000.")
        if time_unit not in ("s", "ms"):
            raise ConnectorError("time_unit must be s or ms.")
        self._start, self._stop, self._unit = str(start), str(stop), time_unit
        self._timed = self._columns[0] in ("time_s", "t_ms", "time_ms")
        self._port = None
        self._sent = None

    def open(self) -> None:
        self._port = _open(self._port_name, self._baud)

    def close(self) -> None:
        if self._port is not None:
            try:
                if self._stop:
                    self._port.write(self._stop.encode("ascii", "replace") + b"\n")
            except Exception:
                pass
            self._port.close()
            self._port = None

    def describe(self) -> dict:
        return {"connector": "sensor-lines", "port": self._port_name, "modality": self._modality,
                "columns": ",".join(self._columns)}

    def _row(self, values, number, began):
        width = len(self._columns)
        if self._sent is None:
            self._sent = len(values)
        if len(values) != self._sent:
            return None
        if self._timed and len(values) == width - 1:
            if self._rate:
                stamp = number / self._rate
            else:
                stamp = time.monotonic() - began
            if self._columns[0] != "time_s":
                stamp *= 1000.0
            return [round(stamp, 6)] + values
        if len(values) != width:
            return None
        if self._timed and self._unit == "ms" and self._columns[0] == "time_s":
            values[0] = values[0] / 1000.0
        return values

    def _covered(self, rows) -> float:
        if not rows or not self._timed:
            return 0.0
        span = rows[-1][0] - rows[0][0]
        return span / 1000.0 if self._columns[0] != "time_s" else span

    def read_recording(self) -> dict:
        if self._port is None:
            raise ConnectorError("the sensor-lines connector is not open.")
        if self._start:
            self._port.write(self._start.encode("ascii", "replace") + b"\n")
        rows, pending, skipped, line_number = [], b"", 0, 0
        self._sent = None                       # values per line, fixed by the first line of numbers
        began = last_data = time.monotonic()
        while True:
            chunk = self._port.read(4096, timeout=0.5)
            now = time.monotonic()
            if not chunk:
                if rows and self._until and now - last_data > QUIET_SECONDS:
                    if self._until == "end":
                        raise ConnectorError(f"the scan on {self._port_name} stopped after {len(rows)} readings "
                                             "without its end line; check the cable and scan again.")
                    break
                if now - last_data > NO_DATA_SECONDS:
                    raise ConnectorError(f"the sensor on {self._port_name} sent no readings for "
                                         f"{NO_DATA_SECONDS:.0f} s.")
                continue
            last_data = now
            pending += chunk
            *lines, pending = re.split(rb"\r\n|\r|\n", pending)
            finished = False
            for raw in lines:
                line_number += 1
                text = raw.decode("ascii", "replace").strip()
                if text.lower() == "end" and self._until == "end" and rows:
                    finished = True
                    break
                values = parse_line(text)
                if values is None:
                    skipped += 1
                    if skipped > MAX_SKIPPED:
                        raise ConnectorError("the sensor sends lines that are not numbers; check its output "
                                             "format and baud rate.")
                    continue
                row = self._row(values, len(rows), began)
                if row is None:
                    raise ConnectorError(f"line {line_number} has {len(values)} values; the columns "
                                         f"{','.join(self._columns)} need {len(self._columns)}.")
                rows.append(row)
            if finished or (self._seconds and self._covered(rows) >= self._seconds):
                break
        if not rows:
            raise ConnectorError("the sensor sent no readings.")
        return {"modality": self._modality, "columns": list(self._columns), "rows": rows}
