"""
File: hardware/connectors/stream_discovery.py

Purpose
-------
Finds Brisart Stream devices so they can be connected without typing an
address. A device's bridge program (stream_bridge.py, or any program that
follows the same rules) makes itself known two ways, and this module looks
both ways:

- On this computer: the bridge keeps a small entry file in the stream
  registry folder, refreshed every few seconds while it runs.
- On the local network (only when asked): Identity Tools sends a query to
  the Brisart Stream multicast group, and bridges that announce on the
  network answer with their entry.

An entry names the device, the record kind it sends (frame, line, card or
samples) and the TCP port to read it from. Connecting is then an ordinary
``tcp://HOST:PORT`` Brisart Stream, so every boundary check applies as
before.

Public interface:
- class DiscoveryError(ConnectorError) -- A malformed entry or reply.
- class Endpoint -- One device: ``name``, ``kind``, ``host``, ``port``,
  ``vendor``, ``model``, ``serial``, ``via`` ("local" or "network");
  ``source`` is its ``tcp://HOST:PORT`` and ``label()`` a one-line summary.
- registry_folder() -- Where local entries live (``BRISART_STREAM_REGISTRY``
  overrides it).
- parse_entry(data, host) -- Validate one entry (registry file or reply).
- entry_bytes(...) -- The entry a bridge writes or sends.
- discover(seconds=1.0, network=False, folder=None) -- Every device found,
  sorted by name.
- choose(endpoints, kind, name=None) -- The one endpoint for a command:
  the only one of that kind, or the one with that name.
- resolve(source, kind, seconds=1.0) -- Turn ``auto`` / ``auto:NAME``
  (devices on this computer) or ``auto-network`` / ``auto-network:NAME``
  (also the network) into ``tcp://HOST:PORT``; any other source is
  returned as is. Plain ``auto`` never connects to another computer.
- query_reply(data, entry), multicast_listener() -- The bridge's half of
  network discovery.
- QUERY, ANSWER, GROUP, DISCOVERY_PORT -- The network discovery wire values.

Communication / relationships
-----------------------------
Depends on: hardware/connectors/contracts.py (ConnectorError, READERS).
Standard library: json, os, pathlib, secrets, socket, struct, time.
Imported by: hardware/connectors/stream_bridge.py, biometrics/app.py
(``devices --discover``, ``--stream auto``), gui/tabs/tab_hardware.py.
Covered by tests: hardware/tests/test_stream_discovery.py.

Settings / parameters
---------------------
- GROUP = "239.255.47.81", DISCOVERY_PORT = 47810 -- Network query group
  and port (administratively scoped multicast, one hop).
- QUERY = b"BRSQ1" + 16 random bytes; ANSWER = b"BRSA1" + the same 16
  bytes + the entry. Answers that do not echo the query's bytes are ignored.
- STALE_SECONDS = 10 -- A registry entry not refreshed for this long is
  ignored (its bridge has stopped).
- MAX_ENTRY = 2048 bytes.

Edge cases
----------
- Entries with unknown kinds, bad ports, over-long or non-printable text are
  skipped, not fatal; a damaged registry file never stops a scan.
- A network answer's host is the address it came from, never a host named
  inside the answer, so one device cannot point Identity Tools elsewhere.
- Two entries for the same host and port are reported once, and a bridge on
  this computer that also answers the network query is listed once, as
  local.
- resolve("auto") with no device of the kind, or several, raises
  DiscoveryError naming what was found.

Known limitations
-----------------
- Network discovery needs multicast on the local network; where it is
  blocked, use the address directly.
- Discovery says a device exists; it does not prove what it is. Connections
  are checked by the same boundary rules as any stream, and tags
  (``--tag-key-file``) show whether data was changed.

Examples
--------
::

    for endpoint in discover(network=True):
        print(endpoint.label())
    source = resolve("auto", "frame")       # tcp://127.0.0.1:51234
"""

import json
import os
import secrets
import socket
import struct
import time
from pathlib import Path

from hardware.connectors.contracts import READERS, ConnectorError

GROUP = "239.255.47.81"
DISCOVERY_PORT = 47810
QUERY = b"BRSQ1"
ANSWER = b"BRSA1"
NONCE = 16
STALE_SECONDS = 10
MAX_ENTRY = 2048
_TEXT_FIELDS = ("name", "vendor", "model", "serial")


class DiscoveryError(ConnectorError):
    """A Brisart Stream discovery entry or reply is unusable, or no single device fits."""


class Endpoint:
    def __init__(self, name, kind, host, port, vendor="", model="", serial="", via="local"):
        self.name, self.kind, self.host, self.port = name, kind, host, port
        self.vendor, self.model, self.serial, self.via = vendor, model, serial, via

    @property
    def source(self) -> str:
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"tcp://{host}:{self.port}"

    def label(self) -> str:
        product = " ".join(p for p in (self.vendor, self.model) if p)
        return (f"{self.name} -- {self.kind}" + (f", {product}" if product else "")
                + (f", serial {self.serial}" if self.serial else "") + f" ({self.via}, {self.source})")

    def as_dict(self) -> dict:
        return {k: getattr(self, k) for k in ("name", "kind", "host", "port", "vendor", "model", "serial", "via")}

    def __repr__(self):
        return f"Endpoint({self.label()})"


def registry_folder() -> Path:
    override = os.environ.get("BRISART_STREAM_REGISTRY")
    return Path(override) if override else Path.home() / ".brisart" / "streams"


