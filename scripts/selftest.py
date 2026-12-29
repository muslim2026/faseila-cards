#!/usr/bin/env python3
"""selftest.py — the two bugs that appeared in real use, kept fixed by a test.

Run it after any change to scripts/ or to a read file:

    python3 scripts/selftest.py

Each case states what must happen, runs the real script, and checks the exit code.
Exit 0 = every case behaves. Exit 1 = at least one regressed.

The cases, and why each one exists:

  A  parser      a blank line between the header and the body must not end the header.
                 Before readfile.load() a blank line turned the rest of the header into
                 body text.
  B  trace       trace_check on a trace file WITH a header (sha256 and read_at) must pass.
                 It used to read the whole file, scan the sha256 and the date as citation
                 numbers, and fail a correct citation.
  C  trace       a header with no body must be exit 2 with a message saying what to add —
                 never exit 1, which means the card is wrong.
  D  transcribe  a transcript identical to the source, with no identical_ok declaration,
                 must pass. Identity is not copying: a careful read of a correct card lands
                 on the source text.
  E  transcribe  a transcript with one mark moved must still fail (exit 1), so D did not
                 turn the check into a rubber stamp.
  F  read_guard  both shipped example cards must pass the two-read guard.
  G  read_guard  two reads that are both copies of the source, with no independent=yes and
                 no crops, must be refused (exit 2). This is where copying is caught now
                 that the single read no longer polices it.
  H  trace       --expected-meta reads the citation from meta.json text.trace and passes.
  I  trace       --expected-file on a source body (a whole text, no citation line) must be
                 refused with exit 2 and say where to get the citation — not compared and
                 not reported as a wrong card.
  J  measure     a text box under 25% of the height must name the failing check in the text
                 output and carry it in --json: no run prints ok everywhere and then FAIL.
  K  measure     --json with nothing marked must still print a JSON object (with the error),
                 never nothing.
  L  accent      a muted light field — light, but its body ink leaves no room for an accent
                 that is both 3.0 from the field and 0.10 from the ink — must fail with the
                 remedy named, not with a bare number.
  M  accent      the shipped dark card must pass and report its gold_hex, so meta can carry
                 a colour the tool actually measured.
  N  links       every path named anywhere in the package must exist, and no absolute local
                 path may appear: the packaging defect that shipped images at paths the docs
                 did not name.
  H  read_guard  two identical reads that DO declare independent=yes with crop paths are
                 accepted: the declaration is the reader's assertion of two real passes.
"""
import os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
PY = sys.executable
CASES = []


