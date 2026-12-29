# Template — Faseila card prompt (English, the one actually used for generation)

> Fill every [bracket]. Do not drop a section. The order is the method.

---

## BACKGROUND

A "[scene: narrow sandstone canyon at first light / wet stone at night / cream paper in window light]".
"[Light: a single shaft entering from upper centre, a low sunset, a thin side light]",
"[Texture: coarse stone, polished marble, handmade paper]",
"[Atmosphere: thin incense smoke, suspended dust, cold clarity]".
No letters, no ornament.

## TYPOGRAPHY

Near the upper centre, place this attribution line:
"[one of: قَالَ رَسُولُ اللهِ صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ / قَالَ النَّبِيُّ صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ / قَالَ عَبْدُ اللهِ بْنُ مَسْعُودٍ (a Companion's saying, no salutation) — omit the line entirely for a Quran verse]"

Write the salutation as words, never as the single glyph ﷺ: image models cannot draw that ligature and fail on it.
in elegant thin Arabic lettering, small, muted, generously spaced.

Below it, create [n] large centred lines, in this order:
"[line 1]"
"[line 2]"
"[line 3]"

Use "[Amiri Bold / Aref Ruqaa / ...]", one consistent optical size across all lines, wide line spacing.
Introduce deliberate horizontal elongations (kashida) on connected words to set the line width: kashida only after a letter with a final or medial form, never after ا د ذ ر ز و, never before a hamza, and after the previous letter's vowel marks. No slot may grow past half the letter height, and a word of three letters or fewer takes at most one slot, otherwise it reads as a rubber band. Letter-spacing must be zero; do not pad between letters.

## OBJECT

"[The single symbolic object]" in the lower third, "[position: centre-left, angled]", "[light relationship: lit on one edge, held partly in shadow]", "[scale: one third of the width]".
The object translates one action in the text; it does not repeat it. No second object.
If the object is an open book, its pages are blank: no letters, no pseudo-script, no ruled lines that read as writing.

## SOURCE

Directly below the text block:
"[سُورَةُ البَقَرَةِ: ١٥٢]" (whole verse) · "[مِنْ سُورَةِ طه: ١١٤]" (part of a verse) · "[رَوَاهُ الْبُخَارِيُّ ٦٠١٨]" · "[أَخْرَجَهُ التِّرْمِذِيُّ ٢٦٤٦]" · "[رَوَاهُ الْبُخَارِيُّ ١٢٧ مَوْقُوفًا]" (a Companion's saying: the word مَوْقُوفًا is mandatory, see prompts/athar.md)
on the same dark field as the text, never over a bright area. Size it to stay readable when the card is 390 px wide: at least 36 px on a 1080 px wide card.

## COLOR PALETTE

"[five values]: [1], [2], [3], [4], [5]". Example: deep navy, ivory, muted gold, stone grey, copper.

## COMPOSITION

The upper two thirds carry the typography, the lower third the object, generous negative space between them, no crowding. The typography dominates; the object serves it. The citation always sits in square brackets, on the same field as the text - dark or light, each with its own measured ink (>= 4.5:1). The last line of the TEXT never passes 62% of the height. The citation is not part of that number: it sits directly under the text, ends before 70%, and leaves at least 4% between itself and the top of the object.

## LOGO (optional)

If the user supplied a logo file: it is composited afterwards, unchanged, in the requested corner; it is never drawn by the image model, never redrawn, never re-lettered.
If no file was supplied: leave this section out of the prompt entirely.

## NO MARKS

No logo, monogram, brand mark, signature or watermark anywhere in the image. No empty reserved area for one.


## STRICT TEXT RULE

Render every Arabic phrase exactly as specified, in the order given. Do not translate, paraphrase, omit, duplicate or add text. Every diacritic, shadda and madda stays in its place. Bespoke connected calligraphic letterforms, not ordinary compact font glyphs.
No additional letters or words, no English text, no watermark, no frame or ornament, no distorted hands or fingers. And no mark above a letter that does not carry it: no detached hamza floating in the empty space above an alif or a ya that has none, no stray dot or diacritic separated from its letter, no mark belonging to a word repeated over another word. Every mark in the image rests on the letter that requires it.
