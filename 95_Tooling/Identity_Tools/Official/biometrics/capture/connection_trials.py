"""
Brisart Research Archive -- Identity Tools: mock connection trials for every biometric.

Purpose
-------
Measures how reliably each biometric's connection code delivers data, by
running many simulated device sessions through the same driver and
boundary code a real capture uses (biometrics/capture/plans.py chooses the
driver). Every trial draws a session condition:

- a correct connection (CORRECT_SHARE of trials) with the everyday noise a
  real link has: data arriving in random-sized pieces, start-up banners,
  CR/LF/CRLF line ends, mixed separators, extra spaces, random pixels,
  auto-repeated keys and out-of-order pointer events; the driver must
  deliver exactly the data the mock device sent;
- a broken connection (the rest): a cable pulled mid-record, the wrong
  record type or format, a silent device, a frozen (replayed) camera, a
  camera of the wrong spectrum, a sensor sending the wrong number of
  values, a muted microphone, too few pointer events, a corrupt DNA export;
  the driver must refuse it.

A trial is right when a correct connection delivers the exact data or a
broken one is refused. A trial is wrong when a correct connection fails,
or a broken one is accepted, and is counted as silent corruption if wrong
data was delivered.

Drivers exercised (per plan method): camera pictures and clips through
Brisart Stream frame records (StreamFrameSource, BoundaryGuard, the plan's
spectrum check); the OpenBCI Cyton driver (CytonSampleSource packets);
the sensor-lines driver; the microphone driver (platform call replaced
by the mock device); touch through Brisart Stream recordings; mouse,
signature and typing through the on-screen recorders; DNA through the
reader's own text parser.

Public interface:
- CORRECT_SHARE = 0.9 -- share of trials with a correct connection.
- run(modality, trials, seed=0) -> dict: trials, correct_connections,
  delivered, refused_broken, wrong, silent_corruption, connection_rate
  (delivered / trials), correct_connection_rate (delivered / correct
  connections), outcome_rate (right / trials), seconds.
- run_many(modalities, trials, seed=0, workers=1, on_result=None) -> list
  of results, one per modality; with workers > 1 each modality's trials are
  split into equal parts run in separate "spawn" processes (the start
  method is fixed, because the default differs between Python versions and
  systems; each part has its own
  seed, derived from ``seed`` and the part number) and the counts added.
- report_line(result) -- one line of text for a result.

Communication / relationships
-----------------------------
Depends on: biometrics.capture (plans, behaviour_recorder),
biometrics.features.dna_features, hardware.connectors (contracts,
brisart_stream, serial_port), hardware.sensors (openbci_cyton,
sensor_lines), hardware.audio.sound_card. Standard library: io, math,
random, time, unittest.mock.
Imported by: biometrics/app.py (connection-trials).
Covered by tests: biometrics/tests/test_connection_trials.py.

Settings / parameters
---------------------
- trials -- per modality, at least 1.
- seed -- the same seed gives the same trials.

Edge cases
----------
- The sensor drivers' clocks are replaced by a mock clock, so a silent
  device is refused at once instead of after its real time-out.
- The microphone's platform call (winmm or ALSA) is replaced by the mock
  device; the rest of the driver and the boundary run as in a capture.
- Payloads are kept small (16 x 12 frames, a dozen sensor lines, 25 EEG
  packets) so millions of trials are practical; the code paths are those
  of full-size captures.

Known limitations
-----------------
- These are mock devices following the published formats. They show that
  the connection code handles the conditions above; they do not show that
  a particular physical device behaves like the mock.
- Reader accuracy (telling people apart) is not measured here.

Examples
--------
::

    from biometrics.capture import connection_trials
    print(connection_trials.report_line(connection_trials.run("brainwave", 10000)))
"""

import io
import math
import random
import time
from unittest import mock

from biometrics.capture import behaviour_recorder, plans
from biometrics.features import dna_features
from hardware.audio import sound_card
from hardware.connectors import brisart_stream, contracts, serial_port
from hardware.sensors import openbci_cyton, sensor_lines

CORRECT_SHARE = 0.9
_W, _H = 16, 12


class _Refused(Exception):
    pass


class _Chunked(io.RawIOBase):
    """A byte stream handed out in random-sized pieces, as a socket or pipe does."""

    def __init__(self, data, rng):
        self._data, self._at, self._rng = data, 0, rng

    def read(self, size=-1):
        if self._at >= len(self._data):
            return b""
        size = len(self._data) - self._at if size is None or size < 0 else size
        take = min(size, self._rng.randint(1, 64))
        piece = self._data[self._at:self._at + take]
        self._at += take
        return piece


