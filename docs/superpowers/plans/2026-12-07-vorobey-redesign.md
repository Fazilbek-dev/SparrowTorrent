# «Воробей» (редизайн 0.3.0): план реализации

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Цель:** программа выглядит как в макете (тёмные карточки, темы, акцент), говорит понятными
словами, показывает скорость в МБ/с и Мбит/с, а время с секундами. У торрентов и файлов есть
приоритеты, папку под торрент можно включить или выключить. Видимое название — «Воробей», значок
новый. Версия 0.3.0 ставится поверх 0.2.1 кнопкой «Обновить».

**Архитектура:**
- Движок (`engine.py`) получает приоритеты файлов (7/4/1/0), приоритет торрента через порядок
  очереди libtorrent, режим «отдельная папка» через переименование файлов, перенос торрента в
  другую папку и вид ошибки.
- Каждому торренту нужны сведения, которых нет в данных возобновления libtorrent: приоритет и
  выбор «отдельная папка» для magnet-ссылок. Они лежат в `meta.json` (`Storage`).
- Интерфейс строится на Qt Widgets, QSS и своих делегатах:
  - `ui/theme.py` — палитры, QSS, цвет акцента, размер текста, системная тема, тёмный заголовок
    окна;
  - `ui/icons.py` и `ui/icons/*.svg` — линейные значки, перекрашиваемые под тему;
  - `ui/wording.py` — все тексты состояний;
  - `ui/torrent_list.py` — модель, прокси (фильтр, поиск, сортировка), делегат карточки, вид
    списка;
  - `ui/sidebar.py` — фильтры и «Скорость сейчас».
- Главное окно, панель подробностей, окно добавления и настройки собираются заново на этих
  частях.
- Внутренние имена не меняются, поэтому обновление с 0.2.1 работает как раньше.

**Технологии:** Python 3.13, libtorrent 2.1.3, PySide6 6.12.1 (QtWidgets, QtSvg), pytest 9.2,
pytest-qt 4.5, PyInstaller, Inno Setup 6.

**Спецификация:** `docs/superpowers/specs/2026-12-07-vorobey-redesign-design.md`. Макет —
`docs/superpowers/specs/assets/vorobey/mockup.html` (открывается в браузере, переключатель тем
сверху). Исходник значка — `docs/superpowers/specs/assets/vorobey/icon-source.png`.
Исполнитель читает спецификацию целиком. Где план и спецификация расходятся, права
спецификация.

## Общие ограничения

- Все ограничения из `docs/superpowers/plans/2026-12-06-torrent-client.md` и
  `docs/superpowers/plans/2026-12-06-updates.md` («Общие ограничения») остаются в силе. Сеть —
  только BitTorrent и обновления с GitHub (`torrentclient/updater.py`).
- Зависимости программы — только `libtorrent==2.1.3` и `PySide6==6.12.1`. Новых пакетов нет ни в
  `requirements.txt`, ни в `requirements-dev.txt` (значок готовится средствами Qt).
- **Внутренние имена не меняются:**
  - пакет `torrentclient`, `TorrentClient.exe`, `TorrentClient-Setup-<версия>.exe`;
  - `AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}`;
  - папки `%APPDATA%\TorrentClient`, `%LOCALAPPDATA%\TorrentClient`,
    `{autopf}\TorrentClient`;
  - мьютекс `TorrentClientRunning`, имя канала `TorrentClient-<пользователь>`, ProgID
    `TorrentClient.torrent`, `User-Agent: TorrentClient-updater`, репозиторий
    `Fazilbek-dev/TorrentClient`.
- Видимое имя программы — константа `APP_NAME = "Воробей"` в `torrentclient/__init__.py`.
  Внутреннее — `INTERNAL_NAME = "TorrentClient"` там же.
- Тексты интерфейса — только по-русски, по «Словарю» спецификации. На главном экране (карточки,
  фильтры, строка состояния, меню торрента) нет слов: «сид», «пир», «DHT», «хеш», «рейтинг»,
  «трекер» (без учёта регистра).
- Числа:
  - десятичная запятая, неразрывный пробел `\u00a0` перед единицей;
  - Мбит/с = байты/с × 8 / 1 000 000;
  - время: «8 с», «10 мин 23 с», «2 ч 41 мин 05 с», «3 дн 4 ч».
- Приоритет торрента: «Высокий» занимает место сразу; самый низкий из качающихся уходит
  «В очереди» с текстом «Продолжит после „<имя>“». Торренты на паузе не трогаются. Скорость не
  обещается.
- Приоритеты файлов: Высокий 7, Обычный 4, Низкий 1, Не скачивать 0.
- Палитры — из `mockup.html`:
  - тёмная: `--bg #101416`, `--surface #171d20`, `--surface-2 #1d2528`, `--surface-3 #253034`,
    `--line #354146`, `--text #f3f7f6`, `--muted #9eacae`, `--faint #738084`,
    `--accent #2fb8b0`, `--accent-2 #83e5dc`, `--good #53c98b`, `--warn #e5b75a`,
    `--bad #ed777d`, `--queue #88a7c5`;
  - светлая: `#eef2f3`, `#ffffff`, `#f6f8f8`, `#e9eff0`, `#d5dfe1`, `#172126`, `#617075`,
    `#89979b`, `#168e88`, `#08716c`, `#238553`, `#a56e09`, `#bb3e4b`, `#55799c` в том же порядке.
- Радиусы 6–10 px, сетка 4/8 px, шрифт «Segoe UI Variable» (запасной «Segoe UI»). Анимаций нет,
  кроме смены цвета при наведении.
- Тесты не трогают настоящий реестр (`HKCU\Software\Classes`), настоящую Корзину и системную
  тему Windows. Тема в тестах задаётся через `QStyleHints.setColorScheme` и после теста
  сбрасывается `unsetColorScheme()`.
- Файлы сборки с кириллицей (`build.ps1`, `installer/TorrentClient.iss`) остаются в UTF-8 с BOM.
- Коммиты — на английском, в конце строка `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  Git-автор — `Fazilbek <85323664+Fazilbek-dev@users.noreply.github.com>`.
- `git push`, `build.ps1 -Release` и `gh release create` — только после явного «да» владельца в
  чате.

## Что проверить особо

1. **Данные от 0.2.1.** В `settings.json` нет новых ключей, `meta.json` нет, в `.resume` нет
   переименований. Программа запускается, все торренты «Обычный», файлы лежат там же, тема
   тёмная. Тесты — в задачах 2 и 5.
2. **«Отдельная папка» выключена, в папке загрузки лежат чужие файлы.** Удаление торрента вместе
   с файлами уносит в Корзину только файлы торрента, папку загрузки — никогда. Пути верхнего
   уровня из `Engine.remove()` не содержат саму папку сохранения. Тест — в задаче 4.
3. **Одиночный файл с точками в имени или без расширения при включённой папке.** Файл
   «Movie.2001.mkv» ложится в `Movie.2001\Movie.2001.mkv`, файл «README» — в `README\README`.
   Тест — в задаче 4.
4. **Magnet-ссылка, программа закрыта до получения сведений.** После перезапуска и прихода
   сведений выбор «отдельная папка» всё равно применяется (он хранится в `meta.json`), и только
   один раз. Тест — в задаче 4.
5. **Приоритет при свободных местах и при торрентах на паузе.** «Высокий» при свободном месте
   никого не вытесняет, торрент на паузе не запускается и не уходит в очередь, «Скачивать первым»
   на торренте на паузе только меняет порядок. Тесты — в задаче 5.

---

### Task 1 (Задача 1): числа по-русски

**Файлы:**
- Изменить: `torrentclient/ui/formatting.py`
- Тесты: `tests/test_formatting.py`, переписать целиком

**Интерфейсы:**
- Создаёт или меняет (все строки с `\u00a0` перед единицей):
  - `format_size(n: int) -> str`. Меньше 1024 — целые байты. Дальше двоичные единицы Б, КБ, МБ,
    ГБ, ТБ, ПБ: значение меньше 100 — один знак после запятой, от 100 — целое.
  - `format_speed(bps: int) -> str` — `format_size(bps) + "/с"`; при `bps <= 0` — `""`.
  - `format_bits(bps: int) -> str` — «≈ 32 Мбит/с». Мбит = bps × 8 / 1 000 000; меньше 10 —
    один знак после запятой, от 10 — целое; при `bps <= 0` — `""`.
  - `format_eta(seconds: int | None) -> str` — правила ниже в тесте; `None` → «—».
  - `format_ratio(r: float) -> str` — «0,12×» (два знака).
  - `format_percent(progress: float) -> str` — «63 %», округление вниз (99,6 % — «99 %»).
  - `plural` без изменений.
- Вызовы в `details.py`, `main_window.py`, `tray.py`, `torrent_model.py` правятся под
  `format_speed(0) == ""`. Там, где пустота выглядит странно, показывается «—».

- [ ] **Шаг 1: написать падающие тесты**

```python
N = "\u00a0"

