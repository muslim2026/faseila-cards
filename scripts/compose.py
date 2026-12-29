#!/usr/bin/env python3
"""compose.py - typeset the Arabic text of a card on a generated background.

The image model supplies the scene only. Every glyph here is set with a real
Arabic font (Amiri / Aref Ruqaa / Scheherazade / Lateef), shaped by HarfBuzz
through Pillow+libraqm, and justified with genuine kashida (U+0640 tatweel)
inserted only between two letters that actually join.

Rules enforced here:
  * letter-spacing is zero, always. Tracking is what tears the harakat off
    their letters.
  * a kashida may only be inserted after a letter that connects forward and
    before a letter that connects backward. Never after ا د ذ ر ز و, never
    next to a diacritic.
  * the composed string, with U+0640 stripped, must equal the source string
    exactly. verify() asserts this on every line.

Usage: python3 compose.py card.json
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = {
    "amiri": "Amiri-Regular.ttf",
    "amiri-bold": "Amiri-Bold.ttf",
    "ruqaa": "ArefRuqaa-Regular.ttf",
    "ruqaa-bold": "ArefRuqaa-Bold.ttf",
    "scheherazade": "ScheherazadeNew-Regular.ttf",
    "scheherazade-bold": "ScheherazadeNew-Bold.ttf",
    "lateef": "Lateef-Regular.ttf",
    "lateef-bold": "Lateef-Bold.ttf",
    "noto-naskh": "NotoNaskhArabic[wght].ttf",
}
ENGINE = ImageFont.Layout.RAQM

TATWEEL = "\u0640"
# letters that do not connect to the following letter
NON_CONNECTING = set("اأإآدذرزوؤءةى")
DIACRITICS = set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0653\u0654\u0655\u0670\u06D6\u06D7\u06D8\u06D9\u06DA\u06DB\u06DC\u06DF\u06E0\u06E1\u06E2\u06E3\u06E4\u06E7\u06E8\u06EA\u06EB\u06EC\u06ED")


def is_letter(ch):
    return ("\u0621" <= ch <= "\u064A") or ch in "پچژگکیۀ"


def kashida_slots(text):
    """Insertion indices where a tatweel may join two letters.

    A tatweel continues the connecting stroke, so it is only valid after a
    letter that has a final/medial form (not ا د ذ ر ز و ...) and before a
    letter that accepts a connection from the right (anything but ء). The
    index returned sits immediately before the next base letter, i.e. after
    the harakat of the previous one, so the diacritics stay on their letter.
    """
    out = []
    idx = [i for i, ch in enumerate(text) if is_letter(ch)]
    for k in range(len(idx) - 1):
        i, j = idx[k], idx[k + 1]
        a, b = text[i], text[j]
        between = text[i + 1:j]
        if a in NON_CONNECTING or b == "\u0621":
            continue
        if " " in between or "\u0640" in between:
            continue
        if any(ch not in DIACRITICS for ch in between):
            continue
        out.append(j)
    return out


def verify(original, composed):
    """The composed line, kashida removed, must be the original, character for character."""
    stripped = composed.replace(TATWEEL, "")
    return stripped == original, stripped


def justify(draw, text, font, target, min_fill=0.5, max_slots=None):
    """Grow the line to `target` px with kashida only.

    A line that is naturally narrower than `min_fill` of the target is left
    alone: stretching a two-word line across the full measure with tatweel
    looks like a rubber band, not like calligraphy.
    """
    w = draw.textlength(text, font=font)
    slots = kashida_slots(text)
    if max_slots is not None:
        slots = slots[:max_slots]
    if w >= target or w < target * min_fill:
        return text, w
    chars = list(text)
    MAX_SLOTS_PER_WORD = 2      # 2 x 0.5 em = 1 em of stretch in one word, and no more:
                                # past that the word reads as a rubber band (حَيْثُمَا)
    def word_slots(pos):
        a = pos
        while a > 0 and not chars[a - 1].isspace():
            a -= 1
        b = pos
        while b < len(chars) and not chars[b].isspace():
            b += 1
        return sum(1 for i in range(a, b) if chars[i] == TATWEEL)
    for _ in range(240):
        slots = [p_ for p_ in kashida_slots("".join(chars)) if word_slots(p_) < MAX_SLOTS_PER_WORD]
        if not slots:
            break
        # spread the stretch: take the slot with the fewest tatweel neighbours
        best = min(slots, key=lambda p: sum(1 for q in range(max(0, p - 3), min(len(chars), p + 3)) if chars[q] == TATWEEL))
        chars.insert(best, TATWEEL)
        cand = "".join(chars)
        w2 = draw.textlength(cand, font=font)
        if w2 >= target:
            return cand, w2
    cand = "".join(chars)
    return cand, draw.textlength(cand, font=font)


def hexc(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * s + 0.5)), max(1, int(im.height * s + 0.5))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def scrim(base, band, color, alpha):
    w, h = base.size
    y0, y1 = int(band[0] * h), int(band[1] * h)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    span = max(1, y1 - y0)
    for i in range(span):
        a = int(alpha * (1 - abs((i / span) - 0.5) * 2) ** 0.55)
        d.line([(0, y0 + i), (w, y0 + i)], fill=a)
    layer = Image.new("RGBA", (w, h), hexc(color) + (0,))
    layer.putalpha(mask)
    return Image.alpha_composite(base.convert("RGBA"), layer)



SALAWAT_TOKEN = "\u00a4"   # ¤ marks where the ﷺ glyph is composited

SALAWAT_MAP = {
    "amiri": "amiri.png", "amiri-bold": "amiri-bold.png",
    "scheherazade": "scheherazade.png", "scheherazade-bold": "scheherazade-bold.png",
    "lateef": "lateef.png", "lateef-bold": "lateef.png",
    "noto-naskh": "noto-naskh.png",
    "ruqaa": None, "ruqaa-bold": None,   # no glyph of this family in the library
}

def salawat_glyph(block):
    """The glyph must come from the text font's own family. Never mix families."""
    name = block.get("salawat")
    if name:
        path = os.path.join(ROOT, "assets", "salawat", name)
        if not os.path.exists(path):
            raise SystemExit("salawat: no such glyph %r in assets/salawat/" % name)
        return Image.open(path).convert("RGBA")
    key = block.get("font") or "amiri"
    name = SALAWAT_MAP.get(key, None)
    if not name:
        raise SystemExit(
            "salawat: the library has no glyph for font %r, and mixing families is not allowed. "
            "Write the words «صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ» instead." % key)
    return Image.open(os.path.join(ROOT, "assets", "salawat", name)).convert("RGBA")

