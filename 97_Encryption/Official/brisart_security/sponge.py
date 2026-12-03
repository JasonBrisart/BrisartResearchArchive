"""
File: brisart_security/sponge.py

Purpose
-------
BSR2-S64: the incremental, rate-64 sponge that every 0.4.0 construction is built
on. It reuses the frozen 32-round BSR2 permutation and provides one hashing
object (``Sponge64``) plus four fixed modes: unkeyed hash (``hash64``), keyed
MAC (``mac64``), keystream (``keystream64``), and multi-key derivation
(``derive_keys64``).

Communication / relationships
-----------------------------
Imports ``permute_unchecked``, ``frame``, ``MASK64`` and the parameter tables from
brisart_security/primitives.py. Consumed by brisart_security/aead.py,
brisart_security/stream.py, brisart_security/kdf.py, brisart_security/keys.py,
and brisart_security/archive.py.

Settings / parameters
---------------------
S64_RATE_BYTES     64 bytes absorbed/squeezed per permutation (words 0-7).
S64_CAPACITY_BYTES 64 bytes never output (words 8-15); 512-bit capacity.
S64_IV_TWEAK       XORed into word 15 of the initial value so no BSR2-S64
                   state can coincide with a legacy rate-32 initial state.
MAX_S64_OUTPUT     32 MiB ceiling per squeeze request. It must cover the
                   largest keystream any format asks for: a sealed message's
                   payload is the 8-byte length field plus up to 16 MiB of
                   plaintext plus padding (16.5 MiB with Padmé), and a stream
                   chunk is at most 16 MiB. Before 0.5.0 the ceiling was 16 MiB,
                   so sealing near the 16 MiB plaintext limit always failed.

Edge cases
----------
* Absorbing after squeezing raises; a Sponge64 is absorb-then-squeeze only.
* Padding is pad10*1 inside the rate (0x80 ... 0x01, or 0x81 when they share
  one byte), so absorbing b"" and absorbing b"\\x80" produce different states.
* Every mode frames its variable-length inputs with ``frame`` so concatenation
  ambiguity is impossible.

Known limitations
-----------------
* Rate 64 / capacity 512 is a design choice that has not been analysed. The
  BSR2 permutation is not one-to-one (docs/CRYPTANALYSIS.md section 3): two
  inputs that differ only in the rate collide after 32 rounds when the
  capacity holds one specific value. No attack on these modes is known, but
  the generic sponge bounds for an ideal permutation do not apply.
* One permutation call per 64 bytes absorbed or squeezed, so throughput is the
  permutation's (about 0.65 ms per call on CPython 3.12 since 0.5.0, roughly
  95 KiB/s of keystream); this is research software, not a bulk cipher.

Examples
--------
>>> from brisart_security.sponge import hash64, mac64, keystream64
>>> len(hash64(b"data", b"BSR2/v3/example", 32))
32
>>> len(keystream64(bytes(32), bytes(32), 100))
100
"""
import struct

from brisart_security.primitives import (
    BrisartPrimitiveError,
    INITIAL_STATE_CONSTANT,
    MASK64,
    ROUND_CONSTANTS,
    STATE_WORDS,
    frame,
    permute_unchecked,
)

S64_RATE_BYTES = 64
S64_RATE_WORDS = 8
S64_CAPACITY_BYTES = 64
S64_IV_TWEAK = 0x4253523253363401  # "BSR2S64\x01"
MAX_S64_OUTPUT = 32 * 1024 * 1024
MIN_KEY_BYTES = 16
_RATE_WORDS = struct.Struct(">8Q")

_IV = tuple(
    (
        (ROUND_CONSTANTS[(index + 7) % len(ROUND_CONSTANTS)] ^ ((index + 1) * INITIAL_STATE_CONSTANT))
        ^ (S64_IV_TWEAK if index == 15 else 0)
    )
    & MASK64
    for index in range(STATE_WORDS)
)
_DOMAIN_CACHE: dict[bytes, tuple[int, ...]] = {}


def _domain_state(domain: bytes) -> list[int]:
    if not isinstance(domain, bytes) or not domain:
        raise BrisartPrimitiveError("sponge domain must be non-empty bytes")
    cached = _DOMAIN_CACHE.get(domain)
    if cached is not None:
        return list(cached)
    sponge = Sponge64.__new__(Sponge64)
    sponge._state = list(_IV)
    sponge._buffer = bytearray()
    sponge._squeezing = False
    sponge._out = b""
    sponge._absorb_raw(frame(domain))
    sponge._finish_absorb()
    if len(_DOMAIN_CACHE) < 512:
        _DOMAIN_CACHE[domain] = tuple(sponge._state)
    return sponge._state


