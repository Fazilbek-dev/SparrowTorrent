# Sparrow Torrent и 11 языков (0.4.0): план реализации

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Цель:** программа называется «Sparrow Torrent» и говорит на 11 языках. Язык выбирается в
настройках и меняется сразу. Числа, единицы и склонения следуют правилам языка. Описание
изменений в окне обновления приходит на языке пользователя. README, журнал изменений и
страница выпуска переведены. Обновление с 0.3.1 сохраняет русский язык.

**Архитектура:**
- Новый пакет `torrentclient/i18n/` — словари (`ru.py` исходный и 10 переводов) и выбор
  текущего языка. Текст берётся в момент показа через `t("ключ", ...)`, а не из констант,
  поэтому смена языка не требует перезапуска.
- У окон с постоянными надписями есть `retranslate()`. Карточки, фильтры и строка
  состояния перерисовываются каждую секунду и подхватывают язык сами.
- `formatting.py` берёт разделитель, единицы и шаблоны времени из словаря текущего языка.
- Выпуск публикует `release-notes.<код>.md` для каждого языка; программа берёт свой.

**Технологии:** Python 3.13, PySide6 6.12.1 (QLocale, QTranslator), libtorrent 2.1.3,
pytest/pytest-qt, Inno Setup 6, gh.

**Спецификация:** `docs/superpowers/specs/2026-12-07-sparrow-torrent-languages-design.md`.
Она ссылается на «Словарь» `docs/superpowers/specs/2026-12-07-vorobey-redesign-design.md`
(простые слова без жаргона). Где план и спецификация расходятся, права спецификация.

## Общие ограничения

- Все ограничения из `docs/superpowers/plans/2026-12-07-vorobey-redesign.md` («Общие
  ограничения») остаются в силе. Главное из них:
  - внутренние имена **не меняются**: `torrentclient`, `TorrentClient.exe`,
    `TorrentClient-Setup-<версия>.exe`, `AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}`,
    мьютекс `TorrentClientRunning`, папки `%APPDATA%\TorrentClient`,
    `%LOCALAPPDATA%\TorrentClient`, `{autopf}\TorrentClient`, ProgID
    `TorrentClient.torrent`, User-Agent, репозиторий, `update_check._FILE_RE`;
  - зависимости — только `libtorrent` и `PySide6`; сеть — только BitTorrent и обновления с
    github.com;
  - тесты не трогают реестр, Корзину и системную тему, Qt-тесты идут offscreen
    (`tests/conftest.py`);
  - `build.ps1` и `installer/TorrentClient.iss` остаются в UTF-8 с BOM.
- `APP_NAME = "Sparrow Torrent"` — одинаково на всех языках.
- Коды языков и подписи в списке (на своём языке): `ru` «Русский», `en` «English»,
  `es` «Español», `pt` «Português (Brasil)», `fr` «Français», `de` «Deutsch», `tr` «Türkçe»,
  `uk` «Українська», `uz` «O‘zbekcha», `zh` «简体中文», `ja` «日本語». Порядок списка — этот.
- `Settings.language`: `"system"` или код. В `settings.json` нет ключа → `"ru"` (это
  обновление с 0.3.x). Файла нет → `"system"`.
- «Как в Windows»: первый элемент `QLocale.system().uiLanguages()`, который распознаётся.
  `zh-Hans*`, `zh-CN`, `zh-SG` → `zh`. `zh-Hant*`, `zh-TW`, `zh-HK`, `zh-MO` → `en` (дальше
  не ищем). `pt-*` → `pt`. `uz-*` → `uz`. Иначе — по первой части кода. Ничего → `en`.
- Числа — таблица «Числа» спецификации. Неразрывный пробел перед единицей. Двоичные единицы
  и правила округления — как сейчас.
- Склонения: `ru`, `uk` — три формы (1 / 2–4 / 5+, исключения 11–14). `en`, `es`, `pt`, `de` —
  две (1 / иначе). `fr` — две (0 и 1 / иначе). `tr`, `uz`, `zh`, `ja` — одна.
