"""
File: hardware/cameras/system_cameras.py

Purpose
-------
Finds the cameras the operating system itself already knows -- a laptop's
built-in webcam, a USB webcam, a capture card that installs as a camera --
and reads them for the Brisart Auto Detector, the Hardware tab,
``devices --cameras`` and ``--stream camera:N`` / ``--stream auto``.
Identity Tools reads a camera directly, inside its own process; a camera is
shared with other programs as a Brisart Stream only when asked
(``devices --serve-camera``). Everything here talks to the operating system's own camera
service through the Python standard library -- ctypes on Windows and
macOS, ioctl and mmap on Linux -- so Scan finds them on whichever of those
systems the lab uses. Nothing outside the standard library is loaded.

Public interface:
- list_cameras() -> list of dicts ``{"index", "name", "device", "backend"}``
  for every camera the operating system reports; an empty list when the
  platform has no supported camera service or no camera.
- open_camera(index) -> a camera with read_frame() (one contract frame dict:
  pixel_format, width, height, samples, spectrum "visible", timestamp_us)
  and close().
- hold(index) -> the open camera, opened on first use and kept open (camera
  light on) until release(index); held() -> indexes held. Opening waits up
  to WARMUP_SECONDS for the first picture that is not flat.
- picture_spread(frame) -> how far the picture is from flat (0 = one level).
- class CameraFrameSource(index) -- the frame connector for ``camera:N``;
  its close() leaves the camera held, so one connection serves many reads.
- serve(index, network=False) -> a StreamBridge sharing the held camera
  with other programs; served() -> {index: StreamBridge}.
- release(index) -- stop sharing and close the camera; release_all().
- source_for(index) -> ``"camera:INDEX"``; parse_source(text) -> index.
- class CameraError(HardwareError).

Communication / relationships
-----------------------------
Depends on: hardware/connectors/contracts.py (FrameSource),
hardware/connectors/stream_bridge.py (serve only), hardware/exceptions.py.
Standard library: ctypes, ctypes.util, fcntl, mmap, os, select, struct,
sys, threading, time, uuid.
Imported by: hardware/connectors/auto_detector.py, loader.py, biometrics/app.py,
gui/tabs/tab_hardware.py.
Covered by tests: hardware/tests/test_system_cameras.py.

Settings / parameters
---------------------
- Windows: Media Foundation (mfplat.dll, mf.dll, mfreadwrite.dll). Video
  processing is asked to deliver 32-bit BGRX (``bgra32``); a camera whose
  driver refuses that is read in its own NV12, YUY2 or MJPG format.
- macOS: AVFoundation through the Objective-C runtime; every camera
  AVCaptureDevice reports (built-in FaceTime, USB, Continuity Camera,
  capture devices), 1280x720 when offered, 32-bit BGRA pictures.
- Linux: Video4Linux2 devices under /dev/video*, memory-mapped streaming
  with 4 buffers; YUYV is requested, then MJPG, GREY, UYVY, NV12 or RGB3,
  whichever the driver accepts.
- REQUESTED_SIZE = (1920, 1080) -- Linux request when no size is set; the
  driver may choose the nearest size.
- set_mode(width, height, fps) / get_mode() / pick_mode(offered, wanted) --
  the capture mode; 0 means the camera's best (largest size, ~30 fps).
- READ_TIMEOUT = 5 seconds for one frame.
- WARMUP_SECONDS = 3, WARMUP_SPREAD = 8: webcams send black or grey frames
  for a moment after opening while exposure settles; these are skipped.

Edge cases
----------
- A camera already in use by another program (video call, Camera app)
  fails to open with CameraError naming the camera; nothing is left open.
- Windows sends empty "stream ticks" before the first picture; they are
  skipped until READ_TIMEOUT.
- RGB32 with a negative default stride (bottom-up) is flipped to top-down.
- Linux metadata nodes (a second /dev/video per webcam) do not report
  video capture and are not listed.
- A camera unplugged while held makes read_frame() raise with the reason.
- No camera is ever reachable from other programs unless serve() was
  called; the detector's own use opens no network port.

Known limitations
-----------------
- Other systems (BSD and so on) list no cameras; use a bridge there.
- macOS asks the user once for camera access for the program running
  Identity Tools (Terminal, the Python app); until it is granted no
  picture arrives and read_frame() says so.
- The Windows and macOS paths follow the documented system interfaces
  but have not been run on those systems in the development environment;
  see docs/KNOWN_ISSUES.md KI-042.
- Exposure and focus are the camera's automatic settings. The picture size
  and rate are chosen with set_mode(): on Windows from the types the camera
  lists (camera.modes); on Linux the driver picks the nearest size and may
  ignore the rate; on macOS only the 480p/720p/1080p/2160p presets exist
  and the rate is the camera's own.

Examples
--------
::

    from hardware.cameras import system_cameras
    print(system_cameras.list_cameras())
    bridge = system_cameras.serve(0)      # now found by --stream auto
    system_cameras.release(0)
"""

import os
import struct
import sys
import threading
import time
import uuid

from hardware.connectors.contracts import FrameSource
from hardware.exceptions import HardwareError

REQUESTED_SIZE = (1920, 1080)        # Linux "best" request; the driver picks the nearest it has
STANDARD_SIZES = ((640, 480), (1280, 720), (1920, 1080), (2560, 1440), (3840, 2160))
_mode = {"width": 0, "height": 0, "fps": 0}  # 0 = the best the camera offers


def set_mode(width: int = 0, height: int = 0, fps: int = 0) -> dict:
    """The picture size and rate cameras opened from now on ask for; 0
    means the best the camera offers (largest size, then highest rate up to
    30 fps). Cameras already held keep their mode until released."""
    for value in (width, height, fps):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise CameraError("width, height and fps must be whole numbers, 0 for the camera's best.")
    if (width == 0) != (height == 0) or width > 16384 or height > 16384 or fps > 240:
        raise CameraError("give both width and height (up to 16384) or neither, and fps up to 240.")
    _mode.update(width=width, height=height, fps=fps)
    return dict(_mode)


def get_mode() -> dict:
    return dict(_mode)


