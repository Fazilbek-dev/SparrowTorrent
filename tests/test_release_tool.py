import hashlib

import pytest

from torrentclient import ed25519
from torrentclient.update_check import verify_manifest
from tools.release import changelog_section, keygen, make_manifest

SEED = bytes(range(32))


def test_make_manifest_is_accepted_by_verifier(tmp_path):
    setup = tmp_path / "TorrentClient-Setup-0.2.0.exe"
    setup.write_bytes(b"installer" * 100)
    data = make_manifest(setup, "0.2.0")
    m = verify_manifest(data, ed25519.sign(SEED, data), ed25519.public_key(SEED))
    assert m.sha256 == hashlib.sha256(setup.read_bytes()).hexdigest()
    assert m.size == 900 and m.file == setup.name and m.version == "0.2.0"


def test_keygen_writes_hex_and_refuses_overwrite(tmp_path):
    path = tmp_path / "sub" / "release.key"
    public = keygen(path)
    text = path.read_text()
    assert len(text) == 64 and bytes.fromhex(text)
    assert public == ed25519.public_key(bytes.fromhex(text))
    with pytest.raises(FileExistsError):
        keygen(path)
    assert path.read_text() == text


def test_changelog_section():
    text = "## 0.2.0\n- a\n\n## 0.1.0\n- b\n"
    assert changelog_section(text, "0.2.0") == "- a"
    assert changelog_section(text, "0.1.0") == "- b"
    with pytest.raises(KeyError):
        changelog_section(text, "0.3.0")


def test_notes_out_writes_utf8_cyrillic(tmp_path):
    from tools.release import main

    log = tmp_path / "CHANGELOG.md"
    log.write_text("## 0.2.0\n- Обновление программы\n\n## 0.1.0\n- x\n", encoding="utf-8")
    out = tmp_path / "notes.md"
    assert main(["notes", "--version", "0.2.0", "--changelog", str(log), "--out", str(out)]) == 0
    raw = out.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert raw.decode("utf-8") == "- Обновление программы"


def _setup_exe(tmp_path, version="0.2.0"):
    setup = tmp_path / f"TorrentClient-Setup-{version}.exe"
    setup.write_bytes(b"installer" * 10)
    return setup


def test_manifest_cli_wrong_key_writes_nothing(tmp_path, capsys):
    from tools.release import main

    key = tmp_path / "release.key"
    keygen(key)  # случайный ключ, не совпадает с update_key.PUBLIC_KEY
    out = tmp_path / "dist"
    code = main(["manifest", "--setup", str(_setup_exe(tmp_path)), "--version", "0.2.0",
                 "--out", str(out), "--key", str(key)])
    assert code == 1
    assert "Ключ не тот" in capsys.readouterr().err
    assert not out.exists()


def test_manifest_cli_good_key_files_verify(tmp_path, monkeypatch):
    from tools.release import main

    key = tmp_path / "release.key"
    public = keygen(key)
    monkeypatch.setattr("tools.release.update_key.PUBLIC_KEY", public)
    out = tmp_path / "dist"
    assert main(["manifest", "--setup", str(_setup_exe(tmp_path)), "--version", "0.2.0",
                 "--out", str(out), "--key", str(key)]) == 0
    m = verify_manifest((out / "update.json").read_bytes(),
                        (out / "update.json.sig").read_bytes(), public)
    assert m.version == "0.2.0" and m.file == "TorrentClient-Setup-0.2.0.exe"


def test_manifest_cli_file_name_must_match_version(tmp_path, monkeypatch, capsys):
    from tools.release import main

    key = tmp_path / "release.key"
    monkeypatch.setattr("tools.release.update_key.PUBLIC_KEY", keygen(key))
    out = tmp_path / "dist"
    code = main(["manifest", "--setup", str(_setup_exe(tmp_path, "0.1.0")), "--version", "0.2.0",
                 "--out", str(out), "--key", str(key)])
    assert code == 1
    assert "не соответствует версии" in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.parametrize("content", [None, "не hex", "abcd"])
def test_manifest_cli_missing_or_corrupt_key(tmp_path, capsys, content):
    from tools.release import main

    key = tmp_path / "release.key"
    if content is not None:
        key.write_text(content, encoding="utf-8")
    out = tmp_path / "dist"
    code = main(["manifest", "--setup", str(_setup_exe(tmp_path)), "--version", "0.2.0",
                 "--out", str(out), "--key", str(key)])
    assert code == 1
    assert "Не удалось прочитать ключ" in capsys.readouterr().err
    assert not out.exists()