def run(args, expect, needle=None):
    p = subprocess.run([PY] + args, cwd=ROOT, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    ok = p.returncode == expect
    if ok and needle:
        ok = needle in out
    return ok, p.returncode, out.strip()


def case(name, args, expect, needle, why):
    ok, code, out = run(args, expect, needle)
    CASES.append((name, ok, code, expect, why, out))
    return ok


def main():
    s = lambda *p: os.path.join(SCRIPTS, p[0]) if len(p) == 1 else os.path.join(SCRIPTS, *p)
    t = lambda *p: os.path.join("transcripts", *p)

    tmp = tempfile.mkdtemp(prefix="faseila-selftest-")

    # A — parser: blank line between header and body
    blank = os.path.join(tmp, "blank.txt")
    with open(blank, "w", encoding="utf-8") as fh:
        fh.write("# written_from=image\n# sha256=abc123\n\nقَالَ رَسُولُ اللهِ\n")
    sys.path.insert(0, SCRIPTS)
    from readfile import load
    meta, body = load(blank)
    okA = (meta.get("sha256") == "abc123" and body == "قَالَ رَسُولُ اللهِ")
    CASES.append(("A parser", okA, 0, 0,
                  "a blank line after the header must not end it", body))

    # B — trace check on a file that carries a header
    case("B trace + header", [s("trace_check.py"),
                              "--expected", "رَوَاهُ الْبُخَارِيُّ ١٢٧ مَوْقُوفًا",
                              "--observed-file", t("final-09-mawquf.trace.txt"),
                              "--muwqaf", "yes"], 0, "PASS",
         "header digits must not be read as citation numbers")

    # C — a header with no body
    empty = os.path.join(tmp, "empty.txt")
    with open(empty, "w", encoding="utf-8") as fh:
        fh.write("# written_from=image\n# sha256=abc123\n")
    case("C trace, no body", [s("trace_check.py"),
                              "--expected", "رَوَاهُ الْبُخَارِيُّ ١٢٧",
                              "--observed-file", empty], 2, "has no body",
         "a broken file must say so, not fail the card")

    # D — a transcript identical to the source, undeclared
    case("D identical ok", [s("transcribe_check.py"),
                            "--image", "examples/athar/athar-tirmidhi-2646.jpg",
                            "--transcript", t("ctrl-5-identical.txt"),
                            "--source", t("source-athar-fullvocalized.txt")], 0,
         "character for character",
         "identity is not copying and needs no declaration")

    # E — a moved mark still fails
    case("E moved mark", [s("transcribe_check.py"),
                          "--image", "examples/athar/athar-tirmidhi-2646.jpg",
                          "--transcript", t("ctrl-1-sukun-moved.txt"),
                          "--source", t("source-athar-fullvocalized.txt"),
                          "--partial-vocalization"], 1, None,
         "the check still catches a wrong mark")

    # F — both shipped example cards pass the two-read guard
    case("F read_guard 08", [s("read_guard.py"),
                             "--image", "examples/route-a/final-08-ayah-2-152.jpg",
                             "--source", t("source-final-08.txt"),
                             "--read1", t("final-08-ayah.read1.txt"),
                             "--read2", t("final-08-ayah.read2.txt")], 0, "PASS",
         "the shipped example must pass its own guard")
    case("F read_guard 09", [s("read_guard.py"),
                             "--image", "examples/route-a/final-09-athar-mawquf-bukhari-127.jpg",
                             "--source", t("source-final-09.txt"),
                             "--read1", t("final-09-mawquf.read1.txt"),
                             "--read2", t("final-09-mawquf.read2.txt")], 0, "PASS",
         "the shipped example must pass its own guard")

    # G — two copies are still refused by the two-read guard
    case("G two copies", [s("read_guard.py"),
                          "--image", "examples/athar/athar-tirmidhi-2646.jpg",
                          "--source", t("source-athar-fullvocalized.txt"),
                          "--read1", t("ctrl-4-copied-vocalized.txt"),
                          "--read2", t("ctrl-4-copied-vocalized.txt")], 2, "copying",
         "copying is caught by the two-read guard")

    # H — the citation from meta.json
    case("H trace via meta", [s("trace_check.py"),
                              "--expected-meta", "examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json",
                              "--observed-file", t("final-09-mawquf.trace.txt"),
                              "--muwqaf", "yes"], 0, "meta.json text.trace",
         "the citation lives in the card's record, not in the source file")

    # I — a source body is not a citation
    case("I trace source file", [s("trace_check.py"),
                                 "--expected-file", t("source-athar-tirmidhi-2646.txt"),
                                 "--observed-file", t("athar-tirmidhi-2646.trace.txt")], 2,
         "holds a text, not a citation",
         "a source file has no citation line; refuse it, do not fail the card")

    # J — a box under 25% names its failure in both outputs
    small = [s("measure.py"), "examples/route-a/final-08-ayah-2-152.jpg",
             "--text-box", "0.20,0.15,0.80,0.30"]
    case("J measure small box", small, 1, "FAILED CHECKS: text_box_height_ge_25",
         "the text verdict names what failed")
    okJ, code, out = run(small + ["--json"], 1)
    jf = None
    try:
        import json as _j
        jf = _j.loads(out[out.index("{"):])
    except Exception:
        pass
    okJ = okJ and jf is not None and jf.get("failed") == ["text_box_height_ge_25"]
    CASES.append(("J measure json failed", okJ, code, 1,
                  "--json carries the same failing key", str(jf and jf.get("failed"))))

    # K — --json with nothing marked still prints a JSON object
    okK, codeK, outK = run([s("measure.py"), "examples/route-a/final-08-ayah-2-152.jpg", "--json"], 2)
    try:
        import json as _j
        jk = _j.loads(outK[outK.index("{"):])
    except Exception:
        jk = None
    CASES.append(("K measure json empty", okK and bool(jk and jk.get("error")), codeK, 2,
                  "--json never prints nothing", str(jk and jk.get("error"))[:60]))

    # L — a muted light field
    from PIL import Image as _I
    muted = os.path.join(tmp, "muted-light.png")
    im = _I.new("RGB", (1080, 1440), (196, 196, 196))   # field lum ~0.55
    d = im.load()
    for y in range(300, 500):                            # body ink, lum ~0.12
        for x in range(200, 880):
            d[x, y] = (97, 97, 97)
    for y in range(560, 700):                            # accent, lum ~0.15
        for x in range(300, 700):
            d[x, y] = (108, 108, 108)
    im.save(muted)
    case("L accent muted field", [s("accent_check.py"), muted,
                                  "--accent-box", "0.28,0.39,0.65,0.49",
                                  "--text-box", "0.18,0.20,0.82,0.35"], 1, "لا يتّسع لتوكيد لوني",
         "the muted light field is named, with the remedy")

    # M — the shipped dark card passes and reports its colour
    okM, codeM, outM = run([s("accent_check.py"),
                            "examples/route-a/final-08-ayah-2-152.jpg",
                            "--accent-box", "0.06,0.230,0.50,0.332",
                            "--text-box", "0.06,0.12,0.94,0.53", "--json"], 0)
    try:
        import json as _j
        jm = _j.loads(outM[outM.index("{"):])
    except Exception:
        jm = None
    CASES.append(("M accent gold_hex", okM and bool(jm and jm.get("gold_hex")), codeM, 0,
                  "the tool reports the colour meta records", str(jm and jm.get("gold_hex"))))

    # N — every reference resolves
    case("N links", [s("linkcheck.py")], 0, "0 missing",
         "every named path exists, and no absolute local path")

    width = max(len(c[0]) for c in CASES)
    bad = 0
    for name, ok, code, expect, why, out in CASES:
        print("%-*s  %s  exit %d (wanted %d)  %s" %
              (width, name, "PASS" if ok else "FAIL", code, expect, why))
        if not ok:
            bad += 1
            for line in out.splitlines()[:6]:
                print("      | " + line)
    print("\n%d/%d cases behave." % (len(CASES) - bad, len(CASES)))
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()