- Переводы — простым языком, без жаргона на главном экране. В каждом словаре свой
  `FORBIDDEN`. В китайском запрещено 做种, разрешено 种子.
- Журнал программы (`log.*`) остаётся на русском.
- Коммиты — на английском, в конце `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  `git push`, `build.ps1 -Release`, `gh release` — только после явного «да» владельца.

## Что проверить особо

1. **Обновление с 0.3.1 при английской Windows.** В `settings.json` нет `language` → русский,
   а не английский. Тест — в задаче 5.
2. **Длинные переводы.** Немецкий и французский не должны вылезать за край. Минимальная
   ширина главного окна (≤ 800 px) и окна настроек (≤ 800 px) — на каждом из 11 языков. Тест
   — в задаче 6, снимки — в задаче 10.
3. **Смена языка во время работы.** Идёт проверка или скачивание обновления, удаление в
   Корзину ждёт повтора: `retranslate()` ничего из этого не прерывает и не создаёт заново.
   Тест — в задаче 5.
4. **Ключа нет в словаре языка** (например, добавят новый текст и забудут перевести). Берётся
   английский, потом русский; никогда не пустая строка и не исключение. Тест — в задаче 1.
5. **Числа на границах:** 0, 1, 11, 21, 111 в `ru`/`uk`; 0 и 1 во `fr`; «%63» в `tr`;
   разделитель в `en`/`ja`. Тесты — в задаче 3.

---

### Task 1 (Задача 1): ядро переводов

**Файлы:**
- Создать: `torrentclient/i18n/__init__.py`, `torrentclient/i18n/ru.py`
- Тесты: `tests/test_i18n.py`

**Интерфейсы:**
- Словарь языка — модуль с:
  - `NAME: str` — подпись в списке;
  - `TEXTS: dict[str, str]` — ключ → текст, подстановки через `{имя}`;
  - `PLURALS: dict[str, tuple[str, ...]]` — ключ → формы слова;
  - `plural_index(n: int) -> int`;
  - `NUMBERS` — словарь: `decimal`, `units` (6 штук, от байт до ПБ), `speed` (шаблон
    `"{size}/с"`), `bits` (шаблон `"≈ {n} Мбит/с"`), `percent` (шаблон `"{n} %"`),
    `eta` (шаблоны для `s`, `ms`, `hms`, `dh`);
  - `FORBIDDEN: tuple[str, ...]`.
- `i18n.LANGUAGES: tuple[str, ...]` — коды по порядку из «Общих ограничений». На этой
  задаче загружается только `ru`; отсутствующий модуль языка не ошибка до задачи 4.
- `i18n.current() -> str`, `i18n.set_language(code: str) -> None` (неизвестный код →
  `ValueError`).
- `i18n.t(key: str, **kwargs) -> str` — текст текущего языка. Ключа нет → английский → русский.
  Нет и там → `KeyError` (это ошибка программиста, тест полноты её ловит).
- `i18n.tp(key: str, n: int, **kwargs) -> str` — форма по числу, подстановка `{n}` и прочего.
- `i18n.numbers() -> dict`, `i18n.forbidden() -> tuple[str, ...]`.
- `i18n.resolve_system(ui_languages: list[str]) -> str` — правила «Как в Windows».
- Ключи — латиницей с точками: `state.downloading`, `filter.all`, `menu.copy_magnet`,
  `settings.dir`… Разметку выбирает исполнитель, но одна схема на весь проект.

- [ ] **Шаг 1: падающие тесты**

```python
def test_t_formats_and_falls_back(monkeypatch):
    i18n.set_language("ru")
    assert i18n.t("app.title") == "Sparrow Torrent"
    monkeypatch.setitem(i18n._catalog("ru").TEXTS, "test.only_ru", "только {x}")
    i18n.set_language("ru")
    assert i18n.t("test.only_ru", x="ру") == "только ру"

