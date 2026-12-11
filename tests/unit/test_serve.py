import io
import json

from cc_dialog.serve import FakeBackend, serve


def run(tmp_path, commands: str, script="# c\n\nraz\ndwa\n"):
    (tmp_path / "s.txt").write_text(script, encoding="utf-8")
    log = tmp_path / "say.log"
    out = io.StringIO()
    code = serve(FakeBackend(tmp_path / "s.txt", log), io.StringIO(commands), out)
    return code, [json.loads(x) for x in out.getvalue().splitlines()], log


def test_each_command_gets_its_event(tmp_path):
    cmds = '{"cmd":"listen"}\n{"cmd":"say","text":"cześć"}\n{"cmd":"stop"}\n{"cmd":"quit"}\n'
    code, events, _ = run(tmp_path, cmds)
    assert code == 0
    assert events == [
        {"event": "ready"},
        {"event": "heard", "text": "raz"},
        {"event": "spoken"},
        {"event": "stopped"},
    ]


def test_silence_after_script_exhausted(tmp_path):
    _, events, _ = run(tmp_path, '{"cmd":"listen"}\n' * 3)
    assert [e["event"] for e in events] == ["ready", "heard", "heard", "silence"]


def test_bad_lines_give_error_and_loop_continues(tmp_path):
    cmds = 'nope\n{"cmd":"fly"}\n{"cmd":"say"}\n{"cmd":"listen"}\n'
    _, events, _ = run(tmp_path, cmds)
    assert [e["event"] for e in events] == ["ready", "error", "error", "error", "heard"]


def test_quit_stops_reading(tmp_path):
    _, events, _ = run(tmp_path, '{"cmd":"quit"}\n{"cmd":"listen"}\n')
    assert events == [{"event": "ready"}]


def test_eof_exits_zero(tmp_path):
    code, events, _ = run(tmp_path, "")
    assert (code, events) == (0, [{"event": "ready"}])


def test_say_log_written(tmp_path):
    _, _, log = run(tmp_path, '{"cmd":"say","text":"a"}\n{"cmd":"say","text":"b\\nc"}\n')
    assert log.read_text(encoding="utf-8") == "a\nb c\n"
