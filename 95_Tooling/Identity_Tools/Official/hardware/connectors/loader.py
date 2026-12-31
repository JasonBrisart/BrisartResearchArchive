"""
File: hardware/connectors/loader.py

Purpose
-------
Finds and builds the connector a command names, so a lab's connector is used
without editing Identity Tools. A connector is named by a spec:

- a built-in name: ``keyboard`` (keyboard-wedge scanners on standard input),
  ``synthetic-camera``, ``synthetic-scanner``, ``synthetic-card``,
  ``synthetic-recorder`` (reference fakes for trying the commands),
  ``http-camera`` (network cameras' snapshot and MJPEG URLs),
  ``brisart-stream`` (Brisart Stream records from a lab's own program, for
  every kind),
  ``serial`` (serial-port scanners), and the sensor drivers
  ``openbci-cyton`` (EEG, hardware/sensors/openbci_cyton.py),
  ``sensor-lines`` (sensors that send lines of numbers,
  hardware/sensors/sensor_lines.py) and ``microphone`` (the computer's
  sound input, hardware/audio/sound_card.py);
- ``path/to/my_connector.py:ClassName`` -- a lab's own file;
- ``package.module:ClassName`` -- an importable module.

Arguments come as ``key=value`` strings; values that look like whole numbers
or decimals become numbers (except those with a leading zero, such as
``04``, which stay text), ``true``/``false`` become booleans. Values of the
keys in TEXT_KEYS (url, user, password, port, path, source, uids, codes,
kind, columns, start, stop, channels, device, modality, until, time_unit)
always stay text, so a password such as ``1e5`` is not turned into a number.

Public interface:
- BUILT_IN -- built-in name -> (module, class).
- TEXT_KEYS -- argument names whose values are never converted.
- parse_args(pairs) -- ``["source=test", "fps=10"]`` -> dict.
- load(spec, args=None, kind=None) -- Construct the connector; check it is the
  expected kind (``frame``, ``line``, ``card`` or ``samples``) when given.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts; brisart_stream, stream_discovery and
hardware/cameras/system_cameras.py and auto_detector.py for brisart-stream
sources. Standard
library: importlib, pathlib.
Imported by: biometrics/app.py (capture, scan, read-card, record, badge,
verify, connector-check), hardware/connectors/auto_detector.py,
biometrics/capture/acquire.py (connector_for).
Covered by tests: hardware/tests/test_connectors.py.

Settings / parameters
---------------------
None.

Edge cases
----------
- A spec without ``:`` that is not a built-in name is refused with the list of names.
- A file path must end in ``.py`` and exist.
- A class that is not a subclass of the expected contract is refused before
  it is used.
- Constructor errors are reported as ConnectorError with the class name.

Known limitations
-----------------
- Loading a connector file runs it. Only load connectors you trust; Identity
  Tools does not sandbox them.

Examples
--------
::

    camera = load("http-camera", {"url": "http://10.0.0.20/snapshot.jpg"}, kind="frame")
    scanner = load(r"C:\\lab\\acme_scanner.py:AcmeScanner", {"port": "COM4"}, kind="line")
"""

import importlib
import importlib.util
from pathlib import Path

from hardware.connectors.contracts import KINDS, ConnectorError

BUILT_IN = {
    "keyboard": ("hardware.connectors.reference", "KeyboardLineSource"),
    "synthetic-camera": ("hardware.connectors.reference", "SyntheticFrameSource"),
    "synthetic-scanner": ("hardware.connectors.reference", "ScriptedLineSource"),
    "synthetic-card": ("hardware.connectors.reference", "ScriptedCardSource"),
    "synthetic-recorder": ("hardware.connectors.reference", "SyntheticSampleSource"),
    "http-camera": ("hardware.connectors.http_camera", "HttpCameraFrameSource"),
    "brisart-stream": ("hardware.connectors.brisart_stream", None),     # class chosen by kind
    "serial": ("hardware.connectors.serial_port", "SerialPortLineSource"),
    "openbci-cyton": ("hardware.sensors.openbci_cyton", "CytonSampleSource"),
    "sensor-lines": ("hardware.sensors.sensor_lines", "SensorLineSampleSource"),
    "microphone": ("hardware.audio.sound_card", "MicrophoneSampleSource"),
}


TEXT_KEYS = frozenset({"url", "user", "password", "port", "path", "source", "uids", "codes", "kind", "columns",
                       "start", "stop", "channels", "device", "modality", "until", "time_unit"})


