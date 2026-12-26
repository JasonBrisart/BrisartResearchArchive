"""
Brisart Audio Decoder — command line.

Purpose:
    Inspect any supported audio file (format, sample rate, channels, exact
    duration, tags, damaged frames) or decode it to a 16-bit mono WAV, using
    only the pure-Python decoders in audio/.

Communication / relationships:
    Thin layer over audio/source.py and audio/export.py. run.py calls main()
    with `info`. Identity from version.py.

Settings / parameters:
    info FILE
    decode FILE OUTPUT.wav [--start SECONDS] [--seconds SECONDS] [--bandwidth HZ]
    --bandwidth limits analysis bandwidth; for MP3 at 44.1/48 kHz, 11025 Hz or
    less also halves the output rate and roughly halves decoding time.

Edge cases:
    Exit code 2 for bad arguments or a missing file, 1 when the file cannot be
    decoded, 0 otherwise. A --start past the end writes an empty WAV.

Known limitations:
    `decode` decodes from the beginning even when --start is given, then keeps
    the requested window.

Examples:
    python cli.py info "D:/Audio/ep12.mp3"
    python cli.py decode ep12.mp3 ep12.wav --start 60 --seconds 30
"""

import argparse
import os
import sys

from audio.export import write_wav
from audio.source import AudioError, open_audio
from version import NAME, VERSION


def _clock(seconds):
    seconds = int(round(seconds or 0))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def _parser():
    parser = argparse.ArgumentParser(prog="BrisartAudioDecoder", description=f"{NAME}: pure-Python MP3, FLAC, WAV and AIFF decoding.")
    parser.add_argument("--version", action="version", version=f"{NAME} {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)
    i = commands.add_parser("info", help="show format, length, tags and damage")
    i.add_argument("file")
    d = commands.add_parser("decode", help="decode to a 16-bit mono WAV")
    d.add_argument("file")
    d.add_argument("output")
    d.add_argument("--start", type=float, default=0.0)
    d.add_argument("--seconds", type=float)
    d.add_argument("--bandwidth", type=int)
    return parser


def _decode_all(source, bandwidth=None):
    samples = []
    for _, part in source.spans(float("inf"), float("inf"), bandwidth):
        samples.extend(part)
    return samples


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    if not os.path.isfile(args.file):
        parser.error(f"not a file: {args.file}")
    if args.command == "decode" and (args.start < 0 or (args.seconds is not None and args.seconds <= 0)):
        parser.error("--start must be 0 or more and --seconds more than 0")
    try:
        source = open_audio(args.file)
    except AudioError as exc:
        print(f"Can't be decoded: {exc}")
        return 1
    try:
        if args.command == "info":
            _decode_all(source)
            print(f"{os.path.basename(args.file)}: {source.format}, {_clock(source.duration)}, "
                  f"{source.rate} Hz, {source.channels} channel(s)")
            for key, value in sorted(source.tags.items()):
                print(f"  {key}: {value}")
            if source.damaged_frames:
                print(f"Damaged frames: {source.damaged_frames}")
            return 0
        rate = source.output_rate(args.bandwidth)
        samples = _decode_all(source, args.bandwidth)
        first = int(args.start * rate)
        last = len(samples) if args.seconds is None else first + int(args.seconds * rate)
        write_wav(args.output, samples[first:last], rate, source.tags)
        print(f"Wrote {args.output}: {_clock(max(0, min(last, len(samples)) - first) / rate)} at {rate} Hz")
        return 0
    finally:
        source.close()


if __name__ == "__main__":
    sys.exit(main())
