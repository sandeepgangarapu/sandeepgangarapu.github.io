# Bhagavad Gītā pages

`static/bhagavad-gita/` is generated from this folder. Edit the sources here, then run `python3 -I scripts/gita/build.py`; don't edit the built HTML.

| Path | What it holds |
|---|---|
| `template.html`, `index-template.html` | The chapter page and the chapter index |
| `chapters/chNN.json` | Page text for each chapter: titles, intro, scenes, speakers, guide, colophon, header scene |
| `data/chNN.verses.json` | Verse data: lines, glossary, meanings, తాత్పర్యం, notes |
| `data/chNN.audio.json` | Start and end of each line in `static/bhagavad-gita/N/audio/bgN.m4a` |
| `reference/` | The verified Sanskrit text (IAST) and how it was collated (`REPORT.md`) |
| `SPEC.md`, `TERMS.md`, `examples.json` | How verse data is written, and the Telugu spellings of recurring names and terms |
| `translit.py` | IAST to Telugu script; `--fill <file>` regenerates every Telugu field in a verses file |
| `validate.py` | Checks a verses file against the reference (and its timings with `--audio`) |
| `apply_patches.py` | Applies reviewers' `{id, path, old, new}` patches only where `old` still matches |
| `audio/` | Downloads a chapter recording, aligns its lines and checks them with Whisper (see `audio/README.md`) |

The Telugu verse text is never typed by hand: it is generated from the IAST, and `validate.py` rejects any mismatch.
