# TorrentClient — план реализации

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Цель:** торрент-клиент для Windows на каждый день — без телеметрии, с кодом,
который легко проверить, и со скоростью не хуже qBittorrent.

**Архитектура:** пакет `torrentclient`. Вся работа с `libtorrent` сосредоточена
в `engine.py`. Это обычный Python-класс без Qt: интерфейс вызывает
`Engine.poll()` по `QTimer` и получает события. Хранение (`storage.py`,
`settings.py`), функции Windows (`winshell.py`) и единственный экземпляр
программы (`single_instance.py`) — отдельные модули с узкими интерфейсами.
Интерфейс на PySide6 лежит в `torrentclient/ui/`.

**Технологии:** Python 3.13, libtorrent 2.1.3, PySide6 6.12.1, pytest 9.2.0,
pytest-qt 4.5.0, PyInstaller 6.22.3, Inno Setup 6 (только для сборки установщика).

**Спецификация:** `docs/superpowers/specs/2026-12-06-torrent-client-design.md`.
Исполнитель читает её вместе с этим планом.

## Общие ограничения

- Windows 10/11 x64, без прав администратора. Программа пишет только в `%APPDATA%\TorrentClient\` и в `HKCU`. В `HKCU` — только по кнопке в настройках или по флажку установщика. Установщик ставит программу в `%LOCALAPPDATA%\Programs\TorrentClient`.
- Версия программы — `__version__ = "0.1.0"` в `torrentclient/__init__.py`, единственный источник версии.
- Python **3.13** в `.venv`: под 3.14 у libtorrent нет сборок. Python ставится командой `py install 3.13`, окружение создаётся командой `py -V:3.13 -m venv .venv`.
- Зависимости программы — только `libtorrent==2.1.3` и `PySide6==6.12.1`. Инструменты разработки: `pytest==9.2.0`, `pytest-qt==4.5.0`, `pyinstaller==6.22.3`.
- Модуль `libtorrent` импортируется **только** в `torrentclient/engine.py`.
- Запрещённые импорты внутри `torrentclient/`: `socket`, `urllib`, `http`, `ssl`, `requests`, `PySide6.QtNetwork` (кроме `QLocalServer`, `QLocalSocket`), `PySide6.QtWebEngine*`.
- Никаких обращений к сети, кроме BitTorrent: нет проверки обновлений, статистики, загрузки иконок или списков трекеров.
- Файлы удаляются только в Корзину. На диске без Корзины — только после второго, отдельного подтверждения.
- Программа представляется как libtorrent (стандартные `peer_fingerprint` и `user_agent`), чужие имена не подставляются.
- DHT-узлы для первого входа: `dht.libtorrent.org:25401,dht.transmissionbt.com:6881`.
- По умолчанию: DHT, PEX, UPnP и NAT-PMP включены, LSD выключен. Шифрование — «предпочитать».
- Интерфейс только на русском. Все строки для пользователя пишутся прямо в коде, на русском.
- Сообщения коммитов на английском, в конце каждого — строка `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Python-команды в шагах запускаются из корня репозитория через `.venv\Scripts\python`.

## Что проверить особо

1. **Повреждённые файлы состояния** (`settings.json` обрезан при выключении питания, битый `.resume`). Программа запускается, повреждённое пропускает (настройки берёт по умолчанию, плохой файл переименовывает в `*.bad`) и пишет об этом в журнал. Тесты в задачах 2 и 5.
2. **Один и тот же торрент добавлен дважды** (например, сначала файлом, потом magnet-ссылкой с тем же хешем). Появляется `AlreadyAddedError`, интерфейс показывает «Этот торрент уже есть в списке», ничего не падает. Тест в задаче 3.
3. **Папка недоступна или диск переполнен** (вынули флешку, нет прав на папку). Этот торрент получает состояние `error` с текстом ошибки, остальные продолжают работать. Тест в задаче 4.
4. **Кириллица и пробелы в именах файлов и путях.** Передача, возобновление и удаление в Корзину работают. Тесты в задачах 3 и 6.
5. **Аварийное завершение** (снятие задачи, отключение питания). После перезапуска торренты на месте, скачанное не перекачивается: данные возобновления сохраняются периодически, а не только при выходе. Тест в задаче 5.

---

### Task 1 (Задача 1): каркас проекта, форматирование, разбор аргументов, тест «нет сети»

**Файлы:**
- Создать: `pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `.gitignore`, `torrentclient/__init__.py`, `torrentclient/ui/__init__.py`, `torrentclient/ui/formatting.py`, `torrentclient/args.py`
- Тесты: `tests/test_formatting.py`, `tests/test_args.py`, `tests/test_no_network.py`

**Интерфейсы:**
- Создаёт:
  - `format_size(n: int) -> str`
  - `format_speed(bps: int) -> str`
  - `format_eta(seconds: int | None) -> str`
  - `format_ratio(r: float) -> str`
  - `@dataclass(frozen=True) class AddRequest: kind: Literal["file", "magnet"]; value: str`
  - `parse_args(argv: list[str]) -> list[AddRequest]`

- [ ] **Шаг 1: окружение.** Выполнить `py install 3.13` (если 3.13 ещё нет в `py -0p`), затем `py -V:3.13 -m venv .venv` и `.venv\Scripts\python -m pip install -r requirements-dev.txt`. В `requirements-dev.txt` первая строка `-r requirements.txt`, дальше инструменты с точными версиями. В `pyproject.toml` указать пакет `torrentclient`, `requires-python = ">=3.13,<3.14"` и `[tool.pytest.ini_options] testpaths = ["tests"]`. В `.gitignore`: `.venv/`, `dist/`, `build/`, `__pycache__/`, `*.spec`.
  Проверка: `.venv\Scripts\python -c "import libtorrent, PySide6; print(libtorrent.__version__)"` печатает `2.1.3`. Если импорт падает из-за DLL (OpenSSL), исправить и записать способ в README (задача 11).

- [ ] **Шаг 2: проверить API libtorrent 2.1.** В REPL убедиться, что существуют имена, на которые опирается план: `session`, `add_torrent_params`, `parse_magnet_uri`, `torrent_info`, `read_resume_data`, `write_resume_data_buf`, `read_session_params`, `write_session_params_buf`, `torrent_flags.auto_managed`, `torrent_flags.paused`, `torrent_handle.save_info_dict`, `state_update_alert`, `save_resume_data_alert`, `incoming_connection_alert`, `create_torrent`, `set_piece_hashes`. Если в 2.1 что-то переименовано, использовать новое имя, а интерфейсы `Engine` из плана не менять. Отличия записать в комментарий в начале `engine.py` (задача 3).

- [ ] **Шаг 3: написать падающие тесты форматирования.**

```python
def test_format_size():
    assert format_size(0) == "0 Б"
    assert format_size(1023) == "1023 Б"
    assert format_size(1536) == "1.5 КБ"
    assert format_size(6_549_825_126) == "6.1 ГБ"

