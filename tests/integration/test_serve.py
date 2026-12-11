import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "fixtures" / "dialog-script.txt"


def test_thirty_turn_round_trip(tmp_path):
    log = tmp_path / "say.log"
    cmd = [sys.executable, "-m", "cc_dialog", "serve", "--fake", str(SCRIPT), "--say-log", str(log)]
    p = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8"
    )
    stdin, stdout = p.stdin, p.stdout
    assert stdin and stdout

    def ask(msg: dict) -> dict:
        stdin.write(json.dumps(msg) + "\n")
        stdin.flush()
        return json.loads(stdout.readline())

    assert json.loads(stdout.readline()) == {"event": "ready"}
    heard = []
    for i in range(30):
        event = ask({"cmd": "listen"})
        assert event["event"] == "heard"
        heard.append(event["text"])
        assert ask({"cmd": "say", "text": f"reply {i + 1}"}) == {"event": "spoken"}
    assert heard[0].startswith("Tura 1:")
    assert heard[-1] == "koniec rozmowy"
    assert ask({"cmd": "listen"}) == {"event": "silence"}
    stdin.write('{"cmd":"quit"}\n')
    stdin.flush()
    assert p.wait(timeout=10) == 0
    assert log.read_text(encoding="utf-8").splitlines() == [f"reply {i}" for i in range(1, 31)]
