import json
import time

import numpy as np
import pytest

from cc_dialog import audio, speech


def wait_for(cond, seconds=2.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not cond():
        time.sleep(0.01)
    return cond()


@pytest.fixture
def calls(monkeypatch):
    got = []

    def synth(tts, text, lang, speaker=0, speed=1.0):
        got.append((text, lang))
        return np.zeros(2400, np.float32), 24000

    monkeypatch.setattr(speech, "synthesize", synth)
    return got


def test_each_sentence_uses_its_own_language(calls, tmp_path):
    speaker = audio.Speaker(None, "pl", output_dir=tmp_path / "wav", timings=tmp_path / "t.jsonl")
    done = []
    speaker.say("Since the 4080 is mostly sold out. Zrób to jeszcze dzisiaj.", done.append)
    speaker.say("```\ncode\n```", done.append)
    assert wait_for(lambda: len(done) == 2)
    assert done == [{"event": "spoken"}] * 2
    assert calls == [
        ("Since the four thousand eighty is mostly sold out.", "en"),
        ("Zrób to jeszcze dzisiaj.", "pl"),
    ]
    assert (tmp_path / "wav" / "001.wav").stat().st_size > 1000
    line = json.loads((tmp_path / "t.jsonl").read_text().splitlines()[0])
    assert line["kind"] == "say" and line["chars"] == 59 and "text" not in line
    assert 0 <= line["first_audio_s"] <= line["total_s"]


def test_synthesis_error_is_answered_in_place(monkeypatch, tmp_path):
    def boom(*args, **kwargs):
        raise RuntimeError("bad")

    monkeypatch.setattr(speech, "synthesize", boom)
    speaker = audio.Speaker(None, "pl", output_dir=tmp_path)
    done = []
    speaker.say("Jakieś zdanie do przeczytania.", done.append)
    assert wait_for(lambda: done)
    assert done[0]["event"] == "error" and "bad" in done[0]["message"]


def test_trim_keeps_requested_silence_and_uses_peak_relative_threshold():
    x = np.zeros(24000, np.float32)
    x[12000:12100] = 0.5
    x[:12000] = 0.005  # faint noise: below 2% of the peak, so silence
    assert len(audio.trim(x, 24000, 0.01, 0.01)) == 240 + 120 + 240  # 10 ms, one 5 ms window, 10 ms
    assert len(audio.trim(x, 24000, None, 0.0)) == 12000 + 120
    assert len(audio.trim(np.zeros(100, np.float32), 24000)) == 100


def test_crossfade_is_equal_power_and_click_free():
    a, b = np.ones(480, np.float32), np.ones(480, np.float32)
    y = audio.crossfade(a, b, 24000)  # 15 ms = 360 samples overlap
    assert len(y) == 480 + 480 - 360
    assert np.all(y >= 1 - 1e-6) and y.max() < 1.42  # sin + cos peaks at sqrt(2)
    assert np.allclose(y[:120], 1) and np.allclose(y[-120:], 1)


def test_inside_clause_join_has_no_pause(monkeypatch, tmp_path):
    def synth(tts, text, lang, speaker=0, speed=1.0):
        x = np.zeros(24000, np.float32)
        x[6000:18000] = 0.5
        return x, 24000

    monkeypatch.setattr(speech, "synthesize", synth)
    monkeypatch.setattr(audio, "segments", lambda t, d: [("a", "pl", 0.04), ("b", "en", 0.0)])
    parts = list(audio.Speaker(None, "pl", output_dir=tmp_path)._render("x"))
    assert len(parts) == 1
    # lead 20 ms + run + 10 ms + run + 10 ms + 150 ms trail, minus the 15 ms overlap
    assert len(parts[0][0]) == 480 + 12000 + 240 + 240 + 12000 + 3600 - 360 - 0
    monkeypatch.setattr(audio, "segments", lambda t, d: [("a", "pl", 0.12), ("b", "en", 0.0)])
    assert len(list(audio.Speaker(None, "pl", output_dir=tmp_path)._render("x"))) == 2


def test_mixed_sentence_is_synthesized_per_run(calls, tmp_path):
    speaker = audio.Speaker(None, "en", output_dir=tmp_path / "wav")
    done = []
    speaker.say("Sure thing, so let me know, żeby zrobić coś fajnego, tak jest.", done.append)
    assert wait_for(lambda: len(done) == 1)
    assert [lang for _, lang in calls] == ["en", "pl"]


def test_say_lang_is_the_default_for_that_job_only(calls, tmp_path):
    speaker = audio.Speaker(None, "pl", output_dir=tmp_path)
    done = []
    speaker.say("2024", done.append, "en")
    speaker.say("2024", done.append)
    assert wait_for(lambda: len(done) == 2)
    assert [lang for _, lang in calls] == ["en", "pl"]
