"""Язык интерфейса: настройка «Язык», «Как в Windows», стандартные кнопки Qt и смена языка без
перезапуска — все надписи главного окна (кнопки, меню, подсказки, вкладки, заголовки колонок,
списки, трей) переходят на новый язык сразу."""
import importlib
import re
import string
from dataclasses import replace

import pytest
from PySide6.QtCore import QCoreApplication, QItemSelectionModel, QModelIndex, Qt
from PySide6.QtWidgets import (
    QAbstractButton,
    QAbstractItemView,
    QComboBox,
    QDialog,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QTabBar,
    QWidget,
)

from conftest import make_payload
from torrentclient import APP_NAME, i18n
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui import main_window, qt_translations
from torrentclient.ui.main_window import MainWindow
from torrentclient.ui.torrent_list import VIEW_ROLE, TorrentListView
from torrentclient.ui.wording import display_state, size_line, state_label, status_line

CYRILLIC = re.compile(r"[Ѐ-ӿ]")
# Буквы, которые есть в русском, но не в украинском: по ним видно русский текст, оставшийся
# после перехода на украинский (кириллица там своя).
RUSSIAN_ONLY = re.compile(r"[ыэъёЫЭЪЁ]")


@pytest.fixture(autouse=True)
def russian_after(qapp):
    """Язык и переводчик Qt — общее состояние приложения: после теста снова русский и без
    переводчика (как у остальных тестов)."""
    yield
    i18n.set_language("ru")
    qt_translations.remove_qt_translations(qapp)


# --- выбор языка по настройке ---

def test_apply_settings_language_explicit_code():
    assert i18n.apply_settings_language(Settings(language="en")) == "en"
    assert i18n.current() == "en"
    assert i18n.apply_settings_language(Settings(language="ru")) == "ru"
    assert i18n.current() == "ru"


def test_apply_settings_language_system_follows_windows(monkeypatch):
    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["de-DE", "en-US"])
    assert i18n.apply_settings_language(Settings(language="system")) == "de"
    assert i18n.current() == "de"
    assert i18n.system_language() == "de"
    assert i18n.t("settings.save") == "Speichern"


def test_apply_settings_language_system_unknown_is_english(monkeypatch):
    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["ko-KR"])
    assert i18n.apply_settings_language(Settings(language="system")) == "en"


def test_system_ui_languages_reads_windows():
    langs = i18n.system_ui_languages()
    assert isinstance(langs, list) and langs and all(isinstance(x, str) for x in langs)


def test_native_names_for_all_languages():
    names = [i18n.native_name(code) for code in i18n.LANGUAGES]
    assert names == ["Русский", "English", "Español", "Português (Brasil)", "Français",
                     "Deutsch", "Türkçe", "Українська", "O‘zbekcha", "简体中文", "日本語"]


@pytest.mark.parametrize("code", i18n.LANGUAGES)
def test_every_language_can_be_chosen(code):
    """Каждый язык из списка можно выбрать: тексты, формы по числу и числа есть."""
    i18n.set_language(code)
    assert i18n.t("settings.save")
    assert i18n.tp("people.count", 5)
    assert i18n.numbers()["units"]


# --- стандартные кнопки Qt ---

def test_qt_translator_follows_language(qapp):
    def cancel() -> str:
        return QCoreApplication.translate("QPlatformTheme", "Cancel")

    i18n.set_language("ru")
    assert qt_translations.install_qt_translations(qapp) is not None
    assert cancel() == "Отмена"
    i18n.set_language("de")
    assert qt_translations.install_qt_translations(qapp) is not None
    assert cancel() == "Abbrechen"  # прежний (русский) снят
    i18n.set_language("uz")
    assert qt_translations.install_qt_translations(qapp) is None  # файла нет — ничего
    assert cancel() == "Cancel"
    qt_translations.remove_qt_translations(qapp)
    assert cancel() == "Cancel"


# --- смена языка в главном окне ---

