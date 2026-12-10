"""Speech benchmark: pure logic first, then small I/O helpers and the three bench commands."""

import csv
import hashlib
import json
import math
import random
import signal
import subprocess
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path
from typing import Literal, NamedTuple

import numpy as np

SENTENCES = Path("evals/speech/sentences.tsv")
RECORDINGS = Path("evals/speech/recordings")
RESULTS = Path("evals/speech/results")
SEED = 1
PIPER_VOICES = {
    "darkman": "cf757ee307e3a7c23d5d8f69934deab51683d01c1c6be376d3e13146020f1530",
    "gosia": "d322ded1f1daffeab41bbacd43d6f62ac83a4a5d4d63a297aa39f345f506b358",
}
PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pl/pl_PL/{v}/medium/pl_PL-{v}-medium.onnx"


class Sentence(NamedTuple):
    id: str
    lang: str
    category: str
    text: str


# Pure logic


def load_sentences(path: Path = SENTENCES) -> list[Sentence]:
    with path.open(encoding="utf-8", newline="") as f:
        return [Sentence(**row) for row in csv.DictReader(f, delimiter="\t")]


def normalize(text: str) -> str:
    """Lowercase, drop punctuation, collapse spaces."""
    text = "".join(" " if unicodedata.category(c)[0] in "PS" else c for c in text.lower())
    return " ".join(text.split())


def wer(reference: str, hypothesis: str) -> float:
    """Word error rate after normalisation (word-level Levenshtein / reference length)."""
    ref, hyp = normalize(reference).split(), normalize(hypothesis).split()
    if not ref:
        return float(bool(hyp))
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1] / len(ref)


def has_non_latin(text: str) -> bool:
    """True if the text has any Cyrillic or Greek letter."""
    return any(
        c.isalpha() and unicodedata.name(c, "").split(" ")[0] in ("CYRILLIC", "GREEK") for c in text
    )


def median(values: list[float]) -> float:
    s = sorted(values)
    mid = len(s) // 2
    return s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2


def p90(values: list[float]) -> float:
    """Nearest-rank 90th percentile."""
    s = sorted(values)
    return s[math.ceil(0.9 * len(s)) - 1]


def level_report(samples: np.ndarray, sample_rate: int) -> str:
    """Peak and RMS in dBFS plus warnings for a recording that is too quiet, clipped or short."""

    def db(x: float) -> float:
        return 20 * math.log10(x) if x > 0 else -math.inf

    peak = db(float(np.max(np.abs(samples)))) if len(samples) else -math.inf
    rms = db(float(np.sqrt(np.mean(np.square(samples))))) if len(samples) else -math.inf
    out = f"peak {peak:.1f} dBFS, rms {rms:.1f} dBFS"
    if peak < -20:
        out += " — too quiet, move closer or raise input volume"
    if peak > -0.5:
        out += " — clipping, lower input volume"
    if len(samples) / sample_rate < 0.3:
        out += " — no speech?"
    return out


def md_table(header: list[str], rows: list[list[str]]) -> str:
    def line(cells: list[str]) -> str:
        return "| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in cells) + " |"

    return "\n".join([line(header), line(["---"] * len(header)), *map(line, rows)])


def shuffled_labels[T](items: list[T], seed: int) -> list[tuple[str, T]]:
    """Pair the items with anonymous labels A, B, C... in a seeded random order."""
    items = list(items)
    random.Random(seed).shuffle(items)
    return [(chr(ord("A") + i), item) for i, item in enumerate(items)]


def parse_ranking(answer: str, labels: list[str]) -> list[str] | None:
    """Parse 'BACD' or 'B A C D' into a label list, or None if it is not a full ranking."""
    ranking = [c for c in answer.upper() if c.isalpha()]
    return ranking if sorted(ranking) == sorted(labels) else None


