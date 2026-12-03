"""
File: gui/window.py

Purpose
-------
The desktop window: choose a key file or type a password once, then click
Encrypt Files, Decrypt Files, Archive Folder, Extract Archive, or Check
Archive and pick what to work on. The work runs on a worker thread while the
window stays responsive and shows each file as it finishes.

Communication / relationships
-----------------------------
Started by run.py when it is given no arguments (``python run.py``, or a
double-click on run.py). Calls gui/actions.py for every operation and imports
nothing else from the project except version.py (the title). Uses tkinter and
tkinter.ttk, which ship with Python on Windows and macOS. Nothing imports this
file except run.py and tests/test_gui_window.py, which drives it through a
recording stand-in for tkinter (tests/fake_tk.py).

Settings / parameters
---------------------
Protection: "Key file" (a BSR2-KEYFILE, loaded when chosen; its fingerprint is
shown) or "Password" (typed twice; only encrypting and archiving need the
second copy). Replace existing files: off by default, so an existing output is
refused and reported instead of replaced. POLL_MS (100) is how often the
window collects progress from the worker thread.

Edge cases
----------
* Decrypting and reading an archive offer both the loaded key and the typed
  password, whichever protection is selected, because the file itself says
  which it needs; a file that needs the other one fails with a message that
  says so.
* Encrypting or archiving with a password refuses an empty password or two
  copies that differ before any file is chosen; with a key file it refuses
  when no key is loaded.
* While work runs, every action button is disabled, so two operations never
  overlap. Closing the window during work asks first; the file being written
  at that moment is then not created (outputs are written completely or not
  at all), and its hidden ``.partial`` temporary may remain.
* An unexpected exception from an action is shown in a dialog and the log,
  and the window stays usable.
* On Windows the process is marked DPI aware, so text is sharp on scaled
  displays; where that call is unavailable it is skipped.

Known limitations
-----------------
* No drag and drop: plain tkinter has none. Files are chosen with the system
  file dialog.
* Progress is per file, not per byte; a single large file shows no movement
  until it is done (the bar only shows that work is running).
* Not run on a real display by the author's checks here (no display); the
  tests cover the wiring through the stand-in, and the window needs a manual
  look on Windows.

Examples
--------
    python run.py            (opens the window)
"""
import os
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from gui import actions
from version import PROJECT_RELEASE

POLL_MS = 100
KEY_FILE_TYPES = [("BSR2 key file", "*.key"), ("All files", "*.*")]
ENCRYPTED_FILE_TYPES = [("Encrypted file", "*.bsrs"), ("All files", "*.*")]
ARCHIVE_FILE_TYPES = [("Brisart Secure Archive", "*.bsa"), ("All files", "*.*")]


def _set_dpi_awareness() -> None:
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, ImportError, OSError):
        pass


class EncryptionWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.key: bytes | None = None
        self.messages: queue.Queue = queue.Queue()
        self.worker: threading.Thread | None = None
        self.mode = tk.StringVar(value="key")
        self.key_path = tk.StringVar(value="")
        self.key_fingerprint = tk.StringVar(value="No key file loaded.")
        self.password = tk.StringVar(value="")
        self.confirm = tk.StringVar(value="")
        self.show_password = tk.BooleanVar(value=False)
        self.overwrite = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Ready.")
        self.action_buttons: list = []
        self._build()
        root.protocol("WM_DELETE_WINDOW", self.close)

    # ----------------------------------------------------------------- layout
    def _build(self) -> None:
        root = self.root
        root.title(f"BrisartSecurityResearch {PROJECT_RELEASE}")
        root.minsize(640, 520)
        outer = ttk.Frame(root, padding=12)
        outer.pack(fill="both", expand=True)

        protection = ttk.LabelFrame(outer, text="Protection", padding=10)
        protection.pack(fill="x")
        ttk.Radiobutton(protection, text="Key file", value="key", variable=self.mode, command=self._mode_changed).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(protection, text="Password", value="password", variable=self.mode, command=self._mode_changed).grid(row=0, column=1, sticky="w")

        self.key_row = ttk.Frame(protection)
        self.key_row.grid(row=1, column=0, columnspan=4, sticky="we", pady=(8, 0))
        ttk.Entry(self.key_row, textvariable=self.key_path, state="readonly", width=48).pack(side="left", fill="x", expand=True)
        ttk.Button(self.key_row, text="Choose key file...", command=self.choose_key).pack(side="left", padx=(6, 0))
        ttk.Button(self.key_row, text="New key file...", command=self.new_key).pack(side="left", padx=(6, 0))
        self.fingerprint_label = ttk.Label(protection, textvariable=self.key_fingerprint)
        self.fingerprint_label.grid(row=2, column=0, columnspan=4, sticky="w", pady=(4, 0))

        self.password_row = ttk.Frame(protection)
        ttk.Label(self.password_row, text="Password").pack(side="left")
        self.password_entry = ttk.Entry(self.password_row, textvariable=self.password, show="*", width=22)
        self.password_entry.pack(side="left", padx=(6, 12))
        ttk.Label(self.password_row, text="Confirm").pack(side="left")
        self.confirm_entry = ttk.Entry(self.password_row, textvariable=self.confirm, show="*", width=22)
        self.confirm_entry.pack(side="left", padx=(6, 12))
        ttk.Checkbutton(self.password_row, text="Show", variable=self.show_password, command=self._show_changed).pack(side="left")
        protection.columnconfigure(3, weight=1)

        work = ttk.LabelFrame(outer, text="Work", padding=10)
        work.pack(fill="x", pady=(10, 0))
        for column, (text, command) in enumerate((
            ("Encrypt files...", self.encrypt),
            ("Decrypt files...", self.decrypt),
            ("Archive folder...", self.archive_folder),
            ("Extract archive...", self.extract),
            ("Check archive...", self.check),
        )):
            button = ttk.Button(work, text=text, command=command)
            button.grid(row=0, column=column, sticky="we", padx=(0 if column == 0 else 6, 0))
            work.columnconfigure(column, weight=1)
            self.action_buttons.append(button)
        ttk.Checkbutton(work, text="Replace existing files", variable=self.overwrite).grid(row=1, column=0, columnspan=5, sticky="w", pady=(8, 0))

        activity = ttk.LabelFrame(outer, text="Activity", padding=6)
        activity.pack(fill="both", expand=True, pady=(10, 0))
        self.log = tk.Text(activity, height=12, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(activity, orient="vertical", command=self.log.yview)
        self.log.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)

        footer = ttk.Frame(outer)
        footer.pack(fill="x", pady=(8, 0))
        self.progress = ttk.Progressbar(footer, mode="indeterminate", length=160)
        self.progress.pack(side="left")
        ttk.Label(footer, textvariable=self.status).pack(side="left", padx=(10, 0))
        ttk.Label(outer, text="Experimental research software: not independently reviewed.").pack(anchor="w", pady=(6, 0))
        self._mode_changed()

    def _mode_changed(self) -> None:
        if self.mode.get() == "key":
            self.password_row.grid_remove()
            self.key_row.grid()
            self.fingerprint_label.grid()
        else:
            self.key_row.grid_remove()
            self.fingerprint_label.grid_remove()
            self.password_row.grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))

    def _show_changed(self) -> None:
        character = "" if self.show_password.get() else "*"
        self.password_entry.configure(show=character)
        self.confirm_entry.configure(show=character)

    # ------------------------------------------------------------------ keys
    def choose_key(self) -> None:
        path = filedialog.askopenfilename(title="Choose a key file", filetypes=KEY_FILE_TYPES)
        if path:
            self._use_key(path)

    def new_key(self) -> None:
        path = filedialog.asksaveasfilename(title="Save the new key file", defaultextension=".key", filetypes=KEY_FILE_TYPES)
        if not path:
            return
        try:
            key, fingerprint = actions.create_key(path, overwrite=True)
        except actions.EXPECTED_ERRORS as exc:
            messagebox.showerror("Key file not created", str(exc))
            return
        self.key = key
        self.key_path.set(path)
        self.key_fingerprint.set(f"Fingerprint {fingerprint}")
        self.write(f"new key file  {path}  fingerprint {fingerprint}")
        messagebox.showinfo(
            "Key file created",
            "Keep a copy of this key file somewhere safe. Anything encrypted with it cannot be decrypted without it.",
        )

    def _use_key(self, path: str) -> None:
        try:
            key, fingerprint, warning = actions.load_key(path)
        except actions.EXPECTED_ERRORS as exc:
            self.key = None
            self.key_path.set("")
            self.key_fingerprint.set("No key file loaded.")
            messagebox.showerror("Key file not loaded", str(exc))
            return
        self.key = key
        self.key_path.set(path)
        self.key_fingerprint.set(f"Fingerprint {fingerprint}")
        self.write(f"key file  {path}  fingerprint {fingerprint}")
        if warning:
            self.write(f"warning: {warning}")

    # ------------------------------------------------------------ credentials
    def _creating_credentials(self) -> dict | None:
        """The one credential for new encrypted data, or None after telling the person what is missing."""
        if self.mode.get() == "key":
            if self.key is None:
                messagebox.showwarning("No key file", "Choose a key file or create a new one first.")
                return None
            return {"key": self.key}
        if not self.password.get():
            messagebox.showwarning("No password", "Type a password first.")
            return None
        if self.password.get() != self.confirm.get():
            messagebox.showwarning("Passwords differ", "The password and its confirmation are not the same.")
            return None
        return {"password": self.password.get()}

    def _reading_credentials(self) -> dict | None:
        """Everything available for opening existing data; the file decides which it needs."""
        credentials = {"key": self.key, "password": self.password.get() or None}
        if credentials["key"] is None and credentials["password"] is None:
            messagebox.showwarning("Nothing to open it with", "Choose a key file or type the password first.")
            return None
        return credentials

    # --------------------------------------------------------------- actions
    def encrypt(self) -> None:
        credentials = self._creating_credentials()
        if credentials is None:
            return
        paths = filedialog.askopenfilenames(title="Choose files to encrypt")
        if paths:
            self._run("Encrypting", actions.encrypt_files, list(paths), overwrite=self.overwrite.get(), **credentials)

    def decrypt(self) -> None:
        credentials = self._reading_credentials()
        if credentials is None:
            return
        paths = filedialog.askopenfilenames(title="Choose files to decrypt", filetypes=ENCRYPTED_FILE_TYPES)
        if paths:
            self._run("Decrypting", actions.decrypt_files, list(paths), overwrite=self.overwrite.get(), **credentials)

    def archive_folder(self) -> None:
        credentials = self._creating_credentials()
        if credentials is None:
            return
        folder = filedialog.askdirectory(title="Choose the folder to archive")
        if not folder:
            return
        output = filedialog.asksaveasfilename(
            title="Save the archive as", defaultextension=".bsa", filetypes=ARCHIVE_FILE_TYPES,
            initialfile=f"{os.path.basename(os.path.normpath(folder)) or 'archive'}.bsa",
        )
        if output:
            self._run("Archiving", actions.archive_folder, folder, output, overwrite=self.overwrite.get(), **credentials)

    def extract(self) -> None:
        credentials = self._reading_credentials()
        if credentials is None:
            return
        path = filedialog.askopenfilename(title="Choose the archive to extract", filetypes=ARCHIVE_FILE_TYPES)
        if not path:
            return
        destination = filedialog.askdirectory(title="Extract into which folder?")
        if destination:
            self._run("Extracting", actions.extract_archive, path, destination, overwrite=self.overwrite.get(), **credentials)

    def check(self) -> None:
        credentials = self._reading_credentials()
        if credentials is None:
            return
        path = filedialog.askopenfilename(title="Choose the archive to check", filetypes=ARCHIVE_FILE_TYPES)
        if path:
            self._run("Checking", actions.check_archive, path, **credentials)

    # ---------------------------------------------------------- worker thread
    @property
    def busy(self) -> bool:
        return self.worker is not None and self.worker.is_alive()

    def _run(self, label: str, action, *args, **kwargs) -> None:
        if self.busy:
            return
        for button in self.action_buttons:
            button.state(["disabled"])
        self.status.set(f"{label}...")
        self.progress.start(12)
        report = lambda line: self.messages.put(("line", line))  # noqa: E731 - runs on the worker thread

        def work() -> None:
            try:
                failures = action(*args, report=report, **kwargs)
            except BaseException as exc:  # shown to the person; the window must survive a bug
                self.messages.put(("crash", f"{type(exc).__name__}: {exc}"))
            else:
                self.messages.put(("done", failures))

        self.write(f"--- {label.lower()} ---")
        self.worker = threading.Thread(target=work, name="brisart-gui-worker", daemon=True)
        self.worker.start()
        self.root.after(POLL_MS, self._poll)

    def _poll(self) -> None:
        while True:
            try:
                kind, value = self.messages.get_nowait()
            except queue.Empty:
                break
            if kind == "line":
                self.write(value)
            else:
                self._finished(kind, value)
                return
        self.root.after(POLL_MS, self._poll)

    def _finished(self, kind: str, value) -> None:
        self.progress.stop()
        for button in self.action_buttons:
            button.state(["!disabled"])
        if kind == "crash":
            self.status.set("Stopped by an unexpected error.")
            self.write(f"ERROR  {value}")
            messagebox.showerror("Unexpected error", value)
        elif value:
            self.status.set(f"Finished: {value} failed (see Activity).")
        else:
            self.status.set("Finished.")

    # --------------------------------------------------------------- general
    def write(self, line: str) -> None:
        self.log.configure(state="normal")
        self.log.insert("end", line + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def close(self) -> None:
        if self.busy and not messagebox.askyesno(
            "Work is running", "Quit now? The file being written at this moment will not be created.",
        ):
            return
        self.root.destroy()


def main() -> int:
    _set_dpi_awareness()
    root = tk.Tk()
    EncryptionWindow(root)
    root.mainloop()
    return 0
