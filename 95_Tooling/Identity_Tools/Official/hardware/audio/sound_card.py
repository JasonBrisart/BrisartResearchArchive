"""
File: hardware/audio/sound_card.py

Purpose
-------
Brisart's microphone driver: records from the computer's sound input (a
built-in or USB microphone, a USB digital stethoscope, an earbud's
microphone) by calling the operating system's own audio library through
ctypes -- winmm on Windows, ALSA (libasound) on Linux -- with no outside
program or package. For the ear-canal echo it plays a train of short
clicks through the sound output while recording, so the echo is captured.

It is a SampleSource connector (built-in name ``microphone``): the
recording comes back as ``time_s,amplitude`` rows (16-bit values) through
the connector boundary, and biometrics/capture/acquire.py writes it as a
WAV file.

Public interface:
- click_train(rate, seconds, every=CLICK_EVERY) -> 16-bit samples: a
  0.1 ms full-scale click every ``every`` seconds.
- samples_from_bytes(data) -> list of ints from 16-bit little-endian mono.
- wave_format(rate) -> the WAVEFORMATEX the Windows path uses (mono,
  16-bit PCM).
- record(rate, seconds, device=-1, play=None) -> list of ints, on the
  current platform.
- class MicrophoneSampleSource(SampleSource) -- the connector: modality
  (voice, heart_sound or ear_echo), rate, seconds, device (-1 = the
  default input), click (play the click train).

Communication / relationships
-----------------------------
Depends on: hardware.connectors.contracts. Standard library: ctypes, sys,
threading, time.
Imported by: hardware/connectors/loader.py (``microphone``);
biometrics/capture/plans.py names it for voice, heart sounds and ear echo.
Covered by tests: hardware/tests/test_sound_card.py (click train, byte
conversion, the WAVEFORMATEX and WAVEHDR layouts, argument checks).

Settings / parameters
---------------------
- RATES -- 4000, 8000, 11025, 16000, 22050, 44100, 48000 Hz.
- seconds -- 0.2 to 30; the rows stay under the boundary's 200000-row
  limit (refused otherwise).
- CLICK_EVERY = 0.05 s.

Edge cases
----------
- A recording that is all zeros (a muted or missing microphone) is refused.
- Windows: every winmm call's result is checked; the buffer is unprepared
  and the device closed even when recording fails.
- macOS and other systems raise ConnectorError naming the platform.

Known limitations
-----------------
- Not run against a sound card here (none in the development machine); the
  structures and byte handling are tested, the device calls are not.
- Mono 16-bit only. A stethoscope or earbud that is not the default input
  is chosen with ``device`` (its index in the system's input list on
  Windows, an ALSA name such as ``hw:1,0`` on Linux).
- The click and its echo are only as well aligned as the sound card's own
  latency; the ear-echo reader uses the spectrum, not the timing.

Examples
--------
::

    record voice.wav --modality voice --connector microphone \\
        --connector-arg rate=16000 --connector-arg seconds=5
"""

import ctypes
import sys
import threading
import time

from hardware.connectors.contracts import ConnectorError, MAX_ROWS, SampleSource

RATES = (4000, 8000, 11025, 16000, 22050, 44100, 48000)
CLICK_EVERY = 0.05
MODALITIES = ("voice", "heart_sound", "ear_echo")


