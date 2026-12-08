# Sparrow Torrent 0.4.1 (новое имя файла, папки и папки данных): план реализации

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Цель:** имена в системе меняются:
- программа — `SparrowTorrent.exe`;
- папка установки — `…\Sparrow Torrent`;
- данные — `%APPDATA%\SparrowTorrent`.

Данные от старых версий переносятся сами. Обновление кнопкой из 0.2–0.4 работает. Ассоциации и
закреп на панели задач не ломаются.

**Архитектура:**
- Папка данных выбирается одной функцией в `storage.py`. Переносит её только основная копия
  программы.
- Ассоциации чинит сама программа при запуске.
- Переезд папки установки и уборку старой делает установщик (`[Code]` Inno Setup).

**Технологии:** Python 3.13, PySide6, libtorrent, Inno Setup 6, PyInstaller, pytest.

**Спецификация:** `docs/superpowers/specs/2026-12-08-sparrow-exe-rename-design.md`.

## Общие ограничения

- Не меняются:
  - имя установщика `TorrentClient-Setup-<версия>.exe` и `update_check._FILE_RE`;
  - `AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}`;
  - мьютекс `TorrentClientRunning`, имя канала;
  - ProgID `TorrentClient.torrent`, `User-Agent: TorrentClient-updater`.
- Новые имена:
  - `DATA_DIR_NAME = "SparrowTorrent"` (данные и обновления);
  - `LEGACY_DATA_DIR_NAME = "TorrentClient"`;
  - файл `SparrowTorrent.exe`;
  - папка установки по умолчанию `{autopf}\Sparrow Torrent`.
- Тесты не трогают настоящие `%APPDATA%`, `%LOCALAPPDATA%`, реестр `HKCU\Software\Classes` и
  Корзину. Qt-тесты — offscreen.
- `build.ps1` и `installer/TorrentClient.iss` — UTF-8 с BOM. Файл установщика можно оставить с
  прежним именем `TorrentClient.iss`.
