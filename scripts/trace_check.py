#!/usr/bin/env python3
"""trace_check.py — check the citation line printed on the card against the source record.

The citation is what the model gets wrong most often, and it used to have no automated
check at all: it was read by eye. This compares two things that must match exactly.

  # the normal call: the expected citation lives in meta.json under text.trace
  python3 trace_check.py --expected-meta examples/route-a/<card>.meta.json \
                         --observed-file transcripts/<card>.trace.txt --muwqaf yes

  # or pass both citations as text
  python3 trace_check.py --expected "[رَوَاهُ الْبُخَارِيُّ ١٢٧]" \
                         --observed "[رَوَاهُ الْبُخَارِيُّ ١٢٧ مَوْقُوفًا]"

Checks:
  numbers   every digit run, Arabic-Indic folded to ASCII: ٦٠١٨ == 6018.
            A number on the card that the source record does not have = fail.
  book      the letters of the book name, with the formula words removed:
            رواه / أخرجه / من حديث / بنحوه / موقوفا …
  muwqaf    «مَوْقُوفًا» must be present for a Companion's saying and absent otherwise.

WHAT IS READ, AND WHAT IS NOT (this used to be the bug):
  both files are read through readfile.load(), so the provenance header — `# sha256=…`,
  `# read_at=2026-12-29T00:20:00Z` — is metadata and never text. The citation is then taken
  from the body: the bracketed run `[…]` the card prints, else the body's last line. Before
  this, the sha256 and the date were scanned as numbers, so a correct citation failed.

  A file with a header and no body is exit 2 ("not valid evidence") with a message saying
  what to add. A missing body is a broken file, not a wrong citation, and must never read
  as a failure of the card.

  WHERE THE EXPECTED CITATION COMES FROM — this used to be a dead end. `--expected-file`
  pointed at a source file, and a source file is the hadith or the verse: it has no citation
  line, so the check compared a citation against a whole text and failed. The expected side is
  now read from the card's own record, in this order:
    --expected-meta <card>.meta.json   -> text.trace        (the normal call)
    --expected "<citation>"            -> inline
    --expected-file <file>             -> the body's citation, and REFUSED with exit 2 when
                                          the body holds no bracketed citation and looks like
                                          a whole text, with a message saying where to get it.

Exit 0 = pass, 1 = the citation is wrong, 2 = the file is not valid evidence.
"""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) or ".")
from verify_text import letters
from readfile import require_body, citation, CITATION

# whole words only. Stripping these as substrings ate letters out of book names
# («مسلم» became «سلم»); a token that is exactly a formula word is dropped, nothing else.
FORMULA = ["رواه", "أخرجه", "اخرجه", "من", "حديث", "بنحوه", "موقوفا", "مرفوعا", "متفق",
           "عليه", "صلى", "الله", "وسلم", "حدثنا", "حدثني", "قال"]
NUM_FOLD = {chr(0x0660 + i): str(i) for i in range(10)}
NUM_FOLD.update({chr(0x06F0 + i): str(i) for i in range(10)})

def numbers(s):
    out, cur = [], ""
    for ch in s:
        if ch in NUM_FOLD:
            cur += NUM_FOLD[ch]
        elif ch.isdigit():
            cur += ch
        else:
            if cur:
                out.append(cur); cur = ""
    if cur:
        out.append(cur)
    return out

def book_tokens(s):
    """the citation as a list of normalised words, formula words dropped whole.

    Word-level matching keeps «مسلم» intact while dropping the «مِنْ» before it.
    """
    out = []
    for raw in s.split():
        t = "".join(ch for ch in letters(raw) if not ch.isdigit())
        if not t:
            continue
        if t in FORMULA:
            continue
        out.append(t)
    return out

def from_meta(path):
    """the expected citation as recorded in the card's meta.json."""
    import json
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    trace = (d.get("text") or {}).get("trace")
    if not trace:
        sys.stderr.write("%s has no text.trace: the card's record must hold the citation it printed.\n" % path)
        sys.exit(2)
    return trace, "meta.json text.trace"


def side(text, path, role, hint):
    """the citation text of one side, header stripped. inline text has no header."""
    if text is not None:
        return text, "inline argument"
    _, body = require_body(path, role=role, hint=hint)
    line, how = citation(body)
    return line, how

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--expected"); ap.add_argument("--expected-file")
    ap.add_argument("--expected-meta", help="card meta.json; the expected citation is read from text.trace")
    ap.add_argument("--observed"); ap.add_argument("--observed-file")
    ap.add_argument("--muwqaf", choices=["yes", "no"], default=None,
                    help="is the text a Companion's saying (mawqaf)?")
    a = ap.parse_args()
    if a.expected_meta:
        exp, how_e = from_meta(a.expected_meta)
    else:
        exp, how_e = side(a.expected, a.expected_file, "expected trace file",
                          "the citation line of the source record, e.g. [رَوَاهُ الْبُخَارِيُّ ١٢٧]. "
                          "A source file is the text, not the citation: use --expected-meta "
                          "<card>.meta.json, or pass --expected \"<citation>\"")
        # a source body is a whole text, not a citation: refuse it instead of comparing
        # a citation against a hadith and calling the card wrong
        if not CITATION.search(exp) and len(exp.split()) > 6:
            sys.stderr.write("this expected file holds a text, not a citation: %s\n" % a.expected_file)
            sys.stderr.write("  a source file has no citation line. The citation is in the card's record:\n")
            sys.stderr.write("    --expected-meta examples/route-a/<card>.meta.json\n")
            sys.stderr.write("  or pass it inline: --expected \"[رَوَاهُ الْبُخَارِيُّ ١٢٧]\"\n")
            sys.exit(2)
    obs, how_o = side(a.observed, a.observed_file, "observed trace file",
                      "the citation line you read off the card, inside its brackets, "
                      "e.g. [رَوَاهُ الْبُخَارِيُّ ١٢٧ مَوْقُوفًا]")
    ne, no = numbers(exp), numbers(obs)
    be, bo = book_tokens(exp), book_tokens(obs)
    muw_e = "موقوف" in letters(exp)
    muw_o = "موقوف" in letters(obs)
    checks = {
        "numbers_match": ne == no,
        "book_match": be == bo,
        "muwqaf_match": (a.muwqaf is None) or (muw_o == (a.muwqaf == "yes")),
        "muwqaf_matches_source": muw_o == muw_e,
    }
    print("expected: %s   (%s)" % (exp.strip(), how_e))
    print("on card : %s   (%s)" % (obs.strip(), how_o))
    print("numbers  source %s / card %s  %s" % (ne, no, "ok" if checks["numbers_match"] else "FAIL"))
    print("book     source %r / card %r  %s" % (be, bo, "ok" if checks["book_match"] else "FAIL"))
    print("موقوفًا %s  %s" % ("present" if muw_o else "absent",
                              "ok" if checks["muwqaf_matches_source"] else "FAIL (the source %s it)"
                              % ("has" if muw_e else "does not have")))
    ok = all(checks.values())
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
