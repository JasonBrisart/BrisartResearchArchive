"""
File: export/memory.py

Purpose
-------
Keep an export inside a share of the computer's memory. Reads how much physical memory the computer
  has and how much this process is using, with the standard library only, and turns
  ScanSettings.max_memory_percent into a byte budget (MemoryGuard): the capture threads and the ZIP
  writer are sized to fit inside it before the export starts, and the export checks its own use at
  every checkpoint, slowing to one thread when it is over and stopping with a clear message only when
  that is not enough.

Communication / relationships
-----------------------------
Imports nothing from the application. Imported by export/settings.py (the percent limits),
  export/scan.py (MemoryGuard), export/pipeline.py (creates the guard and reports its peak),
  gui/state.py and gui/options_tab.py (the drop-down's range and the computer's size), and cli.py
  (the --max-memory-percent help). export/snapshot.py, export/archives.py, and export/render.py
  receive the guard object from the pipeline without importing this module: the ZIP writer asks it
  for its in-flight bytes, the archive scanner checks it per member, and the manifest and summary
  record its limit and peak.

Settings / parameters
---------------------
MAX_MEMORY_PERCENT (60) is the hard ceiling: no setting lets an export plan for more than 60% of the
  computer's physical memory. MIN_MEMORY_PERCENT (5) is the floor, DEFAULT_MEMORY_PERCENT (60) the
  default in both profiles. The budget covers this whole process, so the window, Python itself, and
  everything the export holds count. Sizing: each capture thread holds up to four file buffers of
  max_file_bytes + 1, so the thread count is cut until those buffers fit in half of what the budget
  leaves above the process's current use; the ZIP writer's in-flight compression is capped at a
  quarter of it (never above its old fixed 256 MB, never below 8 MB). Physical memory comes from
  GlobalMemoryStatusEx on Windows, sysconf on Linux and most Unix systems, and sysctl hw.memsize on
  macOS; process use from GetProcessMemoryInfo on Windows, /proc/self/statm on Linux, and
  ru_maxrss (the peak, not the current figure) elsewhere.

Edge cases
----------
When the total cannot be read the guard has no budget (budget is None): nothing is capped or
  stopped, and the export says the limit could not be applied. A check that finds the process over
  budget first runs the garbage collector; if it is still over, it sets throttled, which drops
  capture to one thread for the rest of the export; a second check still over after throttling
  raises MemoryLimitExceeded, a ValueError, so both interfaces report it as Build Stopped and
  nothing is published. Peak use is the highest figure any check saw.

Known limitations
-----------------
Python cannot cap its own memory: the guard plans ahead and checks between steps, so between two
  checks an export can briefly go above the budget (one batch of files, one ZIP block, one archive
  member). Other programs' memory is not counted; the percent is of the whole computer, not of what
  is free. On macOS and other systems without /proc, current use is the peak so far, so a throttle
  there is never undone.

Examples
--------
Usage from the directory containing run.py:

    from export.memory import MemoryGuard, total_memory_bytes

    guard = MemoryGuard(60)
    print(total_memory_bytes(), guard.budget)
    print(guard.capture_threads(requested=16, max_file_bytes=2_000_000))
    guard.check("capturing")
"""

from __future__ import annotations

import ctypes
import gc
import os
import sys

MAX_MEMORY_PERCENT = 60
MIN_MEMORY_PERCENT = 5
DEFAULT_MEMORY_PERCENT = 60
ZIP_IN_FLIGHT_MAX = 256_000_000
ZIP_IN_FLIGHT_MIN = 8_000_000
BUFFERS_PER_THREAD = 4


class MemoryLimitExceeded(ValueError):
    """The export used more memory than its limit even at one thread."""