class _Port:
    """A raw serial port mock: random-sized reads, an optional start gate, a mock clock."""

    def __init__(self, data, rng, clock, gate=None):
        self._data, self._rng, self._clock, self._gate = data, rng, clock, gate
        self.written = []

    def read(self, size=1, timeout=None):
        if (self._gate is not None and self._gate not in self.written) or not self._data:
            self._clock[0] += timeout or 0.5
            return b""
        take = min(size, self._rng.randint(1, 96))
        piece, self._data = self._data[:take], self._data[take:]
        return piece

    def write(self, data):
        self.written.append(data)

    def close(self):
        pass


# ------------------------------------------------------------------ camera
def _frame(rng, spectrum, stamp):
    pixels = rng.randbytes(_W * _H)
    return {"width": _W, "height": _H, "bit_depth": 8, "samples": pixels, "spectrum": spectrum,
            "timestamp_us": stamp}


def _camera(plan, rng, correct):
    spectrum = plan.spectrum or "visible"
    frames = [_frame(rng, spectrum, 1000), _frame(rng, spectrum, 34000)]
    fault = None if correct else rng.choice(("cut", "magic", "frozen", "spectrum", "record_type"))
    if fault == "frozen":
        frames[1] = dict(frames[0], timestamp_us=34000)
    if fault == "spectrum":
        frames[1]["spectrum"] = "depth" if spectrum != "depth" else "visible"
    data = b"".join(brisart_stream.encode_frame(f) for f in frames)
    if fault == "cut":
        data = data[:rng.randint(1, len(data) - 1)]
    elif fault == "magic":
        data = b"XXXX" + data[4:]
    elif fault == "record_type":
        data = brisart_stream.encode_line(b"123") + data
    source = brisart_stream.StreamFrameSource("trial")
    source._stream = _Chunked(data, rng)
    guard = contracts.BoundaryGuard("frame")
    got = []
    try:
        for _ in frames:
            item = guard.accept(source.read_frame())
            if plan.spectrum and item["spectrum"] != plan.spectrum or item["spectrum"] != spectrum:
                raise _Refused("spectrum")
            got.append(item["samples"])
    except (contracts.ConnectorError, _Refused):
        return None
    return got == [f["samples"] for f in frames]


# ------------------------------------------------------------------ EEG
def _eeg(plan, rng, correct):
    count = 25
    expected, data = [], bytearray()
    for n in range(count):
        counts = [rng.randint(-200000, 200000) for _ in range(8)]
        packet = (bytes([0xA0, n]) + b"".join((c & 0xFFFFFF).to_bytes(3, "big") for c in counts)
                  + bytes(6) + bytes([0xC0]))
        expected.append([round(c * openbci_cyton.SCALE_UV, 3) for c in counts])
        data += packet
    if rng.random() < 0.3:
        data = b"OpenBCI V3 8-16 channel\r\n$$$" + data            # start-up banner
    fault = None if correct else rng.choice(("silent", "lossy", "garbage"))
    if fault == "silent":
        data = bytearray()
    elif fault == "lossy":
        drop = set(rng.sample(range(1, count - 1), 6))
        data = b"".join(data[33 * n:33 * n + 33] for n in range(count) if n not in drop)
    elif fault == "garbage":
        data = bytes(rng.randint(0, 255) for _ in range(len(data))).replace(b"\xa0", b"\xa1")
    clock = [0.0]
    port = _Port(bytes(data), rng, clock, gate=b"b")
    with mock.patch.object(serial_port, "open_port", return_value=port), \
            mock.patch.object(openbci_cyton.time, "sleep", lambda s: None), \
            mock.patch.object(openbci_cyton.time, "monotonic", lambda: clock[0]):
        source = openbci_cyton.CytonSampleSource(port="COM3", seconds=1)
        source._seconds = count / openbci_cyton.SAMPLE_RATE
        try:
            source.open()
            recording = contracts.check_recording(source.read_recording())
        except contracts.ConnectorError:
            return None
        finally:
            source.close()
    return [r[1:] for r in recording["rows"]] == expected


