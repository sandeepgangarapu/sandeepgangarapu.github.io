# Verse data spec for the Bhagavad Gītā learning pages

Each chapter page (sandeepgangarapu.com/bhagavad-gita/N/) teaches a Telugu-speaking reader to chant and understand the chapter one verse at a time. Read `examples.json` (five reviewed entries from chapter 1) before writing; match their schema, tone and length.

## File format

A JSON array of verse objects, in verse order, with exactly these keys:

```json
{
 "id": "bg2-07",
 "num": 7,
 "meter": "Anuṣṭubh",
 "lines": [
  {"speaker": "arjuna", "te": "…", "iast": "…", "meaning": "…"},
  {"te": "…", "iast": "…", "meaning": "…"}
 ],
 "words": [{"te": "…", "iast": "…", "meaning": "…"}],
 "summary": "…",
 "tatparyam": "…",
 "note": "…"
}
```

- `id` is `bg{chapter}-{num:02d}`. A verse marked `"unnumbered": true` in the reference keeps that flag and uses `num` 0.
- `meter` is `"Anuṣṭubh"` or `"Triṣṭubh"` (capitalised), as the reference gives it.

## Lines

- One object per printed line of the reference (`~/gita-work/reference/chNN.json`), in order. Copy `iast` exactly, character for character. Never correct the reference yourself; if you think it is wrong, keep it and say so in your report.
- `speaker` appears only where the reference has it, with the same value (`dhritarashtra`, `sanjaya`, `arjuna`, `bhagavan`). The page shows the announcement (e.g. శ్రీభగవానువాచ) above that line.
- `te` is generated, not typed: write the IAST, then run `python3 -I scripts/gita/translit.py --fill <your file>` to fill every `te` field in lines and words. The validator rejects any Telugu that doesn't match the transliterator.
- `meaning`: a plain English rendering of that line alone, 30–160 characters. When a sentence runs across lines, end the first with "…" and start the second with "…". Translate vocatives and epithets with the name in brackets the first time in a verse: "O Pārtha (Arjuna)", "O Hṛṣīkeśa (Kṛṣṇa)"; the plain names Kṛṣṇa and Arjuna need no bracket. Keep the line's own content in the line; don't move ideas between lines.

## Words (glossary)

- Every word of the verse, in the order it appears, with sandhi undone: 8–16 entries for an anuṣṭubh verse, more for triṣṭubh. Include particles (ca, eva, hi, tu, api, iti, na).
- `iast` is the dictionary (pausal) form: restore final -ḥ, -t, -n, -m as the word would stand alone, and write final -m as `-m`, never `-ṁ` (`gāṇḍīvam`, `kim`, `idam`). Join compound members with hyphens (`dharma-kṣetre`, `sthita-prajñasya`); keep a compound as one entry when its meaning reads as one idea, or split it when the parts teach something. Hyphens become spaces in Telugu automatically.
- `meaning`: 2–60 characters, the sense in this verse ("O son of Kuntī", "the embodied Self", "is not born"). Separate alternatives with "; ".

## Summary (English, shown under “Meaning”)

1–2 sentences, 120–320 characters: what the verse says and where it fits in the argument or story. Plain, modern, neutral wording. No sermonising, no "This verse teaches us that…".

## తాత్పర్యం (Telugu)

- Natural modern spoken-standard Telugu (వ్యావహారిక భాష), the way a well-read Telugu speaker would explain the verse aloud: 1–3 sentences, 100–450 characters, Telugu script only.
- Say only what the verse says, with the minimum context needed to follow it. Don't add claims, praise or interpretation the verse doesn't make.
- Make clear who is speaking to whom when it helps ("…అని శ్రీకృష్ణుడు అర్జునుడికి చెబుతున్నాడు"), but don't open every verse the same way. Quoted direct speech in “…” is fine.
- Use the spellings in `TERMS.md` for names and terms, so every chapter reads the same.

## Note (English, shown under “Background”)

1–3 sentences, 60–420 characters, adding something the summary doesn't: a key term explained (dharma, yoga, guṇa, brahman), a link to related verses ("compare 2.47", "answered in 3.3"), a noteworthy traditional reading, or a pronunciation tip for an unusual word. Where the major commentators (Śaṅkara, Rāmānuja, Madhva) read a verse substantially differently, in a way a learner would notice, say so neutrally in a sentence. Keep this rare: at most about one note in five should name a commentator, and never as a routine "Śaṅkara says…, Rāmānuja says…" survey. Never invent facts, references or quotations; leave out anything you can't stand behind.

## Style

- English uses IAST diacritics for names and terms: Kṛṣṇa, Arjuna, Pārtha, Kuntī, Bhīṣma, Droṇa, Sañjaya, brahman, ātman, sattva, rajas, tamas. Italics aren't available, so don't use markdown.
- Curly quotes and apostrophes: ’ “ ” (never ' or "). The ellipsis is a single character: …
- "the Self" (capital S) for ātman when it means the inner Self; lowercase "self" for the ordinary person. No "thee/thou".
- Same register as chapter 1: clear, warm, precise, not devotional gush and not academic jargon.

## Before you finish

1. `python3 -I scripts/gita/translit.py --fill <file>`
2. `python3 -I scripts/gita/validate.py <file> --reference ~/gita-work/reference/chNN.json --chapter N` must show 0 errors. A slice will warn that the other reference verses are missing; that's expected. Read every other warning and fix what's real.
3. Write a short report next to your file (`<file>.report.md`): sources you consulted, anything you think is wrong in the reference, interpretations you weren't sure about, and any warning you left in place with the reason.
