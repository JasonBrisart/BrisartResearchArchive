"""
File: tests/test_stream_v3.py

Purpose
-------
Tests for BSR-STREAM-1 (brisart_security/stream.py): round trips at every
chunk-boundary size, and rejection of truncation at a chunk boundary, dropped,
duplicated, reordered or modified chunks, appended data, wrong key/context/
associated data, header tampering, hostile chunk sizes, and plaintext limits;
and password-protected streams: round trip and layout, a key-file stream left
where it started, wrong password and downgraded parameters, and hostile
parameter headers refused before any key derivation; and encrypted files
(``encrypt_file``/``decrypt_file``, behind both the command line and the
window): a file made before 0.5.0 still decrypts, password files round-trip,
the missing credential is named before anything is written, and an existing
output is refused unless ``overwrite``.

Communication / relationships
-----------------------------
Imports brisart_security/stream.py, and brisart_security/kdf.py for the
password-stream parameters. File tests write only in temporary folders.

Settings / parameters
---------------------
KEY = bytes(range(32)); chunk size 64 so multi-chunk cases stay small.
FAST_KDF: a 64-block BSR2-MHF-1 so password cases take milliseconds.
RECORD = 32-byte tag + 64-byte chunk.

Edge cases
----------
Sizes 0, 1, 63, 64, 65, 128, 129 and 640 cover empty, partial, exact and
multi-chunk endings.

Known limitations
-----------------
Behavioural only. Partial output before a late failure is a documented API
property of decrypt_stream and is not tested here; the file tests check that
decrypt_file writes nothing on failure.

Examples
--------
    python -m unittest discover -s tests -p test_stream_v3.py -v
"""
import io
import os
import tempfile
import unittest

from brisart_security.kdf import KdfParams
from brisart_security.stream import (
    HEADER_BYTES,
    PASSWORD_MAGIC,
    BrisartStreamError,
    decrypt_bytes,
    decrypt_file,
    decrypt_password_stream,
    decrypt_stream,
    encrypt_bytes,
    encrypt_file,
    encrypt_password_stream,
    encrypt_stream,
    file_needs_password,
    read_password_header,
)

KEY = bytes(range(32))
CHUNK = 64
RECORD = 32 + CHUNK


def enc(data: bytes, **kwargs) -> bytes:
    return encrypt_bytes(KEY, data, context="stream:test", chunk_size=CHUNK, **kwargs)


class StreamTests(unittest.TestCase):
    def test_round_trips(self) -> None:
        for size in (0, 1, 63, 64, 65, 128, 129, 640):
            data = bytes(i % 256 for i in range(size))
            with self.subTest(size=size):
                self.assertEqual(decrypt_bytes(KEY, enc(data), context="stream:test"), data)

    def test_structural_attacks_rejected(self) -> None:
        data = bytes(range(256))
        blob = enc(data)
        header, body = blob[:HEADER_BYTES], blob[HEADER_BYTES:]
        records = [body[i:i + RECORD] for i in range(0, len(body), RECORD)]
        attacks = {
            "truncate at boundary": header + b"".join(records[:2]),
            "drop middle": header + records[0] + b"".join(records[2:]),
            "duplicate": header + records[0] + records[0] + b"".join(records[1:]),
            "reorder": header + records[1] + records[0] + b"".join(records[2:]),
            "append": blob + b"\x00",
            "flip body": blob[:-1] + bytes([blob[-1] ^ 1]),
            "flip header": blob[:20] + bytes([blob[20] ^ 1]) + blob[21:],
            "header only": header,
        }
        for name, candidate in attacks.items():
            with self.subTest(attack=name):
                with self.assertRaises(BrisartStreamError):
                    decrypt_bytes(KEY, candidate, context="stream:test")

    def test_exact_multiple_truncation(self) -> None:
        blob = enc(b"z" * 128)
        with self.assertRaises(BrisartStreamError):
            decrypt_bytes(KEY, blob[:HEADER_BYTES + RECORD], context="stream:test")

    def test_binding(self) -> None:
        blob = enc(b"bound", associated_data=b"ad")
        for kwargs in (
            {"context": "stream:other", "associated_data": b"ad"},
            {"context": "stream:test", "associated_data": b"other"},
            {"context": "stream:test"},
        ):
            with self.assertRaises(BrisartStreamError):
                decrypt_bytes(KEY, blob, **kwargs)
        with self.assertRaises(BrisartStreamError):
            decrypt_bytes(bytes(reversed(KEY)), blob, context="stream:test", associated_data=b"ad")

    def test_hostile_chunk_size_rejected_before_allocation(self) -> None:
        blob = bytearray(enc(b"x"))
        blob[8:12] = (1 << 30).to_bytes(4, "big")
        with self.assertRaises(BrisartStreamError):
            decrypt_bytes(KEY, bytes(blob), context="stream:test")
        good = enc(b"x" * 100)
        with self.assertRaises(BrisartStreamError):
            decrypt_stream(KEY, io.BytesIO(good), io.BytesIO(), context="stream:test", max_chunk_size=32)

    def test_plaintext_limit(self) -> None:
        with self.assertRaises(BrisartStreamError):
            decrypt_bytes(KEY, enc(b"x" * 200), context="stream:test", max_plaintext_bytes=100)

    def test_parameter_validation(self) -> None:
        for action in (
            lambda: encrypt_bytes(KEY, b"x", context="c", chunk_size=10),
            lambda: encrypt_bytes(KEY, b"x", context="c", chunk_size=True),
            lambda: encrypt_bytes(b"short", b"x", context="c"),
            lambda: encrypt_bytes(KEY, "x", context="c"),
            lambda: encrypt_bytes(KEY, b"x", context=""),
        ):
            with self.assertRaises(BrisartStreamError):
                action()

    def test_randomized_output(self) -> None:
        self.assertNotEqual(enc(b"same"), enc(b"same"))