# ------------------------------------------------------------------ sensor lines
def _sensor(plan, modality, rng, correct):
    name, args = plan.connector
    columns = args["columns"].split(",")
    timed = columns[0] == "time_s"
    width = len(columns) - (1 if timed else 0)
    rows = [[round(rng.uniform(-500, 500), 3) for _ in range(width)] for _ in range(12)]
    end = rng.choice(("\n", "\r\n", "\r"))
    sep = rng.choice((",", ";", "\t", " ", ", "))
    lines = [sep.join(repr(v) for v in row) for row in rows]
    text = ("Sensor ready" + end if rng.random() < 0.3 else "") + end.join(lines) + end
    fault = None if correct else rng.choice(("silent", "wrong_count", "cut"))
    if fault == "silent":
        text = ""
    elif fault == "wrong_count":
        lines[rng.randint(0, 11)] += sep + "1.0"
        text = end.join(lines) + end
    elif fault == "cut":
        text = end.join(lines[:3]) + end
    settings = dict(args, port="COM3")
    if timed:
        settings.update(rate=100, seconds=0.11)
    else:
        settings.update(until="end")
        if fault != "cut":
            text += "end" + end
    clock = [0.0]
    port = _Port(text.encode("ascii"), rng, clock)
    with mock.patch.object(serial_port, "open_port", return_value=port), \
            mock.patch.object(sensor_lines.time, "monotonic", lambda: clock[0]):
        source = sensor_lines.SensorLineSampleSource(**settings)
        try:
            source.open()
            recording = contracts.check_recording(source.read_recording())
        except contracts.ConnectorError:
            return None
        finally:
            source.close()
    if fault == "cut" and not timed:
        return False                     # a sweep cut short was accepted as whole
    return [r[1:] if timed else r for r in recording["rows"]] == rows


# ------------------------------------------------------------------ sound
def _sound(plan, modality, rng, correct):
    rate = plan.connector[1]["rate"]
    samples = [int(8000 * math.sin(n * rng.uniform(0.05, 0.5))) + rng.randint(-50, 50) for n in range(40)]
    fault = None if correct else rng.choice(("muted", "muted"))
    delivered = [0] * 40 if fault else samples
    raw = sound_card._bytes_from_samples(delivered)
    source = sound_card.MicrophoneSampleSource(modality=modality, rate=rate, seconds=1,
                                               click=bool(plan.connector[1].get("click")))
    source._seconds = 40 / rate
    with mock.patch.object(sound_card, "record", lambda *a, **k: sound_card.samples_from_bytes(raw)):
        try:
            source.open()
            recording = contracts.check_recording(source.read_recording())
        except contracts.ConnectorError:
            return None
    return [r[1] for r in recording["rows"]] == samples


# ------------------------------------------------------------------ touch (stream recording)
def _touch(plan, modality, rng, correct):
    rows = [[n * 16, round(rng.uniform(0, 1000), 2), round(rng.uniform(0, 1800), 2), round(rng.random(), 3),
             round(rng.random(), 3)] for n in range(12)]
    record = {"modality": modality, "columns": list(plan.columns), "rows": rows}
    fault = None if correct else rng.choice(("cut", "other_modality", "record_type"))
    if fault == "other_modality":
        record["modality"] = "mouse_dynamics"
    data = brisart_stream.encode_recording(record)
    if fault == "cut":
        data = data[:rng.randint(1, len(data) - 1)]
    elif fault == "record_type":
        data = brisart_stream.encode_line(b"x")
    source = brisart_stream.StreamSampleSource("trial")
    source._stream = _Chunked(data, rng)
    try:
        recording = contracts.BoundaryGuard("samples").accept(source.read_recording())
    except contracts.ConnectorError:
        return None
    if recording["modality"] != modality:
        return None
    return recording["rows"] == rows


# ------------------------------------------------------------------ on screen
def _on_screen(plan, modality, rng, correct):
    count = behaviour_recorder.MIN_POINTS + 10 if correct else rng.randint(0, behaviour_recorder.MIN_POINTS - 5)
    if modality == "keystroke":
        recorder, t, sent = behaviour_recorder.KeystrokeRecorder(), 0, []
        keys = (behaviour_recorder.PHRASE * 2)[:max(count, 1)] if correct else "abc"[:count]
        for char in keys:
            name = behaviour_recorder.key_name("space" if char == " " else char, "" if char == " " else char)
            recorder.down(t, name)
            if rng.random() < 0.3:
                recorder.down(t + 20, name)                 # auto-repeat
            hold = rng.randint(40, 140)
            recorder.up(t + hold, name)
            sent.append([name, t, t + hold])
            t += rng.randint(hold + 5, hold + 200)
        rows = recorder.rows()
        if len(rows) < behaviour_recorder.MIN_KEYS:
            return None
        start = sent[0][1]
        return rows == [[k, d - start, u - start] for k, d, u in sent]
    recorder, t, down = behaviour_recorder.PointerRecorder(modality), 0, False
    for n in range(count):
        t += rng.randint(behaviour_recorder.MIN_STEP_MS, 40)
        x, y = rng.uniform(0, 500), rng.uniform(0, 300)
        if modality == "signature" and n % 10 == 0:
            recorder.press(t, x, y)
            down = True
        elif modality == "signature" and n % 10 == 9:
            recorder.release(t, x, y)
            down = False
        else:
            recorder.move(t, x, y)
        if rng.random() < 0.1:
            recorder.move(t - 3, x, y)                     # an out-of-order event is ignored
    rows = recorder.rows()
    if len(rows) < behaviour_recorder.MIN_POINTS:
        return None
    times = [r[0] for r in rows]
    return times == sorted(times) and all(r[3] in (0, 1) for r in rows) and not down or modality != "signature"


