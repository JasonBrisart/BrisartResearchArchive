"""
File: gui/widgets/typing_window.py

Purpose
-------
The window where a person's typing rhythm is learned or recognised (Live View's
"Typing profile..." button). Type anything into its box -- a message, an essay, this
week's notes -- and the window times your keys. In Learn mode the timings build a
profile (biometrics/engine/typing_profile.py); in Identify mode they are compared with
every profile, and the evidence adds up as you type: "collecting...", then "maybe Ana
(71%)", then "probably Ana (96%) after 420 keystrokes". Leave it open while you work
in it and it gets surer.

What it listens to, and what it does not. It sees only the key presses that go to ITS
OWN box while the window has focus; it is not a keyboard hook and cannot see any other
program. The banner at the top says so and shows whether it is recording. The text is
not stored anywhere by the window: what is kept is, per profile, running statistics of
how long keys were held and how long it took to get from one key to the next -- never
the words, never the order of keys -- sealed on the profile like a template, and only
while the keyring is unlocked.

Public interface:
- class TypingWindow(tk.Toplevel) -- TypingWindow(master, identity_source) where
  ``identity_source()`` returns ``(records, master_key, store)`` like Live View's.
- describe(session_status) -> the status line; profile_choices(records) -> [(id, label)].

Communication / relationships
-----------------------------
Depends on (project modules): biometrics.engine.typing_profile (the whole of the logic),
biometrics.engine.enrollment (a new named profile).
Standard library: time. Imported by gui/widgets/live_view.py (the button).
Covered by tests: gui/tests/test_typing_window.py (needs Tk or the stand-in the tests use).

Settings / parameters
---------------------
- TICK_MS = 500 -- how often the status is refreshed; SAVE_KEYS = 300 -- keystrokes between automatic saves in
  Learn mode (and on Pause and on close); the window also keeps the last MAX_TEXT = 20000 characters only
  (the box is trimmed so a long session does not grow without end).
- The modes: Identify (default) and Learn as <profile>; a new profile is named in the box beside the list.

Edge cases
----------
- A key that is already down (the keyboard's auto-repeat) is ignored until it has come up.
- A key released without the window having seen it go down (focus came in mid-press) is ignored.
- Switching mode or profile, pausing or closing ends the current session; what was learned is saved first.
- With the keyring locked nothing can be saved or compared: the window says so and keeps timing, so Learn mode
  still shows the count, and saves when it is unlocked and Pause is pressed.
- A profile whose typing profile is damaged is left out of the list with a note in the status line.

Known limitations
-----------------
- Only the typing done in this window counts. A profile learned from one keyboard or posture may not fit another
  (KI-068), and free-text typing needs hundreds of keystrokes to say anything and thousands to be sure.
- Not run on a real display in development; its logic is tested against a stand-in for Tk and the engine
  against simulated typists.

Examples
--------
Called from Live View; a lab script would use biometrics.engine.typing_profile directly.
"""

import time
import tkinter as tk
from tkinter import ttk

from biometrics.engine import typing_profile

TICK_MS = 500
SAVE_KEYS = 300
MAX_TEXT = 20000
BANNER = ("Recording key timings in this window only. The text is not kept; a profile keeps only statistics of how "
          "long keys are held and how long it takes to get from one key to the next.")


def describe(status: dict) -> str:
    """The sentence under the box for a Session.status()."""
    return status["text"]


def profile_choices(records: list, key) -> tuple:
    """([(identity id, label)], [problem]) for every profile whose typing profile can be read, with a line for each one that cannot."""
    choices, problems = [], []
    for record in records:
        try:
            typing_profile.load(record, key)
        except typing_profile.TypingError as exc:
            problems.append(f"{record.get('label', record['identity_id'])}: {exc}")
            continue
        choices.append((record["identity_id"], record.get("label", record["identity_id"])))
    return sorted(choices, key=lambda c: c[1].lower()), problems


