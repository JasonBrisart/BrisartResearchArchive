"""
File: hardware/connectors/conformance.py

Purpose
-------
The connector test kit. A lab runs it against its own connector (through
``connector-check`` on the command line) before using the connector for
enrolment, and gets a pass/fail list it can keep with its validation records.

The checks:
1. the class implements one of the four contracts;
2. describe() returns a dict of short printable strings;
3. open() succeeds;
4. ``reads`` items each pass the boundary checks for that kind, through one
   BoundaryGuard (so frame timestamps must rise and frames must not repeat);
5. for frames: size, bit depth and spectrum stay the same across the session;
6. close() succeeds, and a second close() is harmless;
7. reading after close() raises an error rather than returning stale data
   (a warning, not a failure, because some SDKs reopen silently).

Public interface:
- run(connector, reads=5, tag_key=None) -- ``{"kind", "passed", "results":
  [{"check", "status" ("pass", "fail", "warn"), "detail"}]}``.
- report_lines(report) -- Printable lines.

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts. Standard library: none.
Imported by: biometrics/app.py (connector-check),
hardware/connectors/stream_session.py (check).
Covered by tests: hardware/tests/test_connectors.py.

Settings / parameters
---------------------
- reads -- 1 to 100 items (default 5).
- tag_key -- When given, every item must carry a valid tag.

Edge cases
----------
- Any exception a connector raises is caught and reported as a failure of
  that check, with its type and message; later checks still run where they can.

Known limitations
-----------------
- Passing shows the connector honours the contract on this machine with this
  device; it does not show the device's images are good enough to match well.
  Use ``quality`` and ``evaluate`` on its captures for that.

Examples
--------
::

    report = run(load("synthetic-camera", kind="frame"))
    print("\\n".join(report_lines(report)))
"""

from hardware.connectors.contracts import KINDS, READERS, BoundaryGuard


def _result(results, check, status, detail=""):
    results.append({"check": check, "status": status, "detail": detail})
    return status == "pass"


def run(connector, reads: int = 5, tag_key: bytes = None) -> dict:
    if isinstance(reads, bool) or not isinstance(reads, int) or not 1 <= reads <= 100:
        raise ValueError("reads must be from 1 to 100.")
    results = []
    kind = next((k for k, c in KINDS.items() if isinstance(connector, c)), None)
    if kind is None:
        _result(results, "implements a connector contract", "fail",
                f"{type(connector).__name__} is not a FrameSource, LineSource, CardSource or SampleSource")
        return {"kind": None, "passed": False, "results": results}
    _result(results, "implements a connector contract", "pass", f"{type(connector).__name__} ({kind})")
    try:
        info = connector.describe()
        good = isinstance(info, dict) and all(
            isinstance(k, str) and isinstance(v, str) and len(v) <= 200 and v.isprintable()
            for k, v in info.items())
        _result(results, "describe() returns short text", "pass" if good else "fail",
                "" if good else "describe() must return a dict of strings up to 200 characters")
    except Exception as exc:
        _result(results, "describe() returns short text", "fail", f"{type(exc).__name__}: {exc}")
    try:
        connector.open()
        opened = _result(results, "open()", "pass")
    except Exception as exc:
        opened = _result(results, "open()", "fail", f"{type(exc).__name__}: {exc}")
    if opened:
        guard = BoundaryGuard(kind, tag_key)
        reader = getattr(connector, READERS[kind])
        shapes = set()
        good = 0
        for index in range(reads):
            try:
                item = guard.accept(reader())
                good += 1
                if kind == "frame":
                    shapes.add((item["width"], item["height"], item["bit_depth"], item["spectrum"]))
            except Exception as exc:
                _result(results, f"item {index + 1} passes the boundary checks", "fail",
                        f"{type(exc).__name__}: {exc}")
                break
        if good == reads:
            _result(results, f"{reads} items pass the boundary checks", "pass")
        if kind == "frame" and good:
            _result(results, "frame size, depth and spectrum stay the same",
                    "pass" if len(shapes) == 1 else "fail",
                    "" if len(shapes) == 1 else f"saw {sorted(shapes)}")
        try:
            connector.close()
            connector.close()
            _result(results, "close() twice", "pass")
        except Exception as exc:
            _result(results, "close() twice", "fail", f"{type(exc).__name__}: {exc}")
        try:
            reader()
            _result(results, "reading after close() is refused", "warn",
                    "a read after close() returned data")
        except Exception:
            _result(results, "reading after close() is refused", "pass")
    passed = all(r["status"] != "fail" for r in results)
    return {"kind": kind, "passed": passed, "results": results}


def report_lines(report: dict) -> list:
    lines = [f"{r['status'].upper():4}  {r['check']}" + (f" -- {r['detail']}" if r["detail"] else "")
             for r in report["results"]]
    lines.append(f"connector {'PASSES' if report['passed'] else 'FAILS'} the "
                 f"{report['kind'] or 'unknown'} contract checks.")
    return lines
