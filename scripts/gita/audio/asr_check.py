#!/usr/bin/env python3
"""Independently check line audio with Whisper large-v3."""

import argparse
import json
import math
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

# Python -I excludes the script directory. Add only the trusted toolkit directory.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rapidfuzz.distance import Levenshtein

from _common import SAMPLE_RATE, Line, Romanizer, Whisper, decode_audio, markdown, read_reference

EDGE = 0.30
SMALL_MARGIN = 0.12


@dataclass(frozen=True)
class Clip:
    line: Line
    start: float
    end: float


def read_clips(path, lines, duration):
    data = json.loads(path.read_text(encoding="utf-8"))
    timed = data["lines"]
    expected_ids = {line.verse_id for line in lines if line.verse_id != "colophon"}
    unknown = timed.keys() - expected_ids
    if unknown:
        raise ValueError(f"Unexpected timed verses: {', '.join(sorted(unknown))}")
    clips = []
    previous_end = 0.0
    for line in lines:
        if line.verse_id == "colophon":
            interval = data.get("colophon")
            if interval is None:
                continue
        else:
            intervals = timed.get(line.verse_id)
            if intervals is None and line.optional:
                continue
            if intervals is None or len(intervals) < line.number:
                raise ValueError(f"Missing interval for {line.label}")
            if line.number == 1:
                count = sum(other.verse_id == line.verse_id for other in lines)
                if count != len(intervals):
                    raise ValueError(f"Timing/reference line count mismatch on {line.verse_id}")
            interval = intervals[line.number - 1]
        start, end = interval
        if not (math.isfinite(start) and math.isfinite(end) and previous_end <= start < end <= duration + 0.025):
            raise ValueError(f"Invalid or overlapping interval on {line.label}: {interval}")
        clips.append(Clip(line, start, end))
        previous_end = end
    if data.get("colophon") is not None and clips[-1].line.verse_id != "colophon":
        raise ValueError("Timed colophon lacks reference text.")
    if not clips:
        raise ValueError("No timed clips to check.")
    return clips


def neighbor_fragment(fragment, neighbor, at_start):
    # Require enough phonetic evidence for a syllable, allowing a partial word.
    for size in range(min(len(fragment), len(neighbor), 12), 2, -1):
        sample = fragment[-size:] if at_start else fragment[:size]
        edge = neighbor[-size:] if at_start else neighbor[:size]
        if sample == edge and re.search("[aeiou]", sample) and re.search("[^aeiou]", sample):
            return sample
    return ""


def edge_flags(words, target, neighbors, duration, romanizer):
    timed = [
        (romanized, float(word["start"]), float(word["end"]))
        for word in words if (romanized := romanizer.compact(word["word"]))
    ]
    if not timed:
        return []
    actual = "".join(word for word, _, _ in timed)
    edits = Levenshtein.opcodes(target, actual)
    result = []
    for at_start, neighbor in neighbors:
        index = 0 if at_start else -1
        _, start, end = timed[index]
        if (at_start and start > EDGE) or (not at_start and end < duration - EDGE):
            continue
        op = edits[index]
        if op.tag not in {"insert", "replace"}:
            continue
        fragment = actual[op.dest_start:op.dest_end]
        matching = neighbor_fragment(fragment, neighbor, at_start)
        if matching:
            side = "start" if at_start else "end"
            adjacent = "previous" if at_start else "next"
            result.append(f"possible {adjacent}-line bleed at {side} ({matching})")
    return result


def check(audio, timings, reference, report):
    started = time.monotonic()
    chapter, lines = read_reference(reference)
    waveform = decode_audio(audio)
    clips = read_clips(timings, lines, len(waveform) / SAMPLE_RATE)
    romanizer = Romanizer()
    expected = [romanizer.compact(clip.line.text) for clip in clips]
    whisper = Whisper()
    rows = [
        f"# Chapter {chapter} independent audio check",
        "",
        f"- Audio {markdown(audio.name)}",
        f"- {whisper.name}, Sanskrit transcription, each clip decoded independently without a prompt",
        f"- Similarity is normalized Levenshtein on romanized text. Small margin is below {SMALL_MARGIN:.2f}.",
        f"- Edge flags require a romanized neighboring fragment and a Whisper word timestamp in the outer {EDGE:.2f} s.",
        "",
        "| Clip | Start–end (s) | Own | Nearby scores | Margin | Whisper transcript | Flags |",
        "| --- | ---: | ---: | --- | ---: | --- | --- |",
    ]
    matched = small = edged = 0
    for index, clip in enumerate(clips):
        samples = waveform[round(clip.start * SAMPLE_RATE):round(clip.end * SAMPLE_RATE)]
        transcript, words = whisper(samples)
        actual = romanizer.compact(transcript)
        own = Levenshtein.normalized_similarity(actual, expected[index])
        nearby = {
            j: Levenshtein.normalized_similarity(actual, expected[j])
            for j in range(max(0, index - 2), min(len(clips), index + 3))
            if j != index
        }
        best = max(nearby.values(), default=0.0)
        margin = own - best
        flags = []
        if margin > 0:
            matched += 1
        else:
            flags.append("own line is not uniquely best")
        if 0 < margin < SMALL_MARGIN:
            small += 1
            flags.append("small margin")
        neighbors = []
        if index > 0:
            neighbors.append((True, expected[index - 1]))
        if index + 1 < len(clips):
            neighbors.append((False, expected[index + 1]))
        edges = edge_flags(words, expected[index], neighbors, clip.end - clip.start, romanizer)
        edged += bool(edges)
        flags.extend(edges)
        alternatives = ", ".join(f"{clips[j].line.label} {score:.2f}" for j, score in nearby.items())
        rows.append(
            f"| {clip.line.label} | {clip.start:.2f}–{clip.end:.2f} | {own:.2f} | {alternatives} | "
            f"{margin:+.2f} | {markdown(transcript)} | {markdown(', '.join(flags))} |"
        )
        if (index + 1) % 10 == 0:
            print(f"Whisper checked {index + 1}/{len(clips)} clips", flush=True)
    elapsed = time.monotonic() - started
    verdict = f"Verdict: {matched}/{len(clips)} clips matched their own line best."
    rows.extend(["", f"{small} small margins and {edged} possible edge flags. Elapsed {elapsed:.1f} s.", "", verdict])
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{verdict} Elapsed {elapsed:.1f} s.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--timings", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    check(*(path.expanduser() for path in (args.audio, args.timings, args.reference, args.out)))


if __name__ == "__main__":
    main()
