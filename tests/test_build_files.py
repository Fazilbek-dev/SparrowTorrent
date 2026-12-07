"""Файлы сборки с русским текстом должны быть в UTF-8 с BOM.

Без BOM Windows PowerShell 5.1 и Inno Setup 6 читают их как ANSI и портят кириллицу.
"""

import re
import tomllib
from pathlib import Path

import pytest

from torrentclient.i18n import LANGUAGES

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
    # Программа берёт список изменений из файла выпуска, а не из API GitHub:
    # release-notes.md (русский, для 0.3.x) и release-notes.<код>.md на всех языках.
    create = next(line for line in text.splitlines() if line.startswith("gh release create"))
    assert "dist\\update.json.sig dist\\release-notes.md " in create
    # PowerShell не раскрывает * для внешних программ: список файлов — через Resolve-Path.
    assert "(Resolve-Path 'dist\\release-notes.*.md' -Relative)" in create
    assert '--title "Sparrow Torrent $version"' in create
    assert "--notes-file dist\\release-body.md" in create
    notes = "tools.release notes --version $version --root . --out-dir dist"
    assert notes in text and text.index(notes) < text.index("gh release create")
    # Лишний файл языка из прошлой сборки не уходит в выпуск: число файлов = число языков.
    count = "$notesCount = @(Resolve-Path 'dist\\release-notes.*.md').Count"
    guard = "if ($notesCount -ne \"$codes\".Trim().Split(' ').Count) { throw "
    assert count in text and guard in text
    assert text.index(notes) < text.index(count) < text.index(guard) < text.index("gh release create")


def test_release_refuses_without_changelog_in_every_language():
    """До сборки: для версии есть раздел в CHANGELOG.md и во всех переводах."""
    text = (ROOT / "build.ps1").read_text(encoding="utf-8-sig")
    check = "tools.release notes --version $relVersion --check"
    assert check in text
    assert text.index(check) < text.index("& $pyinstaller")
    after = text[text.index(check):].splitlines()[1]
    assert after.lstrip().startswith("if ($LASTEXITCODE -ne 0) { throw ")


def test_changelog_has_current_version_section():
    from tools.release import changelog_section
    from torrentclient import __version__

    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## {__version__}" in text
    assert changelog_section(text, __version__)


@pytest.mark.parametrize("code", [c for c in LANGUAGES if c != "ru"])
def test_translated_changelog_has_current_version_section(code):
    """Перевод журнала — docs/changelog/CHANGELOG.<код>.md; без раздела версии выпуск не
    публикуется."""
    from tools.release import changelog_section
    from torrentclient import __version__

    text = (ROOT / "docs" / "changelog" / f"CHANGELOG.{code}.md").read_text(encoding="utf-8")
    assert f"## {__version__}" in text.splitlines()
    assert changelog_section(text, __version__)


def _iss_lines():
    return (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig").splitlines()


def _section_of(lines, rule):
    return next(l for l in reversed(lines[:lines.index(rule)]) if l.startswith("["))


def test_installer_shows_sparrow_torrent_but_keeps_internal_names():
    lines = _iss_lines()
    assert "AppName=Sparrow Torrent" in lines
    # Обновление с 0.2.1 и 0.3.x находит установленную программу по AppId, мьютексу и папке.
    assert "AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}" in lines
    assert "AppMutex=TorrentClientRunning" in lines
    assert "DefaultDirName={autopf}\\TorrentClient" in lines
    assert "OutputBaseFilename=TorrentClient-Setup-{#AppVersion}" in lines
    assert "UninstallDisplayIcon={app}\\TorrentClient.exe" in lines
    icons = [l for l in lines if l.startswith('Name: "{auto')]
    assert any(l.startswith('Name: "{autoprograms}\\Sparrow Torrent"; ') for l in icons)
    assert any(l.startswith('Name: "{autodesktop}\\Sparrow Torrent"; ') for l in icons)
    assert all('TorrentClient"' not in l.split(";")[0] for l in icons)
    assert all("Воробей" not in l for l in icons)


def test_installer_removes_old_shortcuts():
    """Ярлыки 0.2.x («TorrentClient») и 0.3.x («Воробей») убираются, чтобы не было двух."""
    lines = _iss_lines()
    for old in ("TorrentClient", "Воробей"):
        for folder in ("{autoprograms}", "{autodesktop}"):
            rule = f'Type: files; Name: "{folder}\\{old}.lnk"'
            assert rule in lines
            assert _section_of(lines, rule) == "[InstallDelete]"


INSTALLER_LANGUAGES = {
    "english": "compiler:Default.isl",
    "russian": "compiler:Languages\\Russian.isl",
    "spanish": "compiler:Languages\\Spanish.isl",
    "brazilianportuguese": "compiler:Languages\\BrazilianPortuguese.isl",
    "french": "compiler:Languages\\French.isl",
    "german": "compiler:Languages\\German.isl",
    "turkish": "compiler:Languages\\Turkish.isl",
    "ukrainian": "compiler:Languages\\Ukrainian.isl",
    "japanese": "compiler:Languages\\Japanese.isl",
}


def _section(lines, name):
    """Строки секции `[name]` без пустых и комментариев."""
    start = lines.index(f"[{name}]") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("[")), len(lines))
    return [l for l in lines[start:end] if l.strip() and not l.startswith(";")]


