"""
File: hardware/infrared/infrared_scanner.py

Purpose
-------
A CameraBase implementation for infrared scanners: the near-infrared cameras
used for iris, finger-vein and palm-vein capture, and thermal cameras. It
takes raw frames from a caller-supplied InfraredBinding, checks each one,
and returns it in the forms the biometrics code reads: an 8-bit grayscale
pixels dict (for iris, vein and periocular extraction), the full 16-bit
samples when the camera has them, a PGM file, or a BRVID002 clip marked as
near-infrared or thermal.

The checks are the ones that catch a broken or spoofed IR capture before it
reaches a matcher: the frame must have the size and bit depth the binding
reports; it must not be blank, nearly all one value, or mostly saturated;
and, when the camera reports its illuminator state, a capture can require
the IR light to have been on (``require_illuminator``). A vein or iris image
taken without the camera's own IR light is usually an ordinary photograph
held up to the lens.

Public interface:
- class InfraredCaptureError(HardwareError) -- Raised when a frame fails a
  check.
- class InfraredScanner(CameraBase) -- Public methods: name, connect,
  disconnect, health_check, capture_image, capture_clip, save_image.
- check_frame(frame, require_illuminator=False) -- The checks on one raw
  frame; returns the 8-bit pixels dict.

Communication / relationships
-----------------------------
Depends on (project modules):
- hardware.base.camera_base, infrared_binding (hardware/base/)
- hardware.exceptions (hardware/exceptions.py)
- biometrics.codecs.pgm, video (writing PGM and BRVID002)
Standard library: none.
Imported by: no other module in this tree imports it directly.
Covered by tests: hardware/tests/test_scanners.py.

Settings / parameters
---------------------
- InfraredScanner(binding, spectrum="near_infrared", require_illuminator=False)
  -- ``spectrum`` is "near_infrared" or "thermal_infrared" and is written
  into BRVID002 clips.
- MIN_SPREAD = 8 -- Smallest difference (on the 8-bit scale) between the 5th
  and 95th percentile; less is a blank or covered sensor.
- MAX_SATURATED = 0.25 -- Largest share of pixels at the maximum value.
- MAX_SIDE = 8192.

Edge cases
----------
- A frame whose sample count does not match width x height x bytes per
  sample, an unknown bit depth, or a size outside 1 to MAX_SIDE raises
  InfraredCaptureError.
- capture_clip() needs at least 2 frames and keeps the first frame's size;
  a frame of another size raises.
- Errors raised by the binding are wrapped in InfraredCaptureError.

Known limitations
-----------------
- The one binding that ships, ffmpeg_camera.FfmpegInfraredBinding, reaches
  UVC infrared cameras only and cannot report the illuminator state.
- The illuminator check trusts what the binding reports.
- 16-bit frames are reduced to their high byte for matching, which discards
  fine thermal detail; ``samples16`` keeps the full values.

Examples
--------
::

    scanner = InfraredScanner(my_binding, require_illuminator=True)
    scanner.connect()
    image = scanner.capture_image()          # {"width", "height", "pixels", ...}
    scanner.save_image("vein.pgm", image)
"""

from biometrics.codecs import pgm, video
from hardware.base.camera_base import CameraBase
from hardware.base.infrared_binding import InfraredBinding, InfraredBindingError
from hardware.exceptions import DeviceConnectionError, HardwareError

MIN_SPREAD = 8
MAX_SATURATED = 0.25
MAX_SIDE = 8192
SPECTRA = ("near_infrared", "thermal_infrared")


class InfraredCaptureError(HardwareError):
    """Raised when an infrared frame fails a check."""


