"""Sidecar loop: JSON Lines commands on stdin, events on stdout (docs/architecture/protocol.md)."""

import json
from pathlib import Path
from typing import IO, Protocol


class Backend(Protocol):
    def listen(self) -> str | None: ...  # heard text, or None for silence

    def say(self, text: str) -> None: ...


class FakeBackend:
    """Plays a script: one utterance per listen, then silence. No models, no audio."""

    def __init__(self, script: Path, say_log: Path | None = None):
        lines = (x.strip() for x in script.read_text(encoding="utf-8").splitlines())
        self.utterances = iter([x for x in lines if x and not x.startswith("#")])
        self.say_log = say_log

    def listen(self) -> str | None:
        return next(self.utterances, None)

    def say(self, text: str) -> None:
        if self.say_log:
            with self.say_log.open("a", encoding="utf-8") as f:
                f.write(text.replace("\n", " ") + "\n")


def handle(backend: Backend, line: str) -> dict | None:
    """Answer one command line with exactly one event; None means quit."""
    try:
        msg = json.loads(line)
        match msg["cmd"]:
            case "quit":
                return None
            case "listen":
                text = backend.listen()
                return {"event": "silence"} if text is None else {"event": "heard", "text": text}
            case "say":
                backend.say(msg["text"])
                return {"event": "spoken"}
            case "stop":
                return {"event": "stopped"}
            case cmd:
                return {"event": "error", "message": f"unknown command: {cmd!r}"}
    except (ValueError, KeyError, TypeError, OSError) as e:
        return {"event": "error", "message": f"{type(e).__name__}: {e}"}


def serve(backend: Backend, stdin: IO[str], stdout: IO[str]) -> int:
    def emit(event: dict) -> None:
        stdout.write(json.dumps(event, ensure_ascii=False) + "\n")
        stdout.flush()

    emit({"event": "ready"})
    for line in stdin:
        if line.strip() and (event := handle(backend, line)) is not None:
            emit(event)
        elif line.strip():
            break
    return 0