def test_format_speed():
    assert format_speed(0) == "—"
    assert format_speed(8_598_323) == "8.2 МБ/с"

def test_format_eta():
    assert format_eta(None) == "—"
    assert format_eta(45) == "< 1 мин"
    assert format_eta(180) == "3 мин"
    assert format_eta(3_900) == "1 ч 5 мин"
    assert format_eta(183_600) == "2 д 3 ч"

def test_format_ratio():
    assert format_ratio(1.254) == "1.25"
```

Единицы считаются по основанию 1024. Дробная часть с одним знаком, а для байтов — целое число.

- [ ] **Шаг 4: написать падающие тесты аргументов.**

```python
def test_parse_args_file_and_magnet(tmp_path):
    f = tmp_path / "Фильм 2026.torrent"; f.write_bytes(b"d4:infod...e")
    reqs = parse_args(["prog", str(f), "MAGNET:?xt=urn:btih:" + "a" * 40])
    assert reqs == [AddRequest("file", str(f)), AddRequest("magnet", "MAGNET:?xt=urn:btih:" + "a" * 40)]

def test_parse_args_ignores_unknown(tmp_path):
    assert parse_args(["prog", str(tmp_path / "missing.torrent"), "--flag", "readme.txt"]) == []
```

Magnet распознаётся по префиксу `magnet:?` без учёта регистра. Файл принимается, только если он существует и его расширение `.torrent` (тоже без учёта регистра). `argv[0]` пропускается.

- [ ] **Шаг 5: написать тест «нет сети».** `test_no_forbidden_imports` разбирает `ast` каждого `.py` в `torrentclient/` и падает на любом импорте из списка «Запрещённые импорты» (раздел «Общие ограничения»). `test_libtorrent_only_in_engine` падает, если `libtorrent` импортирован где-то, кроме `torrentclient/engine.py`. Учитываются формы `import x`, `import x.y` и `from x import y`. Для `PySide6.QtNetwork` разрешены только имена `QLocalServer` и `QLocalSocket`.

- [ ] **Шаг 6:** запустить `.venv\Scripts\python -m pytest -v`. Ожидается: тесты форматирования и аргументов падают (`ImportError`), тесты «нет сети» проходят.

- [ ] **Шаг 7:** реализовать `formatting.py` и `args.py`.

- [ ] **Шаг 8:** запустить `.venv\Scripts\python -m pytest -v`. Ожидается: всё проходит.

- [ ] **Шаг 9:** закоммитить: `git commit -m "feat: project skeleton, formatting, argument parsing, no-network test"`.

---

### Task 2 (Задача 2): настройки и хранилище

**Файлы:**
- Создать: `torrentclient/settings.py`, `torrentclient/storage.py`
- Тесты: `tests/test_settings.py`, `tests/test_storage.py`

**Интерфейсы:**
- Создаёт:
  - `@dataclass class Settings`. Поля и значения по умолчанию:
    - `download_dir: str` = `str(Path.home() / "Downloads")`
    - `download_limit_kib: int = 0` (0 — без ограничения)
    - `upload_limit_kib: int = 0`
    - `listen_port: int = 0` (0 — выбрать при первом запуске)
    - `encryption: Literal["prefer", "require"] = "prefer"`
    - `enable_dht: bool = True`
    - `enable_lsd: bool = False`
    - `enable_upnp: bool = True` (управляет и UPnP, и NAT-PMP)
    - `close_to_tray: bool = True`
    - `max_active_downloads: int = 3`
    - `max_active_seeds: int = 3`
    - `max_active_total: int = 5`
    - `last_save_dir: str = ""`
  - `Settings.from_dict(d: dict) -> Settings` и `Settings.to_dict() -> dict`
  - `atomic_write(path: Path, data: bytes) -> None`
  - `default_root() -> Path` — возвращает `Path(os.environ["APPDATA"]) / "TorrentClient"`
  - `class Storage(root: Path)`. Методы и свойство:
    - `load_settings() -> Settings`
    - `save_settings(s: Settings) -> None`
    - `save_resume(tid: str, data: bytes) -> None`
    - `load_all_resume() -> list[tuple[str, bytes]]`
    - `save_torrent_file(tid: str, data: bytes) -> None`
    - `delete_torrent(tid: str) -> None` — удаляет `.resume` и `.torrent`
    - `save_session(data: bytes) -> None`
    - `load_session() -> bytes | None`
    - `logs_dir: Path`

  `tid` — шестнадцатеричная строка лучшего info-hash в нижнем регистре.

- [ ] **Шаг 1: написать падающие тесты.**

```python
def test_settings_roundtrip(tmp_path):
    st = Storage(tmp_path); s = Settings(upload_limit_kib=512, enable_lsd=True)
    st.save_settings(s); assert st.load_settings() == s

def test_settings_unknown_and_bad_types_fall_back():
    s = Settings.from_dict({"upload_limit_kib": "много", "encryption": "xor", "zzz": 1})
    assert s.upload_limit_kib == 0 and s.encryption == "prefer"

def test_corrupt_settings_file_renamed_and_defaults_used(tmp_path):
    (tmp_path / "settings.json").write_text('{"upload_lim', encoding="utf-8")
    assert Storage(tmp_path).load_settings() == Settings()
    assert (tmp_path / "settings.json.bad").exists()

def test_resume_roundtrip_and_delete(tmp_path):
    st = Storage(tmp_path); st.save_resume("ab" * 20, b"x"); st.save_torrent_file("ab" * 20, b"t")
    assert st.load_all_resume() == [("ab" * 20, b"x")]
    st.delete_torrent("ab" * 20); assert st.load_all_resume() == []

def test_atomic_write_leaves_no_temp_files(tmp_path):
    atomic_write(tmp_path / "a.json", b"1"); atomic_write(tmp_path / "a.json", b"2")
    assert [p.name for p in tmp_path.iterdir()] == ["a.json"]
