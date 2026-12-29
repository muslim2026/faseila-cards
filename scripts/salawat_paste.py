#!/usr/bin/env python3
"""salawat_paste.py — paste the ﷺ glyph onto a card the model already drew.

The glyph must never be asked of the image model, and it must never be drawn by
compose.py either: compose's shaper detaches Arabic marks, so the words around the glyph
would come out broken. So the card is drawn by the model (route A) with the salutation
written in words, and this script replaces nothing: it pastes the glyph at a position you
give it, on top of the words or beside them, tinted to the line's colour.

  python3 salawat_paste.py card.jpg --glyph assets/salawat/amiri.png \
      --x 0.62 --y 0.083 --size 0.045 --color "#43290F" --out card-glyph.jpg

  --x, --y    left and BOTTOM of the glyph, as fractions of the card (bottom = baseline)
  --size      glyph height as a fraction of the card height
"""
import argparse
from PIL import Image

def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("--glyph", required=True)
    ap.add_argument("--x", type=float, required=True); ap.add_argument("--y", type=float, required=True)
    ap.add_argument("--size", type=float, default=0.045)
    ap.add_argument("--color", default="#43290F")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    card = Image.open(a.image).convert("RGBA")
    W, H = card.size
    g = Image.open(a.glyph).convert("RGBA")
    h = max(1, int(round(a.size * H)))
    w = max(1, int(round(h * g.width / g.height)))
    g = g.resize((w, h), Image.LANCZOS)
    solid = Image.new("RGBA", g.size, hexrgb(a.color) + (255,))
    solid.putalpha(g.getchannel("A"))
    card.alpha_composite(solid, (int(a.x * W), int(a.y * H) - h))
    card.convert("RGB").save(a.out, quality=95)
    print("pasted %s at (%.3f, %.3f) size %.3f -> %s" % (a.glyph, a.x, a.y, a.size, a.out))

if __name__ == "__main__":
    main()
