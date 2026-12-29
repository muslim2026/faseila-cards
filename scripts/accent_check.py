#!/usr/bin/env python3
"""accent_check.py — measure the emphasis word: against its field, and against the body ink.

THE RULE (SKILL.md, «جهاز التوكيد»), now stated with its precedence:

  1. threshold by SIZE, not colour: large text >= 3.0, small text >= 4.5
  2. on a light field the accent is measured on the DARKEST TENTH of its own pixels,
     because the eye reads the edge of the ink, not its heart
  3. a colour that passes the number and cannot be seen is still a failure: the accent
     must sit at least 0.10 away from the body ink in luminance, or the line reads flat
  4. THE TWO ARE BOTH HARD, and they are not traded against each other. When they cannot
     both hold, the FIELD is the problem, not the number: see «حقل فاتح معتم» below.

«حقل فاتح معتم» — the case the rule was missing, defined by measurement:

  On a light field the accent must be lighter than the body ink by >= 0.10 AND reach
  >= 3.0 against the field. Writing L for the field's luminance and B for the body ink's
  darkest tenth, a colour that satisfies both exists only when

        L >= 3 * (B + 0.15) - 0.05

  A field that fails that test is a «حقل فاتح معتم»: it is light, but its body ink already
  sits high enough that any accent far enough from the ink falls under 3.0. With a
  near-black body ink (B ~ 0.00) the floor is L ~ 0.40, so cream paper at 0.63-0.68 passes.
  With a brown body ink (B ~ 0.12) the floor is L ~ 0.76, so the same cream paper fails.

  What to do when it fails — in this order, and never by lowering a threshold:
    a. move the field: lighter until it clears the test, or dark into the dark band, where
       the test is L <= (B - 0.05) / 4.5 - 0.05;
    b. change the device: emphasis that is not colour (size, a rule under the word, a frame);
    c. leave the card without an emphasis device and say so in meta.

usage:
  accent_check.py IMAGE --accent-box x0,y0,x1,y1 [--text-box x0,y0,x1,y1]
                  [--field dark|light] [--json]

boxes are fractions of the card (0..1), the same convention as measure.py.
--field is an assertion the operator may pass; the band is measured from the field's own
luminance and a disagreeing --field is reported, not obeyed.

Exit 0 = the accent passes, 1 = it fails, 2 = the boxes do not hold ink.
"""
import argparse, json, statistics, sys

from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from measure import lum, contrast  # noqa: E402

DARK_MAX = 0.35          # below this the field is dark
LIGHT_MIN = 0.35         # at or above this the field is light


def box_of(spec, w, h):
    x0, y0, x1, y1 = [float(v) for v in spec.split(",")]
    return (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))


def field_lum(px, w, h, box, k=0.02):
    """median luminance of the ring around the box: that is the paper, not the ink."""
    x0, y0, x1, y1 = box
    dx, dy = int(k * w), int(k * h)
    ring = []
    for y in range(max(0, y0 - dy), min(h, y1 + dy), 2):
        for x in range(max(0, x0 - dx), min(w, x1 + dx), 2):
            if x0 <= x <= x1 and y0 <= y <= y1:
                continue
            ring.append(lum(*px[x, y]))
    return statistics.median(ring) if ring else 0.5


def ink(px, w, h, box, base, tol=0.08):
    """(luminances, rgb triples) of every pixel inside the box that is not the paper."""
    x0, y0, x1, y1 = box
    lums, rgbs = [], []
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y]
            l = lum(r, g, b)
            if abs(l - base) > tol:
                lums.append(l)
                rgbs.append((r, g, b))
    order = sorted(range(len(lums)), key=lambda i: lums[i])
    return [lums[i] for i in order], [rgbs[i] for i in order]


def decile(lums, frac=0.10):
    """median of the darkest `frac` of the ink pixels: the edge the eye actually reads."""
    if not lums:
        return None
    n = max(1, int(len(lums) * frac))
    return statistics.median(lums[:n])


def hex_of(lums, rgbs, mid, tol=0.10):
    """the ink's own colour: per channel median of the pixels in the BODY of the stroke.

    Not every ink pixel: the ones at the stroke's edge are blended into the field and the
    ones at a highlight are brighter than the ink (a plain median of the box read the gold
    as #f0cc94, and the brightest tenth as #ffeec0). The body is the pixels within `tol` of
    the ink's median luminance, which is where the colour actually is.
    """
    if not rgbs:
        return None
    core = [c for l, c in zip(lums, rgbs) if abs(l - mid) <= tol]
    if not core:
        core = rgbs
    return "#%02x%02x%02x" % tuple(int(statistics.median(c[i] for c in core)) for i in range(3))


