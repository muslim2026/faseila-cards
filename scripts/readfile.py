#!/usr/bin/env python3
"""readfile.py — one parser for every read file in this package.

A read file is a provenance header, then the body: the text you read off the card,
one line per line on the card.

    # written_from=image
    # image=examples/route-a/final-08-ayah-2-152.jpg
    # sha256=f97e5548...
    # read_at=2026-12-29T00:20:00Z
    # zoom=7
    # rasm=imlaei
    فَاذْكُرُونِي
    أَذْكُرُكُمْ

Rules this module enforces, so no tool has to guess:

  * a header line is `#`, a key, `=`, a value; the header ends at the first line that is not one;
  * blank lines between the header and the body belong to neither: they are skipped, never
    read as text (a blank line used to end the header early and turn the rest of the header
    into body text);
  * everything after the first body line is body, `#` lines included — a note inside the text
    stays text;
  * a file with no header at all is all body. Allowed for source files, refused for transcripts;
  * a file with a header and no body is refused by require_body() with exit code 2 and a message
    saying what to add. A missing body is a broken file, not a wrong card, so it must never be
    reported as a check failure.

Why this exists: trace_check.py used to read a whole read file as text, so the sha256 and the
read_at date in the header were scanned as citation numbers and a correct citation failed.
Numbers are only ever read from the body now.
"""
import re
import sys

HEADER = re.compile(r"^#\s*([a-z0-9_]+)\s*=\s*(.*)$")

# the citation is printed between square brackets on every card in this package
CITATION = re.compile(r"\[([^\[\]]+)\]")


def load(path):
    """(meta, body) for a read file. Never raises on a well-formed file with no body."""
    meta, body = {}, []
    with open(path, encoding="utf-8") as fh:
        for line in fh.read().splitlines():
            if not body:
                if not line.strip():
                    continue
                m = HEADER.match(line.strip())
                if m:
                    meta[m.group(1)] = m.group(2).strip()
                    continue
            body.append(line)
    return meta, "\n".join(body).strip()


def require_body(path, role="read file", hint=None):
    """The body of a read file, or exit 2 with a message naming what is missing.

    Exit 2 means 'not valid evidence', the same code the other guards use for a broken
    file — never 1, which means 'the card is wrong'.
    """
    meta, body = load(path)
    if body:
        return meta, body
    sys.stderr.write("%s has no body: %s\n" % (role, path))
    if meta:
        sys.stderr.write("  its header has: %s\n" % ", ".join(sorted(meta)))
        sys.stderr.write("  the header is read, then the body starts on the next line.\n")
    else:
        sys.stderr.write("  the file has no header block either.\n")
    sys.stderr.write("  add the body: %s\n" %
                     (hint or "the text you read off the card, one line per line on the card."))
    sys.exit(2)


def citation(body):
    """The citation line inside a body, and how it was found.

    The card prints the citation in square brackets, so the bracketed run is taken first.
    A body with no brackets falls back to its last non-empty line, which is where the
    citation sits in every layout in this package. Header fields are never searched.
    """
    m = CITATION.search(body)
    if m:
        return m.group(0), "bracketed run"
    lines = [l for l in body.splitlines() if l.strip()]
    if lines:
        return lines[-1], "last line (no brackets in the body)"
    return "", "empty body"
