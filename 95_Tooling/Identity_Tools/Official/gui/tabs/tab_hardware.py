"""
File: gui/tabs/tab_hardware.py

Purpose
-------
The Hardware tab, the desktop face of the Brisart Auto Detector: find
devices, connect to them and read from them without typing addresses.
Nothing is scanned until Scan for Devices is pressed. A scan lists this
computer's cameras, Brisart Stream devices whose bridge is running (and,
with Include network, those answering on the local network) and serial
ports. Every button calls hardware/connectors/auto_detector.py, the same
steps the command line uses.

Public interface:
- class HardwareTab(ttk.Frame) -- Scan for Devices, Connect, Disconnect,
  Connect by Address..., Forget Device, one read button whose label
  follows the selected device (Read Scan, Read Card, Record...; cameras
  have Live View instead of a still capture), Capture Biometric... (any
  biometric, captured the way its plan says: gui/widgets/capture_dialog.py),
  Connect All, and Live View for a connected camera (gui/widgets/live_view.py:
  the picture, a face guide box and every enrolled identity's match).
  ``identity_source`` (from the Biometrics tab) supplies enrolled records,
  the unlocked key and the identity store to Live View; ``vault_unlocked``
  (from the Vault tab) lets Live View save profiles only while a vault is
  open. "Include network" adds network devices to a scan; "Connect
  automatically" connects each device a scan finds.

Communication / relationships
-----------------------------
Depends on (project modules):
- gui.core.constants (gui/core/constants.py)
- gui.core.busy (gui/core/busy.py)
- gui.core.preferences (gui/core/preferences.py)
- gui.widgets.dialogs (gui/widgets/dialogs.py)
- gui.widgets.live_view (gui/widgets/live_view.py)
- gui.widgets.capture_dialog (gui/widgets/capture_dialog.py)
- hardware.connectors.auto_detector (hardware/connectors/auto_detector.py)
Standard library: os, tkinter.
Imported by:
- app.py
Covered by tests: gui/tests/test_tab_hardware.py (skips without a display).

Settings / parameters
---------------------
- STATUS -- "found", "connected", "failed", "lost" as shown in the Status
  column; "lost" is a connected device a later scan no longer found.
- Remembered between runs (gui/core/preferences.py): Include network,
  Connect automatically, devices added by address, the last save folder,
  and the last camera connected (used by the Enroll/Verify Camera button).

Edge cases
----------
- "Connect" runs the connector checks (three reads) on a background thread;
  a device that fails is marked failed, the report is shown, and a camera
  is closed again.
- A connected device that disappears from a scan is marked lost and its
  read button is disabled; an unconnected one is removed. Devices added by
  address stay until Forget Device.
- Buttons that start work are ignored while other work is running.
- Closing the tab (or the program) closes every camera it opened.

Known limitations
-----------------
- One read per click; continuous preview is not shown.
- A camera stays in use (its light on) while connected; Disconnect frees it.

Examples
--------
::

    notebook.add(HardwareTab(notebook), text="Hardware")
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from gui.core.constants import APP_TITLE
from gui.core.busy import run_in_background
from gui.core import preferences
from gui.widgets.dialogs import TextPromptDialog, TextViewDialog
from hardware.connectors import auto_detector

STATUS = ("found", "connected", "failed", "lost")
_SAVE_TYPES = {
    "frame": (".pgm", [("PGM image", "*.pgm"), ("All files", "*.*")]),
    "samples": (".csv", [("Recording", "*.csv"), ("All files", "*.*")]),
    "card": (".json", [("JSON", "*.json"), ("All files", "*.*")]),
    "line": (".json", [("JSON", "*.json"), ("All files", "*.*")]),
}



def device_limit_from(text) -> int:
    """The device limit typed in the box: a whole number clamped to
    1..MAX_DEVICE_LIMIT; anything else gives the default, 100."""
    try:
        value = int(str(text).strip())
    except ValueError:
        return 100
    return max(1, min(preferences.MAX_DEVICE_LIMIT, value))


class HardwareTab(ttk.Frame):
    """Find, connect to and read from hardware through Brisart Streams."""

    def __init__(self, master, identity_source=None, main_store=None, vault_unlocked=None):
        super().__init__(master, padding=12)
        self.identity_source = identity_source
        self.main_store = main_store
        from hardware.cameras import system_cameras
        saved = preferences.load()
        try:                                                # cameras open in the remembered mode
            system_cameras.set_mode(saved["camera_width"], saved["camera_height"], saved["camera_fps"])
        except system_cameras.CameraError:
            pass
        self.vault_unlocked = vault_unlocked or (lambda: False)
        self.devices = {}          # source -> row dict
        self.status = {}           # source -> one of STATUS
        self._working = False
        self._prefs = preferences.load()
        self._build_widgets()
        for entry in self._prefs["address_devices"]:
            self.devices[entry["source"]] = dict(entry, vendor="", model="", via="address")
        self._refresh_tree()
        self.bind("<Destroy>", self._on_destroy, add="+")

    # ------------------------------------------------------------ layout
    def _build_widgets(self):
        ttk.Label(self, text="Brisart Auto Detector -- cameras, scanners, readers and instruments on this "
                             "computer (and the network when included)").pack(anchor="w", pady=(0, 6))
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Scan for Devices", command=self.scan).pack(side="left")
        ttk.Button(top, text="Connect", command=self.connect).pack(side="left", padx=4)
        ttk.Button(top, text="Connect All", command=self.connect_all).pack(side="left", padx=4)
        ttk.Button(top, text="Disconnect", command=self.disconnect).pack(side="left", padx=4)
        self.read_button = ttk.Button(top, text="Read", command=self.read, state="disabled")
        self.read_button.pack(side="left", padx=4)
        self.live_button = ttk.Button(top, text="Live View", command=self.live_view, state="disabled")
        self.live_button.pack(side="left", padx=4)
        ttk.Button(top, text="Forget Device", command=self.forget).pack(side="right")
        ttk.Button(top, text="Capture Biometric...", command=self.capture_biometric).pack(side="right", padx=4)
        ttk.Button(top, text="Connect by Address...", command=self.connect_by_address).pack(side="right", padx=4)

        options = ttk.Frame(self)
        options.pack(fill="x", pady=(0, 8))
        self.include_network = tk.BooleanVar(value=self._prefs["include_network"])
        self.auto_connect = tk.BooleanVar(value=self._prefs["connect_automatically"])
        ttk.Checkbutton(options, text="Include network", variable=self.include_network,
                        command=self._remember_options).pack(side="left")
        ttk.Checkbutton(options, text="Connect automatically", variable=self.auto_connect,
                        command=self._remember_options).pack(side="left", padx=8)
        ttk.Label(options, text="Device limit").pack(side="left", padx=(16, 4))
        limit = self._prefs["device_limit"]
        self.limit_text = tk.StringVar(value=str(limit or 100))
        self.unlimited = tk.BooleanVar(value=limit == 0)
        self.limit_box = ttk.Spinbox(options, from_=1, to=preferences.MAX_DEVICE_LIMIT, width=6,
                                     textvariable=self.limit_text, command=self._remember_limit)
        self.limit_box.pack(side="left")
        self.limit_box.bind("<FocusOut>", lambda _e: self._remember_limit())
        self.limit_box.bind("<Return>", lambda _e: self._remember_limit())
        ttk.Checkbutton(options, text="Unlimited", variable=self.unlimited,
                        command=self._remember_limit).pack(side="left", padx=4)
        self._remember_limit()

        columns = ("name", "kind", "product", "where", "status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=8, selectmode="extended")
        for col, width in zip(columns, (200, 70, 190, 230, 80)):
            self.tree.heading(col, text=col.title())
            self.tree.column(col, width=width)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda _e: self._update_read_button())

        ttk.Label(self, text="Activity:").pack(anchor="w", pady=(8, 0))
        self.log = scrolledtext.ScrolledText(self, height=7, state="disabled")
        self.log.pack(fill="both")

    # ------------------------------------------------------------ helpers
    def _note(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _selected(self):
        chosen = self.tree.selection()
        return self.devices.get(chosen[0]) if chosen else None

    def _refresh_tree(self):
        keep = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for source, row in sorted(self.devices.items(), key=lambda kv: kv[1]["name"].lower()):
            product = " ".join(p for p in (row.get("vendor", ""), row.get("model", "")) if p)
            self.tree.insert("", "end", iid=source, values=(row["name"], row["kind"], product, source,
                                                            self.status.get(source, "found")))
        if keep and keep[0] in self.devices:
            self.tree.selection_set(keep[0])
        self._update_read_button()

    def _update_read_button(self):
        row = self._selected()
        live = row is not None and row["kind"] == "frame" and self.status.get(row["source"]) == "connected"
        self.live_button.configure(state="normal" if live else "disabled")
        if row is not None and row["kind"] == "frame":
            self.read_button.pack_forget()                  # cameras: Live View only, no still capture
            return
        if not self.read_button.winfo_ismapped():
            self.read_button.pack(side="left", padx=4, before=self.live_button)
        if row is None or self.status.get(row["source"]) != "connected":
            self.read_button.configure(text="Read", state="disabled")
            return
        label = auto_detector.ACTIONS[row["kind"]]
        self.read_button.configure(text=label + ("..." if row["kind"] == "samples" else ""),
                                   state="normal")

    def _remember_options(self):
        self._prefs = preferences.update(include_network=self.include_network.get(),
                                         connect_automatically=self.auto_connect.get())

    def _remember_limit(self):
        """Keep the device limit: the number typed (clamped to 1..9999), or
        0 when Unlimited is ticked; the number box is greyed out then."""
        self.limit_box.configure(state="disabled" if self.unlimited.get() else "normal")
        value = 0 if self.unlimited.get() else device_limit_from(self.limit_text.get())
        if value:
            self.limit_text.set(str(value))
        self._prefs = preferences.update(device_limit=value)

    def _connected_count(self) -> int:
        return sum(1 for status in self.status.values() if status == "connected")

    def _room_left(self) -> bool:
        limit = self._prefs["device_limit"]
        return limit == 0 or self._connected_count() < limit

    def _remember_addresses(self):
        entries = [{"source": s, "kind": r["kind"], "name": r["name"]}
                   for s, r in self.devices.items() if r.get("via") == "address"]
        self._prefs = preferences.update(address_devices=entries)

    def _on_destroy(self, event):
        if event.widget is self:
            for source in list(self.devices):
                auto_detector.release(source)

    def _run(self, work, on_success, message):
        if self._working:
            return
        self._working = True

        def done(value):
            self._working = False
            on_success(value)

        def failed(exc):
            self._working = False
            self._release_unconnected()
            self._note(f"error: {exc}")
            messagebox.showerror(APP_TITLE, str(exc), parent=self)

        run_in_background(self, work, done, failed, message=message)

    def _release_unconnected(self):
        for source in self.devices:
            if self.status.get(source) != "connected":
                auto_detector.release(source)

    # ------------------------------------------------------------ actions
    def scan(self):
        network = self.include_network.get()

        def work():
            return auto_detector.find(network=network), list(auto_detector.last_notes)

        def on_success(result):
            rows, notes = result
            found = {row["source"]: row for row in rows}
            for source in list(self.devices):
                if source in found or self.devices[source].get("via") == "address":
                    continue
                if self.status.get(source) == "connected":
                    self.status[source] = "lost"           # keep the row so the user sees what went away
                    self._note(f"{self.devices[source]['name']}: no longer found.")
                else:
                    self.devices.pop(source)
                    self.status.pop(source, None)
            new = [s for s in found if s not in self.devices]
            for source, row in found.items():
                if self.status.get(source) == "lost":
                    self.status[source] = "connected"      # it came back
                self.devices[source] = row
            self._refresh_tree()
            self._note(f"scan: {len(found)} device(s) found" + (f", {len(new)} new" if new else "") + ".")
            for note in notes:
                self._note(note)
            if self.auto_connect.get():
                pending = [s for s in found if self.status.get(s, "found") == "found"]
                if pending:
                    self.after(0, lambda: self._connect_queue(pending))

        self._run(work, on_success, "Scanning for devices...")

    def _connect_queue(self, sources):
        """Connect each found device in turn (Connect automatically)."""
        if not sources:
            return
        first, rest = sources[0], sources[1:]
        if self.status.get(first) == "connected":
            self._connect_queue(rest)
            return
        if not self._room_left():
            self._note(f"device limit reached ({self._prefs['device_limit']} connected); "
                       f"{len(sources)} not connected -- raise the limit or tick Unlimited.")
            return
        self._connect_source(first, then=lambda: self._connect_queue(rest))

    def connect(self):
        """Connect every selected device (Ctrl- or Shift-click selects several), up to the device limit."""
        chosen = [s for s in self.tree.selection() if s in self.devices]
        if not chosen:
            messagebox.showinfo(APP_TITLE, "Select a device first (Scan for Devices finds them).", parent=self)
            return
        self._connect_queue(chosen)

    def connect_all(self):
        """Connect every device found, up to the device limit."""
        self._connect_queue(sorted(self.devices, key=lambda s: self.devices[s]["name"].lower()))

    def _connect_source(self, source, then=None):
        row = self.devices[source]

        def work():
            return auto_detector.check(source, row["kind"])

        def on_success(report):
            self.status[source] = "connected" if report["passed"] else "failed"
            if not report["passed"]:
                auto_detector.release(source)
            elif source.startswith("camera:"):
                self._prefs = preferences.update(camera_source=source)
            self._refresh_tree()
            self._note(f"{row['name']}: {'connected' if report['passed'] else 'checks failed'}.")
            if not report["passed"]:
                from hardware.connectors import conformance
                TextViewDialog(self, f"{row['name']} -- connection checks",
                               "\n".join(conformance.report_lines(report)))
            if then is not None:
                then()

        self._run(work, on_success, f"Connecting to {row['name']}...")

    def disconnect(self):
        for source in self.tree.selection():
            row = self.devices.get(source)
            if row is not None and self.status.get(source) == "connected":
                self.status[source] = "found"
                auto_detector.release(source)
                self._note(f"{row['name']}: disconnected.")
        self._refresh_tree()

    def connect_by_address(self):
        dialog = TextPromptDialog(self, "Connect by Address", [
            ("source", "Address (tcp://HOST:PORT, listen://127.0.0.1:PORT or a file)", False),
            ("kind", "Kind (frame, line, card or samples)", False),
            ("name", "Name", False),
        ])
        values = dialog.result
        if not values:
            return
        kind = values.get("kind", "").strip().lower()
        source = values.get("source", "").strip()
        if kind not in auto_detector.ACTIONS or not source:
            messagebox.showerror(APP_TITLE, "Give an address and a kind of frame, line, card or samples.",
                                 parent=self)
            return
        self.devices[source] = {"name": values.get("name", "").strip() or source, "kind": kind,
                                "vendor": "", "model": "", "source": source, "via": "address"}
        self._remember_addresses()
        self._refresh_tree()
        self.tree.selection_set(source)
        self._connect_source(source)

    def live_view(self):
        row = self._selected()
        if row is None or row["kind"] != "frame" or self.status.get(row["source"]) != "connected":
            return
        from gui.widgets.live_view import LiveViewWindow

        def no_identities():
            raise ValueError("Identification is not available here.")
        LiveViewWindow(self, row["source"], row["name"], self.identity_source or no_identities,
                       main_store=self.main_store() if self.main_store else None,
                       vault_unlocked=self.vault_unlocked)
        self._note(f"{row['name']}: live view opened.")

    def forget(self):
        row = self._selected()
        if row is None:
            return
        source = row["source"]
        auto_detector.release(source)
        self.devices.pop(source, None)
        self.status.pop(source, None)
        if row.get("via") == "address":
            self._remember_addresses()
        self._refresh_tree()
        self._note(f"{row['name']}: forgotten.")

    def capture_biometric(self):
        """Open the Capture Biometric window (gui/widgets/capture_dialog.py) on the last save folder."""
        from gui.widgets.capture_dialog import CaptureDialog
        folder = self._prefs["save_folder"]

        def saved(path, modality):
            self._prefs = preferences.update(save_folder=os.path.dirname(path))
            self._note(f"{modality}: saved {path}")

        CaptureDialog(self, folder=folder if folder and os.path.isdir(folder) else None, on_saved=saved)

    def read(self):
        row = self._selected()
        if row is None or self.status.get(row["source"]) != "connected":
            return
        kind = row["kind"]
        path = None
        if kind in ("frame", "samples"):
            suffix, types = _SAVE_TYPES[kind]
            folder = self._prefs["save_folder"]
            path = filedialog.asksaveasfilename(parent=self, title=auto_detector.ACTIONS[kind],
                                                defaultextension=suffix, filetypes=types,
                                                initialdir=folder if folder and os.path.isdir(folder) else None)
            if not path:
                return
            self._prefs = preferences.update(save_folder=os.path.dirname(path))

        def work():
            item = auto_detector.read_one(row["source"], kind, skip=3 if kind == "frame" else 0)
            return auto_detector.save(kind, item, path) if path else auto_detector.describe(kind, item)

        def on_success(summary):
            self._note(f"{row['name']}: {summary}")
            if kind in ("line", "card"):
                messagebox.showinfo(APP_TITLE, summary, parent=self)

        self._run(work, on_success, f"Reading from {row['name']}...")