def total_memory_bytes() -> int | None:
    """The computer's physical memory in bytes, or None when it cannot be read."""
    try:
        if sys.platform == "win32":
            class _Status(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            status = _Status()
            status.dwLength = ctypes.sizeof(_Status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullTotalPhys) or None
            return None
        if sys.platform == "darwin":
            value = ctypes.c_uint64(0)
            size = ctypes.c_size_t(ctypes.sizeof(value))
            libc = ctypes.CDLL(None)
            if libc.sysctlbyname(b"hw.memsize", ctypes.byref(value), ctypes.byref(size), None, 0) == 0:
                return int(value.value) or None
            return None
        pages, page_size = os.sysconf("SC_PHYS_PAGES"), os.sysconf("SC_PAGE_SIZE")
        return pages * page_size if pages > 0 and page_size > 0 else None
    except (AttributeError, OSError, ValueError):
        return None


def process_memory_bytes() -> int | None:
    """This process's resident memory in bytes (on systems without /proc or Windows, its peak), or None."""
    try:
        if sys.platform == "win32":
            class _Counters(ctypes.Structure):
                _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
            counters = _Counters()
            counters.cb = ctypes.sizeof(_Counters)
            process = ctypes.windll.kernel32.GetCurrentProcess()
            if ctypes.windll.psapi.GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb):
                return int(counters.WorkingSetSize)
            return None
        try:
            with open("/proc/self/statm", "rb") as handle:
                return int(handle.read().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        except OSError:
            import resource
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return peak if sys.platform == "darwin" else peak * 1024
    except (AttributeError, OSError, ValueError, IndexError, ImportError):
        return None


class MemoryGuard:
    def __init__(self, percent: int = DEFAULT_MEMORY_PERCENT, total: int | None = None, usage=process_memory_bytes) -> None:
        self.percent = max(MIN_MEMORY_PERCENT, min(MAX_MEMORY_PERCENT, int(percent)))
        self.total = total if total is not None else total_memory_bytes()
        self.budget = self.total * self.percent // 100 if self.total else None
        self.usage = usage
        self.peak = usage() or 0
        self.throttled = False

    def headroom(self) -> int | None:
        """Bytes the budget leaves above what the process uses now, or None without a budget."""
        if self.budget is None:
            return None
        return max(0, self.budget - (self.usage() or 0))

    def capture_threads(self, requested: int, max_file_bytes: int) -> int:
        """The most capture threads, up to requested, whose file buffers fit in half the headroom (at least 1)."""
        if self.throttled:
            return 1
        room = self.headroom()
        if room is None:
            return requested
        per_thread = BUFFERS_PER_THREAD * (max_file_bytes + 1)
        return max(1, min(requested, (room // 2) // per_thread))

    def zip_in_flight(self) -> int:
        room = self.headroom()
        if room is None:
            return ZIP_IN_FLIGHT_MAX
        return max(ZIP_IN_FLIGHT_MIN, min(ZIP_IN_FLIGHT_MAX, room // 4))

    def check(self, phase: str = "") -> None:
        """Record the peak; over budget, collect garbage, then throttle once, then stop."""
        used = self.usage()
        if used is None:
            return
        self.peak = max(self.peak, used)
        if self.budget is None or used <= self.budget:
            return
        gc.collect()
        used = self.usage() or used
        if used <= self.budget:
            return
        if not self.throttled:
            self.throttled = True
            return
        raise MemoryLimitExceeded(
            f"MEMORY LIMIT REACHED\n\nThe export was using {used / 1e6:.0f} MB while {phase or 'working'}, more than its limit of "
            f"{self.budget / 1e6:.0f} MB ({self.percent}% of {self.total / 1e6:.0f} MB), even after slowing to one thread. "
            "Nothing was published. Lower Max File MB, turn off the ZIP or archive scanning, or raise the memory limit "
            f"(at most {MAX_MEMORY_PERCENT}%)."
        )

    def describe(self) -> str:
        if self.budget is None:
            return f"{self.percent}% limit could not be applied (physical memory unknown)"
        return f"peak {self.peak / 1e6:.0f} MB of a {self.budget / 1e6:.0f} MB limit ({self.percent}% of {self.total / 1e6:.0f} MB)"
