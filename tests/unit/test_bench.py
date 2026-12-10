from pathlib import Path

import numpy as np

from cc_dialog import bench


def tone(amp: float, seconds: float = 1.0, rate: int = 16000) -> np.ndarray:
    return np.full(int(seconds * rate), amp, dtype=np.float32)


def test_level_report_normal():
    out = bench.level_report(tone(0.3), 16000)
    assert out == "peak -10.5 dBFS, rms -10.5 dBFS"


def test_level_report_too_quiet():
    assert "too quiet" in bench.level_report(tone(0.01), 16000)


def test_level_report_clipping():
    assert "clipping" in bench.level_report(tone(1.0), 16000)


def test_level_report_too_short():
    assert "no speech?" in bench.level_report(tone(0.3, seconds=0.1), 16000)


def test_level_report_all_zero():
    out = bench.level_report(np.zeros(16000, dtype=np.float32), 16000)
    assert out.startswith("peak -inf dBFS") and "too quiet" in out


def test_load_sentences(tmp_path: Path):
    f = tmp_path / "s.tsv"
    f.write_text("id\tlang\tcategory\ttext\npl-01\tpl\tconversation\tCześć, świecie.\n", "utf-8")
    assert bench.load_sentences(f) == [
        bench.Sentence("pl-01", "pl", "conversation", "Cześć, świecie.")
    ]


def test_real_sentences_load():
    rows = bench.load_sentences(Path(__file__).parents[2] / "evals/speech/sentences.tsv")
    assert len(rows) == 50


def test_normalize():
    assert bench.normalize("  Tak,  Zrób TO!  ") == "tak zrób to"


def test_wer():
    assert bench.wer("to jest test", "To jest test.") == 0
    assert bench.wer("to jest test", "to test") == 1 / 3
    assert bench.wer("a b", "c d") == 1
    assert bench.wer("", "") == 0
    assert bench.wer("", "x") == 1


def test_has_non_latin():
    assert bench.has_non_latin("t\u0430k")
    assert bench.has_non_latin("alpha \u03b1")
    assert not bench.has_non_latin("Zażółć gęślą jaźń 123")


def test_median_p90():
    assert bench.median([3, 1, 2]) == 2
    assert bench.median([1, 2, 3, 4]) == 2.5
    assert bench.p90(list(range(1, 11))) == 9
    assert bench.p90([5]) == 5


def test_md_table():
    out = bench.md_table(["a", "b"], [["1", "x|y"]])
    assert out.splitlines() == ["| a | b |", "| --- | --- |", "| 1 | x\\|y |"]


def test_shuffled_labels_seeded():
    first = bench.shuffled_labels(["w", "x", "y", "z"], seed=3)
    assert first == bench.shuffled_labels(["w", "x", "y", "z"], seed=3)
    assert [label for label, _ in first] == ["A", "B", "C", "D"]
    assert sorted(item for _, item in first) == ["w", "x", "y", "z"]


def test_parse_ranking():
    assert bench.parse_ranking("b a c", ["A", "B", "C"]) == ["B", "A", "C"]
    assert bench.parse_ranking("ab", ["A", "B", "C"]) is None


def test_stt_report():
    rows = [bench.Sentence("pl-01", "pl", "conversation", "Tak.")]
    utt = {"pl-01": {"id": "pl-01", "text": "Так", "seconds": 0.5}}
    data = {"parakeet": {"utts": utt, "peak_rss_mb": 900.0, "load_seconds": 2.0}}
    report = bench.stt_report(rows, data)
    assert "| parakeet | 0.50 | 0.50 | 900 | 2.0 | conversation 1.00 | 1 |" in report
    assert "| pl-01 | Tak. | Так | 1.00 |" in report