def test_ru_plural_forms():
    i18n.set_language("ru")
    got = [i18n.tp("people.count", n) for n in (0, 1, 2, 5, 11, 21, 22, 25, 111)]
    assert got == ["Подключено 0 человек", "Подключён 1 человек", "Подключено 2 человека",
                   "Подключено 5 человек", "Подключено 11 человек", "Подключён 21 человек",
                   "Подключено 22 человека", "Подключено 25 человек", "Подключено 111 человек"]

@pytest.mark.parametrize("ui,code", [
    (["ru-RU", "en-US"], "ru"), (["de-DE"], "de"), (["pt-PT"], "pt"), (["zh-Hans-CN"], "zh"),
    (["zh-TW", "ja-JP"], "en"), (["uz-Latn-UZ"], "uz"), (["ko-KR", "fr-FR"], "fr"),
    (["ko-KR"], "en"), ([], "en")])
def test_resolve_system(ui, code):
    assert i18n.resolve_system(ui) == code
```

  Плюс: `set_language("xx")` → `ValueError`; ключ, которого нет нигде, → `KeyError`.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: i18n core with Russian catalog`.

---

### Task 2 (Задача 2): все видимые тексты — через словарь (только русский, поведение не меняется)

**Файлы:**
- Изменить: `torrentclient/i18n/ru.py`, `torrentclient/ui/wording.py`, `torrentclient/ui/*.py`
  с видимыми строками (`main_window`, `remove_flow`, `update_flow`, `tray`, `status_bar`,
  `sidebar`, `torrent_list`, `details`, `add_dialog`, `settings_dialog`, `torrent_actions`,
  `widgets`), `torrentclient/disk.py`, `torrentclient/__main__.py`,
  `torrentclient/single_instance.py`, `torrentclient/engine.py` (`AlreadyAddedError`),
  `torrentclient/winshell.py` (ошибки Корзины), `torrentclient/updater.py` и
  `torrentclient/update_check.py` (только если их текст виден пользователю — проверить по
  `update_flow`)
- Тесты: `tests/test_i18n_coverage.py` (новый), существующие тесты — без изменения ожиданий

**Решения:**
- Константы `wording.py` (`STATE_LABEL`, `FILTER_LABEL`, `SETTINGS_*`, `ADD_*`…) заменяются
  функциями, которые читают `t()` при вызове. Вызывающий код берёт текст в момент показа.
  Сохранять старые имена-константы нельзя: они замораживают язык при импорте.
- Составные функции (`status_line`, `size_line`, `error_text`, `remaining`, `people`,
  `files_summary`, `selected_text`, `added_text`, `ratio_text`, `free_space_text`,
  `subfolder_text`) остаются в `wording.py` и строятся из ключей.
- `forbidden_words(text)` и `EXPERT_TEXTS` работают со словарём текущего языка.
- Сообщения, которые показываются до создания окна (`__main__`, `single_instance`), — тоже
  через `t()`. Язык для них выставляется в задаче 5; до неё — русский.
- Строки журнала (`log.debug/info/warning/error/exception`) и докстринги не трогаются.

- [ ] **Шаг 1: падающий тест** `tests/test_i18n_coverage.py`. Обходит `ast` всех `.py` в
  `torrentclient/`, кроме `torrentclient/i18n/`. Строковые константы с кириллицей разрешены
  только как докстринги и как аргументы вызовов `log.*` / `logging.*`. Найдено что-то ещё —
  тест падает со списком «файл:строка».
- [ ] **Шаг 2:** прогон → FAIL (видно, что осталось).
- [ ] **Шаг 3:** перенести тексты, поправить вызовы.
- [ ] **Шаг 4:** весь набор зелёный **без изменения ожиданий существующих тестов** (тексты
  те же). Если тест сравнивал с константой из `wording`, он переходит на `t()`/функцию.
- [ ] **Шаг 5:** коммит `refactor: all visible texts come from the i18n catalog`.

