"""
File: hardware/connectors/stream_session.py

Purpose
-------
What the Hardware tab's buttons do, without any window code, so the same
steps run from the desktop and from tests: find devices, check one, read
one item from it, and save that item in the file the matching Identity
Tools command would write.

Public interface:
- find(network=False, seconds=1.0) -- stream_discovery.discover() plus the
  serial ports this computer has, as rows for a device list.
- check(source, kind, reads=3, tag_key=None) -- The connector-check report
  for a device (conformance.run on a brisart-stream connector).
- read_one(source, kind, tag_key=None, skip=0) -- One item that passed the
  boundary checks.
- save(kind, item, path, modality=None) -- Write the item: a frame as PGM
  (8-bit view), a recording as the modality's CSV (then checked by that
  modality's reader), a scan or card as JSON; returns a one-line summary.
- describe(kind, item) -- A one-line summary without saving.
- ACTIONS -- kind -> the button label for reading one item.

Communication / relationships
-----------------------------
Depends on: hardware/connectors/loader.py, contracts.py, conformance.py,
stream_discovery.py, serial_port.py; hardware/barcode/barcode_scanner.py;
biometrics/codecs/pgm.py; biometrics/engine/modalities.py.
Standard library: json, pathlib.
Imported by: gui/tabs/tab_hardware.py.
Covered by tests: hardware/tests/test_stream_discovery.py.

Settings / parameters
---------------------
- ACTIONS = frame "Capture Still", line "Read Scan", card "Read Card",
  samples "Record".

Edge cases
----------
- Every failure is raised as HardwareError (or ValueError from a reader)
  with the reason; nothing is partially written: a recording the modality
  reader refuses is deleted.
- Serial ports are listed as line devices read through the built-in
  ``serial`` connector, so a plain USB serial scanner appears too.

Known limitations
-----------------
- One read per call; the device connection is opened and closed each time.

Examples
--------
::

    rows = find()
    item = read_one(rows[0]["source"], rows[0]["kind"])
    print(save(rows[0]["kind"], item, "capture.pgm"))
"""

import json
from pathlib import Path

from hardware.connectors import conformance, contracts, loader, stream_discovery
from hardware.exceptions import HardwareError

ACTIONS = {"frame": "Capture Still", "line": "Read Scan", "card": "Read Card", "samples": "Record"}


def find(network: bool = False, seconds: float = 1.0) -> list:
    rows = [dict(e.as_dict(), source=e.source, label=e.label())
            for e in stream_discovery.discover(seconds, network)]
    try:
        from hardware.connectors import serial_port
        ports = serial_port.list_serial_ports()
    except Exception:                                     # noqa: BLE001 - a missing port list is not fatal
        ports = []
    for port in ports:
        rows.append({"name": f"Serial scanner on {port}", "kind": "line", "host": "", "port": port,
                     "vendor": "", "model": "", "serial": "", "via": "serial", "source": f"serial:{port}",
                     "label": f"Serial scanner on {port} -- line (serial port)"})
    return rows


def _connector(source: str, kind: str):
    if source.startswith("serial:"):
        return loader.load("serial", {"port": source[len("serial:"):]}, kind="line")
    return loader.load("brisart-stream", {"source": source}, kind=kind)


def check(source: str, kind: str, reads: int = 3, tag_key: bytes = None) -> dict:
    return conformance.run(_connector(source, kind), reads=reads, tag_key=tag_key)


def read_one(source: str, kind: str, tag_key: bytes = None, skip: int = 0):
    connector = _connector(source, kind)
    guard = contracts.BoundaryGuard(kind, tag_key)
    reader = getattr(connector, contracts.READERS[kind])
    connector.open()
    try:
        item = None
        for _ in range(skip + 1):
            item = guard.accept(reader())
        return item
    finally:
        try:
            connector.close()
        except Exception:                                  # noqa: BLE001 - closing must not hide the result
            pass


def describe(kind: str, item) -> str:
    if kind == "frame":
        return f"{item['width']}x{item['height']} {item['spectrum']} frame, {item['bit_depth']}-bit"
    if kind == "line":
        from hardware.barcode import barcode_scanner
        scan = barcode_scanner.decode_scan(item)
        return f"scan {scan['data']!r}" + (f" ({scan['symbology']})" if scan.get("symbology") else "")
    if kind == "card":
        return f"card {item['uid'].hex()} ({item['technology']}, {len(item['data'])} data bytes)"
    return f"{item['modality']} recording, {len(item['rows'])} rows"


def save(kind: str, item, path, modality: str = None) -> str:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if kind == "frame":
        from biometrics.codecs import pgm
        pgm.write_pgm(path, item["width"], item["height"], contracts.eight_bit(item))
    elif kind == "samples":
        from biometrics.engine import modalities
        if modality is not None and modality != item["modality"]:
            raise HardwareError(f"the device recorded {item['modality']!r}, not {modality!r}.")
        text = ",".join(item["columns"]) + "\n" + "".join(",".join(str(v) for v in row) + "\n"
                                                           for row in item["rows"])
        path.write_text(text, encoding="utf-8")
        try:
            modalities.extract_from_path(item["modality"], path)
        except (OSError, ValueError) as exc:
            path.unlink(missing_ok=True)
            raise HardwareError(f"the recording is not a usable {item['modality']} capture: {exc}") from exc
    elif kind == "card":
        path.write_text(json.dumps({"uid": item["uid"].hex(), "technology": item["technology"],
                                    "data_bytes": len(item["data"])}, sort_keys=True) + "\n", encoding="utf-8")
    else:
        from hardware.barcode import barcode_scanner
        path.write_text(json.dumps(barcode_scanner.decode_scan(item), sort_keys=True) + "\n", encoding="utf-8")
    return f"{describe(kind, item)} -> {path}"
