import hashlib
from pathlib import Path

import pytest

from torrentclient import ed25519
from torrentclient.i18n import LANGUAGES, native_name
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


OTHERS = [c for c in LANGUAGES if c != "ru"]


def _changelogs(root, version="0.4.0", *, without=()):
    """CHANGELOG.md (русский) и docs/changelog/CHANGELOG.<код>.md с разделами двух версий;
    у языков из without раздела version нет."""
    def text(code):
        head = f"## {version}\n\n- {code}: новое\n\n" if code not in without else ""
        return f"# Changelog\n\n{head}## 0.1.0\n\n- {code}: old\n"

    (root / "CHANGELOG.md").write_text(text("ru").replace("ru: новое", "Обновление программы"),
                                       encoding="utf-8")
    folder = root / "docs" / "changelog"
    folder.mkdir(parents=True)
    for code in OTHERS:
        (folder / f"CHANGELOG.{code}.md").write_text(text(code), encoding="utf-8")


def _notes(root, out, *extra):
    from tools.release import main

    return main(["notes", "--version", "0.4.0", "--root", str(root), "--out-dir", str(out),
                 *extra])


def test_release_notes_command_writes_all_languages(tmp_path):
    _changelogs(tmp_path)
    out = tmp_path / "dist"
    assert _notes(tmp_path, out) == 0
    names = sorted(p.name for p in out.iterdir())
    assert names == sorted([f"release-notes.{c}.md" for c in LANGUAGES]
                           + ["release-notes.md", "release-body.md"])
    for path in out.iterdir():
        assert not path.read_bytes().startswith(b"\xef\xbb\xbf"), path.name  # UTF-8 без BOM
    # release-notes.md — русский, его читают уже установленные 0.3.x.
    russian = "- Обновление программы"
    assert (out / "release-notes.md").read_bytes().decode("utf-8") == russian
    assert (out / "release-notes.ru.md").read_bytes().decode("utf-8") == russian
    for code in OTHERS:
        assert (out / f"release-notes.{code}.md").read_text(encoding="utf-8") == f"- {code}: новое"


def test_release_body_english_and_russian_open_others_folded(tmp_path):
    _changelogs(tmp_path)
    out = tmp_path / "dist"
    assert _notes(tmp_path, out) == 0
    body = (out / "release-body.md").read_bytes().decode("utf-8")
    assert body.startswith("## English\n\n- en: новое\n\n## Русский\n\n- Обновление программы\n")
    blocks = body.split("<details>")[1:]
    assert len(blocks) == 9
    for block, code in zip(blocks, [c for c in OTHERS if c != "en"]):
        # Пустые строки вокруг текста: без них GitHub не разбирает Markdown внутри <details>.
        assert block.startswith(f"<summary>{native_name(code)}</summary>\n\n- {code}: новое\n\n")
        assert block.rstrip().endswith("</details>")
    assert "0.1.0" not in body and ": old" not in body


@pytest.mark.parametrize("missing", [("ja",), ("de", "uk"), ("ru",)])
def test_release_refuses_missing_translation(tmp_path, capsys, missing):
    _changelogs(tmp_path, without=missing)
    out = tmp_path / "dist"
    assert _notes(tmp_path, out) == 1
    err = capsys.readouterr().err
    assert "0.4.0" in err
    for code in missing:
        assert code in err
    assert not out.exists()  # ничего не записано


def test_release_refuses_missing_translation_file(tmp_path, capsys):
    _changelogs(tmp_path)
    (tmp_path / "docs" / "changelog" / "CHANGELOG.tr.md").unlink()
    assert _notes(tmp_path, tmp_path / "dist") == 1
    assert "tr" in capsys.readouterr().err


def test_release_refuses_empty_section(tmp_path, capsys):
    _changelogs(tmp_path)
    (tmp_path / "docs" / "changelog" / "CHANGELOG.fr.md").write_text(
        "## 0.4.0\n\n## 0.1.0\n- old\n", encoding="utf-8")
    assert _notes(tmp_path, tmp_path / "dist") == 1
    assert "fr" in capsys.readouterr().err


def test_release_refuses_non_utf8_translation(tmp_path, capsys):
    _changelogs(tmp_path)
    (tmp_path / "docs" / "changelog" / "CHANGELOG.de.md").write_bytes(
        "## 0.4.0\n\n- Größe\n".encode("cp1252"))
    assert _notes(tmp_path, tmp_path / "dist") == 1
    err = capsys.readouterr().err
    assert "de" in err and "CHANGELOG.de.md" in err
    assert not (tmp_path / "dist").exists()


def test_release_notes_check_only_writes_nothing(tmp_path, capsys):
    from tools.release import main

    _changelogs(tmp_path)
    assert main(["notes", "--version", "0.4.0", "--root", str(tmp_path), "--check"]) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["CHANGELOG.md", "docs"]
    other = tmp_path / "other"
    other.mkdir()
    _changelogs(other, without=("zh",))
    assert main(["notes", "--version", "0.4.0", "--root", str(other), "--check"]) == 1
    assert "zh" in capsys.readouterr().err


def test_repository_changelogs_have_every_language():
    """Каждый язык программы, кроме русского, — свой журнал в docs/changelog."""
    root = Path(__file__).resolve().parent.parent
    found = sorted(p.name for p in (root / "docs" / "changelog").glob("CHANGELOG.*.md"))
    assert found == sorted(f"CHANGELOG.{c}.md" for c in OTHERS)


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
