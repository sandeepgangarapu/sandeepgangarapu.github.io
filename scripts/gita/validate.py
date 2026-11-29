"""Check a chapter's verse data (and optionally its audio timings) before it is built.

Usage:
  python3 -I scripts/gita/validate.py <verses.json> [--reference <chNN.json>] [--audio <chNN.audio.json>] [--chapter N]

Errors fail the check (exit 1); warnings are printed for a person to judge.
"""

import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from translit import syllables, to_telugu  # noqa: E402

VERSE_COUNTS = {1: 47, 2: 72, 3: 43, 4: 42, 5: 29, 6: 47, 7: 30, 8: 28, 9: 34, 10: 42,
                11: 55, 12: 20, 13: 34, 14: 27, 15: 20, 16: 24, 17: 28, 18: 78}
SPEAKERS = {"dhritarashtra", "sanjaya", "arjuna", "bhagavan"}
METER_SYLLABLES = {"anuṣṭubh": 16, "triṣṭubh": 22}
VERSE_KEYS = {"id", "num", "meter", "lines", "words", "summary", "tatparyam", "note"}
TELUGU = re.compile(r"[ఀ-౿]")
LATIN = re.compile(r"[A-Za-z]")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def check_text(r, where, field, text, lo, hi, script):
    if not isinstance(text, str) or not text.strip():
        r.error(where, f"{field} is empty")
        return
    if text != text.strip() or "  " in text:
        r.error(where, f"{field} has stray whitespace")
    if not lo <= len(text) <= hi:
        r.warn(where, f"{field} is {len(text)} characters (expected {lo}–{hi})")
    if script in ("en", "en-note") and TELUGU.search(text):
        (r.warn if script == "en-note" else r.error)(where, f"{field} contains Telugu script")
    if script == "te":
        letters = len(TELUGU.findall(text)) + len(LATIN.findall(text))
        if LATIN.search(text):
            r.error(where, f"{field} contains Latin letters")
        elif letters and len(TELUGU.findall(text)) / letters < 0.95:
            r.error(where, f"{field} is not Telugu")
    if script in ("en", "en-note") and ("'" in text or '"' in text):
        r.warn(where, f"{field} uses straight quotes; the site uses ’ “ ”")


SKELETON = str.maketrans({"n": "N", "ṇ": "N", "ñ": "N", "ṅ": "N", "m": "N", "ṁ": "N", "t": "T", "d": "T",
                          "s": "S", "ś": "S", "ṣ": "S", "r": "S", "k": "K", "g": "K", "c": "C", "j": "C",
                          "p": "P", "b": "P"})


def skeleton(text):
    """Consonants only, with sandhi-prone sounds merged, so a dictionary form can be found in sandhi text."""
    t = re.sub(r"[aāiīuūṛṝḷḹeoḥ' \-]", "", text.lower().replace("ai", "").replace("au", ""))
    return t.translate(SKELETON)


def glossary_stem_found(iast_word, verse_text):
    w = skeleton(iast_word)
    stem = w[:-1] if len(w) > 2 else w
    return stem in skeleton(verse_text)