def test_format_size():
    assert format_size(0) == f"0{N}Б"
    assert format_size(1023) == f"1023{N}Б"
    assert format_size(1536) == f"1,5{N}КБ"
    assert format_size(375_390_208) == f"358{N}МБ"
    assert format_size(6_120_328_396) == f"5,7{N}ГБ"
    assert format_size(442_381_631_488) == f"412{N}ГБ"

def test_format_speed_and_bits():
    assert format_speed(0) == "" and format_bits(0) == ""
    assert format_speed(4_194_304) == f"4,0{N}МБ/с"
    assert format_bits(4_000_000) == f"≈{N}32{N}Мбит/с"
    assert format_bits(200_000) == f"≈{N}1,6{N}Мбит/с"
    assert format_bits(119_808) == f"≈{N}1,0{N}Мбит/с"

@pytest.mark.parametrize("sec,text", [
    (None, "—"), (0, f"0{N}с"), (8, f"8{N}с"), (59, f"59{N}с"),
    (60, f"1{N}мин 00{N}с"), (623, f"10{N}мин 23{N}с"), (3599, f"59{N}мин 59{N}с"),
    (3600, f"1{N}ч 00{N}мин 00{N}с"), (9665, f"2{N}ч 41{N}мин 05{N}с"),
    (86399, f"23{N}ч 59{N}мин 59{N}с"), (86400, f"1{N}дн 0{N}ч"), (273600, f"3{N}дн 4{N}ч"),
])
def test_format_eta(sec, text):
    assert format_eta(sec) == text

def test_ratio_and_percent():
    assert format_ratio(0.1234) == "0,12×"
    assert format_percent(0.63) == f"63{N}%" and format_percent(0.996) == f"99{N}%"
```

- [ ] **Шаг 2:** `.venv\Scripts\python.exe -m pytest tests/test_formatting.py -q` → FAIL.
- [ ] **Шаг 3:** реализовать и поправить вызовы.
- [ ] **Шаг 4:** `.venv\Scripts\python.exe -m pytest -q` → весь набор зелёный (старые тесты, где
  сравнивается текст, правятся под новый формат).
- [ ] **Шаг 5:** коммит `feat: Russian number formats with bits and seconds`.

---

### Task 2 (Задача 2): новые настройки и `meta.json`

**Файлы:**
- Изменить: `torrentclient/settings.py`, `torrentclient/storage.py`, `torrentclient/__init__.py`
- Тесты: `tests/test_settings.py`, `tests/test_storage.py`

**Интерфейсы:**
- `torrentclient/__init__.py`: `APP_NAME = "Воробей"`, `INTERNAL_NAME = "TorrentClient"`.
  `__version__` пока не трогать (поднимается в задаче 15).
- `Settings` получает поля:
  - `theme: Literal["dark", "light", "system"] = "dark"`;
  - `accent: Literal["teal", "blue", "purple", "orange", "pink"] = "teal"`;
  - `large_text: bool = False`;
  - `create_subfolder: bool = True`;
  - `sort_mode: Literal["newest", "name", "size", "progress", "priority"] = "newest"`.
- `Settings.from_dict` проверяет значения всех полей-`Literal` по их допустимым значениям
  (`typing.get_args`), а не только `encryption`. Неизвестное значение заменяется умолчанием.
- `Storage.load_meta() -> dict[str, dict]` и `Storage.save_meta(meta: dict[str, dict]) -> None`:
  - файл `meta.json` пишется атомарно (`atomic_write`), UTF-8, `ensure_ascii=False`;
  - нет файла → `{}`;
  - повреждён (не JSON, корень не объект, значения не объекты) → переименование в
    `meta.json.bad`, предупреждение в журнал, `{}`. Так же устроен `load_settings`.
- `default_root()` использует `INTERNAL_NAME`.

- [ ] **Шаг 1: падающие тесты**

```python
def test_new_settings_defaults_and_old_file(tmp_path):
    s = Settings.from_dict({"download_dir": "D:\\x"})  # как settings.json от 0.2.1
    assert (s.theme, s.accent, s.large_text, s.create_subfolder, s.sort_mode) == \
        ("dark", "teal", False, True, "newest")

def test_literal_fields_reject_unknown_values():
    s = Settings.from_dict({"theme": "neon", "accent": "red", "sort_mode": 3, "theme2": 1})
    assert (s.theme, s.accent, s.sort_mode) == ("dark", "teal", "newest")
    assert Settings.from_dict({"theme": "system"}).theme == "system"

def test_meta_roundtrip_missing_and_corrupt(tmp_path):
    st = Storage(tmp_path)
    assert st.load_meta() == {}
    st.save_meta({"ab": {"priority": "high", "subfolder": True}})
    assert Storage(tmp_path).load_meta() == {"ab": {"priority": "high", "subfolder": True}}
    (tmp_path / "meta.json").write_text("[1]", encoding="utf-8")
    assert st.load_meta() == {} and (tmp_path / "meta.json.bad").exists()
```

- [ ] **Шаг 2:** прогон → FAIL. **Шаг 3:** реализовать. **Шаг 4:** весь набор зелёный.
- [ ] **Шаг 5:** коммит `feat: appearance, subfolder and sort settings; per-torrent meta store`.

---

### Task 3 (Задача 3): приоритеты файлов в движке

**Файлы:**
- Изменить: `torrentclient/engine.py`, `torrentclient/ui/details.py`,
  `torrentclient/ui/main_window.py` (вызовы)
- Тесты: `tests/test_engine_control.py`, `tests/test_engine_persistence.py`,
  `tests/test_engine_basic.py`, `tests/test_main_window.py` (вызовы)

**Интерфейсы:**
- `FILE_PRIORITIES = (7, 4, 1, 0)` в `engine.py`.
- `FileView`: вместо поля `wanted` — `priority: int`, плюс свойство `wanted` (`priority > 0`),
  чтобы старые проверки читались как раньше.
- `Engine.set_file_priorities(tid: str, priorities: list[int]) -> None` заменяет `set_wanted`:
  - значение не из `FILE_PRIORITIES` → `ValueError`;
  - неверная длина → `ValueError` (как раньше);
  - без метаданных ничего не делает;
  - механизм `_pending_prio` сохраняется.
- `Engine.add_torrent_file(path, save_path, start=True, file_priorities: list[int] | None = None, …)`.
  Параметр `wanted` убирается, остальные параметры добавляют задачи 4 и 5.
- Вызов в `details.py`: галочка снята → 0, поставлена → 4. Полное меню приоритетов файла —
  задача 11. Вызов в `main_window.py`: выбор файлов из диалога превращается в `[4|0, …]`.
  Переделка диалога — задача 12.

- [ ] **Шаг 1: падающие тесты** (в `test_engine_control.py`, по образцу `test_set_wanted_after_add`):

```python
def test_file_priorities_apply_and_validate(make_engine, tmp_path, payload):
    e = make_engine()
    tid = e.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    e.set_file_priorities(tid, [7, 1])
    assert [f.priority for f in e.files(tid)] == [7, 1]
    wait_until(lambda: tid not in e._pending_prio and [f.priority for f in e.files(tid)] == [7, 1],
               e, timeout=5)
    with pytest.raises(ValueError):
        e.set_file_priorities(tid, [5, 4])

