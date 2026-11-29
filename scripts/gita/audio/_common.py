"""Reference, romanization and audio I/O shared by the two commands."""

import json
import os
import re
import subprocess
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import uroman

WORK_DIR = Path.home() / "gita-work" / "audio"
MODEL_DIR = WORK_DIR / "models"
SAMPLE_RATE = 16_000
AUDIO_INPUT_OPTIONS = ("-protocol_whitelist", "file", "-format_whitelist", "mp3,mov,wav,flac,aac,ogg,matroska")
SPEAKERS = {
    "dhritarashtra": "dhṛtarāṣṭra uvāca",
    "sanjaya": "sañjaya uvāca",
    "arjuna": "arjuna uvāca",
    "bhagavan": "śrībhagavānuvāca",
}


@dataclass(frozen=True)
class Line:
    verse_id: str
    number: int
    text: str
    optional: bool = False

    @property
    def label(self):
        if self.verse_id == "colophon":
            return "Colophon"
        return f"{self.verse_id}.{self.number}"

    @property
    def syllables(self):
        return len(re.findall(r"ai|au|[aāiīuūṛṝḷḹeo]", self.text.lower()))


def read_reference(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    chapter = data["chapter"]
    if type(chapter) is not int or not 1 <= chapter <= 18:
        raise ValueError("Reference chapter must be an integer from 1 to 18.")

    lines = []
    verse_ids = set()
    for verse in data["verses"]:
        number = verse["num"]
        unnumbered = verse.get("unnumbered", False)
        if type(number) is not int or number < 0 or (number == 0) != unnumbered:
            raise ValueError(f"Invalid verse number or unnumbered marker: {number}")
        verse_id = f"bg{chapter}-{number:02d}"
        if verse_id in verse_ids or not verse["lines"]:
            raise ValueError(f"Repeated or empty verse: {verse_id}")
        verse_ids.add(verse_id)
        for index, row in enumerate(verse["lines"], start=1):
            text = unicodedata.normalize("NFC", row["iast"].strip())
            speaker = row.get("speaker")
            if speaker:
                if speaker not in SPEAKERS:
                    raise ValueError(f"Unknown speaker {speaker!r} on {verse_id}.{index}")
                text = f"{SPEAKERS[speaker]} {text}"
            line = Line(verse_id, index, text, unnumbered)
            if not line.syllables:
                raise ValueError(f"No IAST syllables on {line.label}")
            lines.append(line)

    if not any(not line.optional for line in lines):
        raise ValueError("Reference requires at least one numbered line.")
    colophon = data.get("colophon")
    if colophon:
        line = Line("colophon", 1, unicodedata.normalize("NFC", colophon.strip()), True)
        if not line.syllables:
            raise ValueError("No IAST syllables in the colophon.")
        lines.append(line)
    return chapter, lines


class Romanizer:
    def __init__(self):
        self.uroman = uroman.Uroman()

    def words(self, text):
        text = unicodedata.normalize("NFC", text.lower()).replace("’", "'")
        text = text.replace("ं", "ṁ").replace("ॐ", "oṁ")
        text = text.translate(str.maketrans({"ṁ": "m", "ṃ": "m", "ṅ": "n", "ñ": "n"}))
        text = self.uroman.romanize_string(text, lcode="san").lower()
        return re.findall(r"[a-z]+(?:'[a-z]+)*", text)

    def compact(self, text):
        normalized = "".join(self.words(text)).replace("'", "").replace("sh", "s")
        normalized = re.sub(r"(.)\1+", r"\1", normalized)
        return re.sub(r"m(?=[tdjcgk])", "n", normalized)


def ffmpeg(*args):
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", *map(str, args)]
    result = subprocess.run(command, capture_output=True)
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"FFmpeg failed: {detail}")
    return result


def decode_audio(path):
    result = ffmpeg(
        "-loglevel", "error", *AUDIO_INPUT_OPTIONS, "-i", path,
        "-map", "0:a:0", "-ac", 1, "-ar", SAMPLE_RATE, "-f", "f32le", "pipe:1",
    )
    waveform = np.frombuffer(result.stdout, dtype="<f4")
    if len(waveform) < SAMPLE_RATE or not np.isfinite(waveform).all():
        raise ValueError(f"Invalid or empty audio: {path}")
    return waveform


def markdown(text):
    return str(text).replace("|", r"\|").replace("\n", " ").replace("\r", " ")


class Whisper:
    def __init__(self):
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("HF_HOME", str(MODEL_DIR / "huggingface"))
        backend = os.environ.get("GITA_WHISPER_BACKEND", "auto")
        if backend not in {"auto", "cpu"}:
            raise ValueError("GITA_WHISPER_BACKEND must be auto or cpu.")
        self.model_path = None
        mac_arm = os.uname().machine == "arm64" and os.uname().sysname == "Darwin"
        if backend == "auto" and mac_arm and self.setup_mlx():
            return

        from faster_whisper import WhisperModel

        self.name = "Whisper large-v3 (faster-whisper CPU)"
        self.model = WhisperModel(
            "large-v3", device="cpu", compute_type="int8",
            download_root=str(MODEL_DIR / "huggingface" / "hub"),
        )

    def setup_mlx(self):
        try:
            import mlx.core as mx
            import mlx_whisper
        except ImportError:
            return False
        if not mx.metal.is_available():
            return False

        from huggingface_hub import snapshot_download

        self.name = "Whisper large-v3 (MLX)"
        self.transcribe = mlx_whisper.transcribe
        self.model_path = snapshot_download(
            "mlx-community/whisper-large-v3-mlx",
            revision="49e6aa286ad60c14352c404340ded53710378a11",
            allow_patterns=["config.json", "weights.npz"],
            cache_dir=MODEL_DIR / "huggingface" / "hub",
        )
        return True

    def __call__(self, clip):
        kwargs = dict(
            language="sa", condition_on_previous_text=False,
            temperature=0.0, word_timestamps=True, no_speech_threshold=None,
        )
        if self.model_path is not None:
            result = self.transcribe(clip, path_or_hf_repo=self.model_path, **kwargs)
            words = [word for segment in result["segments"] for word in segment.get("words", [])]
            return result["text"].strip(), words
        segments, _ = self.model.transcribe(clip, beam_size=1, **kwargs)
        text, words = [], []
        for segment in segments:
            text.append(segment.text)
            for word in segment.words or []:
                words.append({"word": word.word, "start": word.start, "end": word.end})
        return "".join(text).strip(), words
