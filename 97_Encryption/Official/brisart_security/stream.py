"""
File: brisart_security/stream.py

Purpose
-------
BSR-STREAM-1: chunked authenticated encryption for inputs of any size, built on
BSR2-S64. Each chunk is sealed SIV-style with its index and a final-chunk flag
bound into the tag, so reordering, dropping, duplicating, truncating, or
extending chunks is detected (the STREAM construction pattern). Archive
entries and encrypted files (.bsrs) use this format. A password-protected
stream is the same stream behind a header that carries the BSR2-MHF-1
parameters its key was derived with. ``encrypt_file`` and ``decrypt_file``
turn a file into an encrypted file and back, with a key or a password; the
command line and the window both call them, so both make the same files.

Wire format::

    header  = "BSRS" | ver=1 | suite=1 | flags=0 | rsv=0 | u32 chunk_size
              | randomizer(32) | commitment(32) | header_tag(32)      (108 bytes)
    record  = tag(32) | chunk ciphertext       (chunk_size bytes except last)
    keys    = derive_keys64(key, "BSR2/v3/stream/keys", header[:12], randomizer)
    tag_i   = mac64(mac, "BSR2/v3/stream/chunk", u64(i)|final, header_tag, p_i)
    c_i     = p_i XOR keystream64(enc, tag_i | u64(i) | final)

    password stream = "BSRPW001" | BSR2-MHF-1 parameter block (73 bytes) | stream
                      (the stream's associated data is "BSRPW001" | block)

Communication / relationships
-----------------------------
Imports brisart_security/sponge.py, brisart_security/primitives.py
(``constant_time_equal``), brisart_security/entropy.py, brisart_security/kdf.py
(password streams), and brisart_security/atomic_file.py (encrypted files are
written completely or not at all). Used by brisart_security/archive.py, cli.py
(``encrypt``/``decrypt``), and gui/actions.py (Encrypt Files, Decrypt Files);
covered by tests/test_stream_v3.py.

Settings / parameters
---------------------
DEFAULT_CHUNK_SIZE 65,536; MIN_CHUNK_SIZE 64; MAX_CHUNK_SIZE 16 MiB
MAX_CHUNKS 2**40; HEADER_BYTES 108; TAG_BYTES 32
MAX_CONTEXT_BYTES 4096; MAX_ASSOCIATED_DATA_BYTES 1 MiB
PASSWORD_MAGIC b"BSRPW001"; ``read_password_header`` refuses parameters above
``max_memory_blocks`` (default kdf.MAX_MEMORY_BLOCKS) before deriving anything.
FILE_CONTEXT "bsr2-cli:file": the context of every encrypted file; fixed, since
a file only decrypts under the context it was encrypted with.

Edge cases
----------
* Empty input produces exactly one empty final chunk.
* An input whose length is a multiple of the chunk size ends with a full-size
  final chunk; the reader detects it by EOF look-ahead, and the final flag in
  the tag makes a cut at a chunk boundary fail authentication.
* ``decrypt_stream`` rejects a header chunk size above ``max_chunk_size`` before
  allocating anything, and rejects any byte after the final chunk.
* A password stream binds its header as associated data, so editing the
  parameters (downgrading the memory size, say) fails authentication. A stream
  without the header is left where it started by ``read_password_header``.
  Before 0.5.0 this format was written and read only inside cli.py.
* ``decrypt_file`` reads the file's first bytes to decide between password and
  key, and refuses with a message that names the one that is missing, before
  deriving anything or creating the output. ``encrypt_file`` needs exactly one
  of the two.

Known limitations
-----------------
* ``decrypt_stream`` writes each chunk as soon as that chunk verifies. A
  truncated stream is reported at the end, after earlier chunks were written.
  Callers that need all-or-nothing output must write to a temporary file and
  rename on success; ``encrypt_file`` and ``decrypt_file`` do.
* Unanalysed construction; research use only.

Examples
--------
>>> from brisart_security.stream import encrypt_bytes, decrypt_bytes
>>> key = bytes(range(32))
>>> blob = encrypt_bytes(key, b"x" * 1000, context="file:demo", chunk_size=256)
>>> decrypt_bytes(key, blob, context="file:demo")[:3]
b'xxx'
"""
import io

from brisart_security.atomic_file import atomic_writer
from brisart_security.entropy import BrisartEntropyError, system_entropy
from brisart_security.kdf import ENCODED_PARAMS_BYTES, MAX_MEMORY_BLOCKS, BrisartKdfError, KdfParams, derive_key, new_params
from brisart_security.primitives import constant_time_equal
from brisart_security.sponge import derive_keys64, keystream64, mac64, xor_into

