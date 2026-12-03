"""
File: tests/fake_tk.py

Purpose
-------
A recording stand-in for tkinter, so tests/test_gui_window.py can build and
drive the real gui/window.py on a machine with no display (or no tkinter at
all): it creates every widget, clicks buttons, answers file dialogs and
message boxes, and runs the window's ``after`` callbacks.

Communication / relationships
-----------------------------
``installed()`` puts it into ``sys.modules`` as tkinter, tkinter.ttk,
tkinter.filedialog, and tkinter.messagebox for the length of a ``with`` block,
and imports gui/window.py fresh inside it. Only tests/test_gui_window.py uses
it; no project module imports it. Not collected as a test (its name does not
start with ``test``).

Settings / parameters
---------------------
DIALOG_ANSWERS maps a dialog function name (``askopenfilenames``,
``askdirectory``, ``askyesno``, ...) to a list of answers handed out in order;
an unanswered dialog returns "" (cancel), or False for ``askyesno``.
MESSAGES records every message box as (function name, title, text).
Widget.invoke() runs a button's command unless the button is disabled.
Tk.run_pending(timeout) runs ``after`` callbacks until none are left.

Edge cases
----------
Any widget method it does not define is accepted and ignored, so layout calls
never fail. Text keeps what is inserted and refuses inserts while its state is
"disabled", as real Tk does, so a window that forgets to enable its log fails.

Known limitations
-----------------
It does not draw, check option names against Tk, or follow Tk's threading
rules; passing tests show the window's wiring and behaviour, not its look.

Examples
--------
    with fake_tk.installed() as window_module:
        root = window_module.tk.Tk()
        window = window_module.EncryptionWindow(root)
"""
import contextlib
import importlib
import sys
import time
import types

DIALOG_ANSWERS: dict[str, list] = {}
MESSAGES: list[tuple[str, str, str]] = []


class Variable:
    def __init__(self, master=None, value=None):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class Widget:
    def __init__(self, master=None, **options):
        self.master = master
        self.options = dict(options)
        self.states: set[str] = set()
        self.placed = False

    def configure(self, **options):
        self.options.update(options)

    config = configure

    def cget(self, name):
        return self.options.get(name)

    def pack(self, **options):
        self.placed = True

    def grid(self, **options):
        self.placed = True

    def grid_remove(self):
        self.placed = False

    def state(self, changes=None):
        for change in changes or ():
            if change.startswith("!"):
                self.states.discard(change[1:])
            else:
                self.states.add(change)
        return tuple(self.states)

    def invoke(self):
        if "disabled" in self.states:
            return None
        return self.options["command"]()

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return lambda *args, **kwargs: None


class Text(Widget):
    def __init__(self, master=None, **options):
        super().__init__(master, **options)
        self.content = ""

    def insert(self, index, text):
        if self.options.get("state") == "disabled":
            return
        self.content += text

    def get(self, *args):
        return self.content


class Tk(Widget):
    def __init__(self):
        super().__init__(None)
        self.pending: list = []
        self.destroyed = False

    def after(self, delay, callback):
        self.pending.append(callback)

    def destroy(self):
        self.destroyed = True

    def run_pending(self, timeout=120.0):
        deadline = time.monotonic() + timeout
        while self.pending:
            if time.monotonic() > deadline:
                raise TimeoutError("the window still had work scheduled")
            callbacks, self.pending = self.pending, []
            for callback in callbacks:
                callback()
            time.sleep(0.01)


def _dialog(name, cancel=""):
    def answer(*args, **kwargs):
        answers = DIALOG_ANSWERS.get(name) or []
        return answers.pop(0) if answers else cancel
    return answer


def _message(name, result=None):
    def show(title="", message="", **kwargs):
        MESSAGES.append((name, title, message))
        return _dialog(name, False)() if name == "askyesno" else result
    return show


def _modules() -> dict:
    tkinter = types.ModuleType("tkinter")
    tkinter.Tk = Tk
    tkinter.Text = Text
    tkinter.StringVar = Variable
    tkinter.BooleanVar = Variable
    ttk = types.ModuleType("tkinter.ttk")
    for name in ("Frame", "LabelFrame", "Label", "Button", "Entry", "Radiobutton", "Checkbutton", "Scrollbar", "Progressbar"):
        setattr(ttk, name, type(name, (Widget,), {}))
    filedialog = types.ModuleType("tkinter.filedialog")
    for name in ("askopenfilename", "askopenfilenames", "asksaveasfilename", "askdirectory"):
        setattr(filedialog, name, _dialog(name, () if name == "askopenfilenames" else ""))
    messagebox = types.ModuleType("tkinter.messagebox")
    for name in ("showerror", "showwarning", "showinfo", "askyesno"):
        setattr(messagebox, name, _message(name))
    tkinter.ttk, tkinter.filedialog, tkinter.messagebox = ttk, filedialog, messagebox
    return {"tkinter": tkinter, "tkinter.ttk": ttk, "tkinter.filedialog": filedialog, "tkinter.messagebox": messagebox}


@contextlib.contextmanager
def installed():
    """Install the stand-in, import gui/window.py against it, and yield that module."""
    saved = {name: sys.modules.get(name) for name in ("tkinter", "tkinter.ttk", "tkinter.filedialog", "tkinter.messagebox", "gui.window")}
    DIALOG_ANSWERS.clear()
    MESSAGES.clear()
    sys.modules.update(_modules())
    sys.modules.pop("gui.window", None)
    try:
        yield importlib.import_module("gui.window")
    finally:
        for name, module in saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module
