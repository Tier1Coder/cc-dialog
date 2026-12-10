"""Download, verify and cache speech models."""

import hashlib
import os
import shutil
import tarfile
import tempfile
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Model:
    url: str
    sha256: str
    licence: str


_BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download"
MODELS: dict[str, Model] = {
    "parakeet": Model(
        f"{_BASE}/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2",
        "1495e91b59d7fc53ddca91f3431758ec99f8fa253fdb0e1e851be0f72b14b0f9",
        "CC-BY-4.0",
    ),
    "whisper": Model(
        f"{_BASE}/asr-models/sherpa-onnx-whisper-turbo.tar.bz2",
        "b11acbbcd660b44a8e0df33724feb5aaa709cf65668f2823d59f656312544f22",
        "MIT",
    ),
    "vad": Model(
        f"{_BASE}/asr-models/silero_vad.onnx",
        "9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6",
        "MIT",
    ),
    "supertonic": Model(
        f"{_BASE}/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2",
        "82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427",
        "OpenRAIL-M",
    ),
}


def data_dir() -> Path:
    if path := os.environ.get("CC_DIALOG_DATA_DIR"):
        return Path(path)
    if xdg := os.environ.get("XDG_DATA_HOME"):
        return Path(xdg) / "cc-dialog"
    return Path.home() / ".local" / "share" / "cc-dialog"


def _download(url: str, dest: Path, progress: Callable[[int, int], None] | None) -> str:
    """Stream url to dest and return its SHA-256."""
    digest = hashlib.sha256()
    with urllib.request.urlopen(url) as response, dest.open("wb") as out:
        total = int(response.headers.get("Content-Length") or 0)
        done = 0
        while chunk := response.read(1 << 20):
            out.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            if progress:
                progress(done, total)
    return digest.hexdigest()


def _extract(archive: Path, dest: Path) -> None:
    """Extract a .tar.bz2 into dest, dropping a single top-level folder."""
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        with tarfile.open(archive, "r:bz2") as tar:
            tar.extractall(tmp, filter="data")
        items = list(Path(tmp).iterdir())
        root = items[0] if len(items) == 1 and items[0].is_dir() else Path(tmp)
        shutil.move(root, dest)


def ensure(name: str, progress: Callable[[int, int], None] | None = None) -> Path:
    """Return the model directory, downloading it first if needed."""
    model = MODELS[name]
    target = data_dir() / "models" / name
    marker = target / ".complete"
    if marker.exists():
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(target, ignore_errors=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        file = Path(tmp) / Path(model.url).name
        if _download(model.url, file, progress) != model.sha256:
            raise ValueError(f"SHA-256 mismatch for {name}")
        if file.name.endswith(".tar.bz2"):
            _extract(file, target)
        else:
            target.mkdir()
            shutil.copy(file, target / file.name)
    marker.touch()
    return target
