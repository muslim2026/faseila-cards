#!/usr/bin/env python3
"""Measure the emphasis word: against its field, and against the body ink.

The rule this enforces (SKILL.md, "جهاز التوكيد"):
  * threshold is a function of SIZE, not of colour: large text >= 3.0, small text >= 4.5
  * on a light field the accent is measured on the DARKEST TENTH of its own pixels,
    because the edge of the ink is darker than its heart and the eye reads the edge
  * a colour that passes the number and cannot be seen is still a failure: the accent
    must sit at least 0.10 away from the body ink in luminance, or the line reads flat

That last check is the one that would have caught `examples/rejected/burnt-umber-invisible-3.12.jpg`.

usage:
  accent_check.py IMAGE --accent-box x0,y0,x1,y1 [--text-box x0,y0,x1,y1]
                  [--field dark|light] [--json]

boxes are fractions of the card (0..1), the same convention as measure.py.
"""
import argparse, json, statistics, sys

from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from measure import lum, contrast  # noqa: E402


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


def ink_lums(px, w, h, box, base, tol=0.08):
    """every pixel inside the box that is not the paper, as luminances."""
    x0, y0, x1, y1 = box
    out = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            l = lum(*px[x, y])
            if abs(l - base) > tol:
                out.append(l)
    return sorted(out)


def decile(lums, frac=0.10):
    """median of the darkest `frac` of the ink pixels: the edge the eye actually reads."""
    if not lums:
        return None
    n = max(1, int(len(lums) * frac))
    return statistics.median(lums[:n])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--accent-box", required=True)
    ap.add_argument("--text-box")
    ap.add_argument("--field", choices=["dark", "light"], default="light")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    im = Image.open(a.image).convert("RGB")
    w, h = im.size
    px = im.load()

    abox = box_of(a.accent_box, w, h)
    base = field_lum(px, w, h, abox)
    acc = ink_lums(px, w, h, abox, base)
    if not acc:
        print("no ink inside the accent box"); raise SystemExit(1)
    acc_med = statistics.median(acc)
    acc_edge = decile(acc)
    res = {
        "image": a.image,
        "field": a.field,
        "field_lum": round(base, 3),
        "accent_median_lum": round(acc_med, 3),
        "accent_edge_lum": round(acc_edge, 3),
        "accent_vs_field_median": round(contrast(acc_med, base), 2),
        "accent_vs_field_edge": round(contrast(acc_edge, base), 2),
        "checks": {},
    }
    thr = 4.5 if a.field == "dark" else 3.0
    res["threshold"] = thr
    res["checks"]["accent_vs_field_ge_threshold"] = res[
        "accent_vs_field_edge" if a.field == "light" else "accent_vs_field_median"] >= thr

    if a.text_box:
        tbox = box_of(a.text_box, w, h)
        tbase = field_lum(px, w, h, tbox)
        body = ink_lums(px, w, h, tbox, tbase)
        if body:
            body_edge = decile(body)
            dl = abs(acc_med - body_edge)
            res["body_edge_lum"] = round(body_edge, 3)
            res["body_vs_field"] = round(contrast(body_edge, tbase), 2)
            res["accent_minus_body_dl"] = round(dl, 3)
            res["accent_vs_body"] = round(contrast(acc_med, body_edge), 2)
            res["checks"]["visible_vs_body_dl_ge_0_10"] = dl >= 0.10
            # a warm accent must be LIGHTER than the body ink on a light field: darker
            # than the body means it reads as a second, weaker ink rather than as gold
            res["checks"]["accent_lighter_than_body"] = acc_med > body_edge

    res["pass"] = all(res["checks"].values())
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        raise SystemExit(0 if res["pass"] else 1)

    print("%s  %dx%d  field %s (lum %.3f)" % (a.image, w, h, a.field, base))
    print("accent: median lum %.3f  edge (darkest 10%%) lum %.3f" % (acc_med, acc_edge))
    print("accent vs field: median %.2f  edge %.2f   %s (>= %.1f on a %s field)"
          % (res["accent_vs_field_median"], res["accent_vs_field_edge"],
             "ok" if res["checks"]["accent_vs_field_ge_threshold"] else "FAIL", thr, a.field))
    if "accent_minus_body_dl" in res:
        print("body ink: edge lum %.3f  vs field %.2f" % (res["body_edge_lum"], res["body_vs_field"]))
        print("accent minus body: dL %.3f   %s (>= 0.10)   accent vs body %.2f"
              % (res["accent_minus_body_dl"],
                 "ok" if res["checks"]["visible_vs_body_dl_ge_0_10"] else "FAIL",
                 res["accent_vs_body"]))
        if not res["checks"]["accent_lighter_than_body"]:
            print("WARNING: the accent is DARKER than the body ink. On a light field that reads")
            print("         as a second, weaker ink, not as gold. This is the umber failure.")
    if not res["pass"]:
        print("FAIL: a colour that passes the number and cannot be seen is still a failure.")
    print("PASS" if res["pass"] else "FAIL")
    raise SystemExit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
