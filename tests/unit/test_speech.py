import numpy as np

from cc_dialog.speech import read_wav, to_16k, trim, write_wav


def test_to_16k_identity():
    x = np.random.default_rng(0).random(100, dtype=np.float32)
    assert np.array_equal(to_16k(x, 16000), x)


def test_to_16k_length_and_dtype():
    x = np.zeros(44100, dtype=np.float32)
    y = to_16k(x, 44100)
    assert len(y) == 16000
    assert y.dtype == np.float32


def test_wav_round_trip(tmp_path):
    x = np.sin(np.linspace(0, 100, 8000)).astype(np.float32) * 0.5
    write_wav(tmp_path / "a.wav", x, 16000)
    y, rate = read_wav(tmp_path / "a.wav")
    assert rate == 16000
    assert np.allclose(x, y, atol=1e-3)


class FakeVad:
    """Reports the given (start, end) spans once flushed."""

    def __init__(self, spans):
        self.spans = list(spans)
        self.queue = []

    def reset(self):
        self.queue = []

    def accept_waveform(self, chunk):
        pass

    def flush(self):
        self.queue = list(self.spans)

    def empty(self):
        return not self.queue

    @property
    def front(self):
        start, end = self.queue[0]
        return type("Segment", (), {"start": start, "samples": np.zeros(end - start)})()

    def pop(self):
        self.queue.pop(0)


def test_trim_keeps_pre_roll_around_speech():
    x = np.arange(48000, dtype=np.float32)
    y = trim(FakeVad([(20000, 22000), (30000, 32000)]), x, 16000)
    assert np.array_equal(y, x[20000 - 4800 : 32000 + 4800])


def test_trim_without_speech_is_unchanged():
    x = np.arange(16000, dtype=np.float32)
    assert np.array_equal(trim(FakeVad([]), x, 16000), x)


def test_trim_clamps_at_the_edges():
    x = np.arange(16000, dtype=np.float32)
    assert np.array_equal(trim(FakeVad([(1000, 15500)]), x, 16000), x)