@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def payload(tmp_path):
    # Имена латиницей: кириллица в данных пользователя не должна путать проверку надписей.
    return make_payload(tmp_path, name="Series S01", file_names=("episode 1.bin", "episode 2.bin"))


@pytest.fixture
def window(qtbot, engine, tmp_path):
    w = MainWindow(engine, Storage(tmp_path / "data"),
                   Settings(download_dir=str(tmp_path / "Downloads"), language="ru"))
    qtbot.addWidget(w)
    w.timer.setInterval(50)
    yield w
    w.timer.stop()


def _tick(qtbot, window):
    with qtbot.waitSignal(window.timer.timeout, timeout=3000):
        pass


def _menu_texts(menu: QMenu) -> list[str]:
    out = [menu.title(), menu.toolTip()]
    for a in menu.actions():
        out += [a.text(), a.toolTip(), a.iconText(), a.statusTip()]
        if a.menu() is not None:
            out += _menu_texts(a.menu())
    return out


def _model_texts(model, parent=QModelIndex()) -> list[str]:
    out = []
    for r in range(model.rowCount(parent)):
        for c in range(model.columnCount(parent)):
            index = model.index(r, c, parent)
            for role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.ToolTipRole):
                value = index.data(role)
                if isinstance(value, str):
                    out.append(value)
        out += _model_texts(model, model.index(r, 0, parent))
    return out


def _widget_texts(w: QWidget) -> list[str]:
    out = [w.toolTip(), w.windowTitle(), w.accessibleName(), w.statusTip(), w.whatsThis()]
    if isinstance(w, (QLabel, QAbstractButton)):
        out.append(w.text())
    if hasattr(w, "full_text"):  # подписи, сокращаемые многоточием
        out.append(w.full_text())
    elif type(w).__name__ in ("StatusLight", "_InfoLine"):
        out.append(w.text())
    if isinstance(w, QLineEdit):
        out += [w.placeholderText(), w.text()]
    if isinstance(w, QComboBox):
        out += [w.itemText(i) for i in range(w.count())]
    if isinstance(w, QTabBar):
        out += [w.tabText(i) for i in range(w.count())]
        out += [w.tabToolTip(i) for i in range(w.count())]
    if isinstance(w, QHeaderView) and w.model() is not None:
        out += [str(w.model().headerData(i, w.orientation()) or "") for i in range(w.count())]
    if isinstance(w, QAbstractItemView) and not isinstance(w, TorrentListView) \
            and w.model() is not None:
        out += _model_texts(w.model())
    for a in w.actions():
        out += [a.text(), a.toolTip(), a.iconText()]
        if a.menu() is not None:
            out += _menu_texts(a.menu())
    if isinstance(w, QMenu):
        out += _menu_texts(w)
    return out


def _card_texts(window) -> list[str]:
    """Что рисуют карточки: метка состояния, строка состояния, размер."""
    out = []
    proxy = window.proxy
    for r in range(proxy.rowCount()):
        v = proxy.index(r, 0).data(VIEW_ROLE)
        out += [state_label(display_state(v)), status_line(v, False), status_line(v, True),
                size_line(v)]
    return out


def _all_widget_texts(window) -> list[str]:
    """Все надписи главного окна: подписи, кнопки, действия и меню (шестерёнка, меню торрента,
    приоритет файла, лимит скорости, трей), подсказки, вкладки, заголовки колонок, списки,
    подсказки в полях, заголовки окон и карточки."""
    texts = []
    for w in [window, *window.findChildren(QWidget)]:
        texts += _widget_texts(w)
    for menu in (window.gear_menu, window.tray.menu):  # постоянные
        texts += _menu_texts(menu)
    # Создаваемые по запросу: меню торрента (с подменю приоритета), лимит, приоритет файла.
    on_demand = [window.context_menu(), window.speed_limit_menu("down"),
                 window.speed_limit_menu("up")]
    items = window.details.file_items()
    if items:
        on_demand.append(window.details.priority_menu(items[0]))
    for menu in on_demand:
        texts += _menu_texts(menu)
        menu.deleteLater()
    texts.append(window.tray.icon.toolTip())
    texts += _card_texts(window)
    return [s for s in texts if s]


