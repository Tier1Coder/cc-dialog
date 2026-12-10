import hashlib
import io
import tarfile

import pytest

from cc_dialog import models


def make_archive(path, members):
    with tarfile.open(path, "w:bz2") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))


def register(monkeypatch, tmp_path, members, sha=None):
    archive = tmp_path / "m.tar.bz2"
    make_archive(archive, members)
    sha = sha or hashlib.sha256(archive.read_bytes()).hexdigest()
    monkeypatch.setitem(models.MODELS, "fake", models.Model(archive.as_uri(), sha, "MIT"))
    monkeypatch.setenv("CC_DIALOG_DATA_DIR", str(tmp_path / "data"))
    return archive


def test_data_dir_precedence(monkeypatch, tmp_path):
    monkeypatch.setenv("CC_DIALOG_DATA_DIR", str(tmp_path / "a"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "b"))
    assert models.data_dir() == tmp_path / "a"
    monkeypatch.delenv("CC_DIALOG_DATA_DIR")
    assert models.data_dir() == tmp_path / "b" / "cc-dialog"
    monkeypatch.delenv("XDG_DATA_HOME")
    assert models.data_dir().parts[-3:] == (".local", "share", "cc-dialog")


def test_ensure_extracts_and_caches(monkeypatch, tmp_path):
    archive = register(monkeypatch, tmp_path, {"top/tokens.txt": b"abc"})
    seen = []
    path = models.ensure("fake", lambda done, total: seen.append((done, total)))
    assert (path / "tokens.txt").read_bytes() == b"abc"
    assert (path / ".complete").exists()
    assert seen
    archive.unlink()  # a second download would fail
    assert models.ensure("fake") == path


def test_ensure_sha_mismatch(monkeypatch, tmp_path):
    register(monkeypatch, tmp_path, {"top/a": b"x"}, sha="0" * 64)
    with pytest.raises(ValueError, match="SHA-256"):
        models.ensure("fake")
    assert not (tmp_path / "data" / "models" / "fake").exists()
    assert list((tmp_path / "data" / "models").iterdir()) == []


def test_ensure_rejects_path_traversal(monkeypatch, tmp_path):
    register(monkeypatch, tmp_path, {"top/a": b"x", "../evil": b"y"})
    with pytest.raises(tarfile.TarError):
        models.ensure("fake")
    assert not (tmp_path / "data" / "evil").exists()
    assert not (tmp_path / "data" / "models" / "fake").exists()


def test_ensure_single_onnx(monkeypatch, tmp_path):
    src = tmp_path / "v.onnx"
    src.write_bytes(b"onnx")
    sha = hashlib.sha256(b"onnx").hexdigest()
    monkeypatch.setitem(models.MODELS, "fake", models.Model(src.as_uri(), sha, "MIT"))
    monkeypatch.setenv("CC_DIALOG_DATA_DIR", str(tmp_path / "data"))
    assert (models.ensure("fake") / "v.onnx").read_bytes() == b"onnx"