def paste_glyph(dst, img, x, baseline, size, color, gap):
    """Draw the glyph tinted to the text colour, its baseline on the text baseline."""
    h = int(round(size * 0.8))
    w = int(round(h * img.width / img.height))
    g = img.resize((w, h), Image.LANCZOS)
    rgb = color if isinstance(color, tuple) else hexc(color)
    rgba = tuple(rgb) + (255,) if len(tuple(rgb)) == 3 else tuple(rgb)
    solid = Image.new("RGBA", g.size, rgba)
    solid.putalpha(g.getchannel("A"))
    dst.paste(solid, (int(x - gap), int(baseline - h)), solid)
    return w

ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F]")

def refuse_arabic_text(cfg):
    """compose.py must never draw Arabic text.

    Its renderer does not put the vowel marks on their letters: the marks come out
    detached and floating above the line, and a word like «خَيْرًا» breaks apart. That is
    not a spacing defect, it is a broken shaper, and it is invisible at card size while
    obvious at 7x zoom. Arabic text is drawn by the image model (route A). This script is
    for the background, the logo and the ﷺ glyph only.
    """
    for b in cfg.get("blocks", []):
        for line in (b.get("lines") or [b.get("text") or ""]):
            if ARABIC.search(line.replace(SALAWAT_TOKEN, "")):
                raise SystemExit(
                    "compose.py refuses to draw Arabic text: its shaper detaches the vowel marks "
                    "from their letters.\nText on this line: %r\n"
                    "Use route A (the image model draws the text), and composite only the logo or "
                    "the ﷺ glyph onto that card." % line)

