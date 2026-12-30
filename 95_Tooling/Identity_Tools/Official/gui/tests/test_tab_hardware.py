"""
File: gui/tests/test_tab_hardware.py

Purpose
-------
Checks the Hardware tab's own state handling: the device list shows what a
scan found, the read button follows the selected device's kind and is only
enabled once that device is connected, and disconnecting turns it off;
nothing is scanned when the tab opens; remembered options and devices added
by address come back, and Forget Device removes one. The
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

        import os
        import tempfile
        from unittest import mock
        from gui.core import preferences
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"BRISART_IDENTITY_PREFERENCES":
                                                os.path.join(self.tmp.name, "desktop.json")})
        self.env.start()
        preferences.update(include_network=True, address_devices=[
            {"source": "tcp://10.0.0.9:7000", "kind": "line", "name": "Gate scanner"}])
        self.root = tk.Tk()
        self.root.withdraw()
        with mock.patch("hardware.connectors.auto_detector.find") as self.find:
            self.tab = HardwareTab(self.root)
            self.root.update()
        self.restored = dict(self.tab.devices)
        self.tab.devices = {k: dict(v) for k, v in ROWS.items()}
        self.tab._refresh_tree()

    def tearDown(self):
        self.root.destroy()
        self.env.stop()
        self.tmp.cleanup()

    def test_nothing_is_scanned_until_the_button_and_choices_are_restored(self):
        self.find.assert_not_called()
        self.assertTrue(self.tab.include_network.get())
        self.assertFalse(self.tab.auto_connect.get())
        self.assertEqual(list(self.restored), ["tcp://10.0.0.9:7000"])
        self.assertEqual(self.restored["tcp://10.0.0.9:7000"]["via"], "address")

    def test_forget_removes_a_remembered_device(self):
        from gui.core import preferences
        self.tab.devices.update(self.restored)
        self.tab._refresh_tree()
        self.tab.tree.selection_set("tcp://10.0.0.9:7000")
        self.tab.forget()
        self.assertNotIn("tcp://10.0.0.9:7000", self.tab.devices)
        self.assertEqual(preferences.load()["address_devices"], [])

    def test_rows_show_what_was_found(self):
        self.assertEqual(set(self.tab.tree.get_children()), set(ROWS))
        self.assertEqual(self.tab.tree.item("tcp://127.0.0.1:5001")["values"][4], "found")

    def test_read_follows_kind_and_connection(self):
        self.tab.tree.selection_set("tcp://127.0.0.1:5001")
        self.tab._update_read_button()
        self.assertEqual(str(self.tab.read_button.cget("state")), "disabled")
        self.tab.status["tcp://127.0.0.1:5001"] = "connected"
        self.tab._update_read_button()
        self.assertEqual(self.tab.read_button.winfo_manager(), "")     # cameras: Live View, no still button
        self.tab.status["tcp://127.0.0.1:5002"] = "connected"
        self.tab.tree.selection_set("tcp://127.0.0.1:5002")
        self.tab._update_read_button()
        self.assertEqual(self.tab.read_button.cget("text"), "Read Card")

    def test_disconnect_disables_read(self):
        self.tab.status["tcp://127.0.0.1:5002"] = "connected"
        self.tab.tree.selection_set("tcp://127.0.0.1:5002")
        self.tab.disconnect()
        self.assertEqual(self.tab.status["tcp://127.0.0.1:5002"], "found")
        self.assertEqual(str(self.tab.read_button.cget("state")), "disabled")


class DeviceLimitTests(unittest.TestCase):
    def test_typed_limits_are_clamped(self):
        try:
            from gui.tabs import tab_hardware
        except ImportError:
            self.skipTest("requires tkinter")
        self.assertEqual([tab_hardware.device_limit_from(t) for t in ("5", "0", "99999999999", "x", " 42 ")],
                         [5, 1, 9999, 100, 42])


if __name__ == "__main__":
    unittest.main()
