"""
Brisart Research Archive -- Identity Tools: run a capture plan on a device.

Purpose
-------
Takes one capture of a biometric from a connected device the way its plan
(biometrics/capture/plans.py) says, writes it in the format the
biometric's reader uses, and keeps it only if that reader and the capture
quality checks accept it. Every item from the device first passes the
connector boundary (hardware.connectors.contracts.BoundaryGuard): shape and
range checks, replay checks and, with a tag key, the device's HMAC tags.

- picture: reads the plan's number of frames, refuses a frame of the
  wrong spectrum, keeps the sharpest, and saves it as PGM (frames larger
  than MAX_SIDE are reduced by whole steps).
- clip: reads seconds x fps frames, refuses a change of size, depth or
  spectrum, and saves a BRVID clip with the camera's timestamps.
- recording / sweep: reads one recording, checks its modality and
  columns (writing the plan's column names when the device used its own)
  and, for timed recordings, the sample rate; saves CSV.
- sound: reads one ``time_s,amplitude`` recording, works out its sample
  rate from the timestamps, and saves a 16-bit WAV.

Public interface:
- class CaptureError(ValueError) -- the capture was refused; nothing is left
  at the output path.
- connector_for(modality, overrides=None) -- the plan's suggested connector,
  built with its arguments updated by ``overrides``.
- acquire(modality, connector, output, tag_key=None, progress=None) ->
  summary dict (modality, path, method, detail, quality).
- sharpness(width, height, pixels) -- mean absolute neighbour difference.

Communication / relationships
-----------------------------
Depends on: biometrics.capture.plans, biometrics.engine.modalities,
biometrics.features.capture_quality, biometrics.codecs (pgm, video,
wave_tools), hardware.connectors (contracts, loader).
Imported by: biometrics/app.py (record), gui/widgets/record_dialog.py.
Covered by tests: biometrics/tests/test_acquire.py (stand-in connectors
for every method).

Settings / parameters
---------------------
- MAX_SIDE = 1280 -- largest picture side kept.
- RATE_SLACK = 0.9 -- a timed recording may run at 90% of the plan's rate.
- TIMED_CONNECTORS -- the built-in sensor drivers that connector_for() gives
  the plan's ``seconds`` (unless the overrides set it).

Edge cases
----------
- on_screen and import plans are refused here: they are recorded in the
  Capture Biometric window or imported as files.
- Any refusal deletes what was written, so a failed capture never leaves a
  file a later enrolment could pick up.
- ``progress(text)`` is called between steps when given (for a status line).

Known limitations
-----------------
- The reader accepting a capture shows it is usable, not that it is a good
  enrolment; enrolling several captures is still advised.
- A connector's own errors are reported as they are worded by its driver.

Examples
--------
::

    from biometrics.capture import acquire
    eeg = acquire.connector_for("brainwave", {"port": "COM5"})
    print(acquire.acquire("brainwave", eeg, "alice_eeg.csv"))
"""

import math
from pathlib import Path

from biometrics.capture import plans
from biometrics.codecs import pgm, video, wave_tools
from biometrics.engine import modalities
from biometrics.features import capture_quality
from hardware.connectors import contracts
from hardware.exceptions import HardwareError

MAX_SIDE = 1280
RATE_SLACK = 0.9
TIMED_CONNECTORS = ("sensor-lines", "microphone", "openbci-cyton")    # take the plan's seconds


class CaptureError(ValueError):
    """A capture the plan, the reader or the quality checks refused."""


def connector_for(modality: str, overrides: dict = None):
    """The plan's suggested connector for ``modality``, with ``overrides`` applied."""
    from hardware.connectors import loader
    p = plans.plan(modality)
    if p.connector is None:
        how = ("record it in the Capture Biometric window (Hardware tab)." if p.method == "on_screen"
               else "import the instrument's file.")
        raise CaptureError(f"{modality} is not captured through a connector: {how}")
    name, args = p.connector
    kind = "frame" if p.method in ("picture", "clip") else "samples"
    if name in TIMED_CONNECTORS and p.seconds:
        args = {"seconds": p.seconds, **args}
    try:
        return loader.load(name, {**args, **(overrides or {})}, kind=kind)
    except HardwareError as exc:
        raise CaptureError(str(exc)) from exc