def stt_report(sentences: list[Sentence], data: dict) -> str:
    """Markdown report. data[model] = {utts: {id: {text, seconds}}, peak_rss_mb, load_seconds}."""
    models = list(data)
    rows_by_model = {m: [s for s in sentences if s.id in data[m]["utts"]] for m in models}
    summary = []
    for m in models:
        utts = data[m]["utts"]
        secs = [u["seconds"] for u in utts.values()]
        cats: dict[str, list[float]] = {}
        for s in rows_by_model[m]:
            cats.setdefault(s.category, []).append(wer(s.text, utts[s.id]["text"]))
        cat_text = ", ".join(f"{c} {sum(v) / len(v):.2f}" for c, v in cats.items())
        non_latin = sum(has_non_latin(u["text"]) for u in utts.values())
        summary.append(
            [
                m,
                f"{median(secs):.2f}" if secs else "-",
                f"{p90(secs):.2f}" if secs else "-",
                f"{data[m]['peak_rss_mb']:.0f}",
                f"{data[m]['load_seconds']:.1f}",
                cat_text,
                str(non_latin),
            ]
        )
    head = ["model", "median s", "p90 s", "peak RSS MB", "load s", "mean WER", "non-Latin"]
    table = []
    for s in sentences:
        if not any(s.id in data[m]["utts"] for m in models):
            continue
        row = [s.id, s.text]
        for m in models:
            u = data[m]["utts"].get(s.id)
            row += [u["text"], f"{wer(s.text, u['text']):.2f}"] if u else ["-", "-"]
        table.append(row)
    thead = ["id", "reference"] + [x for m in models for x in (m, f"WER {m}")]
    return (
        "# Speech-to-text results\n\n"
        "Utterances were VAD-trimmed (Silero) with 0.3 s padding before transcription.\n\n"
        f"{md_table(head, summary)}\n\n## Per utterance\n\n{md_table(thead, table)}\n"
    )


# I/O helpers


def record_to(path: Path) -> None:
    """Record 16 kHz mono WAV with arecord until Enter."""
    path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1", str(path)])
    try:
        input("  recording... press Enter to stop ")
    finally:
        proc.send_signal(signal.SIGINT)
        proc.wait()


def play(path: Path) -> None:
    subprocess.run(["pw-play", str(path)], check=False)


def run_record(start: str | None = None, sentences: Path = SENTENCES) -> int:
    from cc_dialog import speech

    rows = load_sentences(sentences)
    if start:
        ids = [s.id for s in rows]
        if start not in ids:
            print(f"unknown id: {start}", file=sys.stderr)
            return 1
        rows = rows[ids.index(start) :]
    print("Recording 16 kHz mono 16-bit from the system default microphone.")
    for s in rows:
        path = RECORDINGS / f"{s.id}.wav"
        if path.exists():
            continue
        print(f"\n[{s.id}] {s.text}")
        if input("Enter to record, q to quit: ").strip().lower() == "q":
            return 0
        while True:
            record_to(path)
            print(level_report(*speech.read_wav(path)))
            key = input("Enter keep · p play · r redo · q quit: ").strip().lower()
            while key == "p":
                play(path)
                key = input("Enter keep · p play · r redo · q quit: ").strip().lower()
            if key == "q":
                return 0
            if key != "r":
                break
    print("done")
    return 0


def run_stt_worker(model: Literal["parakeet", "whisper"]) -> int:
    """Transcribe all recordings; print JSON lines. Runs in its own process for per-model RSS."""
    import resource

    from cc_dialog import speech

    rows = [s for s in load_sentences() if (RECORDINGS / f"{s.id}.wav").exists()]
    vad = speech.load_vad()
    load_seconds = 0.0
    for lang in sorted({s.lang if model == "whisper" else "" for s in rows}):
        t0 = time.perf_counter()
        rec = speech.load_recognizer(model, language=lang)
        load_seconds += time.perf_counter() - t0
        for s in rows:
            if (s.lang if model == "whisper" else "") != lang:
                continue
            samples, sr = speech.read_wav(RECORDINGS / f"{s.id}.wav")
            samples = speech.trim(vad, samples, sr)
            t0 = time.perf_counter()
            text = speech.transcribe(rec, samples, 16000)
            line = {"id": s.id, "text": text, "seconds": time.perf_counter() - t0}
            print(json.dumps(line, ensure_ascii=False), flush=True)
        del rec
    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # KiB on Linux
    print(json.dumps({"peak_rss_mb": peak_rss_mb, "load_seconds": load_seconds}), flush=True)
    return 0


