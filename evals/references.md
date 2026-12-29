# جدول المراجع — كل مسار يسمّيه ملف في الحزمة

يُولَّد بـ`python3 scripts/linkcheck.py --table`. عمود «يوجد» هو نتيجة الفحص، والعمود الأخير يسمّي الملفات التي تسمّي المسار.

```
path                                                 exists   referenced by
00-comparison.png                                    yes      examples/invalid-route-b-broken-shaper/README.md
00-uthmani-rasm-test.jpg                             yes      examples/invalid-route-b-broken-shaper/README.md
01-glyph.jpg                                         yes      CHANGELOG.md, examples/invalid-route-b-broken-shaper/README.md
02-words.jpg                                         yes      CHANGELOG.md, assets/salawat/INDEX.md, examples/invalid-route-b-broken-shaper/README.md
03-bukhari-6018.jpg                                  yes      CHANGELOG.md, examples/invalid-route-b-broken-shaper/README.md, examples/route-b/03-bukhari-6018.meta.json
03-glyph-large.jpg                                   yes      CHANGELOG.md, assets/salawat/INDEX.md, examples/invalid-route-b-broken-shaper/README.md
A3-baqarah-152.txt                                   yes      prompts/library-en.md
Amiri-Bold.ttf                                       yes      scripts/compose.py
Amiri-Regular.ttf                                    yes      scripts/compose.py
ArefRuqaa-Bold.ttf                                   yes      scripts/compose.py
ArefRuqaa-Regular.ttf                                yes      scripts/compose.py
B3-sharh-5.txt                                       yes      prompts/library-en.md
C3-bukhari-6018.txt                                  yes      prompts/library-en.md
D4-bukhari-10-v4.txt                                 yes      prompts/library-en.md
E-sharh-6.txt                                        yes      prompts/instances/README.md
F-taha-114.txt                                       yes      prompts/instances/README.md
Lateef-Bold.ttf                                      yes      scripts/compose.py
Lateef-Regular.ttf                                   yes      scripts/compose.py
README.md                                            yes      CHANGELOG.md
SKILL.md                                             yes      CHANGELOG.md, README.md, SKILL.md
ScheherazadeNew-Bold.ttf                             yes      scripts/compose.py
ScheherazadeNew-Regular.ttf                          yes      scripts/compose.py
accent_check.py                                      yes      CHANGELOG.md, README.md, evals/RESULTS.md
amiri-bold.png                                       yes      assets/salawat/INDEX.md, assets/salawat/index.json, scripts/compose.py
amiri.png                                            yes      assets/salawat/INDEX.md, assets/salawat/index.json, scripts/compose-example.json
assets/salawat/INDEX.md                              yes      CHANGELOG.md, SKILL.md, examples/invalid-route-b-broken-shaper/README.md
assets/salawat/amiri.png                             yes      scripts/salawat_paste.py
athar-tirmidhi-2646.jpg                              yes      examples/athar/athar-tirmidhi-2646.meta.json, prompts/meta-template.json
compose.py                                           yes      SKILL.md, assets/salawat/INDEX.md, evals/RESULTS.md
ctrl-1-sukun-moved.txt                               yes      scripts/selftest.py
ctrl-4-copied-vocalized.txt                          yes      scripts/selftest.py
ctrl-5-identical.txt                                 yes      scripts/selftest.py
evals/RESULTS.md                                     yes      CHANGELOG.md
evals/benchmark.md                                   yes      CHANGELOG.md
evals/references.md                                  yes      CHANGELOG.md
evals/test-set.md                                    yes      evals/RESULTS.md
examples/athar/athar-tirmidhi-2646.jpg               yes      prompts/athar.md, scripts/selftest.py, transcripts/athar-tirmidhi-2646.txt
examples/athar/attempt1-tirmidhi-2646.jpg            yes      examples/athar/athar-tirmidhi-2646.meta.json, prompts/meta-template.json
examples/attempts/athar-mawquf-bukhari-127-br2.jpg   yes      examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json, transcripts/final-09-mawquf.notes.txt
examples/attempts/athar-mawquf-bukhari-127.jpg       yes      examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json
examples/attempts/ayah-2-152-complete-br4.jpg        yes      examples/rejected/final-08-ayah.read3-notes.txt, examples/route-a/final-08-ayah-2-152.meta.json
examples/attempts/ayah-2-152-min-sura-br.jpg         yes      examples/route-a/final-08-ayah-2-152.meta.json
examples/attempts/bg3-book.jpg                       yes      scripts/compose-example.json
examples/invalid-route-b-broken-shaper/00-comparison.png yes      CHANGELOG.md
examples/rejected/burnt-umber-invisible-3.12.jpg     yes      CHANGELOG.md, examples/rejected/burnt-umber-invisible-3.12.meta.json, transcripts/final-05-umber.read1.txt
examples/rejected/final-08-ayah-2-152-truncated.jpg  yes      examples/route-a/final-08-ayah-2-152.meta.json
examples/route-a                                     yes      SKILL.md, evals/test-set.md, scripts/eval.py
examples/route-a/final-03.jpg                        yes      ledger/variety-ledger.json, prompts/verification.md, transcripts/final-03.read1.txt
examples/route-a/final-03.meta.json                  yes      CHANGELOG.md
examples/route-a/final-06-cream-gold.jpg             yes      ledger/variety-ledger.json, transcripts/final-06-cream-gold.read1.txt, transcripts/final-06-cream-gold.read2.txt
examples/route-a/final-08-ayah-2-152.jpg             yes      examples/rejected/README.md, examples/rejected/final-08-ayah-truncated.read1.txt, examples/rejected/final-08-ayah-truncated.read2.txt
examples/route-a/final-09-athar-mawquf-bukhari-127.jpg yes      ledger/variety-ledger.json, prompts/variety.md, scripts/selftest.py
examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json yes      scripts/selftest.py
examples/route-b/03-bukhari-6018.jpg                 yes      examples/invalid-route-b-broken-shaper/README.md, examples/route-b/03-bukhari-6018.jpg.json, scripts/compose-example.json
examples/salawat/01-glyph.jpg                        yes      assets/salawat/INDEX.md, examples/salawat/01-glyph.jpg.json
examples/salawat/02-words.jpg                        yes      examples/salawat/02-words.jpg.json
examples/salawat/03-glyph-large.jpg                  yes      examples/salawat/03-glyph-large.jpg.json
export.py                                            yes      evals/test-set.md
final-03.jpg                                         yes      examples/route-a/final-03.meta.json
final-06-cream-gold.jpg                              yes      examples/route-a/final-06-cream-gold.meta.json
final-08-ayah-2-152.jpg                              yes      examples/route-a/final-08-ayah-2-152.meta.json
final-09-athar-mawquf-bukhari-127.jpg                yes      examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json
gulzar.png                                           yes      assets/salawat/INDEX.md, assets/salawat/index.json
lateef.png                                           yes      assets/salawat/INDEX.md, assets/salawat/index.json, scripts/compose.py
ledger/variety-ledger.json                           yes      SKILL.md, examples/route-a/final-08-ayah-2-152.meta.json, examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json
linkcheck.py                                         yes      README.md, scripts/selftest.py
measure.py                                           yes      CHANGELOG.md, README.md, SKILL.md
meta-template.json                                   yes      CHANGELOG.md, evals/RESULTS.md
noto-naskh.png                                       yes      assets/salawat/INDEX.md, assets/salawat/index.json, scripts/compose.py
noto-nastaliq.png                                    yes      assets/salawat/INDEX.md, assets/salawat/index.json
noto-sans-arabic.png                                 yes      assets/salawat/INDEX.md, assets/salawat/index.json
prompts/athar.md                                     yes      CHANGELOG.md, SKILL.md, evals/RESULTS.md
prompts/library-en.md                                yes      SKILL.md
prompts/meta-template.json                           yes      SKILL.md, evals/RESULTS.md, prompts/instances/README.md
prompts/template-en.md                               yes      SKILL.md
prompts/variety.md                                   yes      CHANGELOG.md, SKILL.md, evals/RESULTS.md
prompts/verification.md                              yes      CHANGELOG.md, README.md, SKILL.md
read_guard.py                                        yes      CHANGELOG.md, README.md, evals/RESULTS.md
scheherazade-bold.png                                yes      assets/salawat/index.json, scripts/compose.py
scheherazade.png                                     yes      assets/salawat/INDEX.md, assets/salawat/index.json, scripts/compose.py
scripts/accent_check.py                              yes      SKILL.md, evals/RESULTS.md, prompts/verification.md
scripts/box_check.py                                 yes      SKILL.md, prompts/verification.md, scripts/box_fix.py
scripts/check.py                                     yes      SKILL.md
scripts/compose-example.json                         yes      evals/RESULTS.md, examples/route-b/03-bukhari-6018.meta.json, scripts/compose-schema.md
scripts/compose-schema.md                            yes      CHANGELOG.md, SKILL.md, evals/RESULTS.md
scripts/compose.py                                   yes      SKILL.md
scripts/eval.py                                      yes      SKILL.md, evals/test-set.md
scripts/export.py                                    yes      SKILL.md
scripts/linkcheck.py                                 yes      CHANGELOG.md, SKILL.md, evals/references.md
scripts/measure.py                                   yes      SKILL.md, evals/test-set.md
scripts/read_guard.py                                yes      SKILL.md, evals/RESULTS.md, prompts/verification.md
scripts/readfile.py                                  yes      CHANGELOG.md, SKILL.md, evals/RESULTS.md
scripts/salawat_paste.py                             yes      SKILL.md, assets/salawat/INDEX.md
scripts/selftest.py                                  yes      CHANGELOG.md, README.md, SKILL.md
scripts/trace_check.py                               yes      SKILL.md, evals/RESULTS.md, prompts/meta-template.json
scripts/transcribe_check.py                          yes      SKILL.md, evals/RESULTS.md, evals/test-set.md
scripts/variety.py                                   yes      CHANGELOG.md, SKILL.md, evals/RESULTS.md
scripts/verify_text.py                               yes      SKILL.md, evals/test-set.md
selftest.py                                          yes      README.md
source-athar-fullvocalized.txt                       yes      scripts/selftest.py
source-athar-tirmidhi-2646.txt                       yes      scripts/selftest.py
source-final-08.txt                                  yes      scripts/selftest.py
source-final-09.txt                                  yes      scripts/selftest.py
template-ar.md                                       yes      SKILL.md, prompts/library-ar.md
template-en.md                                       yes      prompts/library-en.md, prompts/template-ar.md
test-set.md                                          yes      evals/RESULTS.md
trace_check.py                                       yes      CHANGELOG.md, README.md, evals/RESULTS.md
transcribe_check.py                                  yes      CHANGELOG.md, README.md, SKILL.md
transcripts/athar-tirmidhi-2646.txt                  yes      examples/athar/athar-tirmidhi-2646.meta.json, prompts/meta-template.json
transcripts/crops/L0.jpg                             yes      transcripts/final-03.read1.txt
transcripts/crops/L2.jpg                             yes      transcripts/final-03.read1.txt, transcripts/final-03.read2.txt
transcripts/crops/L3.jpg                             yes      transcripts/final-03.read1.txt, transcripts/final-03.read2.txt
transcripts/crops/L4.jpg                             yes      transcripts/final-03.read1.txt, transcripts/final-03.read2.txt
transcripts/crops/L5.jpg                             yes      transcripts/final-03.read1.txt
transcripts/crops/a7_c0.jpg                          yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/a7_l1_0.jpg                        yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/a7_l1_1.jpg                        yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/a7_l1_2.jpg                        yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/a7_l2_0.jpg                        yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/a7_l2_1.jpg                        yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/a7_l2_2.jpg                        yes      examples/rejected/final-08-ayah-truncated.read1.txt
transcripts/crops/b7_c.jpg                           yes      examples/rejected/final-08-ayah-truncated.read2.txt
transcripts/crops/b7_l1_a.jpg                        yes      examples/rejected/final-08-ayah-truncated.read2.txt
transcripts/crops/b7_l1_b.jpg                        yes      examples/rejected/final-08-ayah-truncated.read2.txt
transcripts/crops/b7_l2_a.jpg                        yes      examples/rejected/final-08-ayah-truncated.read2.txt
transcripts/crops/b7_l2_b.jpg                        yes      examples/rejected/final-08-ayah-truncated.read2.txt
transcripts/crops/c0.jpg                             yes      transcripts/ctrl-4-copied-vocalized.txt, transcripts/final-06-cream-gold.read1.txt
transcripts/crops/c1.jpg                             yes      transcripts/ctrl-4-copied-vocalized.txt, transcripts/final-06-cream-gold.read1.txt
transcripts/crops/c3.jpg                             yes      transcripts/final-06-cream-gold.read1.txt
transcripts/crops/c4.jpg                             yes      transcripts/final-06-cream-gold.read1.txt
transcripts/crops/c5.jpg                             yes      transcripts/final-06-cream-gold.read1.txt
transcripts/crops/c6.jpg                             yes      transcripts/final-06-cream-gold.read1.txt
transcripts/crops/d6a.jpg                            yes      transcripts/final-06-cream-gold.read2.txt
transcripts/crops/d6b.jpg                            yes      transcripts/final-06-cream-gold.read2.txt
transcripts/crops/q1L.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q1R.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q2L.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q2R.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q3L.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q3R.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q4L.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/q4R.jpg                            yes      transcripts/final-08-ayah.read1.txt
transcripts/crops/qcit.jpg                           yes      transcripts/final-08-ayah.read1.txt, transcripts/final-08-ayah.trace.txt
transcripts/crops/r1_attr.jpg                        yes      transcripts/final-09-mawquf.notes.txt, transcripts/final-09-mawquf.read1.txt
transcripts/crops/r1_cit.jpg                         yes      transcripts/final-09-mawquf.notes.txt, transcripts/final-09-mawquf.read1.txt, transcripts/final-09-mawquf.trace.txt
transcripts/crops/r1_l1L.jpg                         yes      transcripts/final-09-mawquf.notes.txt, transcripts/final-09-mawquf.read1.txt
transcripts/crops/r1_l1R.jpg                         yes      transcripts/final-09-mawquf.notes.txt, transcripts/final-09-mawquf.read1.txt
transcripts/crops/r1_l2L.jpg                         yes      transcripts/final-09-mawquf.notes.txt, transcripts/final-09-mawquf.read1.txt
transcripts/crops/r1_l2R.jpg                         yes      transcripts/final-09-mawquf.notes.txt, transcripts/final-09-mawquf.read1.txt
transcripts/crops/r1a.jpg                            yes      transcripts/final-05-umber.read1.txt
transcripts/crops/r1b.jpg                            yes      transcripts/final-05-umber.read2.txt
transcripts/crops/r1c.jpg                            yes      transcripts/final-05-umber.read1.txt
transcripts/crops/r1d.jpg                            yes      transcripts/final-05-umber.read2.txt
transcripts/crops/r1e.jpg                            yes      transcripts/final-05-umber.read2.txt
transcripts/crops/r8_nun.jpg                         yes      transcripts/final-08-ayah.read2.txt
transcripts/crops/s8_l12L.jpg                        yes      prompts/verification.md, transcripts/final-08-ayah.read2.txt
transcripts/crops/s8_l12R.jpg                        yes      prompts/verification.md, transcripts/final-08-ayah.read2.txt
transcripts/crops/s8_l34L.jpg                        yes      transcripts/final-08-ayah.read2.txt
transcripts/crops/s8_l34R.jpg                        yes      transcripts/final-08-ayah.read2.txt
transcripts/crops/s9_L.jpg                           yes      transcripts/final-09-mawquf.read2.txt
transcripts/crops/s9_R.jpg                           yes      transcripts/final-09-mawquf.read2.txt
transcripts/final-03.read1.txt                       yes      examples/route-a/final-03.meta.json
transcripts/final-03.read2.txt                       yes      examples/route-a/final-03.meta.json
transcripts/final-03.trace.txt                       yes      examples/route-a/final-03.meta.json, examples/route-b/03-bukhari-6018.meta.json
transcripts/final-03.txt                             yes      examples/route-a/final-03.meta.json
transcripts/final-05-umber.read1.txt                 yes      examples/rejected/burnt-umber-invisible-3.12.meta.json
transcripts/final-05-umber.read2.txt                 yes      examples/rejected/burnt-umber-invisible-3.12.meta.json
transcripts/final-06-cream-gold.read1.txt            yes      examples/route-a/final-06-cream-gold.meta.json
transcripts/final-06-cream-gold.read2.txt            yes      examples/route-a/final-06-cream-gold.meta.json
transcripts/final-08-ayah.read1.txt                  yes      examples/rejected/README.md, examples/route-a/final-08-ayah-2-152.meta.json
transcripts/final-08-ayah.read2.txt                  yes      examples/rejected/README.md, examples/route-a/final-08-ayah-2-152.meta.json
transcripts/final-09-mawquf.notes.txt                yes      examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json
transcripts/final-09-mawquf.read1.txt                yes      examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json
transcripts/final-09-mawquf.read2.txt                yes      examples/route-a/final-09-athar-mawquf-bukhari-127.meta.json
transcripts/route-b-03.txt                           yes      examples/route-b/03-bukhari-6018.meta.json
transcripts/source-final-03.trace.txt                yes      examples/route-a/final-03.meta.json, examples/route-b/03-bukhari-6018.meta.json
transcripts/source-final-05-umber.txt                yes      examples/rejected/burnt-umber-invisible-3.12.meta.json
transcripts/source-final-08.txt                      yes      CHANGELOG.md, evals/RESULTS.md
variety-ledger.json                                  yes      scripts/variety.py
variety.py                                           yes      README.md
verification.md                                      yes      CHANGELOG.md, SKILL.md, evals/RESULTS.md
verify_text.py                                       yes      evals/RESULTS.md, prompts/verification.md
```
