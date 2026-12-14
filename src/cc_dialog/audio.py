"""Speaker: queued text to speech through one continuous pw-play, or a fake, or WAV files."""

import contextlib
import datetime
import json
import queue
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from cc_dialog import models, speech
from cc_dialog.speakable import segments, warm_up

SPEAKER = 5
INSIDE = 0.05  # a pause below this joins runs within a clause: no gap, just a crossfade
FAKE_RATE = 1000  # the fake "audio" is silence at this rate, so its length is the delay


def missing_models(names: list[str]) -> list[str]:
    return [n for n in names if not (models.data_dir() / "models" / n / ".complete").exists()]


def trim(samples: np.ndarray, rate: int, lead: float | None = 0.02, trail: float | None = 0.02):
    """Cut leading/trailing silence, keeping `lead`/`trail` seconds (None: leave that end).

    Silence is judged per 5 ms window against 2% of the run's peak.
    """
    win = int(0.005 * rate)
    n = len(samples) // win
    loud = (
        np.flatnonzero(
            np.abs(samples[: n * win]).reshape(n, win).max(axis=1) > 0.02 * np.abs(samples).max()
        )
        if n
        else []
    )
    if not len(loud):
        return samples
    start = 0 if lead is None else max(loud[0] * win - int(lead * rate), 0)
    end = len(samples) if trail is None else (loud[-1] + 1) * win + int(trail * rate)
    return samples[start:end]


def crossfade(a: np.ndarray, b: np.ndarray, rate: int, length: float = 0.015) -> np.ndarray:
    """Join `a` and `b`, overlapping `length` seconds with an equal-power fade."""
    n = min(int(length * rate), len(a), len(b))
    t = np.linspace(0, np.pi / 2, n, dtype=np.float32)
    mix = a[len(a) - n :] * np.cos(t) + b[:n] * np.sin(t)
    return np.concatenate([a[: len(a) - n], mix, b[n:]])


@dataclass(eq=False)
class Job:
    text: str
    emit: Callable[[dict], None]
    gen: int
    lang: str
    t0: float = field(default_factory=time.monotonic)
    first: float | None = None
    chunks: list = field(default_factory=list)
    rate: int = 0


