# Changelog

## [0.3.0] - 2026-12-25 - First release as its own program

Brisart Audio Decoder is the decoding half of EpisodeSorter 0.2.0, released on its own so any Brisart program can read audio files without third-party code. It decodes MP3 (MPEG-1/2/2.5 Layer III), FLAC, WAV and AIFF to mono floating-point audio and reads their embedded tags, all in standard-library Python.

The decoders, their output and their `spans()` interface are unchanged from EpisodeSorter 0.2.0. This release adds a command line of its own and a WAV writer. It introduces no new formats: AAC/M4A, Ogg/Opus and WMA are still recognised and reported, not decoded.

### Added

- `cli.py info FILE`: shows format, exact duration, sample rate, channels, tags and damaged frames.
- `cli.py decode FILE OUTPUT.wav [--start] [--seconds] [--bandwidth]`: decodes to 16-bit mono WAV and carries the source's tags over.
- `audio/export.py`: `write_wav(path, samples, rate, tags)` writes 16-bit mono PCM with RIFF INFO tags using the same key names `audio/tags.py` reads. Writes are atomic.
- `run.py`: asks for a file and runs `info`.
- `version.py`: `NAME_FOLDER = "BrisartAudioDecoder"`, the folder name dependent programs look for.

### Changed

- `audio/*.py` headers now describe the decoder as a standalone program rather than part of EpisodeSorter.

### Tests

- 15 tests in `tests/`, run with `python -m unittest discover -s tests`, all passing on Python 3.12 with no skips. Two of them are new, covering the WAV writer round trip and the `info`/`decode` commands. The other 13 carry over from EpisodeSorter 0.2.0 unchanged.