FAST_KDF = KdfParams(memory_blocks=64, passes=1, salt=bytes(range(32)))


def password_encrypt(data: bytes, params: KdfParams = FAST_KDF) -> bytes:
    out = io.BytesIO()
    encrypt_password_stream("pw", io.BytesIO(data), out, params=params, context="file", chunk_size=CHUNK)
    return out.getvalue()


def password_decrypt(blob: bytes, password: str = "pw") -> bytes:
    source, out = io.BytesIO(blob), io.BytesIO()
    params = read_password_header(source)
    decrypt_password_stream(password, params, source, out, context="file")
    return out.getvalue()


class PasswordStreamTests(unittest.TestCase):
    # The password-file format moved from cli.py into this module in 0.5.0.
    def test_round_trip_and_layout(self) -> None:
        for size in (0, 1, 64, 200):
            data = bytes(range(256))[:size]
            blob = password_encrypt(data)
            self.assertTrue(blob.startswith(PASSWORD_MAGIC + FAST_KDF.encode()))
            self.assertEqual(password_decrypt(blob), data)

    def test_a_key_file_stream_is_left_where_it_started(self) -> None:
        blob = enc(b"key file data")
        source = io.BytesIO(blob)
        self.assertIsNone(read_password_header(source))
        self.assertEqual(source.tell(), 0)
        out = io.BytesIO()
        decrypt_stream(KEY, source, out, context="stream:test")
        self.assertEqual(out.getvalue(), b"key file data")

    def test_wrong_password_and_downgraded_parameters_fail(self) -> None:
        blob = password_encrypt(b"secret")
        with self.assertRaises(BrisartStreamError):
            password_decrypt(blob, "wrong")
        weaker = KdfParams(memory_blocks=64, passes=1, salt=bytes(32))
        edited = PASSWORD_MAGIC + weaker.encode() + blob[len(PASSWORD_MAGIC) + len(FAST_KDF.encode()):]
        with self.assertRaises(BrisartStreamError):
            password_decrypt(edited)

    def test_hostile_header_is_refused_before_deriving(self) -> None:
        big = KdfParams(memory_blocks=1 << 16, passes=1, salt=bytes(32))
        source = io.BytesIO(PASSWORD_MAGIC + big.encode())
        with self.assertRaises(BrisartStreamError):
            read_password_header(source, max_memory_blocks=1 << 10)
        with self.assertRaises(BrisartStreamError):
            read_password_header(io.BytesIO(PASSWORD_MAGIC + b"short"))


class FileTests(unittest.TestCase):
    """encrypt_file and decrypt_file: the one implementation behind the command line and the window."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.plain = os.path.join(self.tmp.name, "plain.txt")
        with open(self.plain, "wb") as handle:
            handle.write(b"file contents " * 500)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def path(self, name: str) -> str:
        return os.path.join(self.tmp.name, name)

    def test_a_file_from_before_0_5_0_still_decrypts(self) -> None:
        # Before 0.5.0 the command line encrypted files itself, as a plain stream under the
        # context "bsr2-cli:file". FILE_CONTEXT must stay that string, or those files are lost.
        old = self.path("old.bsrs")
        with open(self.plain, "rb") as source, open(old, "wb") as destination:
            encrypt_stream(KEY, source, destination, context="bsr2-cli:file")
        self.assertEqual(decrypt_file(old, self.path("out.txt"), key=KEY), 7000)
        self.assertFalse(file_needs_password(old))

    def test_password_file_round_trip(self) -> None:
        encrypt_file(self.plain, self.path("p.bsrs"), password="pw", params=FAST_KDF)
        self.assertTrue(file_needs_password(self.path("p.bsrs")))
        decrypt_file(self.path("p.bsrs"), self.path("p.txt"), password="pw")
        with open(self.path("p.txt"), "rb") as handle:
            self.assertEqual(handle.read(), b"file contents " * 500)

    def test_the_missing_credential_is_named_before_anything_is_written(self) -> None:
        encrypt_file(self.plain, self.path("k.bsrs"), key=KEY)
        encrypt_file(self.plain, self.path("p.bsrs"), password="pw", params=FAST_KDF)
        with self.assertRaisesRegex(BrisartStreamError, "password protected"):
            decrypt_file(self.path("p.bsrs"), self.path("x"), key=KEY)
        with self.assertRaisesRegex(BrisartStreamError, "key file"):
            decrypt_file(self.path("k.bsrs"), self.path("x"), password="pw")
        with self.assertRaises(BrisartStreamError):
            decrypt_file(self.path("k.bsrs"), self.path("x"), key=bytes(32))
        self.assertFalse(os.path.exists(self.path("x")), "no output after any refusal or failure")
        for credentials in ({}, {"key": KEY, "password": "pw"}):
            with self.assertRaises(BrisartStreamError):
                encrypt_file(self.plain, self.path("y"), **credentials)
        self.assertFalse(os.path.exists(self.path("y")))

    def test_an_existing_output_is_refused_unless_overwrite(self) -> None:
        encrypt_file(self.plain, self.path("k.bsrs"), key=KEY)
        with self.assertRaisesRegex(BrisartStreamError, "refusing to overwrite"):
            encrypt_file(self.plain, self.path("k.bsrs"), key=KEY)
        encrypt_file(self.plain, self.path("k.bsrs"), key=KEY, overwrite=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
