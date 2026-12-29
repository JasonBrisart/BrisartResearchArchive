"""
File: hardware/infrared/infrared_scanner.py

Purpose
-------
Infrared capture on top of any FrameSource connector: the near-infrared
cameras used for iris, finger-vein and palm-vein capture, and thermal
cameras. The connector stops at raw frames; this file adds the checks that
catch a broken or spoofed infrared capture before it reaches a matcher, and
returns the forms the biometrics code reads: an 8-bit grayscale pixels dict,
the full 16-bit samples when the camera has them, a PGM file, or a BRVID002
clip marked near-infrared or thermal.

On top of the boundary checks every frame gets (size, blank sensor, rising
timestamps, no repeated frame; hardware/connectors/contracts.py), an
infrared frame must have an infrared spectrum, must not be mostly saturated,
and with ``require_illuminator`` must report that the camera's own IR light
was on. A vein or iris image taken without it is usually an ordinary
photograph held up to the lens.

Public interface:
- class InfraredCaptureError(HardwareError) -- A frame failed a check.
- class InfraredScanner(CameraBase) -- InfraredScanner(source,
  require_illuminator=False, tag_key=None); methods name, connect,
  disconnect, health_check, capture_image, capture_clip, save_image, save_clip.
- check_infrared(frame, require_illuminator=False) -- The infrared checks on
  one frame that already passed contracts.check_frame().

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts, hardware.base.camera_base,
hardware.exceptions, biometrics.codecs.pgm, video.
Standard library: none.
Imported by: no module imports it directly; labs use it from their own scripts.
Covered by tests: hardware/tests/test_scanners.py.

Settings / parameters
---------------------
- MAX_SATURATED = 0.25 -- Largest share of pixels at the sensor's maximum
  value (255 for 8-bit frames, 65535 for 16-bit).
- INFRARED = ("near_infrared", "thermal_infrared").

Edge cases
----------
- A frame from a visible or depth camera is refused.
- capture_clip() needs 2 to 10,000 frames and refuses a change of size,
  depth or spectrum mid-clip.
- Errors raised by the connector are wrapped in InfraredCaptureError.

Known limitations
-----------------
- The illuminator check trusts what the connector reports; the http-camera
  connector cannot report it, so require_illuminator refuses its frames.
- 16-bit frames are stretched to 8 bits for matching; ``samples16`` keeps the
  full values.

Examples
--------
::

    from hardware.connectors.loader import load
    scanner = InfraredScanner(load("http-camera", {"url": "http://10.0.0.30/ir.jpg",
                                                   "spectrum": "near_infrared"}))
    scanner.connect()
    scanner.save_image("vein.pgm", scanner.capture_image())
"""

from biometrics.codecs import pgm, video
from hardware.base.camera_base import CameraBase
from hardware.connectors.contracts import BoundaryGuard, FrameSource, eight_bit
from hardware.exceptions import DeviceConnectionError, HardwareError

MAX_SATURATED = 0.25
INFRARED = ("near_infrared", "thermal_infrared")


class InfraredCaptureError(HardwareError):
    """Raised when an infrared frame fails a check."""


def check_infrared(frame: dict, require_illuminator: bool = False) -> dict:
    if frame["spectrum"] not in INFRARED:
        raise InfraredCaptureError(f"the connector delivered a {frame['spectrum']} frame, not infrared.")
    if require_illuminator and frame.get("illuminator_on") is not True:
        raise InfraredCaptureError("the camera's IR illuminator was not on for this frame; "
                                   "an image taken without it may be a photograph held to the lens.")
    pixels = eight_bit(frame)
    if frame["bit_depth"] == 8:
        saturated = pixels.count(255)
    else:   # the stretch to 8 bits puts 1% at 255 by design, so count the sensor's own maximum
        s = frame["samples"]
        saturated = sum(1 for i in range(0, len(s), 2) if s[i] == 0xFF and s[i + 1] == 0xFF)
    if saturated / (frame["width"] * frame["height"]) > MAX_SATURATED:
        raise InfraredCaptureError("too much of the frame is saturated; reduce IR exposure.")
    image = {"width": frame["width"], "height": frame["height"], "pixels": pixels,
             "bit_depth": frame["bit_depth"], "spectrum": frame["spectrum"],
             "illuminator_on": frame.get("illuminator_on")}
    if frame["bit_depth"] == 16:
        image["samples16"] = frame["samples"]
    return image


class InfraredScanner(CameraBase):
    """An infrared camera behind a FrameSource connector."""

    def __init__(self, source, require_illuminator: bool = False, tag_key: bytes = None,
                 display_name: str = "Infrared scanner"):
        if not isinstance(source, FrameSource):
            raise TypeError("InfraredScanner needs a FrameSource connector "
                            f"(hardware/connectors/contracts.py); got {type(source).__name__}.")
        self._source = source
        self._require_illuminator = require_illuminator
        self._tag_key = tag_key
        self._name = display_name
        self._guard = None

    @property
    def name(self) -> str:
        return self._name

    def connect(self) -> bool:
        try:
            self._source.open()
        except Exception as exc:
            raise DeviceConnectionError(f"{self._name}: {exc}") from exc
        self._guard = BoundaryGuard("frame", self._tag_key)
        return True

    def disconnect(self) -> None:
        if self._guard is not None:
            self._guard = None
            try:
                self._source.close()
            except Exception:
                pass

    def health_check(self) -> bool:
        return self._guard is not None

    def _frame(self) -> dict:
        if self._guard is None:
            raise DeviceConnectionError(f"{self._name} is not connected; call connect() first.")
        try:
            frame = self._guard.accept(self._source.read_frame())
        except HardwareError as exc:
            raise InfraredCaptureError(f"{self._name}: {exc}") from exc
        except Exception as exc:
            raise InfraredCaptureError(f"{self._name}: {type(exc).__name__}: {exc}") from exc
        return check_infrared(frame, self._require_illuminator)

    def capture_image(self) -> dict:
        return self._frame()

    def capture_clip(self, frame_count: int, frame_rate=10) -> dict:
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or not 2 <= frame_count <= 10000:
            raise ValueError("frame_count must be from 2 to 10,000.")
        frames = [self._frame() for _ in range(frame_count)]
        first = frames[0]
        shape = lambda f: (f["width"], f["height"], f["bit_depth"], f["spectrum"])
        if any(shape(f) != shape(first) for f in frames):
            raise InfraredCaptureError("frames in one clip changed size, depth or spectrum.")
        return {"width": first["width"], "height": first["height"], "frame_rate": frame_rate,
                "bit_depth": first["bit_depth"], "spectrum": first["spectrum"], "frames": frames}

    @staticmethod
    def save_image(path, image: dict) -> None:
        """Write a capture as a binary 8-bit PGM."""
        pgm.write_pgm(path, image["width"], image["height"], image["pixels"])

    @staticmethod
    def save_clip(path, clip: dict) -> None:
        """Write a clip as BRVID002, keeping 16-bit samples and the spectrum."""
        depth = clip["bit_depth"]
        frames = [f["samples16"] if depth == 16 else f["pixels"] for f in clip["frames"]]
        video.write_video(path, clip["width"], clip["height"], clip["frame_rate"], frames,
                          version=2, spectrum=clip["spectrum"], bit_depth=depth)
