#!/usr/bin/env python3
"""measure.py — acceptance numbers for a card that came out of the model (route A).

The tool cannot know which ink is type and which is the photograph. On a card with
a paper texture or a bright sky, an automatic line detector reads texture as lines
and every number it prints is fiction. So the reader marks the boxes and the tool
does the arithmetic:

  python3 measure.py card.jpg --text-box 0.06,0.04,0.94,0.63 --caption-box 0.10,0.555,0.90,0.60 \
                               --object-top 0.65 [--json]

  --text-box     the block that holds ONLY the typography (attribution + lines +
                 citation). Returns where the type starts and ends as a % of the
                 height (the 62% rule), the side margins, and the contrast of the
                 ink against its own local background.
  --caption-box  the single source line on its own. Returns its ink height, the
                 font size that implies, that size at 390 px wide (the >= 13 rule)
                 and its contrast. This is the only reliable way to measure the
                 smallest line: it is exactly the line a line-detector misses.
  --object-top   top of the symbolic object as a fraction of the height, so the
                 text-to-object gap can be reported (>= 4% of the height).

  --auto         guess the text band and split it into lines. Unreliable on
                 textured or bright backgrounds; kept for a quick look, and it
                 says so on every run. Never use it as the acceptance number.

Exit code 0 = every marked box passes, 1 = a marked box fails, 2 = nothing marked.
"""
import argparse, json, statistics
from PIL import Image

def lum(r, g, b):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

def contrast(a, b):
    hi, lo = max(a, b), min(a, b)
    return round((hi + 0.05) / (lo + 0.05), 2)

def box_of(spec, w, h):
    x0, y0, x1, y1 = [float(v) for v in spec.split(",")]
    return (max(0, int(x0 * w)), max(0, int(y0 * h)), min(w, int(x1 * w)), min(h, int(y1 * h)))

def ink_map(px, X0, Y0, X1, Y1, base, tol=0.18):
    """[(x,y)] of pixels far enough from the local background to be ink."""
    out = []
    for y in range(Y0, Y1):
        for x in range(X0, X1):
            if abs(lum(*px[x, y]) - base) > tol:
                out.append((x, y))
    return out

def measure_box(px, W, H, box, k, tol=0.18):
    X0, Y0, X1, Y1 = box
    ring = []
    for y in range(max(0, Y0 - 4), min(H, Y1 + 4), 2):
        for x in range(X0, X1, 2):
            if y < Y0 or y >= Y1:
                ring.append(lum(*px[x, y]))
    inner = [lum(*px[x, y]) for y in range(Y0, Y1, 2) for x in range(X0, X1, 2)]
    base = statistics.median(ring) if ring else statistics.median(inner)
    pts = ink_map(px, X0, Y0, X1, Y1, base, tol)
    if not pts:
        return None
    # the bounding box comes from STRONG ink only: a soft glow of the light is 0.2 away
    # from the background and would otherwise be counted as the last line of type
    strong = ink_map(px, X0, Y0, X1, Y1, base, max(tol, 0.30)) or pts
    xs = [p[0] for p in strong]; ys = [p[1] for p in strong]
    vals = [lum(*px[x, y]) for x, y in pts]
    ink_l = (statistics.quantiles(vals, n=10)[8] if len(vals) > 20 else max(vals)) \
        if statistics.median(vals) > base else \
        (statistics.quantiles(vals, n=10)[1] if len(vals) > 20 else min(vals))
    hpx = max(ys) - min(ys) + 1
    return {"y_top_pct": round(min(ys) * 100.0 / H, 1),
            "y_bottom_pct": round((max(ys) + 1) * 100.0 / H, 1),
            "x_from_pct": round(min(xs) * 100.0 / W, 1),
            "x_to_pct": round((max(xs) + 1) * 100.0 / W, 1),
            "ink_height_px": hpx,
            "font_px": round(hpx / 0.65),
            "at_390": round(hpx / 0.65 * k, 1),
            "contrast": contrast(ink_l, base),
            "bg_lum": round(base, 3)}

