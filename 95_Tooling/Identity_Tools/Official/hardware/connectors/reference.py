"""
File: hardware/connectors/reference.py

Purpose
-------
Reference connectors that ship with Identity Tools: the keyboard-wedge
scanner source, which needs no device code because the scanner types into
standard input, and synthetic fakes of every connector kind. The fakes let a
lab try every command before its own connector exists, show what a correct
connector returns, and are what the conformance kit is tested against.

Public interface:
- KeyboardLineSource(stream=None) -- Lines typed by a keyboard-wedge scanner.
- SyntheticFrameSource(modality="face", seed="synthetic", spectrum=None,
  noise=2) -- Frames of a synthetic capture with a little sensor noise.
- ScriptedLineSource(codes=None) -- Comma-separated codes, in order; without
  codes, an endless run of valid EAN-13 codes.
- ScriptedCardSource(uids=None, technology="ISO14443A") -- Comma-separated
  hex UIDs, in order; without them, an endless run of 7-byte UIDs.
- SyntheticSampleSource(modality="ecg", seed="synthetic") -- One recording
  from the sample generator, in the modality's CSV columns.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts, biometrics.codecs.image_loader,
biometrics.samples.sample_generator, biometrics.codecs.text_tables.
Standard library: os, random, sys, tempfile, time.
Imported by: hardware/connectors/loader.py (built-in names).
Covered by tests: hardware/tests/test_connectors.py.

Settings / parameters
---------------------
See each class's arguments.

Edge cases
----------
- KeyboardLineSource returns the line without its line ending, and raises
  ConnectorError at end of input.
- Scripted sources raise ConnectorError when their codes run out.

Known limitations
-----------------
- Synthetic data tests the software path, not any real device.

Examples
--------
::

    python cli.py biometrics capture face.pgm --connector synthetic-camera
"""

import os
import random
import sys
import tempfile
import time

from hardware.connectors.contracts import (CardSource, ConnectorError, FrameSource, LineSource,
                                           SampleSource)


class KeyboardLineSource(LineSource):
    def __init__(self, stream=None):
        self._stream = stream

    def open(self):
        if self._stream is None:
            self._stream = sys.stdin
            if sys.stdin.isatty():
                print("scan now ...", file=sys.stderr, flush=True)

    def close(self):
        pass

    def describe(self):
        return {"connector": "keyboard", "transport": "keyboard wedge (standard input)"}

    def read_line(self):
        line = self._stream.readline(4100)
        if not line:
            raise ConnectorError("no scan: standard input ended.")
        if isinstance(line, str):
            line = line.encode("utf-8")
        return line.rstrip(b"\r\n")


class SyntheticFrameSource(FrameSource):
    def __init__(self, modality="face", seed="synthetic", spectrum=None, noise=2):
        self.modality, self.seed, self.noise = modality, str(seed), int(noise)
        self.spectrum = spectrum or ("near_infrared" if modality in ("iris", "finger_vein", "palm_vein")
                                     else "visible")
        self._base = None
        self._count = 0
        self._open = False

    def open(self):
        from biometrics.codecs import image_loader
        from biometrics.samples import sample_generator
        suffix, writer = sample_generator.CAPTURE_FILES.get(self.modality, (None, None))
        if suffix not in (".pgm",):
            raise ConnectorError(f"synthetic-camera makes image modalities only, not {self.modality!r}.")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "frame.pgm")
            writer(path, self.seed, 0)
            self._base = image_loader.load_image(path)
        self._rng = random.Random(self.seed)
        self._open = True

    def close(self):
        self._open = False

    def describe(self):
        return {"connector": "synthetic-camera", "modality": self.modality}

    def read_frame(self):
        if not self._open:
            raise ConnectorError("synthetic camera is not open.")
        self._count += 1
        rng = self._rng
        pixels = bytes(min(255, max(0, p + rng.randint(-self.noise, self.noise)))
                       for p in self._base["pixels"])
        return {"width": self._base["width"], "height": self._base["height"], "bit_depth": 8,
                "samples": pixels, "spectrum": self.spectrum,
                "timestamp_us": int(time.time() * 1_000_000) + self._count}


class ScriptedLineSource(LineSource):
    def __init__(self, codes=None):
        self._codes = [c for c in str(codes).split(",") if c] if codes is not None else None
        self._count = 0

    def open(self):
        self._open = True

    def close(self):
        self._open = False

    def describe(self):
        return {"connector": "synthetic-scanner"}

    def read_line(self):
        if not getattr(self, '_open', False):
            raise ConnectorError("the connector is not open.")
        if self._codes is None:
            from hardware.barcode.barcode_scanner import gs1_check_digit
            body = f"590123{4123457 + self._count:07d}"[:12]
            self._count += 1
            return (body + str(gs1_check_digit(body))).encode()
        if not self._codes:
            raise ConnectorError("synthetic scanner has no more codes.")
        return self._codes.pop(0).encode()


class ScriptedCardSource(CardSource):
    def __init__(self, uids=None, technology="ISO14443A"):
        self._uids = [u for u in str(uids).split(",") if u] if uids is not None else None
        self._count = 0
        self._technology = technology

    def open(self):
        self._open = True

    def close(self):
        self._open = False

    def describe(self):
        return {"connector": "synthetic-card", "technology": self._technology}

    def read_card(self):
        if not getattr(self, '_open', False):
            raise ConnectorError("the connector is not open.")
        if self._uids is None:
            self._count += 1
            return {"uid": bytes.fromhex("04a1b2c3d4e5f6")[:4] + self._count.to_bytes(3, "big"),
                    "technology": self._technology, "data": b""}
        if not self._uids:
            raise ConnectorError("synthetic card reader has no more cards.")
        try:
            uid = bytes.fromhex(self._uids.pop(0))
        except ValueError as exc:
            raise ConnectorError("synthetic card uids must be hex.") from exc
        return {"uid": uid, "technology": self._technology, "data": b""}


class SyntheticSampleSource(SampleSource):
    def __init__(self, modality="ecg", seed="synthetic", capture=0):
        self.modality, self.seed, self.capture = modality, str(seed), int(capture)

    def open(self):
        self._open = True

    def close(self):
        self._open = False

    def describe(self):
        return {"connector": "synthetic-recorder", "modality": self.modality}

    def read_recording(self):
        if not getattr(self, '_open', False):
            raise ConnectorError("the connector is not open.")
        from biometrics.samples import sample_generator
        suffix, writer = sample_generator.CAPTURE_FILES.get(self.modality, (None, None))
        if suffix != ".csv":
            raise ConnectorError(f"synthetic-recorder makes recording modalities only, not {self.modality!r}.")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "r.csv")
            writer(path, self.seed, self.capture)
            with open(path, encoding="utf-8") as handle:
                lines = [l for l in handle.read().splitlines() if l.strip() and not l.startswith("#")]
        columns = lines[0].split(",")
        rows = []
        for line in lines[1:]:
            cells = line.split(",")
            row = []
            for index, cell in enumerate(cells):
                try:
                    row.append(float(cell) if "." in cell or "e" in cell.lower() else int(cell))
                except ValueError:
                    row.append(cell)
            rows.append(row)
        return {"modality": self.modality, "columns": columns, "rows": rows}
