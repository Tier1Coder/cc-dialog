"""Thin wrappers over sherpa-onnx: text to speech."""

import numpy as np
import sherpa_onnx as s

from cc_dialog.models import ensure


def write_wav(path, samples: np.ndarray, sample_rate: int) -> None:
    s.write_wave(str(path), samples, sample_rate)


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
