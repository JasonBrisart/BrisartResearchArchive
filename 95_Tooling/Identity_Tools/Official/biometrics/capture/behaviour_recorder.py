"""
Brisart Research Archive -- Identity Tools: record mouse, pen and typing on this computer.

Purpose
-------
The capture code for the biometrics Identity Tools records itself rather
than through a device connector: mouse movement, a signature drawn with a
pen or mouse, and typing rhythm. A window (gui/widgets/record_dialog.py)
passes its pointer and key events here with their times; these recorders
turn them into the CSV rows the readers use and save the file.

Public interface:
- class RecordingError(ValueError) -- too little was recorded.
- class PointerRecorder(modality) -- ``mouse_dynamics`` (t_ms,x,y,buttons)
  or ``signature`` (t_ms,x,y,pressure: 1 while the button is held, 0 when
  lifted). ``move(t_ms, x, y)``, ``press(t_ms, x, y)``, ``release(t_ms, x,
  y)``, ``rows()``, ``save(path)``.
- class KeystrokeRecorder() -- ``down(t_ms, key)``, ``up(t_ms, key)``,
  ``rows()`` (key,down_ms,up_ms in key-down order), ``text()``, ``save(path)``.
- TARGETS -- where the mouse_dynamics targets appear, as fractions of the
  window; PHRASE -- the typing phrase.
- key_name(keysym, char) -- the key name the keystroke reader stores.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.modalities (the reader checks each save).
Standard library: pathlib.
Imported by: gui/widgets/record_dialog.py.
Covered by tests: biometrics/tests/test_behaviour_recorder.py.

Settings / parameters
---------------------
- MIN_POINTS = 20 pointer events; MIN_KEYS = 8 key presses.
- MIN_STEP_MS = 5 -- pointer events closer together than this are merged
  (some systems report the same position many times a millisecond).

Edge cases
----------
- Times must rise; an event earlier than the last one is ignored.
- A key released without being pressed (focus came in mid-press) is
  ignored; a key still held when saving is dropped.
- save() runs the modality's reader on the file and deletes it if refused.

Known limitations
-----------------
- Tk reports no pen pressure, so a signature records pen-down as 1, not
  the real pressure; a pen tablet's own recording carries pressure.
- Touchscreen swipes need pressure and contact size, which a desktop
  window does not receive; touch_dynamics comes from the device's logger.

Examples
--------
::

    rec = PointerRecorder("signature")
    rec.press(0, 10, 10); rec.move(12, 14, 12); rec.release(30, 20, 15)
    rec.save("alice_signature.csv")
"""

from pathlib import Path

from biometrics.engine import modalities

MIN_POINTS = 20
MIN_KEYS = 8
MIN_STEP_MS = 5
PHRASE = "brisart identity 2027"
TARGETS = ((0.15, 0.2), (0.8, 0.25), (0.5, 0.8), (0.2, 0.7), (0.85, 0.75), (0.5, 0.15), (0.1, 0.45),
           (0.9, 0.5), (0.35, 0.4), (0.65, 0.6))


class RecordingError(ValueError):
    """Too little was recorded, or the reader refused it."""


def _save(path, header, rows, modality):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + "\n" + "".join(",".join(str(v) for v in r) + "\n" for r in rows), encoding="utf-8")
    try:
        modalities.extract_from_path(modality, path)
    except (OSError, ValueError) as exc:
        path.unlink()
        raise RecordingError(f"the {modality} reader refused the recording: {exc}") from exc
    return path


class PointerRecorder:
    def __init__(self, modality: str = "mouse_dynamics"):
        if modality not in ("mouse_dynamics", "signature"):
            raise ValueError("PointerRecorder records mouse_dynamics or signature.")
        self.modality = modality
        self._rows, self._down = [], False

    def _add(self, t_ms, x, y):
        t_ms = int(t_ms)
        if self._rows and t_ms < self._rows[-1][0]:
            return
        if self.modality == "signature" and not self._down and not (self._rows and self._rows[-1][3]):
            return                         # a signature keeps only pen-down strokes and the lift that ends each
        value = (1 if self._down else 0)
        row = [t_ms, round(float(x), 1), round(float(y), 1), value]
        if self._rows and t_ms - self._rows[-1][0] < MIN_STEP_MS and self._rows[-1][3] == value:
            self._rows[-1] = row
        else:
            self._rows.append(row)

    def move(self, t_ms, x, y):
        self._add(t_ms, x, y)

    def press(self, t_ms, x, y):
        self._down = True
        self._add(t_ms, x, y)

    def release(self, t_ms, x, y):
        self._down = False
        if self._rows and int(t_ms) - self._rows[-1][0] < MIN_STEP_MS:
            t_ms = self._rows[-1][0] + MIN_STEP_MS
        self._add(t_ms, x, y)

    def rows(self) -> list:
        return [list(r) for r in self._rows]

    def save(self, path):
        if len(self._rows) < MIN_POINTS:
            raise RecordingError(f"only {len(self._rows)} pointer points were recorded; at least {MIN_POINTS} "
                                 "are needed.")
        header = "t_ms,x,y,buttons" if self.modality == "mouse_dynamics" else "t_ms,x,y,pressure"
        start = self._rows[0][0]
        return _save(path, header, [[r[0] - start] + r[1:] for r in self._rows], self.modality)


def key_name(keysym: str, char: str) -> str:
    """One printable character as itself (a comma as ``comma``), anything else by its lower-case key name."""
    if char and len(char) == 1 and char.isprintable() and not char.isspace():
        return "comma" if char == "," else char
    return (keysym or "unknown").lower()


class KeystrokeRecorder:
    def __init__(self):
        self._held, self._done = {}, []

    def down(self, t_ms, key):
        if key not in self._held:                # auto-repeat sends more downs while held
            self._held[key] = int(t_ms)

    def up(self, t_ms, key):
        started = self._held.pop(key, None)
        if started is not None and int(t_ms) >= started:
            self._done.append((key, started, int(t_ms)))

    def rows(self) -> list:
        ordered = sorted(self._done, key=lambda r: r[1])
        if not ordered:
            return []
        start = ordered[0][1]
        return [[k, d - start, u - start] for k, d, u in ordered]

    def text(self) -> str:
        return "".join(" " if k == "space" else k for k, _d, _u in sorted(self._done, key=lambda r: r[1])
                       if len(k) == 1 or k == "space")

    def save(self, path):
        rows = self.rows()
        if len(rows) < MIN_KEYS:
            raise RecordingError(f"only {len(rows)} key presses were recorded; at least {MIN_KEYS} are needed.")
        return _save(path, "key,down_ms,up_ms", rows, "keystroke")