def test_file_priorities_survive_restart(make_engine, tmp_path, payload):
    # как test_engine_persistence: добавить с file_priorities=[1, 0], shutdown, новый Engine на
    # том же хранилище → [f.priority for f in files] == [1, 0]
```

- [ ] **Шаг 2:** прогон → FAIL. **Шаг 3:** реализовать и поправить вызовы и старые тесты
  (`wanted=[True, False]` → `file_priorities=[4, 0]`).
- [ ] **Шаг 4:** весь набор зелёный. **Шаг 5:** коммит `feat: per-file priorities high/normal/low/skip`.

---

### Task 4 (Задача 4): отдельная папка, настоящие пути, перенос, вид ошибки

**Файлы:**
- Изменить: `torrentclient/engine.py`
- Тесты: `tests/test_engine_paths.py` (новый)

**Интерфейсы:**
- `TorrentMeta` (dataclass, frozen): `name: str`, `files: list[tuple[str, int]]`.
  `read_torrent(path: str) -> TorrentMeta` заменяет `read_torrent_files`; `name` — имя торрента
  из `.torrent`. Вызов в `main_window.py` правится.
- `add_torrent_file(..., subfolder: bool = True)` и `add_magnet(uri, save_path, start=True, subfolder: bool = True)`.
- Правило переименования, через `atp.renamed_files` до добавления или `handle.rename_file` после
  прихода сведений:
  - несколько файлов и `subfolder=True` — как сейчас;
  - несколько файлов и `False` — у каждого обычного файла убирается первый компонент пути;
  - один файл и `True` — `"<stem>/<имя>"`, где `stem = Path(имя).stem or имя`;
  - один файл и `False` — как сейчас.
- Magnet-ссылка: выбор записывается в `meta.json` под ключом `subfolder` и применяется на
  `metadata_received_alert` (`rename_file`). После этого ставится `subfolder_applied: True`, и
  повторно правило не применяется. После перезапуска, если сведений ещё нет, выбор применяется
  при их приходе.
- Все пути файлов берутся с учётом переименований:
  `handle.get_renamed_files().file_path(layout, i)` (проверено на libtorrent 2.1.3: `layout()`
  переименований не видит, а `renamed_files` сохраняются в данных возобновления). Это касается
  `files()` (`FileView.path`), `file_paths()`, `_top_level_paths()` и `remove()`.
- `Engine.content_path(tid: str) -> str | None`: единственная верхняя папка торрента, если она
  одна; иначе папка сохранения; неизвестный tid → `None`. Используется для «Открыть папку».
- `Engine.relocate(tid: str, save_path: str) -> None`. Данные не переносятся, торренту
  указывается новая папка:
  - `move_storage(save_path, lt.move_flags_t.reset_save_path)`;
  - затем `clear_error()`, `force_recheck()`;
  - флаг `auto_managed` и `resume()`;
  - торрент убирается из `_errored`.
- `Engine.magnet_uri(tid: str) -> str` — `lt.make_magnet_uri(handle)`; неизвестный tid → `""`.
- `ErrorKind = Literal["", "no_access", "not_found", "disk_full", "other"]`, новое поле
  `TorrentView.error_kind`. Чистая функция
  `error_kind(value: int, category: str) -> ErrorKind` по таблице:
  - `system`: 5 → `no_access`, 2 и 3 → `not_found`, 112 и 39 → `disk_full`;
  - `generic`: 13 → `no_access`, 2 → `not_found`, 28 → `disk_full`;
  - 0 → `""`, остальное → `other`.

  Исполнитель проверяет на Windows, какую категорию libtorrent даёт для «папка не найдена»
  (сохранение в путь, где вместо папки лежит файл), и дополняет таблицу, если нужно.

- [ ] **Шаг 1: падающие тесты** (`make_payload` из `conftest.py`; одиночный файл — свой
  `.torrent` через `lt.create_torrent` на файл)

```python
def test_multi_file_without_subfolder_lands_in_save_dir(make_engine, tmp_path, payload):
    seed = make_engine("seed"); seed.add_torrent_file(payload.torrent, str(payload.parent))
    dl = tmp_path / "dl"; dl.mkdir(); (dl / "чужой.txt").write_text("x")
    leech = make_engine("leech")
    tid = leech.add_torrent_file(payload.torrent, str(dl), subfolder=False)
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    wait_until(lambda: leech.torrents()[0].progress == 1.0, seed, leech)
    assert (dl / "серия 1.bin").read_bytes() == payload.file1_bytes
    assert [f.path for f in leech.files(tid)] == ["серия 1.bin", "серия 2.bin"]
    tops = leech.remove([tid])[tid]
    assert str(dl) not in tops and str(dl / "чужой.txt") not in tops
    assert sorted(Path(p).name for p in tops) == ["серия 1.bin", "серия 2.bin"]

@pytest.mark.parametrize("name,expected", [("Movie.2001.mkv", "Movie.2001/Movie.2001.mkv"),
                                           ("README", "README/README")])
def test_single_file_with_subfolder(make_engine, tmp_path, name, expected): ...
    # files(tid)[0].path с "/" вместо os.sep == expected; после докачки файл на этом месте

def test_magnet_subfolder_applied_after_restart(make_engine, tmp_path, payload):
    # magnet (lt.make_magnet_uri по .torrent) с subfolder=False добавлен, сведений нет → shutdown;
    # новый Engine на том же хранилище, подключить раздающего → после MetadataReceived файлы
    # лежат прямо в папке; meta.json содержит subfolder_applied=True

def test_relocate_points_to_new_folder_and_rechecks(make_engine, tmp_path, payload):
    # торрент докачан в dl1; файлы скопированы в dl2; relocate(tid, dl2) → save_path == dl2,
    # после проверки progress == 1.0 без повторного скачивания (раздающий отключён)

def test_error_kind_table():
    assert error_kind(0, "system") == ""
    assert error_kind(5, "system") == "no_access" and error_kind(13, "generic") == "no_access"
    assert error_kind(3, "system") == "not_found" and error_kind(112, "system") == "disk_full"
    assert error_kind(999, "libtorrent") == "other"

def test_content_path_and_magnet_uri(make_engine, tmp_path, payload): ...
    # многофайловый с папкой → content_path == dl/"Сериал S01"; magnet_uri начинается "magnet:?xt="
