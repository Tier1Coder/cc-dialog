from cc_dialog.cli import main


def test_unknown_command_exits_with_usage_error(capsys):
    assert main(["serve"]) == 2
    assert "not implemented" in capsys.readouterr().err
