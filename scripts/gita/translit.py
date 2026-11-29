"""IAST to Telugu script and syllable counting, following the site's conventions.

Telugu spelling rules used on the Gita pages:
- A nasal directly before a stop of its own class is written as anusvāra (pāṇḍava → పాండవ,
  śaṅkhān dadhmuḥ joined as śaṅkhāndadhmuḥ → శంఖాందధ్ముః). Any other nasal cluster keeps the
  conjunct (ācāryānmātulān → ఆచార్యాన్మాతులాన్).
- ṁ is ం, ḥ is ః, the apostrophe (avagraha) is ఽ, and a word-final consonant takes ్.
- Sanskrit l is ల (not ళ).
- A hyphen (used in glossary entries) becomes a space.
"""

import re
import unicodedata

VOWELS = ["ai", "au", "ā", "ī", "ū", "ṝ", "ṛ", "ḹ", "ḷ", "a", "i", "u", "e", "o"]
INDEPENDENT = {
    "a": "అ", "ā": "ఆ", "i": "ఇ", "ī": "ఈ", "u": "ఉ", "ū": "ఊ", "ṛ": "ఋ", "ṝ": "ౠ",
    "ḷ": "ఌ", "ḹ": "ౡ", "e": "ఏ", "ai": "ఐ", "o": "ఓ", "au": "ఔ",
}
MATRA = {
    "a": "", "ā": "ా", "i": "ి", "ī": "ీ", "u": "ు", "ū": "ూ", "ṛ": "ృ", "ṝ": "ౄ",
    "ḷ": "ౢ", "ḹ": "ౣ", "e": "ే", "ai": "ై", "o": "ో", "au": "ౌ",
}
CONSONANTS = {
    "kh": "ఖ", "gh": "ఘ", "ch": "ఛ", "jh": "ఝ", "ṭh": "ఠ", "ḍh": "ఢ", "th": "థ", "dh": "ధ",
    "ph": "ఫ", "bh": "భ",
    "k": "క", "g": "గ", "ṅ": "ఙ", "c": "చ", "j": "జ", "ñ": "ఞ", "ṭ": "ట", "ḍ": "డ", "ṇ": "ణ",
    "t": "త", "d": "ద", "n": "న", "p": "ప", "b": "బ", "m": "మ", "y": "య", "r": "ర", "l": "ల",
    "v": "వ", "ś": "శ", "ṣ": "ష", "s": "స", "h": "హ",
}
CLASS = {
    "ṅ": {"k", "kh", "g", "gh"},
    "ñ": {"c", "ch", "j", "jh"},
    "ṇ": {"ṭ", "ṭh", "ḍ", "ḍh"},
    "n": {"t", "th", "d", "dh"},
    "m": {"p", "ph", "b", "bh"},
}
VIRAMA, ANUSVARA, VISARGA, AVAGRAHA = "్", "ం", "ః", "ఽ"
LONG_VOWELS = {"ā", "ī", "ū", "ṝ", "ḹ", "e", "o", "ai", "au"}


def tokens(word):
    """Split an IAST word into ('v'|'c'|'m'|'h'|'av'|'x', text) units."""
    w = unicodedata.normalize("NFC", word.lower())
    out, i = [], 0
    while i < len(w):
        two = w[i:i + 2]
        v = next((x for x in VOWELS if w.startswith(x, i)), None)
        if v:
            out.append(("v", v)); i += len(v); continue
        if two in CONSONANTS:
            out.append(("c", two)); i += 2; continue
        ch = w[i]
        if ch in CONSONANTS:
            out.append(("c", ch))
        elif ch in "ṁṃ":
            out.append(("m", "ṁ"))
        elif ch == "ḥ":
            out.append(("h", "ḥ"))
        elif ch in "'’":
            out.append(("av", "'"))
        else:
            out.append(("x", ch))
        i += 1
    return out


def word_to_telugu(word):
    t = tokens(word)
    out = []
    for i, (kind, val) in enumerate(t):
        nxt = t[i + 1] if i + 1 < len(t) else None
        if kind == "v":
            prev = t[i - 1] if i else None
            out.append(MATRA[val] if prev and prev[0] == "c" else INDEPENDENT[val])
        elif kind == "c":
            if val in CLASS and nxt and nxt[0] == "c" and nxt[1] in CLASS[val]:
                out.append(ANUSVARA)
            elif nxt and nxt[0] == "v":
                out.append(CONSONANTS[val])
            else:
                out.append(CONSONANTS[val] + VIRAMA)
        elif kind == "m":
            out.append(ANUSVARA)
        elif kind == "h":
            out.append(VISARGA)
        elif kind == "av":
            out.append(AVAGRAHA)
        else:
            raise ValueError(f"unexpected character {val!r} in {word!r}")
    return "".join(out)


def to_telugu(text):
    """Transliterate a line or glossary entry; hyphens become spaces."""
    return " ".join(word_to_telugu(w) for w in re.split(r"[\s\-]+", text.strip()) if w)


def syllables(text):
    """Count vowel nuclei, word by word so a space never fuses two vowels into a diphthong."""
    return sum(1 for w in text.split() for k, _ in tokens(w) if k == "v")


def weights(text):
    """Guru/laghu pattern of a line as a string of 'G' and 'L' (for meter checks)."""
    units = [u for w in text.split() for u in tokens(w) if u[0] != "x" and u[0] != "av"]
    pattern = []
    for i, (kind, val) in enumerate(units):
        if kind != "v":
            continue
        j, cons = i + 1, 0
        heavy = val in LONG_VOWELS
        while j < len(units) and units[j][0] != "v":
            if units[j][0] in ("m", "h"):
                heavy = True
            elif units[j][0] == "c":
                cons += 1
            j += 1
        if cons >= 2 and j < len(units):
            heavy = True
        pattern.append("G" if heavy else "L")
    return "".join(pattern)


def fill_telugu(path):
    """Rewrite every line and glossary 'te' field in a verses file from its 'iast'."""
    import json
    import pathlib
    p = pathlib.Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    for v in data:
        for item in v["lines"] + v["words"]:
            item["te"] = to_telugu(item["iast"])
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["--fill"]:
        for f in sys.argv[2:]:
            fill_telugu(f)
            print("filled Telugu in", f)
    else:
        for arg in sys.argv[1:] or [line.rstrip("\n") for line in sys.stdin]:
            print(to_telugu(arg))
