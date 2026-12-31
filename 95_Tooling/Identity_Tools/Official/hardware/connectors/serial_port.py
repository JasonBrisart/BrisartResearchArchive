"""
File: hardware/connectors/serial_port.py

Purpose
-------
The built-in LineSource connector for USB virtual-COM and RS-232 scanners
(``COM3`` on Windows, ``/dev/ttyACM0`` or ``/dev/ttyUSB0`` on Linux and
macOS). It talks to the operating system directly -- the Windows serial API
(CreateFileW, SetCommState, SetCommTimeouts, ReadFile in kernel32) through
ctypes, and termios on Linux and macOS -- and runs no outside program. Keyboard-wedge scanners need no
connector code at all: use the built-in ``keyboard`` connector.

Public interface:
- class SerialPortError(HardwareError) -- Port missing, unopenable or misconfigured.
- class SerialLineSource -- ``readline(limit)`` over an opened port; a line
  ends at CR or LF, and empty lines are skipped.
- open_line_source(port, baud=9600) -- stdin wrapper or SerialLineSource.
- open_port(port, baud, writable=True) -- A raw port for sensor drivers
  (hardware/sensors): ``read(size, timeout=1.0)`` returns what arrived
  within ``timeout`` seconds (b"" if nothing), ``write(data)`` sends bytes
  such as a start command, ``close()``.
- windows_settings(baud) -- The DCB and COMMTIMEOUTS applied on Windows.
- class SerialPortLineSource(LineSource) -- The connector: ``--connector
  serial --connector-arg port=COM3 [--connector-arg baud=9600]``, or
  ``--port COM3`` for short.
- list_serial_ports() -- Ports that look like scanners on this machine.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts, hardware.exceptions. Standard
library: ctypes, os, re, sys, pathlib; termios/tty on Linux and macOS;
winreg on Windows.
Imported by: hardware/connectors/loader.py (built-in name ``serial``);
hardware/sensors/openbci_cyton.py and sensor_lines.py (open_port);
biometrics/app.py (devices), hardware/connectors/auto_detector.py (find).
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
- On Windows the port is set to 8 data bits, no parity, 1 stop bit, no flow
  control, DTR and RTS on, with SetCommState; reads wait one second at a
  time, so Ctrl+C still stops a read. On Linux and macOS termios puts the
  port in raw mode, so the terminal driver does not echo or translate the scan.

Known limitations
-----------------
- Reads block until the scanner sends a line; stop with Ctrl+C.
- Flow control and 7-bit/parity settings are not configurable; set the
  scanner to 8-N-1, which is the factory default for most models.
- Windows COM ports were not available in development; the Windows path
  was reviewed, not run (only the DCB and COMMTIMEOUTS layouts are tested).

Examples
--------
::

    source = SerialPortLineSource(port="COM3", baud=9600)
    source.open(); line = source.read_line(); source.close()
    # or from the command line: scan --port COM3
"""

import ctypes
import os
import re
import select
import sys
from ctypes import wintypes
from pathlib import Path

from hardware.connectors.contracts import LineSource
from hardware.exceptions import HardwareError

MAX_LINE = 4098
BAUD_RATES = (1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200, 230400, 460800, 921600)


class SerialPortError(HardwareError):
    """Raised when a scanner port cannot be opened or configured."""


# Fixed-width fields, so the layouts are the Windows ones on every platform
# (wintypes.DWORD is 8 bytes on 64-bit Linux, which would hide a layout error).
_U32, _U16, _U8 = ctypes.c_uint32, ctypes.c_uint16, ctypes.c_uint8


class DCB(ctypes.Structure):
    """The Windows serial-port settings block (28 bytes)."""
    _fields_ = [("DCBlength", _U32), ("BaudRate", _U32),
                ("fBinary", _U32, 1), ("fParity", _U32, 1),
                ("fOutxCtsFlow", _U32, 1), ("fOutxDsrFlow", _U32, 1),
                ("fDtrControl", _U32, 2), ("fDsrSensitivity", _U32, 1),
                ("fTXContinueOnXoff", _U32, 1), ("fOutX", _U32, 1),
                ("fInX", _U32, 1), ("fErrorChar", _U32, 1),
                ("fNull", _U32, 1), ("fRtsControl", _U32, 2),
                ("fAbortOnError", _U32, 1), ("fDummy2", _U32, 17),
                ("wReserved", _U16), ("XonLim", _U16), ("XoffLim", _U16),
                ("ByteSize", _U8), ("Parity", _U8), ("StopBits", _U8),
                ("XonChar", ctypes.c_char), ("XoffChar", ctypes.c_char), ("ErrorChar", ctypes.c_char),
                ("EofChar", ctypes.c_char), ("EvtChar", ctypes.c_char), ("wReserved1", _U16)]


class COMMTIMEOUTS(ctypes.Structure):
    """Windows serial read/write timeouts (20 bytes)."""
    _fields_ = [("ReadIntervalTimeout", _U32), ("ReadTotalTimeoutMultiplier", _U32),
                ("ReadTotalTimeoutConstant", _U32), ("WriteTotalTimeoutMultiplier", _U32),
                ("WriteTotalTimeoutConstant", _U32)]


