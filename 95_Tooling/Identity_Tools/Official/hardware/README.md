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
| `FrameSource.read_frame()` | width, height, 8- or 16-bit samples or the camera's own buffer with its `pixel_format`, spectrum, timestamp | `capture` |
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
| `frame-stream` | Any camera at all: the lab's own capture program, in any language, writes Brisart Frame Stream records (below) to a file, pipe, standard output or local socket; `--stream SOURCE` (`connectors/frame_stream.py`) |
| `http-camera` | Network, CCTV and document cameras and phone webcam apps that serve an `http://` snapshot or Motion-JPEG URL, with optional Basic sign-in; `--camera URL` (`connectors/http_camera.py`, its own HTTP client and image readers) |
| `keyboard` | USB barcode/QR scanners in keyboard mode (the factory default for most); `--port stdin` |
| `serial` | Virtual-COM or RS-232 scanners: `COM3` on Windows, `/dev/ttyACM0` or `/dev/ttyUSB0` elsewhere; `--port COM3` (`connectors/serial_port.py`, which talks to the Windows serial API or termios directly) |
| `synthetic-camera`, `synthetic-scanner`, `synthetic-card`, `synthetic-recorder` | Fakes for trying every command and for testing a lab's setup; not hardware |

Every connection is Identity Tools' own Python: no outside program, driver
package or third-party library is installed, imported or run. Identity
Tools never talks to a vendor SDK; the lab's side does, and hands over what
the SDK gave it.

## Connecting any camera

A lab has two ways in, and picks whichever suits its camera's SDK:

1. **A Python connector** (`--connector my_camera.py:MyCamera`): a
   `FrameSource` whose `read_frame()` returns the SDK's buffer unchanged
   with its `pixel_format`.
2. **A Brisart Frame Stream** (`--stream ...`): the lab's capture program,
   written in C, C++, C#, Python or anything else, writes one record per
   frame. Nothing of Identity Tools runs inside that program.

Either way the camera's own buffer format is accepted as it is, so the lab
converts nothing:

| `pixel_format` | Cameras that deliver it |
| --- | --- |
| `gray8`, `gray16be`, `gray16le` | Monochrome machine-vision, near-infrared, thermal and scientific cameras (10-, 12- and 14-bit sensors as 16-bit words) |
| `rgb24`, `bgr24`, `rgba32`, `bgra32`, `argb32`, `abgr32`, `rgb48be`, `rgb48le` | Colour machine-vision and SDK frame grabbers |
| `yuyv` / `yuy2`, `uyvy`, `nv12`, `nv21`, `i420`, `yv12` | USB webcams, capture cards, phone and embedded cameras (video range expanded unless `yuv_range` is `full`) |
| `bayer_rggb8`, `bayer_bggr8`, `bayer_grbg8`, `bayer_gbrg8` and `..16le` | Raw colour sensors before demosaicing |
| `jpeg`, `mjpeg`, `png`, `bmp`, `tiff`, `netpbm`, `encoded` | Cameras and scanners that hand over a finished picture |

`stride` gives padded row lengths. Converted frames keep the delivered
buffer, and an HMAC tag covers that buffer, so tamper evidence starts at the
camera's own bytes. Conversion is in `connectors/pixel_formats.py`.

### Brisart Frame Stream records

One record per frame, numbers big-endian:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 4 | `BRF1` |
| 4 | 16 | pixel format name, ASCII, zero-padded |
| 20 | 1 | spectrum: 0 visible, 1 near-infrared, 2 thermal infrared, 3 depth |
| 21 | 1 | flags: 1 illuminator state known, 2 illuminator on, 4 tag follows, 8 full-range YUV |
| 22 | 2 | reserved, 0 |
| 24 | 4 | width (0 for an encoded picture) |
| 28 | 4 | height (0 for an encoded picture) |
| 32 | 4 | stride in bytes (0 for unpadded rows) |
| 36 | 8 | timestamp in microseconds, rising |
| 44 | 4 | payload length |
| 48 | 32 | HMAC-SHA256 tag, only with flag 4 |
| 48 or 80 | n | the frame buffer as the camera gave it |

Sources: a file or named pipe path, `-` for standard input,
`tcp://HOST:PORT` to connect to the lab's program, or
`listen://127.0.0.1:PORT` to wait for it (loopback only). The stream is not
encrypted; keep it on the same machine or an isolated network, and use
`--tag-key-file` to detect changes on the way. Python bridges can call
`frame_stream.encode_frame()`.

```text
python cli.py biometrics capture face.pgm --stream tcp://127.0.0.1:5600
my_capture_program | python cli.py biometrics capture clip.brvid --stream - --clip 3
```

## Other inputs

Photos from phones and cameras (JPEG, PNG, BMP, TIFF, Netpbm) are read
directly, and `import-video` reads Motion-JPEG AVI files and folders of
numbered images. Devices whose own software saves image files can be used
through a watched folder (`capture OUT --from-folder DIR`,
`cameras/folder_watch.py`).

The network camera connector speaks plain HTTP only. HTTPS would need an
outside cryptographic library, so keep cameras on an isolated network.
RTSP and H.264/H.265 streams are not read; a lab's capture program can
decode them with the camera's SDK and send frames as a Brisart Frame
Stream.

Barcode support reads what a scanner sends; Identity Tools does not decode
barcodes from photos or camera frames. Card readers and time-series sensors
connect through `CardSource` and `SampleSource` connectors.

Development testing used the synthetic connectors, a local HTTP test
server, frame streams over files and loopback sockets, buffers built for
every pixel format, generated images and AVI files, and a Linux
pseudo-terminal standing in for a serial scanner. No physical scanner,
camera or card reader was connected (KI-036); test with your own devices
before relying on them.

## Architecture

```text
hardware/
├── connectors/
│   ├── contracts.py            # the four contracts, boundary checks, HMAC tags
│   ├── pixel_formats.py        # camera buffer formats -> grayscale
│   ├── frame_stream.py         # Brisart Frame Stream records and their reader
│   ├── loader.py               # builds a connector from a name or a lab file
│   ├── reference.py            # keyboard source and synthetic fakes
│   ├── conformance.py          # connector-check
│   ├── http_camera.py          # network cameras: HTTP snapshot and MJPEG
│   └── serial_port.py          # serial-port scanners
├── barcode/
│   └── barcode_scanner.py      # decode_scan: AIM identifier, GS1 check digits
├── infrared/
│   └── infrared_scanner.py     # IR frame checks on any FrameSource
├── cameras/
│   └── folder_watch.py         # devices that save images to a folder
├── tests/
│   ├── test_connectors.py
│   ├── test_pixel_formats.py
│   ├── test_frame_stream.py
│   ├── test_scanners.py
│   └── test_cameras.py
└── exceptions.py               # HardwareError, DeviceConnectionError
```

## Validation status

The tests above cover the connector contracts, every pixel format, frame
streams over files and loopback sockets, the loader and conformance kit,
and the barcode, serial, infrared, network-camera and folder paths, using
synthetic sources, a pseudo-terminal and a local HTTP test server. None of
it has been validated against physical devices in this repository's test
suite. Before deployment, run `connector-check` against the lab's connector
or stream with its real camera, exercise disconnections and malformed
output, and confirm the captures enrol and match as expected.

Hardware connectivity does not validate biometric matching accuracy or BSR2's
cryptographic security.