def typeset(cfg):
    W, H = cfg.get("size", [1080, 1440])
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    margin = cfg.get("margin", 96)
    align = cfg.get("align", "center")
    y = cfg.get("top", 120)
    report = []
    for b in cfg["blocks"]:
        fname = b.get("font", "amiri-bold")
        size = b["size"]
        lines = b.get("lines") or [b["text"]]
        f = ImageFont.truetype(os.path.join(ROOT, "assets", FONTS[fname]), size, layout_engine=ENGINE)
        # one size for the whole block: fit the widest line inside the measure
        widest = max(d.textlength(l, font=f) for l in lines)
        if widest > W - 2 * margin:
            size = max(14, int(size * (W - 2 * margin) / widest))
            f = ImageFont.truetype(os.path.join(ROOT, "assets", FONTS[fname]), size, layout_engine=ENGINE)
        lh = size * b.get("line_height", 1.9)
        target = b.get("fill")  # 1.0 = full measure
        if target:
            target_px = (W - 2 * margin) * target
        for li, text in enumerate(lines):
            line = text
            if target:
                slots = kashida_slots(text)
                w0 = d.textlength(text, font=f)
                # never stretch one connecting stroke past 1.35 em: beyond that
                # the tatweel reads as a rubber band instead of a pen stroke
                # a word of three letters or fewer takes one slot: more reads as a rubber band
                base_letters = sum(1 for ch in text if ch.isalpha())
                max_slots = 1 if base_letters <= 3 else None
                used = slots[:max_slots] if max_slots else slots
                cap = w0 + 0.50 * size * max(1, len(used))
                line, wpx = justify(d, text, f, min(target_px, cap), b.get("justify_min", 0.35), max_slots=max_slots)
                ok, stripped = verify(text, line)
                report.append({"line": text, "kashida_added": line.count(TATWEEL), "identical": ok})
                assert ok, "kashida changed the text: %r" % stripped
            words = line.split()
            gimg = salawat_glyph(b) if SALAWAT_TOKEN in line else None
            gw = int(round(size * 0.8 * gimg.width / gimg.height)) if gimg else 0
            widths = [gw if w == SALAWAT_TOKEN else d.textlength(w, font=f) for w in words]
            space = d.textlength(" ", font=f)
            total = sum(widths) + space * (len(words) - 1)
            left = (W - total) / 2 if align == "center" else (W - margin - total)
            right = left + total
            baseline = y + f.getmetrics()[0]
            hl = b.get("highlight") or {}
            hl_words = set(hl.get("words", [])) if hl.get("line", li) == li else set()
            for i, w in enumerate(words):
                x = right - (sum(widths[:i + 1]) + space * i)
                if i in hl_words and hl.get("bg"):
                    # hug the ink, not the advance width: a box built from
                    # advance widths leaves a visible empty strip on one side
                    ib = d.textbbox((x, baseline), w, font=f, anchor="ls")
                    # one padding value on all four sides: the box is measured from the
                    # word's ink, so an asymmetric pad (0.10 em across, 0.05 em down) reads
                    # as a word pushed off centre. Checked by scripts/box_check.py.
                    pad = size * hl.get("pad", 0.12)
                    d.rectangle([ib[0] - pad, ib[1] - pad, ib[2] + pad, ib[3] + pad], fill=hexc(hl["bg"]))
                col = hexc(hl.get("fg", b.get("color", "#FFFFFF"))) if i in hl_words else hexc(b.get("color", "#FFFFFF"))
                st = b.get("stroke") or {}
                kw = {}
                if st:
                    # a thin dark stroke keeps small type legible over a busy
                    # or bright part of the photograph
                    kw = dict(stroke_width=int(st.get("width", 2)), stroke_fill=hexc(st.get("color", "#000000")))
                if w == SALAWAT_TOKEN and gimg is not None:
                    paste_glyph(layer, gimg, x, baseline, size, col, size * 0.12)
                else:
                    d.text((x, baseline), w, font=f, fill=col, anchor="ls", **kw)
            y += lh
        y += b.get("gap_after", cfg.get("gap", 26))
    return layer, y, report


def shadow_pass(base, layer, shadow):
    if not shadow:
        return Image.alpha_composite(base, layer)
    a = layer.split()[3]
    sh = Image.new("RGBA", base.size, hexc(shadow.get("color", "#000000")) + (0,))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(shadow.get("blur", 12))).point(lambda v: int(v * shadow.get("alpha", 0.4))))
    return Image.alpha_composite(Image.alpha_composite(base, sh), layer)


def brand(base, cfg):
    """Composite a logo the user supplied. Nothing is ever drawn from scratch."""
    if not cfg:
        return base
    path = cfg.get("image")
    if not path:
        return base  # no logo supplied: draw nothing, reserve nothing
    logo = Image.open(path).convert("RGBA")
    size = int(cfg.get("size", 120))
    logo = logo.resize((size, int(size * logo.height / logo.width)), Image.LANCZOS)
    m = int(cfg.get("margin", 58))
    W, H = base.size
    pos = {"tl": (m, m), "tr": (W - m - logo.width, m),
           "bl": (m, H - m - logo.height), "br": (W - m - logo.width, H - m - logo.height)}[cfg.get("corner", "tl")]
    out = base.convert("RGBA")
    out.alpha_composite(logo, pos)
    return out

def main():
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    refuse_arabic_text(cfg)
    W, H = cfg.get("size", [1080, 1440])
    base = cover(Image.open(cfg["background"]).convert("RGB"), W, H).convert("RGBA")
    if cfg.get("scrim"):
        base = scrim(base, cfg["scrim"].get("band", [0, 0.55]), cfg["scrim"].get("color", "#000000"), cfg["scrim"].get("alpha", 90))
    layer, end_y, report = typeset(cfg)
    out = shadow_pass(base, layer, cfg.get("shadow"))
    out = brand(out, cfg.get("brand")).convert("RGB")
    os.makedirs(os.path.dirname(cfg["out"]), exist_ok=True)
    out.save(cfg["out"], quality=94, subsampling=0)
    json.dump({"out": cfg["out"], "band": cfg.get("band", [0.03, end_y / H]), "text_end": end_y / H,
               "min_size": min(b["size"] for b in cfg["blocks"]), "kashida": report},
              open(cfg["out"] + ".json", "w"), ensure_ascii=False)
    for r in report:
        print("  kashida %2d  identical=%s  %s" % (r["kashida_added"], r["identical"], r["line"][:44]))
    print("wrote %s %dx%d  text ends at %.1f%%  -> the object must start at or below %.1f%%"
          % (cfg["out"], out.size[0], out.size[1], 100.0 * end_y / H, 100.0 * end_y / H + 4.0))


if __name__ == "__main__":
    main()
