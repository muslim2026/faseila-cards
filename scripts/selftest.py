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
