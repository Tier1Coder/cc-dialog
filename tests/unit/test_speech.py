import numpy as np

from cc_dialog.speech import read_wav, to_16k, write_wav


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
