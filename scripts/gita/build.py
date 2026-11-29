"""Build the Bhagavad Gita chapter pages from template.html and the per-chapter sources.

Usage: python3 -I scripts/gita/build.py [chapter ...]   (no arguments: every chapter that has sources)

Sources for chapter N:
  chapters/chNN.json        page text, scenes, speakers and header scene (written by hand)
  data/chNN.verses.json     verse data
  data/chNN.audio.json      per-line audio timings
Output: static/bhagavad-gita/N/index.html, plus static/bhagavad-gita/index.html listing the chapters.
"""

import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = REPO / "static" / "bhagavad-gita"
sys.path.insert(0, str(HERE))
from translit import to_telugu  # noqa: E402

# Chapters 2–18 share one sky across the book: it starts where chapter 1 ends, in Arjuna's grief,
# and dawns as Kṛṣṇa teaches. Each chapter shows its own slice of this span.
BOOK_SKY = [
    [0, "#262640", "#6e5866", "#d08a62"],
    [0.1, "#1f2a5e", "#c77d57", "#ff9f4a"],
    [0.55, "#2c4f8e", "#e9b27c", "#ffd37a"],
    [1, "#2c4f8e", "#e9b27c", "#ffd37a"],
]
BOOK_SUN = [[0, -14], [0.1, 6], [0.55, 70], [1, 64]]
BOOK_COMMENT = "The sky continues from chapter 1: it dawns over the whole teaching, one slice per chapter."


def chapter_files(n):
    return (HERE / f"chapters/ch{n:02d}.json", HERE / f"data/ch{n:02d}.verses.json", HERE / f"data/ch{n:02d}.audio.json")


def available():
    return [n for n in range(1, 19) if all(p.exists() for p in chapter_files(n))]


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def js(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def fill(template, values):
    missing = sorted(set(re.findall(r"\{\{(\w+)\}\}", template)) - set(values))
    if missing:
        sys.exit(f"template placeholders without values: {missing}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)


def chapter_nav(n, built):
    prev = max((c for c in built if c < n), default=None)
    nxt = min((c for c in built if c > n), default=None)
    items = []
    items.append(f'<a href="../{prev}/">← Chapter {prev}</a>' if prev else "<span></span>")
    items.append('<a href="../">All chapters</a>')
    items.append(f'<a href="../{nxt}/">Chapter {nxt} →</a>' if nxt else "<span></span>")
    return '<p class="chapter-nav">' + "".join(items) + "</p>"


def scene(n, cfg):
    s = dict(cfg.get("scene", {}))
    if "sky" not in s:
        s["sky"], s["sun"], s["comment"] = BOOK_SKY, BOOK_SUN, BOOK_COMMENT
        s.setdefault("span", [(n - 2) / 17, (n - 1) / 17])
    s.setdefault("span", [0, 1])
    s.setdefault("chariot", [[0, "50%", "down"]])
    s.setdefault("glow", [])
    return s


def build_chapter(n, built):
    cfg_p, verses_p, audio_p = chapter_files(n)
    cfg, verses, audio = load(cfg_p), load(verses_p), load(audio_p)
    s = scene(n, cfg)
    esc = lambda x: html.escape(x, quote=True)
    numbered = [v for v in verses if not v.get("unnumbered")]
    values = {
        "DATA": js(verses),
        "AUDIO": js(audio),
        "chapter": str(n),
        "PARTS": js(cfg["parts"]),
        "VOICES": js(cfg["voices"]),
        "store_key": js(cfg.get("store_key", f"gita-{n}-learning-v1")),
        "scene_comment": s["comment"],
        "SKY": js(s["sky"]),
        "SKY_SPAN": js(s["span"]),
        "SUN": js(s["sun"]),
        "CHARIOT": js(s["chariot"]),
        "GLOW": js(s["glow"]),
        "app_title": esc(cfg["app_title"]),
        "title": esc(cfg["title"]),
        "description": esc(cfg["description"]),
        "og_title": esc(cfg["og_title"]),
        "og_description": esc(cfg["og_description"]),
        "kicker": f'<a href="../">శ్రీమద్భగవద్గీత</a> · {cfg["ordinal_te"]}',
        "title_te": cfg["title_te"],
        "title_en": cfg["title_en"],
        "intro": cfg["intro"],
        "guide": "\n".join(f"        <li>{x}</li>" for x in cfg["guide"]),
        "about": "\n".join(f"      <p>{x}</p>" for x in cfg["about"]),
        "last_verse": str(max(v["num"] for v in numbered)),
        "colophon_te": to_telugu(cfg["colophon"]["iast"]),
        "colophon_iast": cfg["colophon"]["iast"],
        "colophon_meaning": cfg["colophon"]["meaning"],
        "chapter_nav": "      " + chapter_nav(n, built),
    }
    page = fill((HERE / "template.html").read_text(encoding="utf-8"), values)
    out = OUT / str(n) / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    if not (out.parent / audio["src"]).exists():
        print(f"warning: chapter {n} audio file {audio['src']} is missing")
    return out


def build_index(built):
    cards = []
    for n in built:
        cfg = load(chapter_files(n)[0])
        verses = load(chapter_files(n)[1])
        ids = [v["id"] for v in verses]
        cards.append({
            "n": n, "te": cfg["title_te"], "en": cfg["name_en"], "ordinal": cfg["ordinal_te"],
            "verses": sum(1 for v in verses if not v.get("unnumbered")), "ids": ids,
            "key": cfg.get("store_key", f"gita-{n}-learning-v1"),
        })
    icon = re.search(r'<link rel="apple-touch-icon"[^>]*>', (HERE / "template.html").read_text(encoding="utf-8")).group(0)
    page = fill((HERE / "index-template.html").read_text(encoding="utf-8"), {"CHAPTERS": js(cards), "icon_link": icon})
    out = OUT / "index.html"
    out.write_text(page, encoding="utf-8")
    return out


def main(args):
    built = available()
    targets = [int(a) for a in args] or built
    for n in targets:
        if n not in built:
            sys.exit(f"chapter {n} has no sources yet")
        print("built", build_chapter(n, built).relative_to(REPO))
    if (HERE / "index-template.html").exists():
        print("built", build_index(built).relative_to(REPO))


if __name__ == "__main__":
    main(sys.argv[1:])