def room(field, body):
    """can any colour satisfy both rules on this field? returns (feasible, bound, band)."""
    if field < LIGHT_MIN:
        bound = (body - 0.05) / 4.5 - 0.05
        return field <= bound, round(bound, 3), "dark"
    bound = 3 * (body + 0.15) - 0.05
    return field >= bound, round(bound, 3), "light"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--accent-box", required=True)
    ap.add_argument("--text-box")
    ap.add_argument("--field", choices=["dark", "light"], default=None,
                    help="assertion only: the band is measured from the field's luminance")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    im = Image.open(a.image).convert("RGB")
    w, h = im.size
    px = im.load()

    abox = box_of(a.accent_box, w, h)
    base = field_lum(px, w, h, abox)
    acc, acc_rgb = ink(px, w, h, abox, base)
    if not acc:
        msg = "no ink inside the accent box"
        if a.json:
            print(json.dumps({"image": a.image, "error": msg}, ensure_ascii=False, indent=1))
        else:
            print(msg)
        raise SystemExit(2)
    acc_med = statistics.median(acc)
    acc_edge = decile(acc)
    band = "dark" if base < LIGHT_MIN else "light"
    res = {
        "image": a.image,
        "size": [w, h],
        "field": band,
        "field_lum": round(base, 3),
        "gold_hex": hex_of(acc, acc_rgb, statistics.median(acc)),
        "accent_median_lum": round(acc_med, 3),
        "accent_edge_lum": round(acc_edge, 3),
        "accent_vs_field_median": round(contrast(acc_med, base), 2),
        "accent_vs_field_edge": round(contrast(acc_edge, base), 2),
        "checks": {},
    }
    if a.field and a.field != band:
        res["field_assertion_disagrees"] = "you passed --field %s, the field measures %.3f (%s)" % (
            a.field, base, band)
    thr = 4.5 if band == "dark" else 3.0
    res["threshold"] = thr
    res["checks"]["accent_vs_field_ge_threshold"] = res[
        "accent_vs_field_median" if band == "dark" else "accent_vs_field_edge"] >= thr

    if a.text_box:
        tbox = box_of(a.text_box, w, h)
        tbase = field_lum(px, w, h, tbox)
        body, _ = ink(px, w, h, tbox, tbase)
        if body:
            body_edge = decile(body)
            body_med = statistics.median(body)
            dl = abs(acc_med - body_edge)
            res["body_edge_lum"] = round(body_edge, 3)
            res["body_median_lum"] = round(body_med, 3)
            res["accent_minus_body_median_dl"] = round(abs(acc_med - body_med), 3)
            res["body_vs_field"] = round(contrast(body_edge, tbase), 2)
            res["accent_minus_body_dl"] = round(dl, 3)
            res["accent_vs_body"] = round(contrast(acc_med, body_edge), 2)
            res["checks"]["visible_vs_body_dl_ge_0_10"] = dl >= 0.10
            # the direction of the contrast is a property of the field: on a light field the
            # accent must be the lighter ink, on a dark field the darker one. Same ink either
            # way means the accent is a second, weaker body ink, not an emphasis.
            # the direction is judged against the ink's OWN colour (median), not against its
            # darkest edge: on a dark card the edge of white type is anti-aliasing, darker
            # than the gold, and comparing against it called a correct accent wrong.
            if band == "dark":
                res["checks"]["accent_darker_than_body"] = acc_med < body_med
            else:
                res["checks"]["accent_lighter_than_body"] = acc_med > body_med
            feasible, bound, _ = room(base, body_med)
            res["room_bound_lum"] = bound
            res["checks"]["accent_room_exists"] = feasible
            res["room_note"] = ("حقل فاتح معتم: الحقل %.3f لا يتّسع لتوكيد لوني (الحد %.3f) — "
                                "افتح الحقل أو أغلقته حتى يدخل نطاقًا يقبل التوكيد، أو بدّل الجهاز "
                                "إلى غير لوني. لا تُخفّض العتبة." % (base, bound)
                                if not feasible and band == "light" else
                                ("حقل داكن معتم: الحقل %.3f لا يتّسع لتوكيد لوني (الحد %.3f) — "
                                 "أغلق الحقل أو بدّل الجهاز." % (base, bound)
                                 if not feasible else "ok"))
    else:
        res["room_note"] = "no --text-box: the visibility rule against the body ink was not checked"

    res["pass"] = all(res["checks"].values())
    res["failed"] = [k for k, v in res["checks"].items() if not v]
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        raise SystemExit(0 if res["pass"] else 1)

    print("%s  %dx%d  field %s (lum %.3f)  gold %s" % (a.image, w, h, band, base, res["gold_hex"]))
    if "field_assertion_disagrees" in res:
        print("NOTE: %s" % res["field_assertion_disagrees"])
    print("accent: median lum %.3f  edge (darkest 10%%) lum %.3f" % (acc_med, acc_edge))
    print("accent vs field: median %.2f  edge %.2f   %s (>= %.1f on a %s field)"
          % (res["accent_vs_field_median"], res["accent_vs_field_edge"],
             "ok" if res["checks"]["accent_vs_field_ge_threshold"] else "FAIL", thr, band))
    if "accent_minus_body_dl" in res:
        print("body ink: median lum %.3f  edge lum %.3f  vs field %.2f"
              % (res["body_median_lum"], res["body_edge_lum"], res["body_vs_field"]))
        print("accent minus body: dL %.3f   %s (>= 0.10)   accent vs body %.2f"
              % (res["accent_minus_body_dl"],
                 "ok" if res["checks"]["visible_vs_body_dl_ge_0_10"] else "FAIL",
                 res["accent_vs_body"]))
        direction = "accent_darker_than_body" if band == "dark" else "accent_lighter_than_body"
        if not res["checks"][direction]:
            print("WARNING: the accent is on the wrong side of the body ink for this field.")
            print("         On a light field it must be lighter, on a dark field darker. Same side")
            print("         means a second, weaker ink: this is the umber failure.")
        if not res["checks"]["accent_room_exists"]:
            print("FIELD: %s" % res["room_note"])
    if not res["pass"]:
        print("FAIL — failed: %s" % ", ".join(res["failed"]))
    print("PASS" if res["pass"] else "FAIL")
    raise SystemExit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
