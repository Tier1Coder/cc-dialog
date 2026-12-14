import json
import subprocess
import sys


def start(*args):
    cmd = [sys.executable, "-m", "cc_dialog", "serve", *args]
    p = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8"
    )
    assert p.stdin and p.stdout
    assert json.loads(p.stdout.readline()) == {"event": "ready"}
    return p


def ask(p, msg: dict) -> dict:
    assert p.stdin and p.stdout
    p.stdin.write(json.dumps(msg) + "\n")
    p.stdin.flush()
    return json.loads(p.stdout.readline())


def test_thirty_says_then_quit(tmp_path):
    log = tmp_path / "say.log"
    p = start("--fake", "--say-log", str(log))
    for i in range(30):
        assert ask(p, {"cmd": "say", "text": f"reply {i + 1}"}) == {"event": "spoken"}
    assert ask(p, {"cmd": "stop"}) == {"event": "stopped"}
    assert p.stdin
    p.stdin.write('{"cmd":"quit"}\n')
    p.stdin.flush()
    assert p.wait(timeout=10) == 0
    assert log.read_text(encoding="utf-8").splitlines() == [f"reply {i}" for i in range(1, 31)]