def pick_mode(offered: list, wanted: dict):
    """From offered (width, height, fps) modes, the one closest to wanted:
    the exact size if offered, else the nearest by area; for "best", the
    largest size. Among equal sizes, the rate nearest wanted fps (30 for
    best). None when nothing is offered."""
    if not offered:
        return None
    if wanted.get("width"):
        target = wanted["width"] * wanted["height"]
        size_key = lambda m: (abs(m[0] * m[1] - target), -m[0] * m[1])
    else:
        size_key = lambda m: -m[0] * m[1]
    best_size = min(offered, key=size_key)[:2]
    fps = wanted.get("fps") or 30
    same = [m for m in offered if m[:2] == best_size]
    return min(same, key=lambda m: (abs(m[2] - fps), -m[2]))
READ_TIMEOUT = 5.0
WARMUP_SECONDS = 3.0
WARMUP_SPREAD = 8
_PREFIX = "camera:"


class CameraError(HardwareError):
    """A camera could not be listed, opened or read."""


def source_for(index: int) -> str:
    return f"{_PREFIX}{index}"


def parse_source(text: str):
    if not text.startswith(_PREFIX):
        return None
    try:
        index = int(text[len(_PREFIX):])
    except ValueError:
        raise CameraError(f"{text!r} is not a camera source (camera:NUMBER).") from None
    if index < 0:
        raise CameraError(f"{text!r} is not a camera source (camera:NUMBER).")
    return index


