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
