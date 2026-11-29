#!/usr/bin/env python3
"""Align the lines of one Bhagavad Gītā chapter to the chanting recording."""

import argparse
import hashlib
import json
import os
import re
import statistics
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

# Python -I excludes the script directory. Add only the trusted toolkit directory.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from rapidfuzz.distance import Levenshtein

from _common import (
    AUDIO_INPUT_OPTIONS, SAMPLE_RATE, WORK_DIR,
    Line, Romanizer, Whisper, decode_audio, ffmpeg, markdown, read_reference,
)
from _mms import FRAME, Word, acoustic_words, emissions_for, force

SOURCE = "https://chinmayasudarshan.org/studymaterials/gita/audio/bvg{chapter:02d}.mp3"
ENERGY_FRAME = 0.01
LOW_CONFIDENCE = 0.35
MIN_PAUSE = 0.08
# When MMS leaves at least this much silence between lines, the cut stays inside that gap.
WIDE_GAP = 0.80
GAP_TAIL = 0.05
GAP_ONSET = 0.10


@dataclass
class Alignment:
    line: Line
    words: list[Word]
    start: float = 0.0
    end: float = 0.0
    pause: float = 0.0

    @property
    def confidence(self):
        return statistics.mean(word.confidence for word in self.words)


def source_path(source, chapter):
    parsed = urllib.parse.urlparse(source)
    if not parsed.scheme:
        path = Path(source).expanduser().resolve(strict=True)
        if not path.is_file():
            raise ValueError(f"Source is not a file: {path}")
        return path
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise ValueError("Source must be an HTTP(S) URL or local file.")
    filename = Path(parsed.path).name or "source"
    filename = re.sub(r"[^a-zA-Z0-9_.-]", "_", filename)[-80:]
    key = "" if source == SOURCE.format(chapter=chapter) else "-" + hashlib.sha256(source.encode()).hexdigest()[:12]
    path = WORK_DIR / "src" / f"ch{chapter:02d}{key}-{filename}"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return path

    request = urllib.request.Request(source, headers={"User-Agent": "gita-audio-align/1"})
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temporary = Path(temp.name)
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                size = 0
                while block := response.read(1024 * 1024):
                    size += len(block)
                    if size > 128 * 1024 * 1024:
                        raise ValueError("Source download exceeds 128 MiB.")
                    temp.write(block)
            temp.flush()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
    return path


