#!/usr/bin/env python3
"""read_guard.py — two independent reads of the image, each checked against the source.

WHAT THIS CANNOT DO, said first: there is no Arabic OCR here (tesseract is installed with
the English model only). So no script in this package can read the card for you. What this
tool does is make the reading discipline mechanical instead of hopeful:

  * it reads both files through readfile.load(), so a header is metadata and never text;
  * it demands TWO read files, each with its own provenance header (its own image hash and
    its own read time), because one read is a transcription and two reads are a check;
  * it compares each read with the source, letter by letter and mark by mark;
  * it refuses the pair when both reads are byte-identical to the source and neither header
    asserts `independent=yes` with a path to the zoomed crops — that pattern is copying,
    and copying is what `transcribe_check.py` was silently rewarding.

  python3 read_guard.py --image card.jpg --source src.txt \
      --read1 transcripts/card.read1.txt --read2 transcripts/card.read2.txt [--partial-vocalization]

Each read file:
    # written_from=image
    # image=card.jpg
    # sha256=...
    # read_at=2026-12-28T23:30:00Z
    # zoom=7
    # crops=/downloads/x7-attr.png,/downloads/x7-khayran.png
    # independent=yes
    <the text you read>

Exit 0 = both reads pass, 2 = the pair is not valid evidence, 1 = a read disagrees with the source.
"""
import argparse, hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_text import compare
from readfile import require_body

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--read1", required=True); ap.add_argument("--read2", required=True)
    ap.add_argument("--partial-vocalization", action="store_true")
    a = ap.parse_args()
    source = open(a.source, encoding="utf-8").read().strip()
    digest = hashlib.sha256(open(a.image, "rb").read()).hexdigest()
    problems, results = [], []
    for name, path in (("read1", a.read1), ("read2", a.read2)):
        meta, body = require_body(path, role=name,
                                  hint="the text you read off the card, one line per line on the card.")
        if meta.get("written_from") != "image":
            problems.append("%s: header must say written_from=image" % name)
        if meta.get("sha256", "") != digest:
            problems.append("%s: sha256 does not match this image" % name)
        try:
            if float(meta.get("zoom", "0")) < 7:
                problems.append("%s: zoom must be at least 7" % name)
        except ValueError:
            problems.append("%s: zoom missing" % name)
        results.append((name, body, meta))
    if len(results) == 2 and results[0][1] == results[1][1] == source:
        if not all(m.get("independent") == "yes" and m.get("crops") for _, _, m in results):
            problems.append("both reads are identical to the source: that is the copying pattern. "
                            "If you really did read the image twice, say independent=yes and give "
                            "the crop paths in both headers; otherwise the check is void")
    if problems:
        print("NOT VALID EVIDENCE:")
        for p in problems:
            print("  -", p)
        sys.exit(2)
    ok = True
    for name, body, _ in results:
        r = compare(source, body, partial=a.partial_vocalization)
        print("%s: %s" % (name, r["verdict"]))
        if not r["verdict"].startswith("pass"):
            ok = False
            if "first_word_diff" in r:
                print("   first difference:", r["first_word_diff"])
            for d in r["mark_diffs"][:6]:
                print("   mark diff at %s: source %s, read %s" % (d["letter"], d["expected"], d["observed"]))
    print("two independent reads, both against the source:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
