"""Файлы сборки с русским текстом должны быть в UTF-8 с BOM.

Без BOM Windows PowerShell 5.1 и Inno Setup 6 читают их как ANSI и портят кириллицу.
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("name", ["build.ps1", "installer/TorrentClient.iss"])
def test_build_file_has_utf8_bom(name):
    assert (ROOT / name).read_bytes().startswith(b"\xef\xbb\xbf")


def test_installer_removes_stale_pyinstaller_files():
    lines = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig").splitlines()
    rule = 'Type: filesandordirs; Name: "{app}\\_internal"'
    assert rule in lines
    section = next(l for l in reversed(lines[:lines.index(rule)]) if l.startswith("["))
    assert section == "[InstallDelete]"


def test_uninstall_removes_downloaded_updates():
    lines = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig").splitlines()
    rule = 'Type: filesandordirs; Name: "{localappdata}\\TorrentClient\\update"'
    assert rule in lines
    section = next(l for l in reversed(lines[:lines.index(rule)]) if l.startswith("["))
    assert section == "[UninstallDelete]"


def test_release_checks_repository_is_public():
    text = (ROOT / "build.ps1").read_text(encoding="utf-8-sig")
    assert "gh repo view --json visibility" in text and "'PUBLIC'" in text


def test_installer_update_mode_waits_for_app_and_restarts_it():
    text = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig")
    run = text.split("[Run]")[1].split("[UninstallRun]")[0]
    assert any("Check: IsUpdate" in l and "nowait" in l for l in run.splitlines())
    code = text.split("[Code]")[1]
    assert "function InitializeSetup" in code
    assert "CheckForMutexes('TorrentClientRunning')" in code


def test_release_switch_and_commands_in_build_script():
    text = (ROOT / "build.ps1").read_text(encoding="utf-8-sig")
    assert "param(" in text and "[switch]$Release" in text
    assert "gh release create" in text
    assert "tools.release manifest" in text
    # Программа берёт список изменений из файла выпуска, а не из API GitHub.
    create = next(line for line in text.splitlines() if line.startswith("gh release create"))
    assert "dist\\update.json.sig dist\\release-notes.md " in create


def test_changelog_has_current_version_section():
    from tools.release import changelog_section
    from torrentclient import __version__

    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## {__version__}" in text
    assert changelog_section(text, __version__)
