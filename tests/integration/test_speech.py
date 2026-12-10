import re
import socket
import time

import numpy as np
import pytest

from cc_dialog import speech
from cc_dialog.models import ensure

pytestmark = pytest.mark.slow

PL = "Tak, uruchom testy jednostkowe."
EN = "Yes, run the unit tests."


def norm(text):
    return re.sub(r"[^\w ]", "", text.lower()).strip()


@pytest.fixture(scope="module")
def models():
    for name in ("parakeet", "whisper", "supertonic", "vad"):
        ensure(name)


@pytest.fixture
def offline(models, monkeypatch):
    def blocked(*args, **kwargs):
        raise OSError("network blocked")

    monkeypatch.setattr(socket, "socket", blocked)


def timed(label, fn, *args, **kwargs):
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    print(f"{label}: {time.perf_counter() - start:.2f}s")
    return result


@pytest.fixture
def tts(offline):
    return timed("load tts", speech.load_tts)


@pytest.mark.parametrize(
    ("lang", "text", "expected"),
    [
        ("pl", PL, "uruchom testy jednostkowe"),
        ("en", EN, "run the unit tests"),
    ],
)
def test_parakeet_hears_supertonic(tts, lang, text, expected):
    samples, rate = timed(f"synthesize {lang}", speech.synthesize, tts, text, lang)
    audio = speech.to_16k(samples, rate)
    asr = timed("load parakeet", speech.load_recognizer, "parakeet")
    heard = timed(f"parakeet {lang}", speech.transcribe, asr, audio, 16000)
    print(f"parakeet {lang}: {heard!r}")
    assert expected in norm(heard)


def test_whisper_polish(tts):
    samples, rate = speech.synthesize(tts, PL, "pl")
    audio = speech.to_16k(samples, rate)
    asr = timed("load whisper", speech.load_recognizer, "whisper", "pl")
    heard = timed("whisper pl", speech.transcribe, asr, audio, 16000)
    print(f"whisper pl: {heard!r}")
    assert "uruchom testy jednostkowe" in norm(heard)


def test_trim_cuts_silence_but_keeps_speech(tts):
    samples, rate = speech.synthesize(tts, EN, "en")
    speech_audio = speech.to_16k(samples, rate)
    silence = np.zeros(3 * 16000, dtype=np.float32)
    padded = np.concatenate([silence, speech_audio, silence])
    trimmed = speech.trim(speech.load_vad(), padded, 16000)
    assert len(trimmed) < len(padded) - 4 * 16000
    asr = speech.load_recognizer("parakeet")
    assert "run the unit tests" in norm(speech.transcribe(asr, trimmed, 16000))
