"""
File: gui/widgets/capture_dialog.py

Purpose
-------
The Capture Biometric window: pick any of the biometrics, read how it is
captured, and capture it. The list uses the same Show / Area / Sort /
Search bar as Live View. Choosing a biometric shows its plan
(biometrics/capture/plans.py): what the person does, the device, and the
connector Identity Tools will drive, in an editable Connector box
(``openbci-cyton port=COM5 seconds=60``). Capture runs the plan
(biometrics/capture/acquire.py) on a background thread and saves the file
only if the biometric's reader and the quality checks accept it.

Mouse movement, signature and typing rhythm are recorded in the window
itself (biometrics/capture/behaviour_recorder.py): a pad shows targets to
click or a box to sign in, or a phrase to type. DNA profiles are imported
from the analyser's export and checked by the reader.

Public interface:
- class CaptureDialog(tk.Toplevel) -- CaptureDialog(parent, folder=None,
  on_saved=None); ``on_saved(path, modality)`` is called after each saved
  capture.

Communication / relationships
-----------------------------
Depends on: biometrics.capture (plans, acquire, behaviour_recorder),
biometrics.engine.catalogue, gui.widgets.catalogue_filter,
gui.core.busy (run_in_background), gui.core.constants (APP_TITLE),
hardware.connectors.loader. Standard library: os, shutil, tkinter.
Imported by: gui/tabs/tab_hardware.py (Capture Biometric...).
Covered by tests: gui/tests/test_capture_dialog.py (skips without a display).

Settings / parameters
---------------------
- PAD_SIZE = (520, 300) -- the recording pad for mouse and signature.
- TARGET_RADIUS = 14 pixels.

Edge cases
----------
- A Connector box that names no connector, or holds an argument that is not
  key=value, is refused before anything is opened.
- A capture that fails leaves no file; the reason is shown.
- The output name defaults to <biometric>-<n> in the chosen folder and is
  never overwritten: an existing name gets the next number.

Known limitations
-----------------
- The busy window blocks the dialog while a device records; long recordings
  (EEG for 60 s) cannot be watched live here.
- Not run on a display in development; laid out and wired against a
  stand-in tkinter.

Examples
--------
::

    CaptureDialog(root, folder="C:/lab/captures", on_saved=lambda p, m: print(m, p))
"""

import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from biometrics.capture import acquire, behaviour_recorder, plans
from biometrics.engine import catalogue
from gui.core.busy import run_in_background
from gui.core.constants import APP_TITLE
from gui.widgets.catalogue_filter import CatalogueFilter, row_label

PAD_SIZE = (520, 300)
TARGET_RADIUS = 14


def next_free(folder: str, modality: str, suffix: str) -> str:
    n = 1
    while True:
        path = os.path.join(folder, f"{modality}-{n}{suffix}")
        if not os.path.exists(path):
            return path
        n += 1


