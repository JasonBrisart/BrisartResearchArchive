"""
Brisart Audio Analyzer — command line.

Purpose:
    Listen to an audio file and report what is in it — length, tags, speech
    share and level, noise floor, peaks, clipping, dead air and problems — and
    recognise known voices in it from a folder of reference clips.

Communication / relationships:
    Links the Brisart programs named in version.REQUIRES (Brisart Audio
    Decoder) before importing anything that needs them, then calls
    listening/listen.py, listening/voices.py and listening/problems.py.
    run.py calls main() with `info`.

Settings / parameters:
    info FILE [--listen PERCENT]
    voices FILE --clips FOLDER [--listen PERCENT] [--threshold 0.15]
    --listen is the percent of every minute listened to (default 100).
    Clips folder: "Name.mp3" files or "Name/" folders of clips, one per person.

Edge cases:
    Exit code 2 for bad arguments or a missing file/folder, 1 when the file
    cannot be read or no clip had enough speech, 0 otherwise. A missing
    required program stops with a message saying where it was looked for.

Known limitations:
    Matching one file against clips builds its background model from the
    clips and that file alone; Brisart File Organizer, which sees the whole
    library, gives steadier results.

Examples:
    python cli.py info "D:/Audio/ep12.mp3" --listen 25
    python cli.py voices ep12.mp3 --clips "D:/Audio/voices"
"""

import os
import sys


def link_programs():
    """Make the Brisart programs in version.REQUIRES importable."""
    from version import REQUIRES
    here = os.path.dirname(os.path.abspath(__file__))
    for folder, variable in REQUIRES.items():
        candidates = [os.environ.get(variable), os.path.join(os.path.dirname(here), folder)]
        found = next((c for c in candidates if c and os.path.isfile(os.path.join(c, "version.py"))), None)
        if found is None:
            raise SystemExit(f"{folder} is required. Put its folder next to this one "
                             f"({os.path.dirname(here)}) or set {variable} to its path.")
        if found not in sys.path:
            sys.path.append(found)


link_programs()

import argparse  # noqa: E402

from audio.source import AudioError  # noqa: E402
from listening.listen import listen  # noqa: E402
from listening.problems import format_clock, problems  # noqa: E402
from listening.voices import THRESHOLD, build_models, match, reference_files  # noqa: E402
from version import NAME, VERSION  # noqa: E402


def _percent(text):
    value = int(text)
    if not 1 <= value <= 100:
        raise argparse.ArgumentTypeError("must be between 1 and 100")
    return value


def _parser():
    parser = argparse.ArgumentParser(prog="BrisartAudioAnalyzer", description=f"{NAME}: listen to audio, find problems, recognise voices.")
    parser.add_argument("--version", action="version", version=f"{NAME} {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)
    i = commands.add_parser("info", help="listen to a file and report what was heard")
    i.add_argument("file")
    i.add_argument("--listen", type=_percent, default=100, help="percent of every minute to listen to (default 100)")
    v = commands.add_parser("voices", help="recognise voices from a folder of reference clips")
    v.add_argument("file")
    v.add_argument("--clips", required=True, help="folder of Name.ext clips or Name/ folders")
    v.add_argument("--listen", type=_percent, default=100)
    v.add_argument("--threshold", type=float, default=THRESHOLD)
    return parser


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    if not os.path.isfile(args.file):
        parser.error(f"not a file: {args.file}")
    if args.command == "voices" and not os.path.isdir(args.clips):
        parser.error(f"not a folder: {args.clips}")
    try:
        profile = listen(args.file, args.listen)
    except AudioError as exc:
        print(f"Can't be read: {exc}")
        return 1
    if args.command == "info":
        return _info(args.file, profile)
    return _voices(args, profile)


def _info(path, p):
    print(f"{os.path.basename(path)}: {p['format']}, {format_clock(p['duration'])}, "
          f"{p['sample_rate']} Hz, {p['channels']} channel(s), heard {p['coverage']}%")
    for key, value in sorted(p["tags"].items()):
        print(f"  {key}: {value}")
    level = p["speech_level_db"]
    print(f"Speech: {p['speech_ratio'] * 100:.0f}% of heard audio"
          + (f", level {level:.0f} dBFS" if level is not None else "")
          + (f", noise floor {p['noise_floor_db']:.0f} dBFS" if p["noise_floor_db"] is not None else ""))
    print(f"Peak: {p['peak_db']} dBFS, clipped samples: {p['clipped_ratio'] * 100:.3f}%")
    for item in problems(p, os.path.basename(path)):
        print(f"Problem: {item}")
    return 0


def _voices(args, profile):
    references = {}
    for name, paths in reference_files(args.clips).items():
        for path in paths:
            try:
                references.setdefault(name, []).append(listen(path, 100))
            except AudioError as exc:
                print(f"{name}: can't read {os.path.basename(path)} ({exc})")
    models, notes = build_models(references, [profile])
    for note in notes:
        print(note)
    if models is None:
        print("No usable reference clips.")
        return 1
    found, unmatched = match(profile, models, args.threshold)
    if not found:
        print("No known voice recognised.")
    for name, share, first in found:
        print(f"{name}: {share * 100:.0f}% of judged speech, first at {format_clock(first)}")
    if unmatched is not None:
        print(f"Unrecognised speech: {unmatched * 100:.0f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