---

### Task 3 (Задача 3): числа по языку

**Файлы:**
- Изменить: `torrentclient/ui/formatting.py`, `torrentclient/i18n/ru.py` (`NUMBERS`)
- Тесты: `tests/test_formatting.py`

**Интерфейсы:**
- Подписи функций `formatting` не меняются. Разделитель, единицы, шаблоны скорости, бит,
  процента и времени берутся из `i18n.numbers()`.
- Слово «из» в `format_size_pair` — ключ `size.of`.
- Дата в «Добавлен: …» (`wording.added_text`) — `QLocale(<язык>).toString(QDateTime,
  QLocale.FormatType.ShortFormat)`; для `ru` результат должен совпасть с нынешним
  «07.12.2026 14:05» (если `QLocale` даёт иначе — для `ru` оставить нынешний шаблон).
- `plural` из `formatting` уходит, всем пользоваться `i18n.tp`.
- В тестах этой задачи `en`, `fr`, `de`, `ja`, `tr`, `uk` подставляются **тестовыми
  словарями** с одним `NUMBERS` (фикстура подменяет загрузку). Настоящие словари появятся в
  задачах 4 и 6. Тест задачи 6 сверит, что настоящие `NUMBERS` совпадают с этими значениями.

- [ ] **Шаг 1: падающие тесты**

