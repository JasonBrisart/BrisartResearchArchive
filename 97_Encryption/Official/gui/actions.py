"""
File: gui/actions.py

Purpose
-------
What each button of the window does, without the window: encrypt files,
decrypt files, archive a folder, extract or check an archive, and make or load
a key file. Each action takes plain paths and credentials, does the work
through the brisart_security library, and reports one line per file as it
goes, so the window can show progress while the work runs on a worker thread.

Communication / relationships
-----------------------------
Imports brisart_security/stream.py (``encrypt_file``, ``decrypt_file``, the
same calls the command line's ``encrypt`` and ``decrypt`` make, so the window
and the command line make and read the same files), archive.py, keys.py, and
kdf.py (``new_params`` for password-protected archives). Used only by
gui/window.py; never imports tkinter, so tests/test_gui_actions.py runs it
without a display.

Settings / parameters
---------------------
ENCRYPTED_SUFFIX ".bsrs": encrypt_files writes ``<file>.bsrs`` beside each
file. decrypt_files writes each file back without ``.bsrs`` (any letter case),
or as ``<file>.decrypted`` when the name does not end in ``.bsrs``.
Credentials: ``key`` (bytes from a key file) and ``password`` (str). Encrypting
and creating an archive use exactly one; decrypting and reading an archive
accept both, and the file decides which it needs. ``overwrite`` replaces
existing outputs; otherwise an existing output is refused and reported.
``report(line)`` is called once per file or step.

Edge cases
----------
* A failure on one file is reported and the next file is still processed; the
  return value is the number of failures, so the window can say how many
  files did not complete. Every output is written completely or not at all
  (the library's atomic writer), so a failure never leaves a partial file.
* Only the library's own errors and OSError are caught and reported; any
  other exception is a bug and is raised to the window, which shows it.
* A file chosen for encryption that already ends in ``.bsrs`` is encrypted
  again (``name.bsrs.bsrs``), never skipped: the action does what was asked.

Known limitations
-----------------
* Speed is the library's (about 45 KiB/s): a 10 MiB file takes about four
  minutes, and a password costs about three seconds per file to derive.
* An archive is built in memory, so archiving a folder needs memory for the
  whole folder.

Examples
--------
>>> decrypted_name("report.pdf.bsrs"), decrypted_name("notes.BSRS"), decrypted_name("data.bin")
('report.pdf', 'notes', 'data.bin.decrypted')
>>> encrypted_name("report.pdf")
'report.pdf.bsrs'
"""
import os

from brisart_security import archive
from brisart_security.aead import BrisartSealError
from brisart_security.kdf import BrisartKdfError, new_params
from brisart_security.keys import BrisartKeyError, fingerprint, generate_key, load_keyfile, permission_warning, save_keyfile
from brisart_security.primitives import BrisartPrimitiveError
from brisart_security.stream import BrisartStreamError, decrypt_file, encrypt_file

ENCRYPTED_SUFFIX = ".bsrs"
DECRYPTED_SUFFIX = ".decrypted"

# The errors an action reports as an ordinary failure; anything else is a bug.
EXPECTED_ERRORS = (
    archive.BrisartArchiveError,
    BrisartKdfError,
    BrisartKeyError,
    BrisartPrimitiveError,
    BrisartSealError,
    BrisartStreamError,
    OSError,
)


def encrypted_name(path: str) -> str:
    return path + ENCRYPTED_SUFFIX


def decrypted_name(path: str) -> str:
    if path.lower().endswith(ENCRYPTED_SUFFIX) and len(os.path.basename(path)) > len(ENCRYPTED_SUFFIX):
        return path[: -len(ENCRYPTED_SUFFIX)]
    return path + DECRYPTED_SUFFIX


def _one_credential(key, password) -> dict:
    if (key is None) == (password is None):
        raise ValueError("an action that creates encrypted data needs exactly one of a key and a password")
    return {"key": key} if key is not None else {"password": password}


def encrypt_files(paths, *, key=None, password=None, overwrite=False, report=print) -> int:
    """Encrypt each file to ``<file>.bsrs``. Returns the number of files that failed."""
    credential = _one_credential(key, password)
    failures = 0
    for path in paths:
        target = encrypted_name(path)
        try:
            total = encrypt_file(path, target, overwrite=overwrite, **credential)
        except EXPECTED_ERRORS as exc:
            failures += 1
            report(f"FAILED  {path}: {exc}")
        else:
            report(f"encrypted  {path}  ->  {target}  ({total} bytes)")
    return failures


def decrypt_files(paths, *, key=None, password=None, overwrite=False, report=print) -> int:
    """Decrypt each file beside itself. Returns the number of files that failed."""
    failures = 0
    for path in paths:
        target = decrypted_name(path)
        try:
            total = decrypt_file(path, target, key=key, password=password, overwrite=overwrite)
        except EXPECTED_ERRORS as exc:
            failures += 1
            report(f"FAILED  {path}: {exc}")
        else:
            report(f"decrypted  {path}  ->  {target}  ({total} bytes)")
    return failures


def archive_folder(folder, output, *, key=None, password=None, overwrite=False, report=print) -> int:
    """Pack ``folder`` into the archive ``output``. Returns 1 on failure, else 0."""
    credential = _one_credential(key, password)
    if password is not None:
        credential["kdf_params"] = new_params()
    try:
        result = archive.create_archive(output, [folder], overwrite=overwrite, **credential)
    except EXPECTED_ERRORS as exc:
        report(f"FAILED  {output}: {exc}")
        return 1
    for path, reason in result["skipped"]:
        report(f"skipped  {path}: {reason}")
    report(f"archived  {folder}  ->  {output}  ({result['members']} files, {result['bytes']} bytes)")
    return 0


def _reader(path, key, password):
    credential = {}
    if key is not None:
        credential["key"] = key
    if password is not None:
        credential["password"] = password
    return archive.open_archive(path, **credential)


def extract_archive(path, destination, *, key=None, password=None, overwrite=False, report=print) -> int:
    """Extract every member of ``path`` under ``destination``. Returns 1 on failure, else 0."""
    try:
        written = _reader(path, key, password).extract(destination, overwrite=overwrite)
    except EXPECTED_ERRORS as exc:
        report(f"FAILED  {path}: {exc}")
        return 1
    for member in written:
        report(f"extracted  {member}")
    report(f"extracted {len(written)} files from {path} into {destination}")
    return 0


def check_archive(path, *, key=None, password=None, report=print) -> int:
    """Authenticate every member of ``path`` without writing anything. Returns 1 on failure, else 0."""
    try:
        result = _reader(path, key, password).test()
    except EXPECTED_ERRORS as exc:
        report(f"FAILED  {path}: {exc}")
        return 1
    report(f"OK  {path}: {result['members']} files, {result['bytes']} bytes authenticated")
    return 0


def create_key(path, *, overwrite=False) -> tuple[bytes, str]:
    """Write a new key file at ``path``; returns the key and its fingerprint."""
    key = generate_key()
    return key, save_keyfile(path, key, overwrite=overwrite)


def load_key(path) -> tuple[bytes, str, str | None]:
    """Read the key file at ``path``; returns the key, its fingerprint, and a permission warning or None."""
    key = load_keyfile(path)
    return key, fingerprint(key), permission_warning(path)