def entry_bytes(name, kind, port, vendor="", model="", serial="") -> bytes:
    entry = {"stream": 1, "name": name, "kind": kind, "port": port,
             "vendor": vendor, "model": model, "serial": serial}
    data = json.dumps(entry, sort_keys=True).encode("utf-8")
    parse_entry(data, "127.0.0.1")                 # refuse to publish what a reader would skip
    return data


def parse_entry(data: bytes, host: str, via: str = "local") -> Endpoint:
    if len(data) > MAX_ENTRY:
        raise DiscoveryError("a discovery entry is larger than 2,048 bytes.")
    try:
        entry = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise DiscoveryError("a discovery entry is not JSON text.") from None
    if not isinstance(entry, dict) or entry.get("stream") != 1:
        raise DiscoveryError("a discovery entry must be an object with stream 1.")
    if entry.get("kind") not in READERS:
        raise DiscoveryError(f"a discovery entry's kind must be one of {sorted(READERS)}.")
    port = entry.get("port")
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise DiscoveryError("a discovery entry's port must be 1 to 65535.")
    text = {}
    for field in _TEXT_FIELDS:
        value = entry.get(field, "")
        if not isinstance(value, str) or len(value) > 80 or not value.isprintable():
            raise DiscoveryError(f"a discovery entry's {field} must be up to 80 printable characters.")
        text[field] = value.strip()
    if not text["name"]:
        raise DiscoveryError("a discovery entry needs a name.")
    return Endpoint(text["name"], entry["kind"], host, port, text["vendor"], text["model"], text["serial"], via)


def _local(folder: Path) -> list:
    found = []
    try:
        files = sorted(folder.glob("*.json"))
    except OSError:
        return found
    now = time.time()
    for path in files:
        try:
            if now - path.stat().st_mtime > STALE_SECONDS:
                continue
            found.append(parse_entry(path.read_bytes()[:MAX_ENTRY + 1], "127.0.0.1"))
        except (OSError, DiscoveryError):
            continue
    return found


def _network(seconds: float) -> list:
    nonce = secrets.token_bytes(NONCE)
    found = []
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    try:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)
        sock.bind(("", 0))
        sock.sendto(QUERY + nonce, (GROUP, DISCOVERY_PORT))
        deadline = time.monotonic() + seconds
        while True:
            left = deadline - time.monotonic()
            if left <= 0:
                break
            sock.settimeout(left)
            try:
                data, (host, _) = sock.recvfrom(MAX_ENTRY + 64)
            except socket.timeout:
                break
            if not data.startswith(ANSWER + nonce):
                continue
            try:
                found.append(parse_entry(data[len(ANSWER) + NONCE:], host, "network"))
            except DiscoveryError:
                continue
    except OSError:
        pass                                    # no network or multicast blocked: local results still count
    finally:
        sock.close()
    return found


def discover(seconds: float = 1.0, network: bool = False, folder=None) -> list:
    """Every Brisart Stream device on this computer, and on the network when asked."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not 0.1 <= seconds <= 30:
        raise DiscoveryError("seconds must be from 0.1 to 30.")
    endpoints = _local(Path(folder) if folder is not None else registry_folder())
    if network:
        endpoints += _network(float(seconds))
    unique, seen = [], set()
    local = {(e.name, e.kind, e.port) for e in endpoints if e.via == "local"}
    for endpoint in endpoints:
        key = (endpoint.host, endpoint.port)
        if key in seen or (endpoint.via == "network" and (endpoint.name, endpoint.kind, endpoint.port) in local):
            continue                     # a bridge on this computer answering the network query too
        seen.add(key)
        unique.append(endpoint)
    return sorted(unique, key=lambda e: (e.name.lower(), e.kind, e.source))


def choose(endpoints: list, kind: str, name: str = None) -> Endpoint:
    """The one endpoint of ``kind`` (and ``name``, when given)."""
    matches = [e for e in endpoints if e.kind == kind and (name is None or e.name.lower() == name.lower())]
    if len(matches) == 1:
        return matches[0]
    want = f"{kind} device" + (f" named {name!r}" if name else "")
    if not matches:
        seen = "; ".join(e.label() for e in endpoints) or "none"
        raise DiscoveryError(f"no {want} was found. Devices found: {seen}.")
    raise DiscoveryError(f"more than one {want} was found; use auto:NAME with one of: "
                         + ", ".join(repr(e.name) for e in matches) + ".")


def resolve(source: str, kind: str, seconds: float = 1.0, folder=None) -> str:
    """``auto[:NAME]`` (this computer) or ``auto-network[:NAME]`` (also the
    network) -> the device's ``tcp://`` source; anything else unchanged."""
    for prefix, network in (("auto-network", True), ("auto", False)):
        if source == prefix or source.startswith(prefix + ":"):
            name = source[len(prefix) + 1:].strip() or None
            return choose(discover(seconds, network, folder), kind, name).source
    return source


def query_reply(data: bytes, entry: bytes):
    """What a bridge sends back for a received datagram, or None to ignore it."""
    if len(data) == len(QUERY) + NONCE and data.startswith(QUERY):
        return ANSWER + data[len(QUERY):] + entry
    return None


def multicast_listener() -> socket.socket:
    """A UDP socket joined to the discovery group (for bridges that answer on the network)."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", DISCOVERY_PORT))
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                    struct.pack("4s4s", socket.inet_aton(GROUP), socket.inet_aton("0.0.0.0")))
    return sock