```

  Тест повреждённого `.resume` относится к задаче 5: там решается, читается ли файл.

- [ ] **Шаг 2:** запустить `.venv\Scripts\python -m pytest tests/test_settings.py tests/test_storage.py -v`. Ожидается: тесты падают.

- [ ] **Шаг 3: реализовать.**
  - `atomic_write`: пишет во временный файл в той же папке, затем `os.replace`.
  - Раскладка файлов внутри `root` как в спецификации: `settings.json`, `resume/`, `torrents/`, `session.dat`, `logs/`.
  - Значение, у которого тип не совпадает с типом поля, заменяется значением по умолчанию.

- [ ] **Шаг 4:** запустить тесты. Ожидается: всё проходит.

- [ ] **Шаг 5:** закоммитить: `feat: settings and on-disk storage with atomic writes`.

---

### Task 3 (Задача 3): движок — сессия, добавление, состояние, передача файла

**Файлы:**
- Создать: `torrentclient/engine.py`
- Тесты: `tests/conftest.py` (фикстуры), `tests/test_engine_basic.py`

**Интерфейсы:**
- Использует: `Settings` и `Storage` (задача 2).
- Создаёт в `engine.py`:

```python
class AlreadyAddedError(Exception): tid: str

@dataclass(frozen=True)
class TorrentView:
    tid: str; name: str; total_size: int; progress: float  # 0..1
    state: Literal["metadata", "checking", "downloading", "seeding",
                   "paused", "queued", "error"]
    down_rate: int; up_rate: int; seeds: int; peers: int
    seeds_total: int; peers_total: int; eta: int | None; ratio: float
    added: int; save_path: str; error: str

@dataclass(frozen=True) class TorrentFinished: tid: str; name: str
@dataclass(frozen=True) class TorrentErrored: tid: str; message: str
@dataclass(frozen=True) class MetadataReceived: tid: str
@dataclass(frozen=True) class TorrentRemoved: tid: str
Event = TorrentFinished | TorrentErrored | MetadataReceived | TorrentRemoved

class Engine:
    def __init__(self, storage: Storage, settings: Settings,
                 overrides: dict | None = None) -> None
    def add_torrent_file(self, path: str, save_path: str, start: bool = True,
                         wanted: list[bool] | None = None) -> str
    def add_magnet(self, uri: str, save_path: str, start: bool = True) -> str
    def torrents(self) -> list[TorrentView]   # снимок, обновляется в poll()
    def poll(self) -> list[Event]
    def listen_port(self) -> int
    def connect_peer(self, tid: str, host: str, port: int) -> None
    def totals(self) -> tuple[int, int]       # (скорость ↓, скорость ↑)
    def dht_nodes(self) -> int
    def shutdown(self) -> None                # до задачи 5 только закрывает сессию
```

- [ ] **Шаг 1: фикстуры в `tests/conftest.py`.**
  - Фикстура `payload` создаёт в `tmp_path/"src"` папку `Сериал S01` с файлами `серия 1.bin` (300 КиБ) и `серия 2.bin` (200 КиБ) из случайных байтов и возвращает объект с полями `torrent: str` (путь к `.torrent`), `parent: Path` (папка `src`, где лежит `Сериал S01`), `file1_bytes: bytes`. Торрент собирается так: `create_torrent` → `set_piece_hashes` → `bencode(generate())`. Тестам можно импортировать `libtorrent`: правило «только в engine.py» действует только внутри `torrentclient/`.
  - `LOCAL = {"listen_interfaces": "127.0.0.1:0", "enable_dht": False, "enable_lsd": False, "enable_upnp": False, "enable_natpmp": False, "allow_multiple_connections_per_ip": True}` — переопределения для тестов без интернета.
  - `wait_until(pred, engine(s), timeout=30)` в цикле вызывает `poll()` у каждого движка, пока `pred()` не вернёт истину.

- [ ] **Шаг 2: написать падающие тесты.**

```python
def test_transfer_between_two_engines(tmp_path, payload):
    seed = Engine(Storage(tmp_path/"s"), Settings(), LOCAL)
    leech = Engine(Storage(tmp_path/"l"), Settings(), LOCAL)
    tid = seed.add_torrent_file(payload.torrent, str(payload.parent))
    assert leech.add_torrent_file(payload.torrent, str(tmp_path/"dl")) == tid
    leech.connect_peer(tid, "127.0.0.1", seed.listen_port())
    events = wait_until(lambda: leech.torrents()[0].state == "seeding", leech, seed)
    assert TorrentFinished(tid, "Сериал S01") in events
    assert (tmp_path/"dl"/"Сериал S01"/"серия 1.bin").read_bytes() == payload.file1_bytes

def test_duplicate_file_and_magnet_raise(tmp_path, payload):
    e = Engine(Storage(tmp_path), Settings(), LOCAL)
    tid = e.add_torrent_file(payload.torrent, str(tmp_path))
    with pytest.raises(AlreadyAddedError) as ei:
        e.add_magnet(f"magnet:?xt=urn:btih:{tid}", str(tmp_path))
    assert ei.value.tid == tid and len(e.torrents()) == 1

def test_magnet_starts_in_metadata_state(tmp_path):
    e = Engine(Storage(tmp_path), Settings(), LOCAL)
    e.add_magnet("magnet:?xt=urn:btih:" + "c" * 40 + "&dn=x", str(tmp_path)); e.poll()
    assert e.torrents()[0].state == "metadata"

def test_add_unchecked_file_not_downloaded(tmp_path, payload):  # wanted=[True, False]
    ...  # после завершения `серия 2.bin` отсутствует или пустая, `серия 1.bin` совпадает