MAGIC = b"BSRS"
FORMAT_VERSION = 1
SUITE_ID = 1
TAG_BYTES = 32
RANDOMIZER_BYTES = 32
HEADER_BYTES = 12 + RANDOMIZER_BYTES + 32 + TAG_BYTES
DEFAULT_CHUNK_SIZE = 64 * 1024
MIN_CHUNK_SIZE = 64
MAX_CHUNK_SIZE = 16 * 1024 * 1024
MAX_CHUNKS = 1 << 40
MIN_KEY_BYTES = 32
MAX_KEY_BYTES = 1024
MAX_CONTEXT_BYTES = 4096
MAX_ASSOCIATED_DATA_BYTES = 1024 * 1024
PASSWORD_MAGIC = b"BSRPW001"
# The context every encrypted file (.bsrs) is bound to. The name comes from the
# command line, which owned file encryption before 0.5.0; changing it would make
# every existing file unreadable.
FILE_CONTEXT = "bsr2-cli:file"


class BrisartStreamError(Exception):
    """Raised when stream encryption or decryption fails."""


def _require_key(key: bytes) -> None:
    if not isinstance(key, bytes) or not MIN_KEY_BYTES <= len(key) <= MAX_KEY_BYTES:
        raise BrisartStreamError("key must be 32 to 1024 bytes")


def _context(context: str) -> bytes:
    if not isinstance(context, str) or not context:
        raise BrisartStreamError("context must be a non-empty string")
    try:
        data = context.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise BrisartStreamError("context is not valid UTF-8 text") from exc
    if len(data) > MAX_CONTEXT_BYTES:
        raise BrisartStreamError("context exceeds the size limit")
    return data


def _ad(value: bytes) -> bytes:
    if not isinstance(value, bytes):
        raise BrisartStreamError("associated data must be bytes")
    if len(value) > MAX_ASSOCIATED_DATA_BYTES:
        raise BrisartStreamError("associated data exceeds the size limit")
    return value


def _read_exact(source, size: int) -> bytes:
    parts = []
    remaining = size
    while remaining:
        block = source.read(remaining)
        if not block:
            break
        if not isinstance(block, (bytes, bytearray)):
            raise BrisartStreamError("source must be opened in binary mode")
        parts.append(bytes(block))
        remaining -= len(block)
    return b"".join(parts)


def _chunk_tag(mac_key: bytes, index: int, final: bool, header_tag: bytes, data: bytes) -> bytes:
    position = index.to_bytes(8, "big") + (b"\x01" if final else b"\x00")
    return mac64(mac_key, b"BSR2/v3/stream/chunk", position, header_tag, data, output_bytes=TAG_BYTES)


def _chunk_stream(enc_key: bytes, tag: bytes, index: int, final: bool, length: int) -> bytes:
    nonce = tag + index.to_bytes(8, "big") + (b"\x01" if final else b"\x00")
    return keystream64(enc_key, nonce, length, b"BSR2/v3/stream/keystream")


def _derive(key: bytes, prefix: bytes) -> list[bytes]:
    return derive_keys64(key, b"BSR2/v3/stream/keys", prefix[:12], prefix[12:44], count=3)


def _header_tag(mac_key: bytes, prefix: bytes, commitment: bytes, context: bytes, ad: bytes) -> bytes:
    return mac64(mac_key, b"BSR2/v3/stream/header", prefix + commitment, context, ad, output_bytes=TAG_BYTES)


def encrypt_stream(
    key: bytes,
    source,
    destination,
    *,
    context: str,
    associated_data: bytes = b"",
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    rng=None,
) -> int:
    """Encrypt everything readable from ``source`` into ``destination``.

    Returns the number of plaintext bytes processed.
    """
    _require_key(key)
    context_bytes = _context(context)
    ad = _ad(associated_data)
    if type(chunk_size) is not int or not MIN_CHUNK_SIZE <= chunk_size <= MAX_CHUNK_SIZE:
        raise BrisartStreamError("chunk size must be between 64 bytes and 16 MiB")
    try:
        randomizer = system_entropy(RANDOMIZER_BYTES)
    except BrisartEntropyError as exc:
        raise BrisartStreamError("fresh entropy failed while producing randomizer") from exc
    if rng is not None:
        try:
            contribution = rng.generate(RANDOMIZER_BYTES, b"BSR2/v3/stream/randomizer/" + context_bytes[:256])
        except Exception as exc:
            raise BrisartStreamError("generator failed while producing randomizer") from exc
        if not isinstance(contribution, bytes) or len(contribution) != RANDOMIZER_BYTES:
            raise BrisartStreamError("generator randomizer must be exactly 32 bytes")
        randomizer = xor_into(randomizer, contribution)
    prefix = MAGIC + bytes((FORMAT_VERSION, SUITE_ID, 0, 0)) + chunk_size.to_bytes(4, "big") + randomizer
    enc_key, mac_key, commitment = _derive(key, prefix)
    header_tag = _header_tag(mac_key, prefix, commitment, context_bytes, ad)
    destination.write(prefix + commitment + header_tag)
    total = 0
    index = 0
    current = _read_exact(source, chunk_size)
    while True:
        following = _read_exact(source, chunk_size) if len(current) == chunk_size else b""
        final = not following
        if index >= MAX_CHUNKS:
            raise BrisartStreamError("stream exceeds the chunk limit")
        tag = _chunk_tag(mac_key, index, final, header_tag, current)
        destination.write(tag + xor_into(current, _chunk_stream(enc_key, tag, index, final, len(current))))
        total += len(current)
        index += 1
        if final:
            return total
        current = following


