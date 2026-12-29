"""
File: gui/tabs/tab_hardware.py

Purpose
-------
The Hardware tab, the desktop face of the Brisart Auto Detector: find devices, connect to them and read from them without
typing addresses. The computer's own cameras (a laptop webcam, USB webcams)
are listed straight away; connecting one serves it as a Brisart Stream on
this computer. Other devices appear here when their bridge program is running
(hardware/connectors/stream_bridge.py, or any program that keeps a Brisart
Stream registry entry or answers network discovery), and serial ports
appear as scanners. Every button calls hardware/connectors/auto_detector.py,
the same steps the command line uses.

Public interface:
- class HardwareTab(ttk.Frame) -- Scan for Devices, Connect, Disconnect,
  Connect by Address..., and one read button whose label follows the
  selected device (Capture Still..., Read Scan, Read Card, Record...).
  "Scan automatically" repeats the scan every AUTO_SCAN_MS; "Include
  network" adds devices that answer on the local network; "Connect
  automatically" connects each device as it is found.

Communication / relationships
-----------------------------
Depends on (project modules):
- gui.core.constants (gui/core/constants.py)
- gui.core.busy (gui/core/busy.py)
- gui.widgets.dialogs (gui/widgets/dialogs.py)
- hardware.connectors.auto_detector (hardware/connectors/auto_detector.py)
Standard library: tkinter.
Imported by:
- app.py
Covered by tests: gui/tests/test_tab_hardware.py (skips without a display).

Settings / parameters
---------------------
- AUTO_SCAN_MS = 5000 -- Interval of the automatic scan.
- STATUS -- "found", "connected", "failed", "lost" as shown in the Status
  column; "lost" is a connected device a later scan no longer found.

Edge cases
----------
- "Connect" runs the connector checks (three reads) on a background thread;
  a device that fails is marked failed and the report is shown.
- A connected device that disappears from a scan is marked lost and its
  read button is disabled; an unconnected one is removed. Devices added by
  address are never removed by a scan.
- An automatic scan never starts while another scan or a read is running.

Known limitations
-----------------
- One read per click; continuous preview is not shown.
- A camera stays in use (its light on) while connected; Disconnect frees it.

Examples
--------
::

    notebook.add(HardwareTab(notebook), text="Hardware")
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from gui.core.constants import APP_TITLE
from gui.core.busy import run_in_background
from gui.widgets.dialogs import TextPromptDialog, TextViewDialog
from hardware.connectors import auto_detector

AUTO_SCAN_MS = 5000
STATUS = ("found", "connected", "failed", "lost")
_SAVE_TYPES = {
    "frame": (".pgm", [("PGM image", "*.pgm"), ("All files", "*.*")]),
    "samples": (".csv", [("Recording", "*.csv"), ("All files", "*.*")]),
    "card": (".json", [("JSON", "*.json"), ("All files", "*.*")]),
    "line": (".json", [("JSON", "*.json"), ("All files", "*.*")]),
}


class HardwareTab(ttk.Frame):
    """Find, connect to and read from hardware through Brisart Streams."""

    def __init__(self, master):
        super().__init__(master, padding=12)
        self.devices = {}          # source -> row dict
        self.status = {}           # source -> one of STATUS
        self._working = False
        self._build_widgets()
        self.after(300, self._auto_tick)

    # ------------------------------------------------------------ layout
    def _build_widgets(self):
        ttk.Label(self, text="Brisart Auto Detector -- cameras, scanners, readers and instruments on this "
                             "computer (and the network when included)").pack(anchor="w", pady=(0, 6))
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Scan for Devices", command=self.scan).pack(side="left")
        ttk.Button(top, text="Connect", command=self.connect).pack(side="left", padx=4)
        ttk.Button(top, text="Disconnect", command=self.disconnect).pack(side="left", padx=4)
        self.read_button = ttk.Button(top, text="Read", command=self.read, state="disabled")
        self.read_button.pack(side="left", padx=4)
        ttk.Button(top, text="Connect by Address...", command=self.connect_by_address).pack(side="right")

        options = ttk.Frame(self)
        options.pack(fill="x", pady=(0, 8))
        self.auto_scan = tk.BooleanVar(value=True)
        self.include_network = tk.BooleanVar(value=False)
        self.auto_connect = tk.BooleanVar(value=False)
        ttk.Checkbutton(options, text="Scan automatically", variable=self.auto_scan).pack(side="left")
        ttk.Checkbutton(options, text="Include network", variable=self.include_network).pack(side="left", padx=8)
        ttk.Checkbutton(options, text="Connect automatically", variable=self.auto_connect).pack(side="left")

        columns = ("name", "kind", "product", "where", "status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=8, selectmode="browse")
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
        if row is None or self.status.get(row["source"]) != "connected":
            self.read_button.configure(text="Read", state="disabled")
            return
        label = auto_detector.ACTIONS[row["kind"]]
        self.read_button.configure(text=label + ("..." if row["kind"] in ("frame", "samples") else ""),
                                   state="normal")

    def _run(self, work, on_success, message):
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
    def scan(self, quiet=False):
        network = self.include_network.get()

        def work():
            return auto_detector.find(network=network)

        def on_success(rows):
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
            self.devices.update(found)
            self._refresh_tree()
            if new or not quiet:
                self._note(f"scan: {len(found)} device(s) found" + (f", {len(new)} new" if new else "") + ".")
                for note in auto_detector.last_notes:
                    self._note(note)
            if self.auto_connect.get():
                pending = [s for s in found if self.status.get(s, "found") == "found"]
                if pending:
                    self._connect_source(pending[0])

        if quiet:
            self._working = True
            run_in_background(self, work, lambda rows: (setattr(self, "_working", False), on_success(rows)),
                              lambda exc: setattr(self, "_working", False), message="Scanning...")
        else:
            self._run(work, on_success, "Scanning for devices...")

    def _auto_tick(self):
        if self.auto_scan.get() and not self._working and self.winfo_viewable():
            self.scan(quiet=True)
        self.after(AUTO_SCAN_MS, self._auto_tick)

    def connect(self):
        row = self._selected()
        if row is None:
            messagebox.showinfo(APP_TITLE, "Select a device first (Scan for Devices finds them).", parent=self)
            return
        self._connect_source(row["source"])

    def _connect_source(self, source):
        row = self.devices[source]

        def work():
            return auto_detector.check(source, row["kind"])

        def on_success(report):
            self.status[source] = "connected" if report["passed"] else "failed"
            if not report["passed"]:
                auto_detector.release(source)
            self._refresh_tree()
            self._note(f"{row['name']}: {'connected' if report['passed'] else 'checks failed'}.")
            if not report["passed"]:
                from hardware.connectors import conformance
                TextViewDialog(self, f"{row['name']} -- connection checks",
                               "\n".join(conformance.report_lines(report)))

        self._run(work, on_success, f"Connecting to {row['name']}...")

    def disconnect(self):
        row = self._selected()
        if row is not None and self.status.get(row["source"]) == "connected":
            self.status[row["source"]] = "found"
            auto_detector.release(row["source"])
            self._refresh_tree()
            self._note(f"{row['name']}: disconnected.")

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
        self._refresh_tree()
        self.tree.selection_set(source)
        self._connect_source(source)

    def read(self):
        row = self._selected()
        if row is None or self.status.get(row["source"]) != "connected":
            return
        kind = row["kind"]
        path = None
        if kind in ("frame", "samples"):
            suffix, types = _SAVE_TYPES[kind]
            path = filedialog.asksaveasfilename(parent=self, title=auto_detector.ACTIONS[kind],
                                                defaultextension=suffix, filetypes=types)
            if not path:
                return

        def work():
            item = auto_detector.read_one(row["source"], kind, skip=3 if kind == "frame" else 0)
            return auto_detector.save(kind, item, path) if path else auto_detector.describe(kind, item)

        def on_success(summary):
            self._note(f"{row['name']}: {summary}")
            if kind in ("line", "card"):
                messagebox.showinfo(APP_TITLE, summary, parent=self)

        self._run(work, on_success, f"Reading from {row['name']}...")