- Коммиты — на английском, в конце `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  `git push` и `build.ps1 -Release` — только после «да» владельца.

## Что проверить особо

1. **Перенос, когда старая папка занята.** Работа идёт из старой папки, ничего не теряется,
   перенос — при следующем запуске. Тест — задача 1.
2. **Вторая копия во время работы основной.** Ничего не переносит и не пишет. Тест — задача 1.
3. **Ассоциация указывает на чужую программу.** Не трогается. Тест — задача 2.
4. **Пользователь сам выбрал папку с другим именем** (например, `D:\Apps\Torrent`). Программа
   остаётся там, меняется только имя файла, старый `TorrentClient.exe` удаляется. Тест — задача 3
   (проверка текста `[Code]`) и ручная проверка установщиком в задаче 4.
5. **Уборка старой папки, где лежит чужой файл.** Папка остаётся, удалены только файлы
   программы. Ручная проверка в задаче 4.

---

### Task 1: папка данных и её перенос

**Файлы:** `torrentclient/__init__.py`, `torrentclient/storage.py`, `torrentclient/__main__.py`,
`torrentclient/updater.py` (`update_dir`), тесты `tests/test_storage.py`,
`tests/test_updater.py`, `tests/test_language_switch.py` (путь к настройкам).

**Интерфейсы:**
- `torrentclient/__init__.py`: `DATA_DIR_NAME = "SparrowTorrent"`,
  `LEGACY_DATA_DIR_NAME = "TorrentClient"`. `INTERNAL_NAME` остаётся для `setApplicationName`,
  мьютекса и прочего.
- `storage.data_root(appdata: Path, migrate: bool) -> Path`:
  - новая папка есть → новая (старая не трогается, предупреждение в журнал);
  - есть только старая и `migrate` → `os.rename` в новую; не вышло (`OSError`) → старая, запись в
    журнал;
  - есть только старая и не `migrate` → старая;
  - нет ни одной → новая.
- `storage.default_root(migrate: bool = False) -> Path` = `data_root(Path(%APPDATA%), migrate)`.
- `__main__`:
  - `read_settings()` и служебные команды берут `default_root()` (без переноса);
  - основная копия вызывает `default_root(migrate=True)` перед `Storage(...)` и до
    `setup_logging`;
  - если перенос не удался, после `setup_logging` в журнал записывается причина (функция
    возвращает признак или хранит последнюю ошибку — на выбор исполнителя).
- `updater.update_dir()` → `%LOCALAPPDATA%\SparrowTorrent\update`.

- [ ] Тесты, в `tmp_path` вместо `%APPDATA%`:
  - только старая + `migrate=True` → переименована; `settings.json`, `resume\x.resume`,
    `meta.json` на месте; старой нет;
  - только старая + `migrate=False` → возвращена старая, ничего не переименовано;
  - обе → новая, старая цела;
  - ни одной → новая (не создаётся до `Storage`);
  - `os.rename` подменён и бросает `PermissionError` → возвращена старая, данные целы;
  - `update_dir` заканчивается на `("SparrowTorrent", "update")`;
  - `test_default_root_*` переписаны под новое имя.
- [ ] Реализация. Прогон затронутых тестов, затем всего набора. Коммит
  `feat: data folder moves to %APPDATA%\SparrowTorrent`.

### Task 2: программа сама чинит свою ассоциацию

**Файлы:** `torrentclient/winshell.py`, `torrentclient/__main__.py`, `tests/test_winshell.py`,
`tests/test_single_instance.py` или новый тест для `__main__`.

**Интерфейсы:**
- `winshell.registered_command(classes_key: str = r"Software\Classes") -> str | None` — команда
  нашего ProgID или `None`.
- `winshell.command_exe(command: str) -> str | None` — путь к exe из `"C:\…\x.exe" "%1"`.
- `winshell.repair_associations(exe_command: str, classes_key=…) -> bool`.
  - Перерегистрирует (`register_associations`) только если наш ProgID зарегистрирован, его exe
    не существует или называется `TorrentClient.exe` (без учёта регистра), и он не равен
    `exe_command`.
  - Возвращает, была ли перерегистрация.
  - Чужие ключи (`.torrent` по умолчанию на другую программу) не трогает: так уже устроен
    `register_associations`.
- `__main__`: в основной копии, только когда `getattr(sys, "frozen", False)`, вызывается
  `repair_associations(launch_command())`. Ошибки `OSError` — в журнал, программа работает дальше.

- [ ] Тесты (ключ `Software\TorrentClientTest`, как в `tests/test_winshell.py`):
  - ProgID указывает на несуществующий `…\TorrentClient.exe` → перерегистрирован на новую
    команду;
  - указывает на существующий другой путь, не `TorrentClient.exe` → не трогается;
  - ProgID не зарегистрирован → ничего не создаётся;
  - уже наша команда → `False`, без записи.
- [ ] Реализация. Тесты. Коммит `feat: repair own file associations after the exe rename`.

### Task 3: имя файла, папка установки, переезд и уборка в установщике

**Файлы:** `build.ps1`, `installer/TorrentClient.iss`, `tests/test_build_files.py`,
`tools/release.py` (если ссылается на `dist\TorrentClient`).

**Решения:**
- `build.ps1`:
  - PyInstaller `--name SparrowTorrent`;
  - все пути `dist\TorrentClient\…` и `build\TorrentClient\…` → `SparrowTorrent`;
  - проверки словарей и `qtbase_ru.qm` — по новому пути.
- Установщик:
  - `DefaultDirName={code:GetInstallDir}`, `UsePreviousAppDir=no`;
  - `UninstallDisplayIcon={app}\SparrowTorrent.exe`;
  - `[Files] Source: "..\dist\SparrowTorrent\*"`;
  - в `[Icons]`, `[Run]` (регистрация, запуск, `/UPDATE`) и `[UninstallRun]` — `SparrowTorrent.exe`;
  - в `[InstallDelete]` добавить `Type: files; Name: "{app}\TorrentClient.exe"` (случай
    «папка с другим именем»).
- `[Code]`:
  - `GetInstallDir(Param: String): String`. Прежний путь берётся из
    `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\{AppId}_is1`, значение
    `Inno Setup: App Path`.
    - Последняя часть пути равна `TorrentClient` (без учёта регистра) →
      `ExtractFilePath(prev) + 'Sparrow Torrent'`.
    - Иначе, если путь есть, → он сам.
    - Иначе → `ExpandConstant('{autopf}\Sparrow Torrent')`.
    - Прежний путь запоминается в глобальной переменной.
  - `CurStepChanged(ssPostInstall)`: если прежняя папка не равна `{app}` и существует,
    удаляются только:
    - `TorrentClient.exe`;
    - `_internal` (`DelTree`);
    - `unins000.exe`, `unins000.dat`.

    Затем `RemoveDir` старой папки: убирается, только если пуста.
  - Закреп на панели задач: перебор `*.lnk` в
    `{userappdata}\Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar`, через
    `CreateOleObject('WScript.Shell').CreateShortcut(...)`. У ярлыков, чья `TargetPath` (без
    учёта регистра) — старый `…\TorrentClient.exe`, ставятся `TargetPath`, `WorkingDirectory` и
    `IconLocation` нового файла и вызывается `Save`. Всё в `try … except end`: ошибка не мешает
    установке.
- `[UninstallDelete]`: `{localappdata}\SparrowTorrent\update` и прежняя
  `{localappdata}\TorrentClient\update`.
- `CurUninstallStepChanged`: при «Да» — `DelTree` обеих папок `{userappdata}\SparrowTorrent` и
  `{userappdata}\TorrentClient`.
- [ ] Тесты в `test_build_files.py`:
  - `--name SparrowTorrent`, нет `dist\TorrentClient`;
  - `AppId`, `AppMutex`, `OutputBaseFilename=TorrentClient-Setup-{#AppVersion}` прежние;
  - `UsePreviousAppDir=no` и `{code:GetInstallDir}`;
  - `[Code]` содержит `Inno Setup: App Path`, сравнение с `TorrentClient` и `'Sparrow Torrent'`;
  - уборка удаляет ровно `TorrentClient.exe`, `_internal`, `unins000.exe`, `unins000.dat` и
    вызывает `RemoveDir`, а не `DelTree`, для самой папки;
  - закреп: `User Pinned\TaskBar` и `TargetPath`;
  - удаление программы — обе папки данных и обе папки обновлений;
  - BOM.
- [ ] Реализация. `powershell -File build.ps1` (без `-Release`): сборка, установщик собран,
  `dist\SparrowTorrent\SparrowTorrent.exe` есть, свойства «Sparrow Torrent». Коммит
  `feat: SparrowTorrent.exe in a «Sparrow Torrent» folder, installer moves and cleans up`.

### Task 4: проверка установщика на деле, версия 0.4.1, тексты

**Что сделать:**
- Проверить установщик на этой машине (это не публикация).
  1. Поставить **0.4.0** из выпуска GitHub в тестовую папку `…\TorrentClient` через
     `/VERYSILENT /DIR=<папка>`. Эту установку и её ассоциации после проверки удалить. Если не
     хочется трогать установленную у владельца — **спросить владельца**, прежде чем ставить.
  2. Поставить новый установщик с `/VERYSILENT /UPDATE`.
  3. Проверить:
     - новая папка `…\Sparrow Torrent`;
     - старой нет;
     - чужой файл в старой папке сохранён;
     - запись в «Приложениях» одна;
     - ярлыки ведут на новый exe.

  Если такую проверку на машине владельца делать нельзя, остановиться и спросить.
- `__version__ = "0.4.1"`.
- `## 0.4.1` в `CHANGELOG.md` и всех `docs/changelog/CHANGELOG.<код>.md`:
  - новое имя файла, папки и папки данных, данные переносятся сами;
  - адрес на GitHub;
  - шестерёнка;
  - «Windows может один раз спросить разрешение брандмауэра для SparrowTorrent.exe».
- README на 11 языках: пути `%LOCALAPPDATA%\Programs\Sparrow Torrent`, `SparrowTorrent.exe`,
  `%APPDATA%\SparrowTorrent`, `dist\SparrowTorrent`. Пометка «до 0.4.1 файлы назывались
  TorrentClient». Установщик по-прежнему `TorrentClient-Setup-<версия>.exe` — с объяснением
  почему.
- [ ] Полный набор зелёный, коммит `docs: Sparrow Torrent 0.4.1`.

### Task 5: итоговая проверка и выпуск

- [ ] Независимый рецензент (самая сильная модель) проверяет всю ветку `master..HEAD` по
  спецификации. Найденное исправить, затем короткая повторная проверка.
- [ ] Владелец говорит «да» → слить в `master`, `git push`, `'y' | powershell -File build.ps1 -Release`.
- [ ] Проверить выпуск: `check_for_update("0.4.0")` находит 0.4.1 по старому адресу
  (перенаправление). Владелец обновляется сам по пунктам проверки из спецификации.
