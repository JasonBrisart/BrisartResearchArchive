"""
File: hardware/connectors/optional/ffmpeg_camera.py

Purpose
-------
An OPTIONAL connector. Identity Tools itself stops at the FrameSource
contract (hardware/connectors/contracts.py); this file is one ready-made way
across that line, for labs that would rather not write their own camera
connector. It runs an FFmpeg program the lab installs; FFmpeg is not part of
Identity Tools and nothing else depends on it. FFmpeg already speaks to
nearly every camera an operating system exposes, so this one file covers:

- USB and built-in webcams, capture cards and UVC infrared cameras
  (DirectShow on Windows, Video4Linux2 on Linux, AVFoundation on macOS);
- IP and CCTV cameras over RTSP, HTTP/MJPEG or RTMP URLs;
- video files from phones, dashcams, bodycams and DSLRs (MP4, MOV, AVI,
  MKV, ...) and still formats the built-in readers do not handle (progressive
  JPEG, TIFF, WebP, HEIC where FFmpeg was built with it).

FFmpeg is run as a separate program with an argument list (never a shell)
and asked for 8-bit grayscale PGM frames on its output, which this file
splits and validates. Nothing is imported from FFmpeg and nothing is
installed: if FFmpeg is absent, every function says so and the rest of
Identity Tools works as before.

Public interface:
- class CameraCaptureError(HardwareError) -- FFmpeg missing, failed, timed
  out or produced unusable frames.
- find_ffmpeg() -- Path to FFmpeg (IDENTITY_TOOLS_FFMPEG, then PATH) or None.
- input_args(source) -- FFmpeg input arguments for a source string.
- list_cameras() -- Camera names/devices this machine exposes to FFmpeg.
- grab_frames(source, count, skip=0, fps=None, max_side=1024, timeout=60)
  -- list of ``{"width", "height", "pixels"}``.
- capture_still(source, skip=10, max_side=1024) -- One frame, after letting
  auto-exposure settle.
- capture_clip(source, seconds, fps=10, max_side=640) -- ``{"width",
  "height", "frame_rate", "frames"}``; a fractional fps comes back as a
  (numerator, denominator) pair, as BRVID002 stores it.
- class FfmpegStream -- A persistent FFmpeg process delivering frames one by
  one (open, read_frame, close).
- class FfmpegFrameSource(FrameSource) -- The connector: ``--connector ffmpeg
  --connector-arg source=...``, or ``capture --camera ...`` for short.

Source strings:
- ``test`` -- FFmpeg's built-in test pattern; checks the setup with no camera.
- ``rtsp://...``, ``rtsps://``, ``http(s)://...``, ``rtmp://...`` -- network camera.
- an existing file path -- a video or image file.
- ``/dev/videoN`` -- a Linux V4L2 device.
- anything else -- a device name as list_cameras() prints it (Windows
  DirectShow name, or macOS AVFoundation name or index).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts, hardware.exceptions,
biometrics.codecs.video (frame-rate form).
Standard library: os, re, shutil, subprocess, sys, time, pathlib.
Imported by: hardware/connectors/loader.py (built-in name ``ffmpeg``);
biometrics/app.py (devices, import-image fallback, import-video).
Covered by tests: hardware/tests/test_cameras.py and test_connectors.py (use
the ``test`` source
when FFmpeg is installed, and fake output otherwise).

Settings / parameters
---------------------
- MAX_FRAMES = 3000 -- Most frames one call returns.
- MAX_SIDE_LIMIT = 4096 -- Largest allowed ``max_side``.
- IDENTITY_TOOLS_FFMPEG (environment) -- Full path to FFmpeg when it is not on PATH.

Edge cases
----------
- A source starting with ``-`` is refused, so it cannot be read as an FFmpeg option.
- Frames are scaled down (never up) so the longer side is at most ``max_side``.
- A truncated or malformed frame on FFmpeg's output, a frame of a different
  size mid-clip, or more output than requested raises CameraCaptureError.
- A camera that never delivers a frame is stopped after ``timeout`` seconds.

Known limitations
-----------------
- Needs FFmpeg installed separately (ffmpeg.org; on Windows, a static build
  on PATH or IDENTITY_TOOLS_FFMPEG).
- Windows Hello infrared cameras are usually not exposed through DirectShow
  and cannot be reached this way; UVC infrared cameras that appear as normal
  webcams can.
- list_cameras() parses FFmpeg's human-readable device listing, which can
  change between FFmpeg versions.
- Development testing used FFmpeg's ``test`` source and generated video
  and image files; no physical webcam, IP camera or infrared camera.

Examples
--------
::

    from hardware.connectors.optional import ffmpeg_camera
    print(ffmpeg_camera.list_cameras())
    still = ffmpeg_camera.capture_still("Integrated Camera")
    clip = ffmpeg_camera.capture_clip("rtsp://192.168.1.20/stream1", seconds=4)
"""

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from biometrics.codecs import video
from hardware.connectors.contracts import FrameSource
from hardware.exceptions import HardwareError