def test_installer_languages_follow_windows():
    lines = _iss_lines()
    assert _section(lines, "Languages") == [
        f'Name: "{name}"; MessagesFile: "{path}"' for name, path in INSTALLER_LANGUAGES.items()]
    # Язык — по Windows, без вопроса; для языков без перевода — первый в списке (английский).
    assert "ShowLanguageDialog=no" in lines
    # И при обновлении с 0.3.x (там был только русский) — язык Windows, а не прежний.
    assert "UsePreviousLanguage=no" in lines
    assert _section_of(lines, "UsePreviousLanguage=no") == "[Setup]"


def _custom_messages(lines):
    messages: dict[str, dict[str, str]] = {}
    for line in _section(lines, "CustomMessages"):
        name, _, text = line.partition("=")
        language, _, key = name.partition(".")
        assert key and text.strip(), line
        assert language in INSTALLER_LANGUAGES, line
        assert language not in messages.setdefault(key, {}), f"повтор: {line}"
        messages[key][language] = text
    return messages


def test_installer_custom_messages_in_all_languages():
    messages = _custom_messages(_iss_lines())
    assert set(messages) == {"DesktopIcon", "Associate", "LaunchApp", "RemoveSettings"}
    for key, texts in messages.items():
        assert set(texts) == set(INSTALLER_LANGUAGES), key
    assert messages["LaunchApp"]["russian"] == "Запустить Sparrow Torrent"
    assert all("Sparrow Torrent" in text for text in messages["LaunchApp"].values())
    # Имя программы одно на всех языках; старого имени нигде нет.
    assert not any("Вороб" in text for texts in messages.values() for text in texts.values())


def test_installer_visible_texts_come_from_custom_messages():
    """В [Tasks], [Run] и [Code] нет вписанного текста: только {cm:...} и CustomMessage(...)."""
    text = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    messages = _custom_messages(lines)
    tasks = _section(lines, "Tasks")
    assert any(l.startswith('Name: "desktopicon"; Description: "{cm:DesktopIcon}"') for l in tasks)
    assert any(l.startswith('Name: "associate"; Description: "{cm:Associate}"') for l in tasks)
    run = _section(lines, "Run")
    assert any('Description: "{cm:LaunchApp}"' in l and "postinstall" in l for l in run)
    code = text.split("[Code]")[1]
    assert "MsgBox(CustomMessage('RemoveSettings')" in code
    used = re.findall(r"\{cm:(\w+)\}", text) + re.findall(r"CustomMessage\('(\w+)'\)", text)
    assert set(used) == set(messages)
    for line in tasks + run:
        for match in re.findall(r'Description: "([^"]*)"', line):
            assert match.startswith("{cm:"), line
    code_lines = [l for l in code.splitlines() if not l.lstrip().startswith("//")]
    assert not any(re.search(r"[Ѐ-ӿ]", l) for l in code_lines)


def test_version_info_render():
    from tools.version_info import render

    text = render("0.3.0")
    assert "filevers=(0, 3, 0, 0)" in text and "prodvers=(0, 3, 0, 0)" in text
    assert "StringStruct('ProductName', 'Sparrow Torrent')" in text
    assert "StringStruct('FileDescription', 'Sparrow Torrent')" in text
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
    """Файл читается так же, как его читает PyInstaller, и имя не портится."""
    from PyInstaller.utils.win32.versioninfo import load_version_info_from_text_file

    from tools.version_info import main

    out = tmp_path / "build" / "version_info.txt"
    main(["1.2"], out)
    info = load_version_info_from_text_file(str(out))
    assert info.ffi.fileVersionMS == (1 << 16) | 2 and info.ffi.fileVersionLS == 0
    assert "Sparrow Torrent" in str(info)


def test_frozen_build_bundles_catalogs_and_qt_translations():
    """Словари языков грузятся через importlib — PyInstaller сам их не найдёт; без них
    собранная программа падает на первом t(). Переводы Qt (qtbase_*.qm) — для стандартных
    кнопок и меню полей ввода."""
    text = (ROOT / "build.ps1").read_text(encoding="utf-8-sig")
    # Каждый модуль torrentclient\i18n\*.py — через --hidden-import (список — из папки).
    assert "Get-ChildItem 'torrentclient\\i18n\\*.py'" in text
    assert "ForEach-Object { '--hidden-import'; $_ }" in text
    call = text[text.index("& $pyinstaller"):text.index("torrentclient\\__main__.py")]
    assert "    $hiddenImports `" in call.splitlines()
    # До сборки: для каждого кода из i18n.LANGUAGES есть словарь (пустая папка не проходит).
    guard = "from torrentclient.i18n import LANGUAGES"
    assert guard in text
    assert text.index(guard) < text.index("& $pyinstaller")
    assert "$catalogs -notcontains \"torrentclient.i18n.$code\"" in text
    # --collect-submodules молча даёт пустой список: пакет не установлен в .venv.
    assert "--collect-submodules torrentclient" not in call
    # Проверка после сборки: словари и переводы Qt на месте, иначе сборка — с ошибкой.
    assert "PYZ-00.toc" in text and "foreach ($module in $catalogs)" in text
    assert "PySide6\\translations\\qtbase_ru.qm" in text


def test_pyproject_lists_all_packages():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    packages = data["tool"]["setuptools"]["packages"]
    found = sorted(".".join(p.parent.relative_to(ROOT).parts)
                   for p in (ROOT / "torrentclient").rglob("__init__.py"))
    assert sorted(packages) == found
    assert "torrentclient.i18n" in packages
