# Mixed Polish/English voicing (Supertonic speaker 5)

Variants:
- base: as is (whole sentence read as Polish)
- split: English terms synthesised with lang=en, Polish with lang=pl, joined
- phonetic: English terms respelled the Polish way (pronunciation dictionary)

## Ranking 2026-12-10 22:24

- Odpal pytest na module speech i pokaż, co failuje.: C (base) > B (phonetic) > A (split) — Tylko C się nadaje. B ujdzie, ale brzmi ppo polsku bardziej niż po angielsku. A kompletnie źle.
- Zrób commit i wypchnij brancha na origin.: C (phonetic) > A (base) > B (split)
- Zaktualizuj README i dodaj instrukcję instalacji.: B (phonetic) > A (base) > C (split)
- Dodaj hook, który odpali się przed każdym commitem.: A (phonetic) > B (base) > C (split)
- Zbuduj obraz Dockera i uruchom kontener lokalnie.: A (base) > B (phonetic) > C (split)
- Sprawdź, dlaczego build w CI trwa tak długo.: B (base) > A (phonetic) > C (split)
