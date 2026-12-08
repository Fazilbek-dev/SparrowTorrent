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


@pytest.mark.parametrize("folder", ["SparrowTorrent", "TorrentClient"])
@pytest.mark.parametrize("sub", ["update", "theme"])
def test_uninstall_removes_downloaded_updates_and_cache(folder, sub):
    """Скачанные обновления и кэш темы — в новой папке и в прежней (до 0.4.1)."""
    lines = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig").splitlines()
    rule = f'Type: filesandordirs; Name: "{{localappdata}}\\{folder}\\{sub}"'
    assert rule in lines
    section = next(l for l in reversed(lines[:lines.index(rule)]) if l.startswith("["))
    assert section == "[UninstallDelete]"
    assert f'Type: dirifempty; Name: "{{localappdata}}\\{folder}"' in lines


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


@pytest.mark.parametrize("path", ["CHANGELOG.md", *(f"docs/changelog/CHANGELOG.{c}.md"
                                                    for c in LANGUAGES if c != "ru")])
def test_changelog_starts_with_current_version(path):
    """Новый раздел — сверху: первый заголовок версии в каждом журнале — текущая версия."""
    from torrentclient import __version__

    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    assert next(l for l in lines if l.startswith("## ")) == f"## {__version__}"


# Строка языков вверху каждого README — подписи в этом порядке (спецификация, «README»).
README_BAR = {"en": "English", "ru": "Русский", "es": "Español", "pt": "Português",
              "fr": "Français", "de": "Deutsch", "tr": "Türkçe", "uk": "Українська",
              "uz": "O‘zbekcha", "zh": "简体中文", "ja": "日本語"}
MARKDOWN_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def _readme_name(code: str) -> str:
    """`README.md` — английский (GitHub показывает его всем), остальные — `README.<код>.md`."""
    return "README.md" if code == "en" else f"README.{code}.md"


def _readme(code: str) -> str:
    return (ROOT / _readme_name(code)).read_text(encoding="utf-8")


def test_readme_for_every_language():
    assert set(README_BAR) == set(LANGUAGES)
    assert sorted(p.name for p in ROOT.glob("README*.md")) == sorted(map(_readme_name, LANGUAGES))


@pytest.mark.parametrize("code", README_BAR)
def test_readme_starts_with_language_bar(code):
    """Первая строка — все языки; свой — жирным и без ссылки, остальные — ссылки на файлы."""
    bar = _readme(code).splitlines()[0]
    assert bar.split(" · ") == [f"**{name}**" if other == code else f"[{name}]({_readme_name(other)})"
                                for other, name in README_BAR.items()]


@pytest.mark.parametrize("code", README_BAR)
def test_readme_links_lead_to_existing_files(code):
    """Ссылки на файлы репозитория (строка языков, словарь, журналы) ведут на настоящие файлы."""
    targets = [target for _, target in MARKDOWN_LINK.findall(_readme(code))
               if not re.match(r"[a-z]+:", target) and not target.startswith("#")]
    assert len(targets) >= len(LANGUAGES)
    for target in targets:
        assert (ROOT / target.split("#")[0]).is_file(), target


@pytest.mark.parametrize("code", README_BAR)
def test_readme_names_app_and_translation_file(code):
    """Заголовок — новое имя; сказано, что до 0.4.1 файл назывался TorrentClient.exe (а
    установщик называется так и сейчас), и где словарь языка."""
    text = _readme(code)
    assert "`TorrentClient-Setup-" in text
    assert "\n# Sparrow Torrent\n" in text
    assert "`TorrentClient.exe`" in text
    catalog = f"torrentclient/i18n/{code}.py"
    assert f"[{catalog}]({catalog})" in text
    assert f"docs/changelog/CHANGELOG.{code}.md" in text or code == "ru"


def _docs_for_people() -> list[Path]:
    return [*ROOT.glob("README*.md"), ROOT / "CHANGELOG.md", *ROOT.glob("docs/changelog/*.md")]


def test_readmes_and_changelogs_have_no_control_characters():
    """Ни одного управляющего символа (кроме перевода строки и табуляции): в README.fr.md
    однажды вместо « :» после неразрывного пробела оказался U+0001."""
    bad = {}
    for path in _docs_for_people():
        text = path.read_text(encoding="utf-8")
        found = sorted({f"U+{ord(ch):04X}" for ch in text
                        if ord(ch) < 32 and ch not in "\n\r\t"})
        if found:
            bad[path.name] = found
    assert bad == {}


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
    # Имя установщика прежнее: версии 0.2–0.4 принимают только TorrentClient-Setup-<версия>.exe.
    assert "OutputBaseFilename=TorrentClient-Setup-{#AppVersion}" in lines
    assert "UninstallDisplayIcon={app}\\SparrowTorrent.exe" in lines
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
    assert "StringStruct('InternalName', 'SparrowTorrent')" in text
    assert "StringStruct('OriginalFilename', 'SparrowTorrent.exe')" in text
    assert "StringStruct('CompanyName', 'Fazilbek (Fazilbek-dev)')" in text
    assert "StringStruct('LegalCopyright', '© 2026 Fazilbek (Fazilbek-dev)')" in text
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


# --- 0.4.1: SparrowTorrent.exe в папке «Sparrow Torrent», переезд и уборка ---

def _code():
    text = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig")
    return text.split("[Code]")[1]


def _procedure(code, name):
    body = code[code.index(name):]
    return body[:body.index("\nend;\n")]