def parse_args(pairs) -> dict:
    result = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise ConnectorError(f"connector argument {pair!r} must be key=value.")
        key, value = pair.split("=", 1)
        key = key.strip()
        if not key.isidentifier():
            raise ConnectorError(f"connector argument name {key!r} is not a valid name.")
        if key in TEXT_KEYS:
            result[key] = value      # a password such as 1e5 or 0042 must reach the connector as typed
            continue
        lowered = value.strip().lower()
        if lowered in ("true", "false"):
            result[key] = lowered == "true"
            continue
        digits = lowered.lstrip("-")
        if len(digits) > 1 and digits[0] == "0" and digits[1] != ".":
            result[key] = value      # keep leading zeros: hex prefixes, codes, device numbers
            continue
        try:
            result[key] = int(value)
        except ValueError:
            try:
                result[key] = float(value)
            except ValueError:
                result[key] = value
    return result


def _class_for(spec: str):
    if spec in BUILT_IN:
        module_name, class_name = BUILT_IN[spec]
        return getattr(importlib.import_module(module_name), class_name)
    if ":" not in spec:
        raise ConnectorError(f"unknown connector {spec!r}; use one of {sorted(BUILT_IN)} or "
                             f"path/to/file.py:ClassName.")
    target, class_name = spec.rsplit(":", 1)
    if target.lower().endswith(".py"):
        path = Path(target)
        if not path.is_file():
            raise ConnectorError(f"connector file {path} does not exist.")
        module_spec = importlib.util.spec_from_file_location(f"lab_connector_{path.stem}", path)
        module = importlib.util.module_from_spec(module_spec)
        try:
            module_spec.loader.exec_module(module)
        except Exception as exc:
            raise ConnectorError(f"connector file {path.name} failed to load: {exc}") from exc
    else:
        try:
            module = importlib.import_module(target)
        except ImportError as exc:
            raise ConnectorError(f"cannot import {target}: {exc}") from exc
    cls = getattr(module, class_name, None)
    if cls is None:
        raise ConnectorError(f"{target} has no class {class_name}.")
    return cls


def load(spec: str, args: dict = None, kind: str = None):
    """Build the connector named by ``spec`` with keyword ``args``.

    ``brisart-stream`` serves every kind: the command's kind decides which
    record type it reads, or ``kind=`` in ``args`` when the command (such as
    connector-check) has none. A source of ``auto``, ``auto:NAME``,
    ``auto-network`` or ``auto-network:NAME`` is chosen by the Brisart Auto
    Detector (auto_detector.resolve), cameras included; ``camera:N`` serves the operating system's
    camera N (hardware/cameras/system_cameras.py), read directly.
    """
    args = dict(args or {})
    if spec == "brisart-stream":
        from hardware.connectors import brisart_stream
        wanted = args.pop("kind", None) or kind or "frame"
        if kind is not None and wanted != kind:
            raise ConnectorError(f"this command reads {kind} records; kind={wanted} does not fit.")
        cls = brisart_stream.for_kind(wanted)
        if isinstance(args.get("source"), str) and args["source"].startswith("auto"):
            from hardware.connectors import auto_detector
            args["source"] = auto_detector.resolve(args["source"], wanted)
        if isinstance(args.get("source"), str) and args["source"].startswith("camera:"):
            from hardware.cameras import system_cameras
            if wanted != "frame":
                raise ConnectorError("a camera gives frames, not " + wanted + " records.")
            if set(args) - {"source"}:
                raise ConnectorError("a camera:N source takes no other arguments.")
            return system_cameras.CameraFrameSource(system_cameras.parse_source(args["source"]))
        if isinstance(args.get("source"), str):
            from hardware.connectors import stream_discovery
            args["source"] = stream_discovery.resolve(args["source"], wanted)
        try:
            return cls(**args)
        except TypeError as exc:
            raise ConnectorError(f"brisart-stream does not accept these arguments: {exc}") from exc
    cls = _class_for(spec)
    if not isinstance(cls, type) or not any(issubclass(cls, c) for c in KINDS.values()):
        raise ConnectorError(f"{getattr(cls, '__name__', cls)} is not a FrameSource, LineSource, "
                             f"CardSource or SampleSource.")
    if kind is not None and not issubclass(cls, KINDS[kind]):
        raise ConnectorError(f"{cls.__name__} is a {cls.kind} connector; this command needs a "
                             f"{kind} connector.")
    try:
        return cls(**args)
    except TypeError as exc:
        raise ConnectorError(f"{cls.__name__} does not accept these arguments: {exc}") from exc
