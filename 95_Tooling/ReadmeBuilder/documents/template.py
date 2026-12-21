"""
File: documents/template.py

Purpose
-------
Lay a project README draft out in a template the author supplies, for a project that must match
  a house layout (a journal's software-availability page, a department's README format) while
  keeping ReadmeBuilder's content. The template decides where each part goes; ReadmeBuilder still
  writes every part. The Brisart README Standard is unchanged and stays the measure: the README
  check still reports a standard section a template leaves out.

Communication / relationships
-----------------------------
Imports documents/standard.py (PROJECT_SECTIONS). Imported by documents/readme.py
  (load_template, render), documents/preferences.py (load_template, to check a template named
  in saved settings), cli.py through ReadmeOptions, and tests/test_template.py.

Settings / parameters
---------------------
A template is UTF-8 Markdown with placeholders in double braces. {{title}} is the "# name"
  line, {{byline}} the version, author, and affiliation line, {{contents}} the contents line,
  {{section: NAME}} one standard section with its "## NAME" heading (NAME as in the standard,
  any case), and {{sections}} every included section not placed by name, in the chosen order.
  Everything else is copied as written. load_template(path) reads one, refusing a file over
  MAX_TEMPLATE_BYTES (256 KB) or one that is not UTF-8. placeholders(text) lists the
  placeholders a template uses and raises ValueError for one it does not know. render(text,
  title, byline, contents, sections) fills them, where sections maps each included title to its
  rendered text.

Edge cases
----------
A section the person left out, or one the template names twice, renders as nothing at its
  second and later places. A template without {{sections}} drops every section it does not
  name, and the contents line then links only the sections that appear. Runs of more than one
  blank line are reduced to one. The draft's first-line comment is always added above the
  template's text, so a published template draft is still recognised.

Known limitations
-----------------
There are no conditionals, loops, or escapes: a template cannot write a literal {{title}}.

Examples
--------
From the folder containing run.py:
    from documents.template import placeholders
    print(placeholders("{{title}}\\n\\n{{section: Usage}}\\n\\n{{sections}}\\n"))
"""

from __future__ import annotations

from pathlib import Path
import re

from documents.standard import PROJECT_SECTIONS

MAX_TEMPLATE_BYTES = 256_000
PLACEHOLDER = re.compile(r"\{\{\s*([^{}]*?)\s*\}\}")
FIXED = ("title", "byline", "contents", "sections")
TITLES = {section.title.lower(): section.title for section in PROJECT_SECTIONS}


def load_template(path: str | Path) -> str:
    path = Path(path).expanduser()
    try:
        if path.stat().st_size > MAX_TEMPLATE_BYTES:
            raise ValueError(f"Template is larger than {MAX_TEMPLATE_BYTES:,} bytes: {path}")
        text = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"Template is not UTF-8 text: {path}") from None
    except OSError as exc:
        raise ValueError(f"Template cannot be read: {path} ({exc.strerror or exc})") from None
    placeholders(text)
    return text


def _key(raw: str) -> str:
    lowered = raw.lower()
    if lowered in FIXED:
        return lowered
    if lowered.startswith("section:"):
        name = lowered.split(":", 1)[1].strip()
        if name in TITLES:
            return "section:" + TITLES[name]
    raise ValueError(f"Unknown template placeholder {{{{{raw}}}}}; use title, byline, contents, sections, "
                     "or section: NAME with a standard section name")


def placeholders(text: str) -> tuple[str, ...]:
    return tuple(_key(match.group(1)) for match in PLACEHOLDER.finditer(text))


def named_sections(text: str) -> tuple[str, ...]:
    """The standard sections a template places by name, in template order."""
    return tuple(key.split(":", 1)[1] for key in placeholders(text) if key.startswith("section:"))


def placed_sections(text: str, selected) -> tuple[str, ...]:
    """The included sections that appear in the rendered draft, in the order they appear."""
    keys = placeholders(text)
    named = set(named_sections(text))
    out: list[str] = []
    for key in keys:
        if key == "sections":
            out += [title for title in selected if title not in named and title not in out]
        elif key.startswith("section:"):
            title = key.split(":", 1)[1]
            if title in selected and title not in out:
                out.append(title)
    return tuple(out)


def render(text: str, title: str, byline: str, contents: str, sections: dict[str, str]) -> str:
    named = set(named_sections(text))
    used: set[str] = set()

    def fill(match: re.Match) -> str:
        key = _key(match.group(1))
        if key == "title":
            return title
        if key == "byline":
            return byline
        if key == "contents":
            return contents
        if key == "sections":
            rest = [body for name, body in sections.items() if name not in named and name not in used]
            used.update(name for name in sections if name not in named)
            return "\n\n".join(rest)
        name = key.split(":", 1)[1]
        if name in used or name not in sections:
            return ""
        used.add(name)
        return sections[name]

    filled = PLACEHOLDER.sub(fill, text)
    return re.sub(r"\n{3,}", "\n\n", filled).strip("\n") + "\n"