```

- [ ] **Шаг 2:** прогон → FAIL. **Шаг 3:** реализовать. **Шаг 4:** весь набор зелёный,
  включая `tests/test_remove_flow.py`.
- [ ] **Шаг 5:** коммит `feat: optional torrent subfolder, real file paths, relocate, error kinds`.

---

### Task 5 (Задача 5): приоритет торрента и очередь

**Файлы:**
- Изменить: `torrentclient/engine.py`
- Тесты: `tests/test_engine_priority.py` (новый)

**Интерфейсы:**
- `Priority = Literal["high", "normal", "low"]`. Поля `TorrentView`:
  - `priority: Priority`;
  - `waiting_for: str` — имя торрента, который потеснил этот; иначе `""`.
- `add_torrent_file(..., priority: Priority = "normal")` и `add_magnet(..., priority: Priority = "normal")`.
- `Engine.set_priority(tids: list[str], priority: Priority) -> None` и
  `Engine.move_to_top(tids: list[str]) -> None` («Скачивать первым»: приоритет `high` плюс первое
  место в очереди).
- Приоритет хранится в `meta.json` (`"priority"`). Нет записи → `"normal"`. При удалении торрента
  его запись из `meta.json` удаляется.
- **Порядок очереди.** После добавления, восстановления, `set_priority` и `move_to_top` все
  торренты с `queue_position >= 0` сортируются по ключу:
  1. приоритет: high, normal, low;
  2. у `move_to_top` — первым;
  3. прежняя позиция.

  Затем каждому по порядку вызывается `queue_position_bottom()`: в libtorrent 2.1.3 нет
  `queue_position_set`. Проверено: после `queue_position_top()` libtorrent сам запускает
  поднятый торрент и ставит в очередь последний из качающихся меньше чем за 5 с.
- **`waiting_for`.** Если торрент перешёл из «Скачивается» в «В очереди» в течение 10 с после
  повышения другого торрента, у него `waiting_for = <имя повышенного>`. Значение сбрасывается,
  когда торрент снова качается, ставится на паузу или удаляется. Механизм — на усмотрение
  исполнителя (например, запомнить момент повышения и сравнить состояния в `poll()`).
- Торренты на паузе (без `auto_managed`) порядок меняют, но не запускаются и не
  останавливаются.
- Тестам нужны переопределения сессии `dont_count_slow_torrents=False` и
  `auto_manage_startup=0`: без них торренты без участников не занимают места. В программе
  умолчания libtorrent не меняются.

- [ ] **Шаг 1: падающие тесты** (три торрента `make_payload(tmp_path / n, name=n)`, без раздающих,
  движок `make_engine(settings=Settings(max_active_downloads=1), dont_count_slow_torrents=False,
  auto_manage_startup=0)`)

```python
def test_high_takes_slot_and_lowest_waits(three):
    e, t1, t2, t3 = three  # t1 качается, t2 и t3 в очереди
    wait_until(lambda: _state(e, t1) == "downloading", e)
    e.set_priority([t3], "high")
    wait_until(lambda: _state(e, t3) == "downloading" and _state(e, t1) == "queued", e, timeout=10)
    assert _view(e, t1).waiting_for == "T3" and _view(e, t3).priority == "high"

def test_high_with_free_slot_displaces_nobody(...):  # max_active_downloads=3, 2 торрента
def test_paused_torrent_is_not_started_or_queued(...):
    # t2 на паузе; set_priority([t2], "high") и move_to_top([t2]) → остаётся "paused", t1 качается
def test_priority_order_low_last(...):  # низкий добавлен первым → в очереди после обычных
def test_priority_survives_restart_and_old_data(...):
    # priority high → shutdown → новый Engine: priority == "high";
    # удалить meta.json → новый Engine: priority == "normal", ошибок нет
def test_remove_drops_meta_entry(...)
```

- [ ] **Шаг 2:** прогон → FAIL. **Шаг 3:** реализовать. **Шаг 4:** весь набор зелёный.
- [ ] **Шаг 5:** коммит `feat: torrent priority via queue order with honest waiting text`.

---

### Task 6 (Задача 6): тексты состояний

**Файлы:**
- Создать: `torrentclient/ui/wording.py`
- Тесты: `tests/test_wording.py`

**Интерфейсы:**
- `STATE_LABEL: dict[State, str]` — метка на карточке:
  - metadata «Сведения», checking «Проверка», downloading «Скачивается», seeding «Готово»;
  - paused «На паузе», queued «В очереди», error «Ошибка».
- `status_line(v: TorrentView, stalled: bool) -> str` — нижняя строка карточки:
  - metadata → «Получаем сведения о торренте…»;
  - checking → «Проверяем скачанные файлы…»;
  - downloading: при `seeds + peers == 0` → «Ищем, у кого скачать…»; при `stalled` → «Ждём
    участников…»; иначе «Скачивается»;
  - seeding → «Раздаётся другим»;
  - paused → «Остановлено вручную»;
  - queued: при `waiting_for` → «Продолжит после „<имя>“», иначе «Начнётся, когда закончатся
    другие»;
  - error → `error_text(v)`.
- `error_text(v: TorrentView) -> str`:
  - `no_access` → «Нет доступа к папке <save_path>»;
  - `not_found` → «Папка не найдена: <save_path>»;
  - `disk_full` → «На диске закончилось место»;
  - иначе «Ошибка: <v.error>».
- `can_relocate(v) -> bool` — `True` для `no_access` и `not_found`.
- `RELOCATE_NOTE = "Скачанное в старой папке недоступно. Выберите новую папку: если вы перенесли туда файлы, они найдутся, иначе скачивание начнётся заново."`
- `size_line(v) -> str`:
  - «3,6 из 5,7 ГБ · 63 %»: пара размеров с общей единицей последнего, процент через
    `format_percent`;
  - готовый → «Готово · 358 МБ»;
  - без сведений → «Размер пока неизвестен».
- `PRIORITY_LABEL = {"high": "Высокий", "normal": "Обычный", "low": "Низкий"}`.
- `PRIORITY_HINT = {"high": "Высокий — начнёт качаться сразу, остальные подождут", "normal": "Обычный — в порядке очереди", "low": "Низкий — начнёт, когда освободится место"}`.
- `FILE_PRIORITY_LABEL = {7: "Высокий", 4: "Обычный", 1: "Низкий", 0: "Не скачивать"}`.
- `people(n: int) -> str` — «Подключено 15 человек», «Подключено 2 человека», «Подключён 1 человек».
- `FORBIDDEN = ("сид", "пир", "dht", "хеш", "рейтинг", "трекер")`.

- [ ] **Шаг 1: падающие тесты:**
  - по одному `TorrentView` на каждое состояние и ветку `status_line`;
  - точные строки из списка выше;
  - `size_line` для «3,6 из 5,7 ГБ · 63 %» (3 865 470 566 из 6 120 328 396 байт, progress 0.632);
  - запрет слов: ни `STATE_LABEL`, ни `status_line`, ни `size_line`, ни `PRIORITY_*` ни для
    одного состояния не содержат слов из `FORBIDDEN` (`casefold`).
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: plain-language wording for torrent states`.

---

### Task 7 (Задача 7): темы, значки, тёмный заголовок окна

**Файлы:**
- Создать: `torrentclient/ui/theme.py`, `torrentclient/ui/icons.py`,
  `torrentclient/ui/icons/*.svg`
- Изменить: `torrentclient/winshell.py` (заголовок окна), `torrentclient/__main__.py`
  (подключение темы)
- Тесты: `tests/test_theme.py`

**Интерфейсы:**
- `Palette` (frozen dataclass), поля `bg, surface, surface2, surface3, line, text, muted, faint,
  accent, accent2, good, warn, bad, queue` (строки `#rrggbb`), плюс `dark: bool`. `DARK` и `LIGHT`
  — значения из «Общих ограничений».
- `ACCENTS: dict[str, tuple[str, str]]` — цвет в тёмной и в светлой теме:
  - teal `("#2fb8b0", "#168e88")`;
  - blue `("#5884db", "#3a67c0")`;
  - purple `("#c477d1", "#9a4fa8")`;
  - orange `("#e29a4a", "#b4691b")`;
  - pink `("#e06d78", "#b94653")`.

  Светлые варианты, кроме бирюзового, — *решение планировщика* (затемнены до контраста AA на
  белом). `accent2`: для teal — из макета (`#83e5dc` / `#08716c`), для остальных — смешение с
  белым на 45 % в тёмной теме и с чёрным на 20 % в светлой.
- `palette_for(settings: Settings, system_dark: bool) -> Palette`.
- `stylesheet(p: Palette, large_text: bool) -> str` — QSS для всех виджетов, по стилям макета:
  - кнопки, главная кнопка (`QPushButton[primary="true"]`), поля ввода, выпадающие списки;
  - меню, вкладки, полосы прокрутки, флажки, подсказки, разделители, строка состояния;
  - `QFrame[role="card"]` и `QFrame[role="sidebar"]`.

  Размер текста: обычный 13 px, крупный 15 px. Шкала заголовков — как в макете (11–25 px).
- `class ThemeManager(QObject)`:
  - `__init__(app: QApplication)`, `apply(settings: Settings) -> None`, `palette() -> Palette`,
    сигнал `changed`;
  - при `theme == "system"` слушает `QGuiApplication.styleHints().colorSchemeChanged`;
  - ставит QSS, `QPalette` приложения и шрифт;
  - всем окнам верхнего уровня, текущим и новым (фильтр событий `QEvent.Show`), выставляет
    тёмный или светлый заголовок через `winshell.set_dark_title_bar(hwnd: int, dark: bool)`
    (`DwmSetWindowAttribute`, атрибут 20, ошибка игнорируется).