def _cyrillic(texts: list[str]) -> list[str]:
    return [s for s in texts if CYRILLIC.search(s)]


def _prepare(qtbot, window, engine, payload, tmp_path):
    """Торрент в списке и выделен, панель «Подробнее» и блок «Для опытных» открыты."""
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    window.show()
    qtbot.waitUntil(lambda: window.proxy.rowCount() == 1, timeout=5000)
    view = window.torrent_list
    view.selectionModel().setCurrentIndex(
        view.model().index(0, 0),
        QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Rows)
    qtbot.waitUntil(lambda: len(window.details.file_items()) == 2, timeout=5000)
    window.details.setCurrentIndex(1)
    window.details.advanced_button.setChecked(True)
    _tick(qtbot, window)
    qtbot.waitUntil(lambda: not window.status_panel.free_space_busy()
                    and bool(window.free_label.full_text()), timeout=5000)


def test_switch_to_english_leaves_no_cyrillic(qtbot, window, engine, payload, tmp_path):
    _prepare(qtbot, window, engine, payload, tmp_path)
    before = _all_widget_texts(window)
    assert _cyrillic(before)  # проверка что-то видит: по-русски кириллица есть
    assert "Все" in before

    window._apply_settings(replace(window._settings, language="en"))
    assert i18n.current() == "en"
    qtbot.waitUntil(lambda: not window.status_panel.free_space_busy()
                    and "free on" in window.free_label.full_text(), timeout=5000)
    texts = _all_widget_texts(window)
    assert _cyrillic(texts) == []
    for expected in ("All", "Add torrent", "Files", "Details", "Name", "Priority", "Normal",
                     "Settings…", "Exit", "Search by name", "Click to change the limit",
                     "No limit", "Open", "Pause all", "Advanced", "Copy"):
        assert expected in texts, expected
    assert window.windowTitle() == APP_NAME
    assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Cancel"

    window._apply_settings(replace(window._settings, language="ru"))
    qtbot.waitUntil(lambda: not window.status_panel.free_space_busy()
                    and "Свободно" in window.free_label.full_text(), timeout=5000)
    texts = _all_widget_texts(window)
    assert window.windowTitle() == APP_NAME and "Все" in texts
    assert "Add torrent" not in texts and "All" not in texts and "Files" not in texts
    assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Отмена"


# Остальные языки (английский — выше, подробнее): es, pt, fr, de, tr, uk, uz, zh, ja.
_SWITCH_CODES = [c for c in i18n.LANGUAGES if c not in ("ru", "en")]


def _english_left(code: str, texts: list[str]) -> list[str]:
    """Надписи, оставшиеся английскими: тексты английского словаря, которых нет в словаре
    языка `code` (например, ключ забыли перевести и он взят по цепочке)."""
    en, cat = (importlib.import_module(f"{i18n.__name__}.{c}") for c in ("en", code))
    english = set(en.TEXTS.values()) - set(cat.TEXTS.values())
    return [s for s in texts if s in english]


def _russian_left(code: str, texts: list[str]) -> list[str]:
    """Надписи, оставшиеся от русского: для языков не кириллицей — любая кириллица, для
    украинского — русские буквы (ы, э, ъ, ё) и русские тексты словаря, которых нет в
    украинском."""
    if code == "uk":
        ru, uk = (importlib.import_module(f"{i18n.__name__}.{c}") for c in ("ru", "uk"))
        russian = set(ru.TEXTS.values()) - set(uk.TEXTS.values())
        return [s for s in texts
                if RUSSIAN_ONLY.search(s) or s in russian]
    return _cyrillic(texts)


