from cc_dialog.cli import main


def test_commands_not_implemented_yet(capsys):
    assert main(["serve"]) == 2
    assert "not implemented" in capsys.readouterr().err