class Speaker:
    """Says are synthesized in order by one thread and written by another into one player, so
    queued items play without a gap. `stop` bumps `gen`; work of an older generation is dropped.
    """

    def __init__(
        self, tts, lang: str, output_dir=None, timings=None, fake=False, say_log=None, delay=0.0
    ):
        self.tts, self.lang, self.fake, self.say_log, self.delay = tts, lang, fake, say_log, delay
        self.output_dir = Path(output_dir) if output_dir else None
        self.timings = Path(timings) if timings else None
        self.lock = threading.Lock()
        self.gen = 0
        self.pending: list[Job] = []  # unanswered says, in order
        self.proc: subprocess.Popen | None = None
        self.playhead = 0.0  # monotonic time when everything written so far has been played
        self.saved = 0
        self.jobs: queue.Queue[Job] = queue.Queue()
        self.parts: queue.Queue = queue.Queue()
        for target in (self._synthesize, self._play):
            threading.Thread(target=target, daemon=True).start()

    def say(self, text: str, emit: Callable[[dict], None], lang: str | None = None) -> None:
        with self.lock:
            job = Job(text, emit, self.gen, lang or self.lang)
            self.pending.append(job)
        self.jobs.put(job)

    def stop(self) -> None:
        with self.lock:
            self.gen += 1
            jobs, self.pending = self.pending, []
            self._kill()
            for job in jobs:
                job.emit({"event": "spoken", "cut": True})

    def close(self) -> None:
        with self.lock:
            self.gen += 1
            self.pending = []
            self._kill()

    def _kill(self) -> None:
        if self.proc:
            self.proc.kill()
            self.proc.wait()
            if self.proc.stdin:
                with contextlib.suppress(OSError):
                    self.proc.stdin.close()
            self.proc = None
        self.playhead = 0.0

    def _finish(self, job: Job, event: dict) -> None:
        with self.lock:
            if job not in self.pending:  # a stop already answered it
                return
            self.pending.remove(job)
            job.emit(event)
        if self.timings and event["event"] == "spoken":
            now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            first = job.first or 0.0
            line = {"t": now, "kind": "say", "first_audio_s": round(first, 3)}
            line |= {"total_s": round(time.monotonic() - job.t0, 3), "chars": len(job.text)}
            with self.timings.open("a", encoding="utf-8") as f:
                langs = sorted({lang for _, lang, _ in segments(job.text, job.lang)})
                f.write(json.dumps(line | {"langs": langs}) + "\n")

    def _render(self, text: str, lang: str | None = None) -> Iterator[tuple[np.ndarray, int]]:
        """One (samples, rate) part per sentence, each in its own language."""
        if self.fake:
            if self.say_log:
                with self.say_log.open("a", encoding="utf-8") as f:
                    f.write(text.replace("\n", " ") + "\n")
            if self.delay:
                yield np.zeros(int(self.delay * FAKE_RATE), np.float32), FAKE_RATE
            return
        parts = [p for p in segments(text, lang or self.lang) if p[0]]
        prev = None  # the held run: its join with the next one is not known yet
        for i, (run, run_lang, pause) in enumerate(parts):
            samples, rate = speech.synthesize(self.tts, run, run_lang, speaker=SPEAKER)
            before = parts[i - 1][2] if i else 0.0
            lead = 0.02 if before == 0 else 0.01 if before < INSIDE else 0.03
            trail = 0.15 if pause == 0 else 0.01 if pause < INSIDE else 0.03
            samples = trim(samples, rate, lead, trail)
            if prev is not None and before < INSIDE:
                samples = crossfade(prev, samples, rate)
            elif prev is not None:
                yield prev, rate
            elif before:
                pass
            prev = samples
            if pause >= INSIDE:
                yield np.concatenate([prev, np.zeros(int(pause * rate), np.float32)]), rate
                prev = None
        if prev is not None:
            yield prev, rate

    def _synthesize(self) -> None:
        while True:
            job = self.jobs.get()
            try:
                if job.gen == self.gen:
                    for part in self._render(job.text, job.lang):
                        if job.gen != self.gen:
                            break
                        self.parts.put((job, part))
                self.parts.put((job, None))
            except Exception as e:
                self.parts.put((job, e))

    def _play(self) -> None:
        while True:
            job, part = self.parts.get()
            if job.gen != self.gen:
                continue
            if isinstance(part, Exception):
                self._finish(job, {"event": "error", "message": f"{type(part).__name__}: {part}"})
            elif part is None:
                while job.gen == self.gen and time.monotonic() < self.playhead:
                    time.sleep(0.01)
                if job.gen == self.gen and self.output_dir and job.chunks:
                    self.saved += 1
                    wav = np.concatenate(job.chunks)
                    self.output_dir.mkdir(parents=True, exist_ok=True)
                    speech.write_wav(self.output_dir / f"{self.saved:03d}.wav", wav, job.rate)
                self._finish(job, {"event": "spoken"})
            else:
                with contextlib.suppress(OSError):  # the player was killed by stop
                    self._write(job, *part)

    def _write(self, job: Job, samples: np.ndarray, rate: int) -> None:
        if job.first is None:
            job.first = time.monotonic() - job.t0
        if self.output_dir:
            job.chunks.append(samples)
            job.rate = rate
            return
        with self.lock:
            if job.gen != self.gen:
                return
            if self.fake:
                proc = None
            elif not self.proc:
                cmd = ["pw-play", "--rate", str(rate), "--channels", "1", "--format", "s16", "-"]
                self.proc = subprocess.Popen(
                    cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            proc = self.proc
            self.playhead = max(self.playhead, time.monotonic()) + len(samples) / rate
        if proc and proc.stdin:
            proc.stdin.write((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
            proc.stdin.flush()


def load(lang: str, output_dir=None, timings=None) -> Speaker:
    """Load the TTS model (stderr timing) and build the speaker."""
    t0 = time.monotonic()
    tts = speech.load_tts()
    warm_up()
    print(f"cc-dialog: loaded tts and word lists {time.monotonic() - t0:.1f}s", file=sys.stderr)
    return Speaker(tts, lang, output_dir, timings)
