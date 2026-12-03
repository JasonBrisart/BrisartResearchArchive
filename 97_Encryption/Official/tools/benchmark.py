"""
File: tools/benchmark.py

Purpose
-------
Measure how fast the toolkit encrypts and decrypts, so every release can show
it is faster than the last: the BSR2 permutation, sealed messages (seal and
unseal), BSR-STREAM-1 (encrypt and decrypt), the secure archive (build and
read), and one default BSR2-MHF-1 password derivation.

Communication / relationships
-----------------------------
Puts the project folder on ``sys.path`` and calls the library directly
(brisart_security/primitives.py, aead.py, stream.py, archive.py, kdf.py);
version.py names the release in the report. Nothing imports this file. The
README's Performance table and each changelog entry's speed figures come from
it.

Settings / parameters
---------------------
--size KIB     plaintext size per operation (default 64)
--repeat N     runs per measurement; the fastest is reported (default 3)
--skip-kdf     leave out the password derivation (about 4 s)
Data is os.urandom, so compression in the archive finds nothing to remove.

Edge cases
----------
Each measurement round-trips and checks its own output, so a benchmark of a
broken build stops with an error instead of printing a speed. Rates are KiB of
plaintext per second.

Known limitations
-----------------
Wall-clock timing on a shared machine varies by several percent between runs;
compare releases on the same machine, ideally back to back. Pure Python: the
figures are research speeds.

Examples
--------
    python tools/benchmark.py
    python tools/benchmark.py --size 256 --repeat 5 --skip-kdf
"""
import argparse
import io
import os
import sys
import time
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from brisart_security.aead import seal, unseal  # noqa: E402
from brisart_security.archive import ArchiveReader, build_archive  # noqa: E402
from brisart_security.kdf import derive_key, new_params  # noqa: E402
from brisart_security.primitives import permute_unchecked  # noqa: E402
from brisart_security.stream import decrypt_stream, encrypt_stream  # noqa: E402
from version import PROJECT_RELEASE  # noqa: E402

KEY = bytes(range(32))


def fastest(action, repeat: int) -> float:
    best = float("inf")
    for _ in range(repeat):
        started = time.perf_counter()
        action()
        best = min(best, time.perf_counter() - started)
    return best


def measure(size_kib: int, repeat: int, kdf: bool) -> list[tuple[str, str]]:
    data = os.urandom(size_kib * 1024)
    rows = []
    state = list(range(16))
    calls = 500
    rows.append(("permutation (32 rounds)", f"{fastest(lambda: [permute_unchecked(state) for _ in range(calls)], repeat) / calls * 1e6:.0f} us per call"))

    sealed = seal(KEY, data, "benchmark")
    if unseal(KEY, sealed, "benchmark") != data:
        raise SystemExit("sealed round trip failed")
    rows.append(("seal (encrypt)", f"{size_kib / fastest(lambda: seal(KEY, data, 'benchmark'), repeat):.1f} KiB/s"))
    rows.append(("unseal (decrypt)", f"{size_kib / fastest(lambda: unseal(KEY, sealed, 'benchmark'), repeat):.1f} KiB/s"))

    encrypted = io.BytesIO()
    encrypt_stream(KEY, io.BytesIO(data), encrypted, context="benchmark")
    restored = io.BytesIO()
    decrypt_stream(KEY, io.BytesIO(encrypted.getvalue()), restored, context="benchmark")
    if restored.getvalue() != data:
        raise SystemExit("stream round trip failed")
    rows.append(("stream encrypt", f"{size_kib / fastest(lambda: encrypt_stream(KEY, io.BytesIO(data), io.BytesIO(), context='benchmark'), repeat):.1f} KiB/s"))
    rows.append(("stream decrypt", f"{size_kib / fastest(lambda: decrypt_stream(KEY, io.BytesIO(encrypted.getvalue()), io.BytesIO(), context='benchmark'), repeat):.1f} KiB/s"))

    members = [("bench/data.bin", data, 0, "")]
    archive = build_archive(members, key=KEY, compression="store")
    if ArchiveReader(archive, key=KEY).read("bench/data.bin") != data:
        raise SystemExit("archive round trip failed")
    rows.append(("archive build (encrypt)", f"{size_kib / fastest(lambda: build_archive(members, key=KEY, compression='store'), repeat):.1f} KiB/s"))
    rows.append(("archive read (decrypt)", f"{size_kib / fastest(lambda: ArchiveReader(archive, key=KEY).read('bench/data.bin'), repeat):.1f} KiB/s"))

    if kdf:
        params = new_params()
        rows.append((f"password key ({params.describe()})", f"{fastest(lambda: derive_key('benchmark password', params), 1):.2f} s"))
    return rows


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Measure encryption and decryption speed.")
    parser.add_argument("--size", type=int, default=64, help="plaintext KiB per operation (default 64)")
    parser.add_argument("--repeat", type=int, default=3, help="runs per measurement; fastest is kept (default 3)")
    parser.add_argument("--skip-kdf", action="store_true", help="leave out the password derivation")
    args = parser.parse_args(argv)
    if args.size < 1 or args.repeat < 1:
        parser.error("--size and --repeat must be at least 1")
    print(f"BrisartSecurityResearch {PROJECT_RELEASE}, Python {sys.version.split()[0]}, {args.size} KiB, best of {args.repeat}")
    for name, value in measure(args.size, args.repeat, not args.skip_kdf):
        print(f"  {name:<52} {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
