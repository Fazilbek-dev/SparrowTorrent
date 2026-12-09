import base64
import os
import shutil
from dataclasses import replace

import pytest
from PySide6.QtCore import QItemSelectionModel, QMimeData, QPoint, QPointF, QRect, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QFont, QGuiApplication, QTextLayout
from PySide6.QtWidgets import QAbstractButton, QApplication, QDialog, QLabel

from conftest import make_payload
from torrentclient import APP_NAME, i18n
from torrentclient.args import AddRequest
from torrentclient.engine import TorrentRemoved, TorrentView
from torrentclient.settings import Settings
from torrentclient.storage import Storage
from torrentclient.ui import main_window, status_bar, torrent_actions, window_geometry
from torrentclient.ui.add_dialog import AddTorrentDialog
from torrentclient.ui.main_window import MainWindow
from torrentclient.ui.status_bar import ConnectionStatus, StatusLight
from torrentclient.ui.window_geometry import fit_on_screens
from torrentclient.ui.torrent_list import VIEW_ROLE
from torrentclient.ui.wording import forbidden_words

N = " "  # неразрывный пробел перед единицей («412 ГБ»)


@pytest.fixture
def engine(make_engine):
    return make_engine()


@pytest.fixture
def window(qtbot, engine, tmp_path):
    w = MainWindow(engine, Storage(tmp_path / "data"),
                   Settings(download_dir=str(tmp_path / "Загрузки")))
    qtbot.addWidget(w)
    # Faster ticks: a state change needs two polls (one posts the update, the next reads it).
    w.timer.setInterval(50)
    yield w
    # Before make_engine shuts the engine down: a later tick would poll a closed session.
    w.timer.stop()


def _tick(qtbot, window):
    with qtbot.waitSignal(window.timer.timeout, timeout=3000):
        pass


def _status_widgets(window):
    bar = window.statusBar()
    return (bar.findChildren(QLabel) + bar.findChildren(QAbstractButton)
            + bar.findChildren(StatusLight))


def _text(w) -> str:
    # Подпись, которую можно сократить многоточием, хранит полный текст отдельно.
    return w.full_text() if hasattr(w, "full_text") else w.text()


def _status_text(window) -> str:
    return " | ".join(_text(w) for w in _status_widgets(window))


def _select_row(window, row: int) -> None:
    view = window.torrent_list
    index = view.model().index(row, 0)
    view.selectionModel().setCurrentIndex(
        index, QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Rows)


def _shown_tids(window) -> list[str]:
    proxy = window.proxy
    return [proxy.index(r, 0).data(VIEW_ROLE).tid for r in range(proxy.rowCount())]


def _avail() -> QRect:
    return QGuiApplication.primaryScreen().availableGeometry()


def _need_screen(width: int, height: int) -> None:
    """Пропуск, если экран меньше нужного (offscreen без offscreen.json — 800×800): Qt сам
    ужимает окно под экран, и проверять запоминание нечего."""
    avail = _avail()
    if avail.width() < width or avail.height() < height:
        pytest.skip(f"экран {avail.width()}×{avail.height()} меньше {width}×{height}")


# --- окно, список, строка состояния ---

def test_title_and_first_run_geometry(window):
    assert window.windowTitle() == APP_NAME == "Sparrow Torrent"
    avail = _avail()
    geo = window.geometry()
    if avail.width() >= 1180 + 40 and avail.height() >= 720 + 80:
        assert geo.size() == window_geometry.DEFAULT_SIZE
    assert avail.contains(geo)
    assert abs(geo.center().x() - avail.center().x()) <= 1
    # Строки меню нет: её пункты — в меню шестерёнки.
    assert window.menuWidget() is None


def test_main_window_shows_card_and_status_bar(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    _tick(qtbot, window)

    assert window.model.rowCount() == 1
    assert window.torrent_list.model().rowCount() == 1
    text = _status_text(window)
    assert "↓" in text and "↑" in text
    assert "Свободно на" in text
    assert "dht" not in text.casefold()


def test_status_texts_have_no_forbidden_words(window, engine, monkeypatch):
    seen = []
    for dht, incoming, age in ((0, False, 0), (0, False, 60), (5, False, 10), (5, False, 500),
                               (5, True, 500)):
        monkeypatch.setattr(engine, "dht_nodes", lambda n=dht: n)
        monkeypatch.setattr(engine, "has_incoming", lambda i=incoming: i)
        clock = [1000.0]
        window.connection = ConnectionStatus(clock=lambda: clock[0])
        clock[0] += age
        window._refresh_status()
        for w in _status_widgets(window):
            seen += [_text(w), w.toolTip()]
    joined = " ".join(seen).casefold()
    assert not [w for w in i18n.forbidden() if w in joined]
    for label in ("Подключаемся…", "Нет сети", "Подключено к сети",
                  "Нет входящих подключений — скачивание может быть медленнее"):
        assert label.casefold() in joined


def test_connection_status_rules():
    clock = [100.0]
    c = ConnectionStatus(clock=lambda: clock[0])
    assert c.update(connected=False, incoming=False) == "connecting"
    clock[0] += 29
    assert c.update(connected=False, incoming=False) == "connecting"
    clock[0] += 2
    assert c.update(connected=False, incoming=False) == "offline"
    # Связь появилась: первые 120 с с запуска входящие не нужны.
    clock[0] = 100.0 + 100
    assert c.update(connected=True, incoming=False) == "online"
    clock[0] = 100.0 + 121
    assert c.update(connected=True, incoming=False) == "no_incoming"
    assert c.update(connected=True, incoming=True) == "online"
    # Связь пропала: «Нет сети» — только дольше 30 с без неё.
    clock[0] += 10
    assert c.update(connected=False, incoming=False) == "connecting"
    clock[0] += 31
    assert c.update(connected=False, incoming=False) == "offline"


def test_status_bar_no_incoming_tip_names_port(window, engine, monkeypatch):
    monkeypatch.setattr(engine, "dht_nodes", lambda: 12)
    monkeypatch.setattr(engine, "has_incoming", lambda: False)
    clock = [0.0]
    window.connection = ConnectionStatus(clock=lambda: clock[0])
    clock[0] = 200.0
    window._refresh_status()
    light = window.conn_light
    assert light.text() == "Нет входящих подключений — скачивание может быть медленнее"
    assert light.kind() == "no_incoming"
    assert light.toolTip() == ("Скорость может быть ниже. Включите UPnP на роутере или "
                               f"пробросьте порт {engine.listen_port()} вручную.")
    monkeypatch.setattr(engine, "has_incoming", lambda: True)
    window._refresh_status()
    assert light.text() == "Подключено к сети" and light.kind() == "online"


def test_peers_count_as_connected(window, engine, monkeypatch):
    monkeypatch.setattr(engine, "dht_nodes", lambda: 0)
    window.timer.stop()
    window._refresh_status()
    assert window.conn_light.kind() == "connecting"
    view = TorrentView(tid="t", name="x", total_size=1, progress=0.0, state="downloading",
                       down_rate=0, up_rate=0, seeds=0, peers=3, seeds_total=0, peers_total=0,
                       eta=None, ratio=0.0, added=0, save_path="C:/dl", error="")
    window.model.update([view])
    window._refresh_status()
    assert window.conn_light.kind() == "online"


def test_status_bar_shows_limits(qtbot, engine, tmp_path):
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(upload_limit_kib=1024))
    qtbot.addWidget(w)
    try:
        assert w.timer.interval() == 1000
        assert "лимит" not in w.down_label.text()
        assert "лимит 1,0 МБ/с" in w.up_label.text()
        assert w.down_label.toolTip() == "Нажмите, чтобы изменить лимит"
    finally:
        w.timer.stop()


def test_speed_limit_menu_labels_have_megabits(window):
    menu = window.speed_limit_menu("down")
    texts = [a.text() for a in menu.actions() if not a.isSeparator()]
    assert texts[0] == "Без ограничения"
    assert "1,0 МБ/с ≈ 8,4 Мбит/с" in texts


def test_free_space_label(qtbot, window, monkeypatch, tmp_path):
    monkeypatch.setattr(status_bar.disk, "free_space", lambda path: 412 * 1024 ** 3)
    monkeypatch.setattr(status_bar.disk, "drive_label", lambda path: "D:")
    window._refresh_free_space()
    qtbot.waitUntil(lambda: window.free_label.full_text() == f"Свободно на D: 412{N}ГБ",
                    timeout=3000)
    assert window.free_timer.interval() == 10_000 and window.free_timer.isActive()
    monkeypatch.setattr(status_bar.disk, "free_space", lambda path: None)
    window._refresh_free_space()
    qtbot.waitUntil(lambda: window.free_label.full_text() == "", timeout=3000)


def test_free_space_check_never_blocks_the_window(qtbot, window, monkeypatch):
    """Недоступный сетевой диск: проверка висит, а окно — нет; вторая не начинается, пока
    висит первая, а последний запрошенный путь проверяется, когда первая закончится."""
    import threading
    import time

    release = threading.Event()
    calls = []

    def slow(path):
        calls.append(path)
        if len(calls) == 1:
            release.wait(10)
        return 5 * 1024 ** 3

    qtbot.waitUntil(lambda: not window.status_panel.free_space_busy(), timeout=3000)
    monkeypatch.setattr(status_bar.disk, "free_space", slow)
    monkeypatch.setattr(status_bar.disk, "drive_label", lambda path: "Z:")
    started = time.monotonic()
    window.status_panel.set_free_space(r"\server\share")
    window.status_panel.set_free_space(r"\server\share")
    window.status_panel.set_free_space(r"D:\Загрузки")
    assert time.monotonic() - started < 0.5
    qtbot.waitUntil(lambda: len(calls) == 1, timeout=3000)
    QApplication.processEvents()
    assert len(calls) == 1  # пока первая висит, вторая не запущена
    release.set()
    qtbot.waitUntil(lambda: window.free_label.full_text() == f"Свободно на Z: 5,0{N}ГБ",
                    timeout=3000)
    assert calls == [r"\server\share", r"D:\Загрузки"]


def test_details_not_refreshed_while_minimized(qtbot, window, engine, payload, tmp_path,
                                               monkeypatch):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    window.show()
    qtbot.waitExposed(window)
    _tick(qtbot, window)
    _select_row(window, 0)
    window.timer.stop()  # проверяем вызовы сами, без ежесекундного таймера
    window.splitter.setSizes([400, 300])  # панель подробностей раскрыта
    calls = []
    monkeypatch.setattr(window.details, "set_torrent", lambda view: calls.append(view))
    window._tick_details()
    assert calls
    calls.clear()
    window.setWindowState(Qt.WindowState.WindowMinimized)
    window._tick_details()
    assert calls == []
    window.setWindowState(Qt.WindowState.WindowNoState)
    QApplication.processEvents()
    assert calls  # после разворачивания панель сразу свежая
    calls.clear()
    window.hide()
    window.show()  # из трея
    QApplication.processEvents()
    assert calls


def test_sidebar_speeds_follow_totals(window, engine, monkeypatch):
    monkeypatch.setattr(engine, "totals", lambda: (4_000_000, 0))
    window._refresh_status()
    assert window.sidebar.down_label.text() == "↓ 3,8 МБ/с"
    assert window.sidebar.up_label.text() == "↑ 0 Б/с"


# --- выделение, фильтры, сортировка, заглушка ---