class Sponge64:
    """Incremental BSR2-S64 sponge bound to one domain string."""

    __slots__ = ("_state", "_buffer", "_squeezing", "_out")

    def __init__(self, domain: bytes):
        self._state = _domain_state(domain)
        self._buffer = bytearray()
        self._squeezing = False
        self._out = b""

    def __reduce__(self):
        raise TypeError("Sponge64 state cannot be serialized")

    def _absorb_block(self, block) -> None:
        s = self._state
        w0, w1, w2, w3, w4, w5, w6, w7 = _RATE_WORDS.unpack(block)
        s[0] ^= w0
        s[1] ^= w1
        s[2] ^= w2
        s[3] ^= w3
        s[4] ^= w4
        s[5] ^= w5
        s[6] ^= w6
        s[7] ^= w7
        permute_unchecked(s)

    def _absorb_raw(self, data) -> None:
        buffer = self._buffer
        buffer.extend(data)
        if len(buffer) < S64_RATE_BYTES:
            return
        full = len(buffer) - (len(buffer) % S64_RATE_BYTES)
        s = self._state
        unpack = _RATE_WORDS.unpack_from
        for offset in range(0, full, S64_RATE_BYTES):
            w0, w1, w2, w3, w4, w5, w6, w7 = unpack(buffer, offset)
            s[0] ^= w0
            s[1] ^= w1
            s[2] ^= w2
            s[3] ^= w3
            s[4] ^= w4
            s[5] ^= w5
            s[6] ^= w6
            s[7] ^= w7
            permute_unchecked(s)
        del buffer[:full]

    def _finish_absorb(self) -> None:
        block = bytearray(self._buffer)
        block.append(0x80)
        block.extend(b"\x00" * (S64_RATE_BYTES - len(block)))
        block[-1] |= 0x01
        self._absorb_block(block)
        self._buffer = bytearray()

    def absorb(self, data: bytes) -> "Sponge64":
        if self._squeezing:
            raise BrisartPrimitiveError("cannot absorb after squeezing")
        if not isinstance(data, (bytes, bytearray)):
            raise BrisartPrimitiveError("absorbed data must be bytes")
        self._absorb_raw(data)
        return self

    def absorb_framed(self, *values: bytes) -> "Sponge64":
        for value in values:
            if not isinstance(value, bytes):
                raise BrisartPrimitiveError("framed value must be bytes")
            self.absorb(len(value).to_bytes(8, "big"))
            self.absorb(value)
        return self

    def squeeze(self, length: int) -> bytes:
        if type(length) is not int or length <= 0:
            raise BrisartPrimitiveError("squeeze length must be a positive integer")
        if length > MAX_S64_OUTPUT:
            raise BrisartPrimitiveError("squeeze length exceeds the size limit")
        if not self._squeezing:
            self._finish_absorb()
            self._squeezing = True
            self._out = self._rate_bytes()
        pending = self._out
        if length <= len(pending):
            self._out = pending[length:]
            return pending[:length]
        parts = [pending]
        needed = length - len(pending)
        s = self._state
        pack = _RATE_WORDS.pack
        while True:
            permute_unchecked(s)
            block = pack(s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7])
            if needed <= S64_RATE_BYTES:
                parts.append(block[:needed])
                self._out = block[needed:]
                return b"".join(parts)
            parts.append(block)
            needed -= S64_RATE_BYTES

    def _rate_bytes(self) -> bytes:
        s = self._state
        return _RATE_WORDS.pack(s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7])


def _require_key(key: bytes, name: str = "key") -> None:
    if not isinstance(key, bytes) or len(key) < MIN_KEY_BYTES:
        raise BrisartPrimitiveError(f"{name} must be bytes of at least {MIN_KEY_BYTES} bytes")


def hash64(message: bytes, domain: bytes, output_bytes: int = 32) -> bytes:
    """Unkeyed BSR2-S64 hash of ``message`` under ``domain``."""
    if not isinstance(message, (bytes, bytearray)):
        raise BrisartPrimitiveError("message must be bytes")
    return Sponge64(domain).absorb(message).squeeze(output_bytes)


def mac64(key: bytes, domain: bytes, *parts: bytes, output_bytes: int = 32) -> bytes:
    """Keyed BSR2-S64 MAC: absorb frame(key) then each part framed."""
    _require_key(key)
    sponge = Sponge64(domain)
    sponge.absorb_framed(key, *parts)
    return sponge.squeeze(output_bytes)


def keystream64(key: bytes, nonce: bytes, length: int, domain: bytes = b"BSR2/v3/keystream") -> bytes:
    """Return ``length`` keystream bytes for (key, nonce). Length 0 returns b""."""
    _require_key(key)
    if not isinstance(nonce, bytes):
        raise BrisartPrimitiveError("nonce must be bytes")
    if type(length) is not int or length < 0:
        raise BrisartPrimitiveError("keystream length must be a non-negative integer")
    if length == 0:
        return b""
    return Sponge64(domain).absorb_framed(key, nonce).squeeze(length)


def derive_keys64(master: bytes, domain: bytes, *parts: bytes, count: int = 3, size: int = 32) -> list[bytes]:
    """Derive ``count`` independent ``size``-byte keys from one keyed sponge call."""
    _require_key(master, "master key")
    if type(count) is not int or not 1 <= count <= 16:
        raise BrisartPrimitiveError("key count must be between 1 and 16")
    if type(size) is not int or not 16 <= size <= 64:
        raise BrisartPrimitiveError("key size must be between 16 and 64 bytes")
    material = mac64(master, domain, *parts, output_bytes=count * size)
    return [material[index * size:(index + 1) * size] for index in range(count)]


def xor_into(data: bytes, stream: bytes) -> bytes:
    """XOR two equal-length byte strings using big-integer arithmetic."""
    if len(data) != len(stream):
        raise BrisartPrimitiveError("XOR inputs must have equal length")
    if not data:
        return b""
    return (int.from_bytes(data, "big") ^ int.from_bytes(stream, "big")).to_bytes(len(data), "big")
