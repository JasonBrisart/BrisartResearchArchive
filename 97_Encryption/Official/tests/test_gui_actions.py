"""
File: tests/test_gui_actions.py

Purpose
-------
Test what the window's buttons do (gui/actions.py), without a window: files
encrypt and decrypt beside themselves under the names the window promises,
with a key file or a password; a failing file is reported and the rest still
run; archives are made from a folder, checked, and extracted; key files are
created and loaded; and the files made here are the same files the command
line makes and reads.

Communication / relationships
-----------------------------
Imports gui/actions.py, cli.py (to show the two front ends interoperate), and
brisart_security/keys.py and kdf.py. Writes only inside temporary folders.

Settings / parameters
---------------------
Password tests patch ``brisart_security.stream.new_params`` and
``gui.actions.new_params`` to a 64-block (8 KiB) BSR2-MHF-1 so they run in
well under a second; the format is the same at every size.

Edge cases
----------
Decryption of a name that does not end in .bsrs, a mixed batch where one file
fails, an existing output with and without ``overwrite``, a file that needs a
password when only a key is given, and credentials given twice or not at all.

Known limitations
-----------------
Speed is not measured here (tools/benchmark.py does that).

Examples
--------
    python -m unittest discover -s tests -p test_gui_actions.py -v
"""
import contextlib
import io
import os
import tempfile
import unittest
from unittest.mock import patch

import cli
from brisart_security.kdf import new_params
from brisart_security.keys import generate_key, save_keyfile
from gui import actions

FAST_PARAMS = lambda: new_params(memory_blocks=64)  # noqa: E731 - small KDF for test speed


class ActionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.key = generate_key()
        self.lines: list[str] = []

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def path(self, name: str) -> str:
        return os.path.join(self.root, name)

    def write(self, name: str, data: bytes) -> str:
        path = self.path(name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def read(self, name: str) -> bytes:
        with open(self.path(name), "rb") as handle:
            return handle.read()

    def test_output_names(self) -> None:
        self.assertEqual(actions.encrypted_name("a/b.txt"), "a/b.txt.bsrs")
        self.assertEqual(actions.decrypted_name("a/b.txt.bsrs"), "a/b.txt")
        self.assertEqual(actions.decrypted_name("a/B.TXT.BSRS"), "a/B.TXT")
        self.assertEqual(actions.decrypted_name("a/b.txt"), "a/b.txt.decrypted")
        self.assertEqual(actions.decrypted_name("a/.bsrs"), "a/.bsrs.decrypted", "a name that is only the suffix keeps a name")

    def test_files_round_trip_with_a_key_and_a_failure_does_not_stop_the_batch(self) -> None:
        first = self.write("one.txt", b"first file " * 300)
        second = self.write("two.bin", bytes(range(256)) * 9)
        missing = self.path("missing.txt")
        failures = actions.encrypt_files([first, missing, second], key=self.key, report=self.lines.append)
        self.assertEqual(failures, 1)
        self.assertIn("FAILED", self.lines[1])
        self.assertTrue(os.path.exists(first + ".bsrs") and os.path.exists(second + ".bsrs"))
        os.remove(first)
        os.remove(second)
        self.lines.clear()
        self.assertEqual(actions.decrypt_files([first + ".bsrs", second + ".bsrs"], key=self.key, report=self.lines.append), 0)
        self.assertEqual(self.read("one.txt"), b"first file " * 300)
        self.assertEqual(self.read("two.bin"), bytes(range(256)) * 9)
        self.assertTrue(all(line.startswith("decrypted") for line in self.lines))

    def test_an_existing_output_is_refused_unless_overwrite(self) -> None:
        source = self.write("doc.txt", b"version one")
        actions.encrypt_files([source], key=self.key, report=self.lines.append)
        self.assertEqual(actions.decrypt_files([source + ".bsrs"], key=self.key, report=self.lines.append), 1)
        self.assertIn("refusing to overwrite", self.lines[-1])
        self.assertEqual(self.read("doc.txt"), b"version one")
        self.write("doc.txt", b"edited since")
        self.assertEqual(actions.decrypt_files([source + ".bsrs"], key=self.key, overwrite=True, report=self.lines.append), 0)
        self.assertEqual(self.read("doc.txt"), b"version one")

    def test_password_files_and_the_wrong_credential(self) -> None:
        source = self.write("secret.txt", b"password protected")
        with patch("brisart_security.stream.new_params", FAST_PARAMS):
            self.assertEqual(actions.encrypt_files([source], password="correct horse", report=self.lines.append), 0)
        os.remove(source)
        self.assertEqual(actions.decrypt_files([source + ".bsrs"], key=self.key, report=self.lines.append), 1)
        self.assertIn("password protected", self.lines[-1])
        self.assertEqual(actions.decrypt_files([source + ".bsrs"], password="wrong", report=self.lines.append), 1)
        self.assertFalse(os.path.exists(source), "a failed decryption writes nothing")
        self.assertEqual(actions.decrypt_files([source + ".bsrs"], key=self.key, password="correct horse", report=self.lines.append), 0)
        self.assertEqual(self.read("secret.txt"), b"password protected")

    def test_creating_needs_exactly_one_credential(self) -> None:
        source = self.write("x.txt", b"x")
        for credentials in ({}, {"key": self.key, "password": "p"}):
            with self.assertRaises(ValueError):
                actions.encrypt_files([source], report=self.lines.append, **credentials)
            with self.assertRaises(ValueError):
                actions.archive_folder(self.root, self.path("x.bsa"), report=self.lines.append, **credentials)

    def test_window_and_command_line_make_the_same_files(self) -> None:
        keyfile = self.path("lab.key")
        save_keyfile(keyfile, self.key)
        source = self.write("shared.txt", b"made by the window, read by the command line")
        actions.encrypt_files([source], key=self.key, report=self.lines.append)
        with contextlib.redirect_stdout(io.StringIO()):
            code = cli.main(["decrypt", source + ".bsrs", self.path("by-cli.txt"), "--key-file", keyfile])
            self.assertEqual(code, 0)
            self.assertEqual(cli.main(["encrypt", source, self.path("by-cli.bsrs"), "--key-file", keyfile]), 0)
        self.assertEqual(self.read("by-cli.txt"), b"made by the window, read by the command line")
        self.assertEqual(actions.decrypt_files([self.path("by-cli.bsrs")], key=self.key, report=self.lines.append), 0)
        self.assertEqual(self.read("by-cli"), b"made by the window, read by the command line")

    def test_archive_a_folder_check_and_extract(self) -> None:
        self.write("project/readme.txt", b"read me")
        self.write("project/data/values.bin", bytes(1000))
        output = self.path("project.bsa")
        self.assertEqual(actions.archive_folder(self.path("project"), output, key=self.key, report=self.lines.append), 0)
        self.assertEqual(actions.check_archive(output, key=self.key, report=self.lines.append), 0)
        self.assertIn("2 files", self.lines[-1])
        self.assertEqual(actions.check_archive(output, key=generate_key(), report=self.lines.append), 1)
        self.assertEqual(actions.extract_archive(output, self.path("restored"), key=self.key, report=self.lines.append), 0)
        with open(os.path.join(self.path("restored"), "project", "data", "values.bin"), "rb") as handle:
            self.assertEqual(handle.read(), bytes(1000))
        self.assertEqual(actions.archive_folder(self.path("project"), output, key=self.key, report=self.lines.append), 1)
        self.assertIn("refusing to overwrite", self.lines[-1])

    def test_password_archive(self) -> None:
        self.write("folder/a.txt", b"alpha")
        output = self.path("folder.bsa")
        with patch("gui.actions.new_params", FAST_PARAMS):
            self.assertEqual(actions.archive_folder(self.path("folder"), output, password="pw", report=self.lines.append), 0)
        self.assertEqual(actions.check_archive(output, key=self.key, password="pw", report=self.lines.append), 0)

    def test_create_and_load_a_key(self) -> None:
        path = self.path("new.key")
        key, printed = actions.create_key(path)
        loaded, printed_again, _ = actions.load_key(path)
        self.assertEqual((loaded, printed_again), (key, printed))
        with self.assertRaises(actions.EXPECTED_ERRORS):
            actions.create_key(path)
        self.write("broken.key", b"{}")
        with self.assertRaises(actions.EXPECTED_ERRORS):
            actions.load_key(self.path("broken.key"))


if __name__ == "__main__":
    unittest.main()
