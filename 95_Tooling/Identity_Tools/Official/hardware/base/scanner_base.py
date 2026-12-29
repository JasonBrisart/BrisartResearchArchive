"""
File: hardware/base/scanner_base.py

Purpose
-------
Abstract interface for code scanners (barcode and 2-D code readers). Extends
DeviceBase with read_code(), which returns one decoded, validated scan.

Public interface:
- class ScannerBase(DeviceBase). Public methods: read_code.

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.base.device_base (hardware/base/device_base.py)
Standard library: abc.
Imported by:
- hardware/barcode/barcode_scanner.py
Covered by tests: hardware/tests/test_scanners.py (through BarcodeScanner).

Settings / parameters
---------------------
No module-level constants.

Edge cases
----------
Instantiating the abstract class raises TypeError; a concrete subclass must
implement every inherited abstract method.

Known limitations
-----------------
- One scan per call; continuous scanning is the caller's loop.

Examples
--------
::

    from hardware.base.scanner_base import ScannerBase
    issubclass(ScannerBase, object)
"""

from abc import abstractmethod

from hardware.base.device_base import DeviceBase


class ScannerBase(DeviceBase):

    @abstractmethod
    def read_code(self) -> dict:
        pass
