"""
File: tests/fake_tk.py

Purpose
-------
Stand in for tkinter so tests/gui_scenario.py can run the real ui/ modules without a display (and on
  machines such as the test servers that have no Tk at all). It records every widget created and every
  message shown, runs after() callbacks on demand, and lets a scenario click buttons.

Communication / relationships
-----------------------------
Installed into sys.modules as tkinter, tkinter.ttk, tkinter.filedialog and tkinter.messagebox by
  install(), only inside the process that tests/test_gui.py starts. No application module imports it.

Settings / parameters
---------------------
REGISTRY holds every widget, MESSAGES every (kind, title, text) dialog, and FOLDER[0] what askdirectory
  returns. Tk.run_pending() runs the after() callbacks that are queued at that moment once. Widget.invoke()
  presses a button and ignores the press when the button is disabled, as Tk does. Text keeps its content.
  Any other method call on a widget is accepted and recorded in .calls.

Edge cases
----------
This is a recorder, not a layout engine: it cannot tell whether a widget would be visible or clipped, so
  it proves that the code builds, wires and updates widgets, not how they look.

Known limitations
-----------------
Only the parts of tkinter that ui/ uses are provided. Real Tk may behave differently (for example in
  focus, geometry and fonts); the window must still be tried by hand on a real display.

Examples
--------
    import fake_tk
    fake_tk.install()
    from ui.app import ArchiveSnapshotApp
"""

import sys
import types

REGISTRY = []
MESSAGES = []
FOLDER = [""]
END = "end"


class _Var:
    def __init__(self, master=None, value=None):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class StringVar(_Var):
    def __init__(self, master=None, value=""):
        super().__init__(master, value)


class BooleanVar(_Var):
    def __init__(self, master=None, value=False):
        super().__init__(master, bool(value))

    def set(self, value):
        self._value = bool(value)


class Widget:
    def __init__(self, master=None, **options):
        self.master = master
        self.options = dict(options)
        self.children = []
        self.bindings = {}
        self.calls = []
        self.visible = None
        self.kind = type(self).__name__
        self.content = ""
        if master is not None:
            master.children.append(self)
        REGISTRY.append(self)

    def config(self, **options):
        self.options.update(options)

    configure = config

    def cget(self, key):
        return self.options.get(key)

    def __getitem__(self, key):
        return self.options.get(key)

    def __setitem__(self, key, value):
        self.options[key] = value

    def pack(self, *args, **kwargs):
        self.visible = True

    grid = place = pack

    def bind(self, sequence, callback, add=None):
        self.bindings[sequence] = callback

    def fire(self, sequence, **event):
        return self.bindings[sequence](types.SimpleNamespace(**event))

    def invoke(self):
        if self.options.get("state") == "disabled":
            return None
        return self.options["command"]()

    def winfo_children(self):
        return list(self.children)

    def destroy(self):
        if self.master is not None and self in self.master.children:
            self.master.children.remove(self)

    # Text
    def delete(self, start, end=None):
        self.content = ""

    def insert(self, index, text):
        self.content = text

    def get(self, start=None, end=None):
        return self.content

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)

        def record(*args, **kwargs):
            self.calls.append((name, args, kwargs))
        return record


class Frame(Widget):
    pass


class LabelFrame(Widget):
    pass


class Label(Widget):
    pass


class Button(Widget):
    pass


class Entry(Widget):
    pass


class Checkbutton(Widget):
    pass


class Text(Widget):
    pass


class Notebook(Widget):
    def __init__(self, master=None, **options):
        super().__init__(master, **options)
        self.tabs = []

    def add(self, frame, text=""):
        self.tabs.append(text)


class Tk(Widget):
    def __init__(self, *args, **kwargs):
        super().__init__(None)
        self.queue = []
        self.title_text = ""

    def title(self, text=None):
        if text is not None:
            self.title_text = text

    def after(self, _milliseconds, callback):
        self.queue.append(callback)

    def run_pending(self):
        queue, self.queue = self.queue, []
        for callback in queue:
            callback()

    def mainloop(self):
        self.calls.append(("mainloop", (), {}))


def _message(kind):
    def show(title, text, **kwargs):
        MESSAGES.append((kind, title, text))
    return show


def install():
    tkinter = types.ModuleType("tkinter")
    for name in ("Tk", "Frame", "LabelFrame", "Label", "Button", "Entry", "Checkbutton", "Text", "StringVar", "BooleanVar"):
        setattr(tkinter, name, globals()[name])
    tkinter.END = END
    ttk = types.ModuleType("tkinter.ttk")
    ttk.Notebook = Notebook
    filedialog = types.ModuleType("tkinter.filedialog")
    filedialog.askdirectory = lambda **kwargs: FOLDER[0]
    messagebox = types.ModuleType("tkinter.messagebox")
    messagebox.showinfo = _message("info")
    messagebox.showerror = _message("error")
    tkinter.ttk, tkinter.filedialog, tkinter.messagebox = ttk, filedialog, messagebox
    sys.modules.update({
        "tkinter": tkinter,
        "tkinter.ttk": ttk,
        "tkinter.filedialog": filedialog,
        "tkinter.messagebox": messagebox,
    })
