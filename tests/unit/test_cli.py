from pathlib import Path
from unittest.mock import patch

from cc_dialog import cli


def test_serve_not_implemented(capsys):
    assert cli.main(["serve"]) == 2
    assert "not implemented" in capsys.readouterr().err


def test_setup_models_option():
    args = cli.build_parser().parse_args(["setup", "--models", "vad,whisper"])
    assert args.models == ["vad", "whisper"]


def test_setup_default_models():
    args = cli.build_parser().parse_args(["setup"])
    assert args.models == ["parakeet", "whisper", "vad", "supertonic"]


def test_bench_record():
    args = cli.build_parser().parse_args(["bench", "record", "--from", "mix-03"])
    assert (args.bench_command, args.start) == ("record", "mix-03")


def test_bench_stt_and_tts_defaults():
    parser = cli.build_parser()
    assert parser.parse_args(["bench", "stt"]).models == ["parakeet", "whisper"]
    assert parser.parse_args(["bench", "tts"]).count == 5
    assert parser.parse_args(["bench", "stt-worker", "--model", "whisper"]).model == "whisper"


def test_dispatch_calls_bench_handlers():
    with patch("cc_dialog.bench.run_record", return_value=0) as record:
        assert cli.main(["bench", "record"]) == 0
    record.assert_called_once_with(None, Path("evals/speech/sentences.tsv"))
    with patch("cc_dialog.bench.run_stt", return_value=0) as stt:
        assert cli.main(["bench", "stt", "--models", "whisper"]) == 0
    stt.assert_called_once_with(["whisper"])
    with patch("cc_dialog.bench.run_tts", return_value=0) as tts:
        assert cli.main(["bench", "tts", "--count", "2"]) == 0
    tts.assert_called_once_with(2)
    with patch("cc_dialog.bench.run_stt_worker", return_value=0) as worker:
        assert cli.main(["bench", "stt-worker", "--model", "parakeet"]) == 0
    worker.assert_called_once_with("parakeet")


def test_dispatch_setup():
    with patch("cc_dialog.models.ensure") as ensure:
        assert cli.main(["setup", "--models", "vad"]) == 0
    assert ensure.call_args.args[0] == "vad"


def test_default_sentences_path_loads_the_benchmark_set():
    from cc_dialog import bench

    args = cli.build_parser().parse_args(["bench", "record"])
    assert len(bench.load_sentences(args.sentences)) == 50
