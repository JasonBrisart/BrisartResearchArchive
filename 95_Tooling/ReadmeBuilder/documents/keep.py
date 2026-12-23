"""
File: documents/keep.py

Purpose
-------
Carry hand-written text from an existing README.md into the next draft. Text the author wraps
  in a keep marker is copied into the draft unchanged, under the same section heading it sat
  under, so regenerating a README no longer means re-merging every edit by hand.

Communication / relationships
-----------------------------
Imports nothing from the application. Imported by documents/readme.py (kept_blocks and place,
  for the project draft), documents/folders.py (kept_blocks, for folder drafts), and
  documents/check.py (kept_blocks, whose problems the README check reports), and documents/build.py
  (dropped, for the warning before a run would lose kept text).
  tests/test_keep.py exercises it directly and through create_readme_draft.

Settings / parameters
---------------------
A block starts with a line holding only <!-- readmebuilder:keep --> or
  <!-- readmebuilder:keep NAME --> (NAME: letters, digits, ., _, -) and ends with a line holding
  only <!-- readmebuilder:end -->. Both markers stay in the kept text, so the next regeneration
  finds the block again. kept_blocks(text) returns (blocks, problems): KeptBlock(name, section,
  text, line) for every closed block, in order, where section is the title of the nearest level-2
  heading above it ("" before the first one), and problems as sentences. place(sections, blocks)
  appends each block to the end of the section with the same title and returns the blocks it
  could not place. dropped(old_text, new_text) names the closed blocks of old_text whose text
  new_text does not carry unchanged; documents/build.py uses it to warn before a run would lose
  one.

Edge cases
----------
Markers inside fenced code blocks are text, not markers, so a README can show how to use them.
  A block opened inside another, an end marker with no open block, and a block never closed are
  problems: the unclosed or nested block is not kept, so nothing is copied by guesswork. A block
  under a section the person left out of this draft is not placed and is reported. A block
  under a heading that is not a standard section is placed at the end of the draft under that
  heading. A block before the first section goes right after the contents line.

Known limitations
-----------------
Placement is by section title: a kept block moves with its section, and two blocks in one
  section keep their order but always come after the generated text. Folder drafts place every
  kept block at their end.

Examples
--------
From the folder containing run.py:
    from documents.keep import kept_blocks
    text = "## Usage\\n\\n<!-- readmebuilder:keep ci -->\\nRun it in CI.\\n<!-- readmebuilder:end -->\\n"
    blocks, problems = kept_blocks(text)
    print(blocks[0].name, blocks[0].section, problems)
"""

from __future__ import annotations

from dataclasses import dataclass
import re

START = re.compile(r"^\s*<!--\s*readmebuilder:keep(?:\s+([\w.-]+))?\s*-->\s*$")
END = re.compile(r"^\s*<!--\s*readmebuilder:end\s*-->\s*$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


@dataclass(frozen=True)
class KeptBlock:
    name: str
    section: str
    text: str
    line: int


def kept_blocks(text: str) -> tuple[tuple[KeptBlock, ...], tuple[str, ...]]:
    blocks: list[KeptBlock] = []
    problems: list[str] = []
    section, fence = "", ""
    current: list[str] | None = None
    opened = (0, "", "")
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if marker and (not fence or marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence)):
            fence = "" if fence else marker.group(1)
        elif not fence and START.match(line):
            if current is not None:
                problems.append(f"line {number}: a keep block starts inside the block opened on line {opened[0]}; "
                                f"neither is kept")
                current = None
                opened = (-1, "", "")
                continue
            if opened[0] == -1:
                opened = (0, "", "")
            current = []
            opened = (number, START.match(line).group(1) or "", section)
        elif not fence and END.match(line):
            if current is None:
                if opened[0] != -1:
                    problems.append(f"line {number}: an end marker with no keep block open")
                opened = (0, "", "")
                continue
            current.append(line)
            blocks.append(KeptBlock(opened[1] or f"line {opened[0]}", opened[2], "\n".join(current), opened[0]))
            current = None
            continue
        elif not fence and current is None and line.startswith("## "):
            section = line[3:].strip()
        if current is not None:
            current.append(line)
    if current is not None:
        problems.append(f"line {opened[0]}: the keep block opened here is never closed; it is not kept")
    return tuple(blocks), tuple(problems)


def place(sections: list[tuple[str, list[str]]], blocks) -> tuple[str, ...]:
    """Append each block to its section's body in place; return the blocks that could not be placed."""
    titles = [title for title, _body in sections]
    unplaced = []
    for block in blocks:
        if block.section in titles:
            sections[titles.index(block.section)][1].append(block.text)
        elif block.section == "":
            sections.insert(0, ("", [block.text]))
            titles.insert(0, "")
        else:
            unplaced.append(block)
    return tuple(unplaced)


def dropped(old_text: str, new_text: str) -> tuple[str, ...]:
    """The names of the closed keep blocks in old_text whose text new_text does not carry unchanged."""
    carried = {block.text for block in kept_blocks(new_text)[0]}
    return tuple(block.name for block in kept_blocks(old_text)[0] if block.text not in carried)
