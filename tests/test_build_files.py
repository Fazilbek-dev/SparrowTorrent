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


def _iss_lines():
    return (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig").splitlines()


def _section_of(lines, rule):
    return next(l for l in reversed(lines[:lines.index(rule)]) if l.startswith("["))


def test_installer_shows_vorobey_but_keeps_internal_names():
    lines = _iss_lines()
    assert "AppName=Воробей" in lines
    # Обновление с 0.2.1 находит установленную программу по AppId, мьютексу и папке.
    assert "AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}" in lines
    assert "AppMutex=TorrentClientRunning" in lines
    assert "DefaultDirName={autopf}\\TorrentClient" in lines
    assert "OutputBaseFilename=TorrentClient-Setup-{#AppVersion}" in lines
    icons = [l for l in lines if l.startswith('Name: "{auto')]
    assert any(l.startswith('Name: "{autoprograms}\\Воробей"; ') for l in icons)
    assert any(l.startswith('Name: "{autodesktop}\\Воробей"; ') for l in icons)
    assert all('TorrentClient"' not in l.split(";")[0] for l in icons)
    assert any('Description: "Запустить «Воробей»"' in l for l in lines)


def test_installer_removes_old_shortcuts():
    lines = _iss_lines()
    for rule in ('Type: files; Name: "{autoprograms}\\TorrentClient.lnk"',
                 'Type: files; Name: "{autodesktop}\\TorrentClient.lnk"'):
        assert rule in lines
        assert _section_of(lines, rule) == "[InstallDelete]"


def test_build_script_version_info_icons_and_release_title():
    text = (ROOT / "build.ps1").read_text(encoding="utf-8-sig")
    assert "-m tools.version_info" in text
    assert "--version-file build\\version_info.txt" in text
    assert "'torrentclient\\ui\\icon.ico;torrentclient\\ui'" in text
    assert "'torrentclient\\ui\\icons;torrentclient\\ui\\icons'" in text
    assert "icon.svg" not in text
    assert '--title "Воробей $version"' in text
    assert text.index("-m tools.version_info") < text.index("& $pyinstaller")


def test_version_info_render():
    from tools.version_info import render

    text = render("0.3.0")
    assert "filevers=(0, 3, 0, 0)" in text and "prodvers=(0, 3, 0, 0)" in text
    assert "StringStruct('ProductName', 'Воробей')" in text
    assert "StringStruct('FileDescription', 'Воробей')" in text
    assert "StringStruct('InternalName', 'TorrentClient')" in text
    assert "StringStruct('OriginalFilename', 'TorrentClient.exe')" in text
    assert "StringStruct('LegalCopyright', '')" in text
    assert "StringStruct('FileVersion', '0.3.0')" in text


@pytest.mark.parametrize("version", ["0.65536.0", "1.2.3.70000", "-1.0", "1.2.3.4.5", "1..2"])
def test_version_info_rejects_bad_versions(version):
    """Windows хранит каждую часть версии в 16 битах: 0..65535."""
    from tools.version_info import render

    with pytest.raises(ValueError, match="версия"):
        render(version)


def test_version_info_accepts_max_part():
    from tools.version_info import render

    assert "filevers=(65535, 0, 0, 0)" in render("65535")


def test_version_info_file_loads_in_pyinstaller(tmp_path):
    """Файл читается так же, как его читает PyInstaller, и кириллица не портится."""
    from PyInstaller.utils.win32.versioninfo import load_version_info_from_text_file

    from tools.version_info import main

    out = tmp_path / "build" / "version_info.txt"
    main(["1.2"], out)
    info = load_version_info_from_text_file(str(out))
    assert info.ffi.fileVersionMS == (1 << 16) | 2 and info.ffi.fileVersionLS == 0
    assert "Воробей" in str(info)
