"""
File: hardware/connectors/stream_bridge.py

Purpose
-------
The device side of a Brisart Stream, ready to use. A bridge wraps one
function that reads one item from a device -- a frame, a scan, a card or a
recording, as the device's SDK gives it -- and does everything else: it
serves Brisart Stream records over TCP, keeps its entry in the stream
registry so Identity Tools finds it on the same computer, and, when asked,
answers network discovery queries. Identity Tools then lists the device
under Hardware > Scan, or picks it with ``--stream auto``.

Public interface:
- class StreamBridge(name, kind, read, port=0, host="127.0.0.1",
  network=False, vendor="", model="", serial="", tag_key=None,
  interval=0.0, folder=None)
  - ``read()`` returns one item in the contract's shape for ``kind``
    (frame dict, scan bytes, card dict or recording dict) or None when
    nothing is ready yet.
  - start() -- serve in background threads; stop() -- stop and remove the
    registry entry; serve_forever() -- start, then wait until Ctrl+C.
  - ``port`` after start() is the port actually used.
- RECORD_WRITERS -- kind -> brisart_stream encoder.

Communication / relationships
-----------------------------
Depends on: hardware/connectors/brisart_stream.py (encoders),
contracts.py (tag_item), stream_discovery.py (entries, registry, network
answers). Standard library: os, pathlib, socket, sys, threading, time.
Imported by: no module in Identity Tools; device bridge programs import it.
Covered by tests: hardware/tests/test_stream_discovery.py.

Settings / parameters
---------------------
- host "127.0.0.1" serves this computer only; "0.0.0.0" (with network=True)
  serves the network.
- interval -- seconds to wait after each item (0 = as fast as read() returns).
- tag_key -- 16+ bytes; when given every frame, card and recording carries
  an HMAC tag, for ``--tag-key-file`` on the Identity Tools side.
- Registry refresh every 3 s (discovery treats 10 s without one as stopped).

Edge cases
----------
- One client at a time; others wait in the listen queue. A client that
  disconnects ends its session and the bridge waits for the next one.
- An exception from read() is printed once per session and ends that
  session, so a failing device is visible rather than silent.
- The registry entry is owner-only and removed by stop().
- network=True with a loopback host is refused, since other computers
  could find the device but not connect to it.

Known limitations
-----------------
- The stream is not encrypted; serve on 127.0.0.1 unless the network is
  isolated, and use tags.

Examples
--------
::

    from hardware.connectors.stream_bridge import StreamBridge

    def grab():
        raw = camera_sdk.grab()          # the device's own SDK
        return {"pixel_format": "yuyv", "width": raw.w, "height": raw.h,
                "samples": raw.data, "spectrum": "visible",
                "timestamp_us": raw.time_us}

    StreamBridge("Lobby camera", "frame", grab, model="C920").serve_forever()
"""

import os
import socket
import sys
import threading
import time
from pathlib import Path

from hardware.connectors import brisart_stream, stream_discovery
from hardware.connectors.contracts import READERS, tag_item

RECORD_WRITERS = {"frame": brisart_stream.encode_frame, "line": brisart_stream.encode_line,
                  "card": brisart_stream.encode_card, "samples": brisart_stream.encode_recording}
REFRESH_SECONDS = 3


class StreamBridge:
    def __init__(self, name, kind, read, port=0, host="127.0.0.1", network=False, vendor="", model="",
                 serial="", tag_key=None, interval=0.0, folder=None):
        if kind not in READERS:
            raise ValueError(f"kind must be one of {sorted(READERS)}.")
        if not callable(read):
            raise ValueError("read must be a function returning one item.")
        if tag_key is not None and len(tag_key) < 16:
            raise ValueError("a tag key must be at least 16 bytes.")
        if network and host in ("127.0.0.1", "localhost", "::1"):
            raise ValueError("network=True needs host \"0.0.0.0\" or this computer's network address, "
                             "or other computers could not connect.")
        if tag_key is not None and kind == "line":
            raise ValueError("scans cannot carry tags.")
        self.name, self.kind, self.read = name, kind, read
        self.host, self.port, self.network = host, port, network
        self.vendor, self.model, self.serial = vendor, model, serial
        self.tag_key, self.interval = tag_key, interval
        self.folder = stream_discovery.registry_folder() if folder is None else folder
        stream_discovery.entry_bytes(name, kind, 1, vendor, model, serial)   # validate the text now
        self._stop = threading.Event()
        self._threads = []
        self._sockets = []
        self._entry_path = None

    # ------------------------------------------------------------ lifecycle
    def start(self) -> "StreamBridge":
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((self.host, self.port))
        server.listen(4)
        server.settimeout(0.5)
        self.port = server.getsockname()[1]
        self._sockets.append(server)
        self._entry = stream_discovery.entry_bytes(self.name, self.kind, self.port, self.vendor,
                                                    self.model, self.serial)
        self._spawn(self._serve, server)
        self._spawn(self._refresh)
        if self.network:
            listener = stream_discovery.multicast_listener()
            listener.settimeout(0.5)
            self._sockets.append(listener)
            self._spawn(self._answer, listener)
        return self

    def stop(self) -> None:
        self._stop.set()
        for thread in self._threads:
            thread.join(timeout=2)
        for sock in self._sockets:
            try:
                sock.close()
            except OSError:
                pass
        if self._entry_path is not None:
            try:
                self._entry_path.unlink()
            except OSError:
                pass

    def serve_forever(self) -> None:
        self.start()
        print(f"{self.name}: serving {self.kind} records on {self.host}:{self.port}"
              + (" and answering network discovery" if self.network else "") + "; Ctrl+C stops.", flush=True)
        try:
            while not self._stop.is_set():
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()

    def __enter__(self):
        return self.start()

    def __exit__(self, *_):
        self.stop()

    # ------------------------------------------------------------ workers
    def _spawn(self, target, *args):
        thread = threading.Thread(target=target, args=args, daemon=True)
        thread.start()
        self._threads.append(thread)

    def _refresh(self):
        folder = self.folder
        safe = "".join(c if c.isalnum() else "-" for c in self.name)[:40]
        while not self._stop.is_set():
            try:
                os.makedirs(folder, mode=0o700, exist_ok=True)
                folder_path = os.path.join(folder, f"{safe}-{self.kind}-{self.port}.json")
                fd = os.open(folder_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(self._entry)
                self._entry_path = Path(folder_path)
            except OSError:
                pass
            self._stop.wait(REFRESH_SECONDS)

    def _answer(self, listener):
        while not self._stop.is_set():
            try:
                data, address = listener.recvfrom(256)
            except (socket.timeout, OSError):
                continue
            reply = stream_discovery.query_reply(data, self._entry)
            if reply is not None:
                try:
                    listener.sendto(reply, address)
                except OSError:
                    pass

    def _serve(self, server):
        while not self._stop.is_set():
            try:
                client, _ = server.accept()
            except (socket.timeout, OSError):
                continue
            with client:
                self._session(client)

    def _session(self, client):
        encode = RECORD_WRITERS[self.kind]
        while not self._stop.is_set():
            try:
                item = self.read()
            except Exception as exc:                        # noqa: BLE001 - reported, session ends
                print(f"{self.name}: the device read failed: {type(exc).__name__}: {exc}", file=sys.stderr)
                return
            if item is None:
                time.sleep(0.01)
                continue
            if self.kind == "line":
                record = encode(item)
            else:
                record = encode(item, tag=tag_item(self.kind, item, self.tag_key) if self.tag_key else None)
            try:
                client.sendall(record)
            except OSError:
                return                                       # the reader went away
            if self.interval:
                self._stop.wait(self.interval)
