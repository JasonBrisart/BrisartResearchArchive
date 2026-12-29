"""
File: gui/tests/test_tab_hardware.py

Purpose
-------
Checks the Hardware tab's own state handling: the device list shows what a
scan found, the read button follows the selected device's kind and is only
enabled once that device is connected, and disconnecting turns it off. The
find, check and read steps themselves are covered headless by
hardware/tests/test_stream_discovery.py.

Requires a real Tk root and skips cleanly on a headless runner with no
display, matching the convention used throughout gui/tests/.

Communication / relationships
-----------------------------
Depends on (project modules):
- gui.tabs.tab_hardware (gui/tabs/tab_hardware.py)
Standard library: tkinter, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- _HAS_DISPLAY = _tk_display_available()

Edge cases
----------
- Read stays disabled for a found but unconnected device.
- Each kind gets its own read label.

Known limitations
-----------------
- No device is contacted; rows are put in directly.

Examples
--------
::

    python -m unittest gui.tests.test_tab_hardware -v
"""

import unittest


def _tk_display_available():
    try:
        import tkinter as tk
    except ImportError:
        return False
    try:
        root = tk.Tk()
    except Exception:
        return False
    root.destroy()
    return True


_HAS_DISPLAY = _tk_display_available()

ROWS = {
    "tcp://127.0.0.1:5001": {"name": "Camera", "kind": "frame", "vendor": "Acme", "model": "IR-2",
                             "source": "tcp://127.0.0.1:5001"},
    "tcp://127.0.0.1:5002": {"name": "Reader", "kind": "card", "vendor": "", "model": "",
                             "source": "tcp://127.0.0.1:5002"},
}


@unittest.skipUnless(_HAS_DISPLAY, "requires a Tk-capable display")
class HardwareTabTests(unittest.TestCase):
    def setUp(self):
        import tkinter as tk
        from gui.tabs.tab_hardware import HardwareTab

        self.root = tk.Tk()
        self.root.withdraw()
        self.tab = HardwareTab(self.root)
        self.tab.auto_scan.set(False)
        self.tab.devices = {k: dict(v) for k, v in ROWS.items()}
        self.tab._refresh_tree()

    def tearDown(self):
        self.root.destroy()

    def test_rows_show_what_was_found(self):
        self.assertEqual(set(self.tab.tree.get_children()), set(ROWS))
        self.assertEqual(self.tab.tree.item("tcp://127.0.0.1:5001")["values"][4], "found")

    def test_read_follows_kind_and_connection(self):
        self.tab.tree.selection_set("tcp://127.0.0.1:5001")
        self.tab._update_read_button()
        self.assertEqual(str(self.tab.read_button.cget("state")), "disabled")
        self.tab.status["tcp://127.0.0.1:5001"] = "connected"
        self.tab._update_read_button()
        self.assertEqual(self.tab.read_button.cget("text"), "Capture Still...")
        self.tab.status["tcp://127.0.0.1:5002"] = "connected"
        self.tab.tree.selection_set("tcp://127.0.0.1:5002")
        self.tab._update_read_button()
        self.assertEqual(self.tab.read_button.cget("text"), "Read Card")

    def test_disconnect_disables_read(self):
        self.tab.status["tcp://127.0.0.1:5001"] = "connected"
        self.tab.tree.selection_set("tcp://127.0.0.1:5001")
        self.tab.disconnect()
        self.assertEqual(self.tab.status["tcp://127.0.0.1:5001"], "found")
        self.assertEqual(str(self.tab.read_button.cget("state")), "disabled")


if __name__ == "__main__":
    unittest.main()
