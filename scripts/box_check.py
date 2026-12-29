#!/usr/bin/env python3
"""box_check.py — the OPTIONAL highlight box: is it padded evenly around the word?

Emphasis is one device: a single word in dark gold. A box is an exception, allowed only
when the first generation already returns it even. This tool is for that exception.

The box is a shape the model draws; the eye sees "slightly shifted" long before it can
name why. This measures it: the box's own pixels, the word's ink inside it, and the four
gaps between them, as a percentage of the box width.

  python3 box_check.py card.jpg [--box "#8E1B1B"] [--tol 8] [--json]

Fails when the widest gap minus the narrowest gap exceeds --tol percent of the box width
(default 8%). The padding is measured against the WORD's ink, diacritics included, never
against the line box.
"""
import argparse, json, sys
from PIL import Image

def lum(p):
    return (0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) / 255.0

def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--box", default="#8E1B1B", help="the box colour")
    ap.add_argument("--tol", type=float, default=8.0, help="allowed padding spread, %% of box width")
    ap.add_argument("--pair-tol", type=float, default=3.0,
                    help="allowed left-vs-right (and top-vs-bottom) difference, %% of box width")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    im = Image.open(a.image).convert("RGB")
    W, H = im.size
    px = im.load()
    br, bg_, bb = hexrgb(a.box)
    def is_box(p):
        r, g, b = p
        # a solid rectangle, not every warm pixel: close in colour AND clearly red
        return ((r - br) ** 2 + (g - bg_) ** 2 + (b - bb) ** 2) ** 0.5 < 55 and r > g + 55 and r > b + 55
    grid = [[1 if is_box(px[x, y]) else 0 for x in range(W)] for y in range(H)]
    rows = [sum(r) for r in grid]
    if max(rows) < 40:
        print("no box found in that colour; pass --box with the box colour"); sys.exit(2)
    # the box is the widest contiguous run of rows, then the widest run of columns inside it
    top = max(rows); keep = [i for i, c in enumerate(rows) if c >= 0.5 * top]
    y0, y1 = keep[0], keep[-1]
    cols = [sum(grid[y][x] for y in range(y0, y1 + 1)) for x in range(W)]
    ct = max(cols); keepx = [i for i, c in enumerate(cols) if c >= 0.5 * ct]
    x0, x1 = max(0, keepx[0] - 2), min(W - 1, keepx[-1] + 2)   # the real edge is 1-2 px outside
    y0, y1 = max(0, y0 - 2), min(H - 1, y1 + 2)
    bw, bh = x1 - x0, y1 - y0
    box_l = lum(px[(x0 + x1) // 2, y0 + 2])
    ink = [(x, y) for y in range(y0 + 4, y1 - 3) for x in range(x0 + 4, x1 - 3)
           if lum(px[x, y]) > box_l + 0.25]
    if len(ink) < 50:
        print("no light ink inside the box"); sys.exit(2)
    ix = [p[0] for p in ink]; iy = [p[1] for p in ink]
    pad = {"left": min(ix) - x0, "right": x1 - max(ix),
           "top": min(iy) - y0, "bottom": y1 - max(iy)}
    pct = {k: round(v * 100.0 / bw, 1) for k, v in pad.items()}
    spread = round((max(pad.values()) - min(pad.values())) * 100.0 / bw, 1)
    hpair = round(abs(pad["left"] - pad["right"]) * 100.0 / bw, 1)
    vpair = round(abs(pad["top"] - pad["bottom"]) * 100.0 / bw, 1)
    res = {"file": a.image, "box_px": [x0, y0, x1, y1], "box_size": [bw, bh],
           "padding_px": pad, "padding_pct_of_width": pct,
           "spread_pct": spread, "tolerance_pct": a.tol,
           "left_vs_right_pct": hpair, "top_vs_bottom_pct": vpair, "pair_tolerance_pct": a.pair_tol,
           "pass": spread <= a.tol and hpair <= a.pair_tol and vpair <= a.pair_tol}
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print("%s  box %dx%d at (%d,%d)" % (a.image, bw, bh, x0, y0))
        print("padding px: left %d  right %d  top %d  bottom %d" % (pad["left"], pad["right"], pad["top"], pad["bottom"]))
        print("padding %% of box width: %s" % pct)
        print("spread %.1f%% of the box width  %s (<= %.1f%%)" % (spread, "ok" if spread <= a.tol else "FAIL", a.tol))
        print("left vs right %.1f%%  %s (<= %.1f%%)   top vs bottom %.1f%%  %s" %
              (hpair, "ok" if hpair <= a.pair_tol else "FAIL", a.pair_tol, vpair,
               "ok" if vpair <= a.pair_tol else "FAIL"))
    sys.exit(0 if res["pass"] else 1)

if __name__ == "__main__":
    main()
