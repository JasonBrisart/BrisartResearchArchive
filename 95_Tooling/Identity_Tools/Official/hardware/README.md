# Hardware Integration

Optional device contracts and driver logic for the current application line.

The supplied hardware modules are not required for ordinary Vault,
Biometrics, or Packages workflows.

## What works with real devices today

| Device | How it connects | Command |
| --- | --- | --- |
| USB barcode/QR scanner in keyboard mode (the factory default for most) | Types the code and Enter; nothing to install | `scan`, `badge link ID --port stdin`, `verify --badge-port stdin` |
| USB virtual-COM or RS-232 barcode scanner | `COM3` on Windows, `/dev/ttyACM0` or `/dev/ttyUSB0` on Linux/macOS; `serial_port.py` | same, with `--port COM3` |
| Webcams, built-in cameras, capture cards, UVC infrared cameras | FFmpeg (installed separately); `ffmpeg_camera.py` | `devices`, `capture OUT --camera NAME` |
| IP / CCTV cameras | RTSP, HTTP/MJPEG or RTMP URL through FFmpeg | `capture OUT --camera rtsp://...` |
| Video files from phones, dashcams, bodycams, DSLRs | FFmpeg | `import-video IN OUT.brvid` |
| Phone and camera photos, scanner images | Built-in readers: baseline JPEG, PNG, BMP, Netpbm; other formats through FFmpeg | `import-image IN OUT.pgm`, or pass the file straight to `enroll`/`verify` |
| Fingerprint, vein, iris and document scanners whose own software saves files | Watched folder; `folder_watch.py` | `capture OUT --from-folder DIR` |

Development testing used FFmpeg's test pattern, generated video and image
files, and a Linux pseudo-terminal standing in for a serial scanner. No
physical scanner or camera was connected; test with your own devices before
relying on them.

Devices that need a vendor SDK or protocol library (PC/SC smart-card
readers, ONVIF camera control, fingerprint sensors with live capture APIs)
still need a caller-supplied binding, as described below.

## Architecture

```text
hardware/
├── base/
│   ├── device_base.py, camera_base.py, biometric_base.py, reader_base.py, scanner_base.py
│   ├── pcsc_binding.py, onvif_transport.py, biometric_binding.py, infrared_binding.py
├── barcode/
│   ├── barcode_scanner.py      # parses and checks scans
│   └── serial_port.py          # keyboard-wedge and serial connections
├── cameras/
│   ├── ffmpeg_camera.py        # webcams, IP cameras, video files via FFmpeg
│   ├── folder_watch.py         # devices that save images to a folder
│   ├── onvif_camera.py
│   └── placeholder_camera.py
├── infrared/
│   └── infrared_scanner.py     # IR frame checks; FfmpegInfraredBinding feeds it
├── card_readers/
│   ├── pcsc_reader.py
│   └── placeholder_reader.py
├── biometric/
│   ├── fingerprint_scanner.py
│   └── placeholder_biometric.py
├── drivers/
│   └── placeholder_driver.py
├── tests/
│   ├── test_scanners.py
│   └── test_cameras.py
├── exceptions.py
├── hardware_manager.py
└── registry.py
```

## Device interfaces

`DeviceBase` defines the common lifecycle:

- `name`
- `connect()`
- `disconnect()`
- `health_check()`

Modality-specific bases add:

- `CameraBase.capture_image()`
- `ReaderBase.read_card()`
- `BiometricBase.scan()`

Consult each concrete implementation for its return shape and exception
behavior. An abstract interface alone does not guarantee that every external
binding handles failures identically.

## Caller-supplied connectivity

| Driver | Required integration |
| --- | --- |
| `ONVIFCamera` | Caller-supplied `ONVIFTransport` |
| `PCSCReader` | Caller-supplied `PCSCBinding` |
| `FingerprintScanner` | Caller-supplied `BiometricBinding` |

The supplied driver code owns application-side protocol construction,
response parsing, selection, retries, and validation for its implemented
operations.

The supplied contracts do not implement the actual network, operating-system,
or vendor-SDK connection.

A deployment must provide and validate that connection.

This separation is an architectural choice. It should not be described as
proof that all possible devices require one particular operating-system
framework or that the supplied logic implements every feature of a protocol.

## Registry and manager

The registry maps names to classes.

`HardwareManager.create_device()` looks up a registered class and forwards
constructor arguments.

For example, after implementing a compatible binding:

```python
from hardware.card_readers.pcsc_reader import PCSCReader
from hardware.hardware_manager import HardwareManager
from hardware.registry import register

# my_binding must be an implemented PCSCBinding instance.
register("lab-reader", PCSCReader)

manager = HardwareManager()
reader = manager.create_device("lab-reader", binding=my_binding)
```

This is an integration example, not a complete runnable device connection.

A new driver must implement the appropriate base interface and be registered
before lookup through the manager.

## Placeholder devices

Placeholder implementations demonstrate interface shape.

They are not physical-device drivers, real captures, or evidence of hardware
compatibility.

`drivers/placeholder_driver.py` is different: it is an intentionally empty
module that reserves the `drivers/` folder for future low-level drivers. It
defines no classes or functions.

## Dependencies

The supplied driver logic uses standard-library Python.

A caller-supplied binding or transport can introduce operating-system
requirements, network access, SDKs, services, or third-party dependencies.
Those requirements belong to the deployment integration and must be documented
there.

## Validation status

`hardware/tests/test_scanners.py` and `hardware/tests/test_cameras.py` cover
the barcode, serial, infrared, FFmpeg and folder paths with fake sources, a
pseudo-terminal and FFmpeg's test pattern (FFmpeg tests are skipped when it
is not installed).

The ONVIF, PC/SC, fingerprint-scanner and all camera/scanner paths have not
been validated against physical devices as part of this repository's test suite.

Protocol and contract documentation describes intended behavior. It does not
establish protocol conformance or correctness against every device.

## Recommended validation

Before deployment:

- Test against controlled fake bindings and transports.
- Exercise malformed responses and connection failures.
- Verify retry and cleanup behavior.
- Validate the actual device, firmware, operating system, and supplied binding.
- Document capture formats and conversion into supported biometric inputs.
- Check authentication, transport protection, and access-control requirements.

Hardware connectivity does not validate biometric matching accuracy or BSR2's
cryptographic security.
