import json
import time

import pytest

from tests.integration.test_serve import ask, start

pytestmark = pytest.mark.slow


def test_real_tts_writes_wavs_and_streams(tmp_path):
    out, timings = tmp_path / "out", tmp_path / "t.jsonl"
    p = start("--output-dir", str(out), "--timings", str(timings))
    assert ask(p, {"cmd": "say", "text": "Sure, English it is!"}) == {"event": "spoken"}
    long = "Pierwsze zdanie jest całkiem długie. Drugie zdanie też jest długie. "
    t = time.monotonic()
    assert ask(p, {"cmd": "say", "text": long * 2}) == {"event": "spoken"}
    print(f"4-sentence say: {time.monotonic() - t:.2f}s")
    assert ask(p, {"cmd": "stop"}) == {"event": "stopped"}
    assert p.stdin
    p.stdin.write('{"cmd":"quit"}\n')
    p.stdin.flush()
    assert p.wait(timeout=10) == 0
    assert [f.name for f in sorted(out.glob("*.wav"))] == ["001.wav", "002.wav"]
    assert all(f.stat().st_size > 5000 for f in out.glob("*.wav"))
    lines = [json.loads(x) for x in timings.read_text().splitlines()]
    assert [x["kind"] for x in lines] == ["say", "say"]
    assert 0 < lines[1]["first_audio_s"] < lines[1]["total_s"]
