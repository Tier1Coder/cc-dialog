import io
import json
from unittest.mock import patch

from cc_dialog import cli
from cc_dialog.audio import Speaker


def test_serve_missing_pw_play_errors_and_exits_1(capsys, monkeypatch):
    monkeypatch.setattr("shutil.which", lambda _: None)
    assert cli.main(["serve"]) == 1
    assert "pipewire-bin" in capsys.readouterr().out


def test_serve_missing_model_downloads_then_ready(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda t: f"/usr/bin/{t}")
    monkeypatch.setenv("CC_DIALOG_DATA_DIR", str(tmp_path))
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    fake = Speaker(None, "pl", fake=True)
    with (
        patch("cc_dialog.models.ensure") as ensure,
        patch("cc_dialog.audio.load", return_value=fake),
    ):
        assert cli.main(["serve"]) == 0
    assert ensure.call_args.args[0] == "supertonic"
    events = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert [e["event"] for e in events] == ["status", "ready"]
    assert "downloading voice model" in events[0]["message"]


def test_serve_download_failure_errors_and_exits_1(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda t: f"/usr/bin/{t}")
    monkeypatch.setenv("CC_DIALOG_DATA_DIR", str(tmp_path))
    with patch("cc_dialog.models.ensure", side_effect=OSError("offline")):
        assert cli.main(["serve"]) == 1
    events = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert [e["event"] for e in events] == ["status", "error"]


def test_output_dir_skips_player_check(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr("shutil.which", lambda _: None)
    monkeypatch.setenv("CC_DIALOG_DATA_DIR", str(tmp_path))
    with patch("cc_dialog.models.ensure", side_effect=OSError("offline")):
        cli.main(["serve", "--output-dir", str(tmp_path)])
    assert "pw-play" not in capsys.readouterr().out


def test_serve_defaults():
    args = cli.build_parser().parse_args(["serve"])
    assert (args.lang, args.fake, args.delay) == ("pl", False, 0.0)


def test_dispatch_setup():
    with patch("cc_dialog.models.ensure") as ensure:
        assert cli.main(["setup"]) == 0
    assert ensure.call_args.args[0] == "supertonic"