def windows_settings(baud: int) -> tuple:
    """The DCB and COMMTIMEOUTS the Windows path applies: 8-N-1, no flow control,
    DTR and RTS on; a read returns as soon as a byte is there, or after 1 s."""
    dcb = DCB()
    dcb.DCBlength = ctypes.sizeof(DCB)
    dcb.BaudRate = baud
    dcb.fBinary = 1
    dcb.fDtrControl = 1       # DTR_CONTROL_ENABLE
    dcb.fRtsControl = 1       # RTS_CONTROL_ENABLE
    dcb.ByteSize, dcb.Parity, dcb.StopBits = 8, 0, 0     # 8 bits, NOPARITY, ONESTOPBIT
    timeouts = COMMTIMEOUTS(0xFFFFFFFF, 0xFFFFFFFF, 1000, 0, 0)
    return dcb, timeouts


class _WindowsPort:
    """A COM port opened with CreateFileW; ``read(1)`` waits until a byte arrives."""

    def __init__(self, port: str, baud: int, writable: bool = False):
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateFileW.restype = wintypes.HANDLE
        kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                                         wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
        access = 0x80000000 | (0x40000000 if writable else 0)       # GENERIC_READ [| GENERIC_WRITE]
        handle = kernel32.CreateFileW("\\\\.\\" + port.upper(), access, 0, None, 3, 0, None)
        if handle in (None, wintypes.HANDLE(-1).value):
            raise SerialPortError(f"cannot open {port} (Windows error {ctypes.get_last_error()}); "
                                  f"is the scanner plugged in and the port free?")
        self._k, self._h = kernel32, handle
        dcb, timeouts = windows_settings(baud)
        current = DCB()
        current.DCBlength = ctypes.sizeof(DCB)
        if not (kernel32.GetCommState(handle, ctypes.byref(current))
                and kernel32.SetCommState(handle, ctypes.byref(dcb))
                and kernel32.SetCommTimeouts(handle, ctypes.byref(timeouts))):
            error = ctypes.get_last_error()
            self.close()
            raise SerialPortError(f"{port} could not be configured (Windows error {error}).")

    def read(self, size: int = 1, timeout=None) -> bytes:
        """Wait for at least one byte; with ``timeout`` (seconds), give up and return b"" after it."""
        import time
        buffer = ctypes.create_string_buffer(size)
        got = wintypes.DWORD(0)
        deadline = None if timeout is None else time.monotonic() + timeout
        while self._h is not None:
            if not self._k.ReadFile(self._h, buffer, size, ctypes.byref(got), None):
                raise SerialPortError(f"reading the port failed (Windows error {ctypes.get_last_error()}).")
            if got.value:
                return buffer.raw[:got.value]
            if deadline is not None and time.monotonic() >= deadline:
                return b""
        return b""

    def write(self, data: bytes) -> None:
        sent = wintypes.DWORD(0)
        if self._h is None or not self._k.WriteFile(self._h, data, len(data), ctypes.byref(sent), None) \
                or sent.value != len(data):
            raise SerialPortError(f"writing to the port failed (Windows error {ctypes.get_last_error()}).")

    def close(self) -> None:
        if self._h is not None:
            self._k.CloseHandle(self._h)
            self._h = None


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
        return SerialLineSource(_WindowsPort(port, baud))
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


class _PosixPort:
    """A raw port on Linux or macOS; reads wait with select() so they can time out."""

    def __init__(self, fd: int):
        self._fd = fd

    def read(self, size: int = 1, timeout=None) -> bytes:
        if self._fd is None:
            return b""
        ready, _, _ = select.select([self._fd], [], [], timeout)
        return os.read(self._fd, size) if ready else b""

    def write(self, data: bytes) -> None:
        view = memoryview(data)
        while view:
            view = view[os.write(self._fd, view):]

    def close(self) -> None:
        if self._fd is not None:
            os.close(self._fd)
            self._fd = None


def open_port(port: str, baud: int = 115200, writable: bool = True):
    """A raw serial port for a sensor driver: read(size, timeout), write(data), close()."""
    if baud not in BAUD_RATES:
        raise SerialPortError(f"baud must be one of {BAUD_RATES}.")
    if sys.platform.startswith("win"):
        if not re.fullmatch(r"COM\d{1,3}", port, re.IGNORECASE):
            raise SerialPortError("on Windows, give the port as COM1 to COM999.")
        return _WindowsPort(port, baud, writable)
    if not re.fullmatch(r"/dev/(tty[\w.]+|cu\.[\w.\-]+|pts/\d+)", port):
        raise SerialPortError("give the port as /dev/ttyACM0, /dev/ttyUSB0 or similar.")
    try:
        fd = os.open(port, (os.O_RDWR if writable else os.O_RDONLY) | os.O_NOCTTY)
    except OSError as exc:
        raise SerialPortError(f"cannot open {port}: {exc}") from exc
    try:
        _configure_posix(fd, baud)
    except (OSError, SerialPortError) as exc:
        os.close(fd)
        raise SerialPortError(f"cannot configure {port}: {exc}") from exc
    return _PosixPort(fd)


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
