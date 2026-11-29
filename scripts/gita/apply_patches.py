"""Apply reviewers' patches to a verses file, only where the old value still matches exactly.

Usage: python3 -I scripts/gita/apply_patches.py <verses.json> <patches.json> [<patches.json> ...] [--dry-run] [--skip ID:PATH ...]

A patches file is a JSON array of
  {"id": "bg2-07", "path": "lines[0].meaning", "old": "...", "new": "...", "reason": "...", "kind": "error"|"improvement"}
where path is summary, tatparyam, note, lines[i].meaning, lines[i].iast, words[i].iast, words[i].meaning,
or words (old/new are whole glossary lists). Telugu 'te' fields are regenerated from IAST afterwards.
"""

import json
import pathlib
import re
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from translit import to_telugu  # noqa: E402

PATH = re.compile(r"^(summary|tatparyam|note|words|(lines|words)\[(\d+)\]\.(meaning|iast))$")


def resolve(verse, path):
    m = PATH.match(path)
    if not m:
        raise KeyError(f"unsupported path {path}")
    if m.group(2):
        return verse[m.group(2)][int(m.group(3))], m.group(4)
    return verse, m.group(1)


def main(argv):
    dry = "--dry-run" in argv
    skip = {argv[i + 1] for i, a in enumerate(argv) if a == "--skip"}
    files = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--skip")]
    target, patch_files = pathlib.Path(files[0]), files[1:]
    data = json.loads(target.read_text(encoding="utf-8"))
    by_id = {v["id"]: v for v in data}

    patches = []
    for f in patch_files:
        for p in json.loads(pathlib.Path(f).read_text(encoding="utf-8")):
            p["_file"] = pathlib.Path(f).name
            patches.append(p)
    seen = defaultdict(list)
    for p in patches:
        seen[(p["id"], p["path"])].append(p["_file"])
    conflicts = {k: v for k, v in seen.items() if len(v) > 1}
    for (vid, path), srcs in conflicts.items():
        print(f"CONFLICT {vid} {path}: patched by {srcs}; applying none of them")

    applied = failed = skipped = 0
    for p in patches:
        key = f"{p['id']}:{p['path']}"
        if (p["id"], p["path"]) in conflicts or key in skip:
            skipped += 1
            continue
        verse = by_id.get(p["id"])
        if verse is None:
            print(f"FAIL {key}: no such verse")
            failed += 1
            continue
        try:
            obj, field = resolve(verse, p["path"])
        except (KeyError, IndexError) as e:
            print(f"FAIL {key}: {e}")
            failed += 1
            continue
        if obj.get(field) != p["old"]:
            print(f"FAIL {key}: old value no longer matches")
            failed += 1
            continue
        obj[field] = p["new"]
        applied += 1

    for v in data:
        for item in v["lines"] + v["words"]:
            item["te"] = to_telugu(item["iast"])
    print(f"{applied} applied, {failed} failed, {skipped} skipped" + (" (dry run, nothing written)" if dry else ""))
    if not dry:
        target.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
