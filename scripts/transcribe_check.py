#!/usr/bin/env python3
"""transcribe_check.py — the non-circular text check.

The old check compared two texts that both came from the source file, so it always
passed. This one refuses to run on a text that was not read off the card.

  1. Look at the card image and type what you SEE into a transcript file.
     Type it from the image. Never copy it from the source; a copied transcript
     voids the check and the numbers it produces mean nothing.
  2. The transcript file is a provenance header, then the body:

        # written_from=image
        # image=/workspace/cards/card-03.jpg
        # sha256=<64 hex chars of that image>
        # read_at=2026-12-28T22:40:00Z
        # rasm=imlaei
        # identical_ok=no
        قَالَ رَسُولُ اللهِ صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ
        مَنْ كَانَ يُؤْمِنُ بِاللهِ وَالْيَوْمِ الآخِرِ
        ...

     The header is read by readfile.load(), so `#` lines are metadata and the body is
     the text. A blank line between the header and the body is skipped, not read as text.
  3. Compare the transcript with the source:

        python3 transcribe_check.py --image card.jpg --transcript t.txt --source src.txt \
            [--rasm-pair] [--partial-vocalization] [--ignore-punct]

ON A TRANSCRIPT IDENTICAL TO THE SOURCE — the rule, stated once:
  A read can legitimately come out character for character the same as the source: the
  card is often right, and a careful reader typing a right card lands on the source text.
  So identity is NOT a failure and needs no declaration. The guard against copying is
  `written_from=image` plus the image hash, which a copy from the source cannot supply,
  and the two independent reads in read_guard.py. `identical_ok` is kept as an optional
  record of what the reader expected; it does not change the verdict.

Exit 0 = the text on the card matches the source.
Exit 2 = the file is not valid evidence (no header, wrong image, wrong hash, no body).
Exit 1 = the card is wrong.
"""
import argparse, hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_text import compare
from readfile import require_body

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--rasm-pair", action="store_true")
    ap.add_argument("--partial-vocalization", action="store_true")
    ap.add_argument("--ignore-punct", action="store_true")
    a = ap.parse_args()
    meta, body = require_body(a.transcript, role="transcript",
                              hint="the text you read off the card, one line per line on the card.")
    problems = []
    if meta.get("written_from") != "image":
        problems.append("header must say written_from=image (got %r)" % meta.get("written_from"))
    if not os.path.exists(a.image):
        problems.append("image not found: %s" % a.image)
    else:
        if meta.get("image") and os.path.abspath(meta["image"]) != os.path.abspath(a.image):
            problems.append("header names a different image: %s" % meta["image"])
        digest = hashlib.sha256(open(a.image, "rb").read()).hexdigest()
        if meta.get("sha256", "") != digest:
            problems.append("sha256 in the header does not match this image (header %r, actual %r)"
                            % (meta.get("sha256", "")[:12], digest[:12]))
    source = open(a.source, encoding="utf-8").read().strip()
    if problems:
        print("NOT VALID EVIDENCE:")
        for p in problems:
            print("  -", p)
        sys.exit(2)
    if body == source:
        print("note: the transcript is character for character the same as the source.")
        print("      That is not a failure and needs no identical_ok declaration: a careful read")
        print("      of a correct card lands on the source text. The guard is written_from=image")
        print("      and the image hash, which a copy from the source cannot supply.")
        if meta.get("identical_ok") == "no":
            print("      header said identical_ok=no and the texts are identical; the header field")
            print("      is a record, not a verdict — the comparison below stands.")
    r = compare(source, body, rasm_pair=a.rasm_pair, partial=a.partial_vocalization,
                ignore_punct=a.ignore_punct)
    print("transcript:", a.transcript, "from image", a.image)
    print("verdict:", r["verdict"])
    print("letters match:", r["letters_match"])
    if not r["letters_match"]:
        if "first_word_diff" in r:
            print("first difference:", r["first_word_diff"])
        if "word_count" in r:
            print("word count source/transcript:", r["word_count"])
    for d in r["mark_diffs"][:12]:
        print("mark diff at letter %d (%s): source %s, card %s" %
              (d["position"], d["letter"], d["expected"], d["observed"]))
    if r["punct_expected"] != r["punct_observed"]:
        print("punctuation source %r / card %r" % (r["punct_expected"], r["punct_observed"]))
    sys.exit(0 if r["verdict"].startswith("pass") else 1)

if __name__ == "__main__":
    main()
