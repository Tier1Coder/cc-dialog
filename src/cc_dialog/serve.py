"""Sidecar loop: JSON Lines commands on stdin, events on stdout."""

import json
import signal
import threading
from collections.abc import Callable
from typing import IO, Protocol


class Backend(Protocol):
    def say(
        self, text: str, emit: Callable[[dict], None], lang: str | None = None
    ) -> None: ...  # queue; emit the answer

    def stop(self) -> None: ...  # cut playback, drop the queue, emit a cut answer for each say

    def close(self) -> None: ...  # kill every child process


def serve(backend: Backend, stdin: IO[str], stdout: IO[str]) -> int:
    """Read commands; says are answered later by the backend, in order, through emit."""
    lock = threading.Lock()

    def emit(event: dict) -> None:
        with lock:
            stdout.write(json.dumps(event, ensure_ascii=False) + "\n")
            stdout.flush()

    def on_term(*_) -> None:
        raise SystemExit(0)

    if threading.current_thread() is threading.main_thread():
        signal.signal(signal.SIGTERM, on_term)
    emit({"event": "ready"})
    try:
        for line in stdin:
            if not line.strip():
                continue
            try:
                msg = json.loads(line)
                match msg["cmd"]:
                    case "quit":
                        break
                    case "say" if isinstance(msg["text"], str) and msg.get("lang") in (
                        None,
                        "pl",
                        "en",
                    ):
                        backend.say(msg["text"], emit, msg.get("lang"))
                    case "say":
                        emit(
                            {
                                "event": "error",
                                "message": "say: text must be a string, lang pl or en",
                            }
                        )
                    case "stop":
                        backend.stop()
                        emit({"event": "stopped"})
                    case cmd:
                        emit({"event": "error", "message": f"unknown command: {cmd!r}"})
            except (ValueError, KeyError, TypeError, OSError) as e:
                emit({"event": "error", "message": f"{type(e).__name__}: {e}"})
    finally:
        backend.close()
    return 0