def run_stt(models: list[str]) -> int:
    sentences = load_sentences()
    data: dict = {}
    for m in models:
        print(f"transcribing with {m}...")
        proc = subprocess.run(
            [sys.executable, "-m", "cc_dialog", "bench", "stt-worker", "--model", m],
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode:
            print(f"{m} worker failed", file=sys.stderr)
            return 1
        lines = [json.loads(x) for x in proc.stdout.splitlines() if x.startswith("{")]
        utts = {x["id"]: x for x in lines if "id" in x}
        data[m] = {"utts": utts, **lines[-1]}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "stt.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
    (RESULTS / "stt.md").write_text(stt_report(sentences, data), encoding="utf-8")
    print(f"wrote {RESULTS / 'stt.md'}")
    return 0


def piper_voice(voice: str) -> Path:
    """Download a Piper voice once into data_dir()/piper/ and verify its SHA-256."""
    from cc_dialog import models

    folder = models.data_dir() / "piper"
    folder.mkdir(parents=True, exist_ok=True)
    onnx = folder / f"pl_PL-{voice}-medium.onnx"
    if not onnx.exists():
        url = PIPER_URL.format(v=voice)
        urllib.request.urlretrieve(url, onnx)
        if hashlib.sha256(onnx.read_bytes()).hexdigest() != PIPER_VOICES[voice]:
            onnx.unlink()
            raise ValueError(f"SHA-256 mismatch for piper voice {voice}")
        urllib.request.urlretrieve(url + ".json", folder / (onnx.name + ".json"))
    return onnx


def piper_synthesize(voice: str, text: str, out: Path) -> None:
    """Run Piper (GPL) as a separate program; it is never imported."""
    cmd = ["uvx", "--python", "3.13", "--from", "piper-tts==1.9.0", "piper"]
    cmd += ["--model", str(piper_voice(voice)), "--output_file", str(out)]
    subprocess.run(cmd, input=text, text=True, check=True, stdout=subprocess.DEVNULL)


def run_tts(count: int) -> int:
    from cc_dialog import speech

    rows = random.Random(SEED).sample(load_sentences(), count)
    tts = speech.load_tts()
    out_dir = RECORDINGS / "tts"
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = []
    for n, s in enumerate(rows):
        voices = ["supertonic-0", "supertonic-5"]
        if s.lang == "pl":
            voices += [f"piper-{v}" for v in PIPER_VOICES]
        labelled = shuffled_labels(voices, SEED + n)
        for label, voice in labelled:
            path = out_dir / f"{s.id}-{label}.wav"
            if voice.startswith("supertonic"):
                samples, sr = speech.synthesize(tts, s.text, s.lang, speaker=int(voice[-1]))
                speech.write_wav(path, samples, sr)
            else:
                piper_synthesize(voice.removeprefix("piper-"), s.text, path)
        labels = [label for label, _ in labelled]
        print(f"\n[{s.id}] {s.text}")
        while True:
            answer = input(f"Type a label to play ({' '.join(labels)}) or rank best to worst: ")
            ranking = parse_ranking(answer, labels)
            if ranking:
                break
            if answer.strip().upper() in labels:
                play(out_dir / f"{s.id}-{answer.strip().upper()}.wav")
        names = dict(labelled)
        lines.append(f"- {s.id}: " + " > ".join(f"{label} ({names[label]})" for label in ranking))
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "tts.md"
    title = "" if path.exists() else "# Text-to-speech blind ranking\n"
    with path.open("a", encoding="utf-8") as f:
        f.write(f"{title}\n## Ranking {time.strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write("\n".join(lines) + "\n")
    print(f"appended to {RESULTS / 'tts.md'}")
    return 0
