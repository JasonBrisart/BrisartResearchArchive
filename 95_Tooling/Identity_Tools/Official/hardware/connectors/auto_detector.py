"""
File: hardware/connectors/auto_detector.py

Purpose
-------
The Brisart Auto Detector: the one place Identity Tools finds hardware.
A single scan gathers this computer's cameras (whatever operating system it
runs), Brisart Stream devices announced by bridges (on this computer, and
on the network when asked) and serial ports, and every ``auto`` source on
the command line is chosen from that same list. It also holds what the
Hardware tab's buttons do, without window code: check a device, read one
item, save it, take a still.

Public interface:
- find(network=False, seconds=1.0) -- the cameras the operating system
  reports (system_cameras.list_cameras(), source ``camera:N``),
  stream_discovery.discover() and the serial ports this computer has, as
  rows for a device list. Anything that stopped one group from being
  listed is left in ``last_notes`` (a list of sentences).
- resolve(source, kind, seconds=1.0) -- ``auto`` / ``auto:NAME`` (this
  computer) or ``auto-network`` / ``auto-network:NAME`` (also the network)
  -> the one detected device of ``kind`` (cameras included), as a source
  the loader opens; any other source is returned unchanged.
- release(source) -- Close a built-in camera (no-op for others).
- camera_or_none(source) -- ``source`` when it names a camera this computer
  has now, else None (so a remembered camera that was unplugged falls back
  to the first one).
- capture_still(path, source=None, face_box=False) -- Save one still (PGM)
  from a camera; with no source, the first camera this computer has. With
  face_box, only the Live View guide box is saved (the face crop enrolment
  and Live View both use). A camera that was not
  already connected is closed again afterwards.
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
stream_discovery.py, serial_port.py; hardware/cameras/system_cameras.py; hardware/barcode/barcode_scanner.py;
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
- A built-in camera is read directly (system_cameras.CameraFrameSource) and
  stays open from Connect until release(). A camera shared with
  ``devices --serve-camera`` is listed once: as the camera row in the
  program sharing it, and as that program's stream everywhere else (the
  camera cannot be opened twice).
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


last_notes = []


def _camera_rows() -> list:
    from hardware.cameras import system_cameras
    rows = []
    for cam in system_cameras.list_cameras():
        source = system_cameras.source_for(cam["index"])
        rows.append({"name": cam["name"], "kind": "frame", "host": "", "port": 0, "vendor": "Built-in camera",
                     "model": cam["backend"], "serial": source, "via": "system", "source": source,
                     "device": cam["device"], "label": f"{cam['name']} -- frame ({cam['backend']})"})
    return rows


def find(network: bool = False, seconds: float = 1.0) -> list:
    del last_notes[:]
    try:
        rows = _camera_rows()
    except HardwareError as exc:
        rows = []
        last_notes.append(f"cameras: {exc}")
    from hardware.cameras import system_cameras
    ours = {system_cameras.source_for(i) for i in system_cameras.served()}
    for e in stream_discovery.discover(seconds, network):
        if e.via == "local" and e.serial.startswith("camera:"):
            if e.serial in ours:
                continue                                   # our own share of a camera listed above
            # Another program on this computer holds that camera and shares it:
            # read its stream, since the camera itself cannot be opened twice.
            rows = [r for r in rows if r["source"] != e.serial]
        rows.append(dict(e.as_dict(), source=e.source, label=e.label()))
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


def resolve(source: str, kind: str, seconds: float = 1.0) -> str:
    for prefix, network in (("auto-network", True), ("auto", False)):
        if source == prefix or source.startswith(prefix + ":"):
            name = source[len(prefix) + 1:].strip() or None
            break
    else:
        return source
    rows = find(network=network, seconds=seconds)
    matches = [r for r in rows if r["kind"] == kind and (name is None or r["name"].lower() == name.lower())]
    if len(matches) == 1:
        return matches[0]["source"]
    want = f"{kind} device" + (f" named {name!r}" if name else "")
    if not matches:
        seen = "; ".join(r["label"] for r in rows) or "none"
        extra = "".join(f" ({note})" for note in last_notes)
        raise contracts.ConnectorError(f"the Brisart Auto Detector found no {want}{extra}. Devices found: {seen}.")
    raise contracts.ConnectorError(f"the Brisart Auto Detector found more than one {want}; use auto:NAME with one of: "
                        + ", ".join(repr(r["name"]) for r in matches) + ".")


def release(source: str) -> None:
    from hardware.cameras import system_cameras
    index = system_cameras.parse_source(source)
    if index is not None:
        system_cameras.release(index)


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


def camera_or_none(source):
    from hardware.cameras import system_cameras
    try:
        index = system_cameras.parse_source(source or "")
        if index is None:
            return None
        return source if any(c["index"] == index for c in system_cameras.list_cameras()) else None
    except system_cameras.CameraError:
        return None


def capture_still(path, source: str = None, face_box: bool = False) -> str:
    from hardware.cameras import system_cameras
    if source is None:
        cameras = system_cameras.list_cameras()
        if not cameras:
            raise HardwareError("no camera was found on this computer.")
        source = system_cameras.source_for(cameras[0]["index"])
    index = system_cameras.parse_source(source)
    was_served = index is not None and index in system_cameras.held()
    try:
        item = read_one(source, "frame", skip=3)
        if not face_box:
            return save("frame", item, path)
        from biometrics.codecs import pgm
        from biometrics.engine import live_identify
        w, h, pixels = live_identify.face_crop(item)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        pgm.write_pgm(path, w, h, pixels)
        return f"{w}x{h} face crop from the guide box -> {path}"
    finally:
        if index is not None and not was_served:
            system_cameras.release(index)