def check_frame(frame: dict, require_illuminator: bool = False) -> dict:
    """Validate one raw frame from a binding; return the 8-bit pixels dict."""
    if not isinstance(frame, dict):
        raise InfraredCaptureError("the binding returned something other than a frame dict.")
    width, height, depth = frame.get("width"), frame.get("height"), frame.get("bit_depth")
    samples = frame.get("samples")
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= MAX_SIDE:
            raise InfraredCaptureError(f"{name} must be a whole number from 1 to {MAX_SIDE}.")
    if depth not in (8, 16):
        raise InfraredCaptureError("bit_depth must be 8 or 16.")
    if not isinstance(samples, (bytes, bytearray)) or len(samples) != width * height * depth // 8:
        raise InfraredCaptureError("frame samples do not match width x height x bit depth.")
    if require_illuminator and frame.get("illuminator_on") is not True:
        raise InfraredCaptureError("the camera's IR illuminator was not on for this frame; "
                                   "an image taken without it may be a photograph held to the lens.")
    pixels = bytes(samples) if depth == 8 else bytes(samples[0::2])
    ranked = sorted(pixels)
    n = len(ranked)
    spread = ranked[min(n - 1, (95 * n) // 100)] - ranked[(5 * n) // 100]
    if spread < MIN_SPREAD:
        raise InfraredCaptureError("the frame is nearly uniform: the sensor is covered, blank or out of range.")
    if sum(1 for v in pixels if v == 255) / n > MAX_SATURATED:
        raise InfraredCaptureError("too much of the frame is saturated; reduce IR exposure.")
    image = {"width": width, "height": height, "pixels": pixels, "bit_depth": depth,
             "illuminator_on": frame.get("illuminator_on")}
    if depth == 16:
        image["samples16"] = bytes(samples)
    return image


class InfraredScanner(CameraBase):
    """An infrared camera over a caller-supplied InfraredBinding."""

    def __init__(self, binding, spectrum: str = "near_infrared", require_illuminator: bool = False,
                 display_name: str = "Infrared scanner"):
        if not isinstance(binding, InfraredBinding):
            raise TypeError("InfraredScanner requires a hardware.base.infrared_binding."
                            f"InfraredBinding instance; got {type(binding).__name__}.")
        if spectrum not in SPECTRA:
            raise ValueError(f"spectrum must be one of {SPECTRA}.")
        self._binding = binding
        self.spectrum = spectrum
        self._require_illuminator = require_illuminator
        self._name = display_name
        self._connected = False

    @property
    def name(self) -> str:
        return self._name

    def connect(self) -> bool:
        try:
            self._binding.open()
        except InfraredBindingError as exc:
            raise DeviceConnectionError(f"{self._name}: {exc}") from exc
        self._connected = True
        return True

    def disconnect(self) -> None:
        if self._connected:
            self._connected = False
            try:
                self._binding.close()
            except InfraredBindingError:
                pass

    def health_check(self) -> bool:
        return self._connected

    def _frame(self) -> dict:
        if not self._connected:
            raise DeviceConnectionError(f"{self._name} is not connected; call connect() first.")
        try:
            raw = self._binding.read_frame()
        except InfraredBindingError as exc:
            raise InfraredCaptureError(f"{self._name}: {exc}") from exc
        return check_frame(raw, self._require_illuminator)

    def capture_image(self) -> dict:
        image = self._frame()
        image["spectrum"] = self.spectrum
        return image

    def capture_clip(self, frame_count: int, frame_rate=10) -> dict:
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or not 2 <= frame_count <= 10000:
            raise ValueError("frame_count must be from 2 to 10,000.")
        frames = [self._frame() for _ in range(frame_count)]
        first = frames[0]
        if any((f["width"], f["height"], f["bit_depth"]) != (first["width"], first["height"], first["bit_depth"])
               for f in frames):
            raise InfraredCaptureError("frames in one clip changed size or bit depth.")
        return {"width": first["width"], "height": first["height"], "frame_rate": frame_rate,
                "bit_depth": first["bit_depth"], "spectrum": self.spectrum, "frames": frames}

    @staticmethod
    def save_image(path, image: dict) -> None:
        """Write an 8-bit capture as a binary PGM."""
        pgm.write_pgm(path, image["width"], image["height"], image["pixels"])

    @staticmethod
    def save_clip(path, clip: dict) -> None:
        """Write a clip as BRVID002, keeping 16-bit samples and the spectrum."""
        depth = clip["bit_depth"]
        frames = [f["samples16"] if depth == 16 else f["pixels"] for f in clip["frames"]]
        video.write_video(path, clip["width"], clip["height"], clip["frame_rate"], frames,
                          version=2, spectrum=clip["spectrum"], bit_depth=depth)
