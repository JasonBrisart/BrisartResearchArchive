"""
File: hardware/connectors/optional/serial_port.py

Purpose
-------
An OPTIONAL LineSource connector for USB virtual-COM and RS-232 scanners
(``COM3`` on Windows, ``/dev/ttyACM0`` or ``/dev/ttyUSB0`` on Linux and
macOS). Identity Tools itself stops at the LineSource contract
(hardware/connectors/contracts.py); this is a ready-made connector for labs
that would rather not write their own. Keyboard-wedge scanners need no
connector code at all: use the built-in ``keyboard`` connector.

Public interface:
- class SerialPortError(HardwareError) -- Port missing, unopenable or misconfigured.
- class SerialLineSource -- ``readline(limit)`` over an opened port; a line
  ends at CR or LF, and empty lines are skipped.
- open_line_source(port, baud=9600) -- stdin wrapper or SerialLineSource.
- class SerialPortLineSource(LineSource) -- The connector: ``--connector
  serial --connector-arg port=COM3 [--connector-arg baud=9600]``, or
  ``--port COM3`` for short.
- list_serial_ports() -- Ports that look like scanners on this machine.

Communication / relationships
-----------------------------
Depends on: hardware.exceptions. Standard library: os, subprocess, sys,
pathlib, and termios/tty on Linux and macOS.
Imported by: hardware/connectors/loader.py (built-in name ``serial``);
biometrics/app.py (devices).
Covered by tests: hardware/tests/test_scanners.py (with a pseudo-terminal
standing in for the port on Linux).

Settings / parameters
---------------------
- baud -- RS-232 speed (1200 to 921600; default 9600, the usual scanner
  default). USB virtual-COM scanners ignore it.
- MAX_LINE = 4098 -- Longest line read before giving up on a terminator.

Edge cases
----------
- A port name is checked against its platform's form (COMn on Windows,
  /dev/tty* or /dev/cu.* elsewhere) before anything is opened.
- On Windows the port is configured with the built-in ``mode`` command
  (8 data bits, no parity, 1 stop bit); on Linux and macOS with termios in
  raw mode, so the terminal driver does not echo or translate the scan.

Known limitations
-----------------
- Reads block until the scanner sends a line; stop with Ctrl+C.
- Flow control and 7-bit/parity settings are not configurable; set the
  scanner to 8-N-1, which is the factory default for most models.
- Windows COM ports were not available in development; the Windows path
  was reviewed, not run.

Examples
--------
::

    source = SerialPortLineSource(port="COM3", baud=9600)
    source.open(); line = source.read_line(); source.close()
    # or from the command line: scan --port COM3
"""

import os
import re
import subprocess
import sys
from pathlib import Path

from hardware.connectors.contracts import LineSource
from hardware.exceptions import HardwareError

MAX_LINE = 4098
BAUD_RATES = (1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200, 230400, 460800, 921600)


class SerialPortError(HardwareError):
    """Raised when a scanner port cannot be opened or configured."""


class SerialLineSource:
    """``readline()`` over a raw byte stream, ending lines at CR or LF."""

    def __init__(self, raw):
        self._raw = raw
        self.closed = False

    def readline(self, limit: int = MAX_LINE) -> bytes:
        line = bytearray()
        while True:
            byte = self._raw.read(1)
            if not byte:
                return bytes(line)
            if byte in (b"\r", b"\n"):
                if line:
                    return bytes(line) + b"\n"
                continue
            line += byte
            if len(line) >= limit:
                return bytes(line)

    def close(self) -> None:
        if not self.closed:
            self.closed = True
            self._raw.close()


def _configure_posix(fd: int, baud: int) -> None:
    import termios
    import tty
    tty.setraw(fd)
    attrs = termios.tcgetattr(fd)
    speed = getattr(termios, f"B{baud}", None)
    if speed is None:
        raise SerialPortError(f"{baud} baud is not supported on this system.")
    attrs[4] = attrs[5] = speed
    attrs[2] |= termios.CLOCAL | termios.CREAD
    attrs[6][termios.VMIN] = 1
    attrs[6][termios.VTIME] = 0
    termios.tcsetattr(fd, termios.TCSANOW, attrs)


def open_line_source(port: str, baud: int = 9600):
    """A readline() source for ``port``: ``stdin``/``keyboard`` or a serial port name."""
    if port in ("stdin", "keyboard", "-"):
        return sys.stdin
    if baud not in BAUD_RATES:
        raise SerialPortError(f"baud must be one of {BAUD_RATES}.")
    if sys.platform.startswith("win"):
        if not re.fullmatch(r"COM\d{1,3}", port, re.IGNORECASE):
            raise SerialPortError("on Windows, give the scanner port as COM1 to COM999.")
        result = subprocess.run(["mode", port, f"BAUD={baud}", "PARITY=n", "DATA=8", "STOP=1"],
                                capture_output=True, shell=False)
        if result.returncode != 0:
            raise SerialPortError(f"{port} could not be configured; is the scanner plugged in "
                                  f"and the port free?")
        path = "\\\\.\\" + port.upper()
        try:
            raw = open(path, "rb", buffering=0)
        except OSError as exc:
            raise SerialPortError(f"cannot open {port}: {exc}") from exc
        return SerialLineSource(raw)
    if not re.fullmatch(r"/dev/(tty[\w.]+|cu\.[\w.\-]+|pts/\d+)", port):
        raise SerialPortError("give the scanner port as /dev/ttyACM0, /dev/ttyUSB0 or similar.")
    try:
        fd = os.open(port, os.O_RDONLY | os.O_NOCTTY)
    except OSError as exc:
        raise SerialPortError(f"cannot open {port}: {exc}") from exc
    try:
        _configure_posix(fd, baud)
    except (OSError, SerialPortError) as exc:
        os.close(fd)
        raise SerialPortError(f"cannot configure {port}: {exc}") from exc
    return SerialLineSource(os.fdopen(fd, "rb", buffering=0))


def list_serial_ports() -> list:
    """Serial ports present now (Windows: from the registry; elsewhere: /dev entries)."""
    if sys.platform.startswith("win"):
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM")
        except OSError:
            return []
        ports = []
        index = 0
        while True:
            try:
                ports.append(winreg.EnumValue(key, index)[1])
            except OSError:
                return sorted(ports)
            index += 1
    patterns = ("ttyACM*", "ttyUSB*", "cu.usbmodem*", "cu.usbserial*")
    return sorted(str(p) for pattern in patterns for p in Path("/dev").glob(pattern))


class SerialPortLineSource(LineSource):
    """LineSource over a serial port; one scan per line."""

    def __init__(self, port="COM3", baud=9600):
        self._port, self._baud = str(port), baud
        self._source = None

    def open(self) -> None:
        if self._port in ("stdin", "keyboard", "-"):
            raise SerialPortError("for keyboard-wedge scanners use the keyboard connector.")
        self._source = open_line_source(self._port, self._baud)

    def close(self) -> None:
        if self._source is not None:
            self._source.close()
            self._source = None

    def describe(self) -> dict:
        return {"connector": "serial", "port": self._port, "baud": str(self._baud)}

    def read_line(self) -> bytes:
        if self._source is None:
            raise SerialPortError("the serial connector is not open.")
        line = self._source.readline(MAX_LINE)
        if not line:
            raise SerialPortError("the port closed before a scan arrived.")
        return line.rstrip(b"\r\n")
