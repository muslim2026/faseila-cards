#!/usr/bin/env python3
"""export.py — bring a generated card to the delivery size, 1080x1440 (3:4).

  python3 export.py in.png out.jpg [--width 1080]

The image model returns whatever size it likes (928x1238, 1086x1448 ...).
Delivery is 1080x1440. This resizes without cropping, so nothing the model
drew is lost, and refuses an image whose aspect is far from 3:4.
"""
import argparse, sys
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--width", type=int, default=1080)
a = ap.parse_args()
im = Image.open(a.src).convert("RGB")
w, h = im.size
if abs(w / h - 0.75) > 0.02:
    sys.exit("refusing: %dx%d is %.3f, not 3:4 — regenerate at --aspect-ratio 3:4" % (w, h, w / h))
out = im.resize((a.width, int(round(a.width / 0.75))), Image.LANCZOS)
out.save(a.dst, quality=92)
print("wrote %s %dx%d" % (a.dst, out.size[0], out.size[1]))