```

- [ ] **Шаг 3:** запустить `.venv\Scripts\python -m pytest tests/test_engine_basic.py -v`. Ожидается: тесты падают.

- [ ] **Шаг 4: реализовать.** Значения, которые задаёт план:
  - Пакет настроек сессии собирается функцией `_settings_pack(s: Settings) -> dict` из `Settings`, а поверх применяются `overrides`. Значения:
    - `listen_interfaces` = `0.0.0.0:{port},[::]:{port}`. Если `listen_port == 0`, выбрать случайный порт из диапазона 49152–65000, записать его в настройки и сохранить их через `Storage`;
    - `enable_dht`, `enable_lsd`, `enable_upnp` и `enable_natpmp` — из настроек;
    - `dht_bootstrap_nodes` — строка из раздела «Общие ограничения»;
    - `out_enc_policy` и `in_enc_policy` = `enc_policy.enabled` для `prefer` и `enc_policy.forced` для `require`; `allowed_enc_level` = `enc_level.both`;
    - `download_rate_limit` и `upload_rate_limit` = KiB × 1024;
    - `active_downloads`, `active_seeds`, `active_limit` — из настроек;
    - `connections_limit` = 500, `unchoke_slots_limit` = 20 (значения по умолчанию в qBittorrent);
    - `alert_mask` = status | error | storage | port_mapping | peer (peer нужен для задачи 4).
  - Для каждого торрента: `max_connections` = 100, `max_uploads` = 4.
  - Флаги: `auto_managed`. Если `start=False`, добавить ещё `paused`.
  - Дубликат определяется до `add_torrent`: найти хеш через `find_torrent` или в своём словаре `tid → handle`.
  - `state` вычисляется из `torrent_status`:
    - нет метаданных → `metadata`;
    - флаг paused без auto_managed → `paused`;
    - флаг paused вместе с auto_managed → `queued`;
    - `checking_*` → `checking`;
    - `errc` не пустой → `error`;
    - `seeding` или `finished` → `seeding`;
    - иначе → `downloading`.
  - `eta` = (`total_wanted` − `total_wanted_done`) / скорость скачивания. Если скорость 0 или торрент уже скачан — `None`.
  - `ratio` = `all_time_upload` / max(`all_time_download`, 1).
  - `poll()` вызывает `post_torrent_updates()`, разбирает `pop_alerts()` и возвращает события. `TorrentFinished` выдаётся по `torrent_finished_alert` только для торрентов, которые ещё что-то докачивали. При запуске для уже скачанных торрентов событие не выдаётся.
  - Если торрент добавлен файлом, сохранить копию `.torrent` через `storage.save_torrent_file`.

- [ ] **Шаг 5:** запустить тесты. Ожидается: всё проходит. Отдельно запустить весь набор тестов: «нет сети» тоже должен проходить.

- [ ] **Шаг 6:** закоммитить: `feat: libtorrent engine with add, status and local transfer test`.

---

### Task 4 (Задача 4): движок — управление торрентами

**Файлы:**
- Изменить: `torrentclient/engine.py`
- Тесты: `tests/test_engine_control.py`

**Интерфейсы:**
- Использует: `Engine` и фикстуры из задачи 3.
- Создаёт в `Engine`:

```python
@dataclass(frozen=True) class FileView: index: int; path: str; size: int; progress: float; wanted: bool
@dataclass(frozen=True) class TrackerView: url: str; status: str
@dataclass(frozen=True) class PeerView: address: str; client: str; down_rate: int; up_rate: int; progress: float

