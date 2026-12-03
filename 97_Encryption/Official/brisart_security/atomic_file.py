"""
File: brisart_security/atomic_file.py

Purpose
-------
The one way this toolkit writes an output file: completely or not at all. A
reader, or a machine that loses power, sees either the previous file (or no
file) or the complete new one, never a part. Key files, archives, recovery
records, volumes, extracted members, and every file the command line writes
go through here.

Communication / relationships
-----------------------------
Imports ``system_entropy`` (brisart_security/entropy.py) for the temporary
name and ``hex_encode`` (brisart_security/primitives.py). Used by
brisart_security/keys.py (key files), brisart_security/archive.py (archives,
records, volumes, extraction), and cli.py (encrypt, decrypt, seal, unseal).
Each caller passes its own error class for a refused overwrite, so the
message a person sees names the operation.

Settings / parameters
---------------------
atomic_writer(path, *, overwrite, refusal=FileExistsError, mode=0o600) is a
context manager that yields a binary handle; write_atomically(path, data,
...) writes bytes in one call. ``mode`` is the permission of the new file on
POSIX (it is created with it, so it is never readable by others, even
briefly). PARTIAL_SUFFIX ".partial" ends every temporary name.

Edge cases
----------
* The data goes to ``.<name>.<random>.partial`` beside the target, is flushed
  and fsynced, and only then renamed over the target, so the rename never
  publishes a file whose contents are still in the operating system's cache.
* An existing target is refused with ``refusal`` unless ``overwrite`` is true.
  With ``overwrite`` the old file is untouched until the rename; a failure at
  any point (an exception in the ``with`` block, a full disk, an interrupt)
  removes the temporary file and leaves the old file as it was.
* A target that is an existing directory is refused even with ``overwrite``.
* Without ``overwrite``, a file created at the target by another process after
  the check is replaced by the rename; the check is advisory, as it is for
  every rename-based writer.

Known limitations
-----------------
The directory entry itself is not fsynced, so after a power loss the rename
may be undone and the old file (or no file) found again; the contents of
whatever file is found are complete. Windows cannot rename over a file that
another program holds open; that surfaces as the OSError Windows raises.

Examples
--------
    from brisart_security.atomic_file import atomic_writer, write_atomically

    write_atomically("notes.bsa", blob, overwrite=False)
    with atomic_writer("big.bsrs", overwrite=True) as handle:
        handle.write(header)
"""
import contextlib
import os

from brisart_security.entropy import system_entropy
from brisart_security.primitives import hex_encode

PARTIAL_SUFFIX = ".partial"


@contextlib.contextmanager
def atomic_writer(path, *, overwrite: bool, refusal=FileExistsError, mode: int = 0o600):
    """Yield a binary handle whose contents replace ``path`` only if the block succeeds."""
    path = os.fspath(path)
    if os.path.isdir(path):
        raise refusal(f"refusing to replace a directory with a file: {path}")
    if os.path.lexists(path) and not overwrite:
        raise refusal(f"refusing to overwrite existing path: {path}")
    directory = os.path.dirname(os.path.abspath(path))
    temporary = os.path.join(directory, f".{os.path.basename(path)}.{hex_encode(system_entropy(6))}{PARTIAL_SUFFIX}")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), mode)
    try:
        with os.fdopen(fd, "wb") as handle:
            yield handle
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        if os.path.exists(temporary):
            os.remove(temporary)
        raise


def write_atomically(path, data: bytes, *, overwrite: bool, refusal=FileExistsError, mode: int = 0o600) -> None:
    """Write ``data`` to ``path`` completely or not at all."""
    with atomic_writer(path, overwrite=overwrite, refusal=refusal, mode=mode) as handle:
        handle.write(data)