class Energy:
    def __init__(self, waveform):
        self.duration = len(waveform) / SAMPLE_RATE
        size = round(ENERGY_FRAME * SAMPLE_RATE)
        frames = waveform[: len(waveform) // size * size].reshape(-1, size)
        squares = np.mean(frames ** 2, axis=1)
        self.rms = np.sqrt(np.convolve(squares, np.array([1, 2, 3, 2, 1]) / 9, mode="same"))
        self.quiet = self.smooth_rms(21)
        self.phrase = self.smooth_rms(45)

    def smooth_rms(self, frames):
        return np.sqrt(np.convolve(self.rms ** 2, np.ones(frames) / frames, mode="same"))

    def quiet_runs(self, a, b, cutoff, minimum):
        active = np.flatnonzero(self.quiet[a:b + 1] < cutoff)
        runs = np.split(active, np.where(np.diff(active) > 1)[0] + 1)
        return [a + run for run in runs if len(run) >= minimum]

    def phrase_boundary(self, left, right):
        """Find a breath, allowing for phones MMS attaches to a sustained neighbor."""
        if right - left >= WIDE_GAP:
            return self.gap_boundary(left, right)
        a, b = self.frame(left), self.frame(right)
        cutoff = self.cutoff(left, right)
        runs = self.quiet_runs(a, b, cutoff, minimum=18)
        if not runs:
            runs = self.quiet_runs(self.frame(left - 2.0), self.frame(right + 2.4), cutoff, minimum=18)
        if runs:
            # Prefer a sustained trough near the word edges over an isolated low sample.
            def cost(run):
                distance = max(0.0, left - run[-1] * ENERGY_FRAME, run[0] * ENERGY_FRAME - right)
                return -len(run) + 40 * distance

            run = min(runs, key=cost)
            center = (run[0] + run[-1]) // 2
            radius = max(1, round(len(run) * 0.10))
            a, b = center - radius, center + radius
            index = a + np.argmin(self.quiet[a:b + 1])
            return (index + 0.5) * ENERGY_FRAME, len(run) * ENERGY_FRAME

        a, b = self.frame(left - 1.75), self.frame(right + 2.25)
        times = (np.arange(a, b + 1) + 0.5) * ENERGY_FRAME
        distance = np.maximum(0, np.maximum(left - times, times - right))
        index = np.argmin(self.phrase[a:b + 1] * (1 + 0.35 * distance))
        return float(times[index]), 0.0

    def gap_boundary(self, left, right):
        """Cut inside a gap MMS is sure of: never before the last word ends or on the next onset.

        Searching beyond a wide gap lets a pāda pause or a dip inside the last word win,
        which cuts the line short.
        """
        lo, hi = left + GAP_TAIL, right - GAP_ONSET
        a, b = self.frame(lo), self.frame(hi)
        cutoff = self.cutoff(left, right)
        middle = (a + b) / 2
        runs = self.quiet_runs(a, b, cutoff, minimum=12)
        if runs:
            # The quiet stretch nearest the middle of the gap keeps clear of both the decay and the onset.
            run = min(runs, key=lambda r: abs((r[0] + r[-1]) / 2 - middle))
            center = (run[0] + run[-1]) // 2
            radius = max(1, round(len(run) * 0.10))
            index = center - radius + np.argmin(self.quiet[center - radius:center + radius + 1])
            return (index + 0.5) * ENERGY_FRAME, len(run) * ENERGY_FRAME
        frames = np.arange(a, b + 1)
        weight = 1 + 0.5 * np.abs(frames - middle) / max(1.0, (b - a) / 2)
        index = a + np.argmin(self.phrase[a:b + 1] * weight)
        return (index + 0.5) * ENERGY_FRAME, 0.0

    def final_decay(self, anchor):
        before = self.rms[self.frame(anchor - 2.0):self.frame(anchor) + 1]
        cutoff = max(float(np.quantile(before, 0.9)) * 0.22, 0.0001)
        a = self.frame(anchor)
        b = self.frame(anchor + 2.5)
        runs = self.quiet_runs(a, b, cutoff, minimum=24)
        if runs:
            return min(self.duration, float(runs[0][0] * ENERGY_FRAME))
        return min(self.duration, anchor + 0.8)

    def frame(self, seconds):
        return min(len(self.rms) - 1, max(0, round(seconds / ENERGY_FRAME)))

    def cutoff(self, start, end):
        local = self.rms[self.frame(start - 0.8): self.frame(end + 0.8) + 1]
        return max(float(np.quantile(local, 0.9)) * 0.12, 0.0001)

    def boundary(self, left, right):
        a, b = self.frame(left), self.frame(right)
        if b <= a:
            return (left + right) / 2, 0.0
        band = self.rms[a:b + 1]
        floor = float(band.min())
        # Center a nearly flat minimum so insignificant sample variation does not move the cut.
        near = np.flatnonzero(band <= floor * 1.12 + 0.00001)
        runs = np.split(near, np.where(np.diff(near) != 1)[0] + 1)
        run = min(runs, key=lambda r: (-len(r), abs((r[0] + r[-1]) / 2 - len(band) / 2)))
        index = a + round((run[0] + run[-1]) / 2)
        cutoff = self.cutoff(left, right)
        lower = upper = index
        if self.rms[index] < cutoff:
            while lower > a and self.rms[lower - 1] < cutoff:
                lower -= 1
            while upper < b and self.rms[upper + 1] < cutoff:
                upper += 1
            pause = (upper - lower + 1) * ENERGY_FRAME
        else:
            pause = 0.0
        return (index + 0.5) * ENERGY_FRAME, pause

    def activity(self, start, end, cutoff=None):
        """Return sustained audible runs, bridging dips between phones."""
        a, b = self.frame(start), self.frame(end)
        if b <= a:
            return []
        cutoff = self.cutoff(start, end) if cutoff is None else cutoff
        active = np.flatnonzero(self.rms[a:b + 1] > cutoff)
        if not len(active):
            return []
        runs = np.split(active, np.where(np.diff(active) > 25)[0] + 1)
        return [
            ((a + run[0]) * ENERGY_FRAME, min(end, (a + run[-1] + 1) * ENERGY_FRAME))
            for run in runs if len(run) >= 18 and run[-1] - run[0] >= 25
        ]


def align_reference(emissions, lines, romanizer, gap_bias=-0.04):
    numbered = [line for line in lines if not line.optional]
    aligned = force(emissions, [acoustic_words(line, romanizer) for line in numbered], gap_bias=gap_bias)
    by_line = dict(zip(numbered, aligned, strict=True))
    missing = []
    index = 0
    while index < len(lines):
        if not lines[index].optional:
            index += 1
            continue
        group_start = index
        while index < len(lines) and lines[index].optional:
            index += 1
        group = lines[group_start:index]
        for verse_id in dict.fromkeys(line.verse_id for line in group):
            candidates = [line for line in group if line.verse_id == verse_id]
            left = by_line[lines[group_start - 1]][-1].end if group_start else 0.0
            previous_optional = [by_line[line][-1].end for line in group if line in by_line]
            if previous_optional:
                left = previous_optional[-1]
            right = by_line[lines[index]][0].start if index < len(lines) else len(emissions) * FRAME
            a, b = round(left / FRAME), round(right / FRAME)
            texts = [acoustic_words(line, romanizer) for line in candidates]
            token_count = sum(len(word) for group_words in texts for word, _ in group_words)
            segment = []
            if b - a > token_count * 1.3:
                segment = force(emissions[a:b], texts, first_frame=a)
            matches = all(
                statistics.mean(word.confidence for word in words) >= 0.36
                and sum(word.confidence >= 0.25 for word in words) / len(words) >= 0.65
                for words in segment
            )
            if segment and matches:
                by_line.update(zip(candidates, segment, strict=True))
            else:
                missing.append(verse_id)

    return [Alignment(line, by_line[line]) for line in lines if line in by_line], missing


def unassigned_activity(energy, left, right, head=False, tail=False):
    if right - left < 1.55:
        return []
    # Exclude runs connected to the expected edge. MMS can end a word span
    # before its last vowel and reverberation have faded.
    hint_left = left if head else left + 0.22
    hint_right = right if tail else right - 0.16
    cutoff = energy.cutoff(left, right)
    return [
        (a, b) for a, b in energy.activity(hint_left, hint_right, cutoff)
        if b - a >= 1.05
        and (head or a - left >= 0.50)
        and (tail or right - b >= 0.35)
    ]


def recover_interrupted_alignment(energy, emissions, lines, romanizer, rows, missing, gaps):
    if not any(0 < cut < len(rows) for cut, _, _ in gaps):
        return rows, missing, gaps

    def quality(candidate):
        verse_lines = [row for row in candidate if row.line.verse_id != "colophon"]
        rates = [(row.end - row.start) / row.line.syllables for row in verse_lines]
        median = statistics.median(rates)
        stretch = sum(max(0, rate / median - 1.35) for rate in rates)
        split_verse = sum(
            min(1, (right.start - left.end) / 5)
            for left, right in zip(verse_lines, verse_lines[1:])
            if left.line.verse_id == right.line.verse_id
        )
        return statistics.mean(row.confidence for row in verse_lines) - (stretch + split_verse) / len(verse_lines)

    # A repeat can draw the CTC path into two renditions. Give the wildcard a
    # stronger option to consume whole lines, then retain the better fit.
    alternate, alternate_missing = align_reference(emissions, lines, romanizer, gap_bias=0.05)
    alternate_gaps = assign_boundaries(energy, alternate)
    if missing == alternate_missing and quality(alternate) > quality(rows):
        return alternate, alternate_missing, alternate_gaps
    return rows, missing, gaps


def repeat_candidates(alignments, cut, romanizer):
    candidates = set()
    grouped = defaultdict(list)
    for row in alignments:
        grouped[row.line.verse_id].append(row.line)

    for row in alignments[max(0, cut - 3):cut + 3]:
        line = row.line
        candidates.add((line.label, romanizer.compact(line.text)))
        verse = grouped[line.verse_id]
        if len(verse) > 1:
            candidates.add((line.verse_id, romanizer.compact(" ".join(part.text for part in verse))))
    return sorted(candidates)


def best_repeat(words, candidates, romanizer):
    """Find a recognized repeat, even when the gap also contains unrelated text."""
    spoken = [romanizer.compact(word["word"]) for word in words]
    best = None
    for start in range(len(spoken)):
        excerpt = ""
        for end in range(start + 1, len(spoken) + 1):
            excerpt += spoken[end - 1]
            for label, expected in candidates:
                if not 0.65 * len(expected) <= len(excerpt) <= 1.45 * len(expected):
                    continue
                similarity = Levenshtein.normalized_similarity(excerpt, expected)
                if similarity < 0.66:
                    continue
                # Prefer a complete verse to one of its lines when both are clear.
                rank = similarity * min(len(excerpt), len(expected)) ** 0.5
                if best is None or rank > best[0]:
                    best = (rank, start, end, label)
    return best


def identify_unassigned(waveform, gaps, alignments, romanizer):
    if not gaps:
        return []
    whisper = Whisper()
    grouped = defaultdict(list)
    for cut, start, end in gaps:
        grouped[cut].append((start, end))
    descriptions = []
    for cut, spans in grouped.items():
        start, end = spans[0][0], spans[-1][1]
        origin = max(0, start - 0.12)
        clip = waveform[round(origin * SAMPLE_RATE):round((end + 0.12) * SAMPLE_RATE)]
        transcript, words = whisper(clip)
        if cut == 0:
            kind = "Introduction or other material before the first line"
        elif cut == len(alignments):
            kind = "Material after the last line"
        else:
            kind = "Extra material between printed lines"

        match = best_repeat(words, repeat_candidates(alignments, cut, romanizer), romanizer)
        if match is None:
            descriptions.append((start, end, kind, transcript or "(no text decoded)"))
            continue

        _, left, right, label = match
        repeat_start = max(start, origin + words[left]["start"])
        repeat_end = min(end, origin + words[right - 1]["end"])
        if left:
            descriptions.append((start, repeat_start, kind, "".join(word["word"] for word in words[:left]).strip()))
        repeated = "".join(word["word"] for word in words[left:right]).strip()
        descriptions.append((repeat_start, repeat_end, f"Repeated {label}", repeated))
        if right < len(words):
            descriptions.append((repeat_end, end, kind, "".join(word["word"] for word in words[right:]).strip()))
    return descriptions


def assign_boundaries(energy, alignments):
    first, last = alignments[0], alignments[-1]
    gaps = []
    for index in range(len(alignments) + 1):
        previous = alignments[index - 1] if index else None
        following = alignments[index] if index < len(alignments) else None
        left = previous.words[-1].end if previous else 0.0
        right = following.words[0].start if following else energy.duration
        extra = unassigned_activity(energy, left, right, head=previous is None, tail=following is None)
        merged = []
        for a, b in extra:
            if merged and a - merged[-1][1] < 0.8:
                merged[-1] = (merged[-1][0], b)
            else:
                merged.append((a, b))
        gaps.extend((index, a, b) for a, b in merged)
        if previous and following and not extra:
            previous.end, previous.pause = energy.phrase_boundary(left, right)
            following.start = previous.end
            continue
        if previous and extra:
            previous.end, previous.pause = energy.boundary(left, extra[0][0])
        if following and extra:
            following.start, _ = energy.boundary(extra[-1][1], right)

    if not first.start:
        activity = energy.activity(first.words[0].start - 0.45, first.words[0].start + 0.55)
        onset = min(first.words[0].start, activity[0][0]) if activity else first.words[0].start
        first.start = max(0.0, onset - 0.5)
    if not last.end:
        decay = energy.final_decay(last.words[-1].end)
        last.end = min(energy.duration, decay + 0.5)
        last.pause = max(0.0, last.end - decay)
    return gaps


def encode(source, output, start, end):
    temp = output.with_name(f".{output.stem}.{os.getpid()}.m4a")
    try:
        ffmpeg(
            "-loglevel", "error", "-y", *AUDIO_INPUT_OPTIONS, "-ss", f"{start:.3f}",
            "-i", source, "-t", f"{end - start:.3f}", "-map", "0:a:0", "-map_metadata", "-1",
            "-ac", 1, "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "64k",
            "-movflags", "+faststart", temp,
        )
        os.replace(temp, output)
    finally:
        temp.unlink(missing_ok=True)


def page_payload(chapter, alignments, offset):
    payload = {"src": f"audio/bg{chapter}.m4a", "lines": {}, "colophon": None}
    previous_end = 0.0
    for row in alignments:
        segment = [round(t - offset, 2) for t in (row.start, row.end)]
        if segment[0] < previous_end or segment[1] <= segment[0]:
            raise ValueError(f"Non-monotonic timings on {row.line.label}: {segment}")
        previous_end = segment[1]
        if row.line.verse_id == "colophon":
            payload["colophon"] = segment
        else:
            payload["lines"].setdefault(row.line.verse_id, []).append(segment)
    return payload


def alignment_report(chapter, source, local, duration, start, end, in_place, rows, missing, extras):
    with local.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    report = [
        f"# Chapter {chapter} audio alignment",
        "",
        f"- Source {markdown(source)}",
        f"- Source file {markdown(local.name)}, {local.stat().st_size:,} bytes, {duration:.2f} s decoded",
        f"- Source SHA-256 {digest}",
        f"- Mode {'align in place' if in_place else 'trim and encode AAC-LC mono'}",
        f"- Trim offset {start:.3f} s, through {end:.3f} s of source audio",
        "- Aligner TorchAudio MMS_FA with uroman Sanskrit and 10 ms RMS frames",
    ]
    typical = statistics.median(
        (row.end - row.start) / row.line.syllables for row in rows if row.line.verse_id != "colophon"
    )
    report.extend([
        f"- Chapter median {typical:.3f} s/syllable (printed lines)",
        "",
        "| Line | Start (s) | End (s) | Duration (s) | Syllables | s/syllable | Confidence | End pause (s) | Flags |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ])
    for row in rows:
        span = row.end - row.start
        rate = span / row.line.syllables
        flags = []
        if abs(rate / typical - 1) > 0.35:
            flags.append("pace")
        weak = [f"{word.text} ({word.confidence:.2f})" for word in row.words if word.confidence < LOW_CONFIDENCE]
        if weak:
            flags.append("low confidence (" + ", ".join(weak) + ")")
        if row.pause < MIN_PAUSE:
            flags.append("no clear end pause")
        report.append(
            f"| {row.line.label} | {row.start - start:.2f} | {row.end - start:.2f} | {span:.2f} | "
            f"{row.line.syllables} | {rate:.3f} | {row.confidence:.2f} | {row.pause:.2f} | "
            f"{markdown(', '.join(flags))} |"
        )
    report.extend(["", "## Repeated, missing and extra material", "", "Times below are source-relative."])
    if not missing and not extras:
        report.extend(["", "No missing verses or sustained unassigned audio detected."])
    for verse_id in missing:
        label = "Colophon" if verse_id == "colophon" else f"Unnumbered verse {verse_id}"
        report.extend(["", f"- {label} omitted because MMS found no sufficiently confident rendition."])
    for a, b, kind, transcript in extras:
        report.extend(["", f"- {a:.2f}–{b:.2f} s, {kind}. Whisper transcript “{markdown(transcript)}”"])
    return "\n".join(report) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter", type=int, required=True, choices=range(1, 19), metavar="N")
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path.cwd(), help="output directory (default: current directory)")
    parser.add_argument("--source", help="HTTP(S) recording URL or local audio file")
    parser.add_argument("--no-encode", action="store_true", help="keep timings relative to an existing local recording")
    args = parser.parse_args()
    if args.no_encode and (not args.source or urllib.parse.urlparse(args.source).scheme):
        parser.error("--no-encode requires --source with a local file")
    chapter, lines = read_reference(args.reference.expanduser())
    if chapter != args.chapter:
        parser.error(f"reference is for chapter {chapter}")
    started = time.monotonic()
    source = args.source or SOURCE.format(chapter=chapter)
    local = source_path(source, chapter)
    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    waveform = decode_audio(local)
    romanizer = Romanizer()
    energy = Energy(waveform)
    print(f"Aligning {energy.duration:.1f} s from {local}", flush=True)
    emissions = emissions_for(waveform)
    rows, missing = align_reference(emissions, lines, romanizer)
    gaps = assign_boundaries(energy, rows)
    rows, missing, gaps = recover_interrupted_alignment(energy, emissions, lines, romanizer, rows, missing, gaps)
    extras = identify_unassigned(waveform, gaps, rows, romanizer)
    offset, end = (0.0, energy.duration) if args.no_encode else (rows[0].start, rows[-1].end)
    payload = page_payload(chapter, rows, offset)
    report = alignment_report(chapter, source, local, energy.duration, offset, end, args.no_encode, rows, missing, extras)
    stem = out_dir / f"ch{chapter:02d}"
    if not args.no_encode:
        output = out_dir / f"bg{chapter}.m4a"
        if output == local:
            parser.error("output audio would overwrite the source")
        encode(local, output, offset, end)
    stem.with_suffix(".audio.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    stem.with_suffix(".audio-report.md").write_text(report, encoding="utf-8")
    print(f"Aligned {len(rows)} segments in {time.monotonic() - started:.1f} s", flush=True)


if __name__ == "__main__":
    main()
