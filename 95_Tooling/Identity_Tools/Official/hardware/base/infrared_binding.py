"""
File: hardware/base/infrared_binding.py

Purpose
-------
The contract a caller implements to connect a near-infrared (NIR) or thermal
camera to InfraredScanner: open and close the device, and hand back one raw
frame at a time. Like the PC/SC binding, this project ships the contract but
no implementation, because talking to a camera needs a vendor SDK or an OS
video API that cannot be written in pure Python.

Public interface:
- class InfraredBindingError(Exception) -- What a binding raises on device
  failure.
- class InfraredBinding(ABC) -- Methods: open(), close(), read_frame().
  read_frame() returns ``{"width", "height", "bit_depth", "samples",
  "illuminator_on"}``: ``samples`` is width x height bytes (8-bit) or
  2 x width x height big-endian bytes (16-bit); ``illuminator_on`` says
  whether the camera's own IR light was lit for that frame, or None if the
  device cannot tell.

Communication / relationships
-----------------------------
Standard library: abc.
Imported by: hardware/infrared/infrared_scanner.py.
Covered by tests: hardware/tests/test_scanners.py (with a fake binding).

Settings / parameters
---------------------
None.

Edge cases
----------
Instantiating the abstract class raises TypeError.

Known limitations
-----------------
- No implementation ships; see hardware/README.md.

Examples
--------
::

    from hardware.base.infrared_binding import InfraredBinding
"""

from abc import ABC, abstractmethod


class InfraredBindingError(Exception):
    """Raised by a binding when the device fails."""


class InfraredBinding(ABC):

    @abstractmethod
    def open(self) -> None:
        pass

    @abstractmethod
    def close(self) -> None:
        pass

    @abstractmethod
    def read_frame(self) -> dict:
        pass