- `theme_manager() -> ThemeManager` — модульный доступ для делегатов. Создаётся в
  `__main__.main()`. Если в тестах его нет, создаётся с умолчаниями.
- `icons.icon(name: str, color: str, size: int = 16) -> QIcon` и `icons.pixmap(...)`:
  - SVG из `ui/icons/<name>.svg` со `stroke="currentColor"`, цвет подставляется заменой
    строки и рендерится через `QSvgRenderer`;
  - кэш по `(name, color, size, devicePixelRatio)`;
  - набор: `add, magnet, play, pause, trash, search, gear, folder, more, all, download, seed,
    queue, error, file, chevron, copy`;
  - пути — из `mockup.html`, где они есть; остальные в том же стиле: `viewBox 0 0 24 24`,
    `stroke-width 1.75`, скруглённые концы.
- `app_icon()` пока не трогать (задача 14).

- [ ] **Шаг 1: падающие тесты**

```python
def test_palettes_match_mockup():
    assert (DARK.bg, DARK.accent, LIGHT.bg, LIGHT.accent) == ("#101416", "#2fb8b0", "#eef2f3", "#168e88")

def test_palette_for_theme_and_accent():
    assert palette_for(Settings(theme="light"), system_dark=True) == replace(LIGHT)
    p = palette_for(Settings(theme="system", accent="blue"), system_dark=True)
    assert p.dark and p.accent == "#5884db"

def test_apply_changes_stylesheet_and_follows_system(qapp):
    tm = ThemeManager(qapp); tm.apply(Settings(theme="dark"))
    assert "#101416" in qapp.styleSheet()
    tm.apply(Settings(theme="system"))
    qapp.styleHints().setColorScheme(Qt.ColorScheme.Light)
    try:
        QTest.qWait(50); assert tm.palette().bg == "#eef2f3"
    finally:
        qapp.styleHints().unsetColorScheme()

def test_large_text_increases_font(qapp): ...  # 15 px против 13 px в QSS
def test_icon_is_recolored(qapp):
    img = icon("pause", "#ff0000", 16).pixmap(16, 16).toImage()
    assert any(QColor(img.pixel(x, y)).red() > 200 and QColor(img.pixel(x, y)).green() < 60
               for x in range(16) for y in range(16))
def test_every_icon_renders(qapp): ...  # каждый файл в ui/icons даёт непустую картинку
```

- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: themes, accent colors, recolorable line icons`.

---

### Task 8 (Задача 8): список карточек

**Файлы:**
- Создать: `torrentclient/ui/torrent_list.py`
- Тесты: `tests/test_torrent_list.py`

**Интерфейсы:**
- `TorrentListModel(QAbstractListModel)`:
  - `update(views: list[TorrentView]) -> None` — строки меняются на месте, как в нынешнем
    `TorrentTableModel` (`dataChanged` только для изменившихся строк, вставка и удаление
    диапазонами);
  - `tid_at(row)`, `view_at(row)`, `row_of(tid)`;
  - роль `VIEW_ROLE` отдаёт `TorrentView`, роль `STALLED_ROLE` отдаёт `bool`: скорость 0 при
    состоянии downloading дольше 30 с;
  - время берётся из `time.monotonic`, который подменяется в тестах параметром
    `clock: Callable[[], float]`.
- `FILTERS`:
  - `"all"` — всё;
  - `"downloading"` — `{"downloading", "metadata", "checking"}`;
  - `"seeding"` — `{"seeding"}`; `"paused"` — `{"paused"}`; `"queued"` — `{"queued"}`;
    `"error"` — `{"error"}`.
- `TorrentProxy(QSortFilterProxyModel)`:
  - `set_filter(key)`, `set_search(text)` (по имени, `casefold`, подстрока),
    `set_sort(mode)` (режимы `Settings.sort_mode`);
  - `counts() -> dict[str, int]` — по исходной модели, без учёта поиска;
  - сортировка:
    - `newest` — `added` по убыванию;
    - `name` — по имени (`casefold`);
    - `size` и `progress` — по убыванию;
    - `priority` — high, normal, low, затем `added` по убыванию.
- `CardDelegate(QStyledItemDelegate)` — рисует карточку по разделу «Карточка торрента»
  спецификации и макету:
  - высота 88 px, у ошибки с действием — 112 px;
  - имя полужирное с многоточием; метки состояния и приоритета (янтарная «Высокий», серая
    «Низкий»);
  - `size_line`, полоса прогресса 6 px цвета состояния (у metadata — неподвижная полоса 38 %
    цветом `queue`);
  - внизу `status_line` и справа «↓ 4,0 МБ/с ≈ 32 Мбит/с · Осталось 10 мин 23 с»; у раздачи —
    «↑ 117 КБ/с»;
  - цвета из `theme_manager().palette()`, рамка выделенной карточки — акцент.
  - `button_rects(rect: QRect, view: TorrentView, hovered: bool) -> dict[str, QRect]`:
    - ключи `"toggle"` (пауза/продолжить), `"folder"`, `"more"` — справа в строке имени, видны
      при наведении или выделении;
    - `"relocate"` — кнопка «Выбрать другую папку» в строке ошибки, только при
      `can_relocate(view)`.
- `TorrentListView(QListView)`:
  - карточки с отступами 8 px, множественное выделение, `setUniformItemSizes(False)`;
  - отслеживание мыши для наведения;
  - сигналы: `toggle_requested(str)`, `open_folder_requested(str)`,
    `menu_requested(str, QPoint)`, `relocate_requested(str)`, `activated_tid(str)` (двойной
    щелчок);
  - щелчок по прямоугольнику кнопки выдаёт сигнал и не меняет выделение.

- [ ] **Шаг 1: падающие тесты**
  - `update` при одной изменившейся строке из трёх выдаёт ровно один `dataChanged`
    (`QSignalSpy`); удаление и вставка сохраняют выделение (как
    `tests/test_torrent_model.py`).
  - `counts()` на наборе из 6 состояний; фильтр «Качаются» оставляет `metadata` и `checking`;
    поиск «убу» находит «Ubuntu 24.04».
  - Все пять сортировок на четырёх видах с разными `added`, `name`, `total_size`, `progress` и
    `priority`.
  - `STALLED_ROLE`: при подменённых часах `False` в 29 с, `True` в 31 с.
  - Щелчок `qtbot.mouseClick` в центр `button_rects(...)["toggle"]` выделенной строки выдаёт
    `toggle_requested(tid)`, выделение не меняется. `relocate` есть только у ошибки `no_access`.
  - Скорость: 60 вызовов `update` по 200 видам (все изменились) с
    `QApplication.processEvents()` при показанном виде 1180×720 укладываются в 3 с.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: card list model, proxy and delegate`.

---

### Task 9 (Задача 9): каркас главного окна

**Файлы:**
- Создать: `torrentclient/ui/sidebar.py`
- Изменить: `torrentclient/ui/main_window.py`, `torrentclient/ui/tray.py`,
  `torrentclient/__main__.py`
- Удалить: `torrentclient/ui/torrent_model.py`, `tests/test_torrent_model.py` (заменены задачей 8;
  импорт `progress_text` в `details.py` меняется на `format_percent`)
- Тесты: `tests/test_main_window.py` (переписать под новый вид), `tests/test_sidebar.py`

**Интерфейсы и решения:**
- Окно: заголовок `APP_NAME`, размер 1180×720 при первом запуске.
- **Запоминание окна** (добавлено по просьбе владельца): новое поле `Settings.window_geometry: str = ""`
  (base64 от `QWidget.saveGeometry()`; туда входят положение, размер, монитор и «развёрнуто»).
  Сохраняется при скрытии окна в трей, при выходе и при конце сеанса Windows. При создании окна
  восстанавливается `restoreGeometry`; после этого, если окно не пересекается ни с одним
  экраном (`QGuiApplication.screens()`), оно переносится в центр основного экрана. Повреждённое
  значение игнорируется.
