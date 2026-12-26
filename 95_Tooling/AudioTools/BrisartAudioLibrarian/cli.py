"""
Brisart File Organizer — command line.

Purpose:
    Every Brisart File Organizer action from one command: scan a folder (listen,
    recognise voices, read transcripts and tags, write the catalog, to-do list
    and plan), search transcripts, apply the plan, and undo the last apply.
    Looking at a single file is Brisart Audio Analyzer's `info`.

Communication / relationships:
    Links the Brisart programs named in version.REQUIRES (Brisart Audio
    Decoder and Brisart Audio Analyzer) before importing anything that needs
    them, then is a thin layer over library/scan.py, library/search.py and
    organize/plan.py. run.py calls main(["scan", ...]).

Settings / parameters:
    scan FOLDER [--listen PERCENT] [--jobs N] [--voice-threshold 0.25]
                [--similarity 0.18] [--min-mentions 2] [--folders auto|groups|topics|none]
    search FOLDER PHRASE [PHRASE ...] [--context 8]
    apply FOLDER [--move] [--dest DIR]      (copies into FOLDER/_sorted by default)
    undo FOLDER
    --listen is the percent of every minute listened to: 25 by default, 100 for
    everything (exact dead-air edges, slower).

Edge cases:
    Exit code 2 for bad arguments or a missing folder/file, 1 when an action
    finds nothing to do (no plan, no index, nothing to undo), 130 when a scan
    is interrupted (finished work is kept), 0 otherwise. A missing required
    program stops with a message saying where it was looked for.

Known limitations:
    No GUI; output is plain text plus the generated files.

Examples:
    python cli.py scan "D:/Audio" --jobs 4
    python cli.py search "D:/Audio" "sarah chen" compiler
    python cli.py apply "D:/Audio" --move
    python cli.py undo "D:/Audio"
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

from library.scan import scan  # noqa: E402
from library.search import search_library  # noqa: E402
from library.workspace import Workspace  # noqa: E402
from listening.problems import format_clock  # noqa: E402
from listening.voices import THRESHOLD  # noqa: E402
from organize.plan import apply_plan, read_plan, undo_last  # noqa: E402
from version import NAME, PLAN_FILENAME, SORTED_DIRNAME, UNDO_FILENAME, VERSION  # noqa: E402


def _percent(text):
    value = int(text)
    if not 1 <= value <= 100:
        raise argparse.ArgumentTypeError("must be between 1 and 100")
    return value


def _parser():
    parser = argparse.ArgumentParser(prog="BrisartFileOrganizer", description="Offline, pure-Python audio library listening, sorting and naming.")
    parser.add_argument("--version", action="version", version=f"{NAME} {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)

    s = commands.add_parser("scan", help="listen to and catalogue every recording in a folder")
    s.add_argument("folder")
    s.add_argument("--listen", type=_percent, default=25, help="percent of every minute to listen to (default 25)")
    s.add_argument("--jobs", type=int, default=1, help="recordings listened to in parallel (default 1)")
    s.add_argument("--voice-threshold", type=float, default=THRESHOLD,
                   help=f"how sure voice recognition must be (default {THRESHOLD})")
    s.add_argument("--similarity", type=float, default=0.18, help="topic clustering threshold 0-1 (default 0.18)")
    s.add_argument("--min-mentions", type=int, default=2, help="transcript mentions needed for a word rule")
    s.add_argument("--folders", choices=("auto", "groups", "topics", "none"), default="auto",
                   help="how the plan picks folders (default: your group, else topic, else Unsorted)")

    q = commands.add_parser("search", help="find where words or phrases were said (needs transcripts)")
    q.add_argument("folder")
    q.add_argument("phrases", nargs="+")
    q.add_argument("--context", type=int, default=8, help="words shown either side of a match")

    a = commands.add_parser("apply", help="copy (or move) recordings as described in plan.csv")
    a.add_argument("folder")
    a.add_argument("--move", action="store_true", help="move instead of copy")
    a.add_argument("--dest", help=f"destination folder (default: FOLDER/{SORTED_DIRNAME})")

    u = commands.add_parser("undo", help="reverse the most recent apply")
    u.add_argument("folder")
    return parser


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    if not os.path.isdir(args.folder):
        parser.error(f"not a folder: {args.folder}")
    if args.command == "scan":
        if args.jobs < 1 or not 0 <= args.similarity <= 1 or args.min_mentions < 1:
            parser.error("--jobs and --min-mentions must be at least 1; --similarity must be between 0 and 1")
        try:
            scan(args.folder, args.listen, args.jobs, args.similarity, args.min_mentions, args.folders,
                 args.voice_threshold)
        except KeyboardInterrupt:
            print("\nStopped. Everything listened to so far is saved; scan again to continue.")
            return 130
        return 0
    if args.command == "search":
        return _search(args)
    if args.command == "apply":
        return _apply(args)
    return _undo(args)


def _search(args):
    hits = search_library(args.folder, args.phrases, args.context)
    if hits is None:
        print("No index yet. Run a scan on this folder first.")
        return 1
    if not hits:
        print("No mentions found (only recordings with a transcript file can be searched).")
        return 0
    files = len({hit["file"] for hit in hits})
    print(f"{len(hits)} mention(s) in {files} recording(s):")
    for hit in hits:
        where = format_clock(hit["start"]) if hit["start"] is not None else "untimed"
        print(f"  {hit['file']}  [{where}]  …{hit['context']}…")
    return 0


def _apply(args):
    workspace = Workspace(args.folder)
    plan_path = workspace.path(PLAN_FILENAME)
    if not os.path.isfile(plan_path):
        print("No plan yet. Run a scan on this folder first.")
        return 1
    try:
        rows = read_plan(plan_path)
    except ValueError as exc:
        print(f"{plan_path}: {exc}")
        return 2
    dest = os.path.abspath(args.dest) if args.dest else os.path.join(workspace.root, SORTED_DIRNAME)
    done = apply_plan(workspace.root, rows, dest, args.move, workspace.path(UNDO_FILENAME))
    print(f"{len(done)} file(s) {'moved' if args.move else 'copied'} into {dest}. Undo with: undo \"{args.folder}\"")
    return 0


def _undo(args):
    undone = undo_last(Workspace(args.folder).path(UNDO_FILENAME))
    if undone is None:
        print("Nothing to undo.")
        return 1
    print(f"Reversed {undone} file operation(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