class CaptureDialog(tk.Toplevel):
    def __init__(self, parent, folder=None, on_saved=None):
        super().__init__(parent)
        self.title("Capture Biometric")
        self.transient(parent)
        self._on_saved = on_saved or (lambda path, modality: None)
        self._folder = tk.StringVar(value=folder or os.path.expanduser("~"))
        self._connector = tk.StringVar()
        self._status = tk.StringVar(value="Choose a biometric.")
        self._shown, self._modality, self._recorder, self._target = [], None, None, 0
        body = ttk.Frame(self, padding=10)
        body.pack(fill="both", expand=True)
        self._filter = CatalogueFilter(body, on_change=self._fill_list)
        self._filter.grid(row=0, column=0, columnspan=2, sticky="w")
        self._list = tk.Listbox(body, height=18, width=32, exportselection=False)
        self._list.grid(row=1, column=0, sticky="ns", pady=6)
        self._list.bind("<<ListboxSelect>>", lambda _e: self._choose())
        right = ttk.Frame(body)
        right.grid(row=1, column=1, sticky="nsew", padx=(10, 0), pady=6)
        body.columnconfigure(1, weight=1)
        self._how = tk.Text(right, height=9, width=70, wrap="word", state="disabled")
        self._how.pack(fill="x")
        row = ttk.Frame(right)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="Connector").pack(side="left")
        ttk.Entry(row, textvariable=self._connector, width=60).pack(side="left", fill="x", expand=True, padx=4)
        row = ttk.Frame(right)
        row.pack(fill="x", pady=(4, 0))
        ttk.Label(row, text="Save in").pack(side="left")
        ttk.Entry(row, textvariable=self._folder, width=50).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(row, text="Browse...", command=self._browse).pack(side="left")
        self._start = ttk.Button(right, text="Capture", command=self._capture, state="disabled")
        self._start.pack(anchor="w", pady=6)
        self._pad = tk.Canvas(right, width=PAD_SIZE[0], height=PAD_SIZE[1], background="#f4f4f4",
                              highlightthickness=1)
        self._typing = ttk.Entry(right, width=40)
        self._done = ttk.Button(right, text="Done", command=self._finish)
        ttk.Label(body, textvariable=self._status, wraplength=760).grid(row=2, column=0, columnspan=2, sticky="w")
        self._fill_list()

    # ------------------------------------------------------------ list
    def _fill_list(self):
        self._shown = self._filter.ids()
        self._list.delete(0, "end")
        for modality in self._shown:
            self._list.insert("end", row_label(modality))

    def _choose(self):
        picked = self._list.curselection()
        if not picked:
            return
        self._stop_recorder()
        self._modality = self._shown[picked[0]]
        self._connector.set(plans.connector_text(self._modality))
        self._how.configure(state="normal")
        self._how.delete("1.0", "end")
        self._how.insert("1.0", "\n".join(plans.how(self._modality)))
        self._how.configure(state="disabled")
        method = plans.plan(self._modality).method
        self._start.configure(state="normal", text={"on_screen": "Start Recording", "import": "Import File..."}
                              .get(method, "Capture"))
        self._status.set(f"{catalogue.label(self._modality)}: follow the steps, then press "
                         f"{self._start.cget('text')}.")

    def _browse(self):
        folder = filedialog.askdirectory(parent=self, initialdir=self._folder.get())
        if folder:
            self._folder.set(folder)

    def _output(self) -> str:
        folder = self._folder.get()
        os.makedirs(folder, exist_ok=True)
        return next_free(folder, self._modality, plans.plan(self._modality).suffix)

    def _saved(self, path):
        self._status.set(f"Saved {os.path.basename(path)} -- accepted by the {catalogue.label(self._modality)} "
                         "reader.")
        self._on_saved(path, self._modality)

    # ------------------------------------------------------------ capture
    def _capture(self):
        if self._modality is None:
            return
        method = plans.plan(self._modality).method
        if method == "on_screen":
            self._record_on_screen()
        elif method == "import":
            self._import()
        else:
            self._from_device()

    def _from_device(self):
        from hardware.connectors import loader
        parts = self._connector.get().split()
        if not parts or any("=" not in p for p in parts[1:]):
            messagebox.showerror(APP_TITLE, "The Connector box needs a connector name followed by key=value "
                                            "settings.", parent=self)
            return
        modality, output = self._modality, self._output()
        kind = "frame" if plans.plan(modality).method in ("picture", "clip") else "samples"

        def work():
            connector = loader.load(parts[0], loader.parse_args(parts[1:]), kind=kind)
            return acquire.acquire(modality, connector, output)

        def done(summary):
            self._saved(summary["path"])
            self._status.set(self._status.get() + f" ({summary['detail']})")

        def failed(exc):
            self._status.set(f"Not saved: {exc}")
            messagebox.showerror(APP_TITLE, str(exc), parent=self)

        run_in_background(self, work, done, failed,
                          message=f"Capturing {catalogue.label(modality)} -- follow the steps shown...")

    def _import(self):
        source = filedialog.askopenfilename(parent=self, title="Import the instrument's file",
                                            filetypes=[("CSV", "*.csv"), ("All files", "*.*")])
        if not source:
            return
        from biometrics.engine import modalities
        output = self._output()
        shutil.copyfile(source, output)
        try:
            modalities.extract_from_path(self._modality, output)
        except (OSError, ValueError) as exc:
            os.remove(output)
            self._status.set(f"Not imported: {exc}")
            messagebox.showerror(APP_TITLE, str(exc), parent=self)
            return
        self._saved(output)

    # ------------------------------------------------------------ on-screen recording
    def _stop_recorder(self):
        self._recorder = None
        self._pad.pack_forget()
        self._typing.pack_forget()
        self._done.pack_forget()
        for sequence in ("<Motion>", "<ButtonPress-1>", "<ButtonRelease-1>", "<B1-Motion>"):
            self._pad.unbind(sequence)

    def _record_on_screen(self):
        self._stop_recorder()
        if self._modality == "keystroke":
            self._recorder = behaviour_recorder.KeystrokeRecorder()
            self._typing.delete(0, "end")
            self._typing.pack(anchor="w")
            self._typing.bind("<KeyPress>", self._key_down)
            self._typing.bind("<KeyRelease>", self._key_up)
            self._typing.bind("<Return>", lambda _e: self._finish())
            self._typing.focus_set()
            self._status.set(f"Type: {behaviour_recorder.PHRASE}  -- then press Enter.")
            return
        self._recorder = behaviour_recorder.PointerRecorder(self._modality)
        self._pad.delete("all")
        self._pad.pack(anchor="w")
        self._pad.bind("<Motion>", lambda e: self._recorder.move(e.time, e.x, e.y))
        self._pad.bind("<B1-Motion>", lambda e: self._pen(e))
        self._pad.bind("<ButtonPress-1>", self._press)
        self._pad.bind("<ButtonRelease-1>", self._release)
        if self._modality == "signature":
            self._pad.create_text(10, 10, anchor="nw", text="Sign here, then press Done.")
            self._done.pack(anchor="w", pady=(4, 0))
        else:
            self._target = 0
            self._draw_target()
        self._status.set("Recording...")

    def _pen(self, event):
        self._recorder.move(event.time, event.x, event.y)
        if self._modality == "signature" and getattr(self, "_last", None):
            self._pad.create_line(*self._last, event.x, event.y, width=2)
        self._last = (event.x, event.y)

    def _press(self, event):
        self._last = (event.x, event.y)
        self._recorder.press(event.time, event.x, event.y)

    def _release(self, event):
        self._recorder.release(event.time, event.x, event.y)
        self._last = None
        if self._modality == "mouse_dynamics":
            x, y = self._target_centre()
            if (event.x - x) ** 2 + (event.y - y) ** 2 <= (TARGET_RADIUS * 1.5) ** 2:
                self._target += 1
                if self._target >= len(behaviour_recorder.TARGETS):
                    self._finish()
                else:
                    self._draw_target()

    def _target_centre(self):
        fx, fy = behaviour_recorder.TARGETS[self._target]
        return fx * PAD_SIZE[0], fy * PAD_SIZE[1]

    def _draw_target(self):
        self._pad.delete("target")
        x, y = self._target_centre()
        self._pad.create_oval(x - TARGET_RADIUS, y - TARGET_RADIUS, x + TARGET_RADIUS, y + TARGET_RADIUS,
                              fill="#3a7bd5", outline="", tags="target")
        self._status.set(f"Click target {self._target + 1} of {len(behaviour_recorder.TARGETS)}.")

    def _key_down(self, event):
        self._recorder.down(event.time, behaviour_recorder.key_name(event.keysym, event.char))

    def _key_up(self, event):
        self._recorder.up(event.time, behaviour_recorder.key_name(event.keysym, event.char))

    def _finish(self):
        recorder, self._recorder = self._recorder, None
        if recorder is None:
            return
        if isinstance(recorder, behaviour_recorder.KeystrokeRecorder) and \
                recorder.text().strip() != behaviour_recorder.PHRASE:
            self._status.set("The typed text did not match the phrase; press Start Recording to try again.")
            self._stop_recorder()
            return
        try:
            path = recorder.save(self._output())
        except behaviour_recorder.RecordingError as exc:
            self._status.set(f"Not saved: {exc}")
            self._stop_recorder()
            return
        self._stop_recorder()
        self._saved(str(path))
