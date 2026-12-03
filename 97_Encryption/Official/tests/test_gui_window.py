"""
File: tests/test_gui_window.py

Purpose
-------
Drive the real encryption window (gui/window.py) the way a person would: load
or create a key, type a password, click Encrypt Files, Decrypt Files, Archive
Folder, Check Archive, and Extract Archive, answer the file dialogs, and check
the files on disk, the Activity log, the status line, and the buttons.

Communication / relationships
-----------------------------
Builds the window against tests/fake_tk.py, a recording stand-in for tkinter,
so it runs with no display and on a Python without tkinter. The work itself
is real: gui/actions.py and the brisart_security library write real files in a
temporary folder, on the window's real worker thread.

Settings / parameters
---------------------
The password test patches ``brisart_security.stream.new_params`` to a 64-block
KDF so it runs quickly. ``click`` presses a button and then runs the window's
scheduled callbacks until the worker has finished.

Edge cases
----------
Missing credentials and mismatched passwords stop before any dialog; buttons
are disabled while work runs; a file that needs the other credential is
reported; an unexpected exception in an action is shown and the window keeps
working; closing during work asks first.

Known limitations
-----------------
The stand-in does not draw or check Tk option names, so the window's look and
its behaviour on a real display still need a manual check on Windows.

Examples
--------
    python -m unittest discover -s tests -p test_gui_window.py -v
"""
import os
import tempfile
import threading
import unittest
from unittest.mock import patch

import fake_tk
from brisart_security.kdf import new_params

ENCRYPT, DECRYPT, ARCHIVE, EXTRACT, CHECK = range(5)


class WindowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root_dir = self.tmp.name
        self.installed = fake_tk.installed()
        self.module = self.installed.__enter__()
        self.tk_root = self.module.tk.Tk()
        self.window = self.module.EncryptionWindow(self.tk_root)

    def tearDown(self) -> None:
        self.installed.__exit__(None, None, None)
        self.tmp.cleanup()

    def path(self, name: str) -> str:
        return os.path.join(self.root_dir, name)

    def write(self, name: str, data: bytes) -> str:
        path = self.path(name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def answer(self, dialog: str, *values) -> None:
        fake_tk.DIALOG_ANSWERS.setdefault(dialog, []).extend(values)

    def click(self, index: int) -> None:
        self.window.action_buttons[index].invoke()
        self.tk_root.run_pending()

    def log(self) -> str:
        return self.window.log.content

    def new_key(self) -> None:
        self.answer("asksaveasfilename", self.path("lab.key"))
        self.window.new_key()

    def test_nothing_happens_without_a_key_or_a_matching_password(self) -> None:
        self.click(ENCRYPT)
        self.assertEqual(fake_tk.MESSAGES[-1][1], "No key file")
        self.click(DECRYPT)
        self.assertEqual(fake_tk.MESSAGES[-1][1], "Nothing to open it with")
        self.window.mode.set("password")
        self.window._mode_changed()
        self.window.password.set("one")
        self.window.confirm.set("two")
        self.click(ENCRYPT)
        self.assertEqual(fake_tk.MESSAGES[-1][1], "Passwords differ")
        self.assertIsNone(self.window.worker, "no work starts")

    def test_encrypt_then_decrypt_files_with_a_new_key(self) -> None:
        self.new_key()
        self.assertIn("Fingerprint", self.window.key_fingerprint.get())
        self.assertTrue(os.path.exists(self.path("lab.key")))
        first = self.write("a.txt", b"alpha " * 100)
        second = self.write("b.txt", b"beta " * 100)
        self.answer("askopenfilenames", (first, second))
        self.click(ENCRYPT)
        self.assertTrue(os.path.exists(first + ".bsrs") and os.path.exists(second + ".bsrs"))
        self.assertEqual(self.window.status.get(), "Finished.")
        os.remove(first)
        self.answer("askopenfilenames", (first + ".bsrs", second + ".bsrs"))
        self.click(DECRYPT)
        with open(first, "rb") as handle:
            self.assertEqual(handle.read(), b"alpha " * 100)
        self.assertIn("1 failed", self.window.status.get(), "b.txt still exists and Replace is off")
        self.assertIn("refusing to overwrite", self.log())
        self.window.overwrite.set(True)
        self.answer("askopenfilenames", (second + ".bsrs",))
        self.click(DECRYPT)
        self.assertEqual(self.window.status.get(), "Finished.")

    def test_a_loaded_key_file_is_used_and_a_broken_one_is_refused(self) -> None:
        self.new_key()
        reopened = self.module.EncryptionWindow(self.tk_root)
        self.answer("askopenfilename", self.path("lab.key"))
        reopened.choose_key()
        self.assertEqual(reopened.key, self.window.key)
        self.write("broken.key", b"not a key")
        self.answer("askopenfilename", self.path("broken.key"))
        reopened.choose_key()
        self.assertIsNone(reopened.key)
        self.assertEqual(fake_tk.MESSAGES[-1][1], "Key file not loaded")

    def test_password_protection(self) -> None:
        self.window.mode.set("password")
        self.window._mode_changed()
        self.window.password.set("correct horse")
        self.window.confirm.set("correct horse")
        source = self.write("secret.txt", b"only with the password")
        self.answer("askopenfilenames", (source,))
        with patch("brisart_security.stream.new_params", lambda: new_params(memory_blocks=64)):
            self.click(ENCRYPT)
        os.remove(source)
        self.window.password.set("wrong")
        self.answer("askopenfilenames", (source + ".bsrs",))
        self.click(DECRYPT)
        self.assertFalse(os.path.exists(source))
        self.assertIn("1 failed", self.window.status.get())
        self.window.password.set("correct horse")
        self.answer("askopenfilenames", (source + ".bsrs",))
        self.click(DECRYPT)
        with open(source, "rb") as handle:
            self.assertEqual(handle.read(), b"only with the password")

    def test_archive_check_and_extract(self) -> None:
        self.new_key()
        self.write("project/notes.txt", b"notes")
        self.answer("askdirectory", self.path("project"))
        self.answer("asksaveasfilename", self.path("project.bsa"))
        self.click(ARCHIVE)
        self.assertTrue(os.path.exists(self.path("project.bsa")))
        self.answer("askopenfilename", self.path("project.bsa"))
        self.click(CHECK)
        self.assertIn("OK", self.log())
        self.answer("askopenfilename", self.path("project.bsa"))
        self.answer("askdirectory", self.path("out"))
        self.click(EXTRACT)
        self.assertTrue(os.path.exists(os.path.join(self.path("out"), "project", "notes.txt")))

    def test_buttons_are_disabled_while_work_runs(self) -> None:
        self.new_key()
        release = threading.Event()
        seen = {}

        def slow(paths, *, report, **kwargs):
            seen["disabled"] = all("disabled" in button.states for button in self.window.action_buttons)
            release.wait(10)
            return 0

        self.answer("askopenfilenames", ("x",))
        with patch.object(self.module.actions, "encrypt_files", slow):
            self.window.action_buttons[ENCRYPT].invoke()
            self.assertTrue(self.window.busy)
            self.assertIsNone(self.window.action_buttons[DECRYPT].invoke(), "a disabled button does nothing")
            self.answer("askyesno", False)
            self.window.close()
            self.assertFalse(self.tk_root.destroyed, "closing during work asks first")
            release.set()
            self.tk_root.run_pending()
        self.assertTrue(seen["disabled"])
        self.assertFalse(any(button.states for button in self.window.action_buttons))
        self.window.close()
        self.assertTrue(self.tk_root.destroyed)

    def test_an_unexpected_error_is_shown_and_the_window_keeps_working(self) -> None:
        self.new_key()

        def broken(paths, *, report, **kwargs):
            raise RuntimeError("a bug")

        self.answer("askopenfilenames", ("x",))
        with patch.object(self.module.actions, "encrypt_files", broken):
            self.click(ENCRYPT)
        self.assertEqual(fake_tk.MESSAGES[-1][:2], ("showerror", "Unexpected error"))
        self.assertIn("RuntimeError: a bug", self.log())
        source = self.write("after.txt", b"still works")
        self.answer("askopenfilenames", (source,))
        self.click(ENCRYPT)
        self.assertTrue(os.path.exists(source + ".bsrs"))


if __name__ == "__main__":
    unittest.main()