def read_header(source, *, max_chunk_size: int = MAX_CHUNK_SIZE) -> tuple[bytes, int]:
    """Read and structurally validate a stream header. Returns (header, chunk_size)."""
    header = _read_exact(source, HEADER_BYTES)
    if len(header) != HEADER_BYTES or header[:4] != MAGIC:
        raise BrisartStreamError("not a BSR stream")
    if header[4] != FORMAT_VERSION or header[5] != SUITE_ID:
        raise BrisartStreamError("unsupported stream format")
    if header[6] or header[7]:
        raise BrisartStreamError("reserved stream header bits are set")
    chunk_size = int.from_bytes(header[8:12], "big")
    if not MIN_CHUNK_SIZE <= chunk_size <= min(max_chunk_size, MAX_CHUNK_SIZE):
        raise BrisartStreamError("stream chunk size is outside the permitted range")
    return header, chunk_size


def decrypt_stream(
    key: bytes,
    source,
    destination,
    *,
    context: str,
    associated_data: bytes = b"",
    max_chunk_size: int = MAX_CHUNK_SIZE,
    max_plaintext_bytes: int | None = None,
) -> int:
    """Verify and decrypt a BSR-STREAM-1 stream. Returns plaintext byte count."""
    _require_key(key)
    context_bytes = _context(context)
    ad = _ad(associated_data)
    header, chunk_size = read_header(source, max_chunk_size=max_chunk_size)
    prefix = header[:44]
    commitment = header[44:76]
    provided_header_tag = header[76:HEADER_BYTES]
    enc_key, mac_key, expected_commitment = _derive(key, prefix)
    if not constant_time_equal(expected_commitment, commitment):
        raise BrisartStreamError("authentication failed")
    header_tag = _header_tag(mac_key, prefix, expected_commitment, context_bytes, ad)
    if not constant_time_equal(header_tag, provided_header_tag):
        raise BrisartStreamError("authentication failed")
    record_size = TAG_BYTES + chunk_size
    total = 0
    index = 0
    current = _read_exact(source, record_size)
    while True:
        if len(current) < TAG_BYTES:
            raise BrisartStreamError("stream is truncated")
        following = _read_exact(source, record_size) if len(current) == record_size else b""
        final = not following
        tag = current[:TAG_BYTES]
        ciphertext = current[TAG_BYTES:]
        plaintext = xor_into(ciphertext, _chunk_stream(enc_key, tag, index, final, len(ciphertext)))
        expected = _chunk_tag(mac_key, index, final, header_tag, plaintext)
        if not constant_time_equal(expected, tag):
            raise BrisartStreamError("authentication failed")
        total += len(plaintext)
        if max_plaintext_bytes is not None and total > max_plaintext_bytes:
            raise BrisartStreamError("stream exceeds the permitted plaintext size")
        destination.write(plaintext)
        index += 1
        if index > MAX_CHUNKS:
            raise BrisartStreamError("stream exceeds the chunk limit")
        if final:
            if source.read(1):
                raise BrisartStreamError("trailing data after final chunk")
            return total
        current = following


def encrypt_bytes(key: bytes, data: bytes, *, context: str, associated_data: bytes = b"", chunk_size: int = DEFAULT_CHUNK_SIZE, rng=None) -> bytes:
    if not isinstance(data, bytes):
        raise BrisartStreamError("data must be bytes")
    output = io.BytesIO()
    encrypt_stream(key, io.BytesIO(data), output, context=context, associated_data=associated_data, chunk_size=chunk_size, rng=rng)
    return output.getvalue()


def decrypt_bytes(key: bytes, blob: bytes, *, context: str, associated_data: bytes = b"", max_plaintext_bytes: int | None = None) -> bytes:
    if not isinstance(blob, bytes):
        raise BrisartStreamError("blob must be bytes")
    source = io.BytesIO(blob)
    output = io.BytesIO()
    decrypt_stream(key, source, output, context=context, associated_data=associated_data, max_plaintext_bytes=max_plaintext_bytes)
    return output.getvalue()


