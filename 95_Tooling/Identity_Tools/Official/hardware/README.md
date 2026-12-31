# Hardware Integration

How Identity Tools receives data from cameras, scanners, card readers and
sensors. None of it is needed for ordinary Vault, Biometrics or Packages
work with files.

## The Brisart Stream: the one connection a lab needs

Every device reaches Identity Tools the same way. The lab's own program --
built on its camera's, scanner's, card reader's or sensor's SDK, in any
language -- writes **Brisart Stream** records, and every device command
reads them with `--stream`:

| Device | Record | Command |
| --- | --- | --- |
| Camera or imaging sensor (visible, near-infrared, thermal, depth) | `BRF1` frame | `capture OUT --stream S` |
| Barcode, QR or magnetic-stripe scanner | `BRL1` line | `scan --stream S`, `badge link ID --stream S`, `verify --badge-stream S` |
| Smart-card, NFC or RFID reader | `BRC1` card | `read-card --stream S`, `badge link ID --card-stream S`, `verify --badge-card-stream S` |
| Signature pad, keyboard capture, electronic nose, ECG, DNA or saliva instrument | `BRS1` samples | `record OUT --modality NAME --stream S` |

`S` is a file or named pipe, `-` for standard input,
`tcp://HOST:PORT` (Identity Tools connects to the lab's program) or
`listen://127.0.0.1:PORT` (the lab's program connects to Identity Tools;
loopback only). Nothing of Identity Tools runs in the lab's program and
nothing of the lab's program runs in Identity Tools. After a record is
read, everything is Identity Tools: size, range, timestamp and replay
checks, optional HMAC tags, decoding, quality and attack checks and
matching. `connector-check brisart-stream --connector-arg source=S
--connector-arg kind=frame|line|card|samples` tests a lab's program before
it is used for real.

```text
python cli.py biometrics capture face.pgm --stream tcp://127.0.0.1:5600
my_scanner_bridge | python cli.py biometrics scan --stream -
python cli.py biometrics read-card --stream listen://127.0.0.1:5601
python cli.py biometrics record sig.csv --modality signature --stream pad.brs
```

The stream is not encrypted. Keep it on the same machine or an isolated
network, and use `--tag-key-file` so a change on the way is detected.

## The Brisart Auto Detector

One scan finds everything Identity Tools can use: this computer's cameras
(on Windows, macOS or Linux), Brisart Stream devices whose bridge is running
(on this computer, and on the network when asked) and serial ports. The
Hardware tab's Scan for Devices, `devices --detect` and every `--stream auto`
use the same detector, so `capture OUT --stream auto` on a laptop with only
its webcam takes a picture from the webcam with no setup. When more than one
device of a kind is found, `auto:NAME` picks one by the name the detector
shows.

## This computer's cameras

A laptop's built-in webcam, USB webcams, Continuity Camera and capture cards
that install as cameras need no bridge program. Whatever system the lab runs
-- Windows (Media Foundation), macOS (AVFoundation) or Linux (Video4Linux2)
-- Identity Tools asks it for every camera it knows and lists them as
`camera:0`, `camera:1`, ...:

- Hardware tab: they appear when Scan for Devices is pressed; Connect opens
  the camera (read directly inside Identity Tools -- no port is opened and
  nothing is announced), Live View shows and reads it, and Disconnect
  closes the camera.
- Enroll and Verify: image modalities have a Camera button beside Browse...
  that takes a still from the camera last connected in the Hardware tab, or
  the first camera.
- Command line: `devices --cameras` lists them; any `--stream` option takes
  `camera:N`; `devices --serve-camera N` shares one as a Brisart Stream until
  Ctrl+C, so `--stream auto` in another window finds it.

If no camera is listed or none connects, check that no other program (a
video call, the Camera app) is using it. On Windows, Settings > Privacy &
security > Camera must allow desktop apps; on macOS, System Settings >
Privacy & Security > Camera must allow the program running Identity Tools
(Terminal or the Python app) -- macOS asks the first time. Other systems
need a bridge.

If Connect reports that the frame is blank or nearly uniform, the camera
opened but sent flat pictures for longer than the 3-second warm-up: check
for a privacy shutter or lens cover, and that the camera is not dark
because another program (Windows Hello, a video call) is holding it.

### After connecting: Live View

Select a connected camera and press **Live View**. The window shows the
camera picture with up to three boxes side by side. Each box with a face in
it is identified on its own and drawn in that person's colour with their
profile name and match percentage; someone not recognised is red, a face
too close to two profiles amber, and an empty box a thin grey outline.
Beside the picture is one row per person. It identifies every 2 seconds
while "Identify continuously" is on, or on **Identify Now**; "Look for up
to three people" off uses only the middle box. The Biometrics keyring must
be unlocked. Each face must fill its box, front facing; faces enrolled with
the Camera button are cut from the middle box, so enrol that way for the
best results. While a vault is unlocked, every face is enrolled automatically: into the
profile it matches or is closest to, or into a new numbered profile. The percentage is the face
matcher's similarity, and the decision uses the face threshold -- the same
checks as a normal face verification, including the photo/screen screen.

## Finding and connecting devices automatically

A device's bridge program makes itself known, and Identity Tools finds it:

- **Desktop:** the **Hardware** tab scans when **Scan for Devices** is
  pressed (never on its own), lists each device with its kind, product and address, and
  **Connect** runs the connection checks on every selected device
  (Ctrl- or Shift-click selects several) and **Connect All** on every device
  found, up to the **Device limit** (100 by default, any number from 1 to
  9999, or **Unlimited**). The read button then follows the device:
  **Read Scan**, **Read Card** or **Record...**; cameras use **Live View**. **Include network** adds devices on the local network;
  **Connect automatically** connects each device a scan finds; **Connect
  by Address...** takes any stream address and remembers it until **Forget
  Device**. These choices and the last save folder are kept between runs.
  Serial ports are listed as scanners.
- **Command line:** `devices --detect` (this computer) or
  `devices --network`, and `--stream auto`, `auto:NAME`, `auto-network` or
  `auto-network:NAME` on any command. Plain `auto` never uses the network.

### Making a device discoverable

`connectors/stream_bridge.py` is a ready bridge. Give it a name, a kind and
one function that reads one item from the device's SDK; it serves the
records, keeps its registry entry, and answers network discovery when
asked:

```python
from hardware.connectors.stream_bridge import StreamBridge

def grab():
    raw = camera_sdk.grab()
    return {"pixel_format": "yuyv", "width": raw.w, "height": raw.h,
            "samples": raw.data, "spectrum": "visible",
            "timestamp_us": raw.time_us}

StreamBridge("Lobby camera", "frame", grab, vendor="Acme", model="C920").serve_forever()
```

Scanners return the scan bytes, card readers `{"uid", "technology",
"data"}`, and sensors `{"modality", "columns", "rows"}`. Pass
`network=True, host="0.0.0.0"` to serve the local network, and `tag_key=`
to sign every frame, card and recording.

A bridge in another language follows two rules:

1. **This computer:** while running, keep a JSON entry
   `{"stream": 1, "name": ..., "kind": "frame" | "line" | "card" | "samples",
   "port": ..., "vendor": ..., "model": ..., "serial": ...}` (text fields up
   to 80 printable characters, name required) as a `.json` file in the
   registry folder -- `~/.brisart/streams`, or the folder named by
   `BRISART_STREAM_REGISTRY` -- rewriting it at least every 10 seconds, and
   serve Brisart Stream records on `127.0.0.1` at that port.
2. **The network (optional):** join UDP multicast group `239.255.47.81` on
   port `47810`. For each 21-byte datagram `BRSQ1` + 16 bytes, reply to its
   sender with `BRSA1` + the same 16 bytes + the JSON entry (up to 2,048
   bytes).

Each connection gets records until it closes. Discovery is not proof of
identity (KI-040); tags are.

### Record layouts

All numbers are big-endian. Python programs can call `encode_frame()`,
`encode_line()`, `encode_card()` and `encode_recording()` in
`connectors/brisart_stream.py`; other languages write the bytes below.

**Frame `BRF1`**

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

**Line `BRL1`**: `BRL1` (4), flags 0 (1), reserved 0 (3), length (4), then
the scan bytes (1 to 4,096). Scans carry no tags.

**Card `BRC1`**: `BRC1` (4), flags (1; 4 = tag follows), UID length (1,
1-32), technology length (1, 1-64), reserved 0 (1), data length (4, up to
65,536); then the 32-byte tag if flagged; then the UID, the technology in
ASCII (for example `ISO14443A`) and the data.

**Samples `BRS1`**: `BRS1` (4), flags (1; 4 = tag follows), reserved 0
(3), text length (4, up to 16 MiB); then the tag if flagged; then UTF-8
text: `modality=NAME` on the first line, then the CSV header and rows
exactly as in that modality's recording files.

Tags are HMAC-SHA256 over `contracts.canonical_bytes()` of the item -- the
same value `contracts.tag_item()` gives.

### Camera pixel formats

A frame record carries the camera's buffer unchanged; Identity Tools
converts it (`connectors/pixel_formats.py`):

| `pixel_format` | Cameras that deliver it |
| --- | --- |
| `gray8`, `gray16be`, `gray16le` | Monochrome machine-vision, near-infrared, thermal and scientific cameras (10-, 12- and 14-bit sensors as 16-bit words) |
| `rgb24`, `bgr24`, `rgba32`, `bgra32`, `argb32`, `abgr32`, `rgb48be`, `rgb48le` | Colour machine-vision and SDK frame grabbers |
| `yuyv` / `yuy2`, `uyvy`, `nv12`, `nv21`, `i420`, `yv12` | USB webcams, capture cards, phone and embedded cameras (video range expanded unless full-range is flagged) |
| `bayer_rggb8`, `bayer_bggr8`, `bayer_grbg8`, `bayer_gbrg8` and `..16le` | Raw colour sensors before demosaicing |
| `jpeg`, `mjpeg`, `png`, `bmp`, `tiff`, `netpbm`, `encoded` | Cameras and scanners that hand over a finished picture |

## Under the stream: the connector contracts

The stream is a wire form of four contracts in `connectors/contracts.py`,
which every input passes through:

| Contract | Returns |
| --- | --- |
| `FrameSource.read_frame()` | width, height, 8- or 16-bit samples or the camera's own buffer with its `pixel_format`, spectrum, timestamp |
| `LineSource.read_line()` | one scan line as bytes |
| `CardSource.read_card()` | UID, technology, data |
| `SampleSource.read_recording()` | modality, column names, numeric rows |

A lab that prefers Python can still pass its own class with
`--connector path/to/my_connector.py:ClassName`; it runs inside the
Identity Tools process, so load only connectors you trust. The stream needs
no such trust.

## Built-in conveniences

| Name | What it is |
| --- | --- |
| `brisart-stream` | The Brisart Stream reader, for every kind |
| `http-camera` | Network cameras that serve an `http://` snapshot or Motion-JPEG URL; `--camera URL` |
| `keyboard` | USB barcode/QR scanners in keyboard mode; `scan --port stdin` |
| `serial` | Virtual-COM or RS-232 scanners; `scan --port COM3` |
| `openbci-cyton` | OpenBCI Cyton EEG board through its USB dongle: starts and stops streaming, decodes the 33-byte packets, converts to microvolts; `port`, `seconds`, `channels` (`1-8`) |
| `sensor-lines` | Any sensor that sends lines of numbers over a serial port or `tcp://HOST:PORT` (pulse, ECG front ends, pressure grips, electronic noses, impedance analysers, spectrometers): `port`, `baud`, `modality`, `columns`, `rate`, `seconds`, or `until=end` (a scan must finish with an `end` line; one that stops early is refused) or `until=quiet` (for instruments with no end line), `start`, `stop`, `time_unit` |
| `microphone` | The computer's sound input (built-in or USB microphone, USB stethoscope, earbud microphone) through winmm on Windows or ALSA on Linux; `modality`, `rate`, `seconds`, `device`, `click` (plays clicks for the ear-canal echo) |
| `synthetic-camera`, `synthetic-scanner`, `synthetic-card`, `synthetic-recorder` | Fakes for trying every command; not hardware |

Every connection is Identity Tools' own Python: no outside program, driver
package or third-party library is installed, imported or run. Photos from
phones and cameras (JPEG, PNG, BMP, TIFF, Netpbm) are read directly,
`import-video` reads Motion-JPEG AVI files and folders of numbered images,
and `capture OUT --from-folder DIR` takes the next image a device's own
software saves. Barcodes are not decoded from photos.

Development testing used the synthetic connectors, a local HTTP test
server, Brisart Streams over files and loopback sockets for all four record
types, buffers built for every pixel format, generated images and AVI
files, and a Linux pseudo-terminal standing in for a serial scanner. No
physical device was connected (KI-036); test with your own devices before
relying on them.

## Sensor drivers

`hardware/sensors/` and `hardware/audio/` hold Brisart's own drivers for
the non-camera biometrics. Each is a SampleSource connector, so everything
it reads passes the same boundary checks as any other device. The
biometrics side decides which driver a biometric uses and how long to
record (its capture plan); `record OUT --modality NAME` with no
`--connector` uses that driver:

```text
python cli.py biometrics record brain.csv --modality brainwave --connector-arg port=COM5
python cli.py biometrics record pulse.csv --modality pulse_wave --connector-arg port=COM4
python cli.py biometrics record heart.wav --modality heart_sound
python cli.py biometrics record brain.csv --modality brainwave --how
```

A device that speaks a binary protocol other than the Cyton's needs its
own driver or a lab connector.

## Architecture

```text
hardware/
├── connectors/
│   ├── contracts.py            # the four contracts, boundary checks, HMAC tags
│   ├── pixel_formats.py        # camera buffer formats -> grayscale
│   ├── brisart_stream.py       # Brisart Stream records (all four kinds) and their reader
│   ├── stream_discovery.py     # finding devices: registry entries and network queries
│   ├── stream_bridge.py        # ready device-side bridge: serves, registers, answers
│   ├── auto_detector.py        # the Brisart Auto Detector: detect, auto sources, check, read, save
│   ├── loader.py               # builds a connector from a name or a lab file
│   ├── reference.py            # keyboard source and synthetic fakes
│   ├── conformance.py          # connector-check
│   ├── http_camera.py          # network cameras: HTTP snapshot and MJPEG
│   └── serial_port.py          # serial-port scanners; raw ports for sensor drivers
├── barcode/
│   └── barcode_scanner.py      # decode_scan: AIM identifier, GS1 check digits
├── infrared/
│   └── infrared_scanner.py     # IR frame checks on any FrameSource
├── cameras/
│   ├── system_cameras.py       # this computer's cameras: Windows, macOS, Linux
│   └── folder_watch.py         # devices that save images to a folder
├── sensors/
│   ├── openbci_cyton.py        # OpenBCI Cyton EEG: packets, microvolts, start/stop
│   └── sensor_lines.py         # sensors that send lines of numbers (serial or TCP)
├── audio/
│   └── sound_card.py           # microphone recording (winmm, ALSA), ear-echo clicks
├── tests/
│   ├── test_connectors.py
│   ├── test_pixel_formats.py
│   ├── test_brisart_stream.py
│   ├── test_stream_discovery.py
│   ├── test_system_cameras.py
│   ├── test_scanners.py
│   ├── test_sensors.py
│   ├── test_sound_card.py
│   └── test_cameras.py
└── exceptions.py               # HardwareError, DeviceConnectionError
```

## Validation status

The tests above cover the connector contracts, every pixel format, Brisart
Streams of every record type over files and loopback sockets, the loader and conformance kit,
the Brisart Auto Detector with a stand-in camera, and the barcode, serial,
infrared, network-camera and folder paths, the Cyton and sensor-lines
drivers (packets and lines through stand-in ports and a loopback socket)
and the microphone driver's structures, using synthetic sources, a
pseudo-terminal and a local HTTP test server. The winmm and ALSA calls,
and every sensor driver against a physical device, are untested. None of
it has been validated against physical devices in this repository's test
suite. Before deployment, run `connector-check` against the lab's connector
or stream with its real camera, exercise disconnections and malformed
output, and confirm the captures enrol and match as expected.

Hardware connectivity does not validate biometric matching accuracy or BSR2's
cryptographic security.