```python
@pytest.mark.parametrize("lang,size,speed,bits,eta,pct", [
    ("ru", f"5,7{N}ГБ", f"4,0{N}МБ/с", f"≈{N}32{N}Мбит/с", f"10{N}мин 23{N}с", f"63{N}%"),
    ("en", f"5.7{N}GB", f"4.0{N}MB/s", f"≈{N}32{N}Mbit/s", f"10{N}min 23{N}s", f"63{N}%"),
    ("fr", f"5,7{N}Go", f"4,0{N}Mo/s", f"≈{N}32{N}Mbit/s", None, None),
    ("de", f"5,7{N}GB", f"4,0{N}MB/s", None, None, None),
    ("tr", None, None, None, None, f"%63"),
    ("uk", f"5,7{N}ГБ", None, f"≈{N}32{N}Мбіт/с", None, None),
    ("ja", f"5.7{N}GB", f"4.0{N}MB/s", None, None, None)])
def test_numbers_follow_language(lang, size, speed, bits, eta, pct, catalogs): ...
    # проверяются только не-None значения: format_size(6_120_328_396), format_speed(4_194_304),
    # format_bits(4_000_000), format_eta(623), format_percent(0.63)
```

  Плюс:
  - `format_size_pair` по-английски — «3.6 of 5.7 GB»;
  - `format_ratio(0.1234)` по-английски — «0.12×»;
  - русские значения из нынешних тестов не меняются.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: locale-aware numbers and units`.

---

### Task 4 (Задача 4): английский словарь и проверки полноты

**Файлы:**
- Создать: `torrentclient/i18n/en.py`
- Тесты: `tests/test_i18n_catalogs.py`

**Решения:**
- Английский — основа для других переводов и запасной язык. Простые слова, без жаргона:
  «Downloading», «Done · sharing with others», «Looking for people to download from…» —
  смысл как в русском «Словаре», а не дословно.
- `FORBIDDEN` (en): `seed`, `peer`, `dht`, `hash`, `ratio`, `tracker`.

- [ ] **Шаг 1: падающие тесты** `tests/test_i18n_catalogs.py`, параметризованы по всем
  **имеющимся** словарям (сейчас `ru`, `en`; задача 6 добавит остальные, тест подхватит их
  сам):
  - те же ключи `TEXTS` и `PLURALS`, что в `ru`;
  - те же имена подстановок в каждом тексте;
  - нет пустых строк;
  - вне `ru`/`uk` нет кириллицы;
  - в `ru`/`uk` нет латиницы, кроме разрешённых слов (`Sparrow Torrent`, `magnet`, `DHT`,
    `LSD`, `UPnP`, `NAT-PMP`, `Windows`, `.torrent`, `GitHub`);
  - главные тексты (состояния, фильтры, строка состояния, меню торрента, `status_line` для
    всех состояний) не содержат слов из `FORBIDDEN` этого языка;
  - `NUMBERS` совпадает с таблицей спецификации.
- [ ] **Шаги 2–4:** FAIL (нет `en`) → написать `en.py` → зелёный.
- [ ] **Шаг 5:** коммит `feat: English catalog and catalog completeness tests`.

---

### Task 5 (Задача 5): настройка языка, «Как в Windows», смена без перезапуска

**Файлы:**
- Изменить: `torrentclient/settings.py`, `torrentclient/__main__.py`,
  `torrentclient/ui/settings_dialog.py`, `torrentclient/ui/main_window.py` и модули окон с
  постоянными надписями (`retranslate()`), `torrentclient/ui/tray.py`,
  `torrentclient/winshell.py` (видимое имя типа файла)
- Тесты: `tests/test_settings.py`, `tests/test_settings_dialog.py`, `tests/test_main_window.py`,
  `tests/test_language_switch.py` (новый)

**Интерфейсы и решения:**
- `Settings.language: str = "system"`. Допустимые значения — `"system"` или код из
  `i18n.LANGUAGES`. В `from_dict` отсутствие ключа даёт `"ru"`, неверное значение —
  умолчание `"system"`.
- `i18n.apply_settings_language(settings: Settings) -> str`. `"system"` разрешается через
  `resolve_system(QLocale.system().uiLanguages())`. Вызывается в `__main__.main()` сразу
  после чтения настроек, до любых окон, в том числе до сообщений второй копии и служебных
  команд. Для служебных команд (`--register-associations`) настройки читаются
  `Storage(default_root()).load_settings()`; если не удалось — русский.
- Стандартные кнопки Qt: `QTranslator` с `qtbase_<код>`. При смене языка старый снимается,
  новый ставится. Нет файла — ничего не ставится.
- «Настройки → Внешний вид»: сверху список «Язык» (`QComboBox`): «Как в Windows (English)»,
  где в скобках — что выбрано сейчас, затем 11 подписей на своих языках. Предпросмотра нет.
- По «Сохранить», если язык изменился:
  - `i18n.set_language(...)`;
  - переустановка `QTranslator`;
  - `MainWindow.retranslate()`.
- `retranslate()` есть у `MainWindow` и у каждого его постоянного элемента: панель кнопок,
  меню шестерёнки, боковая панель, сортировка, пустые экраны, панель подробностей
  (вкладки, заголовки колонок, блок «Для опытных»), строка состояния, трей (меню и
  подсказка). Карточки перерисовываются (`viewport().update()`).
- Объекты `UpdateController` и `RemoveFlow` не пересоздаются и не останавливаются.
- Видимое имя типа файла `TorrentClient.torrent` — `t("assoc.file_type", app=APP_NAME)` на
  языке в момент регистрации.

- [ ] **Шаг 1: падающие тесты**

```python
def test_language_defaults():
    assert Settings.from_dict({"download_dir": "D:\\x"}).language == "ru"  # обновление с 0.3.x
    assert Settings().language == "system"                                # первый запуск
    assert Settings.from_dict({"language": "xx"}).language == "system"
    assert Settings.from_dict({"language": "de"}).language == "de"

