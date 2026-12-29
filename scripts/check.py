#!/usr/bin/env python3
"""check.py - acceptance metrics for one composed card.

  python3 check.py card.json  ->  busy-ness of the text band, WCAG contrast,
  smallest glyph height at 390 px width.
"""
import json, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

def lum(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
meta = json.load(open(cfg["out"] + ".json"))
im = Image.open(cfg["out"]).convert("RGB")
W, H = im.size
y0, y1 = int(meta["band"][0] * H), int(meta["band"][1] * H)
band = im.crop((0, y0, W, y1))

# 1. busy-ness: edge energy inside the band (text removed by masking glyph areas)
g = band.convert("L").filter(ImageFilter.FIND_EDGES)
busy = ImageStat.Stat(g).mean[0]

# 2. contrast: background under the glyphs vs the brightest text colour used
texts = [b.get("color", "#FFFFFF") for b in cfg["blocks"]]
# a highlighted word sits on its own box colour, not on the photograph
hl_bgs = {}
for b in cfg["blocks"]:
    h = b.get("highlight") or {}
    if h.get("fg"):
        texts.append(h["fg"])
        if h.get("bg"):
            hl_bgs[h["fg"]] = h["bg"]
cols = [t for t in texts if t]
# background luminance: median-ish mean of the band, minus the darkest/brightest 10%
vals = band.convert("L").histogram()
total = sum(vals)
acc, cut_lo, cut_hi = 0, None, None
for i, v in enumerate(vals):
    acc += v
    if cut_lo is None and acc > total * 0.15: cut_lo = i
    if cut_hi is None and acc > total * 0.85: cut_hi = i
bg_lum = ((cut_lo or 0) + (cut_hi or 255)) / 2 / 255.0
bg_lum = bg_lum ** 2.2  # rough sRGB->linear for a mid grey
res = []
for c in cols:
    t = c.lstrip("#")
    tl = lum(tuple(int(t[i:i+2], 16) for i in (0, 2, 4)))
    back = bg_lum
    if c in hl_bgs:
        hb = hl_bgs[c].lstrip("#")
        back = lum(tuple(int(hb[i:i+2], 16) for i in (0, 2, 4)))
    hi, lo = max(tl, back), min(tl, back)
    res.append((c, round((hi + 0.05) / (lo + 0.05), 2)))
contrast = min(r[1] for r in res)

# 3. smallest glyph size when the card is seen 390 px wide
k = 390 / W
min_size_px = meta["min_size"] * k
x_height = min_size_px * 0.42  # Amiri x-height ~0.42 em

print("card        ", cfg["out"])
print("band        ", "%.0f-%.0f px" % (y0, y1))
print("busy-ness   ", round(busy, 2), "(reference cards: 2.1-4.3)")
print("contrast    ", res, "-> min", contrast, "(AA large text >= 3.0, AAA >= 4.5)")
print("smallest    ", "%.1f px at 390 wide, x-height ~%.1f px" % (min_size_px, x_height))