- Сверху панель:
  - главная кнопка «Добавить торрент» (`primary`, выбор `.torrent`) и «Magnet-ссылка»;
  - разделитель; «Продолжить», «Пауза», «Удалить» (значок и текст, неактивны без выделения);
  - поле «Поиск по названию»; справа кнопка-шестерёнка.
- **Меню шестерёнки** (*решение планировщика*: в макете нет строки меню, а этим пунктам нужно
  место): «Настройки…», «Проверить обновления…», «О программе», разделитель, «Выход». Строки меню
  (`menuBar`) больше нет. Сохраняются действия `act_settings`, `act_check_updates`, `act_about`,
  `act_exit`, `act_resume`, `act_pause`, `act_remove`, `act_add_file`, `act_add_magnet`;
  меню доступно как `window.gear_menu`.
- `FilterSidebar(QFrame)`:
  - кнопки «Все», «Качаются», «Раздаются», «На паузе», «В очереди», «С ошибкой» со значками и
    счётчиками;
  - `set_counts(dict)`, сигнал `filter_changed(str)`, `current() -> str`;
  - блок «Скорость сейчас» с ↓ и ↑ (`format_speed`, «0 Б/с» при нуле) и мелким
    `format_bits`.
- Над списком — «Сортировка:» с выпадающим списком «Сначала новые / По названию / По размеру /
  По готовности / По приоритету». Выбор сохраняется в `Settings.sort_mode`.
- **Пустой список:** `QStackedWidget` переключается на заглушку. В ней значок программы, «Здесь
  появятся ваши загрузки», главная кнопка «Добавить торрент» и подсказка «или перетащите
  .torrent-файл в окно». Если торренты есть, но фильтр или поиск ничего не дал, — «Ничего не
  найдено».
- **Строка состояния** (*решение планировщика* по признакам, которые есть в движке):
  - «● Подключено к сети», зелёная точка: `dht_nodes() > 0` или у какого-то торрента есть
    участники, и при этом `has_incoming()` или с запуска прошло меньше 120 с;
  - «● Нет входящих подключений — скачивание может быть медленнее», жёлтая, с подсказкой про
    порт, как сейчас: подключено, но входящих нет дольше 120 с;
  - «● Нет сети», красная: дольше 30 с нет ни узлов DHT, ни участников;
  - «Подключаемся…», серая: первые 30 с;
  - общие ↓ и ↑ с Мбит/с; щелчок открывает прежнее меню лимитов, подписи в новом формате;
  - справа «Свободно на D: 412 ГБ» для `settings.download_dir`, обновляется раз в 10 с через
    `disk.free_space` (задача 12 создаёт модуль; здесь — простая версия `disk.py` с
    `free_space(path) -> int | None` по ближайшей существующей папке и
    `drive_label(path) -> str`).
- Панель подробностей внизу через `QSplitter` (содержимое меняет задача 11). Контекстное меню и
  кнопки карточки подключаются в задаче 10; здесь — только «Продолжить», «Пауза», «Удалить» с
  панели.
- Трей: подсказка `f"{APP_NAME}\n↓ … ↑ …"`; уведомление о завершении — заголовок `APP_NAME`,
  текст «Скачано: <имя>».
- `__main__`:
  - `app.setApplicationDisplayName(APP_NAME)`; `setApplicationName` остаётся `INTERNAL_NAME`;
  - создаётся `ThemeManager` и применяется до создания окна;
  - `MainWindow` принимает `theme: ThemeManager | None = None`, а настройки через
    `_apply_settings` применяют тему.

- [ ] **Шаг 1: переписать `tests/test_main_window.py`** с сохранением всех прежних сценариев:
  добавление, повтор, перетаскивание, удаление, «О программе», проверка обновлений, сохранение
  папки. Таблица меняется на список, `help_menu` — на `gear_menu`. Новые проверки:
  - заглушка видна без торрентов и скрыта с одним;
  - счётчики боковой панели совпадают с `proxy.counts()`;
  - фильтр «На паузе» после `act_pause` оставляет одну карточку;
  - смена сортировки сохраняется в настройках;
  - в строке состояния есть «Свободно на» и нет «DHT»;
  - текст строки состояния не содержит слов из `wording.FORBIDDEN`;
  - заголовок окна — «Воробей»;
  - запоминание окна: окно 900×600 в точке (120, 90) → `close_to_tray` скрытие → новое
    `MainWindow` с теми же настройками имеет тот же размер и положение; мусор в
    `window_geometry` не ломает запуск; геометрия за пределами всех экранов заменяется
    центром основного экрана.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: main window shell with cards, filters, status bar`.

---

### Task 10 (Задача 10): действия над торрентом

**Файлы:**
- Изменить: `torrentclient/ui/main_window.py`
- Тесты: `tests/test_main_window.py`

**Интерфейсы и решения:**
- Меню торрента (`context_menu() -> QMenu`), по правой кнопке и по «⋯»:
  - «Пауза» или «Продолжить»: «Продолжить», если все выделенные на паузе или с ошибкой;
  - «Скачивать первым» → `engine.move_to_top`;
  - «Приоритет ▸» — «Высокий / Обычный / Низкий», взаимоисключающие пункты с галочкой у
    текущего, подсказки `PRIORITY_HINT`, `setToolTipsVisible(True)` → `engine.set_priority`;
  - «Открыть папку» → `content_path`;
  - «Скопировать magnet-ссылку» → буфер обмена;
  - разделитель, «Проверить файлы», разделитель, «Удалить…».
- Кнопки карточки:
  - toggle — пауза или продолжить;
  - folder — открыть папку;
  - more — меню в точке кнопки;
  - двойной щелчок по готовому — открыть папку.
- «Выбрать другую папку»: сначала `QMessageBox` с `RELOCATE_NOTE` и кнопками «Выбрать папку…» и
  «Отмена», затем `QFileDialog.getExistingDirectory`, затем `engine.relocate`. Диалоги
  подменяются в тестах, как `dialogs`/`messages` сейчас.

- [ ] **Шаг 1: падающие тесты:**
  - пункты меню и их порядок;
  - «Высокий» меняет `view.priority`;
  - «Скопировать magnet-ссылку» кладёт строку, начинающуюся с «magnet:?»;
  - «Открыть папку» вызывает `os.startfile` (подменённый) с `content_path`;
  - сценарий «Выбрать другую папку»: торрент с `save_path` на файл вместо папки даёт ошибку, а
    после выбора новой папки ошибка исчезает и `save_path` новый;
  - щелчок по кнопке toggle ставит паузу.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: torrent menu, priorities, quick actions, relocate flow`.

---

### Task 11 (Задача 11): панель «Файлы / Подробнее»

**Файлы:**
- Изменить: `torrentclient/ui/details.py`
- Тесты: `tests/test_details.py` (новый; сценарии с файлами переносятся сюда из `test_main_window.py`)

**Интерфейсы и решения:**
- Две вкладки.
- **«Файлы».** Дерево с колонками: галочка + имя, размер, готово (мини-полоса и «63 %»
  делегатом), приоритет (текст из `FILE_PRIORITY_LABEL`, по щелчку — меню из четырёх пунктов).
  - Снятая галочка = «Не скачивать». Поставленная галочка у файла с приоритетом 0 даёт
    «Обычный».
  - Приоритет у папки применяется ко всем файлам внутри. Если у файлов разные приоритеты,
    у папки — «Разный».
  - `set_file_priority(index: int, priority: int)` и
    `set_folder_priority(item: QTreeWidgetItem, priority: int)` — публичные методы, ими
    пользуется меню и тесты.
  - Отправка в движок одной пачкой через `QTimer.singleShot(0)`, как сейчас.
