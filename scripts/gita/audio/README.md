# Bhagavad Gītā line audio

From the site root, create a Python 3.12 environment with uv. The first run needs
network access and about 5 GB for model weights. FFmpeg comes from a wheel.
MMS uses Metal when available. Whisper large-v3 uses MLX on Apple Silicon and
faster-whisper on CPU elsewhere. Set GITA_WHISPER_BACKEND=cpu to force the CPU backend.

```sh
work="$HOME/gita-work/audio"
mkdir -p "$work"
export UV_CACHE_DIR="$work/uv-cache"
uv venv --python 3.12 "$work/.venv"
uv pip install --python "$work/.venv/bin/python" -r scripts/gita/audio/requirements.txt
py="$work/.venv/bin/python"
```

```sh
ref="$HOME/gita-work/ch01/ch01.reference.json"
out="$work/out/ch01"
"$py" -I scripts/gita/audio/align.py --chapter 1 --reference "$ref" --out-dir "$out"
"$py" -I scripts/gita/audio/asr_check.py --audio "$out/bg1.m4a" \
  --timings "$out/ch01.audio.json" --reference "$ref" --out "$out/ch01.asr-report.md"
```

The default source is Swami Brahmananda's chapter MP3 from Chinmaya Mission.
Pass --source for another URL or a local file. Use --no-encode with a local file
to keep source-relative timings and skip the M4A. Downloads live in src/ and
model weights in models/ under the work directory. The reference supplies IAST,
speaker keys, verse numbers, line order and an optional colophon.

The output contains page-format JSON, a seekable mono AAC-LC file and an alignment
report with source-relative positions for unassigned material. Check the flags in
both reports before publishing. Whisper can confirm line identity. Its word timing
only gives an indication of bleed at the edges, especially for clipped syllables.