# ------------------------------------------------------------------ import (DNA)
_LOCI = ("CSF1PO", "D3S1358", "D5S818", "D7S820", "D8S1179", "D13S317", "D16S539", "D18S51", "D21S11", "FGA",
         "TH01", "TPOX", "vWA")


def _dna(plan, modality, rng, correct):
    alleles = {locus: sorted((rng.randint(6, 30), rng.randint(6, 30))) for locus in _LOCI}
    text = "locus,allele_1,allele_2\n" + "".join(f"{k},{a},{b}\n" for k, (a, b) in alleles.items())
    if not correct:
        text = rng.choice(("", "locus,allele_1\nX", text.replace(",", ";"), "\x00" * 30))
    try:
        vector = dna_features.extract_from_text(text)
    except ValueError:
        return None
    return bool(vector) and correct


_KIND = {"picture": "camera", "clip": "camera"}


def _trial(modality, plan, rng, correct):
    if plan.method in ("picture", "clip"):
        return _camera(plan, rng, correct)
    if plan.connector and plan.connector[0] == "openbci-cyton":
        return _eeg(plan, rng, correct)
    if plan.connector and plan.connector[0] == "sensor-lines":
        return _sensor(plan, modality, rng, correct)
    if plan.method == "sound":
        return _sound(plan, modality, rng, correct)
    if plan.method == "on_screen":
        return _on_screen(plan, modality, rng, correct)
    if plan.method == "import":
        return _dna(plan, modality, rng, correct)
    return _touch(plan, modality, rng, correct)


def run(modality: str, trials: int, seed: int = 0) -> dict:
    """``trials`` mock sessions of ``modality``'s connection; see the module header for the counts."""
    if trials < 1:
        raise ValueError("trials must be at least 1.")
    plan = plans.plan(modality)
    rng = random.Random(f"{seed}:{modality}")
    counts = {"correct_connections": 0, "delivered": 0, "refused_broken": 0, "wrong": 0, "silent_corruption": 0}
    started = time.perf_counter()
    for _ in range(trials):
        correct = rng.random() < CORRECT_SHARE
        outcome = _trial(modality, plan, rng, correct)        # True: right data, False: wrong data, None: refused
        if correct:
            counts["correct_connections"] += 1
            if outcome is True:
                counts["delivered"] += 1
            else:
                counts["wrong"] += 1
                counts["silent_corruption"] += outcome is False
        elif outcome is None:
            counts["refused_broken"] += 1
        else:
            counts["wrong"] += 1
            counts["silent_corruption"] += 1
    right = counts["delivered"] + counts["refused_broken"]
    return {"modality": modality, "trials": trials, **counts,
            "connection_rate": counts["delivered"] / trials,
            "correct_connection_rate": counts["delivered"] / max(1, counts["correct_connections"]),
            "outcome_rate": right / trials, "seconds": time.perf_counter() - started}


def _part(job):
    modality, trials, seed = job
    return run(modality, trials, seed)


def _merge(parts: list) -> dict:
    total = {k: sum(p[k] for p in parts) for k in ("trials", "correct_connections", "delivered",
                                                   "refused_broken", "wrong", "silent_corruption", "seconds")}
    total["modality"] = parts[0]["modality"]
    total["connection_rate"] = total["delivered"] / total["trials"]
    total["correct_connection_rate"] = total["delivered"] / max(1, total["correct_connections"])
    total["outcome_rate"] = (total["delivered"] + total["refused_broken"]) / total["trials"]
    return total


def run_many(modalities, trials: int, seed: int = 0, workers: int = 1, on_result=None) -> list:
    """Results for each of ``modalities``, run in ``workers`` processes."""
    workers = max(1, int(workers))
    results = []
    pool = None
    if workers > 1:
        import multiprocessing
        pool = multiprocessing.get_context("spawn").Pool(workers)   # the same on every system and Python
    try:
        for modality in modalities:
            if pool is None:
                result = run(modality, trials, seed)
            else:
                sizes = [trials // workers + (1 if n < trials % workers else 0) for n in range(workers)]
                jobs = [(modality, size, f"{seed}/{n}") for n, size in enumerate(sizes) if size]
                result = _merge(pool.map(_part, jobs))
            results.append(result)
            if on_result:
                on_result(result)
    finally:
        if pool is not None:
            pool.close()
            pool.join()
    return results


def report_line(result: dict) -> str:
    return (f"{result['modality']:<18} {result['trials']:>9} trials  connected {result['connection_rate']:7.2%}  "
            f"correct links delivered {result['correct_connection_rate']:7.2%}  broken refused "
            f"{result['refused_broken']:>7}  wrong {result['wrong']}  silent corruption {result['silent_corruption']}")