- **«Подробнее».**
  - «Где лежит» — путь и кнопка «Открыть папку»;
  - «Добавлен: 07.12.2026 14:05»;
  - «Отдано: 0,12× от скачанного» и мелко «Важно только на закрытых трекерах»;
  - `people(seeds + peers)`.
  - Свёрнутый блок «Для опытных» (кнопка со стрелкой). Внутри: хеш с кнопкой «Скопировать»;
    таблица трекеров (Адрес, Состояние); таблица участников (Адрес, Программа, ↓, ↑, Есть у
    них).
- Обновляется только видимая вкладка, а таблицы — только при раскрытом блоке «Для опытных».

- [ ] **Шаг 1: падающие тесты:**
  - `set_file_priority(0, 7)` → `engine.files(tid)[0].priority == 7`;
  - снятие галочки → 0, повторная галочка → 4;
  - приоритет папки на `make_payload` (папка «Сериал S01») применяется к обоим файлам;
  - «Подробнее» показывает «Отдано: 0,00× от скачанного» и «Подключено 0 человек»;
  - блок «Для опытных» по умолчанию скрыт.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: files and details tabs with priorities and advanced block`.

---

### Task 12 (Задача 12): окно «Добавить торрент»

**Файлы:**
- Изменить: `torrentclient/ui/add_dialog.py`, `torrentclient/disk.py`,
  `torrentclient/ui/main_window.py` (`_add`)
- Тесты: `tests/test_add_dialog.py` (переписать), `tests/test_disk.py`

**Интерфейсы:**
- `disk.free_space(path: str) -> int | None` — по ближайшей существующей папке вверх по пути
  (`shutil.disk_usage`); `None`, если не найти.
- `disk.drive_label(path: str) -> str` — «D:» из `Path.drive`, иначе «диске».
- `disk.space_hint(path: str, needed: int) -> tuple[str, bool]`:
  - хватает → `("Свободно на D: 412 ГБ — хватит", True)`;
  - не хватает → `("Не хватит места: нужно ещё 3,2 ГБ", False)`;
  - неизвестно → `("", True)`.
- `AddChoice` (frozen dataclass): `save_dir: str`, `start: bool`, `subfolder: bool`,
  `first: bool`, `file_priorities: list[int] | None`.
- `AddTorrentDialog(request: AddRequest, default_dir: str, meta: TorrentMeta | None, subfolder: bool, parent=None)`:
  - вид по разделу «Окно „Добавить торрент“» спецификации;
  - `choice() -> AddChoice`, `file_items()`, `set_file_priority(index, priority)`.
- Подпись галочки — «Сложить в отдельную папку «<имя>»», где имя — корневая папка многофайлового
  торрента или имя одиночного файла без расширения. Для magnet — «Сложить в отдельную папку».
  Подсказка: «Если выключить, файлы окажутся прямо в выбранной папке».
- «Выбрано 5,7 ГБ из 5,7 ГБ», кнопки «Выбрать все» и «Снять все». Подсказка о месте
  пересчитывается при смене папки и галочек. «Добавить» доступна и при «не хватит», но не
  доступна без выбранных файлов или с относительной папкой.
- `MainWindow._add`:
  - передаёт `settings.create_subfolder`;
  - сохраняет новый выбор в `create_subfolder` и `last_save_dir`;
  - при `first` вызывает `engine.move_to_top([tid])`.

- [ ] **Шаг 1: падающие тесты:**
  - `space_hint` для «хватит», «не хватит» (подменённый `shutil.disk_usage`) и
    несуществующего диска;
  - `free_space` для несуществующей вложенной папки берёт ближайшую существующую;
  - диалог: подпись с именем торрента, `choice()` с приоритетами `[7, 0]` после
    `set_file_priority`, «Скачивать первым» выключено по умолчанию;
  - magnet без списка файлов показывает «Список файлов появится, когда программа получит
    сведения о торренте»;
  - через `MainWindow`: снятая галочка «отдельная папка» запоминается в настройках и
    передаётся в движок (файлы лежат прямо в папке).
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: add dialog with free space, subfolder choice and file priorities`.

---

### Task 13 (Задача 13): настройки по разделам

**Файлы:**
- Изменить: `torrentclient/ui/settings_dialog.py`, `torrentclient/ui/main_window.py`
  (применение темы)
- Тесты: `tests/test_settings_dialog.py` (переписать, сценарии ассоциаций сохранить)

**Интерфейсы и решения:**
- Слева разделы «Основные», «Скорость», «Внешний вид», «Для опытных» (`QListWidget` +
  `QStackedWidget`); содержимое — по разделу «Настройки» спецификации.
- **«Скорость».**
  - Лимиты — флажок «Ограничить скачивание до» и поле в МБ/с (`QDoubleSpinBox`, шаг 0,5,
    1 МБ = 1024 КиБ), рядом `format_bits`.
  - Без флажка — «без ограничения». Хранится по-прежнему в `*_limit_kib`.
  - Подписи: «Одновременно качать», «Одновременно раздавать», «Всего активных».
- **«Внешний вид».**
  - Три плитки темы с мини-превью, как в макете; пять кружков акцента с подсказками
    «Бирюзовый», «Синий», «Фиолетовый», «Оранжевый», «Розовый»; «Размер текста: Обычный /
    Крупный».
  - Изменения применяются сразу через переданный `preview: Callable[[Settings], None]`.
    «Отмена» возвращает прежние настройки повторным `preview(исходные)`.
- **«Для опытных».** Порт, шифрование, DHT, LSD, UPnP/NAT-PMP, у каждого пояснение в одну строку
  из спецификации.
- **«Основные».**
  - Папка загрузки; «Складывать каждый торрент в отдельную папку»; «Крестик сворачивает в
    трей»; кнопка ассоциаций; «Проверять обновления автоматически».
  - Тексты `_ASSOC_DONE` и `_ASSOC_ALREADY` с `APP_NAME`: «…выберите «Воробей».»