MAX_FRAMES = 3000
MAX_SIDE_LIMIT = 4096
NETWORK_PREFIXES = ("rtsp://", "rtsps://", "http://", "https://", "rtmp://", "rtmps://")


class CameraCaptureError(HardwareError):
    """Raised when FFmpeg is missing or a capture fails."""


def find_ffmpeg():
    """Path to the FFmpeg program, or None when it is not installed."""
    configured = os.environ.get("IDENTITY_TOOLS_FFMPEG")
    if configured:
        return configured if Path(configured).is_file() else None
    return shutil.which("ffmpeg")


def _require_ffmpeg() -> str:
    path = find_ffmpeg()
    if not path:
        raise CameraCaptureError(
            "FFmpeg was not found. Install it from ffmpeg.org and put it on PATH, or set "
            "IDENTITY_TOOLS_FFMPEG to the full path of ffmpeg(.exe).")
    return path


def input_args(source: str) -> list:
    """FFmpeg input arguments for ``source`` (see the module header for forms)."""
    if not isinstance(source, str) or not source.strip():
        raise CameraCaptureError("camera source must be a non-empty string.")
    source = source.strip()
    if source.startswith("-"):
        raise CameraCaptureError("camera source may not start with '-'.")
    if source == "test":
        return ["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=10"]
    lowered = source.lower()
    if lowered.startswith(NETWORK_PREFIXES):
        extra = ["-rtsp_transport", "tcp"] if lowered.startswith(("rtsp://", "rtsps://")) else []
        return extra + ["-i", source]
    if source.startswith("/dev/video"):
        return ["-f", "v4l2", "-i", source]
    if Path(source).is_file():
        return ["-i", source]
    if sys.platform.startswith("win"):
        return ["-f", "dshow", "-i", f"video={source}"]
    if sys.platform == "darwin":
        return ["-f", "avfoundation", "-i", f"{source}:none"]
    raise CameraCaptureError(f"{source!r} is not a file, URL or /dev/video device.")


def list_cameras() -> list:
    """Names (Windows/macOS) or device paths (Linux) of cameras FFmpeg can open."""
    if sys.platform.startswith("linux"):
        return sorted(str(p) for p in Path("/dev").glob("video*"))
    ffmpeg = _require_ffmpeg()
    if sys.platform.startswith("win"):
        cmd = [ffmpeg, "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"]
        pattern = re.compile(r'"([^"]+)"\s*\(video\)')
    elif sys.platform == "darwin":
        cmd = [ffmpeg, "-hide_banner", "-f", "avfoundation", "-list_devices", "true", "-i", ""]
        pattern = re.compile(r"\]\s*\[(\d+)\]\s*(.+)$")
    else:
        return []
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CameraCaptureError(f"could not run FFmpeg to list cameras: {exc}") from exc
    text = result.stderr.decode("utf-8", "replace")
    names = []
    in_video = True
    for line in text.splitlines():
        if sys.platform == "darwin":
            if "audio devices" in line.lower():
                in_video = False
            match = pattern.search(line)
            if match and in_video:
                names.append(match.group(2).strip())
        else:
            match = pattern.search(line)
            if match:
                names.append(match.group(1))
    return names