@pytest.mark.parametrize("code", _SWITCH_CODES)
def test_switch_to_language_leaves_no_russian(code, qtbot, window, engine, payload, tmp_path):
    _prepare(qtbot, window, engine, payload, tmp_path)
    assert _russian_left(code, _all_widget_texts(window))  # проверка видит русский текст
    window._apply_settings(replace(window._settings, language=code))
    assert i18n.current() == code

    def shown(key: str, text: str) -> bool:
        """Текст `text` собран по шаблону `key` текущего языка: все его слова на месте."""
        words = [lit for lit, _, _, _ in string.Formatter().parse(i18n.raw(key)) if lit.strip()]
        return all(w in text for w in words)

    def free_space_done() -> bool:
        # Место на диске — уже на новом языке («412 GB libres en D:»), а не только без кириллицы.
        text = window.free_label.full_text()
        return (not window.status_panel.free_space_busy()
                and (shown("space.free_drive", text) or shown("space.free_place", text)))

    qtbot.waitUntil(free_space_done, timeout=5000)
    assert _russian_left(code, [window.free_label.full_text()]) == []
    texts = _all_widget_texts(window)
    assert _russian_left(code, texts) == []
    assert _english_left(code, texts) == []
    for key in ("filter.all", "main.add_button", "details.files", "details.details",
                "details.advanced", "tray.open", "limit.tip"):
        assert i18n.t(key) in texts, key
    assert window.windowTitle() == APP_NAME


def test_switch_keeps_selection_filter_search_and_open_blocks(qtbot, window, engine, payload,
                                                             tmp_path):
    _prepare(qtbot, window, engine, payload, tmp_path)
    window.search_edit.setText("series")
    window.sidebar.set_current("paused")
    window.sort_combo.setCurrentIndex(window.sort_combo.findData("name"))
    tids = window.selected_tids()
    assert tids

    window._apply_settings(replace(window._settings, language="en"))
    assert window.selected_tids() == tids
    assert window.sidebar.current() == "paused" and window.sidebar.row("paused").isChecked()
    assert window.sidebar.row("paused").text() == "Paused"
    assert window.search_edit.text() == "series"
    assert window.sort_combo.currentData() == "name"
    assert window.sort_combo.currentText() == "By name"
    assert window._settings.sort_mode == "name"
    assert window.details.currentIndex() == 1
    assert window.details.advanced_button.isChecked()
    assert window.details.advanced_box.isVisibleTo(window.details)


def test_switch_does_not_restart_update_or_remove(window, engine, monkeypatch):
    updates, remove_flow, tray = window.updates, window.remove_flow, window.tray
    timer_active = updates._timer.isActive()
    updates._set_busy(True)  # идёт проверка или скачивание обновления
    assert not window.act_check_updates.isEnabled()

    window._apply_settings(replace(window._settings, language="en"))
    assert window.updates is updates and window.remove_flow is remove_flow
    assert window.tray is tray
    assert updates.busy and not window.act_check_updates.isEnabled()
    assert updates._timer.isActive() == timer_active
    assert window.act_check_updates.text() == "Check for updates…"
    updates._set_busy(False)
    assert window.act_check_updates.isEnabled()


def test_same_language_does_not_retranslate(window, monkeypatch):
    calls = []
    monkeypatch.setattr(window, "retranslate", lambda: calls.append(1))
    window._apply_settings(replace(window._settings, upload_limit_kib=10))
    assert calls == []
    window._apply_settings(replace(window._settings, language="en"))
    assert calls == [1]


def test_language_from_settings_dialog_applies_on_save(window, monkeypatch):
    def fake_exec(dialog):
        combo = dialog.language_combo
        combo.setCurrentIndex(combo.findData("en"))
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(main_window.SettingsDialog, "exec", fake_exec)
    window.open_settings()
    assert window._settings.language == "en"
    assert i18n.current() == "en"
    assert window.add_button.text() == "Add torrent"
    assert window._storage.load_settings().language == "en"


def test_compact_toolbar_button_tooltip_follows_language(qtbot, window):
    window.show()
    window.resize(window.minimumSizeHint().width(), window.height())
    qtbot.waitUntil(lambda: window.magnet_button.is_compact(), timeout=3000)
    assert window.magnet_button.toolTip() == window.magnet_button.text()
    assert CYRILLIC.search(window.magnet_button.toolTip())
    window._apply_settings(replace(window._settings, language="en"))
    assert window.magnet_button.toolTip() == "Magnet link"