- [ ] **Шаг 1: падающие тесты:**
  - `value()` для каждого нового поля;
  - лимит 2,5 МБ/с → `download_limit_kib == 2560`;
  - снятый флажок → 0;
  - щелчок по плитке «Светлая» вызывает `preview` с `theme="light"`, а «Отмена» вызывает
    `preview` с исходными;
  - разделов четыре и в этом порядке;
  - прежние сценарии порта и ассоциаций работают (тексты с «Воробей»).
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: sectioned settings with appearance preview`.

---

### Task 14 (Задача 14): название, значок, установщик, сборка

**Файлы:**
- Создать: `tools/make_icon.py`, `tools/version_info.py`, `torrentclient/ui/icon.ico`
  (заменить), `tests/test_branding.py`
- Удалить: `torrentclient/ui/icon.svg`
- Изменить: `torrentclient/ui/tray.py` (`app_icon`), все видимые строки с «TorrentClient»
  (`__main__.py`, `main_window.py`, `remove_flow.py`, `update_flow.py`, `settings_dialog.py`,
  `tray.py`), `torrentclient/winshell.py` (видимое имя типа файла), `installer/TorrentClient.iss`,
  `build.ps1`, `tests/test_build_files.py`

**Интерфейсы и решения:**
- `tools/make_icon.py` (запуск: `.venv\Scripts\python.exe -m tools.make_icon`):
  - читает `docs/superpowers/specs/assets/vorobey/icon-source.png` (1024×1024, углы чёрные:
    пиксели (5,5) и (60,60) чёрные, плитка начинается дальше);
  - накладывает маску скруглённого квадрата по краю плитки: радиус и отступ подобрать так,
    чтобы чёрное не попадало внутрь, а углы стали прозрачными;
  - масштабирует `Qt.SmoothTransformation` в 16, 20, 24, 32, 40, 48, 64 и 256;
  - собирает `torrentclient/ui/icon.ico` сам: заголовок ICONDIR, записи ICONDIRENTRY, данные
    PNG (Windows Vista+ читает PNG внутри ICO).

  Только Qt (`QImage`, `QPainter`), без новых пакетов. Мелкие размеры осмотреть глазами; если
  силуэт не читается, допустима ручная подправка в скрипте (например, лёгкое повышение
  резкости для 16 и 20).
- `app_icon()` — `QIcon(str(Path(__file__).with_name("icon.ico")))`.
- `tools/version_info.py`: `render(version: str) -> str` даёт текст `VSVersionInfo` для
  PyInstaller:
  - `filevers` и `prodvers` = `(0, 3, 0, 0)` для «0.3.0»;
  - `FileDescription` и `ProductName` — «Воробей»;
  - `InternalName` «TorrentClient», `OriginalFilename` «TorrentClient.exe»;
  - `LegalCopyright` пустой.

  `main()` пишет `build\version_info.txt`.
- `build.ps1`:
  - перед PyInstaller — `& $python -m tools.version_info`;
  - ключи `--version-file build\version_info.txt`,
    `--add-data 'torrentclient\ui\icon.ico;torrentclient\ui'`,
    `--add-data 'torrentclient\ui\icons;torrentclient\ui\icons'` (строка `icon.svg` убирается);
  - заголовок выпуска `--title "Воробей $version"`.
- `installer/TorrentClient.iss`:
  - `AppName=Воробей`; `DefaultDirName`, `AppId`, `AppMutex`, `OutputBaseFilename` без
    изменений;
  - `[Icons]`: `{autoprograms}\Воробей` и `{autodesktop}\Воробей`;
  - в `[InstallDelete]` добавить
    `Type: files; Name: "{autoprograms}\TorrentClient.lnk"` и
    `Type: files; Name: "{autodesktop}\TorrentClient.lnk"`;
  - `[Run]`: «Запустить «Воробей»»;
  - BOM сохранить.
- `winshell`: видимое имя ProgID — «Торрент-файл (Воробей)». Ключи реестра те же.
- Видимые строки: заголовки `QMessageBox` и диалогов — `APP_NAME`;
  `NOT_RESPONDING = f"{APP_NAME} уже запущен…"`; «О программе» — `f"{APP_NAME} {__version__}"`;
  уведомление об обновлении — `f"{APP_NAME} {version}. Нажмите, чтобы обновить."`.
- `tests/test_branding.py`. Обходит `ast` всех `.py` в `torrentclient/`, кроме `__init__.py`, без
  докстрингов. Каждая строковая константа с «TorrentClient» должна быть в разрешённом списке:
  - `"TorrentClientRunning"`, `"TorrentClient-"`, `"TorrentClient.torrent"`,
    `"TorrentClient-updater"`;
  - регулярное выражение из `update_check._FILE_RE`;
  - строки, начинающиеся с `"https://github.com/Fazilbek-dev/TorrentClient"`.

  Пути и `setApplicationName` идут через `INTERNAL_NAME`.

- [ ] **Шаг 1: падающие тесты:**
  - `test_branding.py`;
  - в `test_build_files.py`: строки `[InstallDelete]` для обоих `.lnk`, `AppName=Воробей`,
    `AppId` прежний, `--version-file` и `icons;torrentclient\ui\icons` в `build.ps1`,
    заголовок «Воробей $version»;
  - `render("0.3.0")` содержит `filevers=(0, 3, 0, 0)` и `'ProductName', 'Воробей'`;
  - `icon.ico`: разобрать заголовок, размеры записей ровно {16, 20, 24, 32, 40, 48, 64, 256}
    (256 записан как 0); `QIcon` из файла даёт непустую картинку 16×16; у картинки 256 угловой
    пиксель прозрачный, центральный непрозрачный.
- [ ] **Шаги 2–4:** FAIL → реализовать (запустить `tools.make_icon`, закоммитить `icon.ico`) →
  зелёный.
- [ ] **Шаг 5:** `powershell -File build.ps1` (без `-Release`). Установщик собирается; у
  `dist\TorrentClient\TorrentClient.exe` в свойствах файла описание «Воробей» (проверить через
  `(Get-Item …).VersionInfo`).
- [ ] **Шаг 6:** коммит `feat: rename visible app to Vorobey with new icon and installer`.

---

### Task 15 (Задача 15): версия 0.3.0 и документы

**Файлы:**
- Изменить: `torrentclient/__init__.py` (`__version__ = "0.3.0"`), `CHANGELOG.md`, `README.md`

**Что написать:**
- Раздел `## 0.3.0` в `CHANGELOG.md` простыми словами: новое имя и значок, новый вид и темы,
  понятные состояния, скорость в МБ/с и Мбит/с, время с секундами, приоритеты торрентов и
  файлов, отдельная папка, свободное место.
- README:
  - название «Воробей» с пометкой, что файлы и папки по-прежнему называются `TorrentClient`;
  - раздел «Как пользоваться»: что значат состояния, что делает приоритет (честно: не
    ускоряет, а решает, кто качается сейчас), что такое «Отдано: 0,12×» и когда это важно, где
    выключается отдельная папка;
  - разделы для разработки — с новыми модулями.

- [ ] **Шаг 1:** правки. **Шаг 2:** `.venv\Scripts\python.exe -m pytest -q` зелёный (тест
  changelog берёт `__version__`). **Шаг 3:** коммит `docs: Vorobey 0.3.0 changelog and readme`.

---

### Task 16 (Задача 16): сверка с макетом («чтобы красиво было»)

**Файлы:**
- Создать: `tools/demo.py`
- Править: любые файлы `torrentclient/ui/`, если найдены расхождения

**Что сделать:**
- `tools/demo.py`:
  - `DemoEngine` с теми же методами, что `MainWindow` вызывает у `Engine`, и с шестью торрентами
    из макета: Ubuntu «Высокий» 63 %, Сериал в очереди «Продолжит после „Ubuntu…“», Blender
    раздаётся, Фильм на паузе 48 %, Debian получает сведения, Old.Movie с ошибкой
    `no_access`;
  - `main(out_dir)` для каждой темы (тёмная, светлая) и акцента teal снимает `QWidget.grab()`:
    главное окно 1180×720 с выделенной Ubuntu, окно добавления, настройки на «Внешний вид»,
    меню торрента и пустое окно;
  - запуск: `.venv\Scripts\python.exe -m tools.demo <папка>`.
- Снимки сравнить с `mockup.html`, открытым во встроенном браузере в обеих темах, по пунктам:
  отступы, радиусы, цвета состояний, шрифтовая шкала, выравнивание чисел, читаемость. Заметные
  расхождения исправить и снять заново.
- Независимая проверка вида: передать Codex снимки и `mockup.html` с просьбой перечислить
  расхождения. Команда — `codex exec --skip-git-repo-check --ephemeral -s read-only -C <папка со
  снимками> -`; `codex.exe` лежит в
  `C:\Program Files\WindowsApps\OpenAI.Codex_*\app\resources\`. Существенное исправить.
- Контраст текста (`text`, `muted`, `faint` и акцентный текст на `surface`) — не ниже 4,5:1 для
  основного текста и 3:1 для крупного. Проверить расчётом в маленьком тесте
  `tests/test_theme.py::test_text_contrast_aa`.
- Финал: `.venv\Scripts\python.exe -m pytest -q` зелёный; запуск
  `.venv\Scripts\python.exe -m torrentclient` с настоящими данными тестового профиля
  (`APPDATA` во временную папку) — окно открывается, тема меняется на лету.

- [ ] **Шаг 1:** `tools/demo.py`, снимки. **Шаг 2:** сверка и правки. **Шаг 3:** проверка Codex и
  правки. **Шаг 4:** тест контраста. **Шаг 5:** коммит `style: match mockup, contrast checks, demo screenshots tool`.

---

### Task 17 (Задача 17): выпуск 0.3.0 — только после «да» владельца

- [ ] Показать владельцу снимки из задачи 16 и итог проверок. Спросить разрешение на `git push`
  и выпуск.
- [ ] После явного «да»: `git push`, затем `'y' | powershell -File build.ps1 -Release`.
- [ ] Проверка, которую владелец делает на своей машине: установленная 0.2.1 → «Проверить
  обновления» находит 0.3.0 → «Обновить сейчас». Программа перезапускается как «Воробей»;
  торренты, настройки и ассоциации на месте; в меню «Пуск» нет старого ярлыка «TorrentClient».