def sharpness(width: int, height: int, pixels: bytes) -> float:
    step = max(1, (width * height) // 40000)
    total, count = 0, 0
    for y in range(0, height - 1, step):
        row = y * width
        for x in range(0, width - 1, step):
            centre = pixels[row + x]
            total += abs(centre - pixels[row + x + 1]) + abs(centre - pixels[row + width + x])
            count += 2
    return total / max(1, count)


def _reduce(width, height, pixels):
    factor = math.ceil(max(width, height) / MAX_SIDE)
    if factor <= 1:
        return width, height, bytes(pixels)
    w, h = width // factor, height // factor
    return w, h, bytes(pixels[(y * factor) * width + x * factor] for y in range(h) for x in range(w))


def _read(connector, kind, count, tag_key, progress):
    guard = contracts.BoundaryGuard(kind, tag_key)
    reader = getattr(connector, contracts.READERS[kind])
    items = []
    try:
        connector.open()
        for n in range(count):
            items.append(guard.accept(reader()))
            if progress and count > 1 and (n + 1) % 10 == 0:
                progress(f"{n + 1} of {count} frames")
    except HardwareError as exc:
        raise CaptureError(f"device: {exc}") from exc
    except CaptureError:
        raise
    except Exception as exc:
        raise CaptureError(f"device failed: {type(exc).__name__}: {exc}") from exc
    finally:
        try:
            connector.close()
        except Exception:
            pass
    return items


def _picture(p, frames, output):
    for frame in frames:
        if p.spectrum and frame["spectrum"] != p.spectrum:
            raise CaptureError(f"this needs a {p.spectrum.replace('_', '-')} camera; the device sent "
                               f"{frame['spectrum']} frames.")
    scored = []
    for frame in frames:
        pixels = contracts.eight_bit(frame)
        scored.append((sharpness(frame["width"], frame["height"], pixels), frame["width"], frame["height"], pixels))
    best = max(scored, key=lambda s: s[0])
    width, height, pixels = _reduce(best[1], best[2], best[3])
    pgm.write_pgm(output, width, height, pixels)
    return f"sharpest of {len(frames)} {frames[0]['spectrum']} frames, {width}x{height}"


def _clip(p, frames, output):
    first = frames[0]
    if p.spectrum and first["spectrum"] != p.spectrum:
        raise CaptureError(f"this needs a {p.spectrum.replace('_', '-')} camera; the device sent "
                           f"{first['spectrum']} frames.")
    if any((f["width"], f["height"], f["bit_depth"], f["spectrum"]) !=
           (first["width"], first["height"], first["bit_depth"], first["spectrum"]) for f in frames):
        raise CaptureError("the camera changed frame size, depth or spectrum during the clip.")
    start = first["timestamp_us"]
    video.write_video(output, first["width"], first["height"], video.rate_from_fps(p.fps),
                      [f["samples"] for f in frames], version=2, spectrum=first["spectrum"],
                      bit_depth=first["bit_depth"], timestamps_us=[f["timestamp_us"] - start for f in frames])
    span = (frames[-1]["timestamp_us"] - start) / 1e6
    return f"{len(frames)} frames over {span:.1f} s, {first['width']}x{first['height']}"


def _rate(rows, scale=1.0):
    span = (rows[-1][0] - rows[0][0]) * scale
    if len(rows) < 2 or span <= 0:
        raise CaptureError("the recording's time column does not rise.")
    return (len(rows) - 1) / span


def _recording(modality, p, recording, output):
    if recording["modality"] != modality:
        raise CaptureError(f"the device recorded {recording['modality']!r}, not {modality!r}.")
    columns, rows = recording["columns"], recording["rows"]
    if p.columns:
        if len(columns) != len(p.columns):
            raise CaptureError(f"{modality} needs the columns {','.join(p.columns)}; the device sent "
                               f"{','.join(columns)}.")
        columns = list(p.columns)
    detail = f"{len(rows)} rows"
    if p.method == "recording" and columns[0] in ("time_s", "t_ms"):
        rate = _rate(rows, 0.001 if columns[0] == "t_ms" else 1.0)
        if p.min_rate and rate < RATE_SLACK * p.min_rate:
            raise CaptureError(f"the device sent {rate:.1f} samples a second; {modality} needs at least "
                               f"{p.min_rate:g}.")
        detail += f" at {rate:.1f} samples a second"
    text = ",".join(columns) + "\n" + "".join(",".join(str(v) for v in row) + "\n" for row in rows)
    Path(output).write_text(text, encoding="utf-8")
    return detail


def _sound(modality, p, recording, output):
    if recording["modality"] != modality:
        raise CaptureError(f"the device recorded {recording['modality']!r}, not {modality!r}.")
    if len(recording["columns"]) != 2:
        raise CaptureError("a sound recording needs the columns time_s,amplitude.")
    rows = recording["rows"]
    rate = int(round(_rate(rows)))
    if rate < p.min_rate:
        raise CaptureError(f"the sound was recorded at {rate} Hz; {modality} needs at least {p.min_rate:g} Hz.")
    samples = [int(max(-32768, min(32767, round(r[1])))) for r in rows]
    wave_tools.write_wave(output, rate, samples)
    return f"{len(samples) / rate:.2f} s at {rate} Hz"


def acquire(modality: str, connector, output, tag_key: bytes = None, progress=None) -> dict:
    """Capture ``modality`` from ``connector`` into ``output`` and check it with its reader."""
    p = plans.plan(modality)
    if p.method in ("on_screen", "import"):
        where = ("recorded in the Capture Biometric window" if p.method == "on_screen"
                 else "imported from the instrument")
        raise CaptureError(f"{modality} is {where}, not captured from a connector.")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    if progress:
        progress(f"capturing {modality} ...")
    try:
        if p.method in ("picture", "clip"):
            count = p.frames if p.method == "picture" else max(2, int(round(p.seconds * p.fps)))
            frames = _read(connector, "frame", count, tag_key, progress)
            detail = (_picture if p.method == "picture" else _clip)(p, frames, output)
        else:
            recording = _read(connector, "samples", 1, tag_key, progress)[0]
            detail = (_sound if p.method == "sound" else _recording)(modality, p, recording, output)
        if progress:
            progress("checking the capture ...")
        try:
            modalities.extract_from_path(modality, output)
            quality = capture_quality.assess(modality, output)
        except (OSError, ValueError) as exc:
            raise CaptureError(f"the {modality} reader refused the capture: {exc}") from exc
        if not quality["acceptable"]:
            raise CaptureError("the capture failed the quality checks: " + " ".join(quality["problems"]))
    except (CaptureError, OSError, ValueError) as exc:
        try:
            output.unlink()
        except OSError:
            pass
        raise exc if isinstance(exc, CaptureError) else CaptureError(str(exc)) from exc
    return {"modality": modality, "path": str(output), "method": p.method, "detail": detail,
            "quality": quality}