# ================================================================== Windows
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    class _GUID(ctypes.Structure):
        _fields_ = [("data", ctypes.c_ubyte * 16)]

        @classmethod
        def of(cls, text):
            value = cls()
            ctypes.memmove(value.data, uuid.UUID(text).bytes_le, 16)
            return value

    _HRESULT = ctypes.c_long
    _MF_VERSION = 0x00020070
    _SOURCE_TYPE = _GUID.of("c60ac5fe-252a-478f-a0ef-bc8fa5f7cad3")
    _VIDCAP = _GUID.of("8ac3587a-4ae7-42d8-99e0-0a6013eef90f")
    _FRIENDLY_NAME = _GUID.of("60d0e559-52f8-4fa2-bbce-acdb34a8ec01")
    _SYMBOLIC_LINK = _GUID.of("58f0aad8-22bf-4f8a-bb3d-d2c4978c6e2f")
    _ENABLE_VIDEO_PROCESSING = _GUID.of("fb394f3d-ccf1-42ee-bbb3-f9b845d5681d")
    _MT_MAJOR_TYPE = _GUID.of("48eba18e-f8c9-4687-bf11-0a74c9f96a8f")
    _MT_SUBTYPE = _GUID.of("f7e34c9a-42e8-4714-b74b-cb29d72c35e5")
    _MT_FRAME_SIZE = _GUID.of("1652c33d-d6b2-4012-b834-72030849a37d")
    _MT_DEFAULT_STRIDE = _GUID.of("644b4e48-1e02-4516-b0eb-c01ca9d49ac6")
    _MT_FRAME_RATE = _GUID.of("c459a2e8-3d2c-4e44-b132-fee5156c7bb0")
    _VIDEO = _GUID.of("73646976-0000-0010-8000-00aa00389b71")
    _RGB32 = _GUID.of("00000016-0000-0010-8000-00aa00389b71")
    _NATIVE = {"3231564e": "nv12", "32595559": "yuy2", "47504a4d": "mjpeg"}   # FOURCC subtypes it can serve
    _IID_MEDIA_SOURCE = _GUID.of("279a808d-aec7-40c8-9c6b-a6b492c78a66")
    _FIRST_VIDEO_STREAM = 0xFFFFFFFC
    _ALL_STREAMS = 0xFFFFFFFE
    _END_OF_STREAM = 0x2
    _ERROR_FLAG = 0x1

    # vtable slots (IUnknown 0-2, IMFAttributes 3-32, then the interface's own)
    _RELEASE, _GET_UINT32, _GET_UINT64, _GET_GUID, _GET_ALLOC_STRING = 2, 7, 8, 10, 13
    _SET_UINT32, _SET_UINT64, _SET_GUID = 21, 22, 24
    _ACTIVATE_OBJECT, _SHUTDOWN_OBJECT = 33, 34
    _READER_SET_SELECTION, _READER_GET_NATIVE, _READER_GET_CURRENT, _READER_SET_CURRENT, _READER_READ = 4, 5, 6, 7, 9
    _SAMPLE_CONTIGUOUS = 41
    _BUFFER_LOCK, _BUFFER_UNLOCK = 3, 4
    _SOURCE_SHUTDOWN = 12

    _initialised = threading.local()
    _started = False
    _start_lock = threading.Lock()

    def _dll(name):
        try:
            return ctypes.WinDLL(name)
        except OSError as exc:
            raise CameraError(f"Windows camera service ({name}) is not available: {exc}") from exc

    def _check(hr, what):
        if hr < 0:
            raise CameraError(f"{what} failed (Windows error 0x{hr & 0xFFFFFFFF:08X}).")
        return hr

    def _call(obj, slot, restype, argtypes, *args):
        vtable = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        prototype = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)
        return prototype(vtable[slot])(obj, *args)

    def _release(obj):
        if obj:
            _call(obj, _RELEASE, ctypes.c_ulong, ())

    def _ready():
        global _started
        if not getattr(_initialised, "com", False):
            ole32 = _dll("ole32")
            ole32.CoInitializeEx.restype = _HRESULT
            hr = ole32.CoInitializeEx(None, 0)                       # COINIT_MULTITHREADED
            if hr < 0 and (hr & 0xFFFFFFFF) != 0x80010106:          # RPC_E_CHANGED_MODE is usable
                _check(hr, "starting COM")
            _initialised.com = True
        with _start_lock:
            if not _started:
                mfplat = _dll("mfplat")
                mfplat.MFStartup.restype = _HRESULT
                _check(mfplat.MFStartup(_MF_VERSION, 0), "starting Media Foundation")
                _started = True

    def _attributes(count):
        mfplat = _dll("mfplat")
        mfplat.MFCreateAttributes.restype = _HRESULT
        attrs = ctypes.c_void_p()
        _check(mfplat.MFCreateAttributes(ctypes.byref(attrs), count), "creating attributes")
        return attrs

    def _string(obj, key):
        text = ctypes.c_wchar_p()
        length = ctypes.c_uint32()
        hr = _call(obj, _GET_ALLOC_STRING, _HRESULT,
                   (ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_wchar_p), ctypes.POINTER(ctypes.c_uint32)),
                   ctypes.byref(key), ctypes.byref(text), ctypes.byref(length))
        if hr < 0:
            return ""
        value = text.value or ""
        ctypes.windll.ole32.CoTaskMemFree(text)
        return value

    def _devices():
        """[(activate pointer, name, symbolic link)]; the caller releases the pointers."""
        _ready()
        attrs = _attributes(1)
        try:
            _check(_call(attrs, _SET_GUID, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(_GUID)),
                         ctypes.byref(_SOURCE_TYPE), ctypes.byref(_VIDCAP)), "selecting video devices")
            mf = _dll("mf")
            mf.MFEnumDeviceSources.restype = _HRESULT
            array = ctypes.POINTER(ctypes.c_void_p)()
            count = ctypes.c_uint32()
            _check(mf.MFEnumDeviceSources(attrs, ctypes.byref(array), ctypes.byref(count)), "listing cameras")
        finally:
            _release(attrs)
        found = []
        for i in range(count.value):
            activate = ctypes.c_void_p(array[i])
            found.append((activate, _string(activate, _FRIENDLY_NAME), _string(activate, _SYMBOLIC_LINK)))
        if array:
            ctypes.windll.ole32.CoTaskMemFree(array)
        return found

    def _list():
        result = []
        for i, (activate, name, link) in enumerate(_devices()):
            result.append({"index": i, "name": name or f"Camera {i}", "device": link,
                           "backend": "Windows Media Foundation"})
            _release(activate)
        return result

    class _Camera:
        def __init__(self, index):
            devices = _devices()
            if index >= len(devices):
                for activate, _, _ in devices:
                    _release(activate)
                raise CameraError(f"there is no camera {index} ({len(devices)} found).")
            self.name = devices[index][1] or f"Camera {index}"
            self._activate = devices[index][0]
            for i, (activate, _, _) in enumerate(devices):
                if i != index:
                    _release(activate)
            self._source = ctypes.c_void_p()
            self._reader = ctypes.c_void_p()
            self._lock = threading.Lock()
            try:
                self._open()
            except Exception:
                self.close()
                raise

        def _open(self):
            hr = _call(self._activate, _ACTIVATE_OBJECT, _HRESULT,
                       (ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_void_p)),
                       ctypes.byref(_IID_MEDIA_SOURCE), ctypes.byref(self._source))
            if hr < 0:
                raise CameraError(f"{self.name} could not be opened; it may be in use by another program "
                                  f"or blocked in Windows camera privacy settings (0x{hr & 0xFFFFFFFF:08X}).")
            attrs = _attributes(1)
            try:
                _call(attrs, _SET_UINT32, _HRESULT, (ctypes.POINTER(_GUID), ctypes.c_uint32),
                      ctypes.byref(_ENABLE_VIDEO_PROCESSING), 1)
                mfrw = _dll("mfreadwrite")
                mfrw.MFCreateSourceReaderFromMediaSource.restype = _HRESULT
                _check(mfrw.MFCreateSourceReaderFromMediaSource(self._source, attrs, ctypes.byref(self._reader)),
                       f"opening a reader on {self.name}")
            finally:
                _release(attrs)
            _call(self._reader, _READER_SET_SELECTION, _HRESULT, (wintypes.DWORD, wintypes.BOOL), _ALL_STREAMS, 0)
            _check(_call(self._reader, _READER_SET_SELECTION, _HRESULT, (wintypes.DWORD, wintypes.BOOL),
                         _FIRST_VIDEO_STREAM, 1), "selecting the video stream")
            self.modes, chosen = self._choose_native()
            self.pixel_format = "bgra32" if self._ask_rgb32(chosen) else self._use_native(chosen)
            self.fps = chosen[2] if chosen else 0
            current = ctypes.c_void_p()
            _check(_call(self._reader, _READER_GET_CURRENT, _HRESULT, (wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)),
                         _FIRST_VIDEO_STREAM, ctypes.byref(current)), "reading the picture size")
            try:
                size = ctypes.c_uint64()
                _check(_call(current, _GET_UINT64, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_uint64)),
                             ctypes.byref(_MT_FRAME_SIZE), ctypes.byref(size)), "reading the picture size")
                self.width, self.height = size.value >> 32, size.value & 0xFFFFFFFF
                stride = ctypes.c_uint32()
                hr = _call(current, _GET_UINT32, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_uint32)),
                           ctypes.byref(_MT_DEFAULT_STRIDE), ctypes.byref(stride))
                signed = struct.unpack("<i", struct.pack("<I", stride.value))[0] if hr >= 0 else self.width * 4
                self.bottom_up = signed < 0 and self.pixel_format == "bgra32"
            finally:
                _release(current)

        def _native_types(self) -> list:
            """(index, fourcc code, width, height, fps) for every type the camera offers."""
            found = []
            for i in range(512):
                native = ctypes.c_void_p()
                if _call(self._reader, _READER_GET_NATIVE, _HRESULT,
                         (wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)),
                         _FIRST_VIDEO_STREAM, i, ctypes.byref(native)) < 0:
                    break
                try:
                    subtype, size, rate = _GUID(), ctypes.c_uint64(), ctypes.c_uint64()
                    if (_call(native, _GET_GUID, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(_GUID)),
                              ctypes.byref(_MT_SUBTYPE), ctypes.byref(subtype)) < 0
                            or _call(native, _GET_UINT64, _HRESULT,
                                     (ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_uint64)),
                                     ctypes.byref(_MT_FRAME_SIZE), ctypes.byref(size)) < 0):
                        continue
                    fps = 0
                    if _call(native, _GET_UINT64, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_uint64)),
                             ctypes.byref(_MT_FRAME_RATE), ctypes.byref(rate)) >= 0 and rate.value & 0xFFFFFFFF:
                        fps = round((rate.value >> 32) / (rate.value & 0xFFFFFFFF))
                    found.append((i, bytes(subtype.data[:4])[::-1].hex(), size.value >> 32,
                                  size.value & 0xFFFFFFFF, fps))
                finally:
                    _release(native)
            return found

        def _choose_native(self):
            """Set the camera to the offered type closest to the requested mode
            (set_mode); returns (offered modes, chosen (w, h, fps) or None)."""
            types = self._native_types()
            modes = sorted({(w, h, f) for _, _, w, h, f in types}, key=lambda m: (-m[0] * m[1], -m[2]))
            chosen = pick_mode(modes, _mode)
            if chosen is None:
                return modes, None
            for index, _code, w, h, f in types:
                if (w, h, f) != chosen:
                    continue
                native = ctypes.c_void_p()
                if _call(self._reader, _READER_GET_NATIVE, _HRESULT,
                         (wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)),
                         _FIRST_VIDEO_STREAM, index, ctypes.byref(native)) < 0:
                    continue
                try:
                    if _call(self._reader, _READER_SET_CURRENT, _HRESULT,
                             (wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p),
                             _FIRST_VIDEO_STREAM, None, native) >= 0:
                        return modes, chosen
                finally:
                    _release(native)
            return modes, None

        def _ask_rgb32(self, chosen=None) -> bool:
            mfplat = _dll("mfplat")
            mfplat.MFCreateMediaType.restype = _HRESULT
            wanted = ctypes.c_void_p()
            _check(mfplat.MFCreateMediaType(ctypes.byref(wanted)), "creating a media type")
            try:
                for key, value in ((_MT_MAJOR_TYPE, _VIDEO), (_MT_SUBTYPE, _RGB32)):
                    _call(wanted, _SET_GUID, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(_GUID)),
                          ctypes.byref(key), ctypes.byref(value))
                if chosen:                                  # keep the chosen size through the conversion
                    _call(wanted, _SET_UINT64, _HRESULT, (ctypes.POINTER(_GUID), ctypes.c_uint64),
                          ctypes.byref(_MT_FRAME_SIZE), (chosen[0] << 32) | chosen[1])
                return _call(self._reader, _READER_SET_CURRENT, _HRESULT,
                             (wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p),
                             _FIRST_VIDEO_STREAM, None, wanted) >= 0
            finally:
                _release(wanted)

        def _use_native(self, chosen=None) -> str:
            """Pick the picture format the camera itself offers that can be served,
            the chosen mode's first when it is one."""
            offered = []
            order = list(range(256))
            if chosen:
                order = [i for i, code, w, h, f in self._native_types()
                         if (w, h, f) == chosen and code in _NATIVE] + order
            for i in order:
                native = ctypes.c_void_p()
                if _call(self._reader, _READER_GET_NATIVE, _HRESULT,
                         (wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)),
                         _FIRST_VIDEO_STREAM, i, ctypes.byref(native)) < 0:
                    break
                try:
                    subtype = _GUID()
                    if _call(native, _GET_GUID, _HRESULT, (ctypes.POINTER(_GUID), ctypes.POINTER(_GUID)),
                             ctypes.byref(_MT_SUBTYPE), ctypes.byref(subtype)) < 0:
                        continue
                    code = bytes(subtype.data[:4])[::-1].hex()
                    offered.append(bytes(subtype.data[:4]).decode("latin-1"))
                    if code in _NATIVE and _call(self._reader, _READER_SET_CURRENT, _HRESULT,
                                                 (wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p),
                                                 _FIRST_VIDEO_STREAM, None, native) >= 0:
                        return _NATIVE[code]
                finally:
                    _release(native)
            raise CameraError(f"{self.name} offers no picture format Identity Tools can read "
                              f"(offered: {', '.join(sorted(set(offered))) or 'none'}).")

        def read_frame(self) -> dict:
            _ready()
            with self._lock:
                if not self._reader:
                    raise CameraError(f"{self.name} is closed.")
                deadline = time.monotonic() + READ_TIMEOUT
                while time.monotonic() < deadline:
                    actual, flags, stamp = wintypes.DWORD(), wintypes.DWORD(), ctypes.c_longlong()
                    sample = ctypes.c_void_p()
                    _check(_call(self._reader, _READER_READ, _HRESULT,
                                 (wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                                  ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(ctypes.c_longlong),
                                  ctypes.POINTER(ctypes.c_void_p)),
                                 _FIRST_VIDEO_STREAM, 0, ctypes.byref(actual), ctypes.byref(flags),
                                 ctypes.byref(stamp), ctypes.byref(sample)), f"reading from {self.name}")
                    if flags.value & (_END_OF_STREAM | _ERROR_FLAG):
                        _release(sample)
                        raise CameraError(f"{self.name} stopped delivering pictures (unplugged or taken over?).")
                    if not sample:
                        continue                                      # a stream tick, not a picture
                    try:
                        return self._picture(sample, stamp.value)
                    finally:
                        _release(sample)
                raise CameraError(f"{self.name} sent no picture within {READ_TIMEOUT:g} seconds.")

        def _picture(self, sample, stamp) -> dict:
            buffer = ctypes.c_void_p()
            _check(_call(sample, _SAMPLE_CONTIGUOUS, _HRESULT, (ctypes.POINTER(ctypes.c_void_p),),
                         ctypes.byref(buffer)), "collecting the picture")
            try:
                data, maximum, length = ctypes.POINTER(ctypes.c_ubyte)(), wintypes.DWORD(), wintypes.DWORD()
                _check(_call(buffer, _BUFFER_LOCK, _HRESULT,
                             (ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte)), ctypes.POINTER(wintypes.DWORD),
                              ctypes.POINTER(wintypes.DWORD)),
                             ctypes.byref(data), ctypes.byref(maximum), ctypes.byref(length)), "reading the picture")
                try:
                    size = {"bgra32": self.width * 4 * self.height, "yuy2": self.width * 2 * self.height,
                            "nv12": self.width * self.height * 3 // 2}.get(self.pixel_format, length.value)
                    if length.value < size or size == 0:
                        raise CameraError(f"{self.name} sent {length.value} bytes, {size} expected.")
                    raw = ctypes.string_at(data, size)
                finally:
                    _call(buffer, _BUFFER_UNLOCK, _HRESULT, ())
            finally:
                _release(buffer)
            frame = {"pixel_format": self.pixel_format, "samples": raw, "spectrum": "visible",
                     "timestamp_us": max(0, stamp // 10)}
            if self.pixel_format == "mjpeg":
                return frame
            if self.bottom_up:
                row = self.width * 4
                raw = b"".join(raw[y * row:(y + 1) * row] for y in range(self.height - 1, -1, -1))
                frame["samples"] = raw
            frame.update(width=self.width, height=self.height)
            return frame

        def close(self):
            with self._lock:
                _release(self._reader)
                self._reader = ctypes.c_void_p()
                if self._source:
                    _call(self._source, _SOURCE_SHUTDOWN, _HRESULT, ())
                    _release(self._source)
                    self._source = ctypes.c_void_p()
                if self._activate:
                    _call(self._activate, _SHUTDOWN_OBJECT, _HRESULT, ())
                    _release(self._activate)
                    self._activate = ctypes.c_void_p()


# ==================================================================== Linux
elif sys.platform.startswith("linux"):
    import fcntl
    import mmap
    import select

    def _ioc(direction, number, size):
        return (direction << 30) | (size << 16) | (ord("V") << 8) | number

    _QUERYCAP = _ioc(2, 0, 104)
    _S_FMT = _ioc(3, 5, 208)
    _S_PARM = _ioc(3, 22, 204)
    _REQBUFS = _ioc(3, 8, 20)
    _BUFFER_SIZE = 88 if struct.calcsize("P") == 8 else 68
    _QUERYBUF = _ioc(3, 9, _BUFFER_SIZE)
    _QBUF = _ioc(3, 15, _BUFFER_SIZE)
    _DQBUF = _ioc(3, 17, _BUFFER_SIZE)
    _STREAMON = _ioc(1, 18, 4)
    _STREAMOFF = _ioc(1, 19, 4)
    _CAPTURE, _MMAP = 1, 1
    _CAP_VIDEO_CAPTURE, _CAP_STREAMING, _CAP_DEVICE_CAPS = 0x1, 0x04000000, 0x80000000
    _FOURCC = {b"YUYV": "yuyv", b"MJPG": "mjpeg", b"JPEG": "mjpeg", b"GREY": "gray8", b"UYVY": "uyvy",
               b"NV12": "nv12", b"YU12": "i420", b"RGB3": "rgb24", b"BGR3": "bgr24", b"Y16 ": "gray16le"}
    _M_OFFSET = 64 if _BUFFER_SIZE == 88 else 52

    def _capability(fd):
        cap = bytearray(104)
        fcntl.ioctl(fd, _QUERYCAP, cap)
        caps, device_caps = struct.unpack_from("<II", cap, 84)
        usable = device_caps if caps & _CAP_DEVICE_CAPS else caps
        name = bytes(cap[16:48]).split(b"\0")[0].decode("utf-8", "replace")
        return name, usable

    def _nodes():
        root = "/dev"
        try:
            names = sorted((n for n in os.listdir(root) if n.startswith("video") and n[5:].isdigit()),
                           key=lambda n: int(n[5:]))
        except OSError:
            return []
        return [os.path.join(root, n) for n in names]

    def _list():
        result = []
        for path in _nodes():
            try:
                fd = os.open(path, os.O_RDWR | os.O_NONBLOCK)
            except OSError:
                continue
            try:
                name, usable = _capability(fd)
            except OSError:
                continue
            finally:
                os.close(fd)
            if usable & _CAP_VIDEO_CAPTURE and usable & _CAP_STREAMING:
                result.append({"index": len(result), "name": name or path, "device": path,
                               "backend": "Video4Linux2"})
        return result

    class _Camera:
        def __init__(self, index):
            cameras = _list()
            if index >= len(cameras):
                raise CameraError(f"there is no camera {index} ({len(cameras)} found).")
            self.name, self.path = cameras[index]["name"], cameras[index]["device"]
            self._lock = threading.Lock()
            self._maps = []
            self.fd = None
            try:
                self.fd = os.open(self.path, os.O_RDWR | os.O_NONBLOCK)
                self._start()
            except OSError as exc:
                self.close()
                raise CameraError(f"{self.name} ({self.path}) could not be opened; it may be in use: {exc}") from exc

        def _start(self):
            fmt = bytearray(208)
            size = (_mode["width"], _mode["height"]) if _mode["width"] else REQUESTED_SIZE
            struct.pack_into("<IIIIII", fmt, 0, _CAPTURE, 0, size[0], size[1],
                             struct.unpack("<I", b"YUYV")[0], 0)
            fcntl.ioctl(self.fd, _S_FMT, fmt)
            self.width, self.height, code = struct.unpack_from("<III", fmt, 8)
            fourcc = struct.pack("<I", code)
            if fourcc not in _FOURCC:
                for other in (b"MJPG", b"GREY", b"UYVY", b"NV12", b"RGB3"):
                    struct.pack_into("<II", fmt, 8, size[0], size[1])
                    struct.pack_into("<I", fmt, 16, struct.unpack("<I", other)[0])
                    fcntl.ioctl(self.fd, _S_FMT, fmt)
                    self.width, self.height, code = struct.unpack_from("<III", fmt, 8)
                    fourcc = struct.pack("<I", code)
                    if fourcc in _FOURCC:
                        break
                else:
                    raise CameraError(f"{self.name} offers only {fourcc!r} pictures, which are not supported.")
            self.pixel_format = _FOURCC[fourcc]
            self.modes, self.fps = [], _mode["fps"] or 0
            if _mode["fps"]:
                parm = bytearray(204)                       # v4l2_streamparm: type, capability, mode, 1/fps
                struct.pack_into("<IIIII", parm, 0, _CAPTURE, 0, 0, 1, _mode["fps"])
                try:
                    fcntl.ioctl(self.fd, _S_PARM, parm)
                    num, den = struct.unpack_from("<II", parm, 12)
                    self.fps = round(den / num) if num else self.fps
                except OSError:
                    pass                                    # the driver keeps its own rate
            request = bytearray(20)
            struct.pack_into("<III", request, 0, 4, _CAPTURE, _MMAP)
            fcntl.ioctl(self.fd, _REQBUFS, request)
            count = struct.unpack_from("<I", request, 0)[0]
            if count < 1:
                raise CameraError(f"{self.name} gave no capture buffers.")
            for i in range(count):
                buf = self._buffer(i)
                fcntl.ioctl(self.fd, _QUERYBUF, buf)
                offset = struct.unpack_from("<I", buf, _M_OFFSET)[0]
                length = struct.unpack_from("<I", buf, _M_OFFSET + (8 if _BUFFER_SIZE == 88 else 4))[0]
                self._maps.append(mmap.mmap(self.fd, length, mmap.MAP_SHARED, mmap.PROT_READ, offset=offset))
                fcntl.ioctl(self.fd, _QBUF, buf)
            fcntl.ioctl(self.fd, _STREAMON, struct.pack("<I", _CAPTURE))

        @staticmethod
        def _buffer(index):
            buf = bytearray(_BUFFER_SIZE)
            struct.pack_into("<II", buf, 0, index, _CAPTURE)
            struct.pack_into("<I", buf, _M_OFFSET - 4, _MMAP)
            return buf

        def read_frame(self) -> dict:
            with self._lock:
                if self.fd is None:
                    raise CameraError(f"{self.name} is closed.")
                ready, _, _ = select.select([self.fd], [], [], READ_TIMEOUT)
                if not ready:
                    raise CameraError(f"{self.name} sent no picture within {READ_TIMEOUT:g} seconds.")
                buf = self._buffer(0)
                try:
                    fcntl.ioctl(self.fd, _DQBUF, buf)
                except OSError as exc:
                    raise CameraError(f"{self.name} stopped delivering pictures: {exc}") from exc
                index, _, used = struct.unpack_from("<III", buf, 0)
                data = self._maps[index][:used]
                fcntl.ioctl(self.fd, _QBUF, buf)
            frame = {"pixel_format": self.pixel_format, "samples": data, "spectrum": "visible",
                     "timestamp_us": int(time.time() * 1_000_000)}
            if self.pixel_format != "mjpeg":
                frame.update(width=self.width, height=self.height)
            return frame

        def close(self):
            with self._lock:
                if self.fd is None:
                    return
                try:
                    fcntl.ioctl(self.fd, _STREAMOFF, struct.pack("<I", _CAPTURE))
                except OSError:
                    pass
                for m in self._maps:
                    m.close()
                self._maps = []
                os.close(self.fd)
                self.fd = None


# ==================================================================== macOS
elif sys.platform == "darwin":
    import ctypes
    import ctypes.util

    def _lib(path):
        try:
            return ctypes.CDLL(path)
        except OSError as exc:
            raise CameraError(f"the macOS camera service ({path}) is not available: {exc}") from exc

    _objc = _lib(ctypes.util.find_library("objc") or "/usr/lib/libobjc.dylib")
    _objc.objc_getClass.restype = ctypes.c_void_p
    _objc.objc_getClass.argtypes = (ctypes.c_char_p,)
    _objc.sel_registerName.restype = ctypes.c_void_p
    _objc.sel_registerName.argtypes = (ctypes.c_char_p,)
    _objc.objc_allocateClassPair.restype = ctypes.c_void_p
    _objc.objc_allocateClassPair.argtypes = (ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t)
    _objc.class_addMethod.restype = ctypes.c_bool
    _objc.class_addMethod.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p)
    _objc.objc_registerClassPair.argtypes = (ctypes.c_void_p,)
    _objc.objc_autoreleasePoolPush.restype = ctypes.c_void_p
    _objc.objc_autoreleasePoolPop.argtypes = (ctypes.c_void_p,)
    _foundation = _lib("/System/Library/Frameworks/Foundation.framework/Foundation")
    _avf = _lib("/System/Library/Frameworks/AVFoundation.framework/AVFoundation")
    _cm = _lib("/System/Library/Frameworks/CoreMedia.framework/CoreMedia")
    _cv = _lib("/System/Library/Frameworks/CoreVideo.framework/CoreVideo")
    _system = _lib("/usr/lib/libSystem.B.dylib")
    _cm.CMSampleBufferGetImageBuffer.restype = ctypes.c_void_p
    _cm.CMSampleBufferGetImageBuffer.argtypes = (ctypes.c_void_p,)
    for _name, _res in (("CVPixelBufferLockBaseAddress", ctypes.c_int32), ("CVPixelBufferUnlockBaseAddress", ctypes.c_int32),
                        ("CVPixelBufferGetBaseAddress", ctypes.c_void_p), ("CVPixelBufferGetBytesPerRow", ctypes.c_size_t),
                        ("CVPixelBufferGetWidth", ctypes.c_size_t), ("CVPixelBufferGetHeight", ctypes.c_size_t)):
        getattr(_cv, _name).restype = _res
        getattr(_cv, _name).argtypes = (ctypes.c_void_p,) + ((ctypes.c_uint64,) if "Lock" in _name else ())
    _system.dispatch_queue_create.restype = ctypes.c_void_p
    _system.dispatch_queue_create.argtypes = (ctypes.c_char_p, ctypes.c_void_p)
    _BGRA = 0x42475241                                   # kCVPixelFormatType_32BGRA
    _AUTHORIZED, _DENIED, _RESTRICTED = 3, 2, 1

    def _send(obj, selector, *args, restype=ctypes.c_void_p, argtypes=()):
        send = ctypes.CFUNCTYPE(restype, ctypes.c_void_p, ctypes.c_void_p, *argtypes)(
            ctypes.cast(_objc.objc_msgSend, ctypes.c_void_p).value)
        return send(obj, _objc.sel_registerName(selector.encode()), *args)

    def _cls(name):
        value = _objc.objc_getClass(name.encode())
        if not value:
            raise CameraError(f"the macOS class {name} is not available.")
        return value

    def _nsstring(text):
        return _send(_cls("NSString"), "stringWithUTF8String:", text.encode("utf-8"), argtypes=(ctypes.c_char_p,))

    def _text(nsstring):
        if not nsstring:
            return ""
        raw = _send(nsstring, "UTF8String", restype=ctypes.c_char_p)
        return raw.decode("utf-8", "replace") if raw else ""

    def _video_type():
        return ctypes.c_void_p.in_dll(_avf, "AVMediaTypeVideo").value

    def _device_list():
        devices = _send(_cls("AVCaptureDevice"), "devicesWithMediaType:", _video_type(), argtypes=(ctypes.c_void_p,))
        count = _send(devices, "count", restype=ctypes.c_size_t) if devices else 0
        return [_send(devices, "objectAtIndex:", i, argtypes=(ctypes.c_size_t,)) for i in range(count)]

    def _list():
        pool = _objc.objc_autoreleasePoolPush()
        try:
            result = []
            for i, device in enumerate(_device_list()):
                result.append({"index": i, "name": _text(_send(device, "localizedName")) or f"Camera {i}",
                               "device": _text(_send(device, "uniqueID")), "backend": "macOS AVFoundation"})
            return result
        finally:
            _objc.objc_autoreleasePoolPop(pool)

    _DELEGATES = {}                                     # delegate object -> camera
    _CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                                 ctypes.c_void_p)
    _delegate_class = None

    def _on_frame(self_obj, _sel, _output, sample_buffer, _connection):
        camera = _DELEGATES.get(self_obj)
        if camera is None:
            return
        image = _cm.CMSampleBufferGetImageBuffer(sample_buffer)
        if not image or _cv.CVPixelBufferLockBaseAddress(image, 1) != 0:
            return
        try:
            width, height = _cv.CVPixelBufferGetWidth(image), _cv.CVPixelBufferGetHeight(image)
            row, base = _cv.CVPixelBufferGetBytesPerRow(image), _cv.CVPixelBufferGetBaseAddress(image)
            if not base or row < width * 4:
                return
            if row == width * 4:
                raw = ctypes.string_at(base, row * height)
            else:
                raw = b"".join(ctypes.string_at(base + y * row, width * 4) for y in range(height))
        finally:
            _cv.CVPixelBufferUnlockBaseAddress(image, 1)
        camera._deliver(width, height, raw)

    _on_frame_c = _CALLBACK(_on_frame)

    def _delegate():
        global _delegate_class
        if _delegate_class is None:
            cls = _objc.objc_getClass(b"BrisartCameraDelegate")
            if not cls:
                cls = _objc.objc_allocateClassPair(_cls("NSObject"), b"BrisartCameraDelegate", 0)
                _objc.class_addMethod(cls, _objc.sel_registerName(b"captureOutput:didOutputSampleBuffer:fromConnection:"),
                                      ctypes.cast(_on_frame_c, ctypes.c_void_p), b"v@:@@@")
                _objc.objc_registerClassPair(cls)
            _delegate_class = cls
        return _send(_send(_delegate_class, "alloc"), "init")

    class _Camera:
        def __init__(self, index):
            self._lock = threading.Lock()
            self._ready = threading.Condition(self._lock)
            self._frame, self._seq, self._taken = None, 0, 0
            self._session = self._output = self._delegate_obj = None
            pool = _objc.objc_autoreleasePoolPush()
            try:
                devices = _device_list()
                if index >= len(devices):
                    raise CameraError(f"there is no camera {index} ({len(devices)} found).")
                device = devices[index]
                self.name = _text(_send(device, "localizedName")) or f"Camera {index}"
                status = _send(_cls("AVCaptureDevice"), "authorizationStatusForMediaType:", _video_type(),
                               restype=ctypes.c_long, argtypes=(ctypes.c_void_p,))
                if status in (_DENIED, _RESTRICTED):
                    raise CameraError(f"camera access is turned off for this program; allow it in System Settings > "
                                      f"Privacy & Security > Camera (for Terminal or the Python app), then scan again.")
                error = ctypes.c_void_p()
                camera_input = _send(_cls("AVCaptureDeviceInput"), "deviceInputWithDevice:error:", device,
                                     ctypes.byref(error), argtypes=(ctypes.c_void_p, ctypes.c_void_p))
                if not camera_input:
                    detail = _text(_send(error.value, "localizedDescription")) if error.value else "unknown reason"
                    raise CameraError(f"{self.name} could not be opened: {detail}")
                self._session = _send(_send(_cls("AVCaptureSession"), "alloc"), "init")
                names = {2160: "3840x2160", 1080: "1920x1080", 720: "1280x720", 480: "640x480"}
                wanted = pick_mode([(w, h, 30) for w, h in STANDARD_SIZES if h in names], _mode)
                tries = [wanted[1]] if _mode["width"] else [2160, 1080, 720]
                self.modes, self.fps = [], 0
                for height in tries + [720]:
                    try:
                        preset = ctypes.c_void_p.in_dll(_avf, f"AVCaptureSessionPreset{names[height]}").value
                    except ValueError:
                        continue
                    if _send(self._session, "canSetSessionPreset:", preset, restype=ctypes.c_bool,
                             argtypes=(ctypes.c_void_p,)):
                        _send(self._session, "setSessionPreset:", preset, restype=None, argtypes=(ctypes.c_void_p,))
                        break
                if not _send(self._session, "canAddInput:", camera_input, restype=ctypes.c_bool, argtypes=(ctypes.c_void_p,)):
                    raise CameraError(f"{self.name} is in use or cannot be added to a capture session.")
                _send(self._session, "addInput:", camera_input, restype=None, argtypes=(ctypes.c_void_p,))
                self._output = _send(_send(_cls("AVCaptureVideoDataOutput"), "alloc"), "init")
                key = ctypes.c_void_p.in_dll(_cv, "kCVPixelBufferPixelFormatTypeKey").value
                number = _send(_cls("NSNumber"), "numberWithUnsignedInt:", _BGRA, argtypes=(ctypes.c_uint32,))
                settings = _send(_cls("NSDictionary"), "dictionaryWithObject:forKey:", number, key,
                                 argtypes=(ctypes.c_void_p, ctypes.c_void_p))
                _send(self._output, "setVideoSettings:", settings, restype=None, argtypes=(ctypes.c_void_p,))
                _send(self._output, "setAlwaysDiscardsLateVideoFrames:", True, restype=None, argtypes=(ctypes.c_bool,))
                self._delegate_obj = _delegate()
                _DELEGATES[self._delegate_obj] = self
                queue = _system.dispatch_queue_create(b"com.brisart.camera", None)
                _send(self._output, "setSampleBufferDelegate:queue:", self._delegate_obj, queue,
                      restype=None, argtypes=(ctypes.c_void_p, ctypes.c_void_p))
                if not _send(self._session, "canAddOutput:", self._output, restype=ctypes.c_bool,
                             argtypes=(ctypes.c_void_p,)):
                    raise CameraError(f"{self.name} cannot deliver pictures to this program.")
                _send(self._session, "addOutput:", self._output, restype=None, argtypes=(ctypes.c_void_p,))
                _send(self._session, "startRunning", restype=None)
            except Exception:
                self.close()
                raise
            finally:
                _objc.objc_autoreleasePoolPop(pool)

        def _deliver(self, width, height, raw):
            with self._ready:
                self._frame = (width, height, raw, int(time.time() * 1_000_000))
                self._seq += 1
                self._ready.notify_all()

        def read_frame(self) -> dict:
            with self._ready:
                if self._session is None:
                    raise CameraError(f"{self.name} is closed.")
                if not self._ready.wait_for(lambda: self._seq > self._taken, READ_TIMEOUT):
                    raise CameraError(f"{self.name} sent no picture within {READ_TIMEOUT:g} seconds; if macOS "
                                      f"asked for camera access, allow it and try again.")
                self._taken = self._seq
                width, height, raw, stamp = self._frame
            return {"pixel_format": "bgra32", "width": width, "height": height, "samples": raw,
                    "spectrum": "visible", "timestamp_us": stamp}

        def close(self):
            if self._session:
                _send(self._session, "stopRunning", restype=None)
            if self._output:
                _send(self._output, "setSampleBufferDelegate:queue:", None, None, restype=None,
                      argtypes=(ctypes.c_void_p, ctypes.c_void_p))
            for obj in (self._output, self._session, self._delegate_obj):
                if obj:
                    _DELEGATES.pop(obj, None)
                    _send(obj, "release", restype=None)
            with self._lock:
                self._session = self._output = self._delegate_obj = None


# ==================================================================== other
else:
    def _list():
        return []

    class _Camera:
        def __init__(self, index):
            raise CameraError(f"cameras on {sys.platform} are not read directly; connect the camera "
                              "through a Brisart Stream bridge.")


# ================================================================== holding
_held = {}                 # index -> open camera
_bridges = {}              # index -> StreamBridge sharing that camera
_lock = threading.Lock()


def list_cameras() -> list:
    try:
        return _list()
    except CameraError:
        raise
    except Exception as exc:                                   # noqa: BLE001 - reported with the reason
        raise CameraError(f"the camera list could not be read: {type(exc).__name__}: {exc}") from exc


def open_camera(index: int):
    return _Camera(index)


def picture_spread(frame: dict) -> int:
    """5th-95th percentile spread of a frame's gray levels (0 = a flat picture)."""
    from hardware.connectors import pixel_formats
    gray = pixel_formats.to_gray(frame)[3]
    if len(gray) != frame.get("width", 0) * frame.get("height", 0):
        gray = gray[::2]                                    # 16-bit: high bytes are enough here
    ranked = sorted(gray[::max(1, len(gray) // 4096)])
    return ranked[(95 * len(ranked)) // 100] - ranked[(5 * len(ranked)) // 100] if ranked else 0


def _warm_up(camera) -> None:
    """Skip the dark frames webcams send while exposure settles."""
    deadline = time.monotonic() + WARMUP_SECONDS
    while time.monotonic() < deadline:
        try:
            if picture_spread(camera.read_frame()) >= WARMUP_SPREAD:
                return
        except Exception:                                   # noqa: BLE001 - the real read reports it
            return


def hold(index: int):
    """The open camera ``index``, opened (and warmed up) on first use and kept until release()."""
    with _lock:
        if index not in _held:
            camera = open_camera(index)
            _warm_up(camera)
            _held[index] = camera
        return _held[index]


def held() -> list:
    with _lock:
        return sorted(_held)


class CameraFrameSource(FrameSource):
    """Reads a held camera directly, inside this process; close() leaves it held."""

    def __init__(self, index: int):
        self.index = index
        self._camera = None

    def describe(self) -> dict:
        info = {"source": source_for(self.index)}
        camera = self._camera
        for key in ("name", "pixel_format", "width", "height", "fps", "modes"):
            if camera is not None and getattr(camera, key, None) is not None:
                info[key] = getattr(camera, key)
        return info

    def open(self) -> None:
        self._camera = hold(self.index)

    def read_frame(self) -> dict:
        if self._camera is None:
            raise CameraError("the camera connector is not open.")
        return self._camera.read_frame()

    def close(self) -> None:
        self._camera = None


def serve(index: int, network: bool = False):
    """Share camera ``index`` with other programs as a Brisart Stream (explicit only)."""
    from hardware.connectors.stream_bridge import StreamBridge
    camera = hold(index)
    with _lock:
        if index not in _bridges:
            _bridges[index] = StreamBridge(camera.name[:80], "frame", camera.read_frame,
                                           host="0.0.0.0" if network else "127.0.0.1", network=network,
                                           vendor="Built-in camera", serial=source_for(index)).start()
        return _bridges[index]


def served() -> dict:
    with _lock:
        return dict(_bridges)


def release(index: int) -> None:
    with _lock:
        bridge, camera = _bridges.pop(index, None), _held.pop(index, None)
    if bridge is not None:
        bridge.stop()
    if camera is not None:
        camera.close()


def release_all() -> None:
    for index in held():
        release(index)