def test_switch_to_english_leaves_no_cyrillic(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    ...  # тик, выделить торрент, открыть «Подробнее» и «Для опытных»
    window._apply_settings(replace(window._settings, language="en"))
    texts = _all_widget_texts(window)  # QLabel/QAbstractButton/QAction/QTabBar/QHeaderView/
                                       # QComboBox, меню шестерёнки, трей, title
    assert not [s for s in texts if CYRILLIC.search(s)]
    window._apply_settings(replace(window._settings, language="ru"))
    assert window.windowTitle() == "Sparrow Torrent" and "Все" in _all_widget_texts(window)

def test_switch_does_not_restart_update_or_remove(window, monkeypatch): ...
    # тот же объект window.updates и window.remove_flow до и после; занятость UpdateController
    # сохраняется
```

  Плюс:
  - `apply_settings_language` при `"system"` и подменённом `uiLanguages` (`de-DE` → `de`);
  - окно настроек: список «Язык» с 12 пунктами, выбор `en` → `value().language == "en"`;
  - служебная команда регистрирует имя типа файла на языке настроек (тестовый ключ реестра,
    как в `tests/test_winshell.py`).
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: language setting with live switch`.

---

### Task 6 (Задача 6): ещё 9 языков

**Файлы:**
- Создать: `torrentclient/i18n/{es,pt,fr,de,tr,uk,uz,zh,ja}.py`
- Тесты: `tests/test_i18n_catalogs.py` (подхватывает новые словари сам), `tests/test_main_window.py`

**Решения:**
- Переводы — с английского и русского вместе, по смыслу, простым языком; термины едины
  внутри языка: торрент, magnet-ссылка, раздача, очередь, приоритет.
- `FORBIDDEN` каждого языка — переводы seed/peer/DHT/hash/ratio/tracker. В `zh`: `做种`,
  `对等`, `dht`, `哈希`, `分享率`, `tracker`/`跟踪器` (но не `种子`).
- `NUMBERS` — строго по таблице спецификации. Шаблоны времени — по языку (например,
  `ja`: «10分23秒», `zh`: «10分23秒», `de`: «10 Min. 23 Sek.»).
- Если перевод не помещается (см. тест ширины), сокращать текст, а не ломать вёрстку.

- [ ] **Шаг 1: падающий тест ширины** (в `tests/test_main_window.py` или новом файле):
  для каждого из 11 языков `MainWindow.minimumSizeHint().width() <= 800` и
  `SettingsDialog(...).minimumSizeHint().width() <= 800` при обычном тексте.
- [ ] **Шаг 2:** добавлять словари по одному. Тесты полноты из задачи 4 должны быть зелёными
  для каждого.
- [ ] **Шаг 3:** весь набор зелёный. **Шаг 4:** коммит (можно по одному на язык)
  `feat: <language> translation`.

---

### Task 7 (Задача 7): название Sparrow Torrent и многоязычный установщик

**Файлы:**
- Изменить: `torrentclient/__init__.py` (`APP_NAME`), `installer/TorrentClient.iss`,
  `build.ps1` (заголовок выпуска), `tools/version_info.py` (если имя захардкожено),
  `tests/test_branding.py`, `tests/test_build_files.py`

**Решения:**
- `APP_NAME = "Sparrow Torrent"`. Свойства exe: FileDescription и ProductName — «Sparrow
  Torrent».
- Установщик:
  - `AppName=Sparrow Torrent`; ярлыки `{autoprograms}\Sparrow Torrent`,
    `{autodesktop}\Sparrow Torrent`;
  - в `[InstallDelete]` добавить `Воробей.lnk` в обоих местах (строки для `TorrentClient.lnk`
    остаются);
  - `[Languages]`: `english` (`compiler:Default.isl`), `russian`, `spanish`,
    `brazilianportuguese`, `french`, `german`, `turkish`, `ukrainian`, `japanese`;
  - `ShowLanguageDialog=no`, язык — по Windows;
  - `[CustomMessages]` для всех 9 языков: подпись галочки ярлыка, галочки ассоциаций,
    «Запустить Sparrow Torrent», вопрос при удалении. В `[Tasks]`, `[Run]` и `[Code]`
    подставлять через `{cm:...}` / `CustomMessage(...)`.
- `test_branding.py`: дополнительно нигде в `torrentclient/` (кроме `i18n` и докстрингов) нет
  «Воробей» и «Vorobey»; `APP_NAME == "Sparrow Torrent"`.

- [ ] **Шаг 1: падающие тесты:**
  - в `test_build_files.py`: `AppName=Sparrow Torrent`, `AppId` прежний, 9 строк
    `[Languages]`, `Воробей.lnk` в `[InstallDelete]` для `{autoprograms}` и `{autodesktop}`;
  - у каждого `[CustomMessages]` ключа есть вариант для всех 9 языков;
  - BOM на месте.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный.
- [ ] **Шаг 5:** `powershell -File build.ps1` (без `-Release`) собирает установщик. Свойства
  exe — «Sparrow Torrent».
- [ ] **Шаг 6:** коммит `feat: rename to Sparrow Torrent, multilingual installer`.

---

### Task 8 (Задача 8): описание изменений на языке пользователя

**Файлы:**
- Изменить: `torrentclient/updater.py` (`_notes`), `tools/release.py`, `build.ps1`
- Создать: `docs/changelog/CHANGELOG.<код>.md` для 10 языков — пока с разделом текущей версии
  (наполнение — задача 9)
- Тесты: `tests/test_updater.py`, `tests/test_release_tool.py`, `tests/test_build_files.py`

**Интерфейсы:**
- `updater.check_for_update(current, *, http=None, public_key=..., language: str = "ru")` —
  язык берётся из `i18n.current()` у вызывающего (`ui/update_flow.py` передаёт его и в
  ручной, и в автоматической проверке). `_notes` пробует по очереди
  `release-notes.<язык>.md`, `release-notes.en.md`, `release-notes.md`. 404 или сеть — к
  следующему; всё мимо — `""`. Адреса только `RELEASES_URL/download/v<версия>/...`.
- `tools.release notes --version V --root . --out-dir dist` пишет:
  - `release-notes.md` (русский, для 0.3.x) и `release-notes.ru.md` из `CHANGELOG.md`;
  - `release-notes.<код>.md` из `docs/changelog/CHANGELOG.<код>.md`;
  - `release-body.md` — текст страницы выпуска: английский раздел и русский раздел целиком,
    затем по `<details><summary>Подпись языка</summary>…</details>` для остальных 9.

  Нет раздела версии хоть в одном файле → код 1 и список языков.
- `build.ps1 -Release`:
  - проверка перед сборкой: для `__version__` есть раздел в `CHANGELOG.md` и во всех 10
    переводах (иначе отказ с понятным текстом);
  - `gh release create … $setup dist\update.json dist\update.json.sig dist\release-notes.md
    dist\release-notes.*.md --title "Sparrow Torrent $version" --notes-file dist\release-body.md`.

- [ ] **Шаг 1: падающие тесты**

```python
def test_notes_in_user_language():
    http = make_http(...)  # отдаёт release-notes.de.md = b"Deutsch", .en.md, .md
    assert check_for_update("0.3.1", http=http, language="de").notes == "Deutsch"

def test_notes_fall_back_to_english_then_russian(): ...
    # нет .ja.md → английский; нет и .en.md → release-notes.md
def test_release_notes_command_writes_all_languages(tmp_path): ...
    # 11 файлов + release-notes.md + release-body.md; в body 9 блоков <details>
def test_release_refuses_missing_translation(tmp_path): ...
    # убрать раздел из одного CHANGELOG.<код>.md → код 1, в stderr код языка
```

  Плюс:
  - `tests/test_build_files.py`: строка `gh release create` содержит
    `dist\release-notes.*.md` и `--notes-file dist\release-body.md`;
  - заголовок «Sparrow Torrent $version»;
  - `tests/test_no_network.py` по-прежнему зелёный.
- [ ] **Шаги 2–4:** FAIL → реализовать → зелёный. **Шаг 5:** коммит `feat: release notes in the user's language`.

---

### Task 9 (Задача 9): README, журналы изменений, версия 0.4.0

**Файлы:**
- `README.md` (английский), `README.ru.md` (нынешний русский, обновлённый),
  `README.<код>.md` для остальных 9
- `CHANGELOG.md` (раздел `## 0.4.0`), `docs/changelog/CHANGELOG.<код>.md`
- `torrentclient/__init__.py` → `__version__ = "0.4.0"`
- Тесты: `tests/test_build_files.py`

**Что написать:**
- Каждый README: сверху строка языков
  `English · Русский · Español · Português · Français · Deutsch · Türkçe · Українська · O‘zbekcha · 简体中文 · 日本語`
  со ссылками на файлы (текущий язык без ссылки).
- Заголовок «Sparrow Torrent». Пометка, что файлы, папки и установщик называются
  `TorrentClient`. Как поправить перевод (файл `torrentclient/i18n/<код>.py`).
- Содержание README — как нынешний русский: установка, обновление, как пользоваться, для
  разработки. Перевод — по смыслу.
- `## 0.4.0` во всех журналах:
  - новое название;
  - 11 языков и где выбрать язык;
  - числа по правилам языка;
  - описание изменений на своём языке.

  Старые разделы (0.1.0–0.3.1) в переводах — тоже, кратко.
- Тесты: у каждого README есть строка языков и все ссылки ведут на существующие файлы; у
  каждого журнала есть `## <__version__>`.

- [ ] **Шаг 1:** тесты → FAIL. **Шаг 2:** тексты. **Шаг 3:** весь набор зелёный.
- [ ] **Шаг 4:** коммит `docs: Sparrow Torrent 0.4.0 readme and changelogs in 11 languages`.

---

### Task 10 (Задача 10): снимки на всех языках и независимая вычитка

**Файлы:**
- Изменить: `tools/demo.py` (`--lang <код>|all`), любые словари и окна по итогам
- Тесты: `tests/test_demo_tool.py`

**Что сделать:**
- `tools/demo.py --lang all` снимает в тёмной теме на каждом языке:
  - главное окно;
  - окно добавления;
  - настройки на «Внешний вид» и «Для опытных»;
  - меню торрента.

  Для `de`, `fr`, `ja` — ещё в светлой теме. Папки по языкам. Шрифты — offscreen с
  `QT_QPA_FONTDIR=C:/Windows/Fonts`. Китайский и японский должны отрисоваться реальными
  иероглифами (проверить на снимке).
- Самому посмотреть все снимки: обрезка, наложение, многоточия там, где их не было.
  Исправить: сократить текст в словаре, перенос строки, ширина колонки.
- Codex (`codex exec --skip-git-repo-check --ephemeral -s read-only -C <папка> -i … -`,
  `codex.exe` в `C:\Program Files\WindowsApps\OpenAI.Codex_*\app\resources\`) вычитывает:
  - для каждого языка — `torrentclient/i18n/<код>.py`, `README.<код>.md` и раздел 0.4.0
    журнала: естественность, единые термины, нет жаргона;
  - снимки — на обрезку.

  Существенное исправить, пропущенное — с причиной в отчёте.
- Финал: весь набор зелёный, без предупреждений.

- [ ] **Шаг 1:** `--lang` и тест. **Шаг 2:** снимки и правки. **Шаг 3:** вычитка Codex и
  правки. **Шаг 4:** коммит `style: verified translations and layouts in 11 languages`.

---

### Task 11 (Задача 11): выпуск 0.4.0 — только после «да» владельца

- [ ] Показать владельцу снимки на нескольких языках и итог проверок. Спросить разрешение
  на слияние, `git push` и выпуск.
- [ ] После «да»: слить в `master`, `git push`, `'y' | powershell -File build.ps1 -Release`.
- [ ] Проверить:
  - выпуск: все `release-notes.*.md` приложены, страница с блоками языков;
  - `check_for_update("0.3.1", language="en")` отдаёт английское описание.
- [ ] Владелец на своей машине:
  - 0.3.1 → «Обновить сейчас» → «Sparrow Torrent», язык русский;
  - в «Пуске» один ярлык «Sparrow Torrent»;
  - смена языка на English и обратно.