def validate_verses(path, chapter, reference=None):
    r = Report()
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        r.error(path, "top level must be a JSON array of verses")
        return r
    ref = {v["num"]: v for v in reference["verses"]} if reference else {}

    nums = [v.get("num") for v in data]
    expected = list(range(1, VERSE_COUNTS[chapter] + 1))
    if reference:
        expected = [v["num"] for v in reference["verses"]]
    if not set(nums) <= set(expected) or len(nums) != len(set(nums)):
        r.error(path, f"verse numbers {nums} don't fit {expected[0]}..{expected[-1]}")
    if nums != sorted(nums):
        r.error(path, "verses are not in order")

    for v in data:
        where = f"{chapter}.{v.get('num')}"
        keys = set(v) - {"unnumbered"}
        if keys != VERSE_KEYS:
            r.error(where, f"keys {sorted(keys)} differ from {sorted(VERSE_KEYS)}")
            continue
        if v["id"] != f"bg{chapter}-{v['num']:02d}":
            r.error(where, f"id {v['id']} should be bg{chapter}-{v['num']:02d}")
        rv = ref.get(v["num"])
        if v.get("unnumbered") != (rv.get("unnumbered") if rv else None):
            if rv is not None or v.get("unnumbered"):
                r.error(where, "unnumbered flag differs from the reference")
        meter = v["meter"].lower()
        if rv and rv["meter"].lower() != meter:
            r.error(where, f"meter {v['meter']} but reference says {rv['meter']}")
        if v["meter"] != v["meter"][:1].upper() + v["meter"][1:].lower():
            r.error(where, f"meter should be capitalised like 'Anuṣṭubh', got {v['meter']!r}")

        lines = v["lines"]
        if rv and len(lines) != len(rv["lines"]):
            r.error(where, f"{len(lines)} lines but reference has {len(rv['lines'])}")
        if not rv and len(lines) != 2:
            r.warn(where, f"{len(lines)} lines (usually 2)")
        for i, line in enumerate(lines):
            lw = f"{where} line {i + 1}"
            extra = set(line) - {"te", "iast", "meaning", "speaker"}
            if extra or not {"te", "iast", "meaning"} <= set(line):
                r.error(lw, f"line keys {sorted(line)}")
                continue
            if line.get("speaker") is not None and line["speaker"] not in SPEAKERS:
                r.error(lw, f"unknown speaker {line['speaker']!r}")
            if rv:
                rl = rv["lines"][i] if i < len(rv["lines"]) else {}
                if line["iast"] != rl.get("iast"):
                    r.error(lw, f"IAST differs from reference:\n      data: {line['iast']}\n      ref:  {rl.get('iast')}")
                if line.get("speaker") != rl.get("speaker"):
                    r.error(lw, f"speaker {line.get('speaker')} but reference has {rl.get('speaker')}")
            try:
                te = to_telugu(line["iast"])
                if line["te"] != te:
                    r.error(lw, f"Telugu doesn't match the IAST:\n      data:     {line['te']}\n      expected: {te}")
            except ValueError as e:
                r.error(lw, str(e))
            n = syllables(line["iast"])
            want = METER_SYLLABLES.get(meter)
            if want and n != want:
                same_as_ref = rv and line["iast"] == rv["lines"][i].get("iast")
                (r.warn if same_as_ref else r.error)(lw, f"{n} syllables (expected {want} for {v['meter']})")
            check_text(r, lw, "meaning", line["meaning"], 15, 220, "en")

        verse_text = "".join(l["iast"] for l in lines).replace(" ", "").lower()
        words = v["words"]
        if not words:
            r.error(where, "no glossary words")
        for j, w in enumerate(words):
            ww = f"{where} word {j + 1}"
            if set(w) != {"te", "iast", "meaning"}:
                r.error(ww, f"word keys {sorted(w)}")
                continue
            try:
                te = to_telugu(w["iast"])
                if w["te"] != te:
                    r.error(ww, f"Telugu {w['te']} doesn't match IAST {w['iast']} (expected {te})")
            except ValueError as e:
                r.error(ww, str(e))
            if not glossary_stem_found(w["iast"], verse_text):
                r.warn(ww, f"{w['iast']!r} not found in the verse text")
            check_text(r, ww, "meaning", w["meaning"], 2, 90, "en")

        check_text(r, where, "summary", v["summary"], 80, 460, "en")
        check_text(r, where, "tatparyam", v["tatparyam"], 60, 650, "te")
        check_text(r, where, "note", v["note"], 40, 520, "en-note")

    if reference and len(data) == len(reference["verses"]):
        pass
    elif reference:
        missing = sorted(set(expected) - set(nums))
        if missing and len(missing) < len(expected):
            r.warn(path, f"{len(missing)} reference verses not in this file (fine for a slice): {missing[:8]}…")
    return r


def validate_audio(path, chapter, verses):
    r = Report()
    a = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if a.get("src") != f"audio/bg{chapter}.m4a":
        r.error(path, f"src should be audio/bg{chapter}.m4a")
    lines = a.get("lines", {})
    ids = [v["id"] for v in verses]
    for vid in lines:
        if vid not in ids:
            r.error(path, f"timings for unknown verse {vid}")
    last = -1.0
    for v in verses:
        seg = lines.get(v["id"])
        if seg is None:
            (r.warn if v.get("unnumbered") else r.error)(v["id"], "no timings")
            continue
        if len(seg) != len(v["lines"]):
            r.error(v["id"], f"{len(seg)} segments for {len(v['lines'])} lines")
        for s, e in seg:
            if not (isinstance(s, (int, float)) and isinstance(e, (int, float)) and s < e):
                r.error(v["id"], f"bad segment {s}–{e}")
            if s < last - 0.01:
                r.warn(v["id"], f"segment {s}–{e} starts before the previous one ends ({last})")
            if e - s > 40 or e - s < 2:
                r.warn(v["id"], f"segment {s}–{e} lasts {e - s:.1f} s")
            last = max(last, e)
    col = a.get("colophon")
    if not col:
        r.warn(path, "no colophon timing")
    elif col[0] < last - 0.01:
        r.error(path, "colophon starts before the last line ends")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("verses")
    ap.add_argument("--reference")
    ap.add_argument("--audio")
    ap.add_argument("--chapter", type=int)
    args = ap.parse_args()
    chapter = args.chapter
    if chapter is None:
        m = re.search(r"ch(\d\d)", pathlib.Path(args.verses).name) or re.search(r"bg(\d+)-", pathlib.Path(args.verses).read_text())
        chapter = int(m.group(1))
    reference = json.loads(pathlib.Path(args.reference).read_text(encoding="utf-8")) if args.reference else None
    r = validate_verses(args.verses, chapter, reference)
    if args.audio:
        verses = json.loads(pathlib.Path(args.verses).read_text(encoding="utf-8"))
        ra = validate_audio(args.audio, chapter, verses)
        r.errors += ra.errors
        r.warnings += ra.warnings
    for w in r.warnings:
        print("warning:", w)
    for e in r.errors:
        print("ERROR:", e)
    print(f"{len(r.errors)} errors, {len(r.warnings)} warnings")
    sys.exit(1 if r.errors else 0)


if __name__ == "__main__":
    main()
