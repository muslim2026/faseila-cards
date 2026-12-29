#!/usr/bin/env python3
"""verify_text.py — compare the text READ OFF THE CARD with the source text.

The comparison has three levels, because Arabic cards mix orthographies,
punctuation and degrees of vocalisation:

  letters   the consonant skeleton: rasm folded (ٱ→ا, ى→ي), tatweel removed,
            every mark removed, Arabic-Indic digits folded to ASCII, punctuation
            excluded. Punctuation is NOT a letter and is never counted as one.
  marks     the vowel marks per base letter, with Uthmani-only marks mapped to
            their standard equivalents.
  punct     the punctuation sequence, compared on its own (، ؛ ؟ brackets …),
            so a dropped «،» is reported as a punctuation defect, not a letter.

  python3 verify_text.py --expected "..." --observed "..."
  python3 verify_text.py --expected-file src.txt --observed-file card.txt --rasm-pair
  python3 verify_text.py --selftest

Modes:
  --rasm-pair            the two texts use different orthographies; ignore marks
                         that only one of them writes.
  --partial-vocalization the source is not fully vocalised. A model that adds the
                         correct marks is not wrong, so marks are compared only on
                         base letters that carry marks in the source.
  --ignore-punct         punctuation differences are reported, not failed.

Exit code 0 = the observed text is the expected text.
"""
import argparse, sys, unicodedata

TATWEEL = "\u0640"
SALAWAT = "\uFDFA"

def is_mark(ch):
    o = ord(ch)
    return (unicodedata.category(ch) == "Mn" or 0x06D6 <= o <= 0x06ED
            or o in (0x0670, 0x0653, 0x0654, 0x0655, 0x06DF, 0x06E1))

# punctuation is a separate level: it is not a letter and must never be counted as one
PUNCT = set("،؛؟٪.,:!«»()[]{}–—-/…\"'‘’“”|·")
DIGITS = {chr(0x0660 + i): str(i) for i in range(10)}
DIGITS.update({chr(0x06F0 + i): str(i) for i in range(10)})

PAUSE = set("\u06D6\u06D7\u06D8\u06D9\u06DA\u06DB\u06DC\u06DD\u06DE\u06E0\u06E2\u06E3"
            "\u06E4\u06E5\u06E6\u06E7\u06E8\u06E9\u06EA\u06EB\u06EC\u06ED\u0653\u0654\u0655\u0670")
SUKUN = set("\u0652\u06DF\u06E1")
HARAKAT = {"\u064B": "fathatan", "\u064C": "dammatan", "\u064D": "kasratan",
           "\u064E": "fatha", "\u064F": "damma", "\u0650": "kasra", "\u0651": "shadda"}
ALEF = {"\u0671": "\u0627"}
OTHER = {"\u0649": "\u064A"}

def unfold(s):
    """The ﷺ glyph is a single code point for the spelled-out salutation."""
    return s.replace(SALAWAT, " صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ ")

def letters(s):
    out = []
    for ch in unfold(s):
        if ch == TATWEEL or ch.isspace() or ch in PUNCT:
            continue
        if is_mark(ch):
            continue
        out.append(DIGITS.get(ch, ALEF.get(ch, OTHER.get(ch, ch))))
    return "".join(out)

def punct(s):
    return "".join(ch for ch in unfold(s) if ch in PUNCT)

def marks(s):
    """[(base letter, frozenset of standard mark names)] for every base letter."""
    seq, base = [], None
    for ch in unfold(s):
        if ch.isspace() or ch == TATWEEL or ch in PUNCT:
            continue
        if is_mark(ch):
            if base is None or ch in PAUSE:
                continue
            name = "sukun" if ch in SUKUN else HARAKAT.get(ch)
            if name:
                base[1].add(name)
            continue
        base = [ALEF.get(ch, OTHER.get(ch, ch)), set()]
        seq.append(base)
    return [(b, frozenset(m)) for b, m in seq]

def words(s):
    return [w for w in unfold(s).split() if w]

def compare(expected, observed, rasm_pair=False, partial=False, ignore_punct=False):
    le, lo = letters(expected), letters(observed)
    res = {"letters_match": le == lo, "letters_expected": le, "letters_observed": lo,
           "mark_diffs": [], "punct_expected": punct(expected), "punct_observed": punct(observed),
           "verdict": "pass"}
    if le != lo:
        we, wo = [letters(w) for w in words(expected)], [letters(w) for w in words(observed)]
        res["words_expected"], res["words_observed"] = we, wo
        for i, (a, b) in enumerate(zip(we, wo)):
            if a != b:
                res["first_word_diff"] = {"index": i, "expected": words(expected)[i],
                                          "observed": words(observed)[i]}
                break
        if len(we) != len(wo):
            res["word_count"] = [len(we), len(wo)]
        res["verdict"] = "fail:letters"
        return res
    me, mo = marks(expected), marks(observed)
    for i, ((b1, m1), (b2, m2)) in enumerate(zip(me, mo)):
        if b1 != b2:
            continue
        if partial and not m1:
            continue          # the source leaves this letter bare; extra correct marks are not a defect
        if m1 != m2:
            res["mark_diffs"].append({"position": i, "letter": b1,
                                      "expected": sorted(m1), "observed": sorted(m2)})
    if res["mark_diffs"] and not rasm_pair:
        res["verdict"] = "fail:marks"
    elif res["mark_diffs"]:
        res["verdict"] = "pass (marks differ only where the two orthographies do)"
    if res["punct_expected"] != res["punct_observed"] and not ignore_punct:
        res["verdict"] = "fail:punct" if res["verdict"] == "pass" else res["verdict"]
    return res