def test_build_script_uses_new_exe_name():
    text = (ROOT / "build.ps1").read_text(encoding="utf-8-sig")
    assert "--name SparrowTorrent `" in text
    assert "dist\\SparrowTorrent\\SparrowTorrent.exe" in text
    assert "build\\SparrowTorrent\\PYZ-00.toc" in text
    assert "dist\\SparrowTorrent\\_internal\\PySide6\\translations\\qtbase_ru.qm" in text
    # Прежнее имя осталось только у установщика (dist\TorrentClient-Setup-<версия>.exe).
    assert "dist\\TorrentClient\\" not in text and "build\\TorrentClient\\" not in text
    assert "--name TorrentClient" not in text


def test_installer_uses_new_exe_everywhere():
    lines = _iss_lines()
    assert ('Source: "..\\dist\\SparrowTorrent\\*"; DestDir: "{app}"; '
            'Flags: recursesubdirs ignoreversion') in lines
    for section in ("Icons", "Run", "UninstallRun"):
        body = _section(lines, section)
        assert body and all("{app}\\SparrowTorrent.exe" in l for l in body), section
    # Прежнее имя — только в правиле удаления старого файла.
    old = [l for l in lines if "{app}\\TorrentClient.exe" in l and not l.lstrip().startswith(";")]
    assert old == ['Type: files; Name: "{app}\\TorrentClient.exe"']


def test_installer_default_folder_and_move_from_old_folder():
    lines = _iss_lines()
    assert "DefaultDirName={code:GetInstallDir}" in lines
    assert "UsePreviousAppDir=no" in lines
    code = _code()
    prev = _procedure(code, "function PreviousAppDir: String;")
    assert "'Inno Setup: App Path'" in prev
    assert "{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}_is1" in prev
    # Прежняя папка читается всегда (и при /DIR=), до выбора папки и уборки.
    assert "PrevDir := PreviousAppDir;" in _procedure(code, "function InitializeSetup: Boolean;")
    get_dir = _procedure(code, "function GetInstallDir(Param: String): String;")
    assert "CompareText(ExtractFileName(PrevDir), 'TorrentClient') = 0" in get_dir
    assert "ExtractFilePath(PrevDir) + 'Sparrow Torrent'" in get_dir
    assert "ExpandConstant('{autopf}\\Sparrow Torrent')" in get_dir


def test_installer_removes_old_exe_in_custom_folder():
    lines = _iss_lines()
    rule = 'Type: files; Name: "{app}\\TorrentClient.exe"'
    assert rule in lines and _section_of(lines, rule) == "[InstallDelete]"


def test_installer_cleans_only_program_files_from_old_folder():
    code = _code()
    cleanup = _procedure(code, "procedure RemoveOldProgram;")
    deleted = re.findall(r"DeleteFile\(PrevDir \+ '\\([^']+)'\)", cleanup)
    assert sorted(deleted) == ["TorrentClient.exe", "unins000.dat", "unins000.exe"]
    assert re.findall(r"DelTree\(PrevDir \+ '\\([^']+)'", cleanup) == ["_internal"]
    assert "RemoveDir(PrevDir)" in cleanup
    assert "DelTree(PrevDir," not in cleanup
    assert "CompareText(PrevDir, ExpandConstant('{app}')) <> 0" in cleanup
    # Та же папка под другим путём (junction, subst): там уже новая программа — не трогать.
    assert "FileExists(PrevDir + '\\SparrowTorrent.exe')" in cleanup
    step = _procedure(code, "procedure CurStepChanged(CurStep: TSetupStep);")
    assert "CurStep = ssPostInstall" in step and "RemoveOldProgram;" in step


def test_installer_repoints_old_shortcuts():
    """Закреп на панели задач и ярлыки пользователя в «Автозагрузке» и на рабочем столе,
    ведущие на прежний TorrentClient.exe, переводятся на новый файл."""
    code = _code()
    one = _procedure(code, "procedure RepointShortcutsIn(Dir, OldExe, NewExe: String);")
    assert "CreateOleObject('WScript.Shell')" in one
    assert "CompareText(Link.TargetPath, OldExe) = 0" in one
    assert ".Save" in one
    assert "except" in one  # ошибка не мешает установке
    every = _procedure(code, "procedure RepointShortcuts;")
    assert "User Pinned\\TaskBar" in every
    assert "{userstartup}" in every and "{userdesktop}" in every
    step = _procedure(code, "procedure CurStepChanged(CurStep: TSetupStep);")
    assert "RepointShortcuts;" in step


def test_installer_removes_old_downloaded_updates_after_install():
    step = _procedure(_code(), "procedure CurStepChanged(CurStep: TSetupStep);")
    assert "DelTree(ExpandConstant('{localappdata}\\TorrentClient\\update'), True, True, True)" in step
    assert "DelTree(ExpandConstant('{localappdata}\\TorrentClient\\theme'), True, True, True)" in step
    assert "RemoveDir(ExpandConstant('{localappdata}\\TorrentClient'))" in step


def test_uninstall_asks_and_removes_both_data_folders():
    step = _procedure(_code(), "procedure CurUninstallStepChanged")
    assert "DelTree(ExpandConstant('{userappdata}\\SparrowTorrent'), True, True, True)" in step
    assert "DelTree(ExpandConstant('{userappdata}\\TorrentClient'), True, True, True)" in step


def test_installer_publisher():
    lines = (ROOT / "installer" / "TorrentClient.iss").read_text(encoding="utf-8-sig").splitlines()
    assert "AppPublisher=Fazilbek (Fazilbek-dev)" in lines
    assert "AppPublisherURL=https://github.com/Fazilbek-dev/SparrowTorrent" in lines


@pytest.mark.parametrize("code", LANGUAGES)
def test_readme_names_author(code):
    name = "README.md" if code == "en" else f"README.{code}.md"
    assert "Fazilbek (Fazilbek-dev)" in (ROOT / name).read_text(encoding="utf-8")
