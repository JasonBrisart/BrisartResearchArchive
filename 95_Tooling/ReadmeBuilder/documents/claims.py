"""
File: documents/claims.py

Purpose
-------
Hold what a README says about the code up against what the code does, so a draft never repeats
  a claim the code contradicts and a check of an existing README reports it: that the project
  works offline while its code makes or serves network requests, that it needs only the standard
  library while it imports other packages, an environment variable the code never reads, or an
  option its command line does not declare.

Communication / relationships
-----------------------------
Imports project/scan.py (ProjectScan: touches, what the code reads, writes, and connects to,
  from project/behaviour.py; python, the imports, environment variables, and options). Imported
  by documents/check.py (code_claims, for the Drifted facts of the root README),
  documents/narrative.py (NETWORK_KINDS, and uncontradicted, so the description the README opens
  with keeps only the author's sentences the code does not contradict), and documents/readme.py
  (NETWORK_KINDS, for whether the at-a-glance table may say the project works offline).
  tests/test_narrative.py exercises both functions.

Settings / parameters
---------------------
code_claims(scan, prose) returns one sentence per contradiction, saying what the prose says and
  what the code does, with the file and line when there is one:
  - a claim to work offline (OFFLINE_CLAIM: "works offline", "no network", "air-gapped", ...)
    when non-test code makes or serves network requests, answers web requests, or sends email
    (NETWORK_KINDS); the plainest evidence is named first (NETWORK_RANK: a request, then email,
    then a server, then a route);
  - a claim to need only the standard library (STDLIB_CLAIM: "no dependencies", "standard library
    only", ...) when non-test code imports a third-party package;
  - an environment variable in a code span on a line that mentions environment variables, which
    the code never reads;
  - a long option (--name) in a code span on its own, or in a code span that starts the program,
    that the command line does not declare, or any long option for a program that reads no
    command-line arguments at all; --help is always allowed.
uncontradicted(scan, text) is text without the sentences code_claims finds a contradiction in
  (sentences end at . ! or ? followed by a capital, a backtick, an asterisk, or a bracket).

Edge cases
----------
A project with no Python modules is not checked for environment variables, and one with no run
  command, or one that reads sys.argv itself rather than through argparse, is not checked for
  options, since there is nothing to compare against. Test modules are left out of the network and import evidence, so a test that
  starts a local server does not contradict "works offline".

Known limitations
-----------------
A claim is found by its wording, so one phrased another way ("needs nothing but Python") is not
  checked. Whether a network call matters to a claim ("works offline except for --upload") is for
  the author to judge; the check reports it either way.

Examples
--------
From the folder containing run.py:

    from pathlib import Path
    from project.scan import scan_project
    from documents.claims import code_claims
    scan = scan_project(Path("/path/to/project"))
    print(code_claims(scan, "Works offline with no dependencies."))
"""

from __future__ import annotations

import re

from project.scan import ProjectScan

OFFLINE_CLAIM = re.compile(r"\b(?:works? offline|offline[- ]only|no network(?: access)?|never connects|air[- ]gapped|"
                           r"without (?:a |an )?(?:network|internet)(?: connection)?)\b", re.IGNORECASE)
STDLIB_CLAIM = re.compile(r"\b(?:standard library only|only the (?:python )?standard library|no third[- ]party|"
                          r"no (?:external )?dependencies|zero dependencies|dependency[- ]free)\b", re.IGNORECASE)
ENV_LINE = re.compile(r"environment variables?", re.IGNORECASE)
ENV_NAME = re.compile(r"`([A-Z][A-Z0-9_]{2,})`")
LONG_FLAG = re.compile(r"(?<![\w-])(--[a-z][a-z0-9-]*)\b")
NETWORK_KINDS = frozenset({"request", "serves", "route", "email"})
NETWORK_RANK = ("request", "email", "serves", "route")     # the plainest evidence first
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z`*\[])")
ALWAYS_FLAGS = frozenset({"--help"})


def code_claims(scan: ProjectScan, prose: str) -> list[str]:
    """What a README says about the code that the code itself contradicts: that it works offline while it makes or serves
    network requests, that it needs only the standard library while it imports other packages, environment variables
    it never reads, and long options its command line does not declare."""
    out = []
    network = sorted((action for action in scan.touches if action.kind in NETWORK_KINDS),
                     key=lambda action: NETWORK_RANK.index(action.kind))
    claim = OFFLINE_CLAIM.search(prose)
    if claim and network:
        first = network[0]
        where = first.function.split(":")[0] + (f":{first.line}" if first.line else "")
        what = {"request": "makes network requests", "serves": "serves network requests",
                "route": "answers web requests", "email": "sends email"}[first.kind]
        target = f" to {first.target}" if first.kind == "request" and first.target and not first.target.startswith(("@", "$")) else ""
        out.append(f"says \"{claim.group(0)}\"; the code {what}{target} ({where})")
    third_party = sorted(set(scan.python.external_imports) & scan.python.app_imports)
    claim = STDLIB_CLAIM.search(prose)
    if claim and third_party:
        out.append(f"says \"{claim.group(0)}\"; the code imports " + ", ".join(third_party))
    if scan.python.modules:
        named = sorted({name for line in prose.splitlines() if ENV_LINE.search(line) for name in ENV_NAME.findall(line)})
        unread = [name for name in named if name not in set(scan.python.env_vars)]
        if unread:
            out.append("names the environment variable" + ("s " if len(unread) > 1 else " ") + ", ".join(unread)
                       + ", which the code never reads")
    declared = {flag for option in scan.python.options for flag in option.flags}
    if (declared or not scan.has_command_line) and scan.run_command:     # a program that reads no arguments has no options
        mentioned = set()
        for span in re.findall(r"`([^`\n]+)`", prose):
            if re.fullmatch(r"--[a-z][a-z0-9-]*", span) or span.startswith(scan.run_command + " "):
                mentioned.update(LONG_FLAG.findall(span))
        unknown = sorted(mentioned - declared - ALWAYS_FLAGS)
        if unknown:
            out.append("mentions " + ", ".join(unknown) + ", which the command line does not declare")
    return out


def uncontradicted(scan: ProjectScan, text: str) -> str:
    """text without the sentences that claim something the code contradicts; "" when none is left."""
    sentences = SENTENCE_END.split(text.strip())
    kept = [sentence for sentence in sentences if not code_claims(scan, sentence)]
    return " ".join(kept) if len(kept) < len(sentences) else text