# ---------------------------------------------------------------------------
# Password-protected streams: "BSRPW001" | BSR2-MHF-1 parameter block | stream
# ---------------------------------------------------------------------------

def _password_header(params: KdfParams) -> bytes:
    return PASSWORD_MAGIC + params.encode()


def encrypt_password_stream(
    password,
    source,
    destination,
    *,
    params: KdfParams,
    context: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> int:
    """Encrypt ``source`` under a key derived from ``password`` with ``params``.

    Writes the password header and then a BSR-STREAM-1 stream whose associated
    data is that header. Returns the number of plaintext bytes.
    """
    if not isinstance(params, KdfParams):
        raise BrisartStreamError("params must be a KdfParams instance")
    header = _password_header(params)
    key = derive_key(password, params)
    destination.write(header)
    return encrypt_stream(key, source, destination, context=context, associated_data=header, chunk_size=chunk_size)


def read_password_header(source, *, max_memory_blocks: int = MAX_MEMORY_BLOCKS) -> KdfParams | None:
    """Return the KDF parameters of a password-protected stream, or None.

    When ``source`` starts with a password header, the header is consumed and
    its parameters returned (refused if they ask for more than
    ``max_memory_blocks``). Otherwise ``source`` is moved back to where it
    started, ready for ``decrypt_stream``; it must then be seekable.
    """
    start = source.tell()
    head = _read_exact(source, len(PASSWORD_MAGIC))
    if head != PASSWORD_MAGIC:
        source.seek(start)
        return None
    block = _read_exact(source, ENCODED_PARAMS_BYTES)
    try:
        return KdfParams.decode(block, max_memory_blocks=max_memory_blocks)
    except BrisartKdfError as exc:
        raise BrisartStreamError(f"password header is invalid: {exc}") from exc


def decrypt_password_stream(
    password,
    params: KdfParams,
    source,
    destination,
    *,
    context: str,
    max_memory_blocks: int = MAX_MEMORY_BLOCKS,
) -> int:
    """Decrypt the stream that follows a header read by ``read_password_header``."""
    key = derive_key(password, params, max_memory_blocks=max_memory_blocks)
    return decrypt_stream(key, source, destination, context=context, associated_data=_password_header(params))


# ---------------------------------------------------------------------------
# Encrypted files (.bsrs): a stream or a password stream in a file of its own
# ---------------------------------------------------------------------------

def file_needs_password(path) -> bool:
    """True when the encrypted file at ``path`` is password protected, False for a key-file one."""
    with open(path, "rb") as handle:
        return handle.read(len(PASSWORD_MAGIC)) == PASSWORD_MAGIC


def encrypt_file(
    input_path,
    output_path,
    *,
    key: bytes | None = None,
    password=None,
    params: KdfParams | None = None,
    context: str = FILE_CONTEXT,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overwrite: bool = False,
) -> int:
    """Encrypt the file at ``input_path`` into ``output_path`` with a key or a password.

    Exactly one of ``key`` and ``password`` is given; a password uses ``params``
    (default: kdf.new_params()). The output is written completely or not at
    all. Returns the number of plaintext bytes.
    """
    if (key is None) == (password is None):
        raise BrisartStreamError("give exactly one of a key and a password")
    with open(input_path, "rb") as source, atomic_writer(output_path, overwrite=overwrite, refusal=BrisartStreamError) as destination:
        if key is not None:
            return encrypt_stream(key, source, destination, context=context, chunk_size=chunk_size)
        return encrypt_password_stream(
            password, source, destination, params=params or new_params(), context=context, chunk_size=chunk_size,
        )


def decrypt_file(
    input_path,
    output_path,
    *,
    key: bytes | None = None,
    password=None,
    context: str = FILE_CONTEXT,
    max_memory_blocks: int = MAX_MEMORY_BLOCKS,
    overwrite: bool = False,
) -> int:
    """Decrypt the file at ``input_path`` into ``output_path``.

    The file says whether it needs a password or a key; the matching one of
    ``key`` and ``password`` must be given (passing both is allowed). Nothing
    is written unless the whole file authenticates. Returns the number of
    plaintext bytes.
    """
    with open(input_path, "rb") as source:
        params = read_password_header(source, max_memory_blocks=max_memory_blocks)
        if params is not None and password is None:
            raise BrisartStreamError("this file is password protected: give its password")
        if params is None and key is None:
            raise BrisartStreamError("this file was encrypted with a key file: give that key")
        with atomic_writer(output_path, overwrite=overwrite, refusal=BrisartStreamError) as destination:
            if params is not None:
                return decrypt_password_stream(
                    password, params, source, destination, context=context, max_memory_blocks=max_memory_blocks,
                )
            return decrypt_stream(key, source, destination, context=context)
