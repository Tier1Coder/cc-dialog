import io
import json
import threading
import time

from cc_dialog.audio import Speaker
from cc_dialog.serve import serve


class Pipe(io.StringIO):
    """stdin that blocks like a pipe until closed."""

    def __init__(self):
        super().__init__()
        self.lines: list[str] = []
        self.cv = threading.Condition()
        self.closed_ = False

    def send(self, line: str) -> None:
        with self.cv:
            self.lines.append(line + "\n")
            self.cv.notify()

    def __iter__(self):
        while True:
            with self.cv:
                self.cv.wait_for(lambda: self.lines or self.closed_)
                if not self.lines:
                    return
                line = self.lines.pop(0)
            yield line


def run(commands: list[str], tmp_path, delay=0.0, wait=0.0):
    log = tmp_path / "say.log"
    out = io.StringIO()
    stdin = Pipe()
    speaker = Speaker(None, "pl", fake=True, say_log=log, delay=delay)
    t = threading.Thread(target=serve, args=(speaker, stdin, out))
    t.start()
    for c in commands:
        stdin.send(c)
    time.sleep(wait)
    stdin.closed_ = True
    with stdin.cv:
        stdin.cv.notify()
    t.join(5)
    events = [json.loads(x) for x in out.getvalue().splitlines()]
    return events, log.read_text("utf-8").splitlines() if log.exists() else []


def test_ready_say_spoken_in_order(tmp_path):
    cmds = ['{"cmd":"say","text":"raz"}', '{"cmd":"say","text":"dwa\\nlinie"}']
    events, log = run(cmds, tmp_path, wait=0.2)
    assert events == [{"event": "ready"}, {"event": "spoken"}, {"event": "spoken"}]
    assert log == ["raz", "dwa linie"]


def test_bad_lines_give_error_and_loop_continues(tmp_path):
    cmds = ["nope", '{"cmd":"dance"}', '{"cmd":"say","text":5}', '{"cmd":"say"}', '{"cmd":"stop"}']
    events, _ = run(cmds, tmp_path)
    assert [e["event"] for e in events] == ["ready", "error", "error", "error", "error", "stopped"]


def test_stop_cuts_playing_and_queued_says_then_stopped(tmp_path):
    cmds = ['{"cmd":"say","text":"a"}', '{"cmd":"say","text":"b"}', '{"cmd":"say","text":"c"}']
    cmds += ['{"cmd":"stop"}']
    events, _ = run(cmds, tmp_path, delay=5, wait=0.2)
    cut = {"event": "spoken", "cut": True}
    assert events == [{"event": "ready"}, cut, cut, cut, {"event": "stopped"}]


def test_say_after_stop_plays(tmp_path):
    cmds = ['{"cmd":"say","text":"a"}', '{"cmd":"stop"}', '{"cmd":"say","text":"b"}']
    events, _ = run(cmds, tmp_path, delay=0.3, wait=0.8)
    assert events[1:] == [
        {"event": "spoken", "cut": True},
        {"event": "stopped"},
        {"event": "spoken"},
    ]


def test_queued_says_play_one_after_another(tmp_path):
    cmds = ['{"cmd":"say","text":"a"}', '{"cmd":"say","text":"b"}']
    t0 = time.monotonic()
    events, _ = run(cmds, tmp_path, delay=0.3, wait=0.9)
    assert [e["event"] for e in events] == ["ready", "spoken", "spoken"]
    assert time.monotonic() - t0 >= 0.9


def test_quit_exits_without_reading_on(tmp_path):
    events, log = run(['{"cmd":"quit"}', '{"cmd":"say","text":"x"}'], tmp_path, wait=0.1)
    assert events == [{"event": "ready"}] and log == []


class Recorder:
    def __init__(self):
        self.langs = []

    def say(self, text, emit, lang=None):
        self.langs.append(lang)
        emit({"event": "spoken"})

    def stop(self): ...

    def close(self): ...


def test_say_passes_its_lang_on_and_rejects_others():
    rec = Recorder()
    lines = ['{"cmd":"say","text":"a"}', '{"cmd":"say","text":"b","lang":"en"}']
    lines += ['{"cmd":"say","text":"c","lang":"de"}', '{"cmd":"say","text":"d","lang":5}']
    out = io.StringIO()
    serve(rec, io.StringIO("\n".join(lines) + "\n"), out)
    events = [json.loads(line)["event"] for line in out.getvalue().splitlines()]
    assert rec.langs == [None, "en"]
    assert events == ["ready", "spoken", "spoken", "error", "error"]
