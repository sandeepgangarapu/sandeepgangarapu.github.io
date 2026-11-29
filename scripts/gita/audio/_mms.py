"""MMS CTC inference and text alignment."""

import math
import time
from dataclasses import dataclass

import numpy as np
import torch
import torchaudio

from _common import MODEL_DIR, SAMPLE_RATE

FRAME = 0.02
STRIDE = round(SAMPLE_RATE * FRAME)
HOP = 18
CONTEXT = 4
BUNDLE = torchaudio.pipelines.MMS_FA


@dataclass(frozen=True)
class Word:
    start: float
    end: float
    confidence: float
    text: str


def emissions_for(waveform):
    torch.set_num_threads(min(8, torch.get_num_threads()))
    torch.hub.set_dir(str(MODEL_DIR / "torch" / "hub"))
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = BUNDLE.get_model().eval().to(device)
    stitched = []
    with torch.inference_mode():
        for left in range(0, len(waveform), HOP * SAMPLE_RATE):
            begin = max(0, left - CONTEXT * SAMPLE_RATE)
            right = min(len(waveform), left + HOP * SAMPLE_RATE)
            end = min(len(waveform), right + CONTEXT * SAMPLE_RATE)
            chunk = torch.from_numpy(waveform[begin:end].copy()).unsqueeze(0).to(device)
            output, _ = model(chunk)
            emission = output[0].cpu()
            a, b = (left - begin) // STRIDE, (right - begin) // STRIDE
            stitched.append(emission[a:b].clone())
            if (left // (HOP * SAMPLE_RATE)) % 10 == 0:
                print(f"MMS {right / SAMPLE_RATE:.0f}/{len(waveform) / SAMPLE_RATE:.0f} s ({device})", flush=True)
    return torch.cat(stitched).contiguous()


def acoustic_words(line, romanizer):
    pairs = []
    for original in line.text.split():
        words = romanizer.words(original)
        if words:
            pairs.extend((word, original) for word in words)
    if not pairs:
        raise ValueError(f"No alignable text on {line.label}")
    return pairs


def force(emissions, texts, first_frame=0, gap_bias=-0.04):
    """Return one word-span list per line; a wildcard can absorb audio between lines."""
    tokens = BUNDLE.get_tokenizer()
    aligner = BUNDLE.get_aligner()
    emissions = emissions.clone()
    # Blanks stay attractive in silence. The wildcard can also absorb unprinted speech.
    emissions[:, -1] = emissions[:, 0].clamp_min(math.log(0.12)) + gap_bias
    groups = ["*"]
    for pairs in texts:
        groups.extend(roman for roman, _ in pairs)
        groups.append("*")
    spans = aligner(emissions, tokens(groups))
    result = []
    index = 1
    for pairs in texts:
        words = []
        for _, original in pairs:
            char_spans = spans[index]
            words.append(Word(
                (first_frame + char_spans[0].start) * FRAME,
                (first_frame + char_spans[-1].end) * FRAME,
                float(np.mean([char.score for char in char_spans])),
                original,
            ))
            index += 1
        result.append(words)
        index += 1
    return result
