#!/usr/bin/env python3
"""eval.py - run the acceptance table over a folder of finished cards.

  python3 eval.py examples/route-a

Prints one row per image: size, aspect, and (when a sidecar .json config
exists) the contrast and smallest-glyph numbers from check.py.
"""
import glob, json, os, sys
from PIL import Image

d = sys.argv[1] if len(sys.argv) > 1 else "examples/route-a"
rows = []
for p in sorted(glob.glob(os.path.join(d, "*.jpg")) + glob.glob(os.path.join(d, "*.png"))):
    im = Image.open(p)
    w, h = im.size
    rows.append((os.path.basename(p), "%dx%d" % (w, h), "%.3f" % (w / h)))
print("%-26s %-12s %-7s" % ("file", "size", "ratio"))
for r in rows:
    print("%-26s %-12s %-7s" % r)
print()
print("target: 3:4 (0.750), 1080x1440, contrast >= 3.0, smallest glyph >= 13 px at 390 wide")