# --- язык при запуске: чтение настроек до окна ---

def _settings_file(root, text: str):
    root.mkdir(parents=True, exist_ok=True)
    path = root / "settings.json"
    path.write_text(text, encoding="utf-8")
    return path


def test_early_read_of_corrupt_settings_leaves_file_untouched(tmp_path):
    from torrentclient.storage import peek_settings

    path = _settings_file(tmp_path, '{"upload_lim')
    assert peek_settings(tmp_path) is None
    assert path.read_text(encoding="utf-8") == '{"upload_lim'
    assert sorted(p.name for p in tmp_path.iterdir()) == ["settings.json"]  # нет .bad


def test_early_read_of_locked_settings_leaves_file_untouched(tmp_path):
    import msvcrt

    from torrentclient.storage import peek_settings

    text = '{"language": "en"}'
    path = _settings_file(tmp_path, text)
    with open(path, "r+b") as f:  # как файл, который сейчас записывает основная копия
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, len(text))
        try:
            assert peek_settings(tmp_path) is None
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, len(text))
    assert path.read_text(encoding="utf-8") == text
    assert sorted(p.name for p in tmp_path.iterdir()) == ["settings.json"]


def test_early_read_creates_nothing(tmp_path):
    from torrentclient.storage import peek_settings

    root = tmp_path / "TorrentClient"
    assert peek_settings(root) == Settings()  # первый запуск: файла нет — «system»
    assert not root.exists()


def test_upgrade_from_0_3_keeps_russian_on_english_windows(tmp_path, monkeypatch):
    """settings.json от 0.3.x (без «language») на английской Windows: язык остаётся русским —
    по настоящему пути запуска (чтение до окна и применение)."""
    from torrentclient import LEGACY_DATA_DIR_NAME
    from torrentclient.__main__ import apply_language, read_settings

    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["en-US"])
    monkeypatch.setenv("APPDATA", str(tmp_path))
    text = '{"theme": "dark", "listen_port": 51413}'
    path = _settings_file(tmp_path / LEGACY_DATA_DIR_NAME, text)  # папка 0.3.x
    i18n.set_language("en")
    assert apply_language(read_settings()) == "ru"
    assert i18n.current() == "ru"
    assert path.read_text(encoding="utf-8") == text  # чтение до окна ничего не дописывает


def test_first_run_follows_windows(tmp_path, monkeypatch):
    from torrentclient.__main__ import apply_language, read_settings

    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["en-US"])
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert apply_language(read_settings()) == "en"


def test_primary_load_reapplies_language_after_failed_early_read(tmp_path, qapp, monkeypatch):
    """Чтение до окна не удалось (русский), обычная загрузка удалась: язык — из настроек."""
    from torrentclient.__main__ import apply_language, load_primary_settings

    storage = Storage(tmp_path)
    storage.save_settings(Settings(language="en"))
    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["ru-RU"])
    apply_language(None)
    assert i18n.current() == "ru"
    settings = load_primary_settings(storage, qapp)
    assert settings.language == "en" and i18n.current() == "en"
    assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Cancel"


def test_primary_load_renames_corrupt_file_and_logs(tmp_path, qapp, caplog):
    from torrentclient.__main__ import load_primary_settings

    _settings_file(tmp_path, '{"upload_lim')
    with caplog.at_level("WARNING"):
        settings = load_primary_settings(Storage(tmp_path), qapp)
    assert settings == Settings()
    assert (tmp_path / "settings.json.bad").exists()
    assert "settings.json.bad" in caplog.text


def test_failed_early_read_follows_windows_language(monkeypatch):
    """Настройки до окна не прочитались (путь второй копии): язык Windows, а не русский."""
    from torrentclient.__main__ import apply_language

    monkeypatch.setattr(i18n, "system_ui_languages", lambda: ["ja-JP"])
    i18n.set_language("ru")
    assert apply_language(None) == "ja"
    assert i18n.current() == "ja"