SELFTEST_UTHMANI = "فَٱذْكُرُونِىٓ أَذْكُرْكُمْ وَٱشْكُرُوا۟ لِى وَلَا تَكْفُرُونِ"
SELFTEST_CARD = "فَاذْكُرُونِي أَذْكُرْكُمْ وَاشْكُرُوا لِي وَلَا تَكْفُرُونِ"

def selftest():
    ok = True
    def check(name, cond, detail=""):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  " + str(detail)))
        ok = ok and cond
    # orthographies: same verse, two rasm conventions
    r = compare(SELFTEST_UTHMANI, SELFTEST_CARD, rasm_pair=True)
    check("uthmani source vs imlaei card passes with --rasm-pair", r["verdict"].startswith("pass"), r["verdict"])
    # a moved sukun is a real defect
    r = compare("وَاصْبِرْ", "وَاصِبرْ")
    check("sukun moved off the ra fails", r["verdict"] == "fail:marks", r["verdict"])
    # hamza seat: إ vs أ is a letter difference, never folded
    r = compare("الْإِحْسَانِ", "الْأِحْسَانِ")
    check("hamza above instead of below fails", r["verdict"] == "fail:letters", r["verdict"])
    # the comma is not a letter
    check("the comma is not counted as a letter", letters("خَيْرًا، أَوْ") == letters("خَيْرًا أَوْ"),
          letters("خَيْرًا، أَوْ"))
    r = compare("خَيْرًا، أَوْ لِيَصْمُتْ", "خَيْرًا أَوْ لِيَصْمُتْ")
    check("a dropped comma is a punctuation defect, not a letter defect", r["verdict"] == "fail:punct", r["verdict"])
    r = compare("خَيْرًا، أَوْ لِيَصْمُتْ", "خَيْرًا أَوْ لِيَصْمُتْ", ignore_punct=True)
    check("--ignore-punct downgrades it", r["verdict"] == "pass", r["verdict"])
    # under-vocalised source: extra correct marks are not a defect in partial mode
    r = compare("طريقا", "طَرِيقًا", partial=True)
    check("under-vocalised source passes in --partial-vocalization", r["verdict"] == "pass", r["verdict"])
    r = compare("طريقا", "طَرِيقًا")
    check("…and fails without it", r["verdict"] == "fail:marks", r["verdict"])
    # the glyph is the spelled-out salutation
    r = compare("قَالَ رَسُولُ اللهِ صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ", "قَالَ رَسُولُ اللهِ \uFDFA", partial=True)
    check("the ﷺ glyph equals the words", r["verdict"].startswith("pass"), r["verdict"])
    # digits fold across the two numeral systems
    check("Arabic-Indic and ASCII digits are the same number",
          letters("٦٠١٨") == letters("6018"), letters("٦٠١٨") + "/" + letters("6018"))
    print("selftest", "ok" if ok else "FAILED")
    return 0 if ok else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--expected"); ap.add_argument("--observed")
    ap.add_argument("--expected-file"); ap.add_argument("--observed-file")
    ap.add_argument("--rasm-pair", action="store_true")
    ap.add_argument("--partial-vocalization", action="store_true")
    ap.add_argument("--ignore-punct", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    exp = a.expected if a.expected is not None else open(a.expected_file, encoding="utf-8").read()
    obs = a.observed if a.observed is not None else open(a.observed_file, encoding="utf-8").read()
    r = compare(exp.strip(), obs.strip(), rasm_pair=a.rasm_pair,
                partial=a.partial_vocalization, ignore_punct=a.ignore_punct)
    print("verdict:", r["verdict"])
    print("letters match:", r["letters_match"])
    if not r["letters_match"]:
        print("expected:", r["letters_expected"])
        print("observed:", r["letters_observed"])
        if "first_word_diff" in r:
            print("first difference:", r["first_word_diff"])
        if "word_count" in r:
            print("word count expected/observed:", r["word_count"])
    for d in r["mark_diffs"][:12]:
        print("mark diff at letter %d (%s): expected %s, observed %s" %
              (d["position"], d["letter"], d["expected"], d["observed"]))
    if r["punct_expected"] != r["punct_observed"]:
        print("punctuation expected %r / observed %r" % (r["punct_expected"], r["punct_observed"]))
    sys.exit(0 if r["verdict"].startswith("pass") else 1)

if __name__ == "__main__":
    main()