def test_selection_pause_and_resume(qtbot, window, engine, payload, tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    _tick(qtbot, window)
    assert window.selected_tids() == []
    assert not window.act_pause.isEnabled()
    assert not window.pause_button.isEnabled() and not window.remove_button.isEnabled()

    _select_row(window, 0)
    assert window.selected_tids() == [tid]
    assert window.act_pause.isEnabled() and window.act_resume.isEnabled()
    assert window.pause_button.isEnabled() and window.resume_button.isEnabled()

    window.pause_button.click()
    qtbot.waitUntil(lambda: window.model.view_at(0).state == "paused", timeout=5000)
    # Selection survives the per-second updates.
    assert window.selected_tids() == [tid]

    window.resume_button.click()
    qtbot.waitUntil(lambda: window.model.view_at(0).state != "paused", timeout=5000)


def test_toolbar_buttons_icon_text_gap(window):
    for button in (window.add_button, window.resume_button, window.pause_button,
                   window.remove_button):
        icon, text = button.icon_rect(), button.text_rect()
        assert text.left() - (icon.left() + icon.width()) == 7
    assert window.add_button.property("primary") is True
    assert [b.text() for b in (window.add_button, window.magnet_button, window.resume_button,
                               window.pause_button, window.remove_button)] == [
        "Добавить торрент", "По ссылке", "Продолжить", "Пауза", "Удалить"]
    assert window.search_edit.placeholderText() == "Поиск по названию"


def test_paused_filter_leaves_one_card_and_counts_match(qtbot, window, engine, tmp_path):
    first = make_payload(tmp_path / "a", "Первый")
    second = make_payload(tmp_path / "b", "Второй")
    t1 = engine.add_torrent_file(first.torrent, str(tmp_path / "dl"))
    engine.add_torrent_file(second.torrent, str(tmp_path / "dl"))
    _tick(qtbot, window)
    window.select_tid(t1)
    window.act_pause.trigger()
    qtbot.waitUntil(lambda: window.proxy.counts()["paused"] == 1, timeout=5000)
    _tick(qtbot, window)

    counts = window.proxy.counts()
    assert {r.key: r.count() for r in window.sidebar.rows()} == counts
    assert counts["all"] == 2

    window.sidebar.set_current("paused")
    assert _shown_tids(window) == [t1]
    window.sidebar.set_current("all")
    assert len(_shown_tids(window)) == 2


def test_search_filters_cards(qtbot, window, engine, tmp_path):
    first = make_payload(tmp_path / "a", "Ubuntu")
    second = make_payload(tmp_path / "b", "Debian")
    t1 = engine.add_torrent_file(first.torrent, str(tmp_path / "dl"), start=False)
    engine.add_torrent_file(second.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    window.search_edit.setText("убу")
    assert _shown_tids(window) == [t1]


def test_empty_state_and_nothing_found(qtbot, window, engine, payload, tmp_path):
    stack = window.cards_stack
    assert stack.currentWidget() is window.empty_state
    texts = [l.text() for l in window.empty_state.findChildren(QLabel)]
    assert "Здесь появятся ваши загрузки" in texts
    assert "или перетащите .torrent-файл в окно" in texts
    assert window.empty_add_button.text() == "Добавить торрент"
    assert window.empty_add_button.property("primary") is True
    # Пока торрентов нет, порядок и подробности спрятаны.
    assert not window.sort_bar.isVisibleTo(window)
    assert not window.details_frame.isVisibleTo(window)

    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    assert stack.currentWidget() is window.list_page
    assert window.sort_bar.isVisibleTo(window) and window.details_frame.isVisibleTo(window)

    window.search_edit.setText("нет такого")
    assert stack.currentWidget() is window.not_found
    assert "Ничего не найдено" in [l.text() for l in window.not_found.findChildren(QLabel)]
    window.search_edit.clear()
    window.sidebar.set_current("error")
    assert stack.currentWidget() is window.not_found
    window.sidebar.set_current("all")
    assert stack.currentWidget() is window.list_page


def test_empty_state_button_adds_torrent(window, monkeypatch, payload):
    picker = Recorder(([payload.torrent], ""))
    monkeypatch.setattr(main_window.QFileDialog, "getOpenFileNames", picker)
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    window.empty_add_button.click()
    assert handled.calls == [([AddRequest("file", payload.torrent)],)]


def test_sort_choice_is_saved(window, tmp_path):
    combo = window.sort_combo
    assert [combo.itemText(i) for i in range(combo.count())] == [
        "Сначала новые", "По названию", "По размеру", "По готовности", "По приоритету"]
    assert combo.currentData() == "newest"
    combo.setCurrentIndex(combo.findData("name"))
    assert window.proxy.sort_mode() == "name"
    assert window._settings.sort_mode == "name"
    assert Storage(tmp_path / "data").load_settings().sort_mode == "name"


def test_sort_choice_restored(qtbot, engine, tmp_path):
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(sort_mode="size"))
    qtbot.addWidget(w)
    try:
        assert w.sort_combo.currentData() == "size"
        assert w.proxy.sort_mode() == "size"
    finally:
        w.timer.stop()


def test_select_hidden_torrent_shows_all(qtbot, window, engine, payload, tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    window.sidebar.set_current("error")
    window.search_edit.setText("нет такого")
    window.select_tid(tid)
    assert window.sidebar.current() == "all" and window.search_edit.text() == ""
    assert window.selected_tids() == [tid]


def test_details_show_selected_torrent(qtbot, window, engine, payload, tmp_path):
    # Сценарии с файлами и приоритетами — в test_details.py.
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    details = window.details
    assert details.tid == tid
    assert [item.text(0) for item in details.file_items()] == ["серия 1.bin", "серия 2.bin"]
    details.setCurrentWidget(details.details_tab)
    _tick(qtbot, window)
    assert details.path_label.full_text() == str(tmp_path / "dl" / "Сериал S01")


def test_details_cleared_when_nothing_selected(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    window.details.setCurrentWidget(window.details.details_tab)
    _tick(qtbot, window)
    assert window.details.path_label.full_text() != ""
    window.torrent_list.clearSelection()
    _tick(qtbot, window)
    assert window.details.tid is None
    assert window.details.path_label.full_text() == ""
    assert window.details.file_items() == []


def test_details_open_folder_uses_torrent_actions(qtbot, window, engine, payload, tmp_path,
                                                  monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(payload.parent), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    opened = Recorder()
    monkeypatch.setattr(torrent_actions.os, "startfile", opened)
    window.details.setCurrentWidget(window.details.details_tab)
    _tick(qtbot, window)
    window.details.open_folder_button.click()
    assert opened.calls == [(engine.content_path(tid),)]


def test_bring_to_front_with_no_requests(qtbot, window):
    window.showMinimized()
    window.activate_and_handle([])
    assert window.isVisible()
    assert not window.isMinimized()


# --- добавление, удаление, контекстное меню, перетаскивание ---


class Recorder:
    def __init__(self, result=None):
        self.calls = []
        self.result = result

    def __call__(self, *args):
        self.calls.append(args)
        return self.result


@pytest.fixture
def messages(window, monkeypatch):
    """Replaces the modal message boxes with recorders."""
    info, warning = Recorder(), Recorder()
    monkeypatch.setattr(window, "_show_info", info)
    monkeypatch.setattr(window, "_show_warning", warning)
    return info, warning


@pytest.fixture
def dialogs(monkeypatch):
    """Replaces AddTorrentDialog.exec: records each dialog and answers per `dialogs.answer`.

    `answer(dlg)` may change the dialog's widgets and returns the dialog code.
    """
    class Dialogs(list):
        answer = staticmethod(lambda dlg: QDialog.DialogCode.Accepted)

    seen = Dialogs()

    def fake_exec(self):
        seen.append(self)
        return seen.answer(self)

    monkeypatch.setattr(AddTorrentDialog, "exec", fake_exec)
    return seen


def test_add_file_request_uses_dialog_and_remembers_folder(qtbot, window, engine, payload,
                                                           tmp_path, dialogs, messages):
    chosen = tmp_path / "выбранная"

    def answer(dlg):
        dlg.file_items()[1].setCheckState(0, Qt.CheckState.Unchecked)
        dlg.start_check.setChecked(False)
        dlg.dir_edit.setText(str(chosen))
        dlg.dir_edit.textEdited.emit(str(chosen))  # как при вводе руками
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([AddRequest("file", payload.torrent)])

    assert len(dialogs) == 1
    assert dialogs[0].dir_edit.text() != ""
    [view] = engine.torrents()
    assert view.save_path == str(chosen)
    assert view.state == "paused"
    assert [f.wanted for f in engine.files(view.tid)] == [True, False]
    assert window.selected_tids() == [view.tid]
    assert window._settings.last_save_dir == str(chosen)
    assert Storage(tmp_path / "data").load_settings().last_save_dir == str(chosen)
    assert messages[0].calls == [] and messages[1].calls == []


def test_add_without_subfolder_is_remembered_and_lands_in_folder(window, engine, payload,
                                                                 tmp_path, dialogs, messages):
    chosen = tmp_path / "прямо сюда"
    assert window._settings.create_subfolder

    def answer(dlg):
        assert dlg.subfolder_check.isChecked()  # from settings.create_subfolder
        dlg.subfolder_check.setChecked(False)
        dlg.dir_edit.setText(str(chosen))
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([AddRequest("file", payload.torrent)])

    [view] = engine.torrents()
    assert engine.file_paths(view.tid) == [str(chosen / "серия 1.bin"),
                                           str(chosen / "серия 2.bin")]
    assert window._settings.create_subfolder is False
    assert Storage(tmp_path / "data").load_settings().create_subfolder is False

    # The next dialog starts with the remembered choice.
    dialogs.answer = lambda dlg: QDialog.DialogCode.Rejected
    window.handle_requests([AddRequest("magnet", "magnet:?xt=urn:btih:" + "12" * 20)])
    assert not dialogs[1].subfolder_check.isChecked()
    assert messages[0].calls == [] and messages[1].calls == []


def test_add_first_moves_torrent_to_top(window, engine, payload, tmp_path, dialogs, messages,
                                        monkeypatch):
    moved = []
    monkeypatch.setattr(engine, "move_to_top", lambda tids: moved.append(list(tids)))
    magnet = "magnet:?xt=urn:btih:" + "34" * 20

    def answer(dlg):
        assert not dlg.first_check.isChecked()
        dlg.first_check.setChecked(dlg.files_tree is not None)
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([AddRequest("file", payload.torrent), AddRequest("magnet", magnet)])
    file_tid = next(v.tid for v in engine.torrents() if v.total_size > 0)
    assert moved == [[file_tid]]


def test_add_dialog_defaults_to_download_dir_then_last_dir(window, tmp_path, dialogs, messages):
    magnet = "magnet:?xt=urn:btih:" + "cd" * 20
    dialogs.answer = lambda dlg: QDialog.DialogCode.Rejected
    window.handle_requests([AddRequest("magnet", magnet)])
    assert dialogs[0].dir_edit.text() == str(tmp_path / "Загрузки")
    assert dialogs[0].files_tree is None

    window._settings.last_save_dir = str(tmp_path / "последняя")
    window.handle_requests([AddRequest("magnet", magnet)])
    assert len(dialogs) == 2  # a cancelled request can be repeated
    assert dialogs[1].dir_edit.text() == str(tmp_path / "последняя")


def test_requests_open_dialogs_one_after_another(window, engine, payload, dialogs, messages):
    magnet = "magnet:?xt=urn:btih:" + "ef" * 20
    window.handle_requests([AddRequest("file", payload.torrent), AddRequest("magnet", magnet)])
    assert [d.files_tree is None for d in dialogs] == [False, True]
    assert len(engine.torrents()) == 2


def test_already_added_shows_message_once_and_selects_row(window, engine, payload, tmp_path,
                                                          dialogs, messages):
    info, warning = messages
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    req = AddRequest("file", payload.torrent)
    window.handle_requests([req])
    assert info.calls == [("Этот торрент уже есть в списке",)]
    assert window.selected_tids() == [tid]

    # The same request again a moment later (a retried send): no dialog, no message.
    window.torrent_list.clearSelection()
    window.handle_requests([req])
    assert len(dialogs) == 1
    assert info.calls == [("Этот торрент уже есть в списке",)]
    assert window.selected_tids() == [tid]
    assert warning.calls == []


def test_duplicate_request_arriving_during_dialog_is_dropped(window, engine, payload, dialogs,
                                                             messages):
    req = AddRequest("file", payload.torrent)

    def answer(dlg):
        if len(dialogs) == 1:
            window.handle_requests([req])  # delivered again while the dialog is open
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([req])
    assert len(dialogs) == 1
    assert len(engine.torrents()) == 1
    assert messages[0].calls == [] and messages[1].calls == []


def test_invalid_torrent_file_shows_error(window, engine, tmp_path, dialogs, messages):
    bad = tmp_path / "плохой.torrent"
    bad.write_bytes(b"not a torrent")
    window.handle_requests([AddRequest("file", str(bad)),
                            AddRequest("file", str(tmp_path / "нет.torrent"))])
    assert dialogs == []
    texts = [c[0] for c in messages[1].calls]
    assert len(texts) == 2
    assert all(t.startswith("Не удалось открыть торрент: ") for t in texts)
    assert engine.torrents() == []


def test_invalid_magnet_shows_error(window, engine, dialogs, messages):
    window.handle_requests([AddRequest("magnet", "magnet:?xt=urn:btih:zzz")])
    [(text,)] = messages[1].calls
    assert text.startswith("Не удалось открыть торрент: ")
    assert engine.torrents() == []


def test_add_file_action_opens_torrent_picker(window, monkeypatch, payload):
    picker = Recorder(([payload.torrent], ""))
    monkeypatch.setattr(main_window.QFileDialog, "getOpenFileNames", picker)
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    assert window.act_add_file.isEnabled()
    window.add_button.click()
    assert "*.torrent" in picker.calls[0][3]
    assert handled.calls == [([AddRequest("file", payload.torrent)],)]


def test_add_magnet_action_prefills_magnet_from_clipboard(window, monkeypatch):
    magnet = "magnet:?xt=urn:btih:" + "12" * 20
    monkeypatch.setattr(window, "_clipboard_text", lambda: "  " + magnet + "\n")
    prompts = []

    def fake_exec(dlg):
        prompts.append(dlg.textValue())
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(main_window.QInputDialog, "exec", fake_exec)
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    window.magnet_button.click()
    assert prompts == [magnet]
    assert handled.calls == [([AddRequest("magnet", magnet)],)]

    # Anything else in the clipboard is not offered.
    monkeypatch.setattr(window, "_clipboard_text", lambda: "просто текст")
    window.act_add_magnet.trigger()
    assert prompts[-1] == ""


def test_link_dialog_buttons_are_russian(qtbot, window):
    dlg = main_window.link_dialog(window, "magnet:?xt=urn:btih:" + "12" * 20)
    qtbot.addWidget(dlg)
    assert dlg.windowTitle() == "Добавить по ссылке"
    assert (dlg.okButtonText(), dlg.cancelButtonText()) == ("Добавить", "Отмена")
    assert dlg.textValue().startswith("magnet:?")


def test_remove_action_and_removed_event_go_to_remove_flow(qtbot, window, engine, payload,
                                                           tmp_path):
    class FlowRecorder:
        def __init__(self):
            self.started, self.events = [], []

        def start(self, tids):
            self.started.append(tids)
            engine.remove(tids)

        def on_event(self, ev):
            self.events.append(ev)

    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    assert not window.act_remove.isEnabled()
    _select_row(window, 0)
    flow = window.remove_flow = FlowRecorder()
    window.remove_button.click()
    assert flow.started == [[tid]]
    qtbot.waitUntil(lambda: TorrentRemoved(tid) in flow.events, timeout=5000)
    qtbot.waitUntil(lambda: window.cards_stack.currentWidget() is window.empty_state,
                    timeout=5000)


def _items(menu):
    return [a for a in menu.actions() if not a.isSeparator()]


def _item(menu, text):
    return next(a for a in _items(menu) if a.text() == text)


MENU_TEXTS = ["Скачивать первым", "Приоритет", "Раздавать до", "Категория", "Открыть папку",
              "Скопировать magnet-ссылку", "Проверить файлы", "Удалить…"]


def test_context_menu_items_and_order(qtbot, window, engine, payload, tmp_path):
    menu = window.context_menu()
    assert [a.text() for a in _items(menu)] == ["Пауза"] + MENU_TEXTS
    assert not any(a.isEnabled() for a in _items(menu))

    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    menu = window.context_menu()
    # Все выделенные на паузе — «Продолжить»; разделители перед «Проверить файлы» и «Удалить…».
    assert [a.isSeparator() for a in menu.actions()] == [
        False, False, False, False, False, False, False, True, False, True, False]
    assert [a.text() for a in _items(menu)] == ["Продолжить"] + MENU_TEXTS
    assert all(a.isEnabled() for a in _items(menu))
    # Красный значок корзины у «Удалить…».
    assert not _item(menu, "Удалить…").icon().isNull()

    sub = _item(menu, "Приоритет").menu()
    assert sub is not None and sub.toolTipsVisible()
    prios = sub.actions()
    assert [a.text() for a in prios] == ["Высокий", "Обычный", "Низкий"]
    assert [a.toolTip() for a in prios] == [
        "Высокий — начнёт качаться сразу, остальные подождут",
        "Обычный — в порядке очереди",
        "Низкий — начнёт, когда закончится другая загрузка"]
    assert all(a.isCheckable() for a in prios)
    assert prios[0].actionGroup() is not None and prios[0].actionGroup().isExclusive()
    assert [a.isChecked() for a in prios] == [False, True, False]
    shown = [a.text() for a in _items(menu) + prios] + [a.toolTip() for a in prios]
    assert [t for t in shown if forbidden_words(t)] == []

    engine.resume([tid])
    qtbot.waitUntil(lambda: window.model.view_at(0).state != "paused", timeout=5000)
    assert _items(window.context_menu())[0].text() == "Пауза"
    _item(window.context_menu(), "Пауза").trigger()
    qtbot.waitUntil(lambda: window.model.view_at(0).state == "paused", timeout=5000)


def test_menu_high_priority_changes_view(qtbot, window, engine, payload, tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    sub = _item(window.context_menu(), "Приоритет").menu()
    _item(sub, "Высокий").trigger()
    _tick(qtbot, window)
    assert window.model.view_at(0).priority == "high"
    assert [v.priority for v in engine.torrents() if v.tid == tid] == ["high"]
    prios = _item(window.context_menu(), "Приоритет").menu().actions()
    assert [a.isChecked() for a in prios] == [True, False, False]


def test_menu_move_to_top_recheck_and_remove(qtbot, window, engine, payload, tmp_path,
                                            monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    moved, rechecked, removed = Recorder(), Recorder(), Recorder()
    monkeypatch.setattr(engine, "move_to_top", moved)
    monkeypatch.setattr(engine, "recheck", rechecked)
    monkeypatch.setattr(window.remove_flow, "start", removed)
    menu = window.context_menu()
    for text in ("Скачивать первым", "Проверить файлы", "Удалить…"):
        _item(menu, text).trigger()
    assert moved.calls == [([tid],)]
    assert rechecked.calls == [([tid],)]
    assert removed.calls == [([tid],)]


def test_menu_copies_magnet_link(qtbot, window, engine, payload, tmp_path, monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    copied = Recorder()
    monkeypatch.setattr(window.torrent_actions, "set_clipboard_text", copied)
    _item(window.context_menu(), "Скопировать magnet-ссылку").trigger()
    [(text,)] = copied.calls
    assert text.startswith("magnet:?") and tid in text


def test_menu_open_folder_opens_content_path(qtbot, window, engine, payload, tmp_path,
                                             monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    opened = Recorder()
    monkeypatch.setattr(main_window.os, "startfile", opened)
    _item(window.context_menu(), "Открыть папку").trigger()
    assert opened.calls == [(engine.content_path(tid),)]
    assert engine.content_path(tid) == str(tmp_path / "dl" / "Сериал S01")
    # Кнопка панели и кнопка карточки — то же самое.
    window.act_open_folder.trigger()
    window.torrent_list.open_folder_requested.emit(tid)
    assert opened.calls == [(engine.content_path(tid),)] * 3


def test_toolbar_recheck_action(qtbot, window, engine, payload, tmp_path, monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    rechecked = Recorder()
    monkeypatch.setattr(engine, "recheck", rechecked)
    window.act_recheck.trigger()
    assert rechecked.calls == [([tid],)]


def test_more_button_menu_on_unselected_card_selects_it(qtbot, window, engine, tmp_path,
                                                        monkeypatch):
    first = make_payload(tmp_path / "a", "Первый")
    second = make_payload(tmp_path / "b", "Второй")
    t1 = engine.add_torrent_file(first.torrent, str(tmp_path / "dl"), start=False)
    t2 = engine.add_torrent_file(second.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    window.select_tid(t1)
    shown = []
    monkeypatch.setattr(main_window.QMenu, "popup",
                        lambda self, pos, *a: shown.append((self, pos)))
    inside = window.mapToGlobal(QPoint(10, 20))
    window.torrent_list.menu_requested.emit(t2, inside)
    assert window.selected_tids() == [t2]
    [(menu, pos)] = shown
    assert pos == inside
    assert [a.text() for a in _items(menu)] == ["Продолжить"] + MENU_TEXTS

    # У правого края окна меню сдвигается влево и не вылезает за окно.
    right = window.mapToGlobal(QPoint(window.width(), 0)).x()
    window.torrent_list.menu_requested.emit(t2, QPoint(right - 5, inside.y()))
    menu, pos = shown[-1]
    assert pos.y() == inside.y()
    assert pos.x() + menu.sizeHint().width() <= right


def test_more_menu_stays_on_the_card(qtbot, window, engine, payload, tmp_path, monkeypatch):
    # Как в макете: меню «⋯» не выходит за правый край карточки (и на полосу прокрутки).
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    shown = []
    monkeypatch.setattr(main_window.QMenu, "popup",
                        lambda self, pos, *a: shown.append((self, pos)))
    view = window.torrent_list
    index = view.model().index(0, 0)
    card = view.visualRect(index)
    more = view.itemDelegate().button_rects(card, index.data(VIEW_ROLE), True)["more"]
    window.torrent_list.menu_requested.emit(tid, view.viewport().mapToGlobal(more.bottomLeft()))
    menu, pos = shown[-1]
    card_right = view.viewport().mapToGlobal(card.topRight()).x() + 1
    assert pos.x() + menu.sizeHint().width() == card_right
    assert pos.y() == view.viewport().mapToGlobal(more.bottomLeft()).y()


def _card_button(window, row: int, key: str) -> QPoint:
    view = window.torrent_list
    index = view.model().index(row, 0)
    rects = view.itemDelegate().button_rects(view.visualRect(index), index.data(VIEW_ROLE), True)
    return rects[key].center()


def test_card_toggle_button_pauses_and_resumes(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    window.show()
    qtbot.waitUntil(lambda: window.model.rowCount() == 1
                    and window.model.view_at(0).state != "paused", timeout=5000)
    viewport = window.torrent_list.viewport()
    qtbot.mouseClick(viewport, Qt.MouseButton.LeftButton, pos=_card_button(window, 0, "toggle"))
    qtbot.waitUntil(lambda: window.model.view_at(0).state == "paused", timeout=5000)
    qtbot.mouseClick(viewport, Qt.MouseButton.LeftButton, pos=_card_button(window, 0, "toggle"))
    qtbot.waitUntil(lambda: window.model.view_at(0).state != "paused", timeout=5000)


def test_double_click_opens_folder_only_when_finished(qtbot, window, engine, payload, tmp_path,
                                                      monkeypatch):
    other = make_payload(tmp_path / "b", "Второй")
    done = engine.add_torrent_file(payload.torrent, str(payload.parent))
    unfinished = engine.add_torrent_file(other.torrent, str(tmp_path / "dl"), start=False)
    qtbot.waitUntil(lambda: any(v.tid == done and v.state == "seeding"
                                for v in window.model.views()), timeout=15000)
    opened = Recorder()
    monkeypatch.setattr(main_window.os, "startfile", opened)
    window.torrent_list.activated_tid.emit(unfinished)
    assert opened.calls == []
    window.torrent_list.activated_tid.emit(done)
    assert opened.calls == [(str(payload.parent / "Сериал S01"),)]


def test_finished_torrent_waiting_in_queue_is_finished():
    base = TorrentView(tid="t", name="t", total_size=1000, progress=1.0, state="queued",
                       down_rate=0, up_rate=0, seeds=0, peers=0, seeds_total=0, peers_total=0,
                       eta=None, ratio=0.0, added=0, save_path="C:/dl", error="")
    assert torrent_actions.is_finished(base)
    assert not torrent_actions.is_finished(replace(base, progress=0.5))


def test_double_click_on_finished_waiting_torrent_opens_folder(qtbot, window, engine, payload,
                                                               tmp_path, monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    view = window.model.view_at(0)
    monkeypatch.setattr(window.torrent_actions, "_view_of",
                        lambda t: replace(view, state="queued", progress=1.0))
    opened = Recorder()
    monkeypatch.setattr(main_window.os, "startfile", opened)
    window.torrent_list.activated_tid.emit(tid)
    assert len(opened.calls) == 1


def test_open_folder_never_launches_a_file(qtbot, window, engine, payload, tmp_path,
                                           monkeypatch):
    # На месте папки торрента лежит файл: открывается папка сохранения, а не файл.
    dl = tmp_path / "dl"
    dl.mkdir()
    tid = engine.add_torrent_file(payload.torrent, str(dl), start=False)
    (dl / "Сериал S01").write_text("x")
    assert engine.content_path(tid) == str(dl / "Сериал S01")
    _tick(qtbot, window)
    opened = Recorder()
    monkeypatch.setattr(main_window.os, "startfile", opened)
    window.torrent_list.open_folder_requested.emit(tid)
    assert opened.calls == [(str(dl),)]


def test_card_resume_button_retries_errored_torrent(qtbot, window, engine, payload, tmp_path,
                                                    monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    view = window.model.view_at(0)
    monkeypatch.setattr(window.torrent_actions, "_view_of",
                        lambda t: replace(view, state="error", error_kind="disk_full"))
    resumed, paused = Recorder(), Recorder()
    monkeypatch.setattr(engine, "resume", resumed)
    monkeypatch.setattr(engine, "pause", paused)
    window.torrent_list.toggle_requested.emit(tid)
    assert resumed.calls == [([tid],)] and paused.calls == []


def test_hidden_details_panel_is_not_refreshed(qtbot, window, engine, payload, tmp_path,
                                               monkeypatch):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    window.show()
    qtbot.waitExposed(window)
    _tick(qtbot, window)
    _select_row(window, 0)
    window.timer.stop()
    # Панель показана вместе с первым торрентом; разделитель отдаёт ей место после раскладки.
    qtbot.waitUntil(lambda: window.splitter.sizes()[1] > 0, timeout=3000)
    refreshed = Recorder()
    monkeypatch.setattr(window.details, "set_torrent", refreshed)
    window._tick()
    assert len(refreshed.calls) == 1
    # Панель свёрнута разделителем.
    total = sum(window.splitter.sizes())
    window.splitter.setSizes([total, 0])
    assert window.splitter.sizes()[1] == 0
    window._tick()
    assert len(refreshed.calls) == 1
    # Снова видна — обновляется.
    window.splitter.setSizes([total - 190, 190])
    window._tick()
    assert len(refreshed.calls) >= 2
    # Окно скрыто (в трее).
    count = len(refreshed.calls)
    window.hide()
    window._tick()
    assert len(refreshed.calls) == count


@pytest.fixture
def relocate_dialogs(window, monkeypatch):
    """Подменяет пояснение перед выбором папки и сам выбор папки."""
    class Answers:
        confirm = True
        folder = ""

    answers = Answers()
    confirms, pickers = Recorder(), Recorder()

    def confirm(*args):
        confirms(*args)
        return answers.confirm

    def pick(*args):
        pickers(*args)
        return answers.folder

    monkeypatch.setattr(window.torrent_actions, "confirm_relocate", confirm)
    monkeypatch.setattr(torrent_actions.QFileDialog, "getExistingDirectory", pick)
    answers.confirms, answers.pickers = confirms, pickers
    return answers


def test_relocate_box_explains_and_offers_choice(window):
    box, choose = torrent_actions.relocate_box(window)
    try:
        assert box.text() == i18n.t("relocate.note")
        assert choose.text() == "Выбрать папку…"
        assert sorted(b.text() for b in box.buttons()) == ["Выбрать папку…", "Отмена"]
        assert box.defaultButton() is choose
    finally:
        box.deleteLater()


def test_relocate_cancelled_changes_nothing(qtbot, window, engine, payload, tmp_path,
                                           monkeypatch, relocate_dialogs):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    moved = Recorder()
    monkeypatch.setattr(engine, "relocate", moved)
    relocate_dialogs.confirm = False
    window.torrent_list.relocate_requested.emit(tid)
    assert len(relocate_dialogs.confirms.calls) == 1
    assert relocate_dialogs.pickers.calls == []
    relocate_dialogs.confirm, relocate_dialogs.folder = True, ""
    window.torrent_list.relocate_requested.emit(tid)
    assert len(relocate_dialogs.pickers.calls) == 1
    assert moved.calls == []


def test_relocate_flow_clears_folder_error(qtbot, window, engine, make_engine, payload, tmp_path,
                                           relocate_dialogs, messages):
    # Вместо папки сохранения лежит файл: торрент встаёт с ошибкой «Папка не найдена».
    seed = make_engine("seed")
    seed.add_torrent_file(payload.torrent, str(payload.parent))
    blocker = tmp_path / "blocker"
    blocker.write_text("x")
    tid = engine.add_torrent_file(payload.torrent, str(blocker / "dl"))
    engine.connect_peer(tid, "127.0.0.1", seed.listen_port())

    def errored():
        seed.poll()
        return any(v.tid == tid and v.state == "error" for v in window.model.views())

    qtbot.waitUntil(errored, timeout=30000)
    view = window.model.view_at(window.model.row_of(tid))
    assert view.error_kind == "not_found"
    seed.shutdown()

    new = tmp_path / "новая"
    shutil.copytree(payload.parent, new)
    relocate_dialogs.folder = str(new)
    window.torrent_list.relocate_requested.emit(tid)
    assert len(relocate_dialogs.confirms.calls) == 1
    # Выбор папки начинается с ближайшей существующей папки над прежней.
    assert relocate_dialogs.pickers.calls[0][2] == str(tmp_path)

    def fixed():
        v = window.model.view_at(window.model.row_of(tid))
        return v.error_kind == "" and v.state != "error" and v.save_path == str(new)

    qtbot.waitUntil(fixed, timeout=30000)
    assert messages[1].calls == []


def test_open_missing_folder_warns(qtbot, window, engine, payload, tmp_path, monkeypatch,
                                   messages):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)

    def missing(path):
        raise FileNotFoundError(2, "not found", path)

    monkeypatch.setattr(main_window.os, "startfile", missing)
    window.act_open_folder.trigger()
    [(text,)] = messages[1].calls
    assert str(tmp_path / "dl") in text


def _mime(*paths):
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(str(p)) for p in paths])
    return mime


def test_drop_torrent_files_into_window(qtbot, window, monkeypatch, payload, tmp_path):
    other = tmp_path / "readme.txt"
    other.write_text("x")
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)

    mime = _mime(payload.torrent, other)  # the events keep only a pointer: hold a reference
    pos, actions = QPointF(window.rect().center()), Qt.DropAction.CopyAction
    enter = QDragEnterEvent(pos, actions, mime, Qt.MouseButton.LeftButton,
                            Qt.KeyboardModifier.NoModifier)
    window.dragEnterEvent(enter)
    assert enter.isAccepted()
    drop = QDropEvent(pos, actions, mime, Qt.MouseButton.LeftButton,
                      Qt.KeyboardModifier.NoModifier)
    window.dropEvent(drop)
    # Handled after the drop returns: a modal dialog inside it would block Explorer.
    assert handled.calls == []
    qtbot.waitUntil(lambda: len(handled.calls) == 1, timeout=2000)
    [(reqs,)] = handled.calls
    assert [(r.kind, os.path.normcase(r.value)) for r in reqs] == [
        ("file", os.path.normcase(payload.torrent))]


def test_drag_without_torrent_is_ignored(window, tmp_path):
    other = tmp_path / "readme.txt"
    other.write_text("x")
    mime = _mime(other)  # the event keeps only a pointer: hold a reference
    enter = QDragEnterEvent(QPointF(window.rect().center()), Qt.DropAction.CopyAction, mime,
                            Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
    enter.ignore()
    window.dragEnterEvent(enter)
    assert not enter.isAccepted()
    assert window.acceptDrops()


# --- меню шестерёнки, обновления, тема ---

def test_gear_menu_has_settings_updates_about_exit(window, monkeypatch):
    actions = window.gear_menu.actions()
    assert [a.isSeparator() for a in actions] == [
        False, False, True, False, True, False, False, False, True, False]
    items = [a for a in actions if not a.isSeparator()]
    assert [a.text() for a in items] == [
        "Поделиться…", "Перенести из другой программы…",
        "Выключить компьютер, когда всё скачается", "Настройки…",
        "Проверить обновления…", "О программе", "Выход"]
    assert items == [window.act_share, window.act_import, window.act_shutdown_when_done,
                     window.act_settings, window.act_check_updates, window.act_about,
                     window.act_exit]
    shown = []
    monkeypatch.setattr(window.gear_menu, "popup", lambda pos, *a: shown.append(pos))
    window.gear_button.click()
    assert len(shown) == 1 and isinstance(shown[0], QPoint)
    assert window.gear_button.toolTip() == "Настройки и меню"


def test_check_updates_action_runs_controller_and_is_disabled_while_busy(window, monkeypatch):
    calls = []
    monkeypatch.setattr(window.updates, "check_now", lambda: calls.append(1))
    window.act_check_updates.trigger()
    assert calls == [1]
    assert window.act_check_updates.isEnabled()
    window.updates.busy_changed.emit(True)
    assert not window.act_check_updates.isEnabled()
    window.updates.busy_changed.emit(False)
    assert window.act_check_updates.isEnabled()


def test_about_shows_version_and_source(window, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    from torrentclient import __version__
    shown = []
    monkeypatch.setattr(QMessageBox, "about", staticmethod(lambda *a: shown.append(a)))
    window.act_about.trigger()
    [(parent, title, text)] = shown
    assert parent is window
    assert f"Sparrow Torrent {__version__}" in text and title == "О программе"
    assert "Исходный код: https://github.com/Fazilbek-dev/SparrowTorrent" in text


def test_update_controller_uses_window_settings(window, engine, monkeypatch):
    saved = []
    monkeypatch.setattr(window._storage, "save_settings", saved.append)
    monkeypatch.setattr(engine, "apply_settings", lambda s: None)
    assert window.updates._get_settings() is window._settings
    new = replace(window._settings, skipped_version="0.2.0")
    window.updates._save_settings(new)
    assert window._settings is new and saved == [new]
    # Автопроверка включена в __init__: часовой таймер идёт.
    assert window.updates._timer.isActive()


def test_apply_settings_reapplies_theme(qtbot, engine, tmp_path, monkeypatch):
    class FakeTheme:
        def __init__(self):
            self.applied = []

        def apply(self, s):
            self.applied.append(s)

    theme = FakeTheme()
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(), theme=theme)
    qtbot.addWidget(w)
    try:
        monkeypatch.setattr(engine, "apply_settings", lambda s: None)
        w._apply_settings(replace(w._settings, accent="pink"))
        assert [s.accent for s in theme.applied] == ["pink"]
        # Настройки, не влияющие на вид, тему не трогают.
        w._apply_settings(replace(w._settings, upload_limit_kib=10))
        assert len(theme.applied) == 1
        w._apply_settings(replace(w._settings, large_text=True))
        assert theme.applied[-1].large_text is True
    finally:
        w.timer.stop()


def test_settings_preview_applies_only_appearance(qtbot, engine, tmp_path, monkeypatch):
    """Предпросмотр из настроек меняет только тему: на диск не пишет, движок не трогает."""
    class FakeTheme:
        def __init__(self):
            self.applied = []

        def apply(self, s):
            self.applied.append(s)

    class FakeDialog:
        def __init__(self, s, parent, *, preview, **_kw):
            self.s = s
            preview(replace(s, theme="light", upload_limit_kib=77))
            preview(s)

        def exec(self):
            return QDialog.DialogCode.Rejected

        def deleteLater(self):
            pass

    theme = FakeTheme()
    storage = Storage(tmp_path / "data")
    w = MainWindow(engine, storage, Settings(), theme=theme)
    qtbot.addWidget(w)
    try:
        applied, saved = [], []
        monkeypatch.setattr(engine, "apply_settings", applied.append)
        monkeypatch.setattr(storage, "save_settings", saved.append)
        monkeypatch.setattr(main_window, "SettingsDialog", FakeDialog)
        before = w._settings
        w.open_settings()
        assert [s.theme for s in theme.applied] == ["light", "dark"]
        assert applied == [] and saved == []
        assert w._settings is before
    finally:
        w.timer.stop()


# --- запоминание окна ---

@pytest.fixture
def quits(monkeypatch):
    calls = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: calls.append(1)))
    return calls


def _rect_on_screen(window) -> QRect:
    """900×600 в точке (120, 90). Без шрифтов (offscreen без QT_QPA_FONTDIR) подписи шире, и
    окно не ужимается до 900 — тогда берётся его наименьший размер."""
    avail = _avail()
    least = window.minimumSizeHint()
    return QRect(avail.x() + 120, avail.y() + 90, max(900, least.width()),
                 max(600, least.height()))


def test_geometry_remembered_after_hiding_to_tray(qtbot, engine, tmp_path):
    storage = Storage(tmp_path / "data")
    w1 = MainWindow(engine, storage, Settings(close_to_tray=True))
    qtbot.addWidget(w1)
    least = w1.minimumSizeHint()
    _need_screen(120 + max(900, least.width()) + 40, 90 + max(600, least.height()) + 80)
    w1.tray.available = True
    rect = _rect_on_screen(w1)
    w1.setGeometry(rect)
    w1.show()
    w1.close()
    assert not w1.isVisible()
    w1.timer.stop()
    saved = storage.load_settings()
    assert saved.window_geometry != ""

    w2 = MainWindow(engine, storage, saved)
    qtbot.addWidget(w2)
    w2.timer.stop()
    assert w2.geometry() == rect


def test_maximized_state_remembered_on_exit(qtbot, engine, tmp_path, quits):
    storage = Storage(tmp_path / "data")
    w1 = MainWindow(engine, storage, Settings())
    qtbot.addWidget(w1)
    w1.show()
    w1.showMaximized()
    w1.quit_app()
    assert quits == [1]
    w1.timer.stop()
    w2 = MainWindow(engine, storage, storage.load_settings())
    qtbot.addWidget(w2)
    w2.timer.stop()
    assert w2.windowState() & Qt.WindowState.WindowMaximized


@pytest.mark.parametrize("junk", ["это не base64!!", base64.b64encode(b"garbage").decode(), "=="])
def test_garbage_geometry_is_ignored(qtbot, engine, tmp_path, junk):
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(window_geometry=junk))
    qtbot.addWidget(w)
    w.timer.stop()
    assert _avail().contains(w.geometry())


def test_geometry_off_all_screens_moves_to_primary_center(qtbot, engine, tmp_path, monkeypatch):
    storage = Storage(tmp_path / "data")
    w1 = MainWindow(engine, storage, Settings())
    qtbot.addWidget(w1)
    w1.timer.stop()
    least = w1.minimumSizeHint()
    _need_screen(120 + max(900, least.width()) + 40, 90 + max(600, least.height()) + 80)
    rect = _rect_on_screen(w1)
    w1.setGeometry(rect)
    w1.save_window_geometry()
    # Монитор, где было окно, отключён: остался один экран далеко справа.
    far = QRect(5000, 0, 1600, 900)
    monkeypatch.setattr(window_geometry, "available_screens", lambda: ([far], far))
    w2 = MainWindow(engine, storage, storage.load_settings())
    qtbot.addWidget(w2)
    w2.timer.stop()
    assert far.contains(w2.geometry())
    # По центру с учётом рамки и заголовка окна (их размера до показа ещё нет).
    assert (w2.geometry().center() - far.center()).manhattanLength() <= 16
    assert w2.size() == rect.size()


def test_fit_on_screens():
    screens = [QRect(0, 0, 1920, 1040), QRect(1920, 0, 1280, 984)]
    inside = QRect(100, 100, 800, 600)
    assert fit_on_screens(inside, screens, screens[0]) == inside
    # Частично на втором экране — остаётся как есть.
    edge = QRect(3000, 100, 800, 600)
    assert fit_on_screens(edge, screens, screens[0]) == edge
    gone = QRect(-5000, 100, 800, 600)
    moved = fit_on_screens(gone, screens, screens[0])
    assert moved.size() == gone.size()
    assert (moved.center() - screens[0].center()).manhattanLength() <= 16
    huge = QRect(-5000, 0, 4000, 3000)
    moved = fit_on_screens(huge, screens, screens[0])
    assert screens[0].contains(moved)


def test_geometry_saved_when_windows_session_ends(qtbot, engine, tmp_path):
    # Qt 6 в конце сеанса окна не закрывает: положение сохраняет commitDataRequest.
    from PySide6.QtCore import SIGNAL

    app = QGuiApplication.instance()
    signal = SIGNAL("commitDataRequest(QSessionManager&)")
    before = app.receivers(signal)
    storage = Storage(tmp_path / "data")
    w = MainWindow(engine, storage, Settings())
    qtbot.addWidget(w)
    w.timer.stop()
    assert app.receivers(signal) == before + 1
    assert storage.load_settings().window_geometry == ""
    w._on_commit_data(None)
    assert storage.load_settings().window_geometry == w._settings.window_geometry != ""


@pytest.mark.parametrize("themed", [False, True])
def test_window_fits_small_laptop(qtbot, engine, tmp_path, clean_app, themed):
    # 1280 px при масштабе 150 % — 853 логических пикселя: окно должно помещаться с запасом.
    from torrentclient.ui.theme import ThemeManager

    if themed:
        ThemeManager(clean_app).apply(Settings())
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings())
    qtbot.addWidget(w)
    w.timer.stop()
    assert w.minimumSizeHint().width() <= 800


def _missing_glyphs(text: str, font: QFont) -> str:
    """Буквы `text`, которых нет ни в шрифте, ни в запасных (их рисуют квадратиками)."""
    layout = QTextLayout(text, font)
    layout.beginLayout()
    layout.createLine()
    layout.endLayout()
    missing = sum(list(run.glyphIndexes()).count(0) for run in layout.glyphRuns())
    return "" if not missing else text


@pytest.mark.parametrize("themed", [False, True])
@pytest.mark.parametrize("code", i18n.LANGUAGES)
def test_every_language_fits_800_px(code, themed, qtbot, engine, tmp_path, clean_app):
    """Длинные переводы (немецкий, французский) и иероглифы не раздвигают окна: главное окно и
    настройки помещаются в 800 px при обычном размере текста. Шрифты — настоящие (conftest):
    все буквы подписей есть, иначе ширина посчитана по квадратикам."""
    from torrentclient.ui.settings_dialog import SettingsDialog
    from torrentclient.ui.theme import ThemeManager

    settings = Settings(language=code, large_text=False)
    i18n.set_language(code)
    try:
        if themed:
            ThemeManager(clean_app).apply(settings)
        w = MainWindow(engine, Storage(tmp_path / "data"), settings)
        qtbot.addWidget(w)
        w.timer.stop()
        dialog = SettingsDialog(settings)
        qtbot.addWidget(dialog)
        texts = (i18n.t("main.add_button"), i18n.t("settings.section.appearance"),
                 i18n.t("status.seeding"))
        missing = [t for t in texts if _missing_glyphs(t, w.font())]
        assert missing == [], "нет шрифта для этих букв: см. _CJK_FONTS в tests/conftest.py"
        assert w.minimumSizeHint().width() <= 800
        assert dialog.minimumSizeHint().width() <= 800
    finally:
        i18n.set_language("ru")


def test_toolbar_buttons_become_icons_when_narrow(qtbot, window):
    _need_screen(1300, 800)
    window.resize(1180, 720)
    window.show()
    qtbot.waitUntil(lambda: window.toolbar.width() >= 1100, timeout=2000)
    buttons = (window.magnet_button, window.resume_button, window.pause_button,
               window.remove_button)
    assert not any(b.is_compact() for b in buttons)
    window.resize(window.minimumSizeHint().width(), 720)
    qtbot.waitUntil(lambda: all(b.is_compact() for b in buttons), timeout=2000)
    assert window.pause_button.toolTip() == "Пауза"
    assert window.pause_button.text() == "Пауза"
    assert not window.add_button.is_compact()
    window.resize(1180, 720)
    qtbot.waitUntil(lambda: not any(b.is_compact() for b in buttons), timeout=2000)


def test_search_has_clear_button(window):
    assert window.search_edit.isClearButtonEnabled()


@pytest.mark.parametrize("large", [False, True])
def test_gear_icon_is_centred(qtbot, clean_app, engine, tmp_path, large):
    """Значок шестерёнки ровно по центру квадратной кнопки: отступы слева и справа, сверху и
    снизу одинаковые (нечётный значок в чётной кнопке съезжал на пиксель влево и вверх)."""
    from torrentclient.ui.theme import ThemeManager

    settings = Settings(download_dir=str(tmp_path / "Загрузки"), large_text=large)
    theme = ThemeManager(QApplication.instance())
    theme.apply(settings)
    w = MainWindow(engine, Storage(tmp_path / "data"), settings, theme=theme)
    qtbot.addWidget(w)
    w.timer.stop()
    b = w.gear_button
    r = b.icon_rect()
    assert b.width() == b.height()
    assert r.left() == b.width() - 1 - r.right()
    assert r.top() == b.height() - 1 - r.bottom()


def test_add_file_passes_programs_skipped_by_dialog(window, engine, tmp_path, dialogs, messages):
    from conftest import make_payload
    payload = make_payload(tmp_path / "p", file_names=("фильм.mkv", "codec.exe"))
    window.handle_requests([AddRequest("file", payload.torrent)])
    [view] = engine.torrents()
    exe = next(f.index for f in engine.files(view.tid) if f.path.endswith("codec.exe"))
    assert engine.skipped_programs(view.tid) == [exe]


@pytest.mark.parametrize("code", ["ru", "en", "de", "es", "fr", "ja", "pt", "tr", "uk", "uz", "zh"])
def test_about_names_author(window, monkeypatch, code):
    from PySide6.QtWidgets import QMessageBox

    from torrentclient import AUTHOR, i18n
    shown = []
    monkeypatch.setattr(QMessageBox, "about", lambda parent, title, text: shown.append(text))
    i18n.set_language(code)
    try:
        window.show_about()
    finally:
        i18n.set_language("ru")
    assert AUTHOR == "Fazilbek (Fazilbek-dev)"
    assert AUTHOR in shown[0]


def test_vpn_guard_drives_status_and_tray(qtbot, engine, tmp_path, monkeypatch):
    from torrentclient.netif import Adapter
    box = {"list": [Adapter("{vpn}", "WireGuard", True, ("127.0.0.1",))]}
    s = Settings(download_dir=str(tmp_path / "dl"), hide_mode="vpn", vpn_adapter="{vpn}")
    w = MainWindow(engine, Storage(tmp_path / "data"), s, list_adapters=lambda: box["list"])
    qtbot.addWidget(w)
    notices = []
    monkeypatch.setattr(w.tray, "notify_vpn", notices.append)
    w._check_vpn()
    assert w.status_panel.privacy_label.text() == "Через VPN"
    box["list"] = []
    w._check_vpn()
    assert w.status_panel.privacy_label.text() == "VPN отключён — торренты на паузе"
    box["list"] = [Adapter("{vpn}", "WireGuard", True, ("127.0.0.1",))]
    w._check_vpn()
    assert notices == [False, True]
    w.timer.stop()


def test_proxy_checked_after_save_and_warns(qtbot, engine, tmp_path, monkeypatch):
    from torrentclient.proxy_check import ProxyCheck
    calls = []

    def check(host, port, user, password, **kw):
        calls.append(host)
        return ProxyCheck("auth_failed")

    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(download_dir=str(tmp_path)),
                   check_proxy=check)
    qtbot.addWidget(w)
    warnings = []
    monkeypatch.setattr(w, "_show_warning", warnings.append)
    new = Settings(download_dir=str(tmp_path), hide_mode="proxy", proxy_host="127.0.0.1",
                   proxy_port=1, listen_port=w._settings.listen_port)
    w._apply_settings(new)
    qtbot.waitUntil(lambda: bool(warnings), timeout=3000)
    assert calls == ["127.0.0.1"]
    assert "логин" in warnings[0].lower() or "парол" in warnings[0].lower()
    assert w.status_panel.privacy_label.text() == "Прокси не отвечает"
    w._apply_settings(replace(new, theme="light"))  # прокси не менялся — без новой проверки
    qtbot.wait(100)
    assert calls == ["127.0.0.1"]
    w.timer.stop()


def test_stale_proxy_answer_is_ignored(qtbot, engine, tmp_path, monkeypatch):
    import threading

    from torrentclient.proxy_check import ProxyCheck
    gate = threading.Event()

    def check(host, port, user, password, **kw):
        if host == "slow.example":
            gate.wait(5)
            return ProxyCheck("unreachable", "timeout")
        return ProxyCheck("ok")

    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(download_dir=str(tmp_path)),
                   check_proxy=check)
    qtbot.addWidget(w)
    warnings = []
    monkeypatch.setattr(w, "_show_warning", warnings.append)
    base = Settings(download_dir=str(tmp_path), hide_mode="proxy", proxy_port=1080,
                    listen_port=w._settings.listen_port)
    w._apply_settings(replace(base, proxy_host="slow.example"))
    w._apply_settings(replace(base, proxy_host="good.example"))
    qtbot.waitUntil(lambda: w.status_panel.privacy_label.text() == "Через прокси", timeout=3000)
    gate.set()
    qtbot.wait(300)
    assert warnings == []
    assert w.status_panel.privacy_label.text() == "Через прокси"
    w.timer.stop()


def test_no_incoming_is_not_a_warning_while_address_hidden(qtbot, engine, tmp_path, monkeypatch):
    w = MainWindow(engine, Storage(tmp_path / "data"),
                   Settings(download_dir=str(tmp_path), hide_mode="proxy", proxy_host="h",
                            proxy_port=1),
                   check_proxy=lambda *a, **k: __import__("torrentclient.proxy_check",
                                                          fromlist=["x"]).ProxyCheck("ok"))
    qtbot.addWidget(w)
    monkeypatch.setattr(engine, "dht_nodes", lambda: 5)  # связь есть
    monkeypatch.setattr(engine, "has_incoming", lambda: False)
    w.connection._start -= 10_000  # давно запущена, входящих нет
    w._refresh_status()
    assert w.conn_light.kind() != "no_incoming"
    w.timer.stop()


def test_quiet_mode_follows_schedule_and_click(qtbot, engine, tmp_path):
    from datetime import datetime
    now = {"t": datetime(2026, 12, 7, 10, 0)}  # понедельник
    s = Settings(download_dir=str(tmp_path), quiet_schedule=True, quiet_days=31,
                 quiet_from="09:00", quiet_to="18:00")
    w = MainWindow(engine, Storage(tmp_path / "data"), s, clock=lambda: now["t"])
    qtbot.addWidget(w)
    assert engine.quiet is True
    assert w.status_panel.quiet_button.isChecked()
    w.status_panel.quiet_button.click()
    assert engine.quiet is False
    assert w._settings.quiet_manual == "off"
    assert w._settings.quiet_manual_until == int(datetime(2026, 12, 7, 18, 0).timestamp())
    now["t"] = datetime(2026, 12, 8, 10, 0)
    w._check_quiet()
    assert engine.quiet is True
    w.timer.stop()


def test_quiet_limits_shown_in_status(qtbot, engine, tmp_path):
    s = Settings(download_dir=str(tmp_path), download_limit_kib=0, quiet_down_kib=1024,
                 quiet_manual="on")
    w = MainWindow(engine, Storage(tmp_path / "data"), s)
    qtbot.addWidget(w)
    w._refresh_status()
    assert "1,0" in w.status_panel.down_label.text()
    w.timer.stop()


def test_menu_seed_limit(qtbot, window, engine, payload, tmp_path):
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    sub = _item(window.context_menu(), "Раздавать до").menu()
    texts = [a.text() for a in sub.actions()]
    assert texts == ["Как в настройках", "Без ограничения", "Пока не отдам столько же",
                     "24 часа", "7 дней"]
    assert [a.isChecked() for a in sub.actions()] == [True, False, False, False, False]
    _item(sub, "24 часа").trigger()
    assert engine.seed_limit(tid) == "24h"
    sub = _item(window.context_menu(), "Раздавать до").menu()
    assert [a.isChecked() for a in sub.actions()] == [False, False, False, True, False]
    _item(sub, "Как в настройках").trigger()
    assert engine.seed_limit(tid) is None


def _video_torrent(tmp_path, engine):
    from conftest import make_payload
    payload = make_payload(tmp_path / "v", file_names=("film.mkv", "notes.txt"))
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    video = next(f.index for f in engine.files(tid) if f.path.endswith("film.mkv"))
    return tid, video


def test_menu_watch_while_downloading(qtbot, window, engine, tmp_path):
    tid, video = _video_torrent(tmp_path, engine)
    _tick(qtbot, window)
    _select_row(window, 0)
    _item(window.context_menu(), "Смотреть, пока качается").trigger()
    assert engine.stream_file(tid) == video


def test_menu_has_no_watch_without_video(qtbot, window, engine, payload, tmp_path):
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"), start=False)
    _tick(qtbot, window)
    _select_row(window, 0)
    texts = [a.text() for a in window.context_menu().actions()]
    assert "Смотреть, пока качается" not in texts and "Смотреть" not in texts


def test_watch_opens_file_and_reports_error(qtbot, window, engine, tmp_path, monkeypatch):
    tid, video = _video_torrent(tmp_path, engine)
    opened, warnings = [], []
    window.torrent_actions._open_file = opened.append
    monkeypatch.setattr(window, "_show_warning", warnings.append)
    window.torrent_actions.watch(tid)  # просмотр не выбран — ничего
    assert opened == []
    engine.start_stream(tid, video)
    window.torrent_actions.watch(tid)
    assert opened == [engine.file_paths(tid)[video]]

    def broken(path):
        raise OSError(1155, "no application")

    window.torrent_actions._open_file = broken
    window.torrent_actions.watch(tid)
    assert warnings and "no application" in warnings[0]


def test_schedule_change_clears_manual_turtle(qtbot, engine, tmp_path):
    from datetime import datetime
    now = {"t": datetime(2026, 12, 8, 10, 0)}  # вторник
    s = Settings(download_dir=str(tmp_path), quiet_manual="off", quiet_manual_until=0)
    w = MainWindow(engine, Storage(tmp_path / "data"), s, clock=lambda: now["t"])
    qtbot.addWidget(w)
    assert engine.quiet is False
    w._apply_settings(replace(w._settings, quiet_schedule=True, quiet_days=31,
                              quiet_from="09:00", quiet_to="18:00"))
    assert w._settings.quiet_manual == ""
    assert engine.quiet is True
    w.timer.stop()


def test_menu_copy_link_for_friend(qtbot, window, engine, tmp_path, monkeypatch):
    from torrentclient.engine import make_share_torrent
    folder = tmp_path / "mine" / "Альбом"
    folder.mkdir(parents=True)
    (folder / "a.jpg").write_bytes(b"x" * 40000)
    tid = engine.add_share(make_share_torrent(str(folder)), str(folder.parent))
    _tick(qtbot, window)
    _select_row(window, 0)
    copied = []
    monkeypatch.setattr(window.torrent_actions, "set_clipboard_text", copied.append)
    _item(window.context_menu(), "Скопировать ссылку для друга").trigger()
    assert copied and "x.sparrow=private" in copied[0]
    _item(window.context_menu(), "Скопировать magnet-ссылку").trigger()
    assert "x.sparrow=private" in copied[-1]


def test_share_button_exists(window):
    assert window.act_share.text() == "Поделиться…"


# --- сон и выключение (0.6.0) ---

def _power_window(qtbot, engine, tmp_path, **kw):
    awake, shut = [], []
    w = MainWindow(engine, Storage(tmp_path / "data"), Settings(download_dir=str(tmp_path), **kw),
                   keep_awake=awake.append, shutdown=lambda: shut.append(1))
    qtbot.addWidget(w)
    return w, awake, shut


def test_keep_awake_follows_downloads(qtbot, engine, payload, tmp_path):
    w, awake, _ = _power_window(qtbot, engine, tmp_path)
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    qtbot.waitUntil(lambda: awake and awake[-1] is True, timeout=5000)
    engine.pause([tid])
    qtbot.waitUntil(lambda: awake[-1] is False, timeout=5000)
    w.timer.stop()


def test_keep_awake_off_in_settings(qtbot, engine, payload, tmp_path):
    w, awake, _ = _power_window(qtbot, engine, tmp_path, keep_awake=False)
    engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    w._tick()
    w._tick()
    assert True not in awake
    w.timer.stop()


def test_shutdown_not_armed_without_downloads(qtbot, engine, tmp_path, monkeypatch):
    w, _, _ = _power_window(qtbot, engine, tmp_path)
    infos = []
    monkeypatch.setattr(w, "_show_info", infos.append)
    w.act_shutdown_when_done.trigger()
    assert not w.act_shutdown_when_done.isChecked() and infos
    w.timer.stop()


def test_shutdown_after_finish_with_countdown(qtbot, engine, payload, tmp_path, monkeypatch):
    from torrentclient.engine import TorrentFinished
    w, _, shut = _power_window(qtbot, engine, tmp_path)
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    w._tick()
    qtbot.waitUntil(lambda: w.model.rowCount() and w.model.view_at(0).state != "checking",
                    timeout=5000)
    w.act_shutdown_when_done.trigger()
    assert w.act_shutdown_when_done.isChecked()
    w._on_events([TorrentFinished(tid, "x")])
    monkeypatch.setattr("torrentclient.power.unfinished", lambda *a: False)
    w._check_shutdown()
    dialog = w.shutdown_dialog
    assert dialog is not None and dialog.seconds_left == 60
    for _ in range(60):
        dialog._step()
    assert shut == [1]
    w.timer.stop()


def test_shutdown_countdown_cancel(qtbot, engine, payload, tmp_path, monkeypatch):
    from torrentclient.engine import TorrentFinished
    w, _, shut = _power_window(qtbot, engine, tmp_path)
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    w._tick()
    qtbot.waitUntil(lambda: w.model.rowCount() and w.model.view_at(0).state != "checking",
                    timeout=5000)
    w.act_shutdown_when_done.trigger()
    w._on_events([TorrentFinished(tid, "x")])
    monkeypatch.setattr("torrentclient.power.unfinished", lambda *a: False)
    w._check_shutdown()
    w.shutdown_dialog.cancel_button.click()
    assert not w.act_shutdown_when_done.isChecked() and shut == []
    w.timer.stop()


def test_no_shutdown_while_something_unfinished(qtbot, engine, payload, tmp_path, monkeypatch):
    from torrentclient.engine import TorrentFinished
    w, _, shut = _power_window(qtbot, engine, tmp_path)
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    w._tick()
    qtbot.waitUntil(lambda: w.model.rowCount() and w.model.view_at(0).state != "checking",
                    timeout=5000)
    w.act_shutdown_when_done.trigger()
    w._on_events([TorrentFinished(tid, "x")])
    monkeypatch.setattr("torrentclient.power.unfinished", lambda *a: True)
    w._check_shutdown()
    assert w.shutdown_dialog is None and shut == []
    w.timer.stop()


def test_tray_has_shutdown_item(qtbot, engine, tmp_path):
    w, _, _ = _power_window(qtbot, engine, tmp_path)
    assert w.act_shutdown_when_done in w.tray.menu.actions()
    assert w.act_shutdown_when_done in w.gear_menu.actions()
    w.timer.stop()


def test_unticking_cancels_countdown_and_rechecks(qtbot, engine, payload, tmp_path, monkeypatch):
    from torrentclient.engine import TorrentFinished
    from PySide6.QtCore import Qt
    w, _, shut = _power_window(qtbot, engine, tmp_path)
    tid = engine.add_torrent_file(payload.torrent, str(tmp_path / "dl"))
    w._tick()
    qtbot.waitUntil(lambda: w.model.rowCount() and w.model.view_at(0).state != "checking",
                    timeout=5000)
    w.act_shutdown_when_done.trigger()
    w._on_events([TorrentFinished(tid, "x")])
    busy = {"v": False}
    monkeypatch.setattr("torrentclient.power.unfinished", lambda *a: busy["v"])
    w._check_shutdown()
    dialog = w.shutdown_dialog
    assert dialog.windowModality() == Qt.WindowModality.ApplicationModal
    w.act_shutdown_when_done.trigger()  # сняли галочку во время отсчёта
    assert w.shutdown_dialog is None and not dialog.isVisible()
    # Снова отметили; во время отсчёта началась новая загрузка — отсчёт закрывается.
    w.act_shutdown_when_done.setChecked(True)
    w._finished_since_armed = True
    w._check_shutdown()
    dialog = w.shutdown_dialog
    busy["v"] = True
    for _ in range(60):
        if w.shutdown_dialog is None:
            break
        dialog._step()
    assert shut == []
    w.timer.stop()


# --- папка-наблюдатель (0.6.1) ---

def _watch_window(qtbot, engine, tmp_path):
    watch = tmp_path / "watch"
    watch.mkdir()
    s = Settings(download_dir=str(tmp_path / "dl"), watch_dir=str(watch),
                 categories=[{"id": "other", "name": "Разное", "path": str(tmp_path / "Разное"),
                              "kind": "other"}])
    w = MainWindow(engine, Storage(tmp_path / "data"), s)
    qtbot.addWidget(w)
    # Опросы ведёт сам тест: таймер окна, пережившего тест, опрашивал бы закрытый движок.
    w.watch_timer.stop()
    return w, watch


def _watch_twice(w):
    """Файл берётся, когда за опрос он не изменился (0.6.4): два опроса подряд."""
    w._check_watch()
    w._check_watch()


def test_watch_folder_adds_once(qtbot, engine, payload, tmp_path, monkeypatch):
    import shutil
    w, watch = _watch_window(qtbot, engine, tmp_path)
    notes = []
    monkeypatch.setattr(w.tray, "notify_watch", notes.append)
    shutil.copy(payload.torrent, watch / "x.torrent")
    _watch_twice(w)
    [view] = engine.torrents()
    assert (watch / "x.torrent.added").exists() and not (watch / "x.torrent").exists()
    assert engine.category(view.tid) == "other"
    assert notes and notes[0] == ["Сериал S01"]
    shutil.copy(payload.torrent, watch / "y.torrent")
    _watch_twice(w)  # тот же торрент — уже в списке
    assert len(engine.torrents()) == 1 and (watch / "y.torrent.added").exists()
    w.timer.stop()


def test_watch_folder_bad_and_busy(qtbot, engine, tmp_path, monkeypatch):
    from torrentclient import watch_folder
    w, watch = _watch_window(qtbot, engine, tmp_path)
    (watch / "bad.torrent").write_bytes(b"not a torrent")
    _watch_twice(w)
    assert (watch / "bad.torrent.bad").exists()
    (watch / "busy.torrent").write_bytes(b"not a torrent")
    real = watch_folder.mark

    def busy(path, suffix):
        raise PermissionError(32, "busy")

    monkeypatch.setattr(watch_folder, "mark", busy)
    _watch_twice(w)
    assert (watch / "busy.torrent").exists()
    monkeypatch.setattr(watch_folder, "mark", real)
    _watch_twice(w)
    assert (watch / "busy.torrent.bad").exists()
    w.timer.stop()


def test_watch_folder_unchecks_programs(qtbot, engine, tmp_path):
    import shutil
    from conftest import make_payload
    payload = make_payload(tmp_path / "p", file_names=("film.mkv", "codec.exe"))
    w, watch = _watch_window(qtbot, engine, tmp_path)
    shutil.copy(payload.torrent, watch / "p.torrent")
    _watch_twice(w)
    [view] = engine.torrents()
    prios = {f.path.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]: f.priority
             for f in engine.files(view.tid)}
    assert prios["codec.exe"] == 0 and prios["film.mkv"] == 4
    w.timer.stop()


def test_menu_category_moves(qtbot, window, engine, payload, tmp_path):
    cats = [{"id": "other", "name": "Разное", "path": str(tmp_path / "Разное"), "kind": "other"}]
    window._settings.categories = cats
    engine._settings.categories = cats
    tid = engine.add_torrent_file(payload.torrent, str(payload.parent))
    _tick(qtbot, window)
    _select_row(window, 0)
    sub = _item(window.context_menu(), "Категория").menu()
    assert [a.text() for a in sub.actions()] == ["Без категории", "Разное"]
    _item(sub, "Разное").trigger()
    assert engine.category(tid) == "other"


def test_move_failure_is_reported(qtbot, window, monkeypatch):
    from torrentclient.engine import StorageMoveFailed
    warnings = []
    monkeypatch.setattr(window, "_show_warning", warnings.append)
    window._on_events([StorageMoveFailed("t1", "файл уже есть")])
    assert warnings and "файл уже есть" in warnings[0]
    assert warnings[0].endswith("Чтобы повторить, выберите категорию ещё раз.")


def test_move_failure_hint_points_to_the_menu_item(qtbot, window, engine, monkeypatch):
    from torrentclient.engine import StorageMoveFailed
    warnings = []
    monkeypatch.setattr(window, "_show_warning", warnings.append)
    monkeypatch.setattr(engine, "can_move_to_target", lambda tid: True)
    window._on_events([StorageMoveFailed("t1", "нет места", "disk_full")])
    assert warnings[0].endswith(
        "Повторить можно в меню торрента: «Перенести в папку назначения».")


def test_move_failure_reason_in_app_language(qtbot, window, monkeypatch):
    from torrentclient.engine import StorageMoveFailed
    warnings = []
    monkeypatch.setattr(window, "_show_warning", warnings.append)
    window._on_events([StorageMoveFailed("t1", "File exists", "exists"),
                       StorageMoveFailed("t2", "There is not enough space", "disk_full")])
    assert "в папке уже есть файлы с такими именами" in warnings[0]
    assert "File exists" not in warnings[0]
    assert "на диске закончилось место" in warnings[1]


def test_fetch_error_text(window):
    from torrentclient.link_fetch import FetchError
    assert window._fetch_error_text(FetchError("the file is too big", "too_big")) == (
        "Не удалось скачать торрент: файл слишком большой")
    assert window._fetch_error_text(FetchError("HTTP 404", "http", 404)) == (
        "Не удалось скачать торрент: сайт ответил ошибкой 404")
    assert window._fetch_error_text(FetchError("Сеть недоступна", "network")) == (
        "Не удалось скачать торрент: Сеть недоступна")


# --- «Добавить по ссылке» (0.6.2) ---

LINK = "https://example.com/files/a.torrent"


class FakeFetchDialog:
    """Вместо LinkFetchDialog: сразу «скачано» (`result`) или ошибка (`error`)."""
    made: list = []
    result = None
    error = None

    def __init__(self, url, route, parent):
        FakeFetchDialog.made.append((url, route))

    def exec(self):
        return QDialog.DialogCode.Accepted if self.error is None else QDialog.DialogCode.Rejected

    def deleteLater(self):
        pass


@pytest.fixture
def fetched(monkeypatch):
    from torrentclient.link_fetch import Fetched
    FakeFetchDialog.made = []
    FakeFetchDialog.error = None
    FakeFetchDialog.result = Fetched()
    monkeypatch.setattr(main_window, "LinkFetchDialog", FakeFetchDialog)
    return FakeFetchDialog


def _incoming(window):
    folder = window._storage.root / "incoming"
    return list(folder.iterdir()) if folder.exists() else []


def test_link_dialog_takes_links_from_clipboard(window, monkeypatch, messages):
    monkeypatch.setattr(window, "_clipboard_text", lambda: " " + LINK + "\n")
    prompts = []

    def fake_exec(dlg):
        prompts.append((dlg.windowTitle(), dlg.textValue()))
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(main_window.QInputDialog, "exec", fake_exec)
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    window.magnet_button.click()
    assert prompts == [("Добавить по ссылке", LINK)]
    assert handled.calls == [([AddRequest("link", LINK)],)]


def test_link_dialog_refuses_other_text(window, monkeypatch, messages):
    monkeypatch.setattr(window, "_clipboard_text", lambda: "")
    monkeypatch.setattr(main_window.QInputDialog, "exec", lambda dlg: QDialog.DialogCode.Accepted)
    monkeypatch.setattr(main_window.QInputDialog, "textValue", lambda dlg: "example.com/a.torrent")
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    window.act_add_magnet.trigger()
    assert handled.calls == []
    [(text,)] = messages[1].calls
    assert text.startswith("Это не ссылка")


def test_link_opens_add_dialog_and_removes_temp_file(window, engine, payload, dialogs, fetched):
    from torrentclient.link_fetch import Fetched, Route
    fetched.result = Fetched(torrent=open(payload.torrent, "rb").read())
    window.handle_requests([AddRequest("link", LINK)])
    assert fetched.made == [(LINK, Route("direct"))]
    [dlg] = dialogs
    assert isinstance(dlg, AddTorrentDialog)
    assert dlg.source_label.text() == "Сериал S01"
    assert dlg.source_label.toolTip() == "https://example.com/…"
    assert len(engine.torrents()) == 1
    assert _incoming(window) == []


def test_link_temp_file_removed_when_add_is_cancelled(window, engine, payload, dialogs, fetched):
    from torrentclient.link_fetch import Fetched
    fetched.result = Fetched(torrent=open(payload.torrent, "rb").read())
    dialogs.answer = staticmethod(lambda dlg: QDialog.DialogCode.Rejected)
    window.handle_requests([AddRequest("link", LINK)])
    assert engine.torrents() == []
    assert _incoming(window) == []


def test_link_redirected_to_magnet(window, engine, dialogs, fetched):
    from torrentclient.link_fetch import Fetched
    magnet = "magnet:?xt=urn:btih:" + "12" * 20
    fetched.result = Fetched(magnet=magnet)
    window.handle_requests([AddRequest("link", LINK)])
    assert len(dialogs) == 1
    assert [v.tid for v in engine.torrents()] == ["12" * 20]


def test_link_not_a_torrent(window, engine, dialogs, fetched, messages):
    from torrentclient.link_fetch import NotTorrent
    fetched.error = NotTorrent("not a torrent")
    window.handle_requests([AddRequest("link", LINK)])
    [(text,)] = messages[1].calls
    assert text.startswith("По ссылке не торрент")
    assert dialogs == []


def test_link_bytes_engine_cannot_read(window, engine, dialogs, fetched, messages):
    from torrentclient.link_fetch import Fetched
    fetched.result = Fetched(torrent=b"d4:infod3:bad")
    window.handle_requests([AddRequest("link", LINK)])
    [(text,)] = messages[1].calls
    assert text.startswith("По ссылке не торрент")
    assert _incoming(window) == []


def test_link_download_failed(window, engine, dialogs, fetched, messages):
    from torrentclient.link_fetch import FetchError
    fetched.error = FetchError("HTTP 404", "http", 404)
    window.handle_requests([AddRequest("link", LINK)])
    [(text,)] = messages[1].calls
    assert text == "Не удалось скачать торрент: сайт ответил ошибкой 404"


def test_link_download_cancelled_is_silent(window, engine, dialogs, fetched, messages):
    from torrentclient.link_fetch import FetchCancelled
    fetched.error = FetchCancelled("cancelled")
    window.handle_requests([AddRequest("link", LINK)])
    assert messages[0].calls == [] and messages[1].calls == []
    assert dialogs == []


def test_link_without_vpn_is_not_downloaded(window, engine, dialogs, fetched, messages):
    window._settings.hide_mode = "vpn"
    window.handle_requests([AddRequest("link", LINK)])
    assert fetched.made == []
    [(text,)] = messages[1].calls
    assert "VPN" in text


def test_link_goes_through_proxy_settings(window, engine, dialogs, fetched, monkeypatch):
    from torrentclient.link_fetch import NotTorrent, Route
    s = window._settings
    s.hide_mode, s.proxy_host, s.proxy_port, s.proxy_user = "proxy", "127.0.0.1", 1080, "u"
    s.proxy_password = "blob"
    monkeypatch.setattr(main_window.secret, "unprotect", lambda blob: "pw" if blob == "blob" else None)
    fetched.error = NotTorrent("x")
    monkeypatch.setattr(window, "_show_warning", lambda text: None)
    window.handle_requests([AddRequest("link", LINK)])
    assert fetched.made == [(LINK, Route("proxy", "127.0.0.1", 1080, "u", "pw"))]


def test_drop_link_into_window(qtbot, window, monkeypatch):
    handled = Recorder()
    monkeypatch.setattr(window, "handle_requests", handled)
    mime = QMimeData()
    mime.setUrls([QUrl(LINK)])
    pos, actions = QPointF(window.rect().center()), Qt.DropAction.CopyAction
    enter = QDragEnterEvent(pos, actions, mime, Qt.MouseButton.LeftButton,
                            Qt.KeyboardModifier.NoModifier)
    window.dragEnterEvent(enter)
    assert enter.isAccepted()
    drop = QDropEvent(pos, actions, mime, Qt.MouseButton.LeftButton,
                      Qt.KeyboardModifier.NoModifier)
    window.dropEvent(drop)
    qtbot.waitUntil(lambda: len(handled.calls) == 1, timeout=2000)
    assert handled.calls == [([AddRequest("link", LINK)],)]


# --- перенос из других программ (0.6.2) ---

@pytest.fixture
def sync_background(monkeypatch):
    """run_in_background сразу, в этом же потоке; записывает, что ему передали."""
    calls = []

    def run(work, receiver, on_done, name="background"):
        calls.append(name)
        on_done(work())

    monkeypatch.setattr(main_window, "run_in_background", run)
    return calls


def _qbt_places(tmp_path, payload, **qbt):
    from tests.import_data import places, resume_of, write_qbt
    pl = places(tmp_path / "progs")
    write_qbt(pl, payload, resume_of(payload, str(payload.parent)), **qbt)
    return pl


def test_import_two_torrents_with_category(window, engine, tmp_path, payload, messages):
    from tests.import_data import places, write_ut
    from torrentclient.importers import find
    from torrentclient.engine import describe_torrent
    pl = _qbt_places(tmp_path, payload, category="Сериалы")
    other = make_payload(tmp_path / "other", "Другой")
    write_ut(pl.utorrent, {"Другой.torrent": {"caption": "Другой",
                                              "path": str(other.parent / "Другой"),
                                              "started": 1, "completed_on": 1,
                                              "downloaded": 1, "prio": bytes([8, 8])}},
             {"Другой.torrent": other.torrent})
    entries = [e for f in find(pl, describe_torrent) for e in f.entries]
    assert window._import(entries) == 2
    assert len(engine.torrents()) == 2
    s = window._storage.load_settings()
    [cat] = [c for c in s.categories if c["name"] == "Сериалы"]
    qbt_tid = next(e.tid for e in entries if e.program == "qbittorrent")
    assert engine.category(qbt_tid) == cat["id"]
    assert cat["id"] in window.sidebar._cat_rows
    [(text,)] = messages[0].calls
    assert text.startswith("Перенесено торрентов: 2.")
    assert "qBittorrent" in text and "uTorrent" in text


def test_import_failures_are_counted(window, engine, tmp_path, payload, messages, monkeypatch):
    from torrentclient.importers import find
    from torrentclient.engine import describe_torrent
    pl = _qbt_places(tmp_path, payload)
    entries = [e for f in find(pl, describe_torrent) for e in f.entries]

    def boom(entry, category, subfolder=True):
        raise RuntimeError("bad resume")

    monkeypatch.setattr(engine, "import_entry", boom)
    assert window._import(entries) == 0
    [(text,)] = messages[0].calls
    assert "Не удалось перенести: 1" in text


def test_import_menu_opens_dialog_and_imports(sync_background, window, engine, tmp_path, payload, monkeypatch,
                                              messages):
    window._import_places = _qbt_places(tmp_path, payload)
    seen = []

    def fake_exec(dlg):
        seen.append(dlg)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(main_window.ImportDialog, "exec", fake_exec)
    monkeypatch.setattr(main_window.importers, "running", lambda program, *a: False)
    window.act_import.trigger()
    assert len(seen) == 1
    assert len(engine.torrents()) == 1


def test_offer_import_nothing_found(sync_background, window, monkeypatch):
    asked = []
    monkeypatch.setattr(window, "_ask_import", lambda text: asked.append(text) or True)
    window.offer_import()
    assert asked == []
    assert window._settings.import_offered
    assert window._storage.load_settings().import_offered


def test_offer_import_asks_once(sync_background, window, tmp_path, payload, monkeypatch):
    window._import_places = _qbt_places(tmp_path, payload)
    asked, opened = [], []

    def ask(text):
        # Флаг сохранён ещё до ответа: закрытие крестиком или сбой — больше не спросит.
        assert window._storage.load_settings().import_offered
        asked.append(text)
        return False

    monkeypatch.setattr(window, "_ask_import", ask)
    monkeypatch.setattr(window, "open_import", lambda *a: opened.append(a))
    window.offer_import()
    assert asked == ["Нашёл торрентов в qBittorrent: 1. Перенести их в Sparrow Torrent?"]
    assert opened == []
    window.offer_import()
    assert len(asked) == 1


def test_offer_import_yes_opens_window(sync_background, window, tmp_path, payload, monkeypatch):
    window._import_places = _qbt_places(tmp_path, payload)
    opened = []
    monkeypatch.setattr(window, "_ask_import", lambda text: True)
    monkeypatch.setattr(window, "open_import", lambda *a: opened.append(a))
    window.offer_import()
    assert len(opened) == 1


def test_offer_import_skips_torrents_already_here(sync_background, window, engine, tmp_path, payload, monkeypatch):
    window._import_places = _qbt_places(tmp_path, payload)
    engine.add_torrent_file(payload.torrent, str(payload.parent), start=False)
    asked = []
    monkeypatch.setattr(window, "_ask_import", lambda text: asked.append(text))
    window.offer_import()
    assert asked == []
    assert window._settings.import_offered


def test_link_passkey_is_not_logged(window, engine, dialogs, fetched, messages, caplog):
    import logging
    from torrentclient.link_fetch import FetchCancelled
    fetched.error = FetchCancelled("cancelled")
    caplog.set_level(logging.INFO)
    window.handle_requests([AddRequest("link", "https://tracker.example/dl.php?id=1&passkey=SECRET")])
    assert "SECRET" not in caplog.text
    assert "tracker.example" in caplog.text



def test_import_summary_when_nothing_new(window, engine, tmp_path, payload, messages):
    from torrentclient.importers import find
    from torrentclient.engine import describe_torrent
    pl = _qbt_places(tmp_path, payload)
    entries = [e for f in find(pl, describe_torrent) for e in f.entries]
    engine.add_torrent_file(payload.torrent, str(payload.parent), start=False)
    assert window._import(entries) == 0
    [(text,)] = messages[0].calls
    assert text == "Ничего не перенесено: эти торренты уже есть в Sparrow Torrent"


def test_import_summary_when_all_failed(window, engine, tmp_path, payload, messages, monkeypatch):
    from torrentclient.importers import find
    from torrentclient.engine import describe_torrent
    pl = _qbt_places(tmp_path, payload)
    entries = [e for f in find(pl, describe_torrent) for e in f.entries]
    monkeypatch.setattr(engine, "import_entry", lambda *a, **k: (_ for _ in ()).throw(
        RuntimeError("bad")))
    window._import(entries)
    [(text,)] = messages[0].calls
    assert text == "Не удалось перенести: 1 (подробности — в журнале)."


def test_offer_import_searches_in_background(window, tmp_path, payload, monkeypatch):
    window._import_places = _qbt_places(tmp_path, payload)
    pending, asked = [], []
    monkeypatch.setattr(main_window, "run_in_background",
                        lambda work, receiver, on_done, name="": pending.append(
                            (work, receiver, on_done)))
    monkeypatch.setattr(window, "_ask_import", lambda text: asked.append(text) or False)
    window.offer_import()
    assert window._storage.load_settings().import_offered  # до поиска
    assert asked == []
    [(work, receiver, on_done)] = pending
    assert receiver is window
    on_done(work())
    assert len(asked) == 1


def test_offer_import_survives_broken_search(sync_background, window, monkeypatch):
    asked = []
    monkeypatch.setattr(window, "_ask_import", lambda text: asked.append(text))

    def broken(*a):
        raise RecursionError("deep resume.dat")

    monkeypatch.setattr(main_window.importers, "find", broken)
    window.offer_import()
    assert asked == []
    assert window._storage.load_settings().import_offered


# --- 0.6.3: папка окна добавления, перенос в папку назначения ---

def test_category_folder_is_not_remembered(window, engine, payload, tmp_path, dialogs, messages):
    window._settings.last_save_dir = ""
    window.handle_requests([AddRequest("file", payload.torrent)])
    [dlg] = dialogs
    assert dlg.category_combo.currentData() == "other"  # подсказана «Разное»
    assert window._settings.last_save_dir == ""


def test_no_category_folder_is_remembered(window, engine, payload, tmp_path, dialogs, messages):
    window._settings.last_save_dir = ""

    def answer(dlg):
        dlg.category_combo.setCurrentIndex(dlg.category_combo.findData(None))
        return QDialog.DialogCode.Accepted

    dialogs.answer = answer
    window.handle_requests([AddRequest("file", payload.torrent)])
    assert window._settings.last_save_dir == str(tmp_path / "Загрузки")


def test_magnet_auto_passes_dialog_folder_as_fallback(window, engine, tmp_path, dialogs,
                                                      monkeypatch):
    window._settings.incomplete_dir = str(tmp_path / "temp")
    calls = []
    real = engine.add_magnet

    def spy(*args, **kwargs):
        calls.append(kwargs)
        return real(*args, **kwargs)

    monkeypatch.setattr(engine, "add_magnet", spy)
    window.handle_requests([AddRequest("magnet", "magnet:?xt=urn:btih:" + "12" * 20)])
    [kw] = calls
    assert kw["category"] == "auto"
    assert kw["fallback_dir"] == dialogs[0].dir_edit.text()


def test_move_to_target_menu_item(window, engine, payload, monkeypatch):
    tid = engine.add_torrent_file(payload.torrent, str(payload.parent), start=False)
    assert "Перенести в папку назначения" not in [a.text() for a in _items(window.context_menu([tid]))]
    moved = []
    monkeypatch.setattr(engine, "can_move_to_target", lambda t: True)
    monkeypatch.setattr(engine, "move_to_target", moved.append)
    texts = [a.text() for a in _items(window.context_menu([tid]))]
    assert texts[texts.index("Категория") + 1] == "Перенести в папку назначения"
    _item(window.context_menu([tid]), "Перенести в папку назначения").trigger()
    assert moved == [tid]


def test_import_passes_separate_folder_choice(window, engine, tmp_path, payload, monkeypatch,
                                              messages):
    from torrentclient.importers import find
    from torrentclient.engine import describe_torrent
    pl = _qbt_places(tmp_path, payload)
    entries = [e for f in find(pl, describe_torrent) for e in f.entries]
    seen = []
    monkeypatch.setattr(engine, "import_entry",
                        lambda entry, category, subfolder=True: seen.append(subfolder) or "t")
    window._settings.create_subfolder = False
    window._import(entries)
    assert seen == [False]


def test_fetch_error_text_for_common_failures(window):
    from torrentclient.link_fetch import FetchError
    assert window._fetch_error_text(FetchError("getaddrinfo failed", "not_found")) == (
        "Не удалось скачать торрент: сайт не найден — проверьте подключение к интернету")
    assert window._fetch_error_text(FetchError("CERTIFICATE_VERIFY_FAILED", "certificate")) == (
        "Не удалось скачать торрент: сайт показал сертификат, которому нельзя доверять")


def test_import_search_runs_once_at_a_time(window, monkeypatch):
    pending = []
    monkeypatch.setattr(main_window, "run_in_background",
                        lambda work, receiver, on_done, name="": pending.append(on_done))
    opened = []
    monkeypatch.setattr(window, "_open_import_dialog", opened.append)
    window.act_import.trigger()
    assert not window.act_import.isEnabled()
    window.act_import.trigger()
    window.offer_import()  # первый запуск, пока идёт поиск из меню
    assert len(pending) == 1
    pending[0]([])
    assert window.act_import.isEnabled()
    assert opened == [[]]



# --- 0.6.4: папка-наблюдатель ---

def test_watch_folder_waits_for_growing_file(qtbot, engine, tmp_path):
    w, watch = _watch_window(qtbot, engine, tmp_path)
    f = watch / "half.torrent"
    f.write_bytes(b"d8:announce")
    w._check_watch()
    f.write_bytes(b"d8:announce0:4:info")  # ещё копируется
    w._check_watch()
    assert f.exists()  # не .bad, пока меняется
    w._check_watch()  # перестал меняться и не читается
    assert (watch / "half.torrent.bad").exists()
    w.timer.stop()


def test_watch_folder_new_file_waits_one_round(qtbot, engine, payload, tmp_path):
    import shutil
    w, watch = _watch_window(qtbot, engine, tmp_path)
    shutil.copy(payload.torrent, watch / "x.torrent")
    w._check_watch()
    assert engine.torrents() == []
    w._check_watch()
    assert len(engine.torrents()) == 1
    w.timer.stop()


def test_watch_folder_skips_own_downloads(qtbot, engine, tmp_path):
    """Папка-наблюдатель = папка загрузок: .torrent, скачанный торрентом из списка, не
    добавляется; .torrent из браузера в той же папке — добавляется."""
    import shutil
    from conftest import make_payload
    inner = make_payload(tmp_path / "inner", "Вложенный")
    carrier_dir = tmp_path / "carrier"
    carrier_dir.mkdir()
    shutil.copy(inner.torrent, carrier_dir / "inner.torrent")
    import libtorrent as lt
    ct = lt.create_torrent(lt.list_files(str(carrier_dir / "inner.torrent")))
    lt.set_piece_hashes(ct, str(carrier_dir))
    carrier = tmp_path / "carrier.torrent"
    carrier.write_bytes(lt.bencode(ct.generate()))
    w, watch = _watch_window(qtbot, engine, tmp_path)
    shutil.copy(carrier_dir / "inner.torrent", watch / "inner.torrent")
    tid = engine.add_torrent_file(str(carrier), str(watch), subfolder=False)
    other = make_payload(tmp_path / "browser", "Из браузера")
    shutil.copy(other.torrent, watch / "browser.torrent")
    _watch_twice(w)
    assert (watch / "inner.torrent").exists()  # файл своего торрента не тронут
    assert (watch / "browser.torrent.added").exists()
    assert {v.tid for v in engine.torrents()} - {tid} != set()
    w.timer.stop()


def test_watch_folder_missing_is_logged_once_a_minute(qtbot, engine, tmp_path, monkeypatch,
                                                      caplog):
    import logging
    w, watch = _watch_window(qtbot, engine, tmp_path)
    watch.rmdir()
    now = [1000.0]
    monkeypatch.setattr(main_window.time, "monotonic", lambda: now[0])
    caplog.set_level(logging.INFO)
    for _ in range(5):
        w._check_watch()
        now[0] += 5
    assert caplog.text.count("Папка-наблюдатель недоступна") == 1
    now[0] += 60
    w._check_watch()
    assert caplog.text.count("Папка-наблюдатель недоступна") == 2
    watch.mkdir()
    w._check_watch()
    w._check_watch()
    assert caplog.text.count("Папка-наблюдатель снова доступна") == 1
    w.timer.stop()



def test_window_pins_default_categories_at_start(qtbot, engine, tmp_path):
    st = Storage(tmp_path / "data")
    s = Settings(download_dir=str(tmp_path / "Загрузки"))
    assert s.categories is None
    w = MainWindow(engine, st, s)
    qtbot.addWidget(w)
    w.watch_timer.stop()
    saved = st.load_settings().categories
    assert [c["name"] for c in saved] == [""] * 5
    assert saved[0]["path"] == str(tmp_path / "Загрузки" / "Фильмы")
    w.timer.stop()
