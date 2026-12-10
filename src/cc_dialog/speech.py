"""Thin wrappers over sherpa-onnx: speech to text, text to speech, voice activity."""

import wave
from typing import Literal

import numpy as np
import sherpa_onnx as s

from cc_dialog.models import ensure


def read_wav(path) -> tuple[np.ndarray, int]:
    """Read a 16-bit PCM WAV file (sherpa-onnx 2.0.4 has no read_wave); mix down to mono."""
    with wave.open(str(path)) as f:
        rate, channels = f.getframerate(), f.getnchannels()
        pcm = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2")
    return pcm.reshape(-1, channels).mean(axis=1).astype(np.float32) / 32768, rate


def write_wav(path, samples: np.ndarray, sample_rate: int) -> None:
    s.write_wave(str(path), samples, sample_rate)


def to_16k(samples: np.ndarray, sample_rate: int) -> np.ndarray:
    samples = np.asarray(samples, dtype=np.float32)
    if sample_rate == 16000:
        return samples
    n = round(len(samples) * 16000 / sample_rate)
    x = np.linspace(0, len(samples) - 1, n)
    return np.interp(x, np.arange(len(samples)), samples).astype(np.float32)


def load_recognizer(name: Literal["parakeet", "whisper"], language: str = "", threads: int = 4):
    d = f"{ensure(name)}/"
    if name == "parakeet":
        return s.OfflineRecognizer.from_transducer(
            encoder=d + "encoder.int8.onnx",
            decoder=d + "decoder.int8.onnx",
            joiner=d + "joiner.int8.onnx",
            tokens=d + "tokens.txt",
            num_threads=threads,
            model_type="nemo_transducer",
            sample_rate=16000,
            feature_dim=128,
        )
    return s.OfflineRecognizer.from_whisper(
        encoder=d + "turbo-encoder.int8.onnx",
        decoder=d + "turbo-decoder.int8.onnx",
        tokens=d + "turbo-tokens.txt",
        language=language,
        task="transcribe",
        num_threads=threads,
    )


def transcribe(recognizer, samples: np.ndarray, sample_rate: int) -> str:
    stream = recognizer.create_stream()
    stream.accept_waveform(sample_rate, samples)
    recognizer.decode_stream(stream)
    return stream.result.text.strip()


def load_tts(threads: int = 4):
    d = f"{ensure('supertonic')}/"
    supertonic = s.OfflineTtsSupertonicModelConfig(
        duration_predictor=d + "duration_predictor.int8.onnx",
        text_encoder=d + "text_encoder.int8.onnx",
        vector_estimator=d + "vector_estimator.int8.onnx",
        vocoder=d + "vocoder.int8.onnx",
        tts_json=d + "tts.json",
        unicode_indexer=d + "unicode_indexer.bin",
        voice_style=d + "voice.bin",
    )
    model = s.OfflineTtsModelConfig(supertonic=supertonic, num_threads=threads)
    return s.OfflineTts(s.OfflineTtsConfig(model=model))


def synthesize(
    tts, text: str, lang: str, speaker: int = 0, speed: float = 1.0
) -> tuple[np.ndarray, int]:
    config = s.GenerationConfig()
    config.sid = speaker
    config.speed = speed
    config.num_steps = 5
    config.extra = {"lang": lang}
    audio = tts.generate(text, config)
    return np.asarray(audio.samples, dtype=np.float32), audio.sample_rate


def load_vad():
    config = s.VadModelConfig()
    config.silero_vad.model = str(ensure("vad") / "silero_vad.onnx")
    config.sample_rate = 16000
    return s.VoiceActivityDetector(config, buffer_size_in_seconds=30)


def trim(vad, samples: np.ndarray, sample_rate: int, pad: float = 0.3) -> np.ndarray:
    """Keep the speech spans plus pad seconds of real audio around them; return 16 kHz audio."""
    x = to_16k(samples, sample_rate)
    vad.reset()
    for i in range(0, len(x) - 511, 512):
        vad.accept_waveform(x[i : i + 512])
    vad.flush()
    spans = []
    while not vad.empty():
        start = vad.front.start
        spans.append((start, start + len(vad.front.samples)))
        vad.pop()
    if not spans:
        return x
    return x[max(0, spans[0][0] - int(pad * 16000)) : spans[-1][1] + int(pad * 16000)]