def auto_lines(px, W, H, band, k):
    """Heuristic: edge-dense rows are type. Says so, and is not the acceptance number."""
    y0, y1 = int(band[0] * H), int(band[1] * H)
    bg = statistics.median([lum(*px[x, y]) for y in range(y0, y1, 3) for x in range(0, W, 3)])
    edges = []
    for y in range(y0, y1):
        prev = lum(*px[0, y]); e = 0
        for x in range(1, W):
            l = lum(*px[x, y])
            if abs(l - prev) > 0.045:
                e += 1
            prev = l
        edges.append(e)
    emin = max(4, W // 80); gapmin = max(3, int(0.014 * H))
    out, start, quiet = [], None, 0
    for i, e in enumerate(edges):
        if e >= emin:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet > gapmin:
                out.append((start, i - quiet + 1)); start = None; quiet = 0
    if start is not None:
        out.append((start, len(edges)))
    lines = []
    for s0, e0 in out:
        hpx = e0 - s0
        if hpx < 8:
            continue
        lines.append({"y_pct": round((y0 + s0) * 100.0 / H, 1), "ink_height_px": hpx,
                      "font_px": round(hpx / 0.65), "at_390": round(hpx / 0.65 * k, 1)})
    return lines


def auto_text_box(im, W, H, band=(0.02, 0.72), gap=0.015, min_h=0.008, max_line=0.12):
    """The text block, found by removing the photograph first.

    A shadow or a window bar across a photographic field changes the paper's
    luminance by more than the tolerance that separates ink from paper, so a box
    drawn on the whole field measures the shadow. This subtracts a blurred copy of
    the image (the local background) and keeps only pixels that differ from their
    own surroundings either way (darker ink on paper, lighter ink on a dark field),
    then unions the line bands into one block. The box it returns hugs the type, not
    the field, which is what the numbers should follow.

    WHEN IT FAILS, and what to do: on a dark card whose photograph has large bright
    areas (a lit cave mouth, a sunlit rock, a window), the bright rock differs from
    its surroundings by more than the type does and the block comes back wrong or
    empty. Then mark the box by hand from the row bands, keep it at least 25% of the
    height, and record `boxes.measure_method: "hand"` with the reason in meta.json.
    Never narrow a hand box until the numbers pass: the box follows the type.
    """
    from PIL import ImageFilter
    g = im.convert("L")
    bg = g.filter(ImageFilter.GaussianBlur(25))
    gp, bp = g.load(), bg.load()
    y0, y1 = int(band[0] * H), int(band[1] * H)
    # |difference|, not "darker": on a dark card the type is LIGHTER than the field
    dark = [[1 if abs(bp[x, y] - gp[x, y]) > 30 else 0 for x in range(W)] for y in range(y0, y1)]
    rows = [sum(r) for r in dark]
    bands, start = [], None
    for i, v in enumerate(rows):
        if v > 6 and start is None:
            start = i
        elif v <= 6 and start is not None:
            if i - start > 8:
                bands.append((start, i))
            start = None
    if start is not None:
        bands.append((start, len(rows)))
    if not bands:
        return None
    merged = []
    for b in bands:
        if merged and (b[0] - merged[-1][1]) < gap * H:
            merged[-1] = (merged[-1][0], b[1])
        else:
            merged.append(list(b) if False else (b[0], b[1]))
    keep = [b for b in merged if (b[1] - b[0]) >= min_h * H and (b[1] - b[0]) <= max_line * H]
    if not keep:
        return None
    # the citation is the short band at the bottom: it is NOT part of the 62% rule
    # (the reference cards put it at 65-70%), so it is measured on its own.
    cap = None
    if len(keep) >= 2 and (keep[-1][1] - keep[-1][0]) <= 0.045 * H:
        cap = keep.pop()
    top, bot = keep[0][0], keep[-1][1]
    xmin, xmax = W, 0
    for y in range(top, bot):
        r = dark[y]
        for x in range(W):
            if r[x]:
                if x < xmin: xmin = x
                if x > xmax: xmax = x
    box = (xmin / W, (y0 + top) / H, (xmax + 1) / W, (y0 + bot) / H)
    capbox = None
    if cap is not None:
        xs = [x for y in range(cap[0], cap[1]) for x, v in enumerate(dark[y]) if v]
        if xs:
            capbox = (min(xs) / W, (y0 + cap[0]) / H, (max(xs) + 1) / W, (y0 + cap[1]) / H)
    return box, len(keep), capbox

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--text-box"); ap.add_argument("--caption-box")
    ap.add_argument("--object-top", type=float, default=None,
                    help="top of the dominant object, as a fraction of the height (read it off the card)")
    ap.add_argument("--object-bottom", type=float, default=None,
                    help="bottom of the dominant object, as a fraction of the height")
    ap.add_argument("--band", nargs=2, type=float, default=[0.03, 0.66])
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--auto-text", action="store_true",
                    help="find the text block by removing the photograph (shadow-safe), then measure it")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    def die(msg, code):
        """one exit path for every early stop, so --json never prints nothing."""
        if a.json:
            print(json.dumps({"file": a.image, "error": msg}, ensure_ascii=False, indent=1))
        else:
            print(msg)
        raise SystemExit(code)

    im = Image.open(a.image).convert("RGB")
    W, H = im.size
    px = im.load()
    k = 390.0 / W
    res = {"file": a.image, "size": [W, H], "text_box": a.text_box,
           "caption_box": a.caption_box, "object_top": a.object_top, "checks": {}}
    if a.auto_text and not a.text_box:
        found = auto_text_box(im, W, H, tuple(a.band))
        if not found:
            die("--auto-text found no text block in the band %s. Mark the boxes by hand, keep the "
                "text box at least 25%% of the height, and record boxes.measure_method: hand with "
                "the reason in meta.json." % (a.band,), 1)
        box, nlines, capbox = found
        a.text_box = ",".join("%.4f" % v for v in box)
        res["auto_text_box"] = [round(v, 4) for v in box]
        res["auto_text_lines"] = nlines
        if capbox and not a.caption_box:
            a.caption_box = ",".join("%.4f" % v for v in capbox)
            res["auto_caption_box"] = [round(v, 4) for v in capbox]
        print("auto text box (photograph removed): x %.1f%%..%.1f%%  y %.1f%%..%.1f%%  (%d line bands)"
              % (100 * box[0], 100 * box[2], 100 * box[1], 100 * box[3], nlines))
        print("         the box follows the type, not the field: a shadow across the paper no longer counts as ink.")
    if not a.text_box and not a.caption_box:
        if a.auto:
            res["auto_lines"] = auto_lines(px, W, H, a.band, k)
            res["auto_warning"] = "heuristic: texture and bright edges read as lines; not an acceptance number"
            if not a.json:
                print("auto lines (heuristic, NOT an acceptance number):")
                for l in res["auto_lines"]:
                    print("  %5.1f%%  ink %4d px  font ~%4d px  %5.1f px at 390"
                          % (l["y_pct"], l["ink_height_px"], l["font_px"], l["at_390"]))
            die("--auto alone is a quick look, not an acceptance number: mark --text-box and/or "
                "--caption-box, or use --auto-text, and read the numbers from that.", 2)
        die("nothing marked. Pass --text-box and/or --caption-box (fractions of the card), or --auto-text.", 2)
    ok = True
    if a.text_box:
        t = measure_box(px, W, H, box_of(a.text_box, W, H), k)
        if not t:
            die("no ink inside the text box: the box is off the type, or the tolerance cannot separate "
                "the ink from its background. Re-mark it from the row bands.", 1)
        res["text"] = t
        res["checks"]["text_below_62"] = t["y_bottom_pct"] <= 62.0
        res["checks"]["side_margin_ge_6"] = min(t["x_from_pct"], 100 - t["x_to_pct"]) >= 6.0
        # threshold is a function of SIZE, not of colour: WCAG 3:1 for large text, 4.5:1 below it
        thr = 3.0 if t["font_px"] >= 24 else 4.5
        res["text_threshold"] = thr
        res["checks"]["contrast_ge_threshold"] = t["contrast"] >= thr
        # a box narrowed until the numbers pass is cheating: ink reaching the edge means clipping
        # a box that CLIPS the type has ink at its very edge. A box drawn a few pixels
        # outside the ink is fine: the card's own margin is only 9% of the width.
        bx = box_of(a.text_box, W, H)
        px_ = lambda v, dim: v * 100.0 / dim
        e = 3.0 / W * 100.0
        ey = 3.0 / H * 100.0
        _bh = (box_of(a.text_box, W, H)[3] - box_of(a.text_box, W, H)[1]) / H
        res["text_box_height_pct"] = round(100 * _bh, 1)
        res["checks"]["text_box_height_ge_25"] = _bh >= 0.25
        if _bh < 0.25:
            if not a.json:
                print("text box height: %.1f%%  FAIL (>= 25%%)" % (100 * _bh))
                print("         On a photographic field a box smaller than the text block reports the box,")
                print("         not the card. Mark the whole block, or let --auto-text find it with the")
                print("         photograph removed.")
        elif not a.json:
            print("text box height: %.1f%%  ok (>= 25%%)" % (100 * _bh))
        res["box_ink_touches_edge"] = not (
            t["x_from_pct"] > px_(bx[0], W) + e and t["x_to_pct"] < px_(bx[2], W) - e
            and t["y_top_pct"] > px_(bx[1], H) + ey and t["y_bottom_pct"] < px_(bx[3], H) - ey)
        if a.object_top is not None:
            # the type's real bottom is the last line, i.e. the caption box, when one is marked:
            # a wide text box also catches the glow of the light and reports it as ink
            bottom = t["y_bottom_pct"]
            if a.caption_box:
                bottom = measure_box(px, W, H, box_of(a.caption_box, W, H), k)["y_bottom_pct"]
            gap = round(a.object_top * 100.0 - bottom, 1)
            res["text"]["gap_to_object_pct"] = gap
            res["checks"]["gap_ge_4"] = gap >= 4.0
    if a.caption_box:
        c = measure_box(px, W, H, box_of(a.caption_box, W, H), k)
        if not c:
            die("no ink inside the caption box: mark the citation line alone, from its own top to "
                "its own bottom.", 1)
        res["caption"] = c
        res["checks"]["caption_at_390_ge_13"] = c["at_390"] >= 13.0
        # a caption box that reaches into the line above doubles the measured height
        res["caption_suspicious"] = c["ink_height_px"] > 0.10 * H
        if res["caption_suspicious"] and not a.json:
            print("WARNING: the caption box measured %d px of ink (%.1f%% of the height). A citation"
                  % (c["ink_height_px"], 100.0 * c["ink_height_px"] / H))
            print("         line is a tenth of that. The box is swallowing the line above or below:")
            print("         mark the citation alone, from its own top to its own bottom.")
        res["checks"]["caption_contrast_ge_4_5"] = c["contrast"] >= 4.5  # citation is small text
    if a.auto:
        res["auto_lines"] = auto_lines(px, W, H, a.band, k)
        res["auto_warning"] = "heuristic: texture and bright edges read as lines; not an acceptance number"
    res["pass"] = all(res["checks"].values()) if res["checks"] else False
    res["failed"] = [k for k, v in res["checks"].items() if not v]
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1)); raise SystemExit(0 if res["pass"] else 1)
    print("%s  %dx%d" % (a.image, W, H))
    if "text" in res:
        t = res["text"]
        if res.get("box_ink_touches_edge"):
            print("WARNING: ink reaches the edge of the marked box. Either the box is tight on the type")
            print("         (normal when you mark it exactly), or it was narrowed until the numbers passed.")
            print("         The number follows the box: record the box in meta.json and never narrow it to pass.")
        print("text block: %.1f%%..%.1f%%  %s (bottom <= 62%%)   side margins %.1f%% / %.1f%%   contrast %.2f  %s (>= %.1f, text %.0fpx)"
              % (t["y_top_pct"], t["y_bottom_pct"], "ok" if res["checks"]["text_below_62"] else "FAIL",
                 t["x_from_pct"], 100 - t["x_to_pct"], t["contrast"],
                 "ok" if res["checks"]["contrast_ge_threshold"] else "FAIL",
                 res.get("text_threshold", 3.0), t["font_px"]))
        if a.object_top is not None:
            print("gap text -> object: %.1f%% of the height  %s (>= 4%%)"
                  % (t["gap_to_object_pct"], "ok" if res["checks"]["gap_ge_4"] else "FAIL"))
    if "caption" in res:
        c = res["caption"]
        print("caption: ink %d px -> font ~%d px -> %.1f px at 390  %s (>= 13)   contrast %.2f  %s (>= 4.5, small text)"
              % (c["ink_height_px"], c["font_px"], c["at_390"],
                 "ok" if res["checks"]["caption_at_390_ge_13"] else "FAIL",
                 c["contrast"], "ok" if res["checks"]["caption_contrast_ge_4_5"] else "FAIL"))
    if "auto_lines" in res:
        print("auto lines (heuristic, NOT an acceptance number):")
        for l in res["auto_lines"]:
            print("  %5.1f%%  ink %4d px  font ~%4d px  %5.1f px at 390"
                  % (l["y_pct"], l["ink_height_px"], l["font_px"], l["at_390"]))
    if not res["pass"]:
        # every failure is named: a run that prints ok on each line and then FAIL is a bug,
        # not a result. The keys here are the same ones --json carries.
        print("FAILED CHECKS: %s" % ", ".join(res["failed"]))
    print("PASS" if res["pass"] else "FAIL")
    raise SystemExit(0 if res["pass"] else 1)

if __name__ == "__main__":
    main()