def click_train(rate: int, seconds: float, every: float = CLICK_EVERY) -> list:
    samples = [0] * int(rate * seconds)
    width = max(1, int(rate * 0.0001))
    step = max(1, int(rate * every))
    for start in range(step // 2, len(samples), step):
        for n in range(start, min(len(samples), start + width)):
            samples[n] = 32000
    return samples


def samples_from_bytes(data: bytes) -> list:
    usable = len(data) - len(data) % 2
    return [int.from_bytes(data[n:n + 2], "little", signed=True) for n in range(0, usable, 2)]


def _bytes_from_samples(samples) -> bytes:
    return b"".join(int(max(-32768, min(32767, s))).to_bytes(2, "little", signed=True) for s in samples)


class WAVEFORMATEX(ctypes.Structure):
    _pack_ = 1
    _fields_ = [("wFormatTag", ctypes.c_uint16), ("nChannels", ctypes.c_uint16),
                ("nSamplesPerSec", ctypes.c_uint32), ("nAvgBytesPerSec", ctypes.c_uint32),
                ("nBlockAlign", ctypes.c_uint16), ("wBitsPerSample", ctypes.c_uint16), ("cbSize", ctypes.c_uint16)]


class WAVEHDR(ctypes.Structure):
    _pack_ = 1
    _fields_ = [("lpData", ctypes.c_void_p), ("dwBufferLength", ctypes.c_uint32),
                ("dwBytesRecorded", ctypes.c_uint32), ("dwUser", ctypes.c_size_t), ("dwFlags", ctypes.c_uint32),
                ("dwLoops", ctypes.c_uint32), ("lpNext", ctypes.c_void_p), ("reserved", ctypes.c_size_t)]


def wave_format(rate: int) -> WAVEFORMATEX:
    return WAVEFORMATEX(1, 1, rate, rate * 2, 2, 16, 0)        # WAVE_FORMAT_PCM, mono, 16-bit


WHDR_DONE = 0x1
WAVE_MAPPER = 0xFFFFFFFF


def _winmm_record(rate, seconds, device, play):
    winmm = ctypes.WinDLL("winmm")

    def check(result, what):
        if result != 0:
            raise ConnectorError(f"{what} failed (winmm error {result}); is a microphone connected and "
                                 f"allowed in Windows privacy settings?")

    fmt = wave_format(rate)
    handle = ctypes.c_void_p()
    check(winmm.waveInOpen(ctypes.byref(handle), ctypes.c_uint(WAVE_MAPPER if device < 0 else device),
                           ctypes.byref(fmt), None, None, 0), "opening the microphone")
    size = int(rate * seconds) * 2
    buffer = ctypes.create_string_buffer(size)
    header = WAVEHDR(ctypes.cast(buffer, ctypes.c_void_p), size, 0, 0, 0, 0, None, 0)
    out, out_header, out_buffer = ctypes.c_void_p(), None, None
    try:
        check(winmm.waveInPrepareHeader(handle, ctypes.byref(header), ctypes.sizeof(WAVEHDR)), "preparing")
        check(winmm.waveInAddBuffer(handle, ctypes.byref(header), ctypes.sizeof(WAVEHDR)), "queueing")
        if play is not None:
            check(winmm.waveOutOpen(ctypes.byref(out), ctypes.c_uint(WAVE_MAPPER), ctypes.byref(fmt), None,
                                    None, 0), "opening the sound output")
            data = _bytes_from_samples(play)
            out_buffer = ctypes.create_string_buffer(data, len(data))
            out_header = WAVEHDR(ctypes.cast(out_buffer, ctypes.c_void_p), len(data), 0, 0, 0, 0, None, 0)
            check(winmm.waveOutPrepareHeader(out, ctypes.byref(out_header), ctypes.sizeof(WAVEHDR)), "preparing")
        check(winmm.waveInStart(handle), "starting the recording")
        if out_header is not None:
            check(winmm.waveOutWrite(out, ctypes.byref(out_header), ctypes.sizeof(WAVEHDR)), "playing")
        deadline = time.monotonic() + seconds + 5
        while not header.dwFlags & WHDR_DONE:
            if time.monotonic() > deadline:
                raise ConnectorError("the microphone did not finish the recording.")
            time.sleep(0.05)
        return samples_from_bytes(buffer.raw[:header.dwBytesRecorded])
    finally:
        winmm.waveInReset(handle)
        winmm.waveInUnprepareHeader(handle, ctypes.byref(header), ctypes.sizeof(WAVEHDR))
        winmm.waveInClose(handle)
        if out:
            winmm.waveOutReset(out)
            if out_header is not None:
                winmm.waveOutUnprepareHeader(out, ctypes.byref(out_header), ctypes.sizeof(WAVEHDR))
            winmm.waveOutClose(out)


def _alsa_record(rate, seconds, device, play):
    try:
        alsa = ctypes.CDLL("libasound.so.2")
    except OSError as exc:
        raise ConnectorError("ALSA (libasound.so.2) is not installed; it is needed for the microphone on "
                             "Linux.") from exc
    name = (device if isinstance(device, str) and device else "default").encode("ascii")

    def opened(stream):
        pcm = ctypes.c_void_p()
        result = alsa.snd_pcm_open(ctypes.byref(pcm), name, stream, 0)
        if result < 0:
            raise ConnectorError(f"cannot open the sound device {name.decode()} (ALSA error {result}).")
        # SND_PCM_FORMAT_S16_LE = 2, SND_PCM_ACCESS_RW_INTERLEAVED = 3, mono, resample allowed, 0.5 s latency
        result = alsa.snd_pcm_set_params(pcm, 2, 3, 1, rate, 1, 500000)
        if result < 0:
            alsa.snd_pcm_close(pcm)
            raise ConnectorError(f"the sound device refused {rate} Hz mono 16-bit (ALSA error {result}).")
        return pcm

    player = None
    if play is not None:
        out = opened(0)                                   # SND_PCM_STREAM_PLAYBACK
        data = _bytes_from_samples(play)
        player = threading.Thread(target=lambda: (alsa.snd_pcm_writei(out, data, len(data) // 2),
                                                  alsa.snd_pcm_drain(out), alsa.snd_pcm_close(out)), daemon=True)
    pcm = opened(1)                                       # SND_PCM_STREAM_CAPTURE
    wanted = int(rate * seconds)
    buffer = ctypes.create_string_buffer(wanted * 2)
    got = 0
    try:
        if player is not None:
            player.start()
        while got < wanted:
            chunk = alsa.snd_pcm_readi(pcm, ctypes.byref(buffer, got * 2), wanted - got)
            if chunk < 0:
                if alsa.snd_pcm_recover(pcm, chunk, 1) < 0:
                    raise ConnectorError(f"recording failed (ALSA error {chunk}).")
                continue
            got += chunk
    finally:
        alsa.snd_pcm_close(pcm)
        if player is not None:
            player.join(timeout=seconds + 2)
    return samples_from_bytes(buffer.raw[:got * 2])


def record(rate: int, seconds: float, device=-1, play=None) -> list:
    if sys.platform.startswith("win"):
        return _winmm_record(rate, seconds, int(device), play)
    if sys.platform.startswith("linux"):
        return _alsa_record(rate, seconds, device if isinstance(device, str) else "", play)
    raise ConnectorError(f"the microphone connector supports Windows and Linux; this is {sys.platform}. Record "
                         "a WAV file with the system's own recorder and import it.")


class MicrophoneSampleSource(SampleSource):
    """The computer's sound input as a SampleSource."""

    def __init__(self, modality="voice", rate=16000, seconds=5, device=-1, click=False):
        if modality not in MODALITIES:
            raise ConnectorError(f"the microphone records {', '.join(MODALITIES)}.")
        if int(rate) not in RATES:
            raise ConnectorError(f"rate must be one of {RATES}.")
        try:
            self._seconds = float(seconds)
        except (TypeError, ValueError):
            raise ConnectorError("seconds must be a number.") from None
        if not 0.2 <= self._seconds <= 30 or int(rate) * self._seconds > MAX_ROWS:
            raise ConnectorError(f"seconds must be 0.2-30 and rate x seconds at most {MAX_ROWS}.")
        self._modality, self._rate = modality, int(rate)
        self._device = device if isinstance(device, str) and not device.lstrip("-").isdigit() else int(device)
        self._click = click in (True, "true", "1", 1)
        self._open = False

    def open(self) -> None:
        self._open = True

    def close(self) -> None:
        self._open = False

    def describe(self) -> dict:
        return {"connector": "microphone", "modality": self._modality, "rate_hz": str(self._rate),
                "device": str(self._device), "clicks": str(self._click).lower()}

    def read_recording(self) -> dict:
        if not self._open:
            raise ConnectorError("the microphone connector is not open.")
        play = click_train(self._rate, self._seconds) if self._click else None
        samples = record(self._rate, self._seconds, self._device, play)
        if not any(samples):
            raise ConnectorError("the microphone recorded silence; check it is not muted and is the input "
                                 "chosen.")
        return {"modality": self._modality, "columns": ["time_s", "amplitude"],
                "rows": [[round(n / self._rate, 6), s] for n, s in enumerate(samples)]}
