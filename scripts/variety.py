#!/usr/bin/env python3
"""variety.py — the diversity ledger for a run of cards (one file, not agent memory).

Why a file: a session ends, context gets compacted, and the next agent starts with
no memory of what shape the last five cards took. The ledger is read before every
generation and written after every accepted card.

  python3 variety.py check                 # all rules against the ledger; exit 1 on fail
  python3 variety.py next --count 5        # families free right now, with allowed field/composition
  python3 variety.py record --card final-10-x.jpg --family ماء --field dark \
      --composition "مركز / عنصر أسفل (bottom)" --emphasis "يَشَاءُ" \
      --ink "ذهب على متن كريمي" --reason "..." [--element "نافورة حجرية"] [--date 2026-12-29]
  python3 variety.py show                  # last ten entries, one line each

Rules (see prompts/variety.md):
  R1  a family does not repeat within five cards (gap >= 5)
  R2  a field does not run more than three cards in a row
  R3  the composition never repeats twice in a row
  R4  every window of five cards holds at least three different families
"""
import argparse, json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_LEDGER = os.path.join(HERE, "..", "ledger", "variety-ledger.json")

FAMILIES = [
    "ماء", "صحراء", "جبل", "حجر", "شجر", "نبات", "باب", "قفل", "مفتاح", "طريق",
    "جسر", "قنديل", "سراج", "نور", "ظل", "سحاب", "مطر", "نار", "جمر", "رماد",
    "حبل", "ميزان", "قلم", "محبرة", "كتاب", "صفحة", "خيط", "نسيج", "بذرة", "ثمر",
    "طير", "خلية", "نحل", "بيت", "جدار", "سور", "محراب", "سجادة", "حصى", "رمل",
    "خاتم",
    "أثر قدم", "ظل شجرة", "فجر", "غروب", "نجم", "بلا عنصر",
]


def load(path):
    if not os.path.exists(path):
        return {"version": 1, "note": "one entry per accepted card; read before generating", "entries": []}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def check(entries):
    fails, warns = [], []
    n = len(entries)
    # R1 family gap >= 5
    last = {}
    for i, e in enumerate(entries):
        fam = e.get("family")
        if fam in last and i - last[fam] < 5:
            fails.append(f"R1: العائلة «{fam}» تكرّرت في البطاقتين {last[fam]+1} و{i+1} (المسافة {i-last[fam]} < 5)")
        last[fam] = i
    # R2 field run <= 3
    run, prev = 0, None
    for i, e in enumerate(entries):
        f = e.get("field")
        run = run + 1 if f == prev else 1
        prev = f
        if run > 3:
            fails.append(f"R2: الحقل «{f}» تكرّر {run} مرات متتالية عند البطاقة {i+1} (الحد ٣)")
    # R3 composition not twice in a row
    for i in range(1, n):
        if entries[i].get("composition") and entries[i].get("composition") == entries[i - 1].get("composition"):
            fails.append(f"R3: التركيب «{entries[i]['composition']}» تكرّر في البطاقتين {i} و{i+1}")
    # R4 >= 3 families in every window of 5
    for i in range(0, max(0, n - 4)):
        win = [e.get("family") for e in entries[i:i + 5]]
        if len(set(win)) < 3:
            fails.append(f"R4: الخمس من {i+1} إلى {i+5} فيها {len(set(win))} عائلات فقط (الحد ٣)")
    # R5 soft: same emphasis word twice in a row
    for i in range(1, n):
        a, b = entries[i - 1].get("emphasis_word"), entries[i].get("emphasis_word")
        if a and a == b:
            warns.append(f"R5 (تنبيه): كلمة التوكيد «{a}» نفسها في البطاقتين {i} و{i+1}")
    return {"pass": not fails, "fails": fails, "warns": warns, "cards": n}


def next_families(entries, count):
    recent = [e.get("family") for e in entries[-5:]]
    free = [f for f in FAMILIES if f not in recent]
    fields = [e.get("field") for e in entries[-3:]]
    field_hint = "light" if fields.count("dark") >= 3 else ("dark" if fields.count("light") >= 3 else "any")
    last_comp = entries[-1].get("composition") if entries else None
    return {"free_families": free[:count] if count else free, "total_free": len(free),
            "field_to_prefer": field_hint, "avoid_composition": last_comp,
            "used_last_five": recent}


def main():
    ap = argparse.ArgumentParser(description="diversity ledger for a run of cards")
    ap.add_argument("cmd", choices=["check", "next", "record", "show", "families"])
    ap.add_argument("--ledger", default=DEFAULT_LEDGER)
    ap.add_argument("--count", type=int, default=5)
    ap.add_argument("--card"); ap.add_argument("--family"); ap.add_argument("--field")
    ap.add_argument("--composition"); ap.add_argument("--emphasis"); ap.add_argument("--ink")
    ap.add_argument("--reason"); ap.add_argument("--element"); ap.add_argument("--date")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    data = load(a.ledger)

    if a.cmd == "check":
        out = check(data["entries"])
    elif a.cmd == "next":
        out = next_families(data["entries"], a.count)
    elif a.cmd == "show":
        out = [{k: e.get(k) for k in ("n", "family", "field", "composition", "emphasis_word", "card")}
               for e in data["entries"][-10:]]
    elif a.cmd == "families":
        out = {"count": len(FAMILIES), "families": FAMILIES}
    else:
        missing = [k for k, v in (("card", a.card), ("family", a.family), ("field", a.field),
                                  ("composition", a.composition), ("ink", a.ink), ("reason", a.reason)) if not v]
        if missing:
            sys.exit("record needs: " + ", ".join("--" + m for m in missing))
        if a.family not in FAMILIES:
            sys.exit(f"عائلة غير مسجّلة: {a.family} — أضفها إلى جدول العائلات في prompts/variety.md أولًا")
        entry = {
            "id": os.path.splitext(os.path.basename(a.card))[0],
            "n": len(data["entries"]) + 1,
            "date": a.date or datetime.date.today().isoformat(),
            "family": a.family,
            "element_what": a.element,
            "field": a.field,
            "composition": a.composition,
            "emphasis_word": a.emphasis,
            "ink_colour": a.ink,
            "family_reason": a.reason,
            "card": a.card,
        }
        data["entries"].append(entry)
        save(a.ledger, data)
        out = {"recorded": entry, "check": check(data["entries"])}

    print(json.dumps(out, ensure_ascii=False, indent=2) if a.json else json.dumps(out, ensure_ascii=False, indent=2))
    if a.cmd == "check" and not out["pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
