#!/usr/bin/env python3
"""linkcheck.py — every path a file names must exist.

The package is read by people who follow its references: "the example is at
examples/route-b/03-bukhari-6018.jpg" is a promise. A promise pointing at nothing is a
packaging defect, and it survived several rounds because nothing checked it.

  python3 scripts/linkcheck.py            # report and exit 1 if anything is missing
  python3 scripts/linkcheck.py --table    # the same, as a table: path, exists, referenced by

What counts as a reference:
  a token that starts with one of the package's top-level folders (assets, evals, examples,
  ledger, prompts, references, scripts, transcripts) and looks like a path. Placeholders are
  skipped: a token holding `<`, `*`, `…`, `{` or `}` is a template, not a path, and so is a
  token that names a folder only (it ends with `/`).

Absolute local paths (/workspace, /downloads, /home, /tmp) are reported as failures too: a
public package carries none, and a path from the author's machine is a broken link for
everyone else.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPS = ("assets", "evals", "examples", "ledger", "prompts", "references", "scripts", "transcripts")
TEXT = (".md", ".txt", ".json", ".py")
TOKEN = re.compile(r"(?<![\w/.-])((?:%s)/[^\s)\"'`\],;:]+)" % "|".join(TOPS))
BARE = re.compile(r"(?<![\w/.-])([A-Za-z0-9_][\w-]*\.(?:png|jpe?g|json|py|ttf|md|txt))(?![ \w/.-])")
ABS = re.compile(r"(?<![\w.-])(/(?:workspace|downloads|home|tmp|Users)/[^\s)\"'`\],;]*)")
SKIP_DIRS = {"__pycache__", ".git"}

# names that appear in usage examples and docstrings as shapes to fill, not as files:
# "measure.py card.jpg --text-box …" names no card. Listed here so the check stays exact.
PLACEHOLDER = {"card.jpg", "card.txt", "card.json", "card-fixed.jpg", "card-glyph.jpg",
               "src.txt", "t.txt", "meta.json", "a.json", "in.png", "out.jpg", "blank.txt",
               "empty.txt", "muted-light.png", "x7-attr.png", "x7-khayran.png",
               "grading.json", "aggregate_benchmark.py", "final-10-x.jpg"}


def walk():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(TEXT):
                yield os.path.join(base, f)


def clean(tok):
    """a trailing fragment is an anchor into the file, not part of its path."""
    tok = tok.split("#", 1)[0]
    return tok.rstrip(".,;:،؛")


def main():
    table = "--table" in sys.argv
    refs, missing, absolutes = {}, [], []
    names = {}
    for path in walk():
        rel = os.path.relpath(path, ROOT)
        try:
            text = open(path, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        for m in TOKEN.finditer(text):
            tok = clean(m.group(1))
            if any(c in tok for c in "<>*…{}") or tok.endswith("/"):
                continue
            refs.setdefault(tok, set()).add(rel)
        for m in ABS.finditer(text):
            absolutes.append((m.group(1), rel))

    for tok in sorted(refs):
        if not os.path.exists(os.path.join(ROOT, tok)):
            missing.append(tok)

    # a bare filename (no folder) is a reference too: a README named a comparison image at
    # the package root that did not exist, and the folder-prefixed pattern could not see it.
    # PLACEHOLDER holds the names that are examples in usage text, not references.
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            names.setdefault(f, []).append(os.path.relpath(os.path.join(base, f), ROOT))
    for path in walk():
        rel = os.path.relpath(path, ROOT)
        try:
            text = open(path, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        for m in BARE.finditer(text):
            name = m.group(1)
            if name in PLACEHOLDER:
                continue
            if name in names:
                refs.setdefault(name, set()).add(rel)
                continue
            missing.append(name)
            refs.setdefault(name, set()).add(rel)

    if table:
        print("%-52s %-8s %s" % ("path", "exists", "referenced by"))
        for tok in sorted(refs):
            ok = os.path.exists(os.path.join(ROOT, tok)) or tok in names
            print("%-52s %-8s %s" % (tok, "yes" if ok else "NO",
                                     ", ".join(sorted(refs[tok])[:3])))
    for tok in missing:
        print("MISSING: %s   (named in %s)" % (tok, ", ".join(sorted(refs[tok]))))
    for a, rel in absolutes:
        print("ABSOLUTE PATH: %s   (in %s)" % (a, rel))
    print("\n%d references, %d missing, %d absolute paths." % (len(refs), len(missing), len(absolutes)))
    sys.exit(0 if not missing and not absolutes else 1)


if __name__ == "__main__":
    main()