def pause(self, tids: list[str]) -> None
def resume(self, tids: list[str]) -> None
def pause_all(self) -> None
def resume_all(self) -> None
def remove(self, tids: list[str]) -> dict[str, list[str]]   # tid → верхние пути на диске
def recheck(self, tids: list[str]) -> None
def files(self, tid: str) -> list[FileView]
def set_wanted(self, tid: str, wanted: list[bool]) -> None
def trackers(self, tid: str) -> list[TrackerView]
def peers(self, tid: str) -> list[PeerView]
def apply_settings(self, s: Settings) -> None
def has_incoming(self) -> bool
```

- [ ] **Шаг 1: написать падающие тесты.**
  - `test_pause_stays_paused_then_resume`: после `pause` и пяти `poll()` состояние `paused`, после `resume` — не `paused`. Это ловит частую ошибку: auto_managed-торрент без снятия флага сам возобновляется очередью.
  - `test_remove_returns_top_level_paths_and_emits_event`: `remove([tid])` возвращает `{tid: [str(dl/"Сериал S01")]}`. После `poll()` приходит `TorrentRemoved(tid)`, `torrents()` пуст, `.resume` и `.torrent` удалены из `Storage`. Файлы на диске остаются.
  - `test_set_wanted_after_add`: `files()` возвращает 2 элемента, оба `wanted`. После `set_wanted(tid, [True, False])` второй файл не `wanted`.
  - `test_recheck_existing_data_completes_without_download`: торрент добавлен на папку, где файлы уже лежат, и без пиров через `recheck` доходит до `seeding`.
  - `test_unwritable_save_path_errors_only_that_torrent`: `save_path` указывает внутрь существующего *файла*, поэтому папку создать нельзя. Состояние становится `error`, приходит `TorrentErrored` с непустым текстом, второй торрент продолжает работать.
  - `test_apply_settings_updates_limits`: после `apply_settings(Settings(download_limit_kib=100))` значение `download_rate_limit` в `session.get_settings()` равно `102400`. Проверить через закрытый атрибут сессии; для теста это допустимо.
  - `test_has_incoming_after_peer_connects`: в сценарии передачи из задачи 3 у раздающего `has_incoming()` становится `True`.

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать.**
  - `pause`: снять `auto_managed`, затем `pause()`. `resume`: поставить `auto_managed`, затем `resume()`.
  - `remove`: `session.remove_torrent(h)` без удаления файлов. Пути считаются как `save_path` плюс первый компонент каждого файла, без повторов.
  - `has_incoming`: флаг, который поднимается по первому `incoming_connection_alert` и не сбрасывается до перезапуска.
  - `set_wanted`: приоритет 4 для нужных файлов, 0 для ненужных.
  - Текст `PeerView.client` берётся из `peer_info.client`. Адрес выводится как `ip:port`.

- [ ] **Шаг 4:** запустить все тесты. Ожидается: всё проходит.

- [ ] **Шаг 5:** закоммитить: `feat: engine control: pause/resume, remove, recheck, file selection, settings`.

---

### Task 5 (Задача 5): движок — сохранение и восстановление

**Файлы:**
- Изменить: `torrentclient/engine.py`
- Тесты: `tests/test_engine_persistence.py`

**Интерфейсы:**
- Создаёт:
  - `Engine.__init__` теперь восстанавливает состояние сессии и все торренты из `Storage`.
  - `Engine.save_dirty() -> None` — запросить данные возобновления у торрентов с флагом `need_save_resume`.
  - `Engine.shutdown(timeout: float = 10.0) -> None` — запросить данные возобновления у всех торрентов, дождаться `save_resume_data_alert` или `save_resume_data_failed_alert` от каждого (не дольше `timeout`), сохранить состояние сессии и закрыть её.

- [ ] **Шаг 1: написать падающие тесты.**
  - `test_restart_restores_torrents_and_progress`: после полной загрузки вызвать `shutdown()`. Новый `Engine` на той же `Storage` сразу после `poll()` показывает тот же торрент в состоянии `seeding` с `progress == 1.0`, и полной перепроверки при этом нет.
  - `test_crash_without_shutdown_keeps_last_periodic_save`: после загрузки вызвать `save_dirty()` и `poll()` до прихода данных, потом не вызывать `shutdown()` (имитация «снятия задачи»). Новый `Engine` восстанавливает торрент.
  - `test_paused_state_survives_restart`.
  - `test_corrupt_resume_is_skipped_and_renamed`: рядом с правильным файлом положить `resume/<hex>.resume` с содержимым `b"garbage"`. Движок запускается, правильный торрент на месте, плохой файл переименован в `.resume.bad`.
  - `test_magnet_without_metadata_survives_restart`.

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать.**
  - Состояние сессии: `write_session_params_buf(session.session_state())`, при запуске — `session(read_session_params(buf))`, поверх — текущие настройки.
  - Сохранение: `save_resume_data(save_info_dict)` → по alert'у `write_resume_data_buf(alert.params)` → `storage.save_resume`.
  - Восстановление: `read_resume_data(bytes)`. Если не удалось — переименовать файл в `.bad` и записать в журнал.
  - `poll()` сам вызывает `save_dirty()` не чаще раза в 60 секунд.

- [ ] **Шаг 4:** запустить все тесты. Ожидается: всё проходит.

- [ ] **Шаг 5:** закоммитить: `feat: persist resume data and session state, survive crashes`.

---

### Task 6 (Задача 6): функции Windows — Корзина и ассоциации

**Файлы:**
- Создать: `torrentclient/winshell.py`
- Тесты: `tests/test_winshell.py`

**Интерфейсы:**
- Создаёт:
  - `has_recycle_bin(path: str) -> bool`
  - `move_to_recycle_bin(paths: list[str]) -> None` — при ошибке бросает `OSError`
  - `register_associations(exe_command: str, classes_key: str = r"Software\Classes") -> None`
  - `unregister_associations(classes_key: str = r"Software\Classes") -> None`
  - `associations_registered(exe_command: str, classes_key: str = r"Software\Classes") -> bool`
  - `open_default_apps_settings() -> None`
  - `launch_command() -> str` — для собранной программы `"<exe>" "%1"`, при запуске из исходников `"<pythonw.exe>" -m torrentclient "%1"`.

- [ ] **Шаг 1: написать падающие тесты.**
  - `test_recycle_bin_on_local_tmp`: `has_recycle_bin(str(tmp_path))` возвращает `True`.
  - `test_move_cyrillic_folder_to_recycle_bin`: папка `tmp_path/"Сериал S01"` с файлом исчезает после вызова. Восстановить её из Корзины тест не обязан.
  - `test_register_and_unregister_in_test_key`: используется `classes_key = r"Software\TorrentClientTest\Classes"`. Проверяется, что существуют ключи `TorrentClient.torrent\shell\open\command`, `.torrent\OpenWithProgids` со значением `TorrentClient.torrent`, `magnet` со значением `URL Protocol` и `magnet\shell\open\command`. Функция `associations_registered` возвращает `True`. После `unregister` всё под тестовым ключом удалено. В teardown удалить `HKCU\Software\TorrentClientTest` полностью.

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать** через `ctypes` и `winreg`.
  - `has_recycle_bin`: если `GetDriveTypeW(корень)` возвращает `DRIVE_REMOTE`, ответ `False`; иначе `True`, если `SHQueryRecycleBinW(корень)` вернул `S_OK`.
  - `move_to_recycle_bin`: `SHFileOperationW` с `FO_DELETE` и флагами `FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI`. Список путей передаётся одной строкой с разделителями `\0` и завершается двойным `\0`.
  - После регистрации вызвать `SHChangeNotify(SHCNE_ASSOCCHANGED)`.
  - `open_default_apps_settings`: `os.startfile("ms-settings:defaultapps")`.
  - `unregister` удаляет только свои ключи. Чужой `magnet`-обработчик не трогается: если команда в нём не наша, ключ остаётся как есть.

- [ ] **Шаг 4:** запустить тесты. Ожидается: всё проходит.

- [ ] **Шаг 5:** закоммитить: `feat: recycle bin deletion and per-user file associations`.

---

### Task 7 (Задача 7): единственный экземпляр и точка входа

**Файлы:**
- Создать: `torrentclient/single_instance.py`, `torrentclient/__main__.py`, `torrentclient/app_log.py`
- Тесты: `tests/test_single_instance.py`

**Интерфейсы:**
- Использует: `parse_args` и `AddRequest` (задача 1), `Storage` и `default_root` (задача 2), `register_associations`, `unregister_associations` и `launch_command` (задача 6).
- Создаёт:
  - `class SingleInstance(QObject)`:
    - `__init__(name: str)`;
    - `try_become_primary() -> bool`;
    - `send_to_primary(reqs: list[AddRequest]) -> bool`;
    - сигнал `received = Signal(list)` — приходит список `AddRequest`.
  - `server_name() -> str` — `"TorrentClient-" + getpass.getuser()`.
  - `setup_logging(logs_dir: Path) -> None` — `RotatingFileHandler`, файлы по 1 МБ, хранится 3 штуки.
  - `main() -> int` в `__main__.py`.
  - `run_service_command(argv: list[str], classes_key: str = r"Software\Classes") -> int | None` в `__main__.py`:
    - `--register-associations` → `register_associations(launch_command(), classes_key)`, вернуть 0;
    - `--unregister-associations` → `unregister_associations(classes_key)`, вернуть 0;
    - иначе вернуть `None`.

    Обе команды вызывает установщик (задача 11). Окно они не открывают и единственный экземпляр не трогают.

- [ ] **Шаг 1: написать падающие тесты** с `qtbot`.
  - `test_service_commands_register_and_unregister` (в `tests/test_single_instance.py`): `run_service_command(["prog", "--register-associations"], r"Software\TorrentClientTest\Classes") == 0`, затем `associations_registered(launch_command(), тот же ключ)` возвращает `True`. После `--unregister-associations` — `False`. `run_service_command(["prog", "x.torrent"])` возвращает `None`. В teardown удалить `HKCU\Software\TorrentClientTest`.
  - `test_second_instance_forwards_requests`: создаются два `SingleInstance` с уникальным именем на тест. Первый становится основным, второй — нет. `send_to_primary([AddRequest("magnet", "magnet:?xt=urn:btih:" + "d"*40)])` возвращает `True`, и `qtbot.waitSignal(first.received)` получает тот же список.
  - `test_stale_server_is_recovered`: после того как основной уничтожен без корректного закрытия, новый экземпляр всё равно становится основным (`QLocalServer.removeServer` перед `listen`).

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать.** Протокол обмена: JSON-список `[{"kind":…,"value":…}]` в UTF-8, соединение закрывается после отправки.
  - Порядок в `main()`:
    0. `run_service_command(sys.argv)`. Если вернул число — выйти с этим кодом.
    1. `QApplication`.
    2. `SingleInstance`. Если программа уже запущена — передать запросы основному экземпляру и выйти с кодом 0.
    3. `Storage(default_root())`, `setup_logging`.
    4. `Engine`.
    5. `MainWindow` (задача 8).
    6. Обработать запросы из `argv`.
    7. `app.exec()`.
    8. `engine.shutdown()`.
  - До задачи 8 вместо окна используется пустое окно-заглушка.
  - Необработанные исключения пишутся в журнал (`sys.excepthook`) и показываются в `QMessageBox`; наружу ничего не отправляется.

- [ ] **Шаг 4:** запустить тесты, затем вручную выполнить `.venv\Scripts\python -m torrentclient`. Ожидается: тесты проходят, окно-заглушка открывается, в `%APPDATA%\TorrentClient\logs\` появляется журнал. Повторный запуск с magnet-ссылкой в аргументе передаёт её первому экземпляру (видно в журнале) и сразу завершается.

- [ ] **Шаг 5:** закоммитить: `feat: single instance forwarding and application entry point`.

---

### Task 8 (Задача 8): главное окно — таблица, подробности, строка состояния

**Файлы:**
- Создать: `torrentclient/ui/torrent_model.py`, `torrentclient/ui/main_window.py`, `torrentclient/ui/details.py`
- Тесты: `tests/test_torrent_model.py`, `tests/test_main_window.py`

**Интерфейсы:**
- Использует: `Engine`, `TorrentView` и события (задачи 3–5), функции форматирования (задача 1).
- Создаёт:
  - `class TorrentTableModel(QAbstractTableModel)`:
    - `update(views: list[TorrentView]) -> None`;
    - `tid_at(row: int) -> str`;
    - `SORT_ROLE = Qt.UserRole + 1`.
  - Колонки по порядку: «Имя», «Размер», «Готово», «Состояние», «↓», «↑», «Сиды/Пиры», «Осталось», «Рейтинг», «Добавлен».
  - `STATE_TEXT = {"metadata": "Метаданные", "checking": "Проверка", "downloading": "Загрузка", "seeding": "Раздача", "paused": "Пауза", "queued": "В очереди", "error": "Ошибка"}`.
  - `class MainWindow(QMainWindow)`:
    - `__init__(engine: Engine, storage: Storage, settings: Settings)`;
    - `handle_requests(reqs: list[AddRequest]) -> None` — обработку подключает задача 9;
    - `selected_tids() -> list[str]`.

- [ ] **Шаг 1: написать падающие тесты.**
  - `test_model_update_preserves_rows_and_emits_data_changed`: обновление существующих строк выдаёт `dataChanged`, а не `modelReset`; новая строка выдаёт `rowsInserted`; исчезнувшая — `rowsRemoved`. Это нужно, чтобы выделение не сбрасывалось каждую секунду.
  - `test_model_display_values`: строка из `TorrentView` с размером 6 549 825 126 и `state="downloading"` даёт «6.1 ГБ» и «Загрузка». «Сиды/Пиры» выглядит как `"41 (120)/12 (30)"`. `SORT_ROLE` для колонки размера возвращает число.
  - `test_main_window_shows_torrent_and_status_bar` (с `qtbot` и движком на `LOCAL`): после добавления торрента и одного срабатывания таймера в таблице одна строка. В строке состояния есть «↓», «↑» и «Входящих подключений нет».

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать.** Компоновка — по эскизу из спецификации.
  - `QTimer` с интервалом 1000 мс вызывает `engine.poll()`, затем `model.update(engine.torrents())`, затем обновляет панель подробностей для выделенного торрента и строку состояния.
  - Колонку «Готово» рисует делегат с прогресс-баром.
  - `QSortFilterProxyModel` сортирует по `SORT_ROLE`.
  - Выделение строк множественное.
  - Панель подробностей:
    - «Общее»: путь, размер, хеш, ошибка;
    - «Файлы»: дерево с галочками → `engine.set_wanted`;
    - «Трекеры» и «Пиры»: таблицы только для чтения.
  - Строка состояния показывает:
    - скорости и лимиты;
    - индикатор «Порт открыт» или «Входящих подключений нет». У второго варианта всплывающая подсказка: «Скорость может быть ниже. Включите UPnP на роутере или пробросьте порт {port} вручную.»;
    - «DHT: N узлов».
  - Кнопки панели инструментов и пункты меню пока подключены только к паузе и продолжению. Остальное подключает задача 9.

- [ ] **Шаг 4:** запустить тесты и вручную открыть программу. Ожидается: тесты проходят, окно соответствует эскизу.

- [ ] **Шаг 5:** закоммитить: `feat: main window with torrent table, details and status bar`.

---

### Task 9 (Задача 9): добавление и удаление торрентов, перетаскивание, контекстное меню

**Файлы:**
- Создать: `torrentclient/ui/add_dialog.py`, `torrentclient/ui/remove_flow.py`
- Изменить: `torrentclient/ui/main_window.py`
- Тесты: `tests/test_add_dialog.py`, `tests/test_remove_flow.py`

**Интерфейсы:**
- Использует: `Engine.add_*`, `remove`, `recheck`, `AlreadyAddedError`, `TorrentRemoved` (задачи 3–4); `has_recycle_bin`, `move_to_recycle_bin` (задача 6).
- Создаёт:
  - `class AddTorrentDialog(QDialog)`:
    - `__init__(request: AddRequest, default_dir: str, file_list: list[tuple[str, int]] | None)`;
    - `result_values() -> tuple[str, bool, list[bool] | None]` — папка, «Начать сразу», выбор файлов.
  - `read_torrent_files(path: str) -> list[tuple[str, int]]` — живёт в `engine.py`, потому что использует libtorrent.
  - `class RemoveFlow`:
    - `__init__(engine, parent_widget, ask=..., warn=...)` — `ask` и `warn` подставляются в тестах;
    - `start(tids: list[str]) -> None`;
    - `on_event(ev) -> None`.

- [ ] **Шаг 1: написать падающие тесты.**
  - `test_add_dialog_for_file_returns_selection`: два файла, вторая галочка снята, итог — `(dir, True, [True, False])`.
  - `test_add_dialog_for_magnet_has_no_file_tree`: третий элемент результата — `None`.
  - `test_remove_without_files_keeps_disk`: `ask` возвращает «не удалять файлы» → `engine.remove` вызван, `move_to_recycle_bin` не вызван.
  - `test_remove_with_files_waits_for_event_then_recycles`: файлы в Корзину перемещаются только после события `TorrentRemoved(tid)`, не раньше. Если `move_to_recycle_bin` бросил `PermissionError`, через 1 секунду делается одна повторная попытка. Если и она не удалась, показывается предупреждение с путями.
  - `test_remove_on_drive_without_recycle_bin_needs_second_confirmation`: `has_recycle_bin` подменён на `False`. Если второе подтверждение отклонено, файлы остаются на месте, а торрент всё равно убран. Если подтверждение получено, файлы удаляются через `shutil.rmtree` или `os.remove`. Это единственное место программы, где файлы удаляются безвозвратно.

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать** и подключить в `MainWindow`.
  - Кнопки «+ Файл» (`QFileDialog`, фильтр `*.torrent`), «+ Magnet» (`QInputDialog`; если в буфере обмена magnet-ссылка, подставить её), «Удалить».
  - Пункты контекстного меню: «Продолжить», «Пауза», «Удалить», «Проверить файлы», «Открыть папку» (`os.startfile(save_path)`).
  - Перетаскивание `.torrent` в окно.
  - `handle_requests` открывает диалог по очереди для каждого запроса.
  - Если `AlreadyAddedError`, показать «Этот торрент уже есть в списке» и выделить его строку.
  - Выбранная папка сохраняется в `settings.last_save_dir`. По умолчанию диалог предлагает `last_save_dir`, а если его нет — `download_dir`.
  - Окно подтверждения удаления: «Удалить N торрент(ов) из списка?» с флажком «Удалить скачанные файлы (в Корзину)», по умолчанию выключен.
  - Текст второго подтверждения: «На этом диске нет Корзины, файлы будут удалены навсегда. Удалить?»

- [ ] **Шаг 4:** запустить тесты, затем вручную добавить `.torrent` и magnet-ссылку и удалить торрент с файлами. Ожидается: тесты проходят, файлы оказываются в Корзине.

- [ ] **Шаг 5:** закоммитить: `feat: add and remove torrents, drag-and-drop, context menu`.

---

### Task 10 (Задача 10): настройки, трей, уведомления

**Файлы:**
- Создать: `torrentclient/ui/settings_dialog.py`, `torrentclient/ui/tray.py`
- Изменить: `torrentclient/ui/main_window.py`
- Тесты: `tests/test_settings_dialog.py`, `tests/test_tray.py`

**Интерфейсы:**
- Использует: `Settings`, `Storage.save_settings`, `Engine.apply_settings`, `pause_all`, `resume_all`, `TorrentFinished`, а также `register_associations`, `associations_registered`, `open_default_apps_settings`, `launch_command`.
- Создаёт:
  - `class SettingsDialog(QDialog)`: `__init__(s: Settings)`, `value() -> Settings`.
  - `class Tray(QObject)`: `__init__(window, engine)`, `notify_finished(name: str) -> None`.
  - `show_speed_limit_menu(...)` в `main_window.py` для быстрого изменения лимита из строки состояния.

- [ ] **Шаг 1: написать падающие тесты.**
  - `test_settings_dialog_roundtrip`: диалог, открытый с `Settings(upload_limit_kib=512, enable_lsd=True, encryption="require")`, без изменений возвращает то же самое.
  - `test_settings_dialog_rejects_bad_port`: порт вне диапазона 1024–65535 не принимается, кнопка «OK» неактивна.
  - `test_close_to_tray_hides_window`: если `close_to_tray=True`, `closeEvent` прячет окно и игнорирует событие. Если `False` — программа завершается.
  - `test_finished_event_shows_notification`: событие `TorrentFinished` вызывает `tray.notify_finished("Сериал S01")`.

- [ ] **Шаг 2:** запустить тесты. Ожидается: падают.

- [ ] **Шаг 3: реализовать.**
  - Поля настроек — все поля `Settings`, кроме `last_save_dir`.
  - Кнопка «Открывать .torrent и magnet этой программой»:
    1. `register_associations(launch_command())`;
    2. сообщение: «Готово. Если .torrent-файлы открываются другой программой, Windows попросит выбрать приложение — выберите TorrentClient.»;
    3. `open_default_apps_settings()`.
  - После «OK»: `storage.save_settings` и `engine.apply_settings`. Если изменился порт, предупредить, что он применится после перезапуска; либо применить сразу через `listen_interfaces` — на усмотрение исполнителя.
  - Трей:
    - подсказка «↓ … ↑ …» обновляется по тому же таймеру;
    - меню: «Открыть», «Приостановить всё», «Продолжить всё», «Выход»;
    - двойной клик открывает окно.
  - «Выход» из трея и из меню окна вызывает `QApplication.quit()`. Корректное закрытие движка выполняет `main()` (задача 7).
  - Уведомление: `QSystemTrayIcon.showMessage("Загрузка завершена", name)`.
  - Значок программы: простой SVG в `torrentclient/ui/icon.svg` (нарисовать самостоятельно) и `.ico` для сборки, сгенерированный из него в задаче 11.

- [ ] **Шаг 4:** запустить тесты и проверить вручную: трей, лимиты, регистрацию ассоциаций, клик по magnet-ссылке в браузере. Ожидается: всё работает.

- [ ] **Шаг 5:** закоммитить: `feat: settings dialog, tray and completion notifications`.

---

### Task 11 (Задача 11): сборка, установщик, README, итоговая проверка

**Файлы:**
- Создать: `build.ps1`, `installer/TorrentClient.iss`, `README.md`, `torrentclient/ui/icon.ico`
- Изменить: `.gitignore` при необходимости

**Интерфейсы:**
- Использует: `__version__` (задача 1); команды `--register-associations` и `--unregister-associations` (задача 7).

- [ ] **Шаг 1: поставить Inno Setup 6 — только для сборки.** Если `ISCC.exe` не найден ни в `PATH`, ни в `%LOCALAPPDATA%\Programs\Inno Setup 6`, ни в `C:\Program Files (x86)\Inno Setup 6`, попросить владельца поставить Inno Setup 6. Варианты:
  - `choco install innosetup` из PowerShell, запущенного от администратора;
  - официальный установщик с jrsoftware.org, вариант «Install for me only».

  Самостоятельно этого не делать, потому что нужно согласие владельца на установку программы. Проверка: `ISCC.exe /?` печатает версию 6.x.

- [ ] **Шаг 2: `build.ps1`.**
  - Команда сборки программы: `.venv\Scripts\pyinstaller --noconfirm --onedir --windowed --name TorrentClient --icon torrentclient\ui\icon.ico --collect-binaries libtorrent torrentclient\__main__.py`.
  - После сборки проверить, что `dist\TorrentClient\TorrentClient.exe` существует.
  - Режим `--onefile` не использовать.
  - Если `__main__.py` с относительными импортами не запускается как точка входа, сделать `run.py` в корне, который вызывает `torrentclient.__main__.main()`.
  - Затем прочитать версию из `torrentclient/__init__.py` и вызвать `ISCC.exe /DAppVersion=<версия> installer\TorrentClient.iss`. Результат — `dist\TorrentClient-Setup-<версия>.exe`.
  - Ключ `-NoInstaller` собирает только папку программы.

- [ ] **Шаг 3: `installer/TorrentClient.iss`.** Значения, которые задаёт план:
  - `AppId` — фиксированный GUID, сгенерированный один раз. Менять его нельзя, иначе обновление поверх перестанет работать.
  - Основные параметры: `AppName=TorrentClient`, `AppVersion={#AppVersion}`, `PrivilegesRequired=lowest`, `DefaultDirName={autopf}\TorrentClient` (при `lowest` это `%LOCALAPPDATA%\Programs\TorrentClient`), `DisableProgramGroupPage=yes`, `CloseApplications=yes`, `OutputDir=..\dist`, `OutputBaseFilename=TorrentClient-Setup-{#AppVersion}`, `SetupIconFile` и `UninstallDisplayIcon` — значок программы, `WizardStyle=modern`.
  - Язык: `Languages` — `Russian` (`compiler:Languages\Russian.isl`).
  - `[Files]`: всё из `..\dist\TorrentClient\*` с флагами `recursesubdirs ignoreversion`.
  - `[Tasks]`:
    - `desktopicon` — «Создать ярлык на рабочем столе», по умолчанию выключен (`Flags: unchecked`);
    - `associate` — «Открывать .torrent и magnet-ссылки этой программой», по умолчанию включён.
  - `[Icons]`: ярлык в «Пуск» всегда, на рабочем столе — по задаче `desktopicon`.
  - `[Run]`:
    - `TorrentClient.exe --register-associations` с `Tasks: associate` и `Flags: runhidden waituntilterminated`;
    - «Запустить TorrentClient» с `Flags: nowait postinstall skipifsilent`.
  - `[UninstallRun]`: `TorrentClient.exe --unregister-associations` с `Flags: runhidden waituntilterminated` и `RunOnceId: "UnregisterAssoc"`.
  - `[Code]`: в `CurUninstallStepChanged` на шаге `usPostUninstall` спросить `MsgBox`: «Удалить настройки и список загрузок? Скачанные файлы останутся на месте.» Кнопки «Да» и «Нет», по умолчанию «Нет». Если ответ «Да», вызвать `DelTree(ExpandConstant('{userappdata}\TorrentClient'), True, True, True)`. Скачанные файлы не трогаются ни в каком случае.
  - Установщик не обращается к сети: никаких `[Code]`-загрузок, в том числе плагинов скачивания.

- [ ] **Шаг 4: проверить установщик вручную.**
  1. Выполнить `powershell -File build.ps1`.
  2. Запустить `dist\TorrentClient-Setup-0.1.0.exe`. Ожидается: запроса прав администратора нет; программа появилась в «Пуск» и в «Параметры → Приложения»; двойной клик по `.torrent` открывает диалог добавления; ссылка magnet в браузере открывает программу.
  3. Повторно установить поверх с работающей программой. Ожидается: предложение закрыть программу, после установки загрузки и настройки на месте.
  4. Удалить с ответом «Нет». Ожидается: папка программы удалена, `%APPDATA%\TorrentClient` и скачанные файлы на месте, ассоциации сняты.

- [ ] **Шаг 5: `README.md` на русском.**
  - Как установить: запустить `TorrentClient-Setup-<версия>.exe`. Если появится «Система Windows защитила ваш компьютер» — нажать «Подробнее» → «Выполнить в любом случае»; это из-за отсутствия цифровой подписи. Как обновить (новый установщик поверх) и как удалить.
  - Для разработки: установка Python 3.13 и окружения, запуск из исходников, тесты, сборка, установка Inno Setup.
  - Как перенести загрузки из старого клиента: добавить торрент, указать папку с уже скачанным, «Проверить файлы».
  - Раздел «Как убедиться, что программа не ходит в сеть сверх нужного»:
    - тест `tests/test_no_network.py`;
    - `libtorrent` используется только в `engine.py`;
    - в «Мониторе ресурсов» Windows на вкладке «Сеть» видны только соединения с пирами, трекерами, DHT и роутером.

- [ ] **Шаг 6: итоговая проверка.**
  - `.venv\Scripts\python -m pytest -v` — все тесты проходят.
  - Вручную проверить скорость, используя программу, установленную установщиком: одна и та же популярная открытая раздача (например, свежий образ Ubuntu) скачивается по очереди этой программой и qBittorrent при одинаковых лимитах. Скорости записать в описание PR. Если наша программа заметно медленнее (больше чем на 20 % по средней скорости за первые 3 минуты), сравнить настройки сессии с qBittorrent и исправить до слияния.

- [ ] **Шаг 7:** закоммитить: `build: PyInstaller build, Inno Setup installer and README`.
