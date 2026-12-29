# faseila-cards — بطاقات الآيات والأحاديث ٣:٤

مهارة تُنتج بطاقة عمودية واحدة (١٠٨٠×١٤٤٠) تحمل آية أو حديثًا بخط عربي داخل مشهد فوتوغرافي هادئ، مع سطر التخريج، ويُقرأ النص **من الصورة** حرفًا حرفًا وحركةً حركة قبل التسليم.

## ما فيها

- **منظومة برومبتات:** قالب عربي وقالب إنجليزي بثمانية أقسام ثابتة، قائمة سالبة، قواعد خط وكشيدة، ومعايير قبول مقيسة.
- **التخريج:** صيغه وقواعده، و«مِنْ» للآية المبتورة دون التامّة.
- **مكتبة رمز ﷺ** وقاعدتها.
- **أدوات:** `measure.py` لهندسة البطاقة، `accent_check.py` لجهاز التوكيد، `transcribe_check.py` و`read_guard.py` للنص، `trace_check.py` لسطر التخريج، `variety.py` لسجل التنوّع، و`linkcheck.py` لكل مسار يسمّيه ملف، و`selftest.py` بست عشرة حالة تحرس ما ظهر في التشغيل الحقيقي.
- **أمثلة مسلَّمة** في `examples/route-a/`، وحالات مرفوضة بأسبابها في `examples/rejected/`.

## من أين تبدأ

1. `SKILL.md` — المهارة كاملة.
2. `prompts/verification.md` — بروتوكول التحقق قبل أول تسليم.
3. `python3 scripts/selftest.py` — خمس عشرة حالة، كلها تمرّ.

## الشرط

قارئٌ للعربية **بالعين**. لا يوجد في الحزمة محرّك تعرّف عربي، ولا يُدّعى أنه يوجد؛ وكل ضمانها في الحروف يقوم على قراءة بتكبير ٧× في المقاس النهائي.

## English

One vertical 3:4 image carrying a Quran verse or a hadith in Arabic script inside a calm photographic scene, with its source line, verified letter by letter from the rendered image before delivery. No Arabic OCR is included: an Arabic reader does the reading. Start at `SKILL.md`, then `prompts/verification.md`, and run `python3 scripts/selftest.py`.
