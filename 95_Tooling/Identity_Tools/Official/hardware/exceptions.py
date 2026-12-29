"""
File: hardware/exceptions.py

Purpose
-------
The two errors of the hardware layer. Every failure at the device boundary
derives from HardwareError, so callers catch the whole family with one
clause; DeviceConnectionError marks a device that could not be opened or is
not open.

Public interface:
- class HardwareError(Exception)
- class DeviceConnectionError(HardwareError)

Communication / relationships
-----------------------------
Standard library: none.
Imported by: hardware/connectors/*.py, hardware/barcode/barcode_scanner.py,
hardware/cameras/folder_watch.py, hardware/infrared/infrared_scanner.py,
biometrics/app.py.
Covered by tests: hardware/tests/test_scanners.py.

Settings / parameters
---------------------
None.

Edge cases
----------
Raises nothing itself.

Known limitations
-----------------
- None.

Examples
--------
::

    from hardware.exceptions import HardwareError
    try:
        frame = guard.accept(camera.read_frame())
    except HardwareError as exc:
        print(f"camera: {exc}")
"""


class HardwareError(Exception):
    """Anything that went wrong at the device boundary."""


class DeviceConnectionError(HardwareError):
    """A device could not be opened, or was used before it was opened."""