def _scale_filter(max_side) -> list:
    if max_side is None:
        return []
    if isinstance(max_side, bool) or not isinstance(max_side, int) or not 16 <= max_side <= MAX_SIDE_LIMIT:
        raise CameraCaptureError(f"max_side must be a whole number from 16 to {MAX_SIDE_LIMIT}.")
    m = max_side
    return [f"scale='if(gte(iw,ih),min(iw,{m}),-2)':'if(gte(iw,ih),-2,min(ih,{m}))'"]


def _command(source, frames, fps=None, max_side=1024, realtime_limit=None) -> list:
    filters = []
    if fps is not None:
        if isinstance(fps, bool) or not isinstance(fps, (int, float)) or not 0 < fps <= 120:
            raise CameraCaptureError("fps must be above 0 and at most 120.")
        filters.append(f"fps={fps}")
    filters += _scale_filter(max_side)
    cmd = [_require_ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostdin"]
    cmd += input_args(source)
    if frames is not None:
        cmd += ["-frames:v", str(frames)]
    if realtime_limit is not None:
        cmd += ["-t", str(realtime_limit)]
    if filters:
        cmd += ["-vf", ",".join(filters)]
    cmd += ["-an", "-pix_fmt", "gray", "-f", "image2pipe", "-c:v", "pgm", "-"]
    return cmd


def _read_header(read):
    """Read one 'P5 W H 255' header via ``read(n)``; returns (w, h) or None at a clean end."""
    tokens = []
    current = b""
    while len(tokens) < 4:
        ch = read(1)
        if not ch:
            if not tokens and not current:
                return None
            raise CameraCaptureError("FFmpeg output ended inside a frame header.")
        if ch.isspace():
            if current:
                tokens.append(current)
                current = b""
        else:
            current += ch
            if len(current) > 16:
                raise CameraCaptureError("FFmpeg output has a malformed frame header.")
    magic, width, height, maxval = tokens
    if magic != b"P5" or maxval != b"255" or not width.isdigit() or not height.isdigit():
        raise CameraCaptureError("FFmpeg output is not 8-bit grayscale PGM frames.")
    width, height = int(width), int(height)
    if not (1 <= width <= MAX_SIDE_LIMIT * 4 and 1 <= height <= MAX_SIDE_LIMIT * 4):
        raise CameraCaptureError("FFmpeg produced a frame of an impossible size.")
    return width, height


def split_pgm_stream(data: bytes, limit: int = MAX_FRAMES) -> list:
    """Split concatenated binary PGM frames (FFmpeg's image2pipe output)."""
    pos = [0]

    def read(n):
        chunk = data[pos[0]:pos[0] + n]
        pos[0] += len(chunk)
        return chunk

    frames = []
    while True:
        header = _read_header(read)
        if header is None:
            return frames
        width, height = header
        pixels = read(width * height)
        if len(pixels) != width * height:
            raise CameraCaptureError("FFmpeg output ended inside a frame.")
        frames.append({"width": width, "height": height, "pixels": pixels})
        if len(frames) > limit:
            raise CameraCaptureError("FFmpeg produced more frames than requested.")


def _run(cmd, limit, timeout) -> list:
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise CameraCaptureError(f"the camera delivered no usable frames within {timeout} s.") from exc
    except OSError as exc:
        raise CameraCaptureError(f"could not run FFmpeg: {exc}") from exc
    frames = split_pgm_stream(result.stdout, limit)
    if not frames:
        detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
        raise CameraCaptureError("FFmpeg returned no frames" + (f": {detail[-1]}" if detail else "."))
    return frames


def grab_frames(source, count: int, skip: int = 0, fps=None, max_side=1024, timeout: float = 60) -> list:
    """``count`` frames from ``source`` after discarding ``skip`` frames."""
    for name, value in (("count", count), ("skip", skip)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise CameraCaptureError(f"{name} must be a whole number of at least 0.")
    if not 1 <= count <= MAX_FRAMES or skip + count > MAX_FRAMES:
        raise CameraCaptureError(f"count plus skip must be from 1 to {MAX_FRAMES}.")
    frames = _run(_command(source, skip + count, fps, max_side), skip + count, timeout)
    frames = frames[skip:] if len(frames) > skip else frames[-1:]
    first = frames[0]
    if any((f["width"], f["height"]) != (first["width"], first["height"]) for f in frames):
        raise CameraCaptureError("the camera changed frame size during the capture.")
    return frames


def capture_still(source, skip: int = 10, max_side=1024, timeout: float = 60) -> dict:
    """One frame, taken after ``skip`` frames so auto-exposure and focus can settle.

    For a still image file the single frame is returned whatever ``skip`` is.
    """
    return grab_frames(source, 1, skip=skip, max_side=max_side, timeout=timeout)[-1]


def capture_clip(source, seconds: float, fps=10, max_side=640, timeout: float = None) -> dict:
    """A clip of ``seconds`` at ``fps`` frames per second, ready for BRVID002."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not 0 < seconds <= 300:
        raise CameraCaptureError("seconds must be above 0 and at most 300.")
    count = max(2, int(round(seconds * fps)))
    frames = grab_frames(source, min(count, MAX_FRAMES), fps=fps, max_side=max_side,
                         timeout=timeout or seconds + 60)
    if len(frames) < 2:
        raise CameraCaptureError("the source gave fewer than two frames; a clip needs at least two.")
    return {"width": frames[0]["width"], "height": frames[0]["height"], "frame_rate": video.rate_from_fps(fps),
            "frames": [f["pixels"] for f in frames]}


class FfmpegStream:
    """A running FFmpeg process that delivers frames one at a time."""

    def __init__(self, source, fps=10, max_side=1024):
        self._cmd = _command(source, None, fps, max_side)
        self._process = None

    def open(self) -> None:
        try:
            self._process = subprocess.Popen(self._cmd, stdout=subprocess.PIPE,
                                             stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        except OSError as exc:
            raise CameraCaptureError(f"could not start FFmpeg: {exc}") from exc

    def read_frame(self) -> dict:
        if self._process is None:
            raise CameraCaptureError("the stream is not open.")
        read = self._process.stdout.read
        header = _read_header(read)
        if header is None:
            raise CameraCaptureError("the camera stopped delivering frames.")
        width, height = header
        pixels = read(width * height)
        if len(pixels) != width * height:
            raise CameraCaptureError("the camera stopped in the middle of a frame.")
        return {"width": width, "height": height, "pixels": pixels}

    def close(self) -> None:
        if self._process is not None:
            self._process.kill()
            self._process.wait(timeout=10)
            self._process.stdout.close()
            self._process = None


class FfmpegFrameSource(FrameSource):
    """Optional FrameSource connector: any camera, URL or file FFmpeg can open.

    Arguments: ``source`` (as for input_args), ``fps`` (10), ``max_side``
    (1024), ``spectrum`` ("visible"; say "near_infrared" or
    "thermal_infrared" for such cameras, since FFmpeg cannot tell).
    Frames are 8-bit; ``illuminator_on`` is not reported. Timestamps are
    taken when each frame arrives.
    """

    def __init__(self, source="test", fps=10, max_side=1024, spectrum="visible"):
        if spectrum not in ("visible", "near_infrared", "thermal_infrared"):
            raise CameraCaptureError("spectrum must be visible, near_infrared or thermal_infrared.")
        self._source = str(source)
        self._spectrum = spectrum
        self._stream = FfmpegStream(self._source, fps, max_side)
        self._open = False

    def open(self) -> None:
        self._stream.open()
        self._open = True

    def close(self) -> None:
        if self._open:
            self._stream.close()
            self._open = False

    def describe(self) -> dict:
        return {"connector": "ffmpeg", "source": self._source[:200], "ffmpeg": str(find_ffmpeg())[:200]}

    def read_frame(self) -> dict:
        if not self._open:
            raise CameraCaptureError("the FFmpeg connector is not open.")
        frame = self._stream.read_frame()
        return {"width": frame["width"], "height": frame["height"], "bit_depth": 8,
                "samples": frame["pixels"], "spectrum": self._spectrum,
                "timestamp_us": time.time_ns() // 1000}
