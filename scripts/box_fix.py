#!/usr/bin/env python3
"""box_fix.py — equalise the padding of a highlight box WITHOUT redrawing the text.

The box is a shape; the word inside it is the model's ink. When the box is off centre the
fix is to move the box's edges, never to set the word again: the ink is left exactly as
the model drew it, and only the crimson and the paper around it change.

  python3 box_fix.py card.jpg --out card-fixed.jpg [--box "#8E1B1B"]

Steps: find the box, find the word's ink inside it, measure the four paddings, choose one
target padding (the median, never below 8 px), then paint crimson where the box grows and
paper (sampled just outside the box) where it shrinks. Run scripts/box_check.py after.
"""
import argparse, statistics, sys
from PIL import Image

def lum(p):
    return (0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) / 255.0

def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def find_box(px, W, H, col):
    br, bg_, bb = hexrgb(col)
    def is_box(p):
        r, g, b = p
        return ((r - br) ** 2 + (g - bg_) ** 2 + (b - bb) ** 2) ** 0.5 < 55 and r > g + 55 and r > b + 55
    grid = [[1 if is_box(px[x, y]) else 0 for x in range(W)] for y in range(H)]
    rows = [sum(r) for r in grid]
    if max(rows) < 40:
        sys.exit("no box found; pass --box with its colour")
    top = max(rows); keep = [i for i, c in enumerate(rows) if c >= 0.5 * top]
    y0, y1 = keep[0], keep[-1]
    cols = [sum(grid[y][x] for y in range(y0, y1 + 1)) for x in range(W)]
    ct = max(cols); keepx = [i for i, c in enumerate(cols) if c >= 0.5 * ct]
    return keepx[0], y0, keepx[-1], y1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("--out", required=True)
    ap.add_argument("--box", default="#8E1B1B")
    ap.add_argument("--min-pad", type=int, default=8)
    a = ap.parse_args()
    im = Image.open(a.image).convert("RGB")
    W, H = im.size
    px = im.load()
    x0, y0, x1, y1 = find_box(px, W, H, a.box)
    # the detected edge sits 1-2 px inside the real one (anti-aliasing); include it,
    # otherwise every growth band starts on the box's own edge pixel and is refused
    x0, y0, x1, y1 = max(0, x0 - 2), max(0, y0 - 2), min(W - 1, x1 + 2), min(H - 1, y1 + 2)
    box_l = lum(px[(x0 + x1) // 2, y0 + 2])
    ink = [(x, y) for y in range(y0 + 4, y1 - 3) for x in range(x0 + 4, x1 - 3)
           if lum(px[x, y]) > box_l + 0.25]
    if len(ink) < 50:
        sys.exit("no light ink inside the box")
    ix0, ix1 = min(p[0] for p in ink), max(p[0] for p in ink)
    iy0, iy1 = min(p[1] for p in ink), max(p[1] for p in ink)
    pads = [ix0 - x0, x1 - ix1, iy0 - y0, y1 - iy1]
    # growing the box is seamless (crimson over paper); shrinking paints flat paper over
    # the paper's texture and leaves a visible strip. So grow to the widest gap, and only
    # shrink when growing would paint over a neighbouring word.
    def clear(bx0, by0, bx1, by1):
        """True when the band is empty paper (no ink to paint over)."""
        for y in range(max(0, by0), min(H, by1)):
            for x in range(max(0, bx0), min(W, bx1)):
                if lum(px[x, y]) < 0.55:
                    return False
        return True

    def bands_ok(pad):
        ok = True
        if ix0 - pad < x0:                      # growth on the left
            ok = ok and clear(ix0 - pad, y0, x0, y1)
        if ix1 + pad + 1 > x1:                  # growth on the right
            ok = ok and clear(x1 + 1, y0, ix1 + pad + 1, y1)
        if iy0 - pad < y0:                      # growth on top
            ok = ok and clear(x0, iy0 - pad, x1, y0)
        if iy1 + pad + 1 > y1:                  # growth at the bottom
            ok = ok and clear(x0, y1 + 1, x1, iy1 + pad + 1)
        return ok

    pad = max(pads)
    while pad > a.min_pad and not bands_ok(pad):
        pad -= 1
    nx0, ny0, nx1, ny1 = ix0 - pad, iy0 - pad, ix1 + pad, iy1 + pad
    # paper colour: a ring just outside the old box, away from the ink
    ring = []
    for y in range(max(0, y0 - 14), min(H, y1 + 15)):
        for x in range(max(0, x0 - 14), min(W, x1 + 15)):
            if x0 - 14 <= x < x0 - 3 or x1 + 3 < x <= x1 + 14 or y0 - 14 <= y < y0 - 3 or y1 + 3 < y <= y1 + 14:
                ring.append(px[x, y])
    paper = tuple(int(statistics.median([p[i] for p in ring])) for i in range(3))
    crimson = hexrgb(a.box)
    out = im.copy(); op = out.load()
    def fill(bx0, by0, bx1, by1, colour):
        for y in range(max(0, by0), min(H, by1)):
            for x in range(max(0, bx0), min(W, bx1)):
                op[x, y] = colour
    def mirror(bx0, by0, bx1, by1, axis, edge, shift=0):
        """Paper continues the texture: copy the paper just outside, mirrored about the edge.
        A flat colour patch reads as a strip at 7x zoom; mirrored texture does not."""
        for y in range(max(0, by0), min(H, by1)):
            for x in range(max(0, bx0), min(W, bx1)):
                sx, sy = x, y
                # a block of paper shifted in from just outside the box: the texture is
                # locally uniform, so a shifted copy blends where a flat fill or a mirror
                # leaves a strip you can see at 7x
                if axis == "x":
                    sx = x - shift if edge < x else x + shift
                else:
                    sy = y - shift if edge < y else y + shift
                sx = min(W - 1, max(0, sx)); sy = min(H - 1, max(0, sy))
                op[x, y] = px[sx, sy]
    # grow: crimson beyond the old edge; shrink: paper over the band that leaves the box
    E = 2   # the old edge is anti-aliased; erase two pixels past it or a sliver stays
    shift = max(6, nx0 - x0 + E)
    if nx0 < x0: fill(nx0, ny0 - E, x0, ny1 + E, crimson)
    else:        mirror(x0 - E, ny0 - E, nx0, ny1 + E, "x", x0 - E, shift)
    if nx1 > x1: fill(x1 + 1, ny0 - E, nx1 + 1, ny1 + E, crimson)
    else:        mirror(nx1 + 1, ny0 - E, x1 + 1 + E, ny1 + E, "x", x1 + 1 + E, shift)
    if ny0 < y0: fill(nx0 - E, ny0, nx1 + 1 + E, y0, crimson)
    else:        mirror(nx0 - E, y0 - E, nx1 + 1 + E, ny0, "y", y0 - E, max(6, y0 - ny0 + E))
    if ny1 > y1: fill(nx0 - E, y1 + 1, nx1 + 1 + E, ny1 + 1, crimson)
    else:        mirror(nx0 - E, ny1 + 1, nx1 + 1 + E, y1 + 1 + E, "y", y1 + 1 + E, max(6, y1 - ny1 + E))
    out.save(a.out, quality=95)
    print("old box %dx%d at (%d,%d)  padding %s" % (x1 - x0, y1 - y0, x0, y0, pads))
    print("target padding %d -> new box %dx%d at (%d,%d)" % (pad, nx1 - nx0, ny1 - ny0, nx0, ny0))
    print("wrote", a.out)

if __name__ == "__main__":
    main()