class TypingWindow(tk.Toplevel):
    def __init__(self, master, identity_source):
        super().__init__(master)
        self.title("Typing profile")
        self.identity_source = identity_source
        self._down, self._session, self._docs, self._labels = {}, None, {}, {}
        self._paused, self._unsaved, self._problems, self._locked = True, 0, [], None
        self._mode, self._target = tk.StringVar(value="identify"), tk.StringVar(value="")
        self._new_name = tk.StringVar(value="")
        self._build()
        self._refresh_profiles()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(TICK_MS, self._tick)

    # ------------------------------------------------------------ building
    def _build(self):
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)
        self.banner = ttk.Label(frame, text=BANNER, wraplength=520, justify="left")
        self.banner.pack(fill="x")
        self.recording = ttk.Label(frame, text="Paused -- press Start, then type in the box.", font=("TkDefaultFont", 10, "bold"))
        self.recording.pack(anchor="w", pady=(6, 2))
        row = ttk.Frame(frame)
        row.pack(fill="x", pady=4)
        ttk.Radiobutton(row, text="Identify: whose typing is this?", variable=self._mode, value="identify",
                        command=self._mode_changed).pack(side="left")
        ttk.Radiobutton(row, text="Learn as:", variable=self._mode, value="learn", command=self._mode_changed).pack(side="left", padx=(12, 2))
        self.choice = ttk.Combobox(row, textvariable=self._target, state="readonly", width=24)
        self.choice.pack(side="left")
        self.choice.bind("<<ComboboxSelected>>", lambda _e: self._mode_changed())
        ttk.Label(row, text="or a new profile:").pack(side="left", padx=(8, 2))
        ttk.Entry(row, textvariable=self._new_name, width=16).pack(side="left")
        self.text = tk.Text(frame, height=12, width=70, wrap="word")
        self.text.pack(fill="both", expand=True, pady=6)
        self.text.bind("<KeyPress>", self._on_press)
        self.text.bind("<KeyRelease>", self._on_release)
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x")
        self.start = ttk.Button(buttons, text="Start", command=self.toggle)
        self.start.pack(side="left")
        ttk.Button(buttons, text="Clear text", command=self.clear).pack(side="left", padx=6)
        ttk.Button(buttons, text="Close", command=self.close).pack(side="right")
        self.status = ttk.Label(frame, text="", wraplength=520, justify="left")
        self.status.pack(anchor="w", pady=(6, 0))
        self.detail = ttk.Label(frame, text="", wraplength=520, justify="left")
        self.detail.pack(anchor="w")

    # ------------------------------------------------------------ profiles and sessions
    def _refresh_profiles(self):
        """Read every profile's typing statistics (the keyring must be unlocked) and list them."""
        try:
            records, key, _store = self.identity_source()
        except Exception as exc:                                  # noqa: BLE001 - shown in the window
            self._locked, self._docs, self._labels = str(exc), {}, {}
            self.choice.configure(values=[])
            return
        self._locked = None
        choices, self._problems = profile_choices(records, key)
        self._labels = {i: label for i, label in choices}
        self._docs = {i: typing_profile.load(r, key) for r in records for i in [r["identity_id"]] if i in self._labels}
        self.choice.configure(values=[label for _i, label in choices])

    def _target_id(self):
        """The identity id to learn into: the new name if one is typed (a profile is made for it), else the chosen one."""
        name = self._new_name.get().strip()
        if name:
            return None, name
        label = self._target.get()
        for identity_id, known in self._labels.items():
            if known == label:
                return identity_id, label
        return None, None

    def _start_session(self):
        self._refresh_profiles()
        if self._mode.get() == "learn":
            identity_id, name = self._target_id()
            if name is None:
                self.status.configure(text="Choose a profile to learn as, or type a name for a new one.")
                return False
            if identity_id is None:
                identity_id = "typing-" + "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-")
                self._labels[identity_id] = name
                self._docs.setdefault(identity_id, typing_profile.new_doc())
            self._session = typing_profile.Session(self._docs, "learn", identity_id)
        else:
            self._session = typing_profile.Session(self._docs, "identify")
        self._unsaved = 0
        return True

    def _mode_changed(self):
        self._save()
        self._session = None
        if not self._paused:
            self._paused = True
            self._show_recording()

    def toggle(self):
        """Start or pause. Pausing saves what was learned."""
        if self._paused:
            if not self._start_session():
                return
            self._paused = False
            self.text.focus_set()
        else:
            self._paused = True
            self._save()
        self._show_recording()

    def _show_recording(self):
        self.recording.configure(text="Paused -- press Start, then type in the box." if self._paused
                                 else "RECORDING key timings from this box.")
        self.start.configure(text="Start" if self._paused else "Pause")

    def clear(self):
        self.text.delete("1.0", "end")

    # ------------------------------------------------------------ the keys
    def _on_press(self, event):
        if self._paused or self._session is None:
            return
        key = event.keysym
        if key in self._down:
            return                                                 # auto-repeat: the key has not come up yet
        self._down[key] = time.perf_counter() * 1000.0

    def _on_release(self, event):
        down = self._down.pop(event.keysym, None)
        if down is None or self._paused or self._session is None:
            return
        try:
            self._session.feed(event.keysym, down, time.perf_counter() * 1000.0)
        except typing_profile.TypingError:
            return
        self._unsaved += 1
        if self._session.mode == "learn" and self._unsaved >= SAVE_KEYS:
            self._save()
        if int(self.text.index("end-1c").split(".")[0]) > 400 or len(self.text.get("1.0", "end")) > MAX_TEXT:
            self.text.delete("1.0", "end-2000c")                   # keep the box from growing without end

    def _save(self):
        """Seal what was learned onto its profile (Learn mode; the keyring must be unlocked)."""
        session = self._session
        if session is None or session.mode != "learn" or not self._unsaved:
            return
        session.flush()                                           # the keys not yet a whole batch count too
        try:
            records, key, store = self.identity_source()
            identity_id = session.target
            record = next((r for r in records if r["identity_id"] == identity_id), None)
            if record is None:
                from biometrics.engine import enrollment
                record = enrollment.create_identity(identity_id, self._labels.get(identity_id, identity_id), key)
            record = typing_profile.save(record, session.docs[identity_id], key)
            store.save(record)
            self._unsaved = 0
            self._docs[identity_id] = session.docs[identity_id]
        except Exception as exc:                                  # noqa: BLE001 - shown in the window
            self.detail.configure(text=f"Not saved: {exc}. Unlock the keyring and press Pause again.")

    # ------------------------------------------------------------ showing
    def _tick(self):
        try:
            self._show()
        finally:
            self.after(TICK_MS, self._tick)

    def _show(self):
        session = self._session
        if session is None:
            self.status.configure(text="Not started." if not self._locked else f"Keyring locked: {self._locked}")
            return
        status = session.status()
        named = status["text"]
        for identity_id, label in self._labels.items():
            named = named.replace(identity_id, label)
        self.status.configure(text=describe(dict(status, text=named)))
        lines = []
        for identity_id, share in sorted(status["posterior"].items(), key=lambda item: -item[1])[:4]:
            lines.append(f"{self._labels.get(identity_id, identity_id)}: {share * 100:.0f}%")
        if self._problems:
            lines.append("left out: " + "; ".join(self._problems))
        self.detail.configure(text="   ".join(lines))

    def close(self):
        self._paused = True
        self._save()
        self.destroy()
