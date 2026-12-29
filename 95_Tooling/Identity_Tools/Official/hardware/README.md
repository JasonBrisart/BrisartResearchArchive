# Hardware Integration

How Identity Tools receives data from cameras, scanners, card readers and
sensors. None of it is needed for ordinary Vault, Biometrics or Packages
work with files.

## Where Identity Tools stops and the lab begins

Identity Tools does not talk to vendor hardware directly. It defines four
small connector contracts in `connectors/contracts.py`, and a lab writes a
connector -- usually a few dozen lines around its device's SDK -- that
returns plain data:

| Contract | Returns | Used by |
| --- | --- | --- |
| `FrameSource.read_frame()` | width, height, 8- or 16-bit samples, spectrum, timestamp | `capture` |
| `LineSource.read_line()` | one scan line as bytes | `scan`, `badge link`, `verify --badge-*` |
| `CardSource.read_card()` | UID, technology, data | `read-card`, badges |
| `SampleSource.read_recording()` | modality, column names, numeric rows | `record` |

Everything after that line is Identity Tools: size, range, timestamp and
repeat checks, optional HMAC tags, decoding, quality checks and matching.
`connector-check` runs the conformance checks against a lab's connector
before it is used for real. Pass a connector with
`--connector path/to/my_connector.py:ClassName --connector-arg key=value`.

A connector file is ordinary Python run inside the Identity Tools process;
load only connectors you trust.

## Connectors that ship with Identity Tools

| Name | What it is |
| --- | --- |
| `keyboard` | USB barcode/QR scanners in keyboard mode (the factory default for most); `--port stdin` |
| `serial` | Virtual-COM or RS-232 scanners: `COM3` on Windows, `/dev/ttyACM0` or `/dev/ttyUSB0` elsewhere; `--port COM3` (optional, `connectors/optional/serial_port.py`) |
| `ffmpeg` | Webcams, capture cards, UVC infrared cameras, RTSP/HTTP/RTMP cameras and video files through FFmpeg, installed separately; `--camera NAME` (optional, `connectors/optional/ffmpeg_camera.py`) |
| `synthetic-camera`, `synthetic-scanner`, `synthetic-card`, `synthetic-recorder` | Fakes for trying every command and for testing a lab's setup; not hardware |

FFmpeg is optional: it is a quick bridge to many cameras and video formats,
and nothing in enrolment or verification calls it. Photos from phones and
cameras (baseline and progressive JPEG, PNG, BMP, Netpbm) are read in pure
Python; `import-image` falls back to FFmpeg only for other formats.
Devices whose own software saves image files can also be used through a
watched folder (`capture OUT --from-folder DIR`, `cameras/folder_watch.py`).

Barcode support reads what a scanner sends; Identity Tools does not decode
barcodes from photos or camera frames.

Development testing used the synthetic connectors, FFmpeg's test pattern,
generated video and image files, and a Linux pseudo-terminal standing in for
a serial scanner. No physical scanner, camera or card reader was connected
(KI-036); test with your own devices before relying on them.

## Architecture

```text
hardware/
├── connectors/
│   ├── contracts.py            # the four contracts, boundary checks, HMAC tags
│   ├── loader.py               # builds a connector from a name or a lab file
│   ├── reference.py            # keyboard source and synthetic fakes
│   ├── conformance.py          # connector-check
│   └── optional/
│       ├── ffmpeg_camera.py    # FFmpeg FrameSource
│       └── serial_port.py      # serial LineSource
├── barcode/
│   └── barcode_scanner.py      # decode_scan: AIM identifier, GS1 check digits
├── infrared/
│   └── infrared_scanner.py     # IR frame checks on any FrameSource
├── cameras/
│   ├── folder_watch.py         # devices that save images to a folder
│   ├── onvif_camera.py
│   └── placeholder_camera.py
├── card_readers/
│   ├── pcsc_reader.py
│   └── placeholder_reader.py
├── biometric/
│   ├── fingerprint_scanner.py
│   └── placeholder_biometric.py
├── base/
│   ├── device_base.py, camera_base.py, biometric_base.py, reader_base.py
│   └── pcsc_binding.py, onvif_transport.py, biometric_binding.py
├── drivers/
│   └── placeholder_driver.py
├── tests/
│   ├── test_connectors.py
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

`hardware/tests/test_connectors.py`, `test_scanners.py` and
`test_cameras.py` cover the connector contracts, loader and conformance kit,
and the barcode, serial, infrared, FFmpeg and folder paths with synthetic
sources, a pseudo-terminal and FFmpeg's test pattern (FFmpeg tests are
skipped when it is not installed).

The connectors, ONVIF, PC/SC, fingerprint-scanner and all camera/scanner paths have not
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
